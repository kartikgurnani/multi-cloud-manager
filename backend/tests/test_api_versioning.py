def test_versioned_api_is_documented(client):
    schema = client.get("/openapi.json")
    assert schema.status_code == 200
    paths = schema.json()["paths"]
    assert "/api/v1/auth/register" in paths
    assert "/api/auth/register" not in paths


def test_legacy_api_routes_remain_available(client):
    response = client.post(
        "/api/auth/register",
        json={"email": "legacy@acme.test", "password": "secret123", "full_name": "Legacy User"},
    )
    assert response.status_code == 200


def test_health_reports_supported_api_version(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert "v1" in response.json()["api_versions"]
