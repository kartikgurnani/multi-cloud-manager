from pydantic import BaseModel

class BucketCreate(BaseModel):
    account_id: str
    name: str
    region: str = ""

class ObjectUploadText(BaseModel):
    """Small text/JSON uploads via JSON body. For large/binary files use the
    multipart endpoint POST /api/storage/objects/upload."""
    account_id: str
    bucket: str
    key: str
    content: str
    content_type: str = "text/plain"

class StorageStats(BaseModel):
    total_buckets: int
    total_objects: int | None = None
    by_provider: dict
