from azure.identity import ClientSecretCredential
from azure.mgmt.compute import ComputeManagementClient
from azure.mgmt.resource import ResourceManagementClient
from .base import ComputeProvider, NormalizedInstance

STATUS_MAP = {"VM running":"running","VM stopped":"stopped","VM deallocated":"stopped",
              "VM starting":"pending","VM stopping":"stopping","VM terminated":"terminated"}

class AzureComputeProvider(ComputeProvider):
    """Azure VMs. credentials: {tenant_id, client_id, client_secret, subscription_id}"""
    def _clients(self):
        c = self.credentials
        cred = ClientSecretCredential(c["tenant_id"], c["client_id"], c["client_secret"])
        sub = c["subscription_id"]
        return ComputeManagementClient(cred, sub), ResourceManagementClient(cred, sub)

    def test_connection(self) -> bool:
        _, rm = self._clients(); list(rm.subscriptions.list()); return True

    def _norm(self, vm, status=""):
        return NormalizedInstance(
            id=vm.id or "", provider="azure", account_id=self.account_id,
            name=vm.name or "", status=STATUS_MAP.get(status, status or "unknown"),
            region=vm.location or "", size=(vm.hardware_profile.size if vm.hardware_profile else "") or "",
            tags=vm.tags or {})

    def list_instances(self, region=None):
        compute, _ = self._clients(); out = []
        for vm in compute.virtual_machines.list_all():
            st = compute.virtual_machines.get(vm.resource_group_name, vm.name, expand="instanceView")
            status = ""
            if st.instance_view and st.instance_view.statuses:
                status = next((s.display_status for s in st.instance_view.statuses if s.code and s.code.startswith("PowerState/")), "")
            n = self._norm(vm, status); n.region = vm.location or region or ""
            out.append(n)
        return [i for i in out if not region or i.region == region]

    def _rg_name(self, instance_id, region):
        # instance_id may be the full ARM id (.../resourceGroups/<rg>/...) or a bare VM name.
        if "/resourceGroups/" in instance_id:
            parts = instance_id.split("/"); rg = parts[parts.index("resourceGroups") + 1]
            return rg, parts[-1]
        # bare name: look it up
        compute, _ = self._clients()
        for vm in compute.virtual_machines.list_all():
            if vm.name == instance_id: return vm.resource_group_name, vm.name
        raise ValueError(f"VM not found: {instance_id}")

    def get_instance(self, instance_id, region=None):
        compute, _ = self._clients(); rg, name = self._rg_name(instance_id, region)
        vm = compute.virtual_machines.get(rg, name, expand="instanceView")
        status = ""
        if vm.instance_view and vm.instance_view.statuses:
            status = next((s.display_status for s in vm.instance_view.statuses if s.code and s.code.startswith("PowerState/")), "")
        return self._norm(vm, status)

    def start_instance(self, instance_id, region=None):
        c, _ = self._clients(); rg, n = self._rg_name(instance_id, region); c.virtual_machines.start(rg, n)
    def stop_instance(self, instance_id, region=None):
        c, _ = self._clients(); rg, n = self._rg_name(instance_id, region); c.virtual_machines.power_off(rg, n)
    def reboot_instance(self, instance_id, region=None):
        c, _ = self._clients(); rg, n = self._rg_name(instance_id, region); c.virtual_machines.restart(rg, n)
    def delete_instance(self, instance_id, region=None):
        c, _ = self._clients(); rg, n = self._rg_name(instance_id, region); c.virtual_machines.delete(rg, n)
