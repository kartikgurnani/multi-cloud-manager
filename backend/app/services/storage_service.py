"""Storage segment service: fans out to every cloud account in the tenant,
normalises results, audits every mutation (mirrors compute_service)."""
from collections import Counter
from sqlalchemy.orm import Session
from ..models import AuditLog
from ..providers import get_storage_provider
from .cloud_account_service import list_accounts, get_account

def _audit(db, tenant_id, user_id, action, provider, resource_id, detail=None):
    db.add(AuditLog(tenant_id=tenant_id, user_id=user_id, action=action,
                    provider=provider, resource_id=resource_id, detail=detail or {}))
    db.commit()

def list_all_buckets(db, tenant_id, provider=None, account_id=None):
    accounts = list_accounts(db, tenant_id)
    if provider: accounts = [a for a in accounts if a.provider.value == provider]
    if account_id: accounts = [a for a in accounts if a.id == account_id]
    out, errors = [], []
    for acct in accounts:
        try:
            out += [b.to_dict() for b in get_storage_provider(acct).list_buckets()]
        except Exception as e:  # one bad account must not break the whole dashboard
            errors.append({"account_id": acct.id, "provider": acct.provider.value, "error": str(e)})
    return out, errors

def _resolve(db, tenant_id, account_id):
    acct = get_account(db, tenant_id, account_id)
    if not acct: return None, None
    return acct, get_storage_provider(acct)

def create_bucket(db, tenant_id, user_id, account_id, name, region=""):
    acct, prov = _resolve(db, tenant_id, account_id)
    if not acct: return None
    bucket = prov.create_bucket(name, region)
    _audit(db, tenant_id, user_id, "storage.bucket.create", acct.provider.value, bucket.name, {"region": region})
    return bucket

def delete_bucket(db, tenant_id, user_id, account_id, name):
    acct, prov = _resolve(db, tenant_id, account_id)
    if not acct: return None
    prov.delete_bucket(name)
    _audit(db, tenant_id, user_id, "storage.bucket.delete", acct.provider.value, name)
    return acct

def list_objects(db, tenant_id, account_id, bucket, prefix=""):
    acct, prov = _resolve(db, tenant_id, account_id)
    if not acct: return None, []
    return acct, [o.to_dict() for o in prov.list_objects(bucket, prefix)]

def upload_object(db, tenant_id, user_id, account_id, bucket, key, data, content_type=""):
    acct, prov = _resolve(db, tenant_id, account_id)
    if not acct: return None
    obj = prov.upload_object(bucket, key, data, content_type)
    _audit(db, tenant_id, user_id, "storage.object.upload", acct.provider.value, f"{bucket}/{key}", {"size": len(data)})
    return obj

def download_object(db, tenant_id, account_id, bucket, key):
    acct, prov = _resolve(db, tenant_id, account_id)
    if not acct: return None, b""
    return acct, prov.download_object(bucket, key)

def delete_object(db, tenant_id, user_id, account_id, bucket, key):
    acct, prov = _resolve(db, tenant_id, account_id)
    if not acct: return None
    prov.delete_object(bucket, key)
    _audit(db, tenant_id, user_id, "storage.object.delete", acct.provider.value, f"{bucket}/{key}")
    return acct

def presigned_url(db, tenant_id, account_id, bucket, key, expires_seconds=3600):
    acct, prov = _resolve(db, tenant_id, account_id)
    if not acct: return None, ""
    return acct, prov.get_presigned_url(bucket, key, expires_seconds)

def stats(buckets: list[dict]) -> dict:
    return {"total_buckets": len(buckets), "total_objects": None,
            "by_provider": dict(Counter(b["provider"] for b in buckets))}
