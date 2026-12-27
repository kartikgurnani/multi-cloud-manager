import boto3
from .network_base import (NetworkProvider, NormalizedNetwork, NormalizedSubnet,
                           NormalizedRoute, NormalizedFirewallRule)

def _tags(resource):
    return {t["Key"]: t["Value"] for t in resource.get("Tags", [])}

def _name(resource, fallback):
    return _tags(resource).get("Name", fallback)

class AwsNetworkProvider(NetworkProvider):
    """AWS VPC via boto3 EC2. credentials: {access_key_id, secret_access_key, session_token?, region?}
    Shared VPC == AWS RAM share of VPC/subnets to another account, plus subnet
    association records tracked here via the `shared_with` account-id list."""
    def _client(self, region=None):
        c = self.credentials
        return boto3.client("ec2", region_name=region or c.get("region") or self.default_region or "us-east-1",
            aws_access_key_id=c.get("access_key_id"), aws_secret_access_key=c.get("secret_access_key"),
            aws_session_token=c.get("session_token") or None)

    def _ram(self, region=None):
        c = self.credentials
        return boto3.client("ram", region_name=region or c.get("region") or self.default_region or "us-east-1",
            aws_access_key_id=c.get("access_key_id"), aws_secret_access_key=c.get("secret_access_key"),
            aws_session_token=c.get("session_token") or None)

    # --- networks (VPCs) ---
    def list_networks(self, region=None):
        region = region or self.default_region or "us-east-1"
        ec2 = self._client(region); out = []
        shared = self._shared_vpc_ids(region)
        for v in ec2.describe_vpcs().get("Vpcs", []):
            cidrs = [c["CidrBlock"] for c in v.get("CidrBlockAssociationSet", [])]
            out.append(NormalizedNetwork(
                id=v["VpcId"], provider="aws", account_id=self.account_id,
                name=_name(v, v["VpcId"]), cidr=", ".join(cidrs),
                region=region, shared=v["VpcId"] in shared,
                shared_with=shared.get(v["VpcId"], []), tags=_tags(v)))
        return out

    def _shared_vpc_ids(self, region):
        """Map vpc-id -> [principal account ids] from RAM shares owned by this account."""
        mapping = {}
        try:
            ram = self._ram(region)
            for share in ram.get_resource_shares(resourceOwner="SELF").get("resourceShares", []):
                arn = share["resourceShareArn"]
                principals = [p["id"] for p in ram.get_resource_share_principals(
                    resourceShareArn=arn).get("principals", [])]
                for res in ram.get_resources(resourceShareArn=arn).get("resources", []):
                    if res.get("type") == "ec2:vpc":
                        mapping[res["arn"].split("/")[-1]] = principals
        except Exception:
            pass  # RAM is optional; listing VPCs must not fail because of it
        return mapping

    def create_network(self, name, cidr="", region=""):
        region = region or self.default_region or "us-east-1"
        ec2 = self._client(region)
        v = ec2.create_vpc(CidrBlock=cidr or "10.0.0.0/16")["Vpc"]
        ec2.create_tags(Resources=[v["VpcId"]], Tags=[{"Key": "Name", "Value": name}])
        return NormalizedNetwork(id=v["VpcId"], provider="aws", account_id=self.account_id,
                                 name=name, cidr=cidr or "10.0.0.0/16", region=region)

    def delete_network(self, network_id, region=None):
        self._client(region).delete_vpc(VpcId=network_id)

    # --- subnets ---
    def list_subnets(self, network_id, region=None):
        region = region or self.default_region or "us-east-1"
        ec2 = self._client(region); out = []
        for s in ec2.describe_subnets(Filters=[{"Name": "vpc-id", "Values": [network_id]}]).get("Subnets", []):
            out.append(NormalizedSubnet(
                id=s["SubnetId"], provider="aws", account_id=self.account_id,
                name=_name(s, s["SubnetId"]), network_id=network_id,
                cidr=s.get("CidrBlock", ""), region=region, az=s.get("AvailabilityZone", "")))
        return out

    def create_subnet(self, network_id, name, cidr, region="", az=""):
        region = region or self.default_region or "us-east-1"
        ec2 = self._client(region)
        kw = {"VpcId": network_id, "CidrBlock": cidr}
        if az: kw["AvailabilityZone"] = az
        s = ec2.create_subnet(**kw)["Subnet"]
        ec2.create_tags(Resources=[s["SubnetId"]], Tags=[{"Key": "Name", "Value": name}])
        return NormalizedSubnet(id=s["SubnetId"], provider="aws", account_id=self.account_id,
                                name=name, network_id=network_id, cidr=cidr, region=region, az=az)

    def delete_subnet(self, subnet_id, region=None):
        self._client(region).delete_subnet(SubnetId=subnet_id)

    # --- routes ---
    def list_routes(self, network_id, region=None):
        region = region or self.default_region or "us-east-1"
        ec2 = self._client(region); out = []
        for rt in ec2.describe_route_tables(Filters=[{"Name": "vpc-id", "Values": [network_id]}]).get("RouteTables", []):
            for r in rt.get("Routes", []):
                target = (r.get("GatewayId") or r.get("NatGatewayId") or r.get("InstanceId")
                          or r.get("TransitGatewayId") or r.get("Local") and "local" or "")
                out.append(NormalizedRoute(
                    id=r.get("RouteOrigin", "") + ":" + (r.get("DestinationCidrBlock") or r.get("DestinationIpv6CidrBlock") or ""),
                    provider="aws", account_id=self.account_id, network_id=network_id,
                    destination=r.get("DestinationCidrBlock") or r.get("DestinationIpv6CidrBlock") or "",
                    target=str(target), next_hop=str(target)))
        return out

    # --- security groups as firewall rules ---
    def list_firewall_rules(self, network_id, region=None):
        region = region or self.default_region or "us-east-1"
        ec2 = self._client(region); out = []
        groups = ec2.describe_security_groups(Filters=[{"Name": "vpc-id", "Values": [network_id]}]).get("SecurityGroups", [])
        for g in groups:
            for direction, key in (("ingress", "IpPermissions"), ("egress", "IpPermissionsEgress")):
                for perm in g.get(key, []):
                    proto = perm.get("IpProtocol", "-1")
                    ports = perm.get("FromPort")
                    port_range = "" if ports is None else (str(ports) if ports == perm.get("ToPort") else f"{ports}-{perm.get('ToPort')}")
                    if proto == "-1": proto, port_range = "all", "all"
                    sources = ([r["CidrIp"] for r in perm.get("IpRanges", [])]
                               + [r.get("GroupId", "") for r in perm.get("UserIdGroupPairs", [])])
                    for src in sources or [""]:
                        out.append(NormalizedFirewallRule(
                            id=f"{g['GroupId']}:{direction}:{proto}:{port_range}:{src}",
                            provider="aws", account_id=self.account_id,
                            name=g.get("GroupName", g["GroupId"]), network_id=network_id,
                            direction=direction, protocol=proto, port_range=port_range,
                            source=src, action="allow"))
        return out

    def create_firewall_rule(self, network_id, name, direction, protocol, port_range, source, region=None, action="allow", priority=None):
        region = region or self.default_region or "us-east-1"
        ec2 = self._client(region)
        groups = ec2.describe_security_groups(Filters=[{"Name": "vpc-id", "Values": [network_id]},
                                                        {"Name": "group-name", "Values": [name]}]).get("SecurityGroups", [])
        if groups:
            gid = groups[0]["GroupId"]
        else:
            gid = ec2.create_security_group(GroupName=name, Description=name, VpcId=network_id)["GroupId"]
        proto = protocol.lower()
        from_port, to_port = (0, 65535) if port_range in ("all", "") else (
            (int(port_range.split("-")[0]), int(port_range.split("-")[1])) if "-" in port_range else (int(port_range), int(port_range)))
        perm = {"IpProtocol": "-1" if proto == "all" else proto,
                "FromPort": from_port, "ToPort": to_port,
                "IpRanges": [{"CidrIp": source or "0.0.0.0/0"}]}
        fn = ec2.authorize_security_group_ingress if direction == "ingress" else ec2.authorize_security_group_egress
        fn(GroupId=gid, IpPermissions=[perm])
        return NormalizedFirewallRule(id=gid, provider="aws", account_id=self.account_id, name=name,
                                      network_id=network_id, direction=direction, protocol=protocol,
                                      port_range=port_range, source=source, action="allow")

    def delete_firewall_rule(self, rule_id, region=None):
        # rule_id from create is the security-group id; revoke is best-effort by group deletion guard:
        # deleting a group is destructive, so we only support it when it has no rules left is out of scope —
        # here we delete the group by id (documented behaviour).
        self._client(region).delete_security_group(GroupId=rule_id)

    # --- Shared VPC (RAM sharing) ---
    def get_shared_vpc_status(self, network_id, region=None):
        region = region or self.default_region or "us-east-1"
        shared = self._shared_vpc_ids(region)
        return {"provider": "aws", "network_id": network_id, "shared": network_id in shared,
                "shared_with": shared.get(network_id, []), "mode": "ram"}

    def attach_shared_vpc(self, network_id, service_id, region=None):
        """Share the VPC (service_id = AWS account id) via RAM."""
        region = region or self.default_region or "us-east-1"
        ram = self._ram(region)
        share = ram.create_resource_share(name=f"mcm-shared-{network_id}")["resourceShare"]
        ram.associate_resource_share(resourceShareArn=share["resourceShareArn"],
                                     resourceArns=[f"arn:aws:ec2:{region}:{self.credentials.get('account_id','')}:vpc/{network_id}"]
                                     if self.credentials.get("account_id") else [])
        ram.associate_resource_share(resourceShareArn=share["resourceShareArn"],
                                     principals=[service_id])
        return {"provider": "aws", "network_id": network_id, "shared_with": [service_id], "mode": "ram",
                "resource_share_arn": share["resourceShareArn"]}

    def detach_shared_vpc(self, network_id, service_id, region=None):
        region = region or self.default_region or "us-east-1"
        ram = self._ram(region)
        for share in ram.get_resource_shares(resourceOwner="SELF").get("resourceShares", []):
            arn = share["resourceShareArn"]
            resources = ram.get_resources(resourceShareArn=arn).get("resources", [])
            if any(r.get("arn", "").endswith(f"vpc/{network_id}") for r in resources):
                ram.disassociate_resource_share(resourceShareArn=arn, principals=[service_id])
        return {"provider": "aws", "network_id": network_id, "shared_with": [], "mode": "ram"}
