from .base import ComputeProvider, NormalizedInstance
from .aws import AwsComputeProvider
from .azure import AzureComputeProvider
from .gcp import GcpComputeProvider
from ..security import decrypt_credentials

PROVIDERS = {"aws": AwsComputeProvider, "azure": AzureComputeProvider, "gcp": GcpComputeProvider}

def get_provider(account) -> ComputeProvider:
    """Build the right adapter for a CloudAccount row (decrypts credentials in-memory only)."""
    cls = PROVIDERS[account.provider.value if hasattr(account.provider, "value") else str(account.provider)]
    return cls(account.id, decrypt_credentials(account.credentials_encrypted), account.default_region or "")
