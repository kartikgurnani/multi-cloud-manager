"""Generic Samsung Cloud Platform Open API transport foundation.

Resource-specific providers should use this client only after their API endpoint,
version, permissions, and response contract have been verified against SCP docs.
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import re
import time

import httpx

SCP_ENVIRONMENTS = {"s", "g", "e", "k"}
SCP_API_CATEGORIES = (
    "compute",
    "storage",
    "container",
    "networking",
    "database",
    "data-analytics",
    "application-service",
    "security",
    "management",
    "platform",
    "financial-management",
    "ai-ml",
    "developer-tools",
)
_SERVICE_SLUG = re.compile(r"^[a-z][a-z0-9-]*$")
_REGION = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


def _required_secret(credentials: dict, key: str) -> str:
    value = credentials.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"Samsung Cloud Platform requires {key}.")
    return value.strip()


class SamsungCloudPlatformClient:
    """Send signed requests to a service-specific Samsung Cloud Platform API."""

    def __init__(self, credentials: dict, default_region: str = "", timeout: float = 10.0):
        self.access_key_id = _required_secret(credentials, "access_key_id")
        self.access_key_secret = _required_secret(credentials, "access_key_secret")
        security_token = credentials.get("security_token")
        if security_token is not None and not isinstance(security_token, str):
            raise ValueError("Samsung Cloud Platform security_token must be a string.")
        self.security_token = (security_token or "").strip()
        self.environment = str(credentials.get("environment") or "").strip().lower()
        if self.environment not in SCP_ENVIRONMENTS:
            raise ValueError("Samsung Cloud Platform environment must be one of: s, g, e, k.")

        self.region = str(default_region or credentials.get("region") or "").strip().lower()
        if self.region and not _REGION.fullmatch(self.region):
            raise ValueError("Samsung Cloud Platform region has an invalid format.")
        self.timeout = timeout
        self.client_type = "Openapi"

    def _service_url(self, service: str, path: str) -> str:
        service = str(service or "").strip().lower()
        if not _SERVICE_SLUG.fullmatch(service):
            raise ValueError("Samsung Cloud Platform service must be a lowercase service slug.")
        if not path.startswith("/") or path.startswith("//"):
            raise ValueError("Samsung Cloud Platform API path must be an absolute path.")

        if service == "identity":
            host = f"identity.{self.environment}.samsungsdscloud.com"
        else:
            if not self.region:
                raise ValueError("A Samsung Cloud Platform region is required for this service.")
            host = f"{service}.{self.region}.{self.environment}.samsungsdscloud.com"
        return f"https://{host}{path}"

    def _signature(self, method: str, url: str, timestamp: str) -> str:
        message = f"{method}{url}{timestamp}{self.access_key_id}{self.client_type}"
        digest = hmac.new(
            self.access_key_secret.encode("utf-8"),
            message.encode("utf-8"),
            hashlib.sha256,
        ).digest()
        return base64.b64encode(digest).decode("ascii")

    def request(
        self,
        method: str,
        service: str,
        path: str,
        api_version: str,
        *,
        params: dict | None = None,
        json_body=None,
        language: str = "en-US",
    ):
        """Call one SCP Open API endpoint using the documented common auth headers."""
        method = str(method or "").strip().upper()
        if method not in {"GET", "POST", "PUT", "PATCH", "DELETE"}:
            raise ValueError("Samsung Cloud Platform method must be GET, POST, PUT, PATCH, or DELETE.")
        if not isinstance(api_version, str) or not api_version.strip():
            raise ValueError("Samsung Cloud Platform API version is required for each request.")
        if not isinstance(language, str) or not language.strip():
            raise ValueError("Samsung Cloud Platform language must not be empty.")

        url = httpx.URL(self._service_url(service, path)).copy_merge_params(params or {})
        url_text = str(url)
        timestamp = str(int(time.time() * 1000))
        headers = {
            "Scp-Accesskey": self.access_key_id,
            "Scp-Signature": self._signature(method, url_text, timestamp),
            "Scp-Timestamp": timestamp,
            "Scp-ClientType": self.client_type,
            "Scp-Api-Version": api_version.strip(),
            "Accept-Language": language.strip(),
        }
        if self.security_token:
            headers["Scp-Session-Token"] = self.security_token

        try:
            response = httpx.request(
                method,
                url_text,
                headers=headers,
                json=json_body,
                timeout=self.timeout,
            )
        except httpx.RequestError:
            raise RuntimeError("Samsung Cloud Platform API request failed before a response was received.") from None

        if response.status_code < 200 or response.status_code >= 300:
            raise RuntimeError(f"Samsung Cloud Platform API request failed with HTTP {response.status_code}.")
        if not response.content:
            return None
        try:
            return response.json()
        except ValueError:
            raise RuntimeError("Samsung Cloud Platform API returned a non-JSON response.") from None


def create_samsung_cloud_client(credentials: dict, default_region: str = "") -> SamsungCloudPlatformClient:
    """Create a validated client without network activity."""
    return SamsungCloudPlatformClient(credentials, default_region)
