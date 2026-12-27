"""Storage segment API — S3 buckets, Azure Blob containers, GCS buckets.

Unified model: bucket == S3 bucket == Azure container (account/container) == GCS bucket.
All routes are tenant-scoped via the JWT; mutations require a non-viewer role and
are audit-logged."""
from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile
from fastapi.responses import Response
from sqlalchemy.orm import Session
from ..database import get_db
from ..deps import get_current_user, require_write_role
from ..models import User
from ..schemas.storage import BucketCreate, ObjectUploadText
from ..services import storage_service as svc

router = APIRouter(prefix="/storage", tags=["storage"])

def _acct_or_404(db, user, account_id):
    from ..services.cloud_account_service import get_account
    acct = get_account(db, user.tenant_id, account_id)
    if not acct: raise HTTPException(404, "Cloud account not found")
    return acct

@router.get("/buckets")
def list_buckets(provider: str | None = None, account_id: str | None = None,
                 user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    buckets, errors = svc.list_all_buckets(db, user.tenant_id, provider, account_id)
    return {"buckets": buckets, "errors": errors, "tenant_id": user.tenant_id}

@router.get("/stats")
def storage_stats(provider: str | None = None, user: User = Depends(get_current_user),
                  db: Session = Depends(get_db)):
    buckets, _ = svc.list_all_buckets(db, user.tenant_id, provider)
    return svc.stats(buckets)

@router.post("/buckets")
def create_bucket(body: BucketCreate, user: User = Depends(require_write_role), db: Session = Depends(get_db)):
    _acct_or_404(db, user, body.account_id)
    try:
        bucket = svc.create_bucket(db, user.tenant_id, user.id, body.account_id, body.name, body.region)
    except Exception as e:
        raise HTTPException(400, f"Create bucket failed: {e}")
    return bucket.to_dict()

@router.delete("/buckets/{bucket_name:path}")
def delete_bucket(bucket_name: str, account_id: str, user: User = Depends(require_write_role), db: Session = Depends(get_db)):
    _acct_or_404(db, user, account_id)
    try:
        svc.delete_bucket(db, user.tenant_id, user.id, account_id, bucket_name)
    except Exception as e:
        raise HTTPException(400, f"Delete bucket failed: {e}")
    return {"ok": True, "deleted": bucket_name}

@router.get("/objects")
def list_objects(bucket: str, account_id: str, prefix: str = "",
                 user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    _acct_or_404(db, user, account_id)
    try:
        _, objects = svc.list_objects(db, user.tenant_id, account_id, bucket, prefix)
    except Exception as e:
        raise HTTPException(400, f"List objects failed: {e}")
    return {"bucket": bucket, "objects": objects}

@router.post("/objects/text")
def upload_text(body: ObjectUploadText, user: User = Depends(require_write_role), db: Session = Depends(get_db)):
    _acct_or_404(db, user, body.account_id)
    try:
        obj = svc.upload_object(db, user.tenant_id, user.id, body.account_id, body.bucket,
                                body.key, body.content.encode(), body.content_type)
    except Exception as e:
        raise HTTPException(400, f"Upload failed: {e}")
    return obj.to_dict()

@router.post("/objects/upload")
async def upload_file(account_id: str = Form(...), bucket: str = Form(...), key: str | None = Form(None),
                      file: UploadFile = File(...), user: User = Depends(require_write_role),
                      db: Session = Depends(get_db)):
    _acct_or_404(db, user, account_id)
    data = await file.read()
    try:
        obj = svc.upload_object(db, user.tenant_id, user.id, account_id, bucket,
                                key or file.filename or "upload", data, file.content_type or "")
    except Exception as e:
        raise HTTPException(400, f"Upload failed: {e}")
    return obj.to_dict()

@router.get("/objects/download")
def download_object(bucket: str, key: str, account_id: str,
                    user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    _acct_or_404(db, user, account_id)
    try:
        _, data = svc.download_object(db, user.tenant_id, account_id, bucket, key)
    except Exception as e:
        raise HTTPException(400, f"Download failed: {e}")
    return Response(content=data, media_type="application/octet-stream",
                    headers={"Content-Disposition": f'attachment; filename="{key.split("/")[-1]}"'})

@router.get("/objects/url")
def presigned_url(bucket: str, key: str, account_id: str, expires_seconds: int = Query(3600, ge=60, le=604800),
                  user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    _acct_or_404(db, user, account_id)
    try:
        _, url = svc.presigned_url(db, user.tenant_id, account_id, bucket, key, expires_seconds)
    except Exception as e:
        raise HTTPException(400, f"Presigned URL failed: {e}")
    return {"url": url, "expires_seconds": expires_seconds}

@router.delete("/objects")
def delete_object(bucket: str, key: str, account_id: str,
                  user: User = Depends(require_write_role), db: Session = Depends(get_db)):
    _acct_or_404(db, user, account_id)
    try:
        svc.delete_object(db, user.tenant_id, user.id, account_id, bucket, key)
    except Exception as e:
        raise HTTPException(400, f"Delete object failed: {e}")
    return {"ok": True, "deleted": f"{bucket}/{key}"}
