"""Fastly CDN inventory and controlled cache purge operations."""
from urllib.parse import quote, urlparse

import httpx
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field

from ..config import settings
from ..deps import get_current_user, require_write_role
from ..models import User

router = APIRouter(prefix="/cdn", tags=["cdn-manager"])
API = "https://api.fastly.com"


def _headers():
    if not settings.fastly_api_token.strip():
        raise HTTPException(503, "Fastly is not configured. Set FASTLY_API_TOKEN on the backend.")
    return {"Fastly-Key": settings.fastly_api_token.strip(), "Accept": "application/json"}


def _request(method: str, path: str, params: dict | None = None):
    try:
        response = httpx.request(method, f"{API}{path}", headers=_headers(), params=params, timeout=15.0)
    except httpx.HTTPError:
        raise HTTPException(502, "Fastly could not be reached. Retry after checking provider availability.")
    if response.status_code in (401, 403):
        raise HTTPException(502, "Fastly rejected the configured token or its permissions.")
    if response.status_code == 404:
        raise HTTPException(404, "The requested Fastly resource was not found.")
    if response.status_code >= 400:
        raise HTTPException(502, f"Fastly API returned HTTP {response.status_code}.")
    if not response.content:
        return {}
    return response.json()


@router.get("/status")
def status(user: User = Depends(get_current_user)):
    configured = bool(settings.fastly_api_token.strip())
    if not configured:
        return {"configured": False, "provider": "fastly"}
    payload = _request("GET", "/current_user")
    return {"configured": True, "provider": "fastly", "login": payload.get("login"), "name": payload.get("name")}


@router.get("/services")
def services(user: User = Depends(get_current_user), limit: int = Query(50, ge=1, le=100)):
    payload = _request("GET", "/service")
    items = payload if isinstance(payload, list) else payload.get("data", [])
    return {"services": items[:limit]}


@router.get("/services/{service_id}/versions")
def versions(service_id: str, user: User = Depends(get_current_user)):
    if not service_id or len(service_id) > 64:
        raise HTTPException(400, "Invalid Fastly service ID.")
    payload = _request("GET", f"/service/{quote(service_id, safe='')}/version")
    return {"versions": payload if isinstance(payload, list) else payload.get("data", [])}


@router.get("/services/{service_id}/domains")
def domains(service_id: str, user: User = Depends(get_current_user)):
    if not service_id or len(service_id) > 64:
        raise HTTPException(400, "Invalid Fastly service ID.")
    payload = _request("GET", f"/service/{quote(service_id, safe='')}/domain")
    return {"domains": payload if isinstance(payload, list) else payload.get("data", [])}


class PurgeRequest(BaseModel):
    url: str = Field(min_length=8, max_length=2048)


@router.post("/purge")
def purge(body: PurgeRequest, user: User = Depends(require_write_role)):
    parsed = urlparse(body.url)
    if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
        raise HTTPException(400, "Cache purge requires a valid HTTPS URL without embedded credentials.")
    _request("POST", f"/purge/{quote(body.url, safe='')}")
    return {"purged": True, "url": body.url}
