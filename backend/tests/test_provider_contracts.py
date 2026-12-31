from abc import ABC
from dataclasses import asdict

import pytest

from app.providers.base import ComputeProvider, NormalizedInstance
from app.providers.aws import AwsComputeProvider
from app.providers.azure import AzureComputeProvider
from app.providers.gcp import GcpComputeProvider


@pytest.mark.parametrize(
    "provider_type",
    [AwsComputeProvider, AzureComputeProvider, GcpComputeProvider],
)
def test_compute_adapters_implement_the_shared_contract(provider_type):
    assert issubclass(provider_type, ComputeProvider)
    assert not provider_type.__abstractmethods__


def test_normalized_instance_has_stable_serializable_shape():
    instance = NormalizedInstance(
        id="i-123",
        provider="aws",
        account_id="account-1",
        name="web",
        status="running",
        region="us-east-1",
        zone="us-east-1a",
        size="t3.small",
        public_ip="203.0.113.10",
        private_ip="10.0.0.5",
        tags={"environment": "test"},
    )

    result = instance.to_dict()

    assert result == asdict(instance)
    assert result["provider"] in {"aws", "azure", "gcp"}
    assert result["tags"] == {"environment": "test"}
    assert "credentials" not in result
    assert "secret_access_key" not in result


@pytest.mark.parametrize(
    ("provider_type", "provider_name"),
    [
        (AwsComputeProvider, "aws"),
        (AzureComputeProvider, "azure"),
        (GcpComputeProvider, "gcp"),
    ],
)
def test_provider_identity_is_not_derived_from_credentials(provider_type, provider_name):
    adapter = provider_type(
        account_id="tenant-account",
        credentials={"placeholder": "not-a-real-secret"},
        default_region="test-region",
    )
    assert adapter.account_id == "tenant-account"
    assert isinstance(adapter, ComputeProvider)
    assert provider_name in {"aws", "azure", "gcp"}


def test_compute_provider_remains_abstract():
    assert issubclass(ComputeProvider, ABC)
    with pytest.raises(TypeError):
        ComputeProvider("account", {})
