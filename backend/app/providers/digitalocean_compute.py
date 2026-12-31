"""DigitalOcean Droplet adapter for the shared compute contract."""
from __future__ import annotations

import httpx

from .base import ComputeProvider, NormalizedInstance
from .cloud_connections import validate_cloud_connection

API = "https://api.digitalocean.com/v2"
STATE_MAP = {
    "active": "running",
    "off": "stopped",
    "new": "pending",
    "archive": "terminated",
}


class DigitalOceanComputeProvider(ComputeProvider):
    """DigitalOcean Droplets using a scoped personal access token."""

    def _headers(self) -> dict:
        token = self.credentials.get("token") or self.credentials.get("access_token")
        if not isinstance(token, str) or not token.strip():
            raise ValueError("DigitalOcean requires a personal access token.")
        return {"Authorization": f"Bearer {token.strip()}", "Accept": "application/json"}

    def _request(self, method: str, path: str, **kwargs):
        response = httpx.request(
            method,
            f"{API}{path}",
            headers=self._headers(),
            timeout=15.0,
            **kwargs,
        )
        if response.status_code in (401, 403):
            raise ValueError("DigitalOcean rejected the token or its account permissions.")
        response.raise_for_status()
        return response

    def test_connection(self) -> bool:
        return validate_cloud_connection("digitalocean", self.credentials, self.default_region)

    def _normalize(self, droplet: dict) -> NormalizedInstance:
        networks = (droplet.get("networks") or {}).get("v4", [])
        public_ip = next((n.get("ip_address", "") for n in networks if n.get("type") == "public"), "")
        private_ip = next((n.get("ip_address", "") for n in networks if n.get("type") == "private"), "")
        tags = {str(tag): "true" for tag in droplet.get("tags", [])}
        region = (droplet.get("region") or {}).get("slug", "")
        return NormalizedInstance(
            id=str(droplet["id"]),
            provider="digitalocean",
            account_id=self.account_id,
            name=droplet.get("name") or str(droplet["id"]),
            status=STATE_MAP.get(droplet.get("status", "unknown"), droplet.get("status", "unknown")),
            region=region,
            zone=region,
            size=droplet.get("size_slug", ""),
            public_ip=public_ip,
            private_ip=private_ip,
            tags=tags,
        )

    def list_instances(self, region: str | None = None) -> list[NormalizedInstance]:
        page = 1
        instances = []
        while True:
            payload = self._request(
                "GET", "/droplets", params={"page": page, "per_page": 200}
            ).json()
            droplets = payload.get("droplets") or []
            instances.extend(self._normalize(droplet) for droplet in droplets)
            next_page = (payload.get("links") or {}).get("pages", {}).get("next")
            if not next_page:
                break
            page += 1
        return [i for i in instances if not region or i.region == region]

    def get_instance(self, instance_id: str, region: str | None = None) -> NormalizedInstance:
        payload = self._request("GET", f"/droplets/{instance_id}").json()
        return self._normalize(payload["droplet"])

    def _action(self, instance_id: str, action: str) -> None:
        self._request("POST", f"/droplets/{instance_id}/actions", json={"type": action})

    def start_instance(self, instance_id: str, region: str | None = None) -> None:
        self._action(instance_id, "power_on")

    def stop_instance(self, instance_id: str, region: str | None = None) -> None:
        self._action(instance_id, "power_off")

    def reboot_instance(self, instance_id: str, region: str | None = None) -> None:
        self._action(instance_id, "reboot")

    def delete_instance(self, instance_id: str, region: str | None = None) -> None:
        self._action(instance_id, "destroy")
