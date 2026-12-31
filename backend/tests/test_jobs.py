from app.models import Role, User
from app.database import SessionLocal


def test_job_can_be_enqueued_and_retrieved(client, auth):
    created = client.post("/api/jobs", headers=auth["headers"],
        json={"operation": "compute.inventory.sync", "payload": {"account_id": "acct-1"}})
    assert created.status_code == 202, created.text
    job = created.json()
    assert job["status"] == "queued"
    assert job["operation"] == "compute.inventory.sync"
    assert job["payload"] == {"account_id": "acct-1"}
    fetched = client.get(f"/api/jobs/{job['id']}", headers=auth["headers"])
    assert fetched.status_code == 200
    assert fetched.json()["id"] == job["id"]


def test_job_listing_is_tenant_scoped(client, auth):
    created = client.post("/api/jobs", headers=auth["headers"],
        json={"operation": "storage.inventory.sync", "payload": {}})
    assert created.status_code == 202
    second = client.post("/api/auth/register",
        json={"email": "other-job@acme.test", "password": "secret123"})
    other_headers = {"Authorization": f"Bearer {second.json()['access_token']}"}
    assert client.get("/api/jobs", headers=other_headers).json() == []
    assert client.get(f"/api/jobs/{created.json()['id']}", headers=other_headers).status_code == 404


def test_viewer_cannot_enqueue_jobs(client, auth):
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.id == auth["user_id"]).one()
        user.role = Role.viewer
        db.commit()
    finally:
        db.close()
    response = client.post("/api/jobs", headers=auth["headers"],
        json={"operation": "compute.inventory.sync", "payload": {}})
    assert response.status_code == 403


def test_job_operation_name_is_validated(client, auth):
    response = client.post("/api/jobs", headers=auth["headers"],
        json={"operation": "invalid operation!", "payload": {}})
    assert response.status_code == 422


def test_jobs_are_available_on_versioned_api(client, auth):
    response = client.post("/api/v1/jobs", headers=auth["headers"],
        json={"operation": "compute.inventory.sync", "payload": {}})
    assert response.status_code == 202, response.text
