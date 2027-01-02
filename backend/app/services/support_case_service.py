"""Tenant-scoped service layer for support and case management."""
from sqlalchemy.orm import Session

from ..models import CloudAccount, SupportCase, SupportCaseComment
from ..schemas.support_case import (
    SupportCaseCommentCreate,
    SupportCaseCreate,
    SupportCaseStatsOut,
    SupportCaseUpdate,
)


def _validate_account_ownership(db: Session, tenant_id: str, account_id: str | None) -> None:
    if not account_id:
        return
    acct = (
        db.query(CloudAccount)
        .filter(CloudAccount.id == account_id, CloudAccount.tenant_id == tenant_id)
        .first()
    )
    if acct is None:
        raise ValueError("Referenced cloud account does not belong to this tenant.")


def create_case(db: Session, tenant_id: str, user_id: str, body: SupportCaseCreate) -> SupportCase:
    _validate_account_ownership(db, tenant_id, body.account_id)
    case = SupportCase(
        tenant_id=tenant_id,
        created_by_user_id=user_id,
        account_id=body.account_id,
        provider=body.provider.strip().lower(),
        title=body.title.strip(),
        description=body.description.strip(),
        severity=body.severity,
        category=body.category,
        external_case_id=body.external_case_id.strip() if body.external_case_id else None,
        status="open",
    )
    db.add(case)
    db.commit()
    db.refresh(case)
    return case


def list_cases(
    db: Session,
    tenant_id: str,
    status: str | None = None,
    severity: str | None = None,
    provider: str | None = None,
    limit: int = 100,
) -> list[SupportCase]:
    query = db.query(SupportCase).filter(SupportCase.tenant_id == tenant_id)
    if status:
        query = query.filter(SupportCase.status == status.strip().lower())
    if severity:
        query = query.filter(SupportCase.severity == severity.strip().lower())
    if provider:
        query = query.filter(SupportCase.provider == provider.strip().lower())
    return query.order_by(SupportCase.updated_at.desc(), SupportCase.created_at.desc()).limit(limit).all()


def get_case(db: Session, tenant_id: str, case_id: str) -> SupportCase | None:
    return (
        db.query(SupportCase)
        .filter(SupportCase.id == case_id, SupportCase.tenant_id == tenant_id)
        .first()
    )


def update_case(db: Session, case: SupportCase, body: SupportCaseUpdate) -> SupportCase:
    data = body.model_dump(exclude_unset=True)
    for field, value in data.items():
        if isinstance(value, str):
            value = value.strip()
        setattr(case, field, value)
    db.commit()
    db.refresh(case)
    return case


def delete_case(db: Session, case: SupportCase) -> None:
    db.delete(case)
    db.commit()


def add_comment(
    db: Session,
    case: SupportCase,
    user_id: str,
    user_email: str,
    body: SupportCaseCommentCreate,
) -> SupportCaseComment:
    comment = SupportCaseComment(
        case_id=case.id,
        tenant_id=case.tenant_id,
        author_user_id=user_id,
        author_email=user_email,
        body=body.body.strip(),
        is_internal=body.is_internal,
    )
    db.add(comment)
    db.commit()
    db.refresh(comment)
    return comment


def get_stats(db: Session, tenant_id: str) -> SupportCaseStatsOut:
    cases = db.query(SupportCase).filter(SupportCase.tenant_id == tenant_id).all()
    counts = {
        "open": 0,
        "in_progress": 0,
        "pending_customer": 0,
        "resolved": 0,
        "closed": 0,
    }
    by_severity: dict[str, int] = {}
    by_provider: dict[str, int] = {}
    for item in cases:
        if item.status in counts:
            counts[item.status] += 1
        by_severity[item.severity] = by_severity.get(item.severity, 0) + 1
        by_provider[item.provider] = by_provider.get(item.provider, 0) + 1
    return SupportCaseStatsOut(
        total=len(cases),
        open=counts["open"],
        in_progress=counts["in_progress"],
        pending_customer=counts["pending_customer"],
        resolved=counts["resolved"],
        closed=counts["closed"],
        by_severity=by_severity,
        by_provider=by_provider,
    )
