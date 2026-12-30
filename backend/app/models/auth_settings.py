from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, func
from ..database import Base


class TenantAuthSettings(Base):
    """Optional authentication overrides for a tenant.

    No row means the deployment-wide ACCESS_TOKEN_EXPIRE_MINUTES value applies.
    """
    __tablename__ = "tenant_auth_settings"

    tenant_id = Column(String, ForeignKey("tenants.id", ondelete="CASCADE"), primary_key=True)
    session_timeout_minutes = Column(Integer, nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
