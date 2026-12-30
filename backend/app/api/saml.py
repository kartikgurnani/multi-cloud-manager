"""SAML 2.0 SSO endpoints (SP-initiated).

  GET  /api/auth/saml/providers            -> which IdPs are configured (drives the login page buttons)
  GET  /api/auth/saml/{provider}/login     -> 302 redirect to the IdP
  POST /api/auth/saml/{provider}/acs       -> IdP posts the assertion here; we mint the app JWT
                                             and redirect to the frontend with it in the URL fragment
  GET  /api/auth/saml/{provider}/metadata  -> SP metadata XML (upload this in your IdP app)

The ACS redirect carries the token in the URL *fragment* (#access_token=…):
fragments are never sent to a server, so the token stays out of logs and
history on the backend; the frontend reads it and stores it as usual.
"""
import os
from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse, Response
from sqlalchemy.orm import Session
from ..database import get_db
from ..services import saml_providers, saml_service

router = APIRouter(prefix="/auth/saml", tags=["saml"])

def _frontend_callback() -> str:
    return os.environ.get("FRONTEND_URL", "http://localhost:5173").rstrip("/") + "/auth/callback"

@router.get("/providers")
def list_providers():
    return {"providers": [
        {"id": p, "label": saml_providers.PROVIDER_LABELS[p], "configured": saml_providers.is_configured(p)}
        for p in saml_providers.PROVIDER_BUILDERS
    ]}

@router.get("/{provider}/login")
def saml_login(provider: str):
    if provider not in saml_providers.PROVIDER_BUILDERS:
        raise HTTPException(404, f"Unknown SAML provider: {provider}")
    if not saml_providers.is_configured(provider):
        raise HTTPException(503, f"SAML provider '{provider}' is not configured on this deployment")
    try:
        url, _ = saml_service.build_auth_request(provider)
    except Exception as e:
        raise HTTPException(500, f"Could not build SAML request: {e}")
    return RedirectResponse(url=url)

@router.get("/{provider}/metadata")
def saml_metadata(provider: str):
    if provider not in saml_providers.PROVIDER_BUILDERS:
        raise HTTPException(404, f"Unknown SAML provider: {provider}")
    from onelogin.saml2.auth import OneLogin_Saml2_Auth
    settings = saml_providers.get_settings(provider)
    md = OneLogin_Saml2_Auth({}, settings).get_settings().get_sp_metadata()
    return Response(content=md, media_type="application/xml")

@router.post("/{provider}/acs")
async def saml_acs(provider: str, request: Request, db: Session = Depends(get_db)):
    if provider not in saml_providers.PROVIDER_BUILDERS:
        raise HTTPException(404, f"Unknown SAML provider: {provider}")
    form = await request.form()
    request_data = {
        "https": "on" if request.url.scheme == "https" else "off",
        "http_host": request.url.netloc,
        "script_name": request.url.path,
        "server_port": str(request.url.port or (443 if request.url.scheme == "https" else 80)),
        "query_string": request.url.query,
        "post_data": dict(form),
        "http_method": "POST",
    }
    try:
        identity = saml_service.process_callback(provider, request_data)
        user = saml_service.get_or_provision_user(db, provider, identity["email"], identity["name"])
        tokens = saml_service.issue_token(user, db)
    except ValueError as e:
        return RedirectResponse(url=f"{_frontend_callback()}#error={_enc(str(e))}", status_code=302)
    except Exception as e:
        return RedirectResponse(url=f"{_frontend_callback()}#error={_enc('SAML login failed: ' + str(e))}", status_code=302)
    frag = (f"access_token={tokens['access_token']}&tenant_id={tokens['tenant_id']}"
            f"&role={tokens['role']}&user_id={tokens['user_id']}&provider={provider}")
    return RedirectResponse(url=f"{_frontend_callback()}#{frag}", status_code=302)

def _enc(s: str) -> str:
    from urllib.parse import quote
    return quote(s)

@router.get("/callback-helper", include_in_schema=False)
def callback_helper():
    return HTMLResponse("<p>Frontend route /auth/callback handles the SAML result.</p>")
