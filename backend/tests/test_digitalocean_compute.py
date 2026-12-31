import httpx

from app.providers.digitalocean_compute import DigitalOceanComputeProvider


def provider():
    return DigitalOceanComputeProvider(
        "do-account", {"token": "do-test-token"}, "blr1"
    )


def response(method, url, payload):
    return httpx.Response(200, request=httpx.Request(method, url), json=payload)


def test_droplet_inventory_paginates_and_normalizes_networks(monkeypatch):
    requests = []
    first = {
        "droplets": [{
            "id": 123, "name": "web-1", "status": "active", "size_slug": "s-2vcpu-4gb",
            "region": {"slug": "blr1"}, "tags": ["production"],
            "networks": {"v4": [
                {"type": "public", "ip_address": "203.0.113.10"},
                {"type": "private", "ip_address": "10.10.0.4"},
            ]},
        }],
        "links": {"pages": {"next": "https://api.digitalocean.com/v2/droplets?page=2"}},
    }
    second = {"droplets": [{
        "id": 456, "name": "worker", "status": "off", "region": {"slug": "nyc3"},
        "size_slug": "s-1vcpu-1gb", "tags": [], "networks": {"v4": []},
    }]}

    def fake_request(method, url, **kwargs):
        requests.append((method, url, kwargs))
        payload = first if kwargs["params"]["page"] == 1 else second
        return response(method, url, payload)

    monkeypatch.setattr(httpx, "request", fake_request)
    instances = provider().list_instances()

    assert len(instances) == 2
    assert instances[0].id == "123"
    assert instances[0].provider == "digitalocean"
    assert instances[0].status == "running"
    assert instances[0].public_ip == "203.0.113.10"
    assert instances[0].private_ip == "10.10.0.4"
    assert instances[0].tags == {"production": "true"}
    assert instances[1].status == "stopped"
    assert len(requests) == 2


def test_droplet_region_filter_and_detail(monkeypatch):
    payload = {"droplet": {
        "id": 123, "name": "web-1", "status": "active", "region": {"slug": "blr1"},
        "size_slug": "s-2vcpu-4gb", "networks": {"v4": []},
    }}
    monkeypatch.setattr(
        httpx, "request",
        lambda method, url, **kwargs: response(method, url, payload),
    )
    adapter = provider()
    assert adapter.get_instance("123").name == "web-1"


def test_droplet_lifecycle_actions(monkeypatch):
    calls = []

    def fake_request(method, url, **kwargs):
        calls.append((method, url, kwargs.get("json")))
        return response(method, url, {"action": {"id": 1}})

    monkeypatch.setattr(httpx, "request", fake_request)
    adapter = provider()
    adapter.start_instance("123")
    adapter.stop_instance("123")
    adapter.reboot_instance("123")
    adapter.delete_instance("123")
    assert [item[2]["type"] for item in calls] == ["power_on", "power_off", "reboot", "destroy"]
