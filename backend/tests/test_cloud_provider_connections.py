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


def test_alibaba_ecs_factory_uses_regional_endpoint_and_sts_token(monkeypatch):
    import sys
    from types import ModuleType

    from app.providers.alibaba_client import create_ecs_client

    captured = {}

    class FakeConfig:
        def __init__(self, **kwargs):
            captured["config"] = kwargs

    class FakeEcsClient:
        def __init__(self, config):
            captured["client_config"] = config

    tea_package = ModuleType("alibabacloud_tea_openapi")
    tea_models = ModuleType("alibabacloud_tea_openapi.models")
    tea_models.Config = FakeConfig
    tea_package.models = tea_models
    ecs_package = ModuleType("alibabacloud_ecs20140526")
    ecs_package.__path__ = []
    ecs_client_module = ModuleType("alibabacloud_ecs20140526.client")
    ecs_client_module.Client = FakeEcsClient
    monkeypatch.setitem(sys.modules, "alibabacloud_tea_openapi", tea_package)
    monkeypatch.setitem(sys.modules, "alibabacloud_tea_openapi.models", tea_models)
    monkeypatch.setitem(sys.modules, "alibabacloud_ecs20140526", ecs_package)
    monkeypatch.setitem(sys.modules, "alibabacloud_ecs20140526.client", ecs_client_module)

    client = create_ecs_client(
        {"access_key_id": "  test-id ", "access_key_secret": "test-secret", "security_token": "sts-token"},
        "cn-hangzhou",
    )
    assert isinstance(client, FakeEcsClient)
    assert captured["config"] == {
        "access_key_id": "test-id",
        "access_key_secret": "test-secret",
        "security_token": "sts-token",
        "region_id": "cn-hangzhou",
        "endpoint": "ecs.cn-hangzhou.aliyuncs.com",
        "connect_timeout": 5000,
        "read_timeout": 10000,
    }


def test_alibaba_connection_uses_readonly_describe_instances(monkeypatch):
    import sys
    from types import ModuleType

    from app.providers import cloud_connections

    captured = {}

    class FakeRequest:
        def __init__(self, **kwargs):
            captured["request"] = kwargs

    class FakeRuntimeOptions:
        def __init__(self, **kwargs):
            captured["runtime"] = kwargs

    class FakeEcsClient:
        def describe_instances_with_options(self, request, runtime):
            captured["request_object"] = request
            captured["runtime_object"] = runtime
            return object()

    ecs_package = ModuleType("alibabacloud_ecs20140526")
    ecs_package.__path__ = []
    ecs_models = ModuleType("alibabacloud_ecs20140526.models")
    ecs_models.DescribeInstancesRequest = FakeRequest
    ecs_package.models = ecs_models
    tea_package = ModuleType("alibabacloud_tea_util")
    tea_package.__path__ = []
    tea_models = ModuleType("alibabacloud_tea_util.models")
    tea_models.RuntimeOptions = FakeRuntimeOptions
    tea_package.models = tea_models
    monkeypatch.setitem(sys.modules, "alibabacloud_ecs20140526", ecs_package)
    monkeypatch.setitem(sys.modules, "alibabacloud_ecs20140526.models", ecs_models)
    monkeypatch.setitem(sys.modules, "alibabacloud_tea_util", tea_package)
    monkeypatch.setitem(sys.modules, "alibabacloud_tea_util.models", tea_models)
    monkeypatch.setattr(cloud_connections, "create_ecs_client", lambda credentials, region: FakeEcsClient())

    assert cloud_connections.validate_cloud_connection(
        "alibaba",
        {"access_key_id": "test-id", "access_key_secret": "test-secret"},
        "cn-hangzhou",
    ) is True
    assert captured["request"] == {"region_id": "cn-hangzhou", "max_results": 10}
    assert captured["runtime"] == {"connect_timeout": 5000, "read_timeout": 10000}

    class FailingEcsClient:
        def describe_instances_with_options(self, request, runtime):
            raise Exception("SDK diagnostic contained test-secret")

    monkeypatch.setattr(cloud_connections, "create_ecs_client", lambda credentials, region: FailingEcsClient())
    with pytest.raises(RuntimeError, match="Verify") as error:
        cloud_connections.validate_cloud_connection(
            "alibaba",
            {"access_key_id": "test-id", "access_key_secret": "test-secret"},
            "cn-hangzhou",
        )
    assert "test-secret" not in str(error.value)


def test_alibaba_connection_rejects_missing_credentials_and_region():
    with pytest.raises(ValueError, match="region"):
        validate_cloud_connection("alibaba", {}, "")
    with pytest.raises(ValueError, match="access_key_id"):
        validate_cloud_connection("alibaba", {"access_key_secret": "secret"}, "cn-hangzhou")
    with pytest.raises(ValueError, match="region"):
        validate_cloud_connection(
            "alibaba",
            {"access_key_id": "id", "access_key_secret": "secret"},
            "https://example.invalid",
        )


def test_alibaba_is_available_for_account_onboarding_but_not_compute(client, auth, monkeypatch):
    def fake_validate(provider, credentials, default_region=""):
        assert provider == "alibaba"
        assert credentials["access_key_id"] == "test-id"
        assert default_region == "cn-hangzhou"
        return True

    monkeypatch.setattr("app.services.cloud_account_service.validate_cloud_connection", fake_validate)
    created = client.post(
        "/api/cloud-accounts",
        headers=auth["headers"],
        json={
            "provider": "alibaba",
            "name": "Alibaba test account",
            "default_region": "cn-hangzhou",
            "credentials": {"access_key_id": "test-id", "access_key_secret": "test-secret"},
        },
    )
    assert created.status_code == 200
    assert "credentials" not in created.json()
    account_id = created.json()["id"]

    tested = client.post(f"/api/cloud-accounts/{account_id}/test", headers=auth["headers"])
    assert tested.status_code == 200
    assert tested.json() == {"ok": True, "status": "connected"}

    storage = client.get("/api/storage/buckets", headers=auth["headers"])
    assert storage.status_code == 200
    assert storage.json()["buckets"] == []
    assert storage.json()["errors"][0]["provider"] == "alibaba"

    networking = client.get("/api/networking/networks", headers=auth["headers"])
    assert networking.status_code == 200
    assert networking.json()["networks"] == []
    assert networking.json()["errors"][0]["provider"] == "alibaba"

    detail = client.get(
        f"/api/compute/instances/not-an-instance?account_id={account_id}",
        headers=auth["headers"],
    )
    assert detail.status_code == 501
