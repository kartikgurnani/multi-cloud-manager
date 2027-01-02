"""Support and case management API routes (tenant-scoped)."""
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import get_current_user, require_write_role
from ..models import User
from ..schemas.support_case import (
    SupportCaseCommentCreate,
    SupportCaseCommentOut,
    SupportCaseCreate,
    SupportCaseDetailOut,
    SupportCaseOut,
    SupportCaseStatsOut,
    SupportCaseUpdate,
)
from ..services import support_case_service as svc

router = APIRouter(prefix="/support/cases", tags=["support-cases"])


@router.get("/stats", response_model=SupportCaseStatsOut)
def case_stats(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return svc.get_stats(db, user.tenant_id)


@router.get("", response_model=list[SupportCaseOut])
def list_cases(
    status_filter: str | None = Query(default=None, alias="status"),
    severity: str | None = Query(default=None),
    provider: str | None = Query(default=None),
    limit: int = Query(default=100, ge=1, le=200),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return svc.list_cases(db, user.tenant_id, status_filter, severity, provider, limit)


@router.post("", response_model=SupportCaseOut, status_code=status.HTTP_201_CREATED)
def create_case(
    body: SupportCaseCreate,
    user: User = Depends(require_write_role),
    db: Session = Depends(get_db),
):
    try:
        return svc.create_case(db, user.tenant_id, user.id, body)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from None


@router.get("/{case_id}", response_model=SupportCaseDetailOut)
def get_case(
    case_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    case = svc.get_case(db, user.tenant_id, case_id)
    if case is None:
        raise HTTPException(status_code=404, detail="Support case not found")
    return case


@router.patch("/{case_id}", response_model=SupportCaseOut)
def update_case(
    case_id: str,
    body: SupportCaseUpdate,
    user: User = Depends(require_write_role),
    db: Session = Depends(get_db),
):
    case = svc.get_case(db, user.tenant_id, case_id)
    if case is None:
        raise HTTPException(status_code=404, detail="Support case not found")
    return svc.update_case(db, case, body)


@router.delete("/{case_id}")
def delete_case(
    case_id: str,
    user: User = Depends(require_write_role),
    db: Session = Depends(get_db),
):
    case = svc.get_case(db, user.tenant_id, case_id)
    if case is None:
        raise HTTPException(status_code=404, detail="Support case not found")
    svc.delete_case(db, case)
    return {"deleted": case_id}


@router.post("/{case_id}/comments", response_model=SupportCaseCommentOut, status_code=status.HTTP_201_CREATED)
def add_comment(
    case_id: str,
    body: SupportCaseCommentCreate,
    user: User = Depends(require_write_role),
    db: Session = Depends(get_db),
):
    case = svc.get_case(db, user.tenant_id, case_id)
    if case is None:
        raise HTTPException(status_code=404, detail="Support case not found")
    return svc.add_comment(db, case, user.id, user.email, body)
