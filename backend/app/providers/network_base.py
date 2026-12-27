"""Networking adapter contract. Mirrors Compute/Storage: one ABC per segment,
normalised dataclasses, service layer never talks to a cloud SDK directly.

Unified model:
  Network  == AWS VPC == Azure VNet == GCP VPC network
  Subnet   == AWS subnet == Azure subnet == GCP subnetwork
  Route    == AWS route == Azure route (route table) == GCP route
  Firewall == AWS security group == Azure NSG == GCP firewall rule set

Shared VPC (the headline feature of this segment):
  GCP  — Shared VPC host project + service-project attachment
  AWS  — RAM sharing of a VPC/subnets (cross-account) + subnet association
  Azure— VNet peering (shared hub-spoke) as the equivalent construct
All three are exposed through the same attach/detach + status surface.
"""
from abc import ABC, abstractmethod
from dataclasses import dataclass, field

@dataclass
class NormalizedNetwork:
    id: str; provider: str; account_id: str; name: str
    cidr: str = ""; region: str = ""
    shared: bool = False            # is this a shared/host network?
    shared_with: list = field(default_factory=list)  # service projects/accounts/subscriptions attached
    tags: dict = field(default_factory=dict)
    def to_dict(self): return self.__dict__.copy()

@dataclass
class NormalizedSubnet:
    id: str; provider: str; account_id: str; name: str; network_id: str
    cidr: str = ""; region: str = ""; az: str = ""; shared: bool = False
    def to_dict(self): return self.__dict__.copy()

@dataclass
class NormalizedRoute:
    id: str; provider: str; account_id: str; network_id: str
    destination: str = ""; target: str = ""; next_hop: str = ""
    def to_dict(self): return self.__dict__.copy()

@dataclass
class NormalizedFirewallRule:
    id: str; provider: str; account_id: str; name: str
    network_id: str = ""; direction: str = "ingress"   # ingress | egress
    protocol: str = "tcp"; port_range: str = ""
    source: str = ""; destination: str = ""; action: str = "allow"
    priority: int | None = None
    def to_dict(self): return self.__dict__.copy()

class NetworkProvider(ABC):
    """credentials: decrypted provider-specific dict for ONE cloud account.
    Reuses the same CloudAccount credentials as Compute/Storage."""
    def __init__(self, account_id: str, credentials: dict, default_region: str = ""):
        self.account_id = account_id
        self.credentials = credentials
        self.default_region = default_region

    # --- networks ---
    @abstractmethod
    def list_networks(self, region: str | None = None) -> list[NormalizedNetwork]: ...
    @abstractmethod
    def create_network(self, name: str, cidr: str = "", region: str = "") -> NormalizedNetwork: ...
    @abstractmethod
    def delete_network(self, network_id: str, region: str | None = None) -> None: ...

    # --- subnets ---
    @abstractmethod
    def list_subnets(self, network_id: str, region: str | None = None) -> list[NormalizedSubnet]: ...
    @abstractmethod
    def create_subnet(self, network_id: str, name: str, cidr: str, region: str = "", az: str = "") -> NormalizedSubnet: ...
    @abstractmethod
    def delete_subnet(self, subnet_id: str, region: str | None = None) -> None: ...

    # --- routes ---
    @abstractmethod
    def list_routes(self, network_id: str, region: str | None = None) -> list[NormalizedRoute]: ...
    def create_route(self, network_id: str, destination: str, target: str, region: str | None = None) -> NormalizedRoute:
        raise NotImplementedError("create_route not implemented for this provider yet")

    # --- firewall / security groups ---
    @abstractmethod
    def list_firewall_rules(self, network_id: str, region: str | None = None) -> list[NormalizedFirewallRule]: ...
    @abstractmethod
    def create_firewall_rule(self, network_id: str, name: str, direction: str, protocol: str,
                             port_range: str, source: str, region: str | None = None,
                             action: str = "allow", priority: int | None = None) -> NormalizedFirewallRule: ...
    @abstractmethod
    def delete_firewall_rule(self, rule_id: str, region: str | None = None) -> None: ...

    # --- Shared VPC ---
    @abstractmethod
    def get_shared_vpc_status(self, network_id: str, region: str | None = None) -> dict: ...
    @abstractmethod
    def attach_shared_vpc(self, network_id: str, service_id: str, region: str | None = None) -> dict: ...
    @abstractmethod
    def detach_shared_vpc(self, network_id: str, service_id: str, region: str | None = None) -> dict: ...
