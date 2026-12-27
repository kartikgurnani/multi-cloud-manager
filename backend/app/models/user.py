import enum, uuid
from sqlalchemy import Column, String, DateTime, Enum, ForeignKey, func
from sqlalchemy.orm import relationship
from ..database import Base

class Role(str, enum.Enum):
    owner = "owner"; admin = "admin"; member = "member"; viewer = "viewer"

class User(Base):
    __tablename__ = "users"
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    tenant_id = Column(String, ForeignKey("tenants.id"), nullable=False, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    full_name = Column(String, default="")
    hashed_password = Column(String, nullable=False)
    role = Column(Enum(Role), default=Role.member, nullable=False)
    # "password" for email/password accounts; google|entra|okta|cisco for SAML SSO users
    auth_provider = Column(String, default="password", nullable=False)
    is_active = Column(String, default="true")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    tenant = relationship("Tenant", back_populates="users")
