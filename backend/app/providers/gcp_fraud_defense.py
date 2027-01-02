"""Google Cloud Platform Fraud Defense (reCAPTCHA Enterprise) adapter.

Uses the existing tenant GCP service-account credentials, ``google-auth``, and
``httpx`` (no additional third-party SDK dependencies required).
"""
from __future__ import annotations

import re

import httpx

_API_BASE = "https://recaptchaenterprise.googleapis.com/v1"
_SCOPES = ("https://www.googleapis.com/auth/cloud-platform",)
_PROJECT_ID_RE = re.compile(r"^[a-z][a-z0-9-]{4,28}[a-z0-9]$")
_SITE_KEY_RE = re.compile(r"^[A-Za-z0-9_-]{8,128}$")
_TIMEOUT_SECONDS = 15.0

ALLOWED_ANNOTATIONS = frozenset({
    "LEGITIMATE",
    "FRAUDULENT",
    "PASSWORD_CORRECT",
    "PASSWORD_INCORRECT",
})


class GcpFraudDefenseProvider:
    """Client for Google Cloud Fraud Defense / reCAPTCHA Enterprise REST API."""

    def __init__(self, account_id: str, credentials: dict, default_region: str = ""):
        self.account_id = account_id
        self.credentials = credentials if isinstance(credentials, dict) else {}
        self.default_region = default_region

    def _project_id(self) -> str:
        project_id = str(self.credentials.get("project_id") or "").strip()
        if not _PROJECT_ID_RE.match(project_id):
            raise ValueError("GCP Fraud Defense requires a valid GCP project_id.")
        return project_id

    def _site_key(self, site_key: str) -> str:
        cleaned = str(site_key or "").strip()
        if not _SITE_KEY_RE.match(cleaned):
            raise ValueError("Invalid reCAPTCHA Enterprise site key format.")
        return cleaned

    def _access_token(self) -> str:
        sa_info = self.credentials.get("service_account_info")
        if not isinstance(sa_info, dict) or not sa_info:
            raise ValueError("GCP Fraud Defense requires service_account_info credentials.")
        try:
            from google.auth.transport.requests import Request
            from google.oauth2 import service_account
        except ImportError as exc:
            raise RuntimeError("GCP Fraud Defense requires the google-auth package.") from exc

        try:
            creds = service_account.Credentials.from_service_account_info(sa_info, scopes=_SCOPES)
            creds.refresh(Request())
            token = creds.token
        except Exception:
            raise ValueError("GCP Fraud Defense failed to authenticate with the provided service account.") from None
        if not token:
            raise ValueError("GCP Fraud Defense could not obtain an access token.")
        return str(token)

    def _request(self, method: str, path: str, params: dict | None = None, json_body: dict | None = None) -> dict:
        token = self._access_token()
        url = f"{_API_BASE}{path}"
        headers = {
            "Authorization": f"Bearer {token}",
            "Accept": "application/json",
        }
        if json_body is not None:
            headers["Content-Type"] = "application/json"

        try:
            response = httpx.request(
                method,
                url,
                headers=headers,
                params=params,
                json=json_body,
                timeout=_TIMEOUT_SECONDS,
            )
        except httpx.TimeoutException:
            raise RuntimeError("GCP Fraud Defense API request timed out.") from None
        except httpx.HTTPError:
            raise RuntimeError("GCP Fraud Defense API request failed due to a network error.") from None

        if response.status_code in (401, 403):
            raise ValueError("GCP Fraud Defense rejected the credentials or IAM permissions.")
        if response.status_code == 404:
            raise LookupError("GCP Fraud Defense resource was not found.")
        if response.status_code == 429:
            raise RuntimeError("GCP Fraud Defense API rate limit exceeded. Please retry later.")
        if response.status_code >= 500:
            raise RuntimeError(f"GCP Fraud Defense API returned a server error (HTTP {response.status_code}).")
        if response.status_code >= 400:
            raise RuntimeError(f"GCP Fraud Defense API request failed (HTTP {response.status_code}).")

        if not response.content:
            return {}
        try:
            data = response.json()
        except ValueError:
            raise RuntimeError("GCP Fraud Defense returned an invalid JSON response.") from None
        if not isinstance(data, dict):
            raise RuntimeError("GCP Fraud Defense returned an unexpected response payload.")
        return data

    def _normalize_key(self, raw: dict) -> dict:
        name = str(raw.get("name") or "")
        key_id = name.rsplit("/", 1)[-1] if "/" in name else name
        platform = "unknown"
        if raw.get("webSettings") is not None:
            platform = "web"
        elif raw.get("androidSettings") is not None:
            platform = "android"
        elif raw.get("iosSettings") is not None:
            platform = "ios"
        elif raw.get("expressSettings") is not None:
            platform = "express"
        return {
            "name": name,
            "key_id": key_id,
            "display_name": str(raw.get("displayName") or key_id),
            "platform": platform,
            "create_time": str(raw.get("createTime") or ""),
            "labels": {str(k): str(v) for k, v in (raw.get("labels") or {}).items()},
        }

    def list_keys(self) -> list[dict]:
        project_id = self._project_id()
        keys: list[dict] = []
        page_token: str | None = None
        seen_tokens: set[str] = set()

        while True:
            params: dict[str, object] = {"pageSize": 100}
            if page_token:
                params["pageToken"] = page_token
            payload = self._request("GET", f"/projects/{project_id}/keys", params=params)
            rows = payload.get("keys") or []
            if not isinstance(rows, list):
                raise RuntimeError("GCP Fraud Defense returned an unexpected key list response.")
            keys.extend(self._normalize_key(item) for item in rows if isinstance(item, dict))

            next_token = payload.get("nextPageToken")
            if not next_token:
                break
            if next_token in seen_tokens:
                raise RuntimeError("GCP Fraud Defense returned a repeated pagination token.")
            seen_tokens.add(str(next_token))
            page_token = str(next_token)

        return keys

    def create_assessment(
        self,
        site_key: str,
        token: str,
        expected_action: str,
        user_ip_address: str | None = None,
        user_agent: str | None = None,
        hashed_account_id: str | None = None,
    ) -> dict:
        project_id = self._project_id()
        cleaned_key = self._site_key(site_key)
        event: dict[str, object] = {
            "token": token,
            "siteKey": cleaned_key,
            "expectedAction": expected_action,
        }
        if user_ip_address:
            event["userIpAddress"] = user_ip_address
        if user_agent:
            event["userAgent"] = user_agent
        if hashed_account_id:
            event["hashedAccountId"] = hashed_account_id

        payload = self._request(
            "POST",
            f"/projects/{project_id}/assessments",
            json_body={"event": event},
        )
        token_props = payload.get("tokenProperties") or {}
        risk = payload.get("riskAnalysis") or {}
        return {
            "name": str(payload.get("name") or ""),
            "valid": bool(token_props.get("valid", False)),
            "invalid_reason": str(token_props.get("invalidReason") or ""),
            "action": str(token_props.get("action") or ""),
            "score": float(risk.get("score", 0.0)) if risk.get("score") is not None else 0.0,
            "reasons": [str(r) for r in (risk.get("reasons") or [])],
            "extended_verdict_reasons": [str(r) for r in (risk.get("extendedVerdictReasons") or [])],
        }

    def annotate_assessment(
        self,
        assessment_name: str,
        annotation: str,
        reasons: list[str] | None = None,
        hashed_account_id: str | None = None,
    ) -> dict:
        project_id = self._project_id()
        prefix = f"projects/{project_id}/assessments/"
        cleaned_name = str(assessment_name or "").strip()
        if not cleaned_name.startswith(prefix) or len(cleaned_name) <= len(prefix) or "/" in cleaned_name[len(prefix):]:
            raise ValueError("assessment_name must belong to the configured GCP project.")
        normalized_annotation = str(annotation or "").strip().upper()
        if normalized_annotation not in ALLOWED_ANNOTATIONS:
            allowed = ", ".join(sorted(ALLOWED_ANNOTATIONS))
            raise ValueError(f"annotation must be one of: {allowed}.")

        body: dict[str, object] = {"annotation": normalized_annotation}
        if reasons:
            body["reasons"] = [str(r).strip().upper() for r in reasons if str(r).strip()]
        if hashed_account_id:
            body["hashedAccountId"] = hashed_account_id

        self._request("POST", f"/{cleaned_name}:annotate", json_body=body)
        return {"annotated": True, "name": cleaned_name, "annotation": normalized_annotation}

    def get_metrics(self, site_key: str) -> dict:
        project_id = self._project_id()
        cleaned_key = self._site_key(site_key)
        payload = self._request("GET", f"/projects/{project_id}/keys/{cleaned_key}/metrics")
        score_metrics = payload.get("scoreMetrics") or []
        challenge_metrics = payload.get("challengeMetrics") or []
        return {
            "name": str(payload.get("name") or f"projects/{project_id}/keys/{cleaned_key}/metrics"),
            "key_id": cleaned_key,
            "start_time": str(payload.get("startTime") or ""),
            "score_metrics": score_metrics if isinstance(score_metrics, list) else [],
            "challenge_metrics": challenge_metrics if isinstance(challenge_metrics, list) else [],
        }
