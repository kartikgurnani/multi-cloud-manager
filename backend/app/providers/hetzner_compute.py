"""Hetzner Cloud server adapter using the public v1 REST API."""
from __future__ import annotations

import httpx

from .base import ComputeProvider, NormalizedInstance

API = "https://api.hetzner.cloud/v1"
STATE_MAP = {
    "initializing": "pending",
    "starting": "pending",
    "running": "running",
    "stopping": "stopping",
    "off": "stopped",
    "deleting": "shutting-down",
    "rebuilding": "pending",
    "migrating": "pending",
    "unknown": "unknown",
}


class HetznerComputeProvider(ComputeProvider):
    """Hetzner Cloud servers; credentials contain a scoped API token."""

    def _headers(self) -> dict:
        token = self.credentials.get("token") or self.credentials.get("api_token")
        if not isinstance(token, str) or not token.strip():
            raise ValueError("Hetzner Cloud requires an API token.")
        return {"Authorization": f"Bearer {token.strip()}", "Accept": "application/json"}

    def _request(self, method: str, path: str, **kwargs):
        response = httpx.request(
            method, f"{API}{path}", headers=self._headers(), timeout=15.0, **kwargs
        )
        if response.status_code in (401, 403):
            raise ValueError("Hetzner Cloud rejected the token or its permissions.")
        response.raise_for_status()
        return response

    def test_connection(self) -> bool:
        self._request("GET", "/servers", params={"page": 1, "per_page": 1})
        return True

    def _normalize(self, server: dict) -> NormalizedInstance:
        public_net = server.get("public_net") or {}
        ipv4 = public_net.get("ipv4") or {}
        private_ips = [
            str(item.get("ip")) for item in (server.get("private_net") or [])
            if item.get("ip")
        ]
        datacenter = server.get("datacenter") or {}
        location = datacenter.get("location") or {}
        server_type = server.get("server_type") or {}
        return NormalizedInstance(
            id=str(server["id"]),
            provider="hetzner",
            account_id=self.account_id,
            name=server.get("name") or str(server["id"]),
            status=STATE_MAP.get(server.get("status", "unknown"), server.get("status", "unknown")),
            region=location.get("name") or self.default_region,
            zone=datacenter.get("name", ""),
            size=server_type.get("name", ""),
            public_ip=ipv4.get("ip") or "",
            private_ip=private_ips[0] if private_ips else "",
            tags={str(key): str(value) for key, value in (server.get("labels") or {}).items()},
        )

    def list_instances(self, region: str | None = None) -> list[NormalizedInstance]:
        page = 1
        instances = []
        while True:
            payload = self._request(
                "GET", "/servers", params={"page": page, "per_page": 50}
            ).json()
            instances.extend(self._normalize(server) for server in payload.get("servers", []))
            pagination = (payload.get("meta") or {}).get("pagination") or {}
            next_page = pagination.get("next_page")
            if not next_page:
                break
            page = int(next_page)
        return [item for item in instances if not region or item.region == region]

    def get_instance(self, instance_id: str, region: str | None = None) -> NormalizedInstance:
        payload = self._request("GET", f"/servers/{instance_id}").json()
        return self._normalize(payload["server"])

    def _action(self, instance_id: str, action: str) -> None:
        self._request("POST", f"/servers/{instance_id}/actions/{action}")

    def start_instance(self, instance_id: str, region: str | None = None) -> None:
        self._action(instance_id, "poweron")

    def stop_instance(self, instance_id: str, region: str | None = None) -> None:
        self._action(instance_id, "poweroff")

    def reboot_instance(self, instance_id: str, region: str | None = None) -> None:
        self._action(instance_id, "reboot")

    def delete_instance(self, instance_id: str, region: str | None = None) -> None:
        self._request("DELETE", f"/servers/{instance_id}")
