"""Storage service tests with fake providers — no real cloud calls."""
from unittest.mock import patch
from app.providers.storage_base import NormalizedBucket, NormalizedObject

class FakeStorageProvider:
    def list_buckets(self):
        return [NormalizedBucket(id="assets", provider="aws", account_id="a1", name="assets", region="us-east-1"),
                NormalizedBucket(id="backups", provider="gcp", account_id="a2", name="backups", region="EU")]
    def list_objects(self, bucket, prefix=""):
        return [NormalizedObject(key="hello.txt", bucket=bucket, provider="aws", account_id="a1", size_bytes=5)]

def _mk_account(client, auth, provider="aws"):
    r = client.post("/api/cloud-accounts", headers=auth["headers"], json={
        "provider": provider, "name": "prod",
        "credentials": {"access_key_id": "x", "secret_access_key": "y"}})
    assert r.status_code == 200, r.text
    return r.json()["id"]

def test_list_buckets_fans_out(client, auth):
    _mk_account(client, auth)
    with patch("app.services.storage_service.get_storage_provider", return_value=FakeStorageProvider()):
        r = client.get("/api/storage/buckets", headers=auth["headers"])
    assert r.status_code == 200
    names = [b["name"] for b in r.json()["buckets"]]
    assert "assets" in names and "backups" in names

def test_list_objects(client, auth):
    acct = _mk_account(client, auth)
    with patch("app.services.storage_service.get_storage_provider", return_value=FakeStorageProvider()):
        r = client.get(f"/api/storage/objects?bucket=assets&account_id={acct}", headers=auth["headers"])
    assert r.status_code == 200
    assert r.json()["objects"][0]["key"] == "hello.txt"

def test_storage_tenant_isolation(client, auth):
    acct = _mk_account(client, auth)
    r2 = client.post("/api/auth/register", json={"email": "other@x.test", "password": "secret123"})
    h2 = {"Authorization": f"Bearer {r2.json()['access_token']}"}
    r = client.get(f"/api/storage/objects?bucket=assets&account_id={acct}", headers=h2)
    assert r.status_code == 404  # cross-tenant account id must not resolve

def test_storage_stats(client, auth):
    _mk_account(client, auth)
    with patch("app.services.storage_service.get_storage_provider", return_value=FakeStorageProvider()):
        r = client.get("/api/storage/stats", headers=auth["headers"])
    assert r.json()["total_buckets"] == 2
    assert r.json()["by_provider"]["aws"] == 1
