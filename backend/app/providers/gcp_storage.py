from google.cloud import storage as gcs
from google.oauth2 import service_account
from .storage_base import StorageProvider, NormalizedBucket, NormalizedObject

class GcpStorageProvider(StorageProvider):
    """Google Cloud Storage. credentials: {service_account_info: {...}, project_id}
    (same credential shape as GcpComputeProvider)."""
    def _client(self):
        info = self.credentials.get("service_account_info") or self.credentials
        creds = service_account.Credentials.from_service_account_info(info)
        return gcs.Client(project=self._project(), credentials=creds)

    def _project(self):
        return self.credentials.get("project_id") or (self.credentials.get("service_account_info") or {}).get("project_id", "")

    def list_buckets(self):
        return [NormalizedBucket(
            id=b.name, provider="gcp", account_id=self.account_id, name=b.name,
            region=b.location or "", storage_class=b.storage_class or "",
            created_at=str(b.time_created or ""))
            for b in self._client().list_buckets()]

    def create_bucket(self, name, region=""):
        client = self._client()
        bucket = client.bucket(name)
        kwargs = {"location": region or self.default_region} if (region or self.default_region) else {}
        bucket = client.create_bucket(bucket, **kwargs)
        return NormalizedBucket(id=name, provider="gcp", account_id=self.account_id, name=name,
                                region=bucket.location or "", storage_class=bucket.storage_class or "")

    def delete_bucket(self, name):
        self._client().bucket(name).delete()

    def list_objects(self, bucket, prefix=""):
        return [NormalizedObject(
            key=b.name, bucket=bucket, provider="gcp", account_id=self.account_id,
            size_bytes=int(b.size or 0), content_type=b.content_type or "",
            last_modified=str(b.updated or ""), etag=(b.etag or "").strip('"'))
            for b in self._client().list_blobs(bucket, prefix=prefix or None)]

    def upload_object(self, bucket, key, data, content_type=""):
        blob = self._client().bucket(bucket).blob(key)
        blob.upload_from_string(data, content_type=content_type or None)
        return NormalizedObject(key=key, bucket=bucket, provider="gcp", account_id=self.account_id,
                                size_bytes=len(data), content_type=content_type)

    def download_object(self, bucket, key):
        return self._client().bucket(bucket).blob(key).download_as_bytes()

    def delete_object(self, bucket, key):
        self._client().bucket(bucket).blob(key).delete()

    def get_presigned_url(self, bucket, key, expires_seconds=3600):
        from datetime import timedelta
        blob = self._client().bucket(bucket).blob(key)
        return blob.generate_signed_url(expiration=timedelta(seconds=expires_seconds), method="GET")
