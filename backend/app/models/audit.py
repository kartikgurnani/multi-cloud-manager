import uuid
from sqlalchemy import Column, String, DateTime, ForeignKey, func, JSON
from ..database import Base

class AuditLog(Base):
    __tablename__ = "audit_logs"
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    tenant_id = Column(String, ForeignKey("tenants.id"), nullable=False, index=True)
    user_id = Column(String, nullable=True)
    action = Column(String, nullable=False)  # e.g. compute.start
    provider = Column(String, nullable=True)
    resource_id = Column(String, nullable=True)
    detail = Column(JSON, default=dict)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
