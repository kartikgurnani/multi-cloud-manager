"""Compute Engine segment service: fans out to every cloud account in the tenant,
normalises results, and writes an audit row for every mutation."""
from collections import Counter
from sqlalchemy.orm import Session
from ..models import AuditLog
from ..providers import get_provider, PROVIDERS
from .cloud_account_service import list_accounts, get_account

def _audit(db, tenant_id, user_id, action, provider, resource_id, detail=None):
    db.add(AuditLog(tenant_id=tenant_id, user_id=user_id, action=action,
                    provider=provider, resource_id=resource_id, detail=detail or {}))
    db.commit()

def list_all_instances(db, tenant_id, provider=None, account_id=None, region=None):
    accounts = list_accounts(db, tenant_id)
    if provider: accounts = [a for a in accounts if a.provider.value == provider]
    if account_id: accounts = [a for a in accounts if a.id == account_id]
    out, errors = [], []
    for acct in accounts:
        provider_name = acct.provider.value if hasattr(acct.provider, "value") else str(acct.provider)
        if provider_name not in PROVIDERS:
            continue  # Account onboarding may precede that provider's compute adapter.
        try:
            out += [i.to_dict() for i in get_provider(acct).list_instances(region)]
        except Exception as e:  # one bad account must not break the whole dashboard
            errors.append({"account_id": acct.id, "provider": acct.provider.value, "error": str(e)})
    return out, errors

def act(db, tenant_id, user_id, account_id, instance_id, action, region=None):
    acct = get_account(db, tenant_id, account_id)
    if not acct: return None
    prov = get_provider(acct)
    fn = {"start": prov.start_instance, "stop": prov.stop_instance,
          "reboot": prov.reboot_instance, "delete": prov.delete_instance}[action]
    fn(instance_id, region)
    _audit(db, tenant_id, user_id, f"compute.{action}", acct.provider.value, instance_id, {"region": region or ""})
    return acct

def stats(instances: list[dict]) -> dict:
    return {"total": len(instances),
            "running": sum(1 for i in instances if i["status"] == "running"),
            "stopped": sum(1 for i in instances if i["status"] == "stopped"),
            "by_provider": dict(Counter(i["provider"] for i in instances)),
            "by_region": dict(Counter(i["region"] for i in instances))}
