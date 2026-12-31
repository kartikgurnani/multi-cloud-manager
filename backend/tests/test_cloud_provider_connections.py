import httpx
import pytest

from app.providers.cloud_connections import validate_cloud_connection
from app.schemas.cloud_account import CloudAccountCreate


def test_digitalocean_connection_uses_bearer_token(monkeypatch):
    captured = {}
    def fake_get(url, **kwargs):
        captured.update(url=url, **kwargs)
        return httpx.Response(200, request=httpx.Request("GET", url), json={"account": {"status": "active"}})
    monkeypatch.setattr(httpx, "get", fake_get)
    assert validate_cloud_connection("digitalocean", {"token": "do-test-token"}) is True
    assert captured["url"] == "https://api.digitalocean.com/v2/account"
    assert captured["headers"]["Authorization"] == "Bearer do-test-token"
    assert captured["timeout"] == 10.0


def test_cloudflare_connection_scopes_check_to_account(monkeypatch):
    captured = {}
    def fake_get(url, **kwargs):
        captured.update(url=url, **kwargs)
        return httpx.Response(200, request=httpx.Request("GET", url), json={"success": True, "result": {"id": "0123456789abcdef0123456789abcdef"}})
    monkeypatch.setattr(httpx, "get", fake_get)
    assert validate_cloud_connection("cloudflare", {"api_token": "cf-token", "account_id": "0123456789abcdef0123456789abcdef"}) is True
    assert captured["url"].endswith("/accounts/0123456789abcdef0123456789abcdef")
    assert captured["headers"]["Authorization"] == "Bearer cf-token"


@pytest.mark.parametrize(
    ("provider", "credentials"),
    [
        ("digitalocean", {}),
        ("cloudflare", {"api_token": "token"}),
        ("oci", {"user": "user", "fingerprint": "fp", "tenancy": "tenancy", "region": "ap-mumbai-1"}),
    ],
)
def test_connection_rejects_incomplete_credentials(provider, credentials):
    with pytest.raises(ValueError):
        validate_cloud_connection(provider, credentials)


def test_provider_schema_accepts_new_clouds_and_rejects_unknown_provider():
    for provider in ("oci", "digitalocean", "cloudflare"):
        account = CloudAccountCreate(provider=provider, name="test", credentials={})
        assert account.provider == provider
    with pytest.raises(ValueError):
        CloudAccountCreate(provider="unknown-cloud", name="test", credentials={})

def test_oci_connection_uses_inline_signing_key(monkeypatch):
    from types import SimpleNamespace
    calls = {}
    class FakeSigner:
        def __init__(self, config, **kwargs):
            calls["signer_config"] = config
            calls["signer_kwargs"] = kwargs
    class FakeIdentity:
        def __init__(self, config, **kwargs):
            calls["identity_config"] = config
            calls["identity_kwargs"] = kwargs
        def get_user(self, user_id):
            calls["user_id"] = user_id
    fake_oci = SimpleNamespace(
        signer=SimpleNamespace(Signer=FakeSigner),
        identity=SimpleNamespace(IdentityClient=FakeIdentity),
    )
    monkeypatch.setitem(__import__("sys").modules, "oci", fake_oci)
    credentials = {
        "user": "ocid1.user.test", "fingerprint": "aa:bb", "tenancy": "ocid1.tenancy.test",
        "region": "ap-mumbai-1", "key_content": "PRIVATE KEY CONTENT", "pass_phrase": "phrase",
    }
    assert validate_cloud_connection("oci", credentials) is True
    assert calls["user_id"] == "ocid1.user.test"
    assert calls["signer_kwargs"]["private_key_content"] == "PRIVATE KEY CONTENT"
    assert calls["identity_kwargs"]["timeout"] == (5, 10)


def test_account_only_provider_does_not_break_compute_dashboard(client, auth):
    created = client.post(
        "/api/cloud-accounts",
        headers=auth["headers"],
        json={"provider": "cloudflare", "name": "edge", "credentials": {"api_token": "test", "account_id": "0123456789abcdef0123456789abcdef"}},
    )
    assert created.status_code == 200
    account_id = created.json()["id"]

    listing = client.get("/api/compute/instances", headers=auth["headers"])
    assert listing.status_code == 200
    assert listing.json()["instances"] == []
    assert listing.json()["errors"] == []

    detail = client.get(
        f"/api/compute/instances/not-an-instance?account_id={account_id}",
        headers=auth["headers"],
    )
    assert detail.status_code == 501

    action = client.post(
        f"/api/compute/instances/not-an-instance/start?account_id={account_id}",
        headers=auth["headers"],
    )
    assert action.status_code == 501
