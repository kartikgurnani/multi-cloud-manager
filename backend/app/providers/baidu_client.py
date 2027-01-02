"""Shared Baidu AI Cloud (BCE) V1 request signer and HTTP helper.

Implements the documented BCE V1 HMAC-SHA256 signing algorithm using only the
Python standard library and ``httpx`` (already a core backend dependency).
"""
from __future__ import annotations

import datetime as dt
import hashlib
import hmac
import re
from urllib.parse import quote

import httpx

DEFAULT_REGION = "bj"
_DEFAULT_EXPIRATION_SECONDS = 1800
_REQUEST_TIMEOUT_SECONDS = 15.0

# Public Baidu AI Cloud (BCE) regions. Restricting hostnames prevents SSRF via
# untrusted region values stored on a cloud account or passed in query params.
SUPPORTED_REGIONS = frozenset({
    "bj",   # Beijing
    "gz",   # Guangzhou
    "su",   # Suzhou
    "hkg",  # Hong Kong
    "fwh",  # Wuhan
    "bd",   # Baoding
    "fsh",  # Shanghai
    "sin",  # Singapore
    "cd",   # Chengdu
})

_REGION_PATTERN = re.compile(r"^[a-z]{2,8}$")


def resolve_credentials(credentials: dict) -> tuple[str, str, str]:
    """Validate and return ``(access_key_id, secret_access_key, security_token)``."""
    if not isinstance(credentials, dict):
        raise ValueError("Baidu AI Cloud credentials must be a JSON object.")

    access_key_id = credentials.get("access_key_id") or credentials.get("ak")
    secret_access_key = credentials.get("secret_access_key") or credentials.get("sk")
    security_token = credentials.get("security_token") or credentials.get("token") or ""

    if not isinstance(access_key_id, str) or not access_key_id.strip():
        raise ValueError("Baidu AI Cloud requires access_key_id.")
    if not isinstance(secret_access_key, str) or not secret_access_key.strip():
        raise ValueError("Baidu AI Cloud requires secret_access_key.")
    if security_token and not isinstance(security_token, str):
        raise ValueError("Baidu AI Cloud security_token must be a string when provided.")

    return access_key_id.strip(), secret_access_key.strip(), security_token.strip()


def resolve_region(credentials: dict, region: str | None = None) -> str:
    """Resolve and validate a Baidu AI Cloud region code."""
    raw = region or (credentials.get("region") if isinstance(credentials, dict) else "") or DEFAULT_REGION
    normalized = str(raw).strip().lower()
    if not _REGION_PATTERN.match(normalized) or normalized not in SUPPORTED_REGIONS:
        supported = ", ".join(sorted(SUPPORTED_REGIONS))
        raise ValueError(f"Unsupported Baidu AI Cloud region '{normalized}'. Supported regions: {supported}.")
    return normalized


def _uri_encode(value: str, encode_slash: bool = True) -> str:
    safe = "-_.~" if encode_slash else "-_.~/"
    return quote(str(value), safe=safe)


def _canonical_query_string(params: dict | None) -> str:
    if not params:
        return ""
    pairs = []
    for key, value in params.items():
        if key.lower() == "authorization":
            continue
        encoded_key = _uri_encode(key)
        encoded_val = "" if value is None else _uri_encode(str(value))
        pairs.append((encoded_key, encoded_val))
    pairs.sort()
    return "&".join(f"{k}={v}" for k, v in pairs)


def _canonical_headers(headers: dict[str, str]) -> tuple[str, str]:
    normalized = {k.strip().lower(): str(v).strip() for k, v in headers.items()}
    signed_keys = sorted(
        key
        for key in normalized
        if key == "host"
        or key == "content-length"
        or key == "content-type"
        or key == "content-md5"
        or key.startswith("x-bce-")
    )
    canonical = "\n".join(f"{key}:{_uri_encode(normalized[key])}" for key in signed_keys)
    return canonical, ";".join(signed_keys)


