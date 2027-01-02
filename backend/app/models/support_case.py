"""SQLAlchemy models for tenant-scoped support and case management."""
import uuid
from sqlalchemy import Boolean, Column, DateTime, ForeignKey, String, Text, func
from sqlalchemy.orm import relationship

from ..database import Base


class SupportCase(Base):
    __tablename__ = "support_cases"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    tenant_id = Column(String, ForeignKey("tenants.id"), nullable=False, index=True)
    created_by_user_id = Column(String, ForeignKey("users.id"), nullable=False, index=True)
    account_id = Column(String, ForeignKey("cloud_accounts.id"), nullable=True, index=True)
    provider = Column(String(40), nullable=False, default="platform", index=True)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False, default="")
    severity = Column(String(24), nullable=False, default="normal", index=True)
    status = Column(String(32), nullable=False, default="open", index=True)
    category = Column(String(32), nullable=False, default="technical", index=True)
    external_case_id = Column(String(120), nullable=True)
    resolution_summary = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    comments = relationship(
        "SupportCaseComment",
        back_populates="support_case",
        cascade="all, delete-orphan",
        order_by="SupportCaseComment.created_at.asc()",
    )


class SupportCaseComment(Base):
    __tablename__ = "support_case_comments"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    case_id = Column(String, ForeignKey("support_cases.id", ondelete="CASCADE"), nullable=False, index=True)
    tenant_id = Column(String, ForeignKey("tenants.id"), nullable=False, index=True)
    author_user_id = Column(String, ForeignKey("users.id"), nullable=False)
    author_email = Column(String(255), nullable=False)
    body = Column(Text, nullable=False)
    is_internal = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    support_case = relationship("SupportCase", back_populates="comments")
