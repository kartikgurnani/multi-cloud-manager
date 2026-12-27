"""Networking service tests with fake providers — no real cloud calls."""
from unittest.mock import patch
from app.providers.network_base import (NormalizedNetwork, NormalizedSubnet,
                                        NormalizedRoute, NormalizedFirewallRule)

class FakeNetworkProvider:
    def list_networks(self, region=None):
        return [NormalizedNetwork(id="vpc-1", provider="aws", account_id="a1", name="hub-vpc",
                                  cidr="10.0.0.0/16", region="us-east-1", shared=True,
                                  shared_with=["111122223333"]),
                NormalizedNetwork(id="shared-net", provider="gcp", account_id="a2", name="shared-net",
                                  region="us-central1", shared=True, shared_with=["svc-project"])]
    def list_subnets(self, network_id, region=None):
        return [NormalizedSubnet(id="sub-1", provider="aws", account_id="a1", name="public-1",
                                 network_id=network_id, cidr="10.0.1.0/24", region="us-east-1", az="us-east-1a")]
    def list_routes(self, network_id, region=None):
        return [NormalizedRoute(id="r1", provider="aws", account_id="a1", network_id=network_id,
                                destination="0.0.0.0/0", target="igw-1", next_hop="igw-1")]
    def list_firewall_rules(self, network_id, region=None):
        return [NormalizedFirewallRule(id="sg1:ingress:tcp:443:0.0.0.0/0", provider="aws", account_id="a1",
                                       name="web", network_id=network_id, direction="ingress",
                                       protocol="tcp", port_range="443", source="0.0.0.0/0", action="allow")]
    def get_shared_vpc_status(self, network_id, region=None):
        return {"provider": "aws", "network_id": network_id, "shared": True,
                "shared_with": ["111122223333"], "mode": "ram"}
    def attach_shared_vpc(self, network_id, service_id, region=None):
        return {"provider": "aws", "network_id": network_id, "shared": True,
                "shared_with": [service_id], "mode": "ram"}

def _mk_account(client, auth, provider="aws"):
    r = client.post("/api/cloud-accounts", headers=auth["headers"], json={
        "provider": provider, "name": "prod",
        "credentials": {"access_key_id": "x", "secret_access_key": "y"}})
    assert r.status_code == 200, r.text
    return r.json()["id"]

def test_list_networks_fans_out(client, auth):
    _mk_account(client, auth)
    with patch("app.services.network_service.get_network_provider", return_value=FakeNetworkProvider()):
        r = client.get("/api/networking/networks", headers=auth["headers"])
    assert r.status_code == 200
    names = [n["name"] for n in r.json()["networks"]]
    assert "hub-vpc" in names and "shared-net" in names

def test_network_detail_endpoints(client, auth):
    acct = _mk_account(client, auth)
    fake = FakeNetworkProvider()
    with patch("app.services.network_service.get_network_provider", return_value=fake):
        assert client.get(f"/api/networking/subnets?network_id=vpc-1&account_id={acct}", headers=auth["headers"]).json()["subnets"][0]["cidr"] == "10.0.1.0/24"
        assert client.get(f"/api/networking/routes?network_id=vpc-1&account_id={acct}", headers=auth["headers"]).json()["routes"][0]["destination"] == "0.0.0.0/0"
        assert client.get(f"/api/networking/firewall-rules?network_id=vpc-1&account_id={acct}", headers=auth["headers"]).json()["rules"][0]["port_range"] == "443"

def test_shared_vpc_attach_and_status(client, auth):
    acct = _mk_account(client, auth)
    with patch("app.services.network_service.get_network_provider", return_value=FakeNetworkProvider()):
        r = client.get(f"/api/networking/shared-vpc?network_id=vpc-1&account_id={acct}", headers=auth["headers"])
        assert r.json()["shared"] is True and r.json()["mode"] == "ram"
        r = client.post("/api/networking/shared-vpc/attach", headers=auth["headers"], json={
            "account_id": acct, "network_id": "vpc-1", "service_id": "999988887777"})
        assert r.status_code == 200 and r.json()["shared_with"] == ["999988887777"]

def test_networking_tenant_isolation(client, auth):
    acct = _mk_account(client, auth)
    r2 = client.post("/api/auth/register", json={"email": "other@x.test", "password": "secret123"})
    h2 = {"Authorization": f"Bearer {r2.json()['access_token']}"}
    r = client.get(f"/api/networking/subnets?network_id=vpc-1&account_id={acct}", headers=h2)
    assert r.status_code == 404

def test_networking_stats(client, auth):
    _mk_account(client, auth)
    with patch("app.services.network_service.get_network_provider", return_value=FakeNetworkProvider()):
        r = client.get("/api/networking/stats", headers=auth["headers"])
    assert r.json()["total_networks"] == 2 and r.json()["shared_networks"] == 2
