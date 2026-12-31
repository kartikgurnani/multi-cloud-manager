import httpx
import pytest

from app.providers.cloudflare_edge import CloudflareEdgeProvider


def provider():
    return CloudflareEdgeProvider(
        "tenant-account",
        {"api_token": "cf-test-token", "account_id": "0123456789abcdef0123456789abcdef"},
    )


def test_cloudflare_zone_inventory_paginates_and_normalizes(monkeypatch):
    requests = []
    def fake_get(url, **kwargs):
        requests.append((url, kwargs))
        page = kwargs["params"]["page"]
        result = [{
            "id": f"{page:032x}",
            "name": f"example{page}.com",
            "status": "active",
            "paused": False,
            "type": "full",
            "plan": {"name": "Pro"},
        }]
        return httpx.Response(200, request=httpx.Request("GET", url), json={
            "success": True,
            "result": result,
            "result_info": {"total_pages": 2},
        })
    monkeypatch.setattr(httpx, "get", fake_get)

    zones = provider().list_zones()
    assert [z["name"] for z in zones] == ["example1.com", "example2.com"]
    assert zones[0]["account_id"] == "tenant-account"
    assert requests[0][1]["params"]["account.id"] == "0123456789abcdef0123456789abcdef"
    assert len(requests) == 2


def test_cloudflare_dns_records_are_read_only_and_normalized(monkeypatch):
    zone_id = "fedcba9876543210fedcba9876543210"
    def fake_get(url, **kwargs):
        if url.endswith(f"/zones/{zone_id}"):
            return httpx.Response(200, request=httpx.Request("GET", url), json={"success": True, "result": {"account": {"id": "0123456789abcdef0123456789abcdef"}}})
        assert url.endswith(f"/zones/{zone_id}/dns_records")
        return httpx.Response(200, request=httpx.Request("GET", url), json={
            "success": True,
            "result": [{
                "id": "record-1", "type": "A", "name": "www.example.com",
                "content": "203.0.113.4", "ttl": 1, "proxied": True, "locked": False,
            }],
            "result_info": {"total_pages": 1},
        })
    monkeypatch.setattr(httpx, "get", fake_get)

    records = provider().list_dns_records(zone_id)
    assert records == [{
        "id": "record-1", "zone_id": zone_id, "type": "A", "name": "www.example.com",
        "content": "203.0.113.4", "ttl": 1, "proxied": True, "locked": False,
    }]


def test_cloudflare_rejects_invalid_zone_id_before_request():
    with pytest.raises(ValueError):
        provider().list_dns_records("not-a-zone")


def test_cloudflare_rejects_zone_outside_connected_account(monkeypatch):
    zone_id = "fedcba9876543210fedcba9876543210"
    def fake_get(url, **kwargs):
        return httpx.Response(
            200,
            request=httpx.Request("GET", url),
            json={"success": True, "result": {"account": {"id": "ffffffffffffffffffffffffffffffff"}}},
        )
    monkeypatch.setattr(httpx, "get", fake_get)
    with pytest.raises(ValueError, match="does not belong"):
        provider().list_dns_records(zone_id)
