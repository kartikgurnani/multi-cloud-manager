from datetime import datetime, timezone

from app.config import settings
from app.database import SessionLocal
from app.models import Role, User
from app.security import decode_access_token, hash_password
from app.services.saml_service import issue_token


def _remaining_seconds(token: str) -> int:
    expiration = decode_access_token(token)["exp"]
    if isinstance(expiration, str):
        expiration = int(expiration)
    return int(expiration) - int(datetime.now(timezone.utc).timestamp())


def test_settings_fall_back_to_deployment_default(client, auth):
    response = client.get("/api/auth/settings", headers=auth["headers"])
    assert response.status_code == 200
    data = response.json()
    assert data["session_timeout_minutes"] == settings.access_token_expire_minutes
    assert data["source"] == "deployment"
    assert data["can_manage"] is True
    assert data["options"] == sorted(set([15, 30, 60, 120, 240, 480, 720, 1440, settings.access_token_expire_minutes]))


def test_password_login_uses_tenant_override(client, auth):
    update = client.put(
        "/api/auth/settings/session-timeout",
        headers=auth["headers"],
        json={"session_timeout_minutes": 60},
    )
    assert update.status_code == 200, update.text
    assert update.json()["source"] == "tenant"

    login = client.post("/api/auth/login", json={"email": "owner@acme.test", "password": "secret123"})
    assert login.status_code == 200
    remaining = _remaining_seconds(login.json()["access_token"])
    assert 3598 <= remaining <= 3600


def test_saml_token_uses_tenant_override(client, auth):
    update = client.put(
        "/api/auth/settings/session-timeout",
        headers=auth["headers"],
        json={"session_timeout_minutes": 30},
    )
    assert update.status_code == 200

    db = SessionLocal()
    try:
        user = db.query(User).filter(User.id == auth["user_id"]).one()
        token = issue_token(user, db)["access_token"]
    finally:
        db.close()
    remaining = _remaining_seconds(token)
    assert 1798 <= remaining <= 1800


def test_only_owner_or_admin_can_update_timeout(client, auth):
    db = SessionLocal()
    try:
        member = User(
            tenant_id=auth["tenant_id"],
            email="member@acme.test",
            full_name="Tenant Member",
            hashed_password=hash_password("member-secret"),
            role=Role.member,
        )
        db.add(member)
        db.commit()
    finally:
        db.close()

    login = client.post("/api/auth/login", json={"email": "member@acme.test", "password": "member-secret"})
    assert login.status_code == 200
    headers = {"Authorization": f"Bearer {login.json()['access_token']}"}
    current = client.get("/api/auth/settings", headers=headers)
    assert current.status_code == 200
    assert current.json()["can_manage"] is False
    denied = client.put("/api/auth/settings/session-timeout", headers=headers, json={"session_timeout_minutes": 60})
    assert denied.status_code == 403


def test_unsupported_timeout_is_rejected(client, auth):
    response = client.put(
        "/api/auth/settings/session-timeout",
        headers=auth["headers"],
        json={"session_timeout_minutes": 45},
    )
    assert response.status_code == 422
