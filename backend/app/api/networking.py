"""Networking segment API — VPCs/VNets, subnets, routes, firewall rules,
and Shared VPC management across AWS, Azure and GCP.

Unified model: network == VPC (AWS) == VNet (Azure) == VPC network (GCP).
Shared VPC: GCP host/service projects · AWS RAM sharing · Azure VNet peering.
All routes are tenant-scoped via the JWT; mutations require a non-viewer role
and are audit-logged."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..deps import get_current_user, require_write_role
from ..models import User
from ..schemas.networking import (NetworkCreate, SubnetCreate, RouteCreate,
                                  FirewallRuleCreate, SharedVpcAttach)
from ..services import network_service as svc
from ..services.cloud_account_service import get_account

router = APIRouter(prefix="/networking", tags=["networking"])

def _acct_or_404(db, user, account_id):
    acct = get_account(db, user.tenant_id, account_id)
    if not acct: raise HTTPException(404, "Cloud account not found")
    return acct

def _wrap(fn):
    try:
        return fn()
    except NotImplementedError as e:
        raise HTTPException(501, str(e))
    except Exception as e:
        raise HTTPException(400, f"{e}")

# --- networks ---
@router.get("/networks")
def list_networks(provider: str | None = None, account_id: str | None = None, region: str | None = None,
                  user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    networks, errors = svc.list_all_networks(db, user.tenant_id, provider, account_id, region)
    return {"networks": networks, "errors": errors, "tenant_id": user.tenant_id}

@router.get("/stats")
def networking_stats(provider: str | None = None, user: User = Depends(get_current_user),
                     db: Session = Depends(get_db)):
    networks, _ = svc.list_all_networks(db, user.tenant_id, provider)
    return svc.stats(networks)

@router.post("/networks")
def create_network(body: NetworkCreate, user: User = Depends(require_write_role), db: Session = Depends(get_db)):
    _acct_or_404(db, user, body.account_id)
    net = _wrap(lambda: svc.create_network(db, user.tenant_id, user.id, body.account_id, body.name, body.cidr, body.region))
    return net.to_dict()

@router.delete("/networks/{network_id:path}")
def delete_network(network_id: str, account_id: str, region: str | None = None,
                   user: User = Depends(require_write_role), db: Session = Depends(get_db)):
    _acct_or_404(db, user, account_id)
    _wrap(lambda: svc.delete_network(db, user.tenant_id, user.id, account_id, network_id, region))
    return {"ok": True, "deleted": network_id}

# --- subnets ---
@router.get("/subnets")
def list_subnets(network_id: str, account_id: str, region: str | None = None,
                 user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    _acct_or_404(db, user, account_id)
    _, subnets = _wrap(lambda: svc.list_subnets(db, user.tenant_id, account_id, network_id, region))
    return {"network_id": network_id, "subnets": subnets}

@router.post("/subnets")
def create_subnet(body: SubnetCreate, user: User = Depends(require_write_role), db: Session = Depends(get_db)):
    _acct_or_404(db, user, body.account_id)
    sub = _wrap(lambda: svc.create_subnet(db, user.tenant_id, user.id, body.account_id,
                                          body.network_id, body.name, body.cidr, body.region, body.az))
    return sub.to_dict()

@router.delete("/subnets/{subnet_id:path}")
def delete_subnet(subnet_id: str, account_id: str, region: str | None = None,
                  user: User = Depends(require_write_role), db: Session = Depends(get_db)):
    _acct_or_404(db, user, account_id)
    _wrap(lambda: svc.delete_subnet(db, user.tenant_id, user.id, account_id, subnet_id, region))
    return {"ok": True, "deleted": subnet_id}

# --- routes ---
@router.get("/routes")
def list_routes(network_id: str, account_id: str, region: str | None = None,
                user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    _acct_or_404(db, user, account_id)
    _, routes = _wrap(lambda: svc.list_routes(db, user.tenant_id, account_id, network_id, region))
    return {"network_id": network_id, "routes": routes}

@router.post("/routes")
def create_route(body: RouteCreate, user: User = Depends(require_write_role), db: Session = Depends(get_db)):
    _acct_or_404(db, user, body.account_id)
    route = _wrap(lambda: svc.create_route(db, user.tenant_id, user.id, body.account_id,
                                           body.network_id, body.destination, body.target, body.region or None))
    return route.to_dict()

# --- firewall / security groups ---
@router.get("/firewall-rules")
def list_firewall_rules(network_id: str, account_id: str, region: str | None = None,
                        user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    _acct_or_404(db, user, account_id)
    _, rules = _wrap(lambda: svc.list_firewall_rules(db, user.tenant_id, account_id, network_id, region))
    return {"network_id": network_id, "rules": rules}

@router.post("/firewall-rules")
def create_firewall_rule(body: FirewallRuleCreate, user: User = Depends(require_write_role), db: Session = Depends(get_db)):
    _acct_or_404(db, user, body.account_id)
    if body.direction not in ("ingress", "egress"):
        raise HTTPException(400, "direction must be ingress or egress")
    rule = _wrap(lambda: svc.create_firewall_rule(db, user.tenant_id, user.id, body.account_id, body))
    return rule.to_dict()

@router.delete("/firewall-rules/{rule_id:path}")
def delete_firewall_rule(rule_id: str, account_id: str, region: str | None = None,
                         user: User = Depends(require_write_role), db: Session = Depends(get_db)):
    _acct_or_404(db, user, account_id)
    _wrap(lambda: svc.delete_firewall_rule(db, user.tenant_id, user.id, account_id, rule_id, region))
    return {"ok": True, "deleted": rule_id}

# --- Shared VPC ---
@router.get("/shared-vpc")
def shared_vpc_status(network_id: str, account_id: str, region: str | None = None,
                      user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    _acct_or_404(db, user, account_id)
    _, status = _wrap(lambda: svc.shared_vpc_status(db, user.tenant_id, account_id, network_id, region))
    return status

@router.post("/shared-vpc/attach")
def attach_shared_vpc(body: SharedVpcAttach, user: User = Depends(require_write_role), db: Session = Depends(get_db)):
    _acct_or_404(db, user, body.account_id)
    return _wrap(lambda: svc.attach_shared_vpc(db, user.tenant_id, user.id, body.account_id,
                                               body.network_id, body.service_id, body.region or None))

@router.post("/shared-vpc/detach")
def detach_shared_vpc(body: SharedVpcAttach, user: User = Depends(require_write_role), db: Session = Depends(get_db)):
    _acct_or_404(db, user, body.account_id)
    return _wrap(lambda: svc.detach_shared_vpc(db, user.tenant_id, user.id, body.account_id,
                                               body.network_id, body.service_id, body.region or None))
