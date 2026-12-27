import boto3
from botocore.exceptions import BotoCoreError, ClientError
from .base import ComputeProvider, NormalizedInstance

STATE_MAP = {"running":"running","stopped":"stopped","pending":"pending",
             "stopping":"stopping","shutting-down":"terminated","terminated":"terminated"}

class AwsComputeProvider(ComputeProvider):
    """AWS EC2 via boto3. credentials: {access_key_id, secret_access_key, session_token?, region?}"""
    def _client(self, region=None):
        c = self.credentials
        return boto3.client("ec2", region_name=region or c.get("region") or self.default_region or "us-east-1",
            aws_access_key_id=c.get("access_key_id"), aws_secret_access_key=c.get("secret_access_key"),
            aws_session_token=c.get("session_token") or None)

    def test_connection(self) -> bool:
        self._client().describe_regions(); return True

    def _norm(self, inst, region):
        name = next((t["Value"] for t in inst.get("Tags", []) if t["Key"] == "Name"), inst["InstanceId"])
        nets = (inst.get("NetworkInterfaces") or [{}])[0]
        return NormalizedInstance(
            id=inst["InstanceId"], provider="aws", account_id=self.account_id, name=name,
            status=STATE_MAP.get(inst["State"]["Name"], inst["State"]["Name"]),
            region=region, zone=inst.get("Placement", {}).get("AvailabilityZone", ""),
            size=inst.get("InstanceType", ""), public_ip=inst.get("PublicIpAddress", "") or "",
            private_ip=inst.get("PrivateIpAddress", "") or "",
            tags={t["Key"]: t["Value"] for t in inst.get("Tags", [])})

    def list_instances(self, region=None):
        region = region or self.default_region
        paginator = self._client(region).get_paginator("describe_instances")
        out = []
        for page in paginator.paginate():
            for res in page.get("Reservations", []):
                out += [self._norm(i, region) for i in res.get("Instances", [])]
        return out

    def _one(self, instance_id, region):
        r = self._client(region).describe_instances(InstanceIds=[instance_id])
        inst = r["Reservations"][0]["Instances"][0]
        return self._norm(inst, region or self.default_region)

    def get_instance(self, instance_id, region=None): return self._one(instance_id, region)
    def start_instance(self, instance_id, region=None): self._client(region).start_instances(InstanceIds=[instance_id])
    def stop_instance(self, instance_id, region=None): self._client(region).stop_instances(InstanceIds=[instance_id])
    def reboot_instance(self, instance_id, region=None): self._client(region).reboot_instances(InstanceIds=[instance_id])
    def delete_instance(self, instance_id, region=None): self._client(region).terminate_instances(InstanceIds=[instance_id])

    def create_instance(self, region="", name="", size="", image="", tags=None, **kw):
        region = region or self.default_region
        ec2 = self._client(region)
        tag_spec = [{"ResourceType": "instance", "Tags": [{"Key": "Name", "Value": name}] + [{"Key": k, "Value": v} for k, v in (tags or {}).items()]}]
        r = ec2.run_instances(ImageId=image, InstanceType=size or "t3.micro", MinCount=1, MaxCount=1, TagSpecifications=tag_spec)
        return self._one(r["Instances"][0]["InstanceId"], region)