def sign_bce_request(
    method: str,
    host: str,
    path: str,
    access_key_id: str,
    secret_access_key: str,
    params: dict | None = None,
    headers: dict[str, str] | None = None,
    timestamp: dt.datetime | None = None,
    expiration_seconds: int = _DEFAULT_EXPIRATION_SECONDS,
) -> dict[str, str]:
    """Build signed HTTP headers for a Baidu AI Cloud (BCE V1) API request."""
    ts = timestamp or dt.datetime.now(dt.timezone.utc)
    ts_iso = ts.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    req_headers: dict[str, str] = {"Host": host, "x-bce-date": ts_iso}
    if headers:
        req_headers.update(headers)

    auth_string_prefix = f"bce-auth-v1/{access_key_id}/{ts_iso}/{expiration_seconds}"
    signing_key = hmac.new(
        secret_access_key.encode("utf-8"),
        auth_string_prefix.encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()

    canonical_uri = _uri_encode(path if path.startswith("/") else f"/{path}", encode_slash=False)
    canonical_query = _canonical_query_string(params)
    canonical_hdrs, signed_headers = _canonical_headers(req_headers)
    canonical_request = "\n".join([method.upper(), canonical_uri, canonical_query, canonical_hdrs])

    signature = hmac.new(
        signing_key.encode("utf-8"),
        canonical_request.encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()

    req_headers["Authorization"] = f"{auth_string_prefix}/{signed_headers}/{signature}"
    return req_headers


def bcc_host(region: str) -> str:
    return f"bcc.{region}.baidubce.com"


def request_bce_json(
    method: str,
    service: str,
    path: str,
    credentials: dict,
    region: str | None = None,
    params: dict | None = None,
    json_body: dict | None = None,
    timeout: float = _REQUEST_TIMEOUT_SECONDS,
) -> dict:
    """Send a signed request to a Baidu AI Cloud (BCE) endpoint and return JSON."""
    access_key_id, secret_access_key, security_token = resolve_credentials(credentials)
    resolved_region = resolve_region(credentials, region)

    if service != "bcc":
        raise ValueError(f"Unsupported Baidu AI Cloud service '{service}'.")

    host = bcc_host(resolved_region)
    extra_headers: dict[str, str] = {"Accept": "application/json"}
    if json_body is not None:
        extra_headers["Content-Type"] = "application/json"
    if security_token:
        extra_headers["x-bce-security-token"] = security_token

    signed_headers = sign_bce_request(
        method=method,
        host=host,
        path=path,
        access_key_id=access_key_id,
        secret_access_key=secret_access_key,
        params=params,
        headers=extra_headers,
    )
    url = f"https://{host}{path}"

    try:
        response = httpx.request(
            method,
            url,
            headers=signed_headers,
            params=params,
            json=json_body,
            timeout=timeout,
        )
    except httpx.TimeoutException:
        raise RuntimeError("Baidu AI Cloud API request timed out.") from None
    except httpx.HTTPError:
        raise RuntimeError("Baidu AI Cloud API request failed due to a network error.") from None

    if response.status_code in (401, 403):
        raise ValueError("Baidu AI Cloud rejected the credentials or their permissions.")
    if response.status_code == 404:
        raise LookupError("Baidu AI Cloud resource was not found.")
    if response.status_code == 429:
        raise RuntimeError("Baidu AI Cloud API rate limit exceeded. Please retry later.")
    if response.status_code >= 500:
        raise RuntimeError(f"Baidu AI Cloud API returned a server error (HTTP {response.status_code}).")
    if response.status_code >= 400:
        raise RuntimeError(f"Baidu AI Cloud API request failed (HTTP {response.status_code}).")

    if not response.content:
        return {}
    try:
        data = response.json()
    except ValueError:
        raise RuntimeError("Baidu AI Cloud returned an invalid JSON response.") from None
    if not isinstance(data, dict):
        raise RuntimeError("Baidu AI Cloud returned an unexpected response payload.")
    return data
