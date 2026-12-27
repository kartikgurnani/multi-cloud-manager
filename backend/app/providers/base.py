"""Provider adapter contract. Every cloud implements the same Compute interface;
the service layer never talks to a cloud SDK directly."""
from abc import ABC, abstractmethod
from dataclasses import dataclass, field

@dataclass
class NormalizedInstance:
    id: str; provider: str; account_id: str; name: str; status: str
    region: str = ""; zone: str = ""; size: str = ""
    public_ip: str = ""; private_ip: str = ""
    tags: dict = field(default_factory=dict)
    def to_dict(self): return self.__dict__.copy()

class ComputeProvider(ABC):
    """credentials: decrypted provider-specific dict for ONE cloud account."""
    def __init__(self, account_id: str, credentials: dict, default_region: str = ""):
        self.account_id = account_id
        self.credentials = credentials
        self.default_region = default_region

    @abstractmethod
    def test_connection(self) -> bool: ...
    @abstractmethod
    def list_instances(self, region: str | None = None) -> list[NormalizedInstance]: ...
    @abstractmethod
    def get_instance(self, instance_id: str, region: str | None = None) -> NormalizedInstance: ...
    @abstractmethod
    def start_instance(self, instance_id: str, region: str | None = None) -> None: ...
    @abstractmethod
    def stop_instance(self, instance_id: str, region: str | None = None) -> None: ...
    @abstractmethod
    def reboot_instance(self, instance_id: str, region: str | None = None) -> None: ...
    @abstractmethod
    def delete_instance(self, instance_id: str, region: str | None = None) -> None: ...
    def create_instance(self, **kwargs) -> NormalizedInstance:
        raise NotImplementedError("create_instance not implemented for this provider yet")
