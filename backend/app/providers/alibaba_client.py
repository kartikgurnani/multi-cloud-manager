"""Small, lazy-loaded client factory for the Alibaba Cloud ECS foundation."""
from __future__ import annotations

import re


_REGION_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


def resolve_region(credentials: dict, region: str | None = None) -> str:
    """Resolve and validate an ECS region without accepting a custom endpoint."""
    resolved = region or credentials.get("region_id") or credentials.get("region")
    if not isinstance(resolved, str) or not _REGION_RE.fullmatch(resolved.strip()):
        raise ValueError("Alibaba Cloud requires a valid default region, such as cn-hangzhou.")
    return resolved.strip()


def create_ecs_client(credentials: dict, region: str | None = None):
    """Build an ECS SDK client from decrypted AccessKey or temporary STS credentials.

    Vendor SDK imports are deliberately kept inside this function so importing the
    application does not load Alibaba SDK modules or perform network work.
    """
    if not isinstance(credentials, dict):
        raise ValueError("Alibaba Cloud credentials must be an object.")
    access_key_id = credentials.get("access_key_id")
    access_key_secret = credentials.get("access_key_secret")
    missing = [
        key for key, value in (
            ("access_key_id", access_key_id),
            ("access_key_secret", access_key_secret),
        )
        if not isinstance(value, str) or not value.strip()
    ]
    if missing:
        raise ValueError("Alibaba Cloud credentials are missing required fields: " + ", ".join(missing))

    resolved_region = resolve_region(credentials, region)
    security_token = credentials.get("security_token")
    if security_token is not None and (not isinstance(security_token, str) or not security_token.strip()):
        raise ValueError("Alibaba Cloud security_token must be a non-empty string when supplied.")

    try:
        from alibabacloud_ecs20140526.client import Client as EcsClient
        from alibabacloud_tea_openapi.models import Config
    except ImportError as exc:
        raise RuntimeError("Alibaba Cloud ECS support requires the configured ECS Python SDK dependencies.") from exc

    config_values = {
        "access_key_id": access_key_id.strip(),
        "access_key_secret": access_key_secret.strip(),
        "region_id": resolved_region,
        "endpoint": f"ecs.{resolved_region}.aliyuncs.com",
        "connect_timeout": 5000,
        "read_timeout": 10000,
    }
    if security_token:
        config_values["security_token"] = security_token.strip()
    return EcsClient(Config(**config_values))
