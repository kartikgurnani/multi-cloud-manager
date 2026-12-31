"""Connection checks for providers whose resource adapters ship in later increments.

These checks validate credentials and account scope only. They deliberately do not
pretend that compute, storage, or networking inventory is available yet.
"""
from __future__ import annotations

import httpx


def test_cloud_connection(provider: str, credentials: dict, default_region: str = "") -> bool:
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
        if not isinstance(token, str) or not token.strip() or not isinstance(account_id, str) or not account_id.strip():
            raise ValueError("Cloudflare requires an API token and account ID.")
        response = httpx.get(
            f"https://api.cloudflare.com/client/v4/accounts/{account_id.strip()}",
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

    if provider == "oci":
        try:
            import oci
        except ImportError as exc:
            raise RuntimeError("OCI support requires the optional oci Python package.") from exc
        required = ("user", "fingerprint", "tenancy", "region")
        missing = [key for key in required if not credentials.get(key)]
        if missing:
            raise ValueError("OCI credentials are missing required fields: " + ", ".join(missing))
        if not credentials.get("key_content") and not credentials.get("key_file"):
            raise ValueError("OCI requires key_content or key_file for API-key authentication.")
        config = {key: credentials[key] for key in required}
        for key in ("key_content", "key_file", "pass_phrase"):
            if credentials.get(key):
                config[key] = credentials[key]
        oci.config.validate_config(config)
        identity = oci.identity.IdentityClient(config, timeout=(5, 10))
        identity.get_user(credentials["user"])
        return True

    raise ValueError("Connection validation is not implemented for this provider.")
