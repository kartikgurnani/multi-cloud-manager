"""Baidu AI Cloud (BCC) compute adapter for the shared ComputeProvider contract."""
from __future__ import annotations

from .baidu_client import request_bce_json, resolve_region
from .base import ComputeProvider, NormalizedInstance

_PAGE_SIZE = 100
_STATE_MAP = {
    "creating": "pending",
    "starting": "pending",
    "running": "running",
    "stopping": "stopping",
    "stopped": "stopped",
    "rebooting": "rebooting",
    "rebuilding": "pending",
    "deleting": "shutting-down",
    "deleted": "terminated",
    "expired": "terminated",
    "error": "error",
}


class BaiduComputeProvider(ComputeProvider):
    """Baidu AI Cloud (BCC) virtual machines using BCE V1 HMAC-SHA256 signing."""

    def _region(self, region: str | None = None) -> str:
        return resolve_region(self.credentials, region or self.default_region)

    def test_connection(self) -> bool:
        payload = request_bce_json(
            "GET",
            "bcc",
            "/v2/instance",
            self.credentials,
            region=self._region(),
            params={"maxKeys": 1},
            timeout=10.0,
        )
        instances = payload.get("instances")
        if instances is not None and not isinstance(instances, list):
            raise RuntimeError("Baidu AI Cloud returned an unexpected instance-list response.")
        return True

    def _normalize(self, instance: dict, region: str) -> NormalizedInstance:
        instance_id = instance.get("id")
        if not instance_id:
            raise ValueError("Baidu AI Cloud BCC returned an instance without an ID.")

        raw_status = str(instance.get("status") or "unknown").strip().lower()
        tags = {}
        for tag in instance.get("tags") or []:
            if isinstance(tag, dict) and tag.get("tagKey") is not None:
                tags[str(tag["tagKey"])] = str(tag.get("tagValue") or "")

        return NormalizedInstance(
            id=str(instance_id),
            provider="baidu",
            account_id=self.account_id,
            name=str(instance.get("name") or instance_id),
            status=_STATE_MAP.get(raw_status, raw_status),
            region=region,
            zone=str(instance.get("zoneName") or ""),
            size=str(instance.get("instanceType") or instance.get("spec") or ""),
            public_ip=str(instance.get("publicIp") or ""),
            private_ip=str(instance.get("internalIp") or ""),
            tags=tags,
        )

    def list_instances(self, region: str | None = None) -> list[NormalizedInstance]:
        resolved_region = self._region(region)
        instances: list[NormalizedInstance] = []
        marker: str | None = None
        seen_markers: set[str] = set()

        while True:
            params: dict[str, object] = {"maxKeys": _PAGE_SIZE}
            if marker:
                params["marker"] = marker
            payload = request_bce_json(
                "GET",
                "bcc",
                "/v2/instance",
                self.credentials,
                region=resolved_region,
                params=params,
            )
            rows = payload.get("instances") or []
            if not isinstance(rows, list):
                raise RuntimeError("Baidu AI Cloud returned an unexpected instance-list response.")
            instances.extend(self._normalize(row, resolved_region) for row in rows)

            if not payload.get("isTruncated"):
                break
            next_marker = payload.get("nextMarker")
            if not next_marker:
                break
            if next_marker in seen_markers:
                raise RuntimeError("Baidu AI Cloud BCC returned a repeated pagination marker.")
            seen_markers.add(str(next_marker))
            marker = str(next_marker)

        return instances

    def get_instance(self, instance_id: str, region: str | None = None) -> NormalizedInstance:
        resolved_region = self._region(region)
        payload = request_bce_json(
            "GET",
            "bcc",
            f"/v2/instance/{instance_id}",
            self.credentials,
            region=resolved_region,
        )
        instance = payload.get("instance")
        if not isinstance(instance, dict):
            raise LookupError("Baidu AI Cloud BCC instance was not found.")
        return self._normalize(instance, resolved_region)

    def _action(self, instance_id: str, action: str, region: str | None = None) -> None:
        request_bce_json(
            "PUT",
            "bcc",
            f"/v2/instance/{instance_id}",
            self.credentials,
            region=self._region(region),
            params={action: ""},
        )

    def start_instance(self, instance_id: str, region: str | None = None) -> None:
        self._action(instance_id, "start", region=region)

    def stop_instance(self, instance_id: str, region: str | None = None) -> None:
        self._action(instance_id, "stop", region=region)

    def reboot_instance(self, instance_id: str, region: str | None = None) -> None:
        self._action(instance_id, "reboot", region=region)

    def delete_instance(self, instance_id: str, region: str | None = None) -> None:
        request_bce_json(
            "DELETE",
            "bcc",
            f"/v2/instance/{instance_id}",
            self.credentials,
            region=self._region(region),
        )
