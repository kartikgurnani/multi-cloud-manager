import boto3
from .storage_base import StorageProvider, NormalizedBucket, NormalizedObject

class AwsStorageProvider(StorageProvider):
    """AWS S3 via boto3. credentials: {access_key_id, secret_access_key, session_token?, region?}
    (same credential shape as AwsComputeProvider — one vault entry per cloud account)."""
    def _client(self, region=None):
        c = self.credentials
        return boto3.client("s3", region_name=region or c.get("region") or self.default_region or "us-east-1",
            aws_access_key_id=c.get("access_key_id"), aws_secret_access_key=c.get("secret_access_key"),
            aws_session_token=c.get("session_token") or None)

    def list_buckets(self):
        s3 = self._client()
        out = []
        for b in s3.list_buckets().get("Buckets", []):
            name = b["Name"]
            loc = ""
            try:
                loc = s3.get_bucket_location(Bucket=name).get("LocationConstraint") or "us-east-1"
            except Exception:
                loc = ""
            out.append(NormalizedBucket(
                id=name, provider="aws", account_id=self.account_id, name=name,
                region=loc, created_at=str(b.get("CreationDate", ""))))
        return out

    def create_bucket(self, name, region=""):
        region = region or self.default_region or "us-east-1"
        s3 = self._client(region)
        kw = {} if region == "us-east-1" else {"CreateBucketConfiguration": {"LocationConstraint": region}}
        s3.create_bucket(Bucket=name, **kw)
        return NormalizedBucket(id=name, provider="aws", account_id=self.account_id, name=name, region=region)

    def delete_bucket(self, name):
        self._client().delete_bucket(Bucket=name)

    def list_objects(self, bucket, prefix=""):
        s3 = self._client(); out = []
        paginator = s3.get_paginator("list_objects_v2")
        for page in paginator.paginate(Bucket=bucket, Prefix=prefix):
            for o in page.get("Contents", []):
                out.append(NormalizedObject(
                    key=o["Key"], bucket=bucket, provider="aws", account_id=self.account_id,
                    size_bytes=o.get("Size", 0), last_modified=str(o.get("LastModified", "")),
                    etag=(o.get("ETag") or "").strip('"')))
        return out

    def upload_object(self, bucket, key, data, content_type=""):
        s3 = self._client()
        kw = {"Bucket": bucket, "Key": key, "Body": data}
        if content_type: kw["ContentType"] = content_type
        s3.put_object(**kw)
        return NormalizedObject(key=key, bucket=bucket, provider="aws", account_id=self.account_id,
                                size_bytes=len(data), content_type=content_type)

    def download_object(self, bucket, key):
        return self._client().get_object(Bucket=bucket, Key=key)["Body"].read()

    def delete_object(self, bucket, key):
        self._client().delete_object(Bucket=bucket, Key=key)

    def get_presigned_url(self, bucket, key, expires_seconds=3600):
        return self._client().generate_presigned_url(
            "get_object", Params={"Bucket": bucket, "Key": key}, ExpiresIn=expires_seconds)
