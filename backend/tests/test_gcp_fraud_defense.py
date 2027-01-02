"""Unit and API tests for Google Cloud Platform Fraud Defense (reCAPTCHA Enterprise)."""
import httpx
import pytest

from app.providers.gcp_fraud_defense import GcpFraudDefenseProvider


def _provider(project_id: str = "demo-fraud-project") -> GcpFraudDefenseProvider:
    return GcpFraudDefenseProvider(
        "gcp-account-1",
        {
            "project_id": project_id,
            "service_account_info": {"type": "service_account", "project_id": project_id},
        },
        "us-central1",
    )


def _resp(method: str, url: str, payload: dict | None = None, status_code: int = 200):
    return httpx.Response(
        status_code,
        request=httpx.Request(method, url),
        json=payload if payload is not None else {},
    )


def test_list_keys_paginates_and_normalizes(monkeypatch):
    pages = {
        None: {
            "keys": [
                {
                    "name": "projects/demo-fraud-project/keys/sitekey-web-1",
                    "displayName": "Web Login Key",
                    "webSettings": {"allowedDomains": ["example.com"]},
                    "createTime": "2027-01-01T00:00:00Z",
                    "labels": {"env": "prod"},
                }
            ],
            "nextPageToken": "page-2",
        },
        "page-2": {
            "keys": [
                {
                    "name": "projects/demo-fraud-project/keys/sitekey-ios-2",
                    "displayName": "iOS App Key",
                    "iosSettings": {},
                }
            ]
        },
    }

    adapter = _provider()
    monkeypatch.setattr(adapter, "_access_token", lambda: "fake-oauth-token")

    def fake_request(method, url, **kwargs):
        assert url == "https://recaptchaenterprise.googleapis.com/v1/projects/demo-fraud-project/keys"
        assert kwargs["headers"]["Authorization"] == "Bearer fake-oauth-token"
        return _resp(method, url, pages[kwargs["params"].get("pageToken")])

    monkeypatch.setattr(httpx, "request", fake_request)
    keys = adapter.list_keys()
    assert [k["key_id"] for k in keys] == ["sitekey-web-1", "sitekey-ios-2"]
    assert keys[0]["platform"] == "web"
    assert keys[0]["labels"] == {"env": "prod"}
    assert keys[1]["platform"] == "ios"


def test_create_assessment_and_annotate(monkeypatch):
    adapter = _provider()
    monkeypatch.setattr(adapter, "_access_token", lambda: "fake-oauth-token")
    calls = []

    def fake_request(method, url, **kwargs):
        calls.append((method, url, kwargs.get("json")))
        if url.endswith("/assessments"):
            return _resp(
                method,
                url,
                {
                    "name": "projects/demo-fraud-project/assessments/assess-123",
                    "tokenProperties": {"valid": True, "action": "login"},
                    "riskAnalysis": {"score": 0.9, "reasons": []},
                },
            )
        return _resp(method, url, {})

    monkeypatch.setattr(httpx, "request", fake_request)
    result = adapter.create_assessment(
        site_key="6LeIxAcTAAAAAJcZ",
        token="client-token-abc",
        expected_action="login",
        user_ip_address="203.0.113.10",
    )
    assert result["valid"] is True
    assert result["score"] == 0.9
    assert result["name"] == "projects/demo-fraud-project/assessments/assess-123"

    annotated = adapter.annotate_assessment(
        assessment_name=result["name"],
        annotation="FRAUDULENT",
        reasons=["CHARGEBACK"],
    )
    assert annotated["annotated"] is True
    assert calls[1][0] == "POST"
    assert calls[1][1].endswith("/projects/demo-fraud-project/assessments/assess-123:annotate")


def test_annotate_rejects_cross_project_assessment():
    adapter = _provider("demo-fraud-project")
    with pytest.raises(ValueError, match="configured GCP project"):
        adapter.annotate_assessment(
            assessment_name="projects/other-project/assessments/assess-999",
            annotation="FRAUDULENT",
        )


def test_get_metrics_and_sanitized_errors(monkeypatch):
    adapter = _provider()
    monkeypatch.setattr(adapter, "_access_token", lambda: "fake-oauth-token")

    monkeypatch.setattr(
        httpx,
        "request",
        lambda method, url, **kwargs: _resp(
            method,
            url,
            {
                "name": "projects/demo-fraud-project/keys/6LeIxAcTAAAAAJcZ/metrics",
                "startTime": "2027-01-01T00:00:00Z",
                "scoreMetrics": [{"overallMetrics": {"scoreBuckets": {"10": 42}}}],
                "challengeMetrics": [],
            },
        ),
    )
    metrics = adapter.get_metrics("6LeIxAcTAAAAAJcZ")
    assert metrics["key_id"] == "6LeIxAcTAAAAAJcZ"
    assert len(metrics["score_metrics"]) == 1

    monkeypatch.setattr(
        httpx,
        "request",
        lambda method, url, **kwargs: _resp(method, url, {"error": "secret"}, status_code=403),
    )
    with pytest.raises(ValueError, match="rejected the credentials"):
        adapter.list_keys()


def test_api_enforces_tenant_isolation_and_gcp_provider(client):
    reg_a = client.post(
        "/api/v1/auth/register",
        json={"email": "fd-a@example.com", "password": "StrongPassword123!", "tenant_name": "FD A"},
    )
    reg_b = client.post(
        "/api/v1/auth/register",
        json={"email": "fd-b@example.com", "password": "StrongPassword123!", "tenant_name": "FD B"},
    )
    headers_a = {"Authorization": f"Bearer {reg_a.json()['access_token']}"}
    headers_b = {"Authorization": f"Bearer {reg_b.json()['access_token']}"}

    aws_acct = client.post(
        "/api/v1/cloud-accounts",
        headers=headers_a,
        json={
            "provider": "aws",
            "name": "AWS Acct",
            "default_region": "us-east-1",
            "credentials": {"access_key_id": "k", "secret_access_key": "s"},
        },
    ).json()
    assert (
        client.get(
            "/api/v1/gcp/fraud-defense/keys",
            headers=headers_a,
            params={"account_id": aws_acct["id"]},
        ).status_code
        == 400
    )

    gcp_acct = client.post(
        "/api/v1/cloud-accounts",
        headers=headers_a,
        json={
            "provider": "gcp",
            "name": "GCP Fraud Acct",
            "default_region": "us-central1",
            "credentials": {"project_id": "demo-fraud-project", "service_account_info": {}},
        },
    ).json()
    assert (
        client.get(
            "/api/v1/gcp/fraud-defense/keys",
            headers=headers_b,
            params={"account_id": gcp_acct["id"]},
        ).status_code
        == 404
    )
