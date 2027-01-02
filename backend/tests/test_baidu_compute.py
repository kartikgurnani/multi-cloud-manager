import datetime as dt

import httpx
import pytest

from app.providers import PROVIDERS
from app.providers.baidu_client import (
    resolve_credentials,
    resolve_region,
    sign_bce_request,
)
from app.providers.baidu_compute import BaiduComputeProvider
from app.providers.base import ComputeProvider
from app.providers.cloud_connections import validate_cloud_connection


def make_provider(region: str = "bj", extra_creds: dict | None = None) -> BaiduComputeProvider:
    creds = {
        "access_key_id": "test-ak-id",
        "secret_access_key": "test-secret-key-do-not-leak",
    }
    if extra_creds:
        creds.update(extra_creds)
    return BaiduComputeProvider("baidu-account", creds, region)


def make_response(method: str, url: str, payload: dict | None = None, status_code: int = 200):
    return httpx.Response(
        status_code,
        request=httpx.Request(method, url),
        json=payload if payload is not None else {},
    )


def sample_instance(
    instance_id: str = "i-abc123",
    name: str = "web-1",
    status: str = "Running",
    zone: str = "cn-bj-a",
):
    return {
        "id": instance_id,
        "name": name,
        "status": status,
        "zoneName": zone,
        "instanceType": "G4",
        "publicIp": "203.0.113.20",
        "internalIp": "10.0.1.5",
        "tags": [{"tagKey": "env", "tagValue": "test"}],
    }


def test_registry_resolves_baidu_and_preserves_existing_providers():
    assert PROVIDERS["baidu"] is BaiduComputeProvider
    assert "hetzner" in PROVIDERS
    assert "alibaba" in PROVIDERS
    assert issubclass(BaiduComputeProvider, ComputeProvider)
    assert not BaiduComputeProvider.__abstractmethods__


def test_bce_signer_is_deterministic_and_does_not_leak_secret():
    ts = dt.datetime(2027, 1, 2, 12, 0, 0, tzinfo=dt.timezone.utc)
    headers_a = sign_bce_request(
        method="GET",
        host="bcc.bj.baidubce.com",
        path="/v2/instance",
        access_key_id="test-ak-id",
        secret_access_key="super-secret-value",
        params={"maxKeys": 100, "marker": "m-1"},
        headers={"Accept": "application/json", "x-bce-security-token": "sts-token"},
        timestamp=ts,
    )
    headers_b = sign_bce_request(
        method="GET",
        host="bcc.bj.baidubce.com",
        path="/v2/instance",
        access_key_id="test-ak-id",
        secret_access_key="super-secret-value",
        params={"marker": "m-1", "maxKeys": 100},
        headers={"Accept": "application/json", "x-bce-security-token": "sts-token"},
        timestamp=ts,
    )
    assert headers_a["Authorization"] == headers_b["Authorization"]
    assert headers_a["Authorization"].startswith("bce-auth-v1/test-ak-id/2027-01-02T12:00:00Z/1800/")
    assert "super-secret-value" not in headers_a["Authorization"]
    assert "x-bce-security-token" in headers_a["Authorization"]


def test_resolve_credentials_and_region_validation():
    assert resolve_credentials({"access_key_id": " ak ", "secret_access_key": " sk "}) == (
        "ak",
        "sk",
        "",
    )
    with pytest.raises(ValueError, match="access_key_id"):
        resolve_credentials({"secret_access_key": "sk"})
    with pytest.raises(ValueError, match="secret_access_key"):
        resolve_credentials({"access_key_id": "ak"})
    with pytest.raises(ValueError, match="security_token"):
        resolve_credentials({"access_key_id": "ak", "secret_access_key": "sk", "security_token": 123})

    assert resolve_region({}, "") == "bj"
    assert resolve_region({"region": "GZ"}, None) == "gz"
    assert resolve_region({}, "sin") == "sin"
    with pytest.raises(ValueError, match="Unsupported Baidu AI Cloud region"):
        resolve_region({}, "evil.example.com/")


def test_list_instances_paginates_and_normalizes(monkeypatch):
    markers = []
    pages = {
        None: {
            "instances": [sample_instance()],
            "isTruncated": True,
            "nextMarker": "marker-2",
        },
        "marker-2": {
            "instances": [sample_instance("i-def456", "worker-1", "Stopped", "cn-bj-b")],
            "isTruncated": False,
        },
    }

    def fake_request(method, url, **kwargs):
        assert url == "https://bcc.bj.baidubce.com/v2/instance"
        assert kwargs["headers"]["Authorization"].startswith("bce-auth-v1/test-ak-id/")
        marker = kwargs["params"].get("marker")
        markers.append(marker)
        return make_response(method, url, pages[marker])

    monkeypatch.setattr(httpx, "request", fake_request)
    items = make_provider().list_instances()
    assert markers == [None, "marker-2"]
    assert [item.id for item in items] == ["i-abc123", "i-def456"]
    assert items[0].provider == "baidu"
    assert items[0].status == "running"
    assert items[0].region == "bj"
    assert items[0].zone == "cn-bj-a"
    assert items[0].size == "G4"
    assert items[0].public_ip == "203.0.113.20"
    assert items[0].private_ip == "10.0.1.5"
    assert items[0].tags == {"env": "test"}
    assert items[1].status == "stopped"


