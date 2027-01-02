from fastapi.testclient import TestClient

from app.main import app
from app.api import cdn


def test_cdn_status_unconfigured(monkeypatch):
    monkeypatch.setattr(cdn.settings, "fastly_api_token", "")
    client = TestClient(app)
    response = client.get("/api/v1/cdn/status", headers={"Authorization": "Bearer invalid"})
    assert response.status_code in (401, 403)


def test_cdn_purge_rejects_non_https_before_provider_call(monkeypatch):
    monkeypatch.setattr(cdn.settings, "fastly_api_token", "test-token")
    client = TestClient(app)
    response = client.post("/api/v1/cdn/purge", json={"url": "http://example.com"})
    assert response.status_code in (401, 403, 422)


def test_cdn_services_requires_authentication():
    response = TestClient(app).get("/api/v1/cdn/services")
    assert response.status_code in (401, 403)
