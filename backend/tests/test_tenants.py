def test_register_creates_personal_tenant(auth):
    assert auth["tenant_id"] and auth["role"] == "owner"

def test_tenant_isolation(client, auth):
    # A second tenant must not see the first tenant's record
    r2 = client.post("/api/auth/register", json={"email": "other@x.test", "password": "secret123"})
    h2 = {"Authorization": f"Bearer {r2.json()['access_token']}"}
    r = client.get(f"/api/tenants/{auth['tenant_id']}", headers=h2)
    assert r.status_code == 404

def test_cloud_account_credentials_never_returned(client, auth):
    r = client.post("/api/cloud-accounts", headers=auth["headers"], json={
        "provider": "aws", "name": "prod", "default_region": "us-east-1",
        "credentials": {"access_key_id": "AKIAEXAMPLE", "secret_access_key": "shh"}})
    assert r.status_code == 200, r.text
    body = r.json()
    assert "credentials" not in body and "credentials_encrypted" not in body
    assert body["provider"] == "aws" and body["status"] == "untested"
