import uuid
from sqlalchemy import Column, String, DateTime, func
from sqlalchemy.orm import relationship
from ..database import Base

class Tenant(Base):
    __tablename__ = "tenants"
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String, nullable=False)
    slug = Column(String, unique=True, index=True, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    users = relationship("User", back_populates="tenant", cascade="all, delete-orphan")
    cloud_accounts = relationship("CloudAccount", back_populates="tenant", cascade="all, delete-orphan")
