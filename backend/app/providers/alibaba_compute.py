"""Read-only Alibaba ECS inventory adapter for the shared compute contract."""
from __future__ import annotations

import json

from .alibaba_client import create_ecs_client, resolve_region
from .base import ComputeProvider, NormalizedInstance
from .cloud_connections import validate_cloud_connection


_PAGE_SIZE = 100
_STATE_MAP = {
    "pending": "pending",
    "starting": "pending",
    "running": "running",
    "stopping": "stopping",
    "stopped": "stopped",
    "rebooting": "rebooting",
    "saving": "stopping",
    "restoring": "pending",
    "deleting": "shutting-down",
    "expired": "terminated",
    "deleted": "terminated",
}


def _value(source, name: str):
    """Read an SDK model attribute or its JSON/PascalCase equivalent."""
    if source is None:
        return None
    if isinstance(source, dict):
        if name in source:
            return source[name]
        pascal_name = "".join(part.capitalize() for part in name.split("_"))
        return source.get(pascal_name)
    return getattr(source, name, None)


def _items(value) -> list:
    if value is None:
        return []
    return value if isinstance(value, list) else [value]


def _first_ip(addresses) -> str:
    values = _value(addresses, "ip_address")
    if isinstance(values, str):
        return values
    values = _items(values)
    return str(values[0]) if values and values[0] else ""


class AlibabaComputeProvider(ComputeProvider):
    """Alibaba ECS inventory using the V2 SDK; lifecycle operations remain read-only."""

    supports_mutations = False

    def _region(self, region: str | None = None) -> str:
        return resolve_region(self.credentials, region or self.default_region)

    def _client(self, region: str | None = None):
        return create_ecs_client(self.credentials, self._region(region))

    def test_connection(self) -> bool:
        return validate_cloud_connection("alibaba", self.credentials, self.default_region)

    def _describe(self, client, region: str, **filters):
        try:
            from alibabacloud_ecs20140526 import models as ecs_models
            from alibabacloud_tea_util import models as tea_models
        except ImportError as exc:
            raise RuntimeError("Alibaba Cloud ECS support requires the configured ECS Python SDK dependencies.") from exc

        request_values = {"region_id": region, "max_results": _PAGE_SIZE}
        request_values.update(filters)
        request = ecs_models.DescribeInstancesRequest(**request_values)
        runtime = tea_models.RuntimeOptions(connect_timeout=5000, read_timeout=10000)
        try:
            response = client.describe_instances_with_options(request, runtime)
        except Exception:
            # Alibaba SDK diagnostics can contain request details; expose only a safe hint.
            raise RuntimeError(
                "Alibaba Cloud ECS inventory request failed. Verify credentials, region, and ecs:DescribeInstances permission."
            ) from None
        body = _value(response, "body")
        if body is None:
            raise RuntimeError("Alibaba Cloud ECS returned an empty inventory response.")
        return body

    def _normalize(self, instance, region: str) -> NormalizedInstance:
        instance_id = _value(instance, "instance_id")
        if not instance_id:
            raise ValueError("Alibaba Cloud ECS returned an instance without an ID.")

        raw_status = str(_value(instance, "status") or "unknown").strip()
        status_key = raw_status.lower().replace("_", "-")
        tags = {}
        tag_group = _value(instance, "tags")
        for tag in _items(_value(tag_group, "tag")):
            key = _value(tag, "tag_key")
            if key is not None:
                tags[str(key)] = str(_value(tag, "tag_value") or "")

        public_ip = _first_ip(_value(instance, "public_ip_address"))
        if not public_ip:
            eip_address = _value(_value(instance, "eip_address"), "ip_address")
            public_ip = str(eip_address or "")

        vpc_attributes = _value(instance, "vpc_attributes")
        private_ip = _first_ip(_value(vpc_attributes, "private_ip_address"))
        if not private_ip:
            private_ip = _first_ip(_value(instance, "inner_ip_address"))
        if not private_ip:
            interfaces = _items(_value(_value(instance, "network_interfaces"), "network_interface"))
            private_ip = str(_value(interfaces[0], "primary_ip_address") or "") if interfaces else ""

        return NormalizedInstance(
            id=str(instance_id),
            provider="alibaba",
            account_id=self.account_id,
            name=str(_value(instance, "instance_name") or instance_id),
            status=_STATE_MAP.get(status_key, status_key),
            region=str(_value(instance, "region_id") or region),
            zone=str(_value(instance, "zone_id") or ""),
            size=str(_value(instance, "instance_type") or ""),
            public_ip=public_ip,
            private_ip=private_ip,
            tags=tags,
        )

    def list_instances(self, region: str | None = None) -> list[NormalizedInstance]:
        resolved_region = self._region(region)
        client = self._client(resolved_region)
        instances = []
        next_token = None
        seen_tokens = set()

        while True:
            filters = {"next_token": next_token} if next_token else {}
            body = self._describe(client, resolved_region, **filters)
            instances_group = _value(body, "instances")
            rows = _items(_value(instances_group, "instance"))
            instances.extend(self._normalize(item, resolved_region) for item in rows)

            token = _value(body, "next_token")
            if not token:
                break
            if token in seen_tokens:
                raise RuntimeError("Alibaba Cloud ECS returned a repeated pagination token.")
            seen_tokens.add(token)
            next_token = token

        return instances

    def get_instance(self, instance_id: str, region: str | None = None) -> NormalizedInstance:
        resolved_region = self._region(region)
        body = self._describe(
            self._client(resolved_region),
            resolved_region,
            instance_ids=json.dumps([instance_id]),
            max_results=10,
        )
        group = _value(body, "instances")
        rows = _items(_value(group, "instance"))
        if not rows:
            raise LookupError("Alibaba Cloud ECS instance was not found in the requested region.")
        return self._normalize(rows[0], resolved_region)

    def start_instance(self, instance_id: str, region: str | None = None) -> None:
        raise NotImplementedError("Alibaba Cloud ECS lifecycle actions are not supported yet.")

    def stop_instance(self, instance_id: str, region: str | None = None) -> None:
        raise NotImplementedError("Alibaba Cloud ECS lifecycle actions are not supported yet.")

    def reboot_instance(self, instance_id: str, region: str | None = None) -> None:
        raise NotImplementedError("Alibaba Cloud ECS lifecycle actions are not supported yet.")

    def delete_instance(self, instance_id: str, region: str | None = None) -> None:
        raise NotImplementedError("Alibaba Cloud ECS lifecycle actions are not supported yet.")
