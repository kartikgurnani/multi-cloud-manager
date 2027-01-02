import httpx

from app.providers.hetzner_compute import HetznerComputeProvider


def provider():
    return HetznerComputeProvider("hetzner-account", {"token": "test-token"}, "fsn1")


def response(method, url, payload=None):
    return httpx.Response(200, request=httpx.Request(method, url), json=payload or {})


def server(server_id=123, name="web-1", status="running", location="fsn1"):
    return {
        "id": server_id, "name": name, "status": status,
        "datacenter": {"name": "fsn1-dc14", "location": {"name": location}},
        "server_type": {"name": "cx22"},
        "public_net": {"ipv4": {"ip": "203.0.113.10"}},
        "private_net": [{"ip": "10.0.0.4"}],
        "labels": {"environment": "test"},
    }


def test_server_inventory_paginates_and_normalizes(monkeypatch):
    calls = []
    pages = {
        1: {"servers": [server()], "meta": {"pagination": {"next_page": 2}}},
        2: {"servers": [server(456, "worker", "off", "nbg1")], "meta": {"pagination": {"next_page": None}}},
    }

    def fake_request(method, url, **kwargs):
        calls.append(kwargs["params"]["page"])
        return response(method, url, pages[kwargs["params"]["page"]])

    monkeypatch.setattr(httpx, "request", fake_request)
    items = provider().list_instances()
    assert [item.id for item in items] == ["123", "456"]
    assert items[0].provider == "hetzner"
    assert items[0].status == "running"
    assert items[0].region == "fsn1"
    assert items[0].zone == "fsn1-dc14"
    assert items[0].public_ip == "203.0.113.10"
    assert items[0].private_ip == "10.0.0.4"
    assert items[0].tags == {"environment": "test"}
    assert items[1].status == "stopped"
    assert calls == [1, 2]


def test_server_region_filter_and_detail(monkeypatch):
    def fake_request(method, url, **kwargs):
        if url.endswith("/servers/123"):
            return response(method, url, {"server": server()})
        return response(method, url, {"servers": [server()]})

    monkeypatch.setattr(httpx, "request", fake_request)
    adapter = provider()
    assert adapter.get_instance("123").name == "web-1"
    assert adapter.list_instances(region="fsn1")[0].name == "web-1"
    assert adapter.list_instances(region="nbg1") == []


def test_server_lifecycle_actions(monkeypatch):
    calls = []

    def fake_request(method, url, **kwargs):
        calls.append((method, url))
        return response(method, url, {"action": {"id": 42}})

    monkeypatch.setattr(httpx, "request", fake_request)
    adapter = provider()
    adapter.start_instance("123")
    adapter.stop_instance("123")
    adapter.reboot_instance("123")
    adapter.delete_instance("123")
    assert [call[1].split("/")[-1] for call in calls] == ["poweron", "poweroff", "reboot", "123"]
    assert calls[-1][0] == "DELETE"



def test_connection_validates_project_token(monkeypatch):
    from app.providers.cloud_connections import validate_cloud_connection

    calls = []
    def fake_get(url, **kwargs):
        calls.append((url, kwargs))
        return response("GET", url, {"servers": []})

    monkeypatch.setattr(httpx, "get", fake_get)
    assert validate_cloud_connection("hetzner", {"token": "project-token"}) is True
    assert calls[0][1]["headers"]["Authorization"] == "Bearer project-token"
    assert calls[0][1]["params"] == {"page": 1, "per_page": 1}


def test_connection_rejects_missing_token():
    from app.providers.cloud_connections import validate_cloud_connection

    import pytest
    with pytest.raises(ValueError, match="API token"):
        validate_cloud_connection("hetzner", {})
