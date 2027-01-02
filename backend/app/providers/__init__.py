from .base import ComputeProvider, NormalizedInstance
from .storage_base import StorageProvider, NormalizedBucket, NormalizedObject
from .network_base import (NetworkProvider, NormalizedNetwork, NormalizedSubnet,
                           NormalizedRoute, NormalizedFirewallRule)
from .aws import AwsComputeProvider
from .azure import AzureComputeProvider
from .gcp import GcpComputeProvider
from .oci_compute import OciComputeProvider
from .digitalocean_compute import DigitalOceanComputeProvider
from .hetzner_compute import HetznerComputeProvider
from .alibaba_compute import AlibabaComputeProvider
from .aws_storage import AwsStorageProvider
from .azure_storage import AzureStorageProvider
from .gcp_storage import GcpStorageProvider
from .aws_network import AwsNetworkProvider
from .azure_network import AzureNetworkProvider
from .gcp_network import GcpNetworkProvider
from ..security import decrypt_credentials

PROVIDERS = {
    "aws": AwsComputeProvider,
    "azure": AzureComputeProvider,
    "gcp": GcpComputeProvider,
    "oci": OciComputeProvider,
    "digitalocean": DigitalOceanComputeProvider,
    "hetzner": HetznerComputeProvider,
}
PROVIDERS = {"aws": AwsComputeProvider, "azure": AzureComputeProvider, "gcp": GcpComputeProvider,
             "oci": OciComputeProvider, "digitalocean": DigitalOceanComputeProvider,
             "alibaba": AlibabaComputeProvider}
STORAGE_PROVIDERS = {"aws": AwsStorageProvider, "azure": AzureStorageProvider, "gcp": GcpStorageProvider}
NETWORK_PROVIDERS = {"aws": AwsNetworkProvider, "azure": AzureNetworkProvider, "gcp": GcpNetworkProvider}

def get_provider(account) -> ComputeProvider:
    """Build the right adapter for a CloudAccount row (decrypts credentials in-memory only)."""
    cls = PROVIDERS[account.provider.value if hasattr(account.provider, "value") else str(account.provider)]
    return cls(account.id, decrypt_credentials(account.credentials_encrypted), account.default_region or "")

def get_storage_provider(account) -> StorageProvider:
    """Same CloudAccount + credential vault as Compute — storage is a segment, not a new connection."""
    cls = STORAGE_PROVIDERS[account.provider.value if hasattr(account.provider, "value") else str(account.provider)]
    return cls(account.id, decrypt_credentials(account.credentials_encrypted), account.default_region or "")

def get_network_provider(account) -> NetworkProvider:
    """Same CloudAccount + credential vault — networking is a segment, not a new connection."""
    cls = NETWORK_PROVIDERS[account.provider.value if hasattr(account.provider, "value") else str(account.provider)]
    return cls(account.id, decrypt_credentials(account.credentials_encrypted), account.default_region or "")
