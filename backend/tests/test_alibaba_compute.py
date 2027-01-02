import json
import sys
from types import ModuleType, SimpleNamespace

import pytest


def _install_compute_sdk(monkeypatch):
    calls = {"requests": [], "runtimes": []}

    class FakeDescribeInstancesRequest:
        def __init__(self, **kwargs):
            self.kwargs = kwargs
            calls["requests"].append(self)

    class FakeRuntimeOptions:
        def __init__(self, **kwargs):
            self.kwargs = kwargs
            calls["runtimes"].append(self)

    ecs_package = ModuleType("alibabacloud_ecs20140526")
    ecs_package.__path__ = []
    ecs_models = ModuleType("alibabacloud_ecs20140526.models")
    ecs_models.DescribeInstancesRequest = FakeDescribeInstancesRequest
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
    return calls


def _instance(instance_id, **overrides):
    fields = {
        "InstanceId": instance_id,
        "InstanceName": "web-node",
        "Status": "Running",
        "RegionId": "cn-hangzhou",
        "ZoneId": "cn-hangzhou-a",
        "InstanceType": "ecs.g7.large",
        "PublicIpAddress": {"IpAddress": ["203.0.113.8"]},
        "VpcAttributes": {"PrivateIpAddress": {"IpAddress": ["10.0.0.8"]}},
        "Tags": {"Tag": [{"TagKey": "environment", "TagValue": "test"}]},
    }
    fields.update(overrides)
    return fields


def test_ecs_client_factory_passes_regional_sts_credentials(monkeypatch):
    from app.providers.alibaba_client import create_ecs_client

    captured = {}

    class FakeConfig:
        def __init__(self, **kwargs):
            captured["config"] = kwargs

    class FakeEcsClient:
        def __init__(self, config):
            captured["client_config"] = config

    tea_package = ModuleType("alibabacloud_tea_openapi")
    tea_package.__path__ = []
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
        {
            "access_key_id": "test-access-key",
            "access_key_secret": "test-access-secret",
            "security_token": "temporary-sts-token",
        },
        "cn-hangzhou",
    )
    assert isinstance(client, FakeEcsClient)
    assert captured["config"] == {
        "access_key_id": "test-access-key",
        "access_key_secret": "test-access-secret",
        "security_token": "temporary-sts-token",
        "region_id": "cn-hangzhou",
        "endpoint": "ecs.cn-hangzhou.aliyuncs.com",
        "connect_timeout": 5000,
        "read_timeout": 10000,
    }


def test_ecs_client_factory_omits_absent_sts_token(monkeypatch):
    from app.providers.alibaba_client import create_ecs_client

    captured = {}

    class FakeConfig:
        def __init__(self, **kwargs):
            captured.update(kwargs)

    class FakeEcsClient:
        def __init__(self, config):
            pass

    tea_package = ModuleType("alibabacloud_tea_openapi")
    tea_package.__path__ = []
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

    create_ecs_client(
        {"access_key_id": "id", "access_key_secret": "secret"},
        "cn-hangzhou",
    )
    assert "security_token" not in captured


def test_instance_listing_paginates_and_normalizes_ecs_fields(monkeypatch):
    from app.providers import alibaba_compute

    calls = _install_compute_sdk(monkeypatch)

    class FakeEcsClient:
        def __init__(self):
            self.responses = [
                SimpleNamespace(body={
                    "NextToken": "next-page",
                    "Instances": {"Instance": [_instance("i-001")]},
                }),
                SimpleNamespace(body={
                    "Instances": {"Instance": [{
                        "instance_id": "i-002",
                        "instance_name": "batch-node",
                        "status": "Stopped",
                        "zone_id": "cn-hangzhou-b",
                        "instance_type": "ecs.c7.large",
                        "tags": {"tag": [{"tag_key": "team", "tag_value": "platform"}]},
                    }]},
                }),
            ]

        def describe_instances_with_options(self, request, runtime):
            return self.responses.pop(0)

    monkeypatch.setattr(alibaba_compute, "create_ecs_client", lambda credentials, region: FakeEcsClient())
    provider = alibaba_compute.AlibabaComputeProvider(
        "account-1",
        {"access_key_id": "key", "access_key_secret": "secret"},
        "cn-hangzhou",
    )

    instances = provider.list_instances()

    assert [instance.id for instance in instances] == ["i-001", "i-002"]
    assert instances[0].to_dict() == {
        "id": "i-001",
        "provider": "alibaba",
        "account_id": "account-1",
        "name": "web-node",
        "status": "running",
        "region": "cn-hangzhou",
        "zone": "cn-hangzhou-a",
        "size": "ecs.g7.large",
        "public_ip": "203.0.113.8",
        "private_ip": "10.0.0.8",
        "tags": {"environment": "test"},
    }
    assert instances[1].status == "stopped"
    assert instances[1].region == "cn-hangzhou"
    assert instances[1].tags == {"team": "platform"}
    assert [request.kwargs for request in calls["requests"]] == [
        {"region_id": "cn-hangzhou", "max_results": 100},
        {"region_id": "cn-hangzhou", "max_results": 100, "next_token": "next-page"},
    ]
    assert all(runtime.kwargs == {"connect_timeout": 5000, "read_timeout": 10000} for runtime in calls["runtimes"])


