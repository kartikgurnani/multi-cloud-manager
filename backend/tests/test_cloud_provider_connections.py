import httpx
import pytest

from app.providers.cloud_connections import test_cloud_connection
from app.schemas.cloud_account import CloudAccountCreate


def test_digitalocean_connection_uses_bearer_token(monkeypatch):
    captured = {}
    def fake_get(url, **kwargs):
        captured.update(url=url, **kwargs)
        return httpx.Response(200, json={"account": {"status": "active"}})
    monkeypatch.setattr(httpx, "get", fake_get)
    assert test_cloud_connection("digitalocean", {"token": "do-test-token"}) is True
    assert captured["url"] == "https://api.digitalocean.com/v2/account"
    assert captured["headers"]["Authorization"] == "Bearer do-test-token"
    assert captured["timeout"] == 10.0


def test_cloudflare_connection_scopes_check_to_account(monkeypatch):
    captured = {}
    def fake_get(url, **kwargs):
        captured.update(url=url, **kwargs)
        return httpx.Response(200, json={"success": True, "result": {"id": "acct-1"}})
    monkeypatch.setattr(httpx, "get", fake_get)
    assert test_cloud_connection("cloudflare", {"api_token": "cf-token", "account_id": "acct-1"}) is True
    assert captured["url"].endswith("/accounts/acct-1")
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
        test_cloud_connection(provider, credentials)


def test_provider_schema_accepts_new_clouds_and_rejects_unknown_provider():
    for provider in ("oci", "digitalocean", "cloudflare"):
        account = CloudAccountCreate(provider=provider, name="test", credentials={})
        assert account.provider == provider
    with pytest.raises(ValueError):
        CloudAccountCreate(provider="unknown-cloud", name="test", credentials={})
