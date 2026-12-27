"""Storage adapter contract. Mirrors the Compute pattern: one ABC per segment,
normalised dataclasses, service layer never talks to a cloud SDK directly."""
from abc import ABC, abstractmethod
from dataclasses import dataclass, field

@dataclass
class NormalizedBucket:
    id: str; provider: str; account_id: str; name: str
    region: str = ""; storage_class: str = ""; created_at: str = ""
    object_count: int | None = None; total_size_bytes: int | None = None
    def to_dict(self): return self.__dict__.copy()

@dataclass
class NormalizedObject:
    key: str; bucket: str; provider: str; account_id: str
    size_bytes: int = 0; content_type: str = ""; last_modified: str = ""; etag: str = ""
    def to_dict(self): return self.__dict__.copy()

class StorageProvider(ABC):
    """credentials: decrypted provider-specific dict for ONE cloud account.
    Reuses the same CloudAccount credentials as Compute (single vault per account)."""
    def __init__(self, account_id: str, credentials: dict, default_region: str = ""):
        self.account_id = account_id
        self.credentials = credentials
        self.default_region = default_region

    @abstractmethod
    def list_buckets(self) -> list[NormalizedBucket]: ...
    @abstractmethod
    def create_bucket(self, name: str, region: str = "") -> NormalizedBucket: ...
    @abstractmethod
    def delete_bucket(self, name: str) -> None: ...
    @abstractmethod
    def list_objects(self, bucket: str, prefix: str = "") -> list[NormalizedObject]: ...
    @abstractmethod
    def upload_object(self, bucket: str, key: str, data: bytes, content_type: str = "") -> NormalizedObject: ...
    @abstractmethod
    def download_object(self, bucket: str, key: str) -> bytes: ...
    @abstractmethod
    def delete_object(self, bucket: str, key: str) -> None: ...
    def get_presigned_url(self, bucket: str, key: str, expires_seconds: int = 3600) -> str:
        raise NotImplementedError("presigned URLs not supported by this provider yet")
