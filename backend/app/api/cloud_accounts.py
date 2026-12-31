from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..deps import get_current_user, require_write_role
from ..models import User
from ..schemas.cloud_account import CloudAccountCreate, CloudAccountOut
from ..services import cloud_account_service as svc

router = APIRouter(prefix="/cloud-accounts", tags=["cloud-accounts"])

@router.get("", response_model=list[CloudAccountOut])
def list_accounts(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return svc.list_accounts(db, user.tenant_id)

@router.post("", response_model=CloudAccountOut)
def create_account(body: CloudAccountCreate, user: User = Depends(require_write_role), db: Session = Depends(get_db)):
    return svc.create_account(db, user.tenant_id, body.provider, body.name,
                              body.credentials, body.default_region, body.regions)

@router.post("/{account_id}/test")
def test_account(account_id: str, user: User = Depends(require_write_role), db: Session = Depends(get_db)):
    acct = svc.get_account(db, user.tenant_id, account_id)
    if not acct:
        raise HTTPException(404, "Cloud account not found")
    try:
        ok = svc.test_account(db, acct)
    except (ValueError, RuntimeError):
        acct.status = "error"
        db.commit()
        raise HTTPException(400, "Connection failed. Verify the credentials, account scope, region, and provider permissions.")
    except Exception:
        acct.status = "error"
        db.commit()
        raise HTTPException(502, "The cloud provider could not be reached. Retry after checking provider availability.")
    return {"ok": ok, "status": acct.status}

@router.delete("/{account_id}")
def delete_account(account_id: str, user: User = Depends(require_write_role), db: Session = Depends(get_db)):
    acct = svc.get_account(db, user.tenant_id, account_id)
    if not acct:
        raise HTTPException(404, "Cloud account not found")
    db.delete(acct)
    db.commit()
    return {"deleted": account_id}
