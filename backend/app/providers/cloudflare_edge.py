"""Read-only Cloudflare edge inventory for accounts, zones and DNS records."""
from __future__ import annotations

import re
import httpx

API = "https://api.cloudflare.com/client/v4"


class CloudflareEdgeProvider:
    def __init__(self, account_id: str, credentials: dict):
        token = credentials.get("api_token")
        cloudflare_account_id = credentials.get("account_id")
        if not isinstance(token, str) or not token.strip():
            raise ValueError("Cloudflare requires an API token.")
        if not isinstance(cloudflare_account_id, str) or not re.fullmatch(r"[0-9a-fA-F]{32}", cloudflare_account_id):
            raise ValueError("Cloudflare account_id must be a 32-character hexadecimal account ID.")
        self.account_id = account_id
        self.token = token.strip()
        self.cloudflare_account_id = cloudflare_account_id

    def _get(self, path: str, params: dict | None = None) -> dict:
        response = httpx.get(
            f"{API}{path}",
            headers={"Authorization": f"Bearer {self.token}", "Accept": "application/json"},
            params=params or {},
            timeout=15.0,
        )
        if response.status_code in (401, 403):
            raise ValueError("Cloudflare rejected the token or account scope.")
        response.raise_for_status()
        payload = response.json()
        if payload.get("success") is not True:
            raise ValueError("Cloudflare did not return a successful API response.")
        return payload

    def list_zones(self) -> list[dict]:
        page = 1
        zones = []
        while True:
            payload = self._get(
                "/zones",
                {"account.id": self.cloudflare_account_id, "page": page, "per_page": 50},
            )
            for zone in payload.get("result") or []:
                plan = zone.get("plan") or {}
                zones.append({
                    "id": zone["id"],
                    "name": zone.get("name", ""),
                    "status": zone.get("status", "unknown"),
                    "paused": bool(zone.get("paused", False)),
                    "type": zone.get("type", ""),
                    "plan": plan.get("name", ""),
                    "account_id": self.account_id,
                })
            info = payload.get("result_info") or {}
            total_pages = info.get("total_pages")
            if total_pages is not None:
                if page >= int(total_pages):
                    break
            elif len(payload.get("result") or []) < 50:
                break
            page += 1
        return zones

    def list_dns_records(self, zone_id: str) -> list[dict]:
        if not re.fullmatch(r"[0-9a-fA-F]{32}", zone_id or ""):
            raise ValueError("A valid Cloudflare zone ID is required.")
        zone_payload = self._get(f"/zones/{zone_id}")
        zone_account = (zone_payload.get("result") or {}).get("account") or {}
        if zone_account.get("id") != self.cloudflare_account_id:
            raise ValueError("The requested zone does not belong to the connected Cloudflare account.")
        page = 1
        records = []
        while True:
            payload = self._get(
                f"/zones/{zone_id}/dns_records",
                {"page": page, "per_page": 100},
            )
            for record in payload.get("result") or []:
                records.append({
                    "id": record["id"],
                    "zone_id": zone_id,
                    "type": record.get("type", ""),
                    "name": record.get("name", ""),
                    "content": record.get("content", ""),
                    "ttl": record.get("ttl", 0),
                    "proxied": record.get("proxied"),
                    "locked": bool(record.get("locked", False)),
                })
            info = payload.get("result_info") or {}
            total_pages = info.get("total_pages")
            if total_pages is not None:
                if page >= int(total_pages):
                    break
            elif len(payload.get("result") or []) < 100:
                break
            page += 1
        return records
