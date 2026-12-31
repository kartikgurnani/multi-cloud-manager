"""OCI Compute adapter implementing the shared compute contract.

The adapter uses tenancy-scoped instance listing and OCI API-key signing. It keeps
OCI-specific lifecycle states and SDK details inside this module.
"""
from __future__ import annotations

from .base import ComputeProvider, NormalizedInstance


STATE_MAP = {
    "PROVISIONING": "pending",
    "STARTING": "pending",
    "RUNNING": "running",
    "STOPPING": "stopping",
    "STOPPED": "stopped",
    "TERMINATING": "shutting-down",
    "TERMINATED": "terminated",
}


class OciComputeProvider(ComputeProvider):
    """OCI Compute using credentials with user/fingerprint/tenancy/region/key_content."""

    def __init__(self, account_id: str, credentials: dict, default_region: str = ""):
        super().__init__(account_id, credentials, default_region)
        try:
            import oci
        except ImportError as exc:
            raise RuntimeError("OCI compute support requires the oci Python package.") from exc
        self.oci = oci

    def _config(self, region: str | None = None) -> dict:
        c = self.credentials
        required = ("user", "fingerprint", "tenancy", "key_content")
        missing = [key for key in required if not c.get(key)]
        if missing:
            raise ValueError("OCI credentials are missing required fields: " + ", ".join(missing))
        resolved_region = region or self.default_region or c.get("region")
        if not resolved_region:
            raise ValueError("OCI region is required.")
        return {key: c[key] for key in ("user", "fingerprint", "tenancy")} | {
            "region": resolved_region
        }

    def _signer(self, config: dict):
        return self.oci.signer.Signer(
            config,
            private_key_content=self.credentials["key_content"],
            private_key_password=self.credentials.get("pass_phrase"),
        )

    def _client(self, region: str | None = None):
        config = self._config(region)
        return self.oci.core.ComputeClient(
            config, signer=self._signer(config), timeout=(5, 20)
        )

    def test_connection(self) -> bool:
        config = self._config()
        identity = self.oci.identity.IdentityClient(
            config, signer=self._signer(config), timeout=(5, 10)
        )
        identity.get_user(self.credentials["user"])
        return True

    def _normalize(self, instance, region: str | None = None) -> NormalizedInstance:
        state = getattr(instance, "lifecycle_state", "UNKNOWN")
        tags = dict(getattr(instance, "freeform_tags", None) or {})
        for namespace, values in (getattr(instance, "defined_tags", None) or {}).items():
            for key, value in values.items():
                tags[f"{namespace}.{key}"] = str(value)
        return NormalizedInstance(
            id=instance.id,
            provider="oci",
            account_id=self.account_id,
            name=getattr(instance, "display_name", None) or instance.id,
            status=STATE_MAP.get(state, state.lower().replace("_", "-")),
            region=region or self.default_region or self.credentials.get("region", ""),
            zone=getattr(instance, "availability_domain", "") or "",
            size=getattr(instance, "shape", "") or "",
            tags=tags,
        )

    def list_instances(self, region: str | None = None) -> list[NormalizedInstance]:
        client = self._client(region)
        response = self.oci.pagination.list_call_get_all_results(
            client.list_instances,
            compartment_id=self.credentials["tenancy"],
        )
        return [self._normalize(instance, region) for instance in response.data]

    def get_instance(self, instance_id: str, region: str | None = None) -> NormalizedInstance:
        instance = self._client(region).get_instance(instance_id).data
        return self._normalize(instance, region)

    def start_instance(self, instance_id: str, region: str | None = None) -> None:
        self._client(region).instance_action(instance_id, "START")

    def stop_instance(self, instance_id: str, region: str | None = None) -> None:
        self._client(region).instance_action(instance_id, "STOP")

    def reboot_instance(self, instance_id: str, region: str | None = None) -> None:
        self._client(region).instance_action(instance_id, "SOFTRESET")

    def delete_instance(self, instance_id: str, region: str | None = None) -> None:
        self._client(region).terminate_instance(instance_id, preserve_boot_volume=False)
