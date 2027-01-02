"""GitHub management read plane. The PAT is deployment-configured and never returned to clients."""
import httpx
from fastapi import APIRouter, Depends, HTTPException, Query
from ..config import settings
from ..deps import get_current_user
from ..models import User

router = APIRouter(prefix="/github", tags=["github-control-plane"])
API = "https://api.github.com"
HEADERS = {"Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28"}

async def _get(path: str, params: dict | None = None):
    if not settings.github_token:
        raise HTTPException(503, "GitHub integration is not configured. Set GITHUB_TOKEN on the API service.")
    try:
        async with httpx.AsyncClient(timeout=15.0, follow_redirects=False) as client:
            response = await client.get(API + path, headers={**HEADERS, "Authorization": "Bearer " + settings.github_token}, params=params)
        if response.status_code in (401, 403):
            raise HTTPException(502, "GitHub rejected the configured token or its permissions.")
        if response.status_code == 404:
            raise HTTPException(404, "GitHub resource not found or not accessible to the configured token.")
        response.raise_for_status()
        return response.json()
    except HTTPException:
        raise
    except httpx.HTTPError:
        raise HTTPException(502, "GitHub API is temporarily unavailable.")

@router.get("/status")
async def status(user: User = Depends(get_current_user)):
    if not settings.github_token:
        return {"configured": False, "message": "Set GITHUB_TOKEN on the API service."}
    profile = await _get("/user")
    return {"configured": True, "login": profile.get("login"), "name": profile.get("name")}

@router.get("/repositories")
async def repositories(user: User = Depends(get_current_user), limit: int = Query(30, ge=1, le=100)):
    items = await _get("/user/repos", {"per_page": limit, "sort": "updated", "direction": "desc", "affiliation": "owner,collaborator,organization_member"})
    return {"repositories": [{"id": x["id"], "name": x["name"], "full_name": x["full_name"], "private": x["private"], "description": x.get("description"), "default_branch": x["default_branch"], "html_url": x["html_url"], "updated_at": x["updated_at"], "open_issues_count": x["open_issues_count"]} for x in items]}

@router.get("/repositories/{owner}/{repo}/pulls")
async def pull_requests(owner: str, repo: str, user: User = Depends(get_current_user), state: str = Query("open", pattern="^(open|closed|all)$"), limit: int = Query(30, ge=1, le=100)):
    items = await _get("/repos/" + owner + "/" + repo + "/pulls", {"state": state, "per_page": limit, "sort": "updated", "direction": "desc"})
    return {"pull_requests": [{"number": x["number"], "title": x["title"], "state": x["state"], "draft": x.get("draft", False), "user": x["user"]["login"], "head": x["head"]["ref"], "base": x["base"]["ref"], "html_url": x["html_url"], "updated_at": x["updated_at"]} for x in items]}

@router.get("/repositories/{owner}/{repo}/issues")
async def issues(owner: str, repo: str, user: User = Depends(get_current_user), state: str = Query("open", pattern="^(open|closed|all)$"), limit: int = Query(30, ge=1, le=100)):
    items = await _get("/repos/" + owner + "/" + repo + "/issues", {"state": state, "per_page": limit, "sort": "updated", "direction": "desc"})
    return {"issues": [{"number": x["number"], "title": x["title"], "state": x["state"], "user": x["user"]["login"], "labels": [label["name"] for label in x.get("labels", [])], "html_url": x["html_url"], "updated_at": x["updated_at"]} for x in items if "pull_request" not in x]}

@router.get("/repositories/{owner}/{repo}/workflow-runs")
async def workflow_runs(owner: str, repo: str, user: User = Depends(get_current_user), limit: int = Query(20, ge=1, le=100)):
    data = await _get("/repos/" + owner + "/" + repo + "/actions/runs", {"per_page": limit})
    return {"workflow_runs": [{"id": x["id"], "name": x.get("name"), "status": x["status"], "conclusion": x.get("conclusion"), "branch": x["head_branch"], "event": x["event"], "html_url": x["html_url"], "created_at": x["created_at"], "updated_at": x["updated_at"]} for x in data.get("workflow_runs", [])]}
