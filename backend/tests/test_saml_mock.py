"""SAML SSO tests with python3-saml mocked out — no IdP or network needed."""
import os
from unittest.mock import patch
import pytest
from app.services import saml_service, saml_providers

FAKE_IDENTITY = {"name_id": "user@corp.example", "email": "user@corp.example",
                 "name": "Corp User", "attrs": {"email": ["user@corp.example"]}}

def _patch_saml(monkeypatch=None):
    return patch.object(saml_service, "process_callback", return_value=FAKE_IDENTITY)

def test_providers_endpoint_lists_all_idps(client):
    r = client.get("/api/auth/saml/providers")
    assert r.status_code == 200
    ids = {p["id"] for p in r.json()["providers"]}
    assert ids == {"google", "entra", "okta", "cisco"}

def test_unconfigured_provider_login_returns_503(client, monkeypatch):
    monkeypatch.setattr(saml_providers, "is_configured", lambda p: False)
    r = client.get("/api/auth/saml/google/login", follow_redirects=False)
    assert r.status_code == 503

def test_unknown_provider_404(client):
    assert client.get("/api/auth/saml/bogus/login", follow_redirects=False).status_code == 404

def test_acs_redirects_with_token_fragment(client, auth):
    """Full ACS flow (mocked IdP): existing tenant user signs in via SAML,
    gets redirected to the frontend callback with a JWT in the fragment."""
    with _patch_saml():
        r = client.post("/api/auth/saml/entra/acs",
                        data={"SAMLResponse": "dummy", "RelayState": "entra"},
                        follow_redirects=False)
    assert r.status_code == 302
    loc = r.headers["location"]
    assert "/auth/callback#" in loc and "access_token=" in loc

def test_saml_jit_provisioning_new_user(client, db_session=None):
    """A brand-new SAML identity is provisioned into a personal tenant as owner."""
    from app.database import SessionLocal
    from app.models import User
    db = SessionLocal()
    try:
        user = saml_service.get_or_provision_user(db, "okta", "newhire@corp.example", "New Hire")
        assert user.role.value == "owner"
        assert user.auth_provider == "okta"
        # second call returns the same user (no duplicate)
        again = saml_service.get_or_provision_user(db, "okta", "newhire@corp.example", "New Hire")
        assert again.id == user.id
        assert db.query(User).filter(User.email == "newhire@corp.example").count() == 1
    finally:
        db.close()

def test_saml_token_is_accepted_by_protected_routes(client):
    """The JWT minted after SAML login works on existing protected endpoints."""
    from app.database import SessionLocal
    db = SessionLocal()
    try:
        user = saml_service.get_or_provision_user(db, "google", "samluser@corp.example", "SAML User")
        tokens = saml_service.issue_token(user, db)
    finally:
        db.close()
    h = {"Authorization": f"Bearer {tokens['access_token']}"}
    r = client.get("/api/tenants", headers=h)
    assert r.status_code == 200
    r = client.get("/api/compute/instances", headers=h)
    assert r.status_code == 200