def test_list_instances_rejects_repeated_pagination_marker(monkeypatch):
    def fake_request(method, url, **kwargs):
        return make_response(
            method,
            url,
            {"instances": [], "isTruncated": True, "nextMarker": "same-marker"},
        )

    monkeypatch.setattr(httpx, "request", fake_request)
    with pytest.raises(RuntimeError, match="repeated pagination marker"):
        make_provider().list_instances()


def test_get_instance_and_lifecycle_actions(monkeypatch):
    calls = []

    def fake_request(method, url, **kwargs):
        calls.append((method, url, kwargs.get("params")))
        if method == "GET":
            return make_response(method, url, {"instance": sample_instance()})
        return make_response(method, url, {})

    monkeypatch.setattr(httpx, "request", fake_request)
    adapter = make_provider(region="gz")

    detail = adapter.get_instance("i-abc123")
    assert detail.name == "web-1"
    assert detail.region == "gz"

    adapter.start_instance("i-abc123")
    adapter.stop_instance("i-abc123")
    adapter.reboot_instance("i-abc123")
    adapter.delete_instance("i-abc123")

    assert calls[1] == ("PUT", "https://bcc.gz.baidubce.com/v2/instance/i-abc123", {"start": ""})
    assert calls[2] == ("PUT", "https://bcc.gz.baidubce.com/v2/instance/i-abc123", {"stop": ""})
    assert calls[3] == ("PUT", "https://bcc.gz.baidubce.com/v2/instance/i-abc123", {"reboot": ""})
    assert calls[4] == ("DELETE", "https://bcc.gz.baidubce.com/v2/instance/i-abc123", None)


def test_error_handling_is_sanitized(monkeypatch):
    def auth_fail(method, url, **kwargs):
        return make_response(method, url, {"message": "test-secret-key-do-not-leak"}, status_code=403)

    monkeypatch.setattr(httpx, "request", auth_fail)
    with pytest.raises(ValueError, match="rejected the credentials") as exc_info:
        make_provider().list_instances()
    assert "test-secret-key-do-not-leak" not in str(exc_info.value)

    def not_found(method, url, **kwargs):
        return make_response(method, url, {"message": "missing"}, status_code=404)

    monkeypatch.setattr(httpx, "request", not_found)
    with pytest.raises(LookupError, match="not found"):
        make_provider().get_instance("i-missing")

    def throttled(method, url, **kwargs):
        return make_response(method, url, {"message": "slow down"}, status_code=429)

    monkeypatch.setattr(httpx, "request", throttled)
    with pytest.raises(RuntimeError, match="rate limit"):
        make_provider().list_instances()

    def timeout(method, url, **kwargs):
        raise httpx.ReadTimeout("timed out")

    monkeypatch.setattr(httpx, "request", timeout)
    with pytest.raises(RuntimeError, match="timed out"):
        make_provider().list_instances()


def test_validate_cloud_connection_baidu(monkeypatch):
    def fake_request(method, url, **kwargs):
        assert kwargs["params"] == {"maxKeys": 1}
        assert "x-bce-security-token" in kwargs["headers"]
        return make_response(method, url, {"instances": []})

    monkeypatch.setattr(httpx, "request", fake_request)
    assert validate_cloud_connection(
        "baidu",
        {
            "access_key_id": "test-ak",
            "secret_access_key": "test-sk",
            "security_token": "temp-sts",
        },
        "bj",
    ) is True

    with pytest.raises(ValueError, match="access_key_id"):
        validate_cloud_connection("baidu", {}, "bj")


def test_cloud_account_api_supports_baidu_and_redacts_secrets(client, monkeypatch):
    reg = client.post(
        "/api/v1/auth/register",
        json={
            "tenant_name": "Baidu Tenant",
            "email": "baidu-owner@example.com",
            "password": "StrongPassword123!",
        },
    )
    assert reg.status_code == 200
    token = reg.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    created = client.post(
        "/api/v1/cloud-accounts",
        headers=headers,
        json={
            "provider": "baidu",
            "name": "Baidu Prod",
            "default_region": "bj",
            "credentials": {
                "access_key_id": "fake-ak",
                "secret_access_key": "fake-sk-never-returned",
            },
        },
    )
    assert created.status_code == 200
    body = created.json()
    assert body["provider"] == "baidu"
    assert body["default_region"] == "bj"
    assert "fake-sk-never-returned" not in str(body)
    assert "credentials" not in body

    monkeypatch.setattr(
        httpx,
        "request",
        lambda method, url, **kwargs: make_response(method, url, {"instances": []}),
    )
    tested = client.post(f"/api/v1/cloud-accounts/{body['id']}/test", headers=headers)
    assert tested.status_code == 200
    assert tested.json()["status"] == "connected"
