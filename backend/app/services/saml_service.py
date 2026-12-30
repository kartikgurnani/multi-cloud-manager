"""SAML login service: validates assertions via python3-saml, then does
just-in-time (JIT) provisioning against the existing tenant model:

- Existing user (matched by email)  -> sign in as that user.
- New user, email domain maps to a tenant via SAML_DEFAULT_TENANT_ID
  (or the first tenant when unset)   -> created as `member` in that tenant.
- New user, no tenant mapping        -> a personal tenant is created and
  the user becomes its `owner` (same behaviour as password registration).

Either way the result is the app's normal JWT (sub/tenant_id/role), so every
protected action behaves identically for password and SAML sessions.
"""
import os
from sqlalchemy.orm import Session
from ..models import User, Role
from ..security import create_access_token, hash_password
from ..services.auth_settings import get_session_timeout
from ..services.tenant_service import create_tenant
from . import saml_providers

# Attribute names tried, in order, for email / display name / NameID.
EMAIL_ATTRS = ["email", "mail", "emailaddress", "EmailAddress", "http://schemas.xmlsoap.org/ws/2005/05/identity/claims/emailaddress"]
NAME_ATTRS = ["name", "displayName", "DisplayName", "cn", "http://schemas.xmlsoap.org/ws/2005/05/identity/claims/name"]
FIRST_ATTRS = ["firstName", "givenName", "http://schemas.xmlsoap.org/ws/2005/05/identity/claims/givenname"]
LAST_ATTRS = ["lastName", "sn", "surname", "http://schemas.xmlsoap.org/ws/2005/05/identity/claims/surname"]

def _first(attrs: dict, keys: list[str]) -> str:
    lower = {k.lower(): v for k, v in attrs.items()}
    for k in keys:
        v = lower.get(k.lower())
        if v:
            return v[0] if isinstance(v, list) else str(v)
    return ""

def build_auth_request(provider: str, relay_state: str = "") -> tuple[str, str]:
    """Returns (redirect_url, request_id). Raises ValueError for unknown provider."""
    from onelogin.saml2.auth import OneLogin_Saml2_Auth
    settings = saml_providers.get_settings(provider)
    # OneLogin_Saml2_Auth(request_data, old_settings): request_data is first.
    auth = OneLogin_Saml2_Auth({}, settings)
    url = auth.login(return_to=relay_state or provider)
    return url, auth.get_last_request_id()

def process_callback(provider: str, request_data: dict) -> dict:
    """request_data: {'http_method': 'POST', 'query_string': '', 'post_data': {'SAMLResponse': ..., 'RelayState': ...}}
    Returns {'name_id', 'email', 'name', 'attrs'} or raises ValueError with IdP errors."""
    from onelogin.saml2.auth import OneLogin_Saml2_Auth
    settings = saml_providers.get_settings(provider)
    auth = OneLogin_Saml2_Auth(request_data, settings)
    auth.process_response()
    errors = auth.get_errors()
    if errors:
        raise ValueError("; ".join(errors))
    if auth.get_last_error_reason():
        raise ValueError(auth.get_last_error_reason())
    if not auth.is_authenticated():
        raise ValueError("SAML authentication failed")
    attrs = auth.get_attributes() or {}
    email = _first(attrs, EMAIL_ATTRS) or auth.get_nameid()
    name = _first(attrs, NAME_ATTRS)
    if not name:
        first, last = _first(attrs, FIRST_ATTRS), _first(attrs, LAST_ATTRS)
        name = " ".join(p for p in [first, last] if p).strip()
    return {"name_id": auth.get_nameid(), "email": email, "name": name, "attrs": attrs}

def get_or_provision_user(db: Session, provider: str, email: str, full_name: str = "") -> User:
    email = (email or "").strip().lower()
    if not email or "@" not in email:
        raise ValueError("SAML assertion did not contain a usable email address")
    user = db.query(User).filter(User.email == email).first()
    if user:
        user.auth_provider = provider
        if full_name and not user.full_name:
            user.full_name = full_name
        db.commit()
        return user
    default_tenant_id = os.environ.get("SAML_DEFAULT_TENANT_ID", "")
    if default_tenant_id:
        tenant_id, role = default_tenant_id, Role.member
    else:
        tenant = create_tenant(db, full_name or email.split("@")[0])
        tenant_id, role = tenant.id, Role.owner
    user = User(
        tenant_id=tenant_id, email=email, full_name=full_name,
        hashed_password=hash_password(os.urandom(32).hex()),  # unusable password; SSO-only account
        role=role, auth_provider=provider,
    )
    db.add(user); db.commit(); db.refresh(user)
    return user

def issue_token(user: User, db: Session) -> dict:
    minutes, _ = get_session_timeout(db, user.tenant_id)
    token = create_access_token(user.id, user.tenant_id, user.role.value, expires_minutes=minutes)
    return {"access_token": token, "token_type": "bearer",
            "tenant_id": user.tenant_id, "role": user.role.value, "user_id": user.id}
