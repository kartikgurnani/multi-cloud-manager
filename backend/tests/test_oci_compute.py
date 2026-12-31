from types import SimpleNamespace
import sys

from app.providers.oci_compute import OciComputeProvider


class FakeSigner:
    def __init__(self, config, **kwargs):
        self.config = config
        self.kwargs = kwargs


class FakeComputeClient:
    def __init__(self, config, **kwargs):
        self.config = config
        self.calls = []
        self.instance = SimpleNamespace(
            id="ocid1.instance.test",
            display_name="api-node",
            lifecycle_state="RUNNING",
            availability_domain="AD-1",
            shape="VM.Standard.E4.Flex",
            freeform_tags={"env": "test"},
            defined_tags={"Operations": {"owner": "platform"}},
        )

    def list_instances(self, **kwargs):
        return [self.instance]

    def get_instance(self, instance_id):
        return SimpleNamespace(data=self.instance)

    def instance_action(self, instance_id, action):
        self.calls.append((instance_id, action))

    def terminate_instance(self, instance_id, preserve_boot_volume=False):
        self.calls.append((instance_id, "TERMINATE", preserve_boot_volume))


def install_fake_oci(monkeypatch):
    clients = []
    class ComputeFactory(FakeComputeClient):
        def __init__(self, config, **kwargs):
            super().__init__(config, **kwargs)
            clients.append(self)

    class FakeIdentity:
        def __init__(self, config, **kwargs):
            self.config = config
        def get_user(self, user_id):
            return SimpleNamespace(data={"id": user_id})

    fake_oci = SimpleNamespace(
        signer=SimpleNamespace(Signer=FakeSigner),
        core=SimpleNamespace(ComputeClient=ComputeFactory),
        identity=SimpleNamespace(IdentityClient=FakeIdentity),
        pagination=SimpleNamespace(
            list_call_get_all_results=lambda fn, **kwargs: SimpleNamespace(data=fn(**kwargs))
        ),
    )
    monkeypatch.setitem(sys.modules, "oci", fake_oci)
    return clients


def provider():
    return OciComputeProvider(
        "account-oci",
        {
            "user": "ocid1.user.test",
            "fingerprint": "aa:bb",
            "tenancy": "ocid1.tenancy.test",
            "region": "ap-mumbai-1",
            "key_content": "test-private-key",
        },
        "ap-mumbai-1",
    )


def test_oci_compute_connection_and_inventory_normalization(monkeypatch):
    clients = install_fake_oci(monkeypatch)
    adapter = provider()

    assert adapter.test_connection() is True
    instances = adapter.list_instances()
    assert len(instances) == 1
    instance = instances[0]
    assert instance.provider == "oci"
    assert instance.account_id == "account-oci"
    assert instance.name == "api-node"
    assert instance.status == "running"
    assert instance.region == "ap-mumbai-1"
    assert instance.zone == "AD-1"
    assert instance.tags == {"env": "test", "Operations.owner": "platform"}
    assert clients[0].config["region"] == "ap-mumbai-1"


def test_oci_compute_get_and_lifecycle_actions(monkeypatch):
    clients = install_fake_oci(monkeypatch)
    adapter = provider()

    assert adapter.get_instance("ocid1.instance.test").name == "api-node"
    adapter.start_instance("ocid1.instance.test")
    adapter.stop_instance("ocid1.instance.test")
    adapter.reboot_instance("ocid1.instance.test")
    adapter.delete_instance("ocid1.instance.test")

    assert clients[-1].calls == [
        ("ocid1.instance.test", "START"),
        ("ocid1.instance.test", "STOP"),
        ("ocid1.instance.test", "SOFTRESET"),
        ("ocid1.instance.test", "TERMINATE", False),
    ]


def test_oci_compute_honors_region_override(monkeypatch):
    clients = install_fake_oci(monkeypatch)
    adapter = provider()
    adapter.list_instances("eu-frankfurt-1")
    assert clients[-1].config["region"] == "eu-frankfurt-1"
