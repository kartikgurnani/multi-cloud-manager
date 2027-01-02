import pytest
from app.api import github


def test_github_status_requires_application_auth(client):
    response = client.get("/api/github/status")
    assert response.status_code == 401


def test_github_status_reports_unconfigured_without_token(client, auth, monkeypatch):
    monkeypatch.setattr(github.settings, "github_token", "")
    response = client.get("/api/github/status", headers=auth["headers"])
    assert response.status_code == 200
    assert response.json()["configured"] is False


def test_github_status_returns_authenticated_profile(client, auth, monkeypatch):
    async def fake_get(path, params=None):
        assert path == "/user"
        return {"login": "octocat", "name": "Octo Cat"}

    monkeypatch.setattr(github.settings, "github_token", "test-token")
    monkeypatch.setattr(github, "_get", fake_get)
    response = client.get("/api/v1/github/status", headers=auth["headers"])
    assert response.status_code == 200
    assert response.json() == {"configured": True, "login": "octocat", "name": "Octo Cat"}


def test_github_repository_list_is_bounded_and_sanitized(client, auth, monkeypatch):
    async def fake_get(path, params=None):
        assert path == "/user/repos"
        assert params["per_page"] == 1
        return [{
            "id": 42, "name": "sample", "full_name": "octocat/sample",
            "private": False, "description": "demo", "default_branch": "main",
            "html_url": "https://github.com/octocat/sample",
            "updated_at": "2027-01-01T00:00:00Z", "open_issues_count": 3,
        }]

    monkeypatch.setattr(github.settings, "github_token", "test-token")
    monkeypatch.setattr(github, "_get", fake_get)
    response = client.get("/api/github/repositories?limit=1", headers=auth["headers"])
    assert response.status_code == 200
    assert response.json()["repositories"][0]["full_name"] == "octocat/sample"


def test_github_resource_limit_validation(client, auth):
    response = client.get("/api/github/repositories?limit=101", headers=auth["headers"])
    assert response.status_code == 422
