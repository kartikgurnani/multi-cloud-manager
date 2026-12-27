from google.cloud import compute_v1
from google.oauth2 import service_account
from .base import ComputeProvider, NormalizedInstance

STATUS_MAP = {"RUNNING":"running","TERMINATED":"stopped","STOPPING":"stopping",
              "STOPPED":"stopped","PENDING":"pending","PROVISIONING":"pending","REPAIRING":"pending"}

class GcpComputeProvider(ComputeProvider):
    """Google Compute Engine. credentials: {service_account_info: {...}, project_id}"""
    def _client(self):
        info = self.credentials.get("service_account_info") or self.credentials
        creds = service_account.Credentials.from_service_account_info(info)
        return compute_v1.InstancesClient(credentials=creds)

    def _project(self): return self.credentials.get("project_id") or (self.credentials.get("service_account_info") or {}).get("project_id", "")

    def test_connection(self) -> bool:
        self._client().list(project=self._project(), zone="us-central1-a"); return True

    def _norm(self, inst, zone=""):
        ips = {}
        for ni in inst.network_interfaces or []:
            for ac in ni.access_configs or []: ips["public"] = ac.nat_i_p or ""
            ips["private"] = ni.network_i_p or ""
        return NormalizedInstance(
            id=str(inst.id), provider="gcp", account_id=self.account_id, name=inst.name,
            status=STATUS_MAP.get(inst.status, (inst.status or "").lower()),
            region=zone, zone=zone, size=inst.machine_type.split("/")[-1] if inst.machine_type else "",
            public_ip=ips.get("public", ""), private_ip=ips.get("private", ""),
            tags={k: v for k, v in (dict(inst.labels) if inst.labels else {}).items()})

    def list_instances(self, region=None):
        client = self._client(); out = []
        req = compute_v1.ListInstancesRequest(project=self._project())
        for inst in client.list(request=req):
            zone = (inst.zone or "").split("/")[-1]
            if region and region not in (zone, (inst.region or "").split("/")[-1]): continue
            out.append(self._norm(inst, zone))
        return out

    def _zone_name(self, instance_id, region):
        # Accept "zone/name", a bare name (searches us-central1-a first), or numeric id lookup via list.
        if region and "/" in region: return region.split("/")[-1]
        if "/" in instance_id:
            z, n = instance_id.split("/", 1); return z, n
        if region: return region, instance_id
        for inst in self.list_instances():
            if inst.name == instance_id or inst.id == instance_id: return inst.zone, inst.name
        return "us-central1-a", instance_id

    def get_instance(self, instance_id, region=None):
        zone, name = self._zone_name(instance_id, region)
        inst = self._client().get(project=self._project(), zone=zone, instance=name)
        return self._norm(inst, zone)

    def start_instance(self, instance_id, region=None):
        z, n = self._zone_name(instance_id, region); self._client().start(project=self._project(), zone=z, instance=n)
    def stop_instance(self, instance_id, region=None):
        z, n = self._zone_name(instance_id, region); self._client().stop(project=self._project(), zone=z, instance=n)
    def reboot_instance(self, instance_id, region=None):
        z, n = self._zone_name(instance_id, region); self._client().reset(project=self._project(), zone=z, instance=n)
    def delete_instance(self, instance_id, region=None):
        z, n = self._zone_name(instance_id, region); self._client().delete(project=self._project(), zone=z, instance=n)
