import enum, uuid
from sqlalchemy import Column, String, Text, DateTime, Enum, ForeignKey, func, JSON
from sqlalchemy.orm import relationship
from ..database import Base

class Provider(str, enum.Enum):
    aws = "aws"; azure = "azure"; gcp = "gcp"

class CloudAccount(Base):
    """A cloud account/connection owned by exactly one tenant. Credentials stored encrypted."""
    __tablename__ = "cloud_accounts"
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    tenant_id = Column(String, ForeignKey("tenants.id"), nullable=False, index=True)
    provider = Column(Enum(Provider), nullable=False, index=True)
    name = Column(String, nullable=False)
    credentials_encrypted = Column(Text, nullable=False)  # Fernet blob, never exposed via API
    default_region = Column(String, default="")
    regions = Column(JSON, default=list)
    status = Column(String, default="untested")  # untested | connected | error
    last_tested_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    tenant = relationship("Tenant", back_populates="cloud_accounts")
