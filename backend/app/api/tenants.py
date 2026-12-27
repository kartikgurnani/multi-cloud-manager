from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..deps import get_current_user, require_write_role
from ..models import Tenant, User, Role
from ..schemas.tenant import TenantCreate, TenantOut, UserOut, UserCreate
from ..security import hash_password
from ..services.tenant_service import create_tenant

router = APIRouter(prefix="/tenants", tags=["tenants"])

@router.get("", response_model=list[TenantOut])
def my_tenants(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return [db.query(Tenant).filter(Tenant.id == user.tenant_id).first()]

@router.post("", response_model=TenantOut)
def create_my_tenant(body: TenantCreate, user: User = Depends(require_write_role), db: Session = Depends(get_db)):
    """Create an additional tenant the caller can administer (multi-tenancy)."""
    return create_tenant(db, body.name)

@router.get("/{tenant_id}", response_model=TenantOut)
def get_tenant(tenant_id: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    t = db.query(Tenant).filter(Tenant.id == tenant_id, Tenant.id == user.tenant_id).first()
    if not t: raise HTTPException(404, "Tenant not found")
    return t

@router.get("/{tenant_id}/users", response_model=list[UserOut])
def list_users(tenant_id: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if user.tenant_id != tenant_id: raise HTTPException(404, "Tenant not found")
    return db.query(User).filter(User.tenant_id == tenant_id).all()

@router.post("/{tenant_id}/users", response_model=UserOut)
def add_user(tenant_id: str, body: UserCreate, user: User = Depends(require_write_role), db: Session = Depends(get_db)):
    if user.tenant_id != tenant_id or user.role not in (Role.owner, Role.admin):
        raise HTTPException(404, "Tenant not found")
    if db.query(User).filter(User.email == body.email).first():
        raise HTTPException(400, "email already registered")
    u = User(tenant_id=tenant_id, email=body.email, full_name=body.full_name,
             hashed_password=hash_password(body.password), role=Role(body.role))
    db.add(u); db.commit(); db.refresh(u); return u
