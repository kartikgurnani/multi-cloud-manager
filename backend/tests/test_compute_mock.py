"""Compute service test with a fake provider — no real cloud calls."""
from unittest.mock import patch
from app.providers.base import NormalizedInstance

class FakeProvider:
    def list_instances(self, region=None):
        return [NormalizedInstance(id="i-1", provider="aws", account_id="a1", name="web-1",
                status="running", region="us-east-1", size="t3.micro", public_ip="1.2.3.4")]

def test_list_instances_fans_out(client, auth):
    r = client.post("/api/cloud-accounts", headers=auth["headers"], json={
        "provider": "aws", "name": "prod", "credentials": {"access_key_id": "x", "secret_access_key": "y"}})
    acct_id = r.json()["id"]
    with patch("app.services.compute_service.get_provider", return_value=FakeProvider()):
        r = client.get("/api/compute/instances", headers=auth["headers"])
    assert r.status_code == 200
    inst = r.json()["instances"]
    assert inst and inst[0]["name"] == "web-1" and inst[0]["provider"] == "aws"

def test_stats(client, auth):
    client.post("/api/cloud-accounts", headers=auth["headers"], json={
        "provider": "aws", "name": "prod", "credentials": {"access_key_id": "x", "secret_access_key": "y"}})
    with patch("app.services.compute_service.get_provider", return_value=FakeProvider()):
        r = client.get("/api/compute/stats", headers=auth["headers"])
    assert r.json()["total"] == 1 and r.json()["running"] == 1
