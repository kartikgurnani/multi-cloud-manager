"""Pydantic schemas for support and case management."""
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

CaseSeverity = Literal["low", "normal", "high", "urgent", "critical"]
CaseStatus = Literal["open", "in_progress", "pending_customer", "resolved", "closed"]
CaseCategory = Literal["technical", "billing", "security", "quota", "account"]


class SupportCaseCreate(BaseModel):
    title: str = Field(min_length=3, max_length=200)
    description: str = Field(min_length=1, max_length=10000)
    severity: CaseSeverity = "normal"
    category: CaseCategory = "technical"
    provider: str = Field(default="platform", min_length=1, max_length=40)
    account_id: str | None = None
    external_case_id: str | None = Field(default=None, max_length=120)


class SupportCaseUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=3, max_length=200)
    description: str | None = Field(default=None, min_length=1, max_length=10000)
    severity: CaseSeverity | None = None
    status: CaseStatus | None = None
    category: CaseCategory | None = None
    external_case_id: str | None = Field(default=None, max_length=120)
    resolution_summary: str | None = Field(default=None, max_length=5000)


class SupportCaseCommentCreate(BaseModel):
    body: str = Field(min_length=1, max_length=5000)
    is_internal: bool = False


class SupportCaseCommentOut(BaseModel):
    id: str
    case_id: str
    author_user_id: str
    author_email: str
    body: str
    is_internal: bool
    created_at: datetime | None = None

    model_config = {"from_attributes": True}


class SupportCaseOut(BaseModel):
    id: str
    tenant_id: str
    created_by_user_id: str
    account_id: str | None = None
    provider: str
    title: str
    description: str
    severity: str
    status: str
    category: str
    external_case_id: str | None = None
    resolution_summary: str | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None

    model_config = {"from_attributes": True}


class SupportCaseDetailOut(SupportCaseOut):
    comments: list[SupportCaseCommentOut] = Field(default_factory=list)


class SupportCaseStatsOut(BaseModel):
    total: int
    open: int
    in_progress: int
    pending_customer: int
    resolved: int
    closed: int
    by_severity: dict[str, int]
    by_provider: dict[str, int]