def test_instance_listing_returns_empty_list_for_empty_region(monkeypatch):
    from app.providers import alibaba_compute

    _install_compute_sdk(monkeypatch)

    class FakeEcsClient:
        def describe_instances_with_options(self, request, runtime):
            return SimpleNamespace(body={"Instances": {"Instance": []}})

    monkeypatch.setattr(alibaba_compute, "create_ecs_client", lambda credentials, region: FakeEcsClient())
    provider = alibaba_compute.AlibabaComputeProvider(
        "account-1", {"access_key_id": "key", "access_key_secret": "secret"}, "cn-hangzhou"
    )
    assert provider.list_instances() == []


def test_get_instance_uses_instance_ids_filter_and_raises_lookup_error(monkeypatch):
    from app.providers import alibaba_compute

    calls = _install_compute_sdk(monkeypatch)

    class FakeEcsClient:
        def describe_instances_with_options(self, request, runtime):
            return SimpleNamespace(body={"Instances": {"Instance": [_instance("i-detail")]}})

    monkeypatch.setattr(alibaba_compute, "create_ecs_client", lambda credentials, region: FakeEcsClient())
    provider = alibaba_compute.AlibabaComputeProvider(
        "account-1", {"access_key_id": "key", "access_key_secret": "secret"}, "cn-hangzhou"
    )
    instance = provider.get_instance("i-detail")
    assert instance.id == "i-detail"
    assert json.loads(calls["requests"][0].kwargs["instance_ids"]) == ["i-detail"]

    class EmptyEcsClient:
        def describe_instances_with_options(self, request, runtime):
            return SimpleNamespace(body={"Instances": {"Instance": []}})

    monkeypatch.setattr(alibaba_compute, "create_ecs_client", lambda credentials, region: EmptyEcsClient())
    with pytest.raises(LookupError, match="not found"):
        provider.get_instance("missing")


def test_instance_inventory_errors_are_sanitized_and_pagination_is_guarded(monkeypatch):
    from app.providers import alibaba_compute

    _install_compute_sdk(monkeypatch)

    class FailingEcsClient:
        def describe_instances_with_options(self, request, runtime):
            raise Exception("diagnostic includes private-secret")

    monkeypatch.setattr(alibaba_compute, "create_ecs_client", lambda credentials, region: FailingEcsClient())
    provider = alibaba_compute.AlibabaComputeProvider(
        "account-1", {"access_key_id": "key", "access_key_secret": "private-secret"}, "cn-hangzhou"
    )
    with pytest.raises(RuntimeError) as error:
        provider.list_instances()
    assert "private-secret" not in str(error.value)

    class RepeatedTokenClient:
        def describe_instances_with_options(self, request, runtime):
            return SimpleNamespace(body={"NextToken": "same-token", "Instances": {"Instance": []}})

    monkeypatch.setattr(alibaba_compute, "create_ecs_client", lambda credentials, region: RepeatedTokenClient())
    with pytest.raises(RuntimeError, match="repeated pagination token"):
        provider.list_instances()


def test_alibaba_instance_mutations_are_explicitly_unsupported():
    from app.providers.alibaba_compute import AlibabaComputeProvider

    provider = AlibabaComputeProvider("account-1", {}, "cn-hangzhou")
    assert provider.supports_mutations is False
    with pytest.raises(NotImplementedError, match="lifecycle actions"):
        provider.start_instance("i-1")
    with pytest.raises(NotImplementedError, match="lifecycle actions"):
        provider.delete_instance("i-1")


def test_alibaba_compute_mutation_routes_return_not_implemented(client, auth, monkeypatch):
    monkeypatch.setattr(
        "app.services.cloud_account_service.validate_cloud_connection",
        lambda provider, credentials, default_region="": True,
    )
    created = client.post(
        "/api/cloud-accounts",
        headers=auth["headers"],
        json={
            "provider": "alibaba",
            "name": "Alibaba read-only account",
            "default_region": "cn-hangzhou",
            "credentials": {"access_key_id": "test-id", "access_key_secret": "test-secret"},
        },
    )
    assert created.status_code == 200
    account_id = created.json()["id"]

    create_response = client.post(
        "/api/compute/instances",
        headers=auth["headers"],
        json={"account_id": account_id, "name": "new-instance"},
    )
    assert create_response.status_code == 501

    action_response = client.post(
        f"/api/compute/instances/i-1/start?account_id={account_id}",
        headers=auth["headers"],
    )
    assert action_response.status_code == 501
