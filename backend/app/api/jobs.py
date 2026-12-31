from datetime import datetime
from typing import Any
from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from ..database import get_db
from ..deps import get_current_user, require_write_role
from ..models import AsyncJob, User

router = APIRouter(prefix="/jobs", tags=["jobs"])


class JobCreate(BaseModel):
    operation: str = Field(min_length=3, max_length=120, pattern=r"^[a-zA-Z0-9_.:-]+$")
    payload: dict[str, Any] = Field(default_factory=dict)


class JobOut(BaseModel):
    id: str
    operation: str
    status: str
    payload: dict[str, Any]
    result: dict[str, Any] | None = None
    error: str | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None

    model_config = {"from_attributes": True}


@router.post("", response_model=JobOut, status_code=status.HTTP_202_ACCEPTED)
def enqueue_job(
    body: JobCreate,
    user: User = Depends(require_write_role),
    db: Session = Depends(get_db),
):
    """Persist a tenant-scoped job request for an external worker to claim."""
    job = AsyncJob(
        tenant_id=user.tenant_id,
        user_id=user.id,
        operation=body.operation,
        payload=body.payload,
        status="queued",
    )
    db.add(job)
    db.commit()
    db.refresh(job)
    return job


@router.get("", response_model=list[JobOut])
def list_jobs(
    limit: int = Query(default=50, ge=1, le=100),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return (
        db.query(AsyncJob)
        .filter(AsyncJob.tenant_id == user.tenant_id)
        .order_by(AsyncJob.created_at.desc())
        .limit(limit)
        .all()
    )


@router.get("/{job_id}", response_model=JobOut)
def get_job(
    job_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    job = (
        db.query(AsyncJob)
        .filter(AsyncJob.id == job_id, AsyncJob.tenant_id == user.tenant_id)
        .first()
    )
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")
    return job
