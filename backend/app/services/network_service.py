"""Networking segment service: tenant-scoped fan-out to every cloud account,
normalised results, audit log for every mutation (mirrors compute/storage)."""
from collections import Counter
from sqlalchemy.orm import Session
from ..models import AuditLog
from ..providers import get_network_provider
from .cloud_account_service import list_accounts, get_account

def _audit(db, tenant_id, user_id, action, provider, resource_id, detail=None):
    db.add(AuditLog(tenant_id=tenant_id, user_id=user_id, action=action,
                    provider=provider, resource_id=resource_id, detail=detail or {}))
    db.commit()

def list_all_networks(db, tenant_id, provider=None, account_id=None, region=None):
    accounts = list_accounts(db, tenant_id)
    if provider: accounts = [a for a in accounts if a.provider.value == provider]
    if account_id: accounts = [a for a in accounts if a.id == account_id]
    out, errors = [], []
    for acct in accounts:
        try:
            out += [n.to_dict() for n in get_network_provider(acct).list_networks(region)]
        except Exception as e:  # one bad account must not break the dashboard
            errors.append({"account_id": acct.id, "provider": acct.provider.value, "error": str(e)})
    return out, errors

def _resolve(db, tenant_id, account_id):
    acct = get_account(db, tenant_id, account_id)
    if not acct: return None, None
    return acct, get_network_provider(acct)

def create_network(db, tenant_id, user_id, account_id, name, cidr="", region=""):
    acct, prov = _resolve(db, tenant_id, account_id)
    if not acct: return None
    net = prov.create_network(name, cidr, region)
    _audit(db, tenant_id, user_id, "network.create", acct.provider.value, net.id, {"name": name, "cidr": cidr})
    return net

def delete_network(db, tenant_id, user_id, account_id, network_id, region=None):
    acct, prov = _resolve(db, tenant_id, account_id)
    if not acct: return None
    prov.delete_network(network_id, region)
    _audit(db, tenant_id, user_id, "network.delete", acct.provider.value, network_id)
    return acct

def list_subnets(db, tenant_id, account_id, network_id, region=None):
    acct, prov = _resolve(db, tenant_id, account_id)
    if not acct: return None, []
    return acct, [s.to_dict() for s in prov.list_subnets(network_id, region)]

def create_subnet(db, tenant_id, user_id, account_id, network_id, name, cidr, region="", az=""):
    acct, prov = _resolve(db, tenant_id, account_id)
    if not acct: return None
    sub = prov.create_subnet(network_id, name, cidr, region, az)
    _audit(db, tenant_id, user_id, "network.subnet.create", acct.provider.value, sub.id, {"cidr": cidr})
    return sub

def delete_subnet(db, tenant_id, user_id, account_id, subnet_id, region=None):
    acct, prov = _resolve(db, tenant_id, account_id)
    if not acct: return None
    prov.delete_subnet(subnet_id, region)
    _audit(db, tenant_id, user_id, "network.subnet.delete", acct.provider.value, subnet_id)
    return acct

def list_routes(db, tenant_id, account_id, network_id, region=None):
    acct, prov = _resolve(db, tenant_id, account_id)
    if not acct: return None, []
    return acct, [r.to_dict() for r in prov.list_routes(network_id, region)]

def create_route(db, tenant_id, user_id, account_id, network_id, destination, target, region=None):
    acct, prov = _resolve(db, tenant_id, account_id)
    if not acct: return None
    route = prov.create_route(network_id, destination, target, region)
    _audit(db, tenant_id, user_id, "network.route.create", acct.provider.value, route.id,
           {"destination": destination, "target": target})
    return route

def list_firewall_rules(db, tenant_id, account_id, network_id, region=None):
    acct, prov = _resolve(db, tenant_id, account_id)
    if not acct: return None, []
    return acct, [r.to_dict() for r in prov.list_firewall_rules(network_id, region)]

def create_firewall_rule(db, tenant_id, user_id, account_id, body):
    acct, prov = _resolve(db, tenant_id, account_id)
    if not acct: return None
    rule = prov.create_firewall_rule(body.network_id, body.name, body.direction, body.protocol,
                                     body.port_range, body.source, body.region or None,
                                     body.action, body.priority)
    _audit(db, tenant_id, user_id, "network.firewall.create", acct.provider.value, rule.id,
           {"name": body.name, "direction": body.direction, "protocol": body.protocol})
    return rule

def delete_firewall_rule(db, tenant_id, user_id, account_id, rule_id, region=None):
    acct, prov = _resolve(db, tenant_id, account_id)
    if not acct: return None
    prov.delete_firewall_rule(rule_id, region)
    _audit(db, tenant_id, user_id, "network.firewall.delete", acct.provider.value, rule_id)
    return acct

def shared_vpc_status(db, tenant_id, account_id, network_id, region=None):
    acct, prov = _resolve(db, tenant_id, account_id)
    if not acct: return None, {}
    return acct, prov.get_shared_vpc_status(network_id, region)

def attach_shared_vpc(db, tenant_id, user_id, account_id, network_id, service_id, region=None):
    acct, prov = _resolve(db, tenant_id, account_id)
    if not acct: return None
    status = prov.attach_shared_vpc(network_id, service_id, region)
    _audit(db, tenant_id, user_id, "network.shared_vpc.attach", acct.provider.value, network_id,
           {"service_id": service_id, "mode": status.get("mode")})
    return status

def detach_shared_vpc(db, tenant_id, user_id, account_id, network_id, service_id, region=None):
    acct, prov = _resolve(db, tenant_id, account_id)
    if not acct: return None
    status = prov.detach_shared_vpc(network_id, service_id, region)
    _audit(db, tenant_id, user_id, "network.shared_vpc.detach", acct.provider.value, network_id,
           {"service_id": service_id, "mode": status.get("mode")})
    return status

def stats(networks: list[dict]) -> dict:
    return {"total_networks": len(networks),
            "shared_networks": sum(1 for n in networks if n.get("shared")),
            "by_provider": dict(Counter(n["provider"] for n in networks))}
