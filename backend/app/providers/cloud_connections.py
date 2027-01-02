"""Connection checks for providers whose resource adapters ship in later increments.

These checks validate credentials and account scope only. They deliberately do not
pretend that compute, storage, or networking inventory is available yet.
"""
from __future__ import annotations

import re
import httpx
from .alibaba_client import create_ecs_client, resolve_region
from .baidu_client import request_bce_json, resolve_region as resolve_baidu_region
from .samsung_cloud_client import create_samsung_cloud_client


def validate_cloud_connection(provider: str, credentials: dict, default_region: str = "") -> bool:
    if provider == "baidu":
        region = resolve_baidu_region(credentials, default_region)
        payload = request_bce_json(
            "GET",
            "bcc",
            "/v2/instance",
            credentials,
            region=region,
            params={"maxKeys": 1},
            timeout=10.0,
        )
        instances = payload.get("instances")
        if instances is not None and not isinstance(instances, list):
            raise RuntimeError("Baidu AI Cloud returned an unexpected instance-list response.")
        return True

    if provider == "hetzner":
        token = credentials.get("token") or credentials.get("api_token")
        if not isinstance(token, str) or not token.strip():
            raise ValueError("Hetzner Cloud requires an API token.")
        response = httpx.get(
            "https://api.hetzner.cloud/v1/servers",
            headers={"Authorization": f"Bearer {token.strip()}", "Accept": "application/json"},
            params={"page": 1, "per_page": 1},
            timeout=10.0,
        )
        if response.status_code in (401, 403):
            raise ValueError("Hetzner Cloud rejected the token or its permissions.")
        response.raise_for_status()
        payload = response.json()
        if not isinstance(payload.get("servers"), list):
            raise RuntimeError("Hetzner Cloud returned an unexpected server-list response.")
        return True

    if provider == "digitalocean":
        token = credentials.get("token") or credentials.get("access_token")
        if not isinstance(token, str) or not token.strip():
            raise ValueError("DigitalOcean requires a personal access token.")
        response = httpx.get(
            "https://api.digitalocean.com/v2/account",
            headers={"Authorization": f"Bearer {token.strip()}"},
            timeout=10.0,
        )
        if response.status_code in (401, 403):
            raise ValueError("DigitalOcean rejected the token or its account permissions.")
        response.raise_for_status()
        return True

    if provider == "cloudflare":
        token = credentials.get("api_token")
        account_id = credentials.get("account_id")
        if not isinstance(token, str) or not token.strip():
            raise ValueError("Cloudflare requires an API token and account ID.")
        if not isinstance(account_id, str) or not re.fullmatch(r"[0-9a-fA-F]{32}", account_id):
            raise ValueError("Cloudflare account_id must be a 32-character hexadecimal account ID.")
        response = httpx.get(
            f"https://api.cloudflare.com/client/v4/accounts/{account_id}",
            headers={"Authorization": f"Bearer {token.strip()}"},
            timeout=10.0,
        )
        if response.status_code in (401, 403):
            raise ValueError("Cloudflare rejected the token or account scope.")
        response.raise_for_status()
        payload = response.json()
        if payload.get("success") is not True:
            raise ValueError("Cloudflare could not validate the account and token permissions.")
        return True

    if provider == "alibaba":
        region = resolve_region(credentials, default_region)
        try:
            from alibabacloud_ecs20140526 import models as ecs_models
            from alibabacloud_tea_util import models as tea_models
        except ImportError as exc:
            raise RuntimeError("Alibaba Cloud ECS support requires the configured ECS Python SDK dependencies.") from exc
        try:
            client = create_ecs_client(credentials, region)
            request = ecs_models.DescribeInstancesRequest(region_id=region, max_results=10)
            runtime = tea_models.RuntimeOptions(connect_timeout=5000, read_timeout=10000)
            client.describe_instances_with_options(request, runtime)
        except (ValueError, RuntimeError):
            raise
        except Exception:
            # SDK exception text may include request details; never expose it to callers.
            raise RuntimeError(
                "Alibaba Cloud ECS connection failed. Verify the credentials, region, and ecs:DescribeInstances permission."
            ) from None
        return True

    if provider == "samsung_cloud":
        # Constructing the client validates local fields only. Do not report a
        # successful connection until an official low-risk verification call exists.
        create_samsung_cloud_client(credentials, default_region)
        raise RuntimeError(
            "Samsung Cloud Platform live credential validation is not yet implemented. No API request was made."
        )

    if provider == "oci":
        try:
            import oci
        except ImportError as exc:
            raise RuntimeError("OCI support requires the optional oci Python package.") from exc
        required = ("user", "fingerprint", "tenancy", "region", "key_content")
        missing = [key for key in required if not credentials.get(key)]
        if missing:
            raise ValueError("OCI credentials are missing required fields: " + ", ".join(missing))
        # Accept key material, never a caller-controlled local filesystem path.
        config = {key: credentials[key] for key in ("user", "fingerprint", "tenancy", "region")}
        signer = oci.signer.Signer(
            config,
            private_key_content=credentials["key_content"],
            private_key_password=credentials.get("pass_phrase"),
        )
        identity = oci.identity.IdentityClient(config, signer=signer, timeout=(5, 10))
        identity.get_user(credentials["user"])
        return True

    raise ValueError("Connection validation is not implemented for this provider.")
