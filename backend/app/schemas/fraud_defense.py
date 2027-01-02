"""Pydantic schemas for Google Cloud Platform Fraud Defense."""
from typing import Any, Literal

from pydantic import BaseModel, Field

AnnotationType = Literal["LEGITIMATE", "FRAUDULENT", "PASSWORD_CORRECT", "PASSWORD_INCORRECT"]


class FraudDefenseKeyOut(BaseModel):
    name: str
    key_id: str
    display_name: str
    platform: str
    create_time: str = ""
    labels: dict[str, str] = Field(default_factory=dict)


class FraudDefenseAssessmentCreate(BaseModel):
    account_id: str = Field(min_length=1)
    site_key: str = Field(min_length=8, max_length=128)
    token: str = Field(min_length=1, max_length=8192)
    expected_action: str = Field(min_length=1, max_length=128)
    user_ip_address: str | None = Field(default=None, max_length=64)
    user_agent: str | None = Field(default=None, max_length=512)
    hashed_account_id: str | None = Field(default=None, max_length=256)


class FraudDefenseAssessmentOut(BaseModel):
    name: str
    valid: bool
    invalid_reason: str = ""
    action: str = ""
    score: float
    reasons: list[str] = Field(default_factory=list)
    extended_verdict_reasons: list[str] = Field(default_factory=list)


class FraudDefenseAnnotationCreate(BaseModel):
    account_id: str = Field(min_length=1)
    assessment_name: str = Field(min_length=1, max_length=512)
    annotation: AnnotationType
    reasons: list[str] = Field(default_factory=list)
    hashed_account_id: str | None = Field(default=None, max_length=256)


class FraudDefenseAnnotationOut(BaseModel):
    annotated: bool
    name: str
    annotation: str


class FraudDefenseMetricsOut(BaseModel):
    name: str
    key_id: str
    start_time: str = ""
    score_metrics: list[dict[str, Any]] = Field(default_factory=list)
    challenge_metrics: list[dict[str, Any]] = Field(default_factory=list)
