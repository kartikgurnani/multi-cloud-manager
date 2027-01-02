"""OIDC authorization-code login with signed state and local short-lived JWTs."""
import base64
import hashlib
import hmac
import secrets
import time
from urllib.parse import urlencode

import httpx
import jwt
from fastapi import APIRouter, Cookie, Depends, HTTPException, Query
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from ..config import settings
from ..database import get_db
from ..models import User
from ..services.auth_settings import get_session_timeout
from ..security import create_access_token
from ..schemas.tenant import TokenResponse

router = APIRouter(prefix="/auth/oauth2", tags=["oauth2"])

def _state(value: str, expires: int) -> str:
    payload = f"{value}.{expires}"
    sig = hmac.new(settings.secret_key.encode(), payload.encode(), hashlib.sha256).digest()
    encoded_sig = base64.urlsafe_b64encode(sig).decode().rstrip("=")
    return base64.urlsafe_b64encode(f"{payload}.{encoded_sig}".encode()).decode().rstrip("=")

def _verify_state(cookie: str, supplied: str) -> bool:
    try:
        raw = base64.urlsafe_b64decode(cookie + "=" * (-len(cookie) % 4))
        value, expires, sig = raw.decode().split(".", 2)
        payload = f"{value}.{expires}"
        expected = base64.urlsafe_b64encode(hmac.new(settings.secret_key.encode(), payload.encode(), hashlib.sha256).digest()).decode().rstrip("=")
        return (hmac.compare_digest(value, supplied)
                and hmac.compare_digest(sig, expected)
                and int(expires) >= int(time.time()))
    except Exception:
        return False

@router.get("/login")
def oauth_login():
    required = (settings.oidc_authorize_url, settings.oidc_client_id,
                settings.oidc_redirect_uri, settings.oidc_scope)
    if not all(required):
        raise HTTPException(503, "OIDC login is not configured")
    state = secrets.token_urlsafe(32)
    nonce = secrets.token_urlsafe(32)
    verifier = secrets.token_urlsafe(64)
    challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).decode().rstrip("=")
    params = {"response_type": "code", "client_id": settings.oidc_client_id,
              "redirect_uri": settings.oidc_redirect_uri, "scope": settings.oidc_scope,
              "state": state, "nonce": nonce, "code_challenge": challenge, "code_challenge_method": "S256"}
    response = RedirectResponse(f"{settings.oidc_authorize_url}?{urlencode(params)}")
    response.set_cookie("mcm_oauth_state", _state(state, int(time.time()) + 600),
                        httponly=True, secure=settings.oidc_cookie_secure,
                        samesite="lax", max_age=600)
    response.set_cookie("mcm_oauth_nonce", nonce, httponly=True,
                        secure=settings.oidc_cookie_secure, samesite="lax", max_age=600)
    response.set_cookie("mcm_oauth_verifier", verifier, httponly=True,
                        secure=settings.oidc_cookie_secure, samesite="lax", max_age=600)
    return response

@router.get("/callback", response_model=TokenResponse)
async def oauth_callback(code: str = Query(...), state: str = Query(...),
                         mcm_oauth_state: str | None = Cookie(default=None),
                         mcm_oauth_nonce: str | None = Cookie(default=None),
                         mcm_oauth_verifier: str | None = Cookie(default=None),
                         db: Session = Depends(get_db)):
    if not mcm_oauth_state or not _verify_state(mcm_oauth_state, state) or not mcm_oauth_nonce or not mcm_oauth_verifier:
        raise HTTPException(400, "Invalid or expired OAuth state")
    if not all((settings.oidc_token_url, settings.oidc_client_id,
                settings.oidc_client_secret, settings.oidc_redirect_uri,
                settings.oidc_jwks_url)):
        raise HTTPException(503, "OIDC login is not configured")
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            token_response = await client.post(settings.oidc_token_url, data={
                "grant_type": "authorization_code", "code": code,
                "redirect_uri": settings.oidc_redirect_uri,
                "client_id": settings.oidc_client_id,
                "client_secret": settings.oidc_client_secret,
                "code_verifier": mcm_oauth_verifier,
            })
            token_response.raise_for_status()
            token_data = token_response.json()
        id_token = token_data["id_token"]
        signing_key = jwt.PyJWKClient(settings.oidc_jwks_url, timeout=5).get_signing_key_from_jwt(id_token).key
        claims = jwt.decode(id_token, signing_key, algorithms=["RS256", "ES256"],
                            audience=settings.oidc_client_id,
                            issuer=settings.oidc_issuer or None,
                            options={"verify_iss": bool(settings.oidc_issuer)})
        if claims.get("nonce") != mcm_oauth_nonce or claims.get("email_verified") is not True:
            raise ValueError("OIDC nonce or verified-email check failed")
        email = claims.get("email", "").strip().lower()
        if not email:
            raise ValueError("OIDC identity did not provide an email")
    except Exception:
        raise HTTPException(401, "OIDC authentication failed")
    user = db.query(User).filter(User.email == email).first()
    if not user or user.is_active != "true":
        raise HTTPException(403, "No active Multi Cloud Manager account is linked to this identity")
    minutes, _ = get_session_timeout(db, user.tenant_id)
    return TokenResponse(access_token=create_access_token(
        user.id, user.tenant_id, user.role.value, expires_minutes=minutes),
        tenant_id=user.tenant_id, role=user.role.value, user_id=user.id)
