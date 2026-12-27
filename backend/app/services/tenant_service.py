import re
from sqlalchemy.orm import Session
from ..models import Tenant, User, Role
from ..security import hash_password

def slugify(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-") or "tenant"

def create_tenant(db: Session, name: str) -> Tenant:
    slug, i = slugify(name), 1
    while db.query(Tenant).filter(Tenant.slug == slug).first():
        i += 1; slug = f"{slugify(name)}-{i}"
    t = Tenant(name=name, slug=slug); db.add(t); db.commit(); db.refresh(t); return t

def register_user(db: Session, email: str, password: str, full_name: str = ""):
    """Creates a user AND their personal tenant (they become its owner)."""
    if db.query(User).filter(User.email == email).first():
        raise ValueError("email already registered")
    tenant = create_tenant(db, full_name or email.split("@")[0])
    user = User(tenant_id=tenant.id, email=email, full_name=full_name,
                hashed_password=hash_password(password), role=Role.owner)
    db.add(user); db.commit(); db.refresh(user); return user

def get_tenant_for_user(db: Session, tenant_id: str, user) -> Tenant | None:
    """Tenant isolation: only members of the tenant can see it (404 otherwise)."""
    if user.tenant_id != tenant_id and user.role != Role.owner:
        return None
    return db.query(Tenant).filter(Tenant.id == tenant_id).first()
