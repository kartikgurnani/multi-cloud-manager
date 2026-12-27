from .base import ComputeProvider, NormalizedInstance
from .storage_base import StorageProvider, NormalizedBucket, NormalizedObject
from .aws import AwsComputeProvider
from .azure import AzureComputeProvider
from .gcp import GcpComputeProvider
from .aws_storage import AwsStorageProvider
from .azure_storage import AzureStorageProvider
from .gcp_storage import GcpStorageProvider
from ..security import decrypt_credentials

PROVIDERS = {"aws": AwsComputeProvider, "azure": AzureComputeProvider, "gcp": GcpComputeProvider}
STORAGE_PROVIDERS = {"aws": AwsStorageProvider, "azure": AzureStorageProvider, "gcp": GcpStorageProvider}

def get_provider(account) -> ComputeProvider:
    """Build the right adapter for a CloudAccount row (decrypts credentials in-memory only)."""
    cls = PROVIDERS[account.provider.value if hasattr(account.provider, "value") else str(account.provider)]
    return cls(account.id, decrypt_credentials(account.credentials_encrypted), account.default_region or "")

def get_storage_provider(account) -> StorageProvider:
    """Same CloudAccount + credential vault as Compute — storage is a segment, not a new connection."""
    cls = STORAGE_PROVIDERS[account.provider.value if hasattr(account.provider, "value") else str(account.provider)]
    return cls(account.id, decrypt_credentials(account.credentials_encrypted), account.default_region or "")
