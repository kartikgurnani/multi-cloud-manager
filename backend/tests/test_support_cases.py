"""Tests for tenant-scoped support and case management API."""


def _register(client, email: str, tenant_name: str):
    resp = client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": "StrongPassword123!", "tenant_name": tenant_name},
    )
    assert resp.status_code == 200
    return {"Authorization": f"Bearer {resp.json()['access_token']}"}


def test_support_case_crud_comments_and_stats(client):
    headers = _register(client, "support-owner@example.com", "Support Tenant")

    created = client.post(
        "/api/v1/support/cases",
        headers=headers,
        json={
            "title": "GCP quota increase request",
            "description": "Need additional regional GPUs in us-central1.",
            "severity": "high",
            "category": "quota",
            "provider": "gcp",
            "external_case_id": "GCP-99881",
        },
    )
    assert created.status_code == 201
    case_id = created.json()["id"]
    assert created.json()["status"] == "open"
    assert created.json()["external_case_id"] == "GCP-99881"

    listed = client.get("/api/v1/support/cases", headers=headers, params={"provider": "gcp"})
    assert listed.status_code == 200
    assert [item["id"] for item in listed.json()] == [case_id]

    comment = client.post(
        f"/api/v1/support/cases/{case_id}/comments",
        headers=headers,
        json={"body": "Uploaded usage justification.", "is_internal": False},
    )
    assert comment.status_code == 201
    assert comment.json()["author_email"] == "support-owner@example.com"

    detail = client.get(f"/api/v1/support/cases/{case_id}", headers=headers)
    assert detail.status_code == 200
    assert len(detail.json()["comments"]) == 1

    updated = client.patch(
        f"/api/v1/support/cases/{case_id}",
        headers=headers,
        json={"status": "resolved", "resolution_summary": "Quota raised to 16 GPUs."},
    )
    assert updated.status_code == 200
    assert updated.json()["status"] == "resolved"

    stats = client.get("/api/v1/support/cases/stats", headers=headers)
    assert stats.status_code == 200
    assert stats.json()["total"] == 1
    assert stats.json()["resolved"] == 1
    assert stats.json()["by_severity"]["high"] == 1

    deleted = client.delete(f"/api/v1/support/cases/{case_id}", headers=headers)
    assert deleted.status_code == 200
    assert client.get(f"/api/v1/support/cases/{case_id}", headers=headers).status_code == 404


def test_support_cases_are_tenant_isolated(client):
    owner_a = _register(client, "tenant-a-support@example.com", "Tenant A")
    owner_b = _register(client, "tenant-b-support@example.com", "Tenant B")

    created = client.post(
        "/api/v1/support/cases",
        headers=owner_a,
        json={
            "title": "Private incident",
            "description": "Tenant A only.",
            "severity": "urgent",
            "category": "security",
            "provider": "aws",
        },
    )
    assert created.status_code == 201
    case_id = created.json()["id"]

    assert client.get("/api/v1/support/cases", headers=owner_b).json() == []
    assert client.get(f"/api/v1/support/cases/{case_id}", headers=owner_b).status_code == 404
    assert client.patch(
        f"/api/v1/support/cases/{case_id}", headers=owner_b, json={"status": "closed"}
    ).status_code == 404
    assert client.delete(f"/api/v1/support/cases/{case_id}", headers=owner_b).status_code == 404
    assert client.post(
        f"/api/v1/support/cases/{case_id}/comments", headers=owner_b, json={"body": "peek"}
    ).status_code == 404
