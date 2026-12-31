from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import get_current_user
from ..models import User
from ..providers.cloudflare_edge import CloudflareEdgeProvider
from ..security import decrypt_credentials
from ..services.cloud_account_service import get_account

router = APIRouter(prefix="/edge", tags=["cloudflare-edge"])


def _provider(db: Session, tenant_id: str, account_id: str) -> CloudflareEdgeProvider:
    account = get_account(db, tenant_id, account_id)
    if not account:
        raise HTTPException(404, "Cloud account not found")
    if account.provider.value != "cloudflare":
        raise HTTPException(400, "Edge inventory is currently supported for Cloudflare accounts only")
    return CloudflareEdgeProvider(account.id, decrypt_credentials(account.credentials_encrypted))


@router.get("/zones")
def list_zones(
    account_id: str = Query(...),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    provider = _provider(db, user.tenant_id, account_id)
    try:
        return {"zones": provider.list_zones()}
    except ValueError:
        raise HTTPException(400, "Cloudflare rejected the credentials or account scope.")
    except Exception:
        raise HTTPException(502, "Cloudflare could not be reached. Retry after checking provider availability.")


@router.get("/dns-records")
def list_dns_records(
    account_id: str = Query(...),
    zone_id: str = Query(...),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    provider = _provider(db, user.tenant_id, account_id)
    try:
        return {"records": provider.list_dns_records(zone_id)}
    except ValueError:
        raise HTTPException(400, "A valid zone ID and Cloudflare account permissions are required.")
    except Exception:
        raise HTTPException(502, "Cloudflare could not be reached. Retry after checking provider availability.")
