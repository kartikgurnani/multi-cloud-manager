import uuid
from sqlalchemy import Column, DateTime, ForeignKey, JSON, String, func
from ..database import Base


class AsyncJob(Base):
    __tablename__ = "async_jobs"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    tenant_id = Column(String, ForeignKey("tenants.id"), nullable=False, index=True)
    user_id = Column(String, nullable=False, index=True)
    operation = Column(String(120), nullable=False)
    status = Column(String(20), nullable=False, default="queued", index=True)
    payload = Column(JSON, nullable=False, default=dict)
    result = Column(JSON, nullable=True)
    error = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
