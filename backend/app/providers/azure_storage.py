from azure.identity import ClientSecretCredential
from azure.storage.blob import BlobServiceClient
from azure.mgmt.storage import StorageManagementClient
from .storage_base import StorageProvider, NormalizedBucket, NormalizedObject

class AzureStorageProvider(StorageProvider):
    """Azure Blob Storage. credentials: {tenant_id, client_id, client_secret, subscription_id,
    storage_account?} — buckets map to containers within a storage account.
    If `storage_account` is set it is used directly; otherwise the first storage
    account in the subscription is used and containers are listed across accounts
    tagged with their account name in `region` (account/location)."""
    def _mgmt(self):
        c = self.credentials
        cred = ClientSecretCredential(c["tenant_id"], c["client_id"], c["client_secret"])
        return StorageManagementClient(cred, c["subscription_id"]), cred

    def _accounts(self):
        mgmt, _ = self._mgmt()
        want = self.credentials.get("storage_account")
        accts = [a for a in mgmt.storage_accounts.list() if not want or a.name == want]
        return accts

    def _blob_client(self, account_name):
        _, cred = self._mgmt()
        return BlobServiceClient(account_url=f"https://{account_name}.blob.core.windows.net", credential=cred)

    def _resolve(self, bucket):
        """bucket ref: 'account/container' or bare container name (first match)."""
        if "/" in bucket:
            acct, cont = bucket.split("/", 1); return acct, cont
        for acct in self._accounts():
            svc = self._blob_client(acct.name)
            if svc.get_container_client(bucket).exists():
                return acct.name, bucket
        # default to first account; operations will raise a clear provider error if missing
        accts = self._accounts()
        return (accts[0].name if accts else ""), bucket

    def list_buckets(self):
        out = []
        for acct in self._accounts():
            svc = self._blob_client(acct.name)
            for cont in svc.list_containers():
                out.append(NormalizedBucket(
                    id=f"{acct.name}/{cont.name}", provider="azure", account_id=self.account_id,
                    name=f"{acct.name}/{cont.name}", region=acct.location or "",
                    created_at=str(getattr(cont, "last_modified", "") or "")))
        return out

    def create_bucket(self, name, region=""):
        acct_name, cont_name = self._resolve(name) if "/" in name else ((self._accounts()[0].name if self._accounts() else ""), name)
        if not acct_name:
            raise ValueError("No Azure storage account found in subscription; create one or set credentials.storage_account")
        self._blob_client(acct_name).create_container(cont_name)
        return NormalizedBucket(id=f"{acct_name}/{cont_name}", provider="azure", account_id=self.account_id,
                                name=f"{acct_name}/{cont_name}", region=region or self.default_region)

    def delete_bucket(self, name):
        acct, cont = self._resolve(name)
        self._blob_client(acct).delete_container(cont)

    def list_objects(self, bucket, prefix=""):
        acct, cont = self._resolve(bucket)
        cc = self._blob_client(acct).get_container_client(cont)
        return [NormalizedObject(
            key=b.name, bucket=f"{acct}/{cont}", provider="azure", account_id=self.account_id,
            size_bytes=b.size or 0, content_type=b.content_settings.content_type or "",
            last_modified=str(b.last_modified or ""), etag=(b.etag or "").strip('"'))
            for b in cc.list_blobs(name_starts_with=prefix or None)]

    def upload_object(self, bucket, key, data, content_type=""):
        acct, cont = self._resolve(bucket)
        bc = self._blob_client(acct).get_blob_client(container=cont, blob=key)
        bc.upload_blob(data, overwrite=True, content_type=content_type or None)
        return NormalizedObject(key=key, bucket=f"{acct}/{cont}", provider="azure", account_id=self.account_id,
                                size_bytes=len(data), content_type=content_type)

    def download_object(self, bucket, key):
        acct, cont = self._resolve(bucket)
        return self._blob_client(acct).get_blob_client(container=cont, blob=key).download_blob().readall()

    def delete_object(self, bucket, key):
        acct, cont = self._resolve(bucket)
        self._blob_client(acct).get_blob_client(container=cont, blob=key).delete_blob()

    def get_presigned_url(self, bucket, key, expires_seconds=3600):
        from datetime import datetime, timedelta, timezone
        from azure.storage.blob import BlobSasPermissions, generate_blob_sas
        acct, cont = self._resolve(bucket)
        sas = generate_blob_sas(
            account_name=acct, container_name=cont, blob_name=key,
            credential=self._blob_client(acct).credential,
            permission=BlobSasPermissions(read=True),
            expiry=datetime.now(timezone.utc) + timedelta(seconds=expires_seconds))
        return f"https://{acct}.blob.core.windows.net/{cont}/{key}?{sas}"
