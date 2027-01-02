"""Compute Engine segment API — normalized VM inventory across supported clouds."""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from ..database import get_db
from ..deps import get_current_user, require_write_role
from ..models import User
from ..schemas.compute import InstanceCreate
from ..services import compute_service as svc
from ..services.cloud_account_service import get_account
from ..providers import get_provider, PROVIDERS

router = APIRouter(prefix="/compute", tags=["compute-engine"])

@router.get("/instances")
def list_instances(provider: str | None = None, account_id: str | None = None,
                   region: str | None = None, user: User = Depends(get_current_user),
                   db: Session = Depends(get_db)):
    instances, errors = svc.list_all_instances(db, user.tenant_id, provider, account_id, region)
    return {"instances": instances, "errors": errors, "tenant_id": user.tenant_id}

@router.get("/stats")
def compute_stats(provider: str | None = None, user: User = Depends(get_current_user),
                  db: Session = Depends(get_db)):
    instances, _ = svc.list_all_instances(db, user.tenant_id, provider)
    return svc.stats(instances)

@router.get("/instances/{instance_id}")
def get_instance(instance_id: str, account_id: str, region: str | None = None,
                 user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    acct = get_account(db, user.tenant_id, account_id)
    if not acct: raise HTTPException(404, "Cloud account not found")
    if acct.provider.value not in PROVIDERS: raise HTTPException(501, "Compute operations are not supported for this provider yet")
    try:
        return get_provider(acct).get_instance(instance_id, region).to_dict()
    except LookupError as exc:
        raise HTTPException(404, str(exc)) from exc

@router.post("/instances")
def create_instance(body: InstanceCreate, user: User = Depends(require_write_role), db: Session = Depends(get_db)):
    acct = get_account(db, user.tenant_id, body.account_id)
    if not acct: raise HTTPException(404, "Cloud account not found")
    if acct.provider.value not in PROVIDERS: raise HTTPException(501, "Compute operations are not supported for this provider yet")
    if not getattr(PROVIDERS[acct.provider.value], "supports_mutations", True):
        raise HTTPException(501, "Instance creation is not supported for this provider yet")
    inst = get_provider(acct).create_instance(region=body.region, name=body.name,
        size=body.size, image=body.image, tags=body.tags)
    svc._audit(db, user.tenant_id, user.id, "compute.create", acct.provider.value, inst.id, {"name": body.name})
    return inst.to_dict()

@router.post("/instances/{instance_id}/{action}")
def instance_action(instance_id: str, action: str, account_id: str, region: str | None = None,
                    user: User = Depends(require_write_role), db: Session = Depends(get_db)):
    if action not in ("start", "stop", "reboot", "delete"):
        raise HTTPException(400, "action must be start|stop|reboot|delete")
    acct = get_account(db, user.tenant_id, account_id)
    if not acct: raise HTTPException(404, "Cloud account not found")
    if acct.provider.value not in PROVIDERS: raise HTTPException(501, "Compute operations are not supported for this provider yet")
    if not getattr(PROVIDERS[acct.provider.value], "supports_mutations", True):
        raise HTTPException(501, "Instance lifecycle actions are not supported for this provider yet")
    acct = svc.act(db, user.tenant_id, user.id, account_id, instance_id, action, region)
    return {"ok": True, "action": action, "instance_id": instance_id, "provider": acct.provider.value}
