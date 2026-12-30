from sqlalchemy.orm import Session

from ..config import settings
from ..models.auth_settings import TenantAuthSettings

SESSION_TIMEOUT_OPTIONS = (15, 30, 60, 120, 240, 480, 720, 1440)


def get_session_timeout(db: Session, tenant_id: str) -> tuple[int, str]:
    """Return the effective timeout in minutes and its source."""
    override = db.get(TenantAuthSettings, tenant_id)
    if override is not None:
        return override.session_timeout_minutes, "tenant"
    return settings.access_token_expire_minutes, "deployment"


def set_session_timeout(db: Session, tenant_id: str, minutes: int) -> TenantAuthSettings:
    """Create or update a tenant's session timeout override."""
    override = db.get(TenantAuthSettings, tenant_id)
    if override is None:
        override = TenantAuthSettings(tenant_id=tenant_id, session_timeout_minutes=minutes)
        db.add(override)
    else:
        override.session_timeout_minutes = minutes
    db.commit()
    db.refresh(override)
    return override
