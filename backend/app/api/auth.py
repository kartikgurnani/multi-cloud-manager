from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from ..config import settings
from ..database import get_db
from ..deps import get_current_user
from ..models import Role, User
from ..schemas.tenant import LoginRequest, RegisterRequest, TokenResponse
from ..security import create_access_token, verify_password
from ..services.auth_settings import SESSION_TIMEOUT_OPTIONS, get_session_timeout, set_session_timeout
from ..services.tenant_service import register_user

router = APIRouter(prefix="/auth", tags=["auth"])


class SessionTimeoutUpdate(BaseModel):
    session_timeout_minutes: int


def _session_settings_payload(db: Session, user: User) -> dict:
    minutes, source = get_session_timeout(db, user.tenant_id)
    options = list(SESSION_TIMEOUT_OPTIONS)
    # Preserve visibility of a nonstandard legacy deployment default without
    # making the normal supported options deployment-dependent.
    if source == "deployment" and minutes > 0 and minutes not in options:
        options.append(minutes)
        options.sort()
    return {
        "session_timeout_minutes": minutes,
        "source": source,
        "options": options,
        "can_manage": user.role in (Role.owner, Role.admin),
    }


def _is_supported_timeout(minutes: int) -> bool:
    return minutes in SESSION_TIMEOUT_OPTIONS or (
        settings.access_token_expire_minutes > 0 and minutes == settings.access_token_expire_minutes
    )


def _token_response(db: Session, user: User) -> TokenResponse:
    minutes, _ = get_session_timeout(db, user.tenant_id)
    token = create_access_token(user.id, user.tenant_id, user.role.value, expires_minutes=minutes)
    return TokenResponse(access_token=token, tenant_id=user.tenant_id, role=user.role.value, user_id=user.id)


@router.post("/register", response_model=TokenResponse)
def register(body: RegisterRequest, db: Session = Depends(get_db)):
    try:
        user = register_user(db, body.email, body.password, body.full_name)
    except ValueError as e:
        raise HTTPException(400, str(e))
    return _token_response(db, user)


@router.post("/login", response_model=TokenResponse)
def login(body: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == body.email).first()
    if not user or not verify_password(body.password, user.hashed_password):
        raise HTTPException(401, "Invalid email or password")
    return _token_response(db, user)


@router.get("/settings")
def get_auth_settings(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return _session_settings_payload(db, user)


@router.put("/settings/session-timeout")
def update_session_timeout(
    body: SessionTimeoutUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    if user.role not in (Role.owner, Role.admin):
        raise HTTPException(403, "Only tenant owners and administrators can change authentication settings")
    if not _is_supported_timeout(body.session_timeout_minutes):
        choices = list(SESSION_TIMEOUT_OPTIONS)
        if settings.access_token_expire_minutes > 0 and settings.access_token_expire_minutes not in choices:
            choices.append(settings.access_token_expire_minutes)
        raise HTTPException(422, f"Session timeout must be one of: {', '.join(map(str, sorted(choices)))} minutes")
    set_session_timeout(db, user.tenant_id, body.session_timeout_minutes)
    return _session_settings_payload(db, user)
