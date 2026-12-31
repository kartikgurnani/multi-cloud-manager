from app import main


def test_liveness_does_not_require_database(client):
    response = client.get("/health/live")
    assert response.status_code == 200
    assert response.json() == {"status": "alive"}


def test_readiness_reports_database_available(client):
    response = client.get("/health/ready")
    assert response.status_code == 200
    assert response.json() == {"status": "ready", "checks": {"database": "ok"}}


def test_readiness_returns_503_when_database_is_unavailable(client, monkeypatch):
    class BrokenEngine:
        def connect(self):
            raise RuntimeError("database is down")

    monkeypatch.setattr(main, "engine", BrokenEngine())
    response = client.get("/health/ready")
    assert response.status_code == 503
    assert response.json() == {"status": "not_ready", "checks": {"database": "unavailable"}}


def test_versioned_routes_are_in_openapi(client):
    paths = client.get("/openapi.json").json()["paths"]
    assert "/api/v1/jobs" in paths
    assert "/api/jobs" not in paths


def test_legacy_health_endpoint_remains_available(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["api_versions"] == ["v1"]
