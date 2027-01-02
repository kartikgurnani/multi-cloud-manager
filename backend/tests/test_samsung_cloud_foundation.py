import base64
import hashlib
import hmac

import httpx
import pytest

from app.providers.samsung_cloud_client import (
    SCP_API_CATEGORIES,
    SamsungCloudPlatformClient,
    create_samsung_cloud_client,
)


CREDENTIALS = {
    "access_key_id": "test-access-key",
    "access_key_secret": "test-access-secret",
    "environment": "s",
    "security_token": "temporary-session-token",
}


def test_scp_client_signs_request_and_adds_common_headers(monkeypatch):
    captured = {}
    monkeypatch.setattr("app.providers.samsung_cloud_client.time.time", lambda: 1_700_000_000)

    class FakeResponse:
        status_code = 200
        content = b'{"items": []}'

        def json(self):
            return {"items": []}

    def fake_request(method, url, **kwargs):
        captured.update(method=method, url=url, **kwargs)
        return FakeResponse()

    monkeypatch.setattr("app.providers.samsung_cloud_client.httpx.request", fake_request)
    client = create_samsung_cloud_client(CREDENTIALS, "kr-west1")

    result = client.request(
        "get",
        "vpc",
        "/v1/networks",
        "vpc 1.0",
        params={"limit": 5},
    )

    expected_url = "https://vpc.kr-west1.s.samsungsdscloud.com/v1/networks?limit=5"
    timestamp = "1700000000000"
    signed_text = f"GET{expected_url}{timestamp}test-access-keyOpenapi"
    expected_signature = base64.b64encode(
        hmac.new(
            b"test-access-secret",
            signed_text.encode("utf-8"),
            hashlib.sha256,
        ).digest()
    ).decode("ascii")

    assert result == {"items": []}
    assert captured["method"] == "GET"
    assert captured["url"] == expected_url
    assert captured["timeout"] == 10.0
    assert captured["headers"] == {
        "Scp-Accesskey": "test-access-key",
        "Scp-Signature": expected_signature,
        "Scp-Timestamp": timestamp,
        "Scp-ClientType": "Openapi",
        "Scp-Api-Version": "vpc 1.0",
        "Accept-Language": "en-US",
        "Scp-Session-Token": "temporary-session-token",
    }


def test_scp_identity_endpoint_is_regionless_and_session_token_is_optional(monkeypatch):
    captured = {}

    class EmptyResponse:
        status_code = 204
        content = b""

    def fake_request(method, url, **kwargs):
        captured.update(method=method, url=url, **kwargs)
        return EmptyResponse()

    monkeypatch.setattr("app.providers.samsung_cloud_client.httpx.request", fake_request)
    credentials = {key: value for key, value in CREDENTIALS.items() if key != "security_token"}
    client = SamsungCloudPlatformClient(credentials)

    assert client.request("GET", "identity", "/v1", "identity 1.0") is None
    assert captured["url"] == "https://identity.s.samsungsdscloud.com/v1"
    assert "Scp-Session-Token" not in captured["headers"]


def test_scp_client_requires_credentials_environment_and_api_version():
    with pytest.raises(ValueError, match="access_key_id"):
        create_samsung_cloud_client({"access_key_secret": "secret", "environment": "s"}, "kr-west1")
    with pytest.raises(ValueError, match="environment"):
        create_samsung_cloud_client({"access_key_id": "id", "access_key_secret": "secret"}, "kr-west1")

    client = create_samsung_cloud_client(CREDENTIALS, "kr-west1")
    with pytest.raises(ValueError, match="API version"):
        client.request("GET", "vpc", "/v1/networks", "")
    with pytest.raises(ValueError, match="security_token must be a string"):
        create_samsung_cloud_client({**CREDENTIALS, "security_token": 123}, "kr-west1")


def test_scp_client_rejects_invalid_region_service_and_path():
    with pytest.raises(ValueError, match="region"):
        create_samsung_cloud_client(CREDENTIALS, "bad region")

    client = create_samsung_cloud_client(CREDENTIALS, "kr-west1")
    with pytest.raises(ValueError, match="service"):
        client.request("GET", "../vpc", "/v1/networks", "vpc 1.0")
    with pytest.raises(ValueError, match="path"):
        client.request("GET", "vpc", "//example.invalid", "vpc 1.0")


def test_scp_client_sanitizes_transport_and_http_errors(monkeypatch):
    client = create_samsung_cloud_client(CREDENTIALS, "kr-west1")

    def failed_request(*args, **kwargs):
        raise httpx.ConnectError("diagnostic contains test-access-secret")

    monkeypatch.setattr("app.providers.samsung_cloud_client.httpx.request", failed_request)
    with pytest.raises(RuntimeError, match="before a response") as transport_error:
        client.request("GET", "vpc", "/v1/networks", "vpc 1.0")
    assert "test-access-secret" not in str(transport_error.value)

    class FailedResponse:
        status_code = 403
        content = b'{"message": "secret diagnostic"}'

    monkeypatch.setattr("app.providers.samsung_cloud_client.httpx.request", lambda *a, **k: FailedResponse())
    with pytest.raises(RuntimeError, match="HTTP 403") as response_error:
        client.request("GET", "vpc", "/v1/networks", "vpc 1.0")
    assert "secret diagnostic" not in str(response_error.value)


def test_scp_connection_validation_does_not_claim_live_verification():
    from app.providers.cloud_connections import validate_cloud_connection

    with pytest.raises(RuntimeError, match="not yet implemented") as error:
        validate_cloud_connection("samsung_cloud", CREDENTIALS, "kr-west1")
    assert "No API request was made" in str(error.value)


def test_scp_api_reference_categories_and_account_schema_are_registered():
    from app.schemas.cloud_account import CloudAccountCreate

    account = CloudAccountCreate(
        provider="samsung_cloud",
        name="SCP test account",
        credentials=CREDENTIALS,
        default_region="kr-west1",
    )
    assert account.provider == "samsung_cloud"
    assert len(SCP_API_CATEGORIES) == 13
    assert "compute" in SCP_API_CATEGORIES
    assert "ai-ml" in SCP_API_CATEGORIES


def test_samsung_account_can_be_saved_but_not_marked_connected(client, auth):
    created = client.post(
        "/api/cloud-accounts",
        headers=auth["headers"],
        json={
            "provider": "samsung_cloud",
            "name": "SCP foundation account",
            "default_region": "kr-west1",
            "credentials": CREDENTIALS,
        },
    )
    assert created.status_code == 200
    assert created.json()["provider"] == "samsung_cloud"
    assert created.json()["status"] == "untested"
    assert "credentials" not in created.json()

    account_id = created.json()["id"]
    tested = client.post(f"/api/cloud-accounts/{account_id}/test", headers=auth["headers"])
    assert tested.status_code == 400
    listed = client.get("/api/cloud-accounts", headers=auth["headers"])
    assert listed.json()[0]["status"] == "error"


def test_compute_registry_keeps_existing_providers_during_foundation_addition():
    from app.providers import PROVIDERS

    assert {"aws", "azure", "gcp", "oci", "digitalocean", "hetzner", "alibaba"} <= set(PROVIDERS)
    assert "samsung_cloud" not in PROVIDERS
