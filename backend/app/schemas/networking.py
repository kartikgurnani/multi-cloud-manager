from pydantic import BaseModel

class NetworkCreate(BaseModel):
    account_id: str
    name: str
    cidr: str = ""
    region: str = ""

class SubnetCreate(BaseModel):
    account_id: str
    network_id: str
    name: str
    cidr: str
    region: str = ""
    az: str = ""

class RouteCreate(BaseModel):
    account_id: str
    network_id: str
    destination: str
    target: str
    region: str = ""

class FirewallRuleCreate(BaseModel):
    account_id: str
    network_id: str
    name: str
    direction: str = "ingress"   # ingress | egress
    protocol: str = "tcp"
    port_range: str = ""
    source: str = "0.0.0.0/0"
    action: str = "allow"
    priority: int | None = None
    region: str = ""

class SharedVpcAttach(BaseModel):
    account_id: str
    network_id: str
    service_id: str  # GCP: service project id · AWS: account id · Azure: remote VNet ARM id or RG/vnet
    region: str = ""
