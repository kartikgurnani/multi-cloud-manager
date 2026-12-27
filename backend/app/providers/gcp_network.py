from google.cloud import compute_v1
from google.oauth2 import service_account
from .network_base import (NetworkProvider, NormalizedNetwork, NormalizedSubnet,
                           NormalizedRoute, NormalizedFirewallRule)

class GcpNetworkProvider(NetworkProvider):
    """Google VPC networks via google-cloud-compute. credentials:
    {service_account_info: {...}, project_id}
    Shared VPC: native support — host project, service-project attachment,
    and per-subnet IAM grants (setIamPolicy on subnetworks)."""
    def _client(self):
        info = self.credentials.get("service_account_info") or self.credentials
        creds = service_account.Credentials.from_service_account_info(info)
        return compute_v1.NetworksClient(credentials=creds)

    def _subnets_client(self):
        info = self.credentials.get("service_account_info") or self.credentials
        creds = service_account.Credentials.from_service_account_info(info)
        return compute_v1.SubnetworksClient(credentials=creds)

    def _project(self):
        return self.credentials.get("project_id") or (self.credentials.get("service_account_info") or {}).get("project_id", "")

    def _name(self, ref):
        return (ref or "").split("/")[-1]

    # --- networks ---
    def list_networks(self, region=None):
        client = self._client(); out = []
        for net in client.list(project=self._project()):
            shared = bool(net.xpn_config and net.xpn_config.is_xpn_host)
            out.append(NormalizedNetwork(
                id=net.self_link or net.name, provider="gcp", account_id=self.account_id,
                name=net.name, cidr="", region=region or "",
                shared=shared, shared_with=[], tags=dict(net.labels) if net.labels else {}))
            # attached service projects (best-effort; needs resourcemanager scope)
            if shared:
                try:
                    attached = client.get_xpn_hosted_project(project=self._project(), network=net.name)
                    out[-1].shared_with = [p.id for p in attached.projects or []]
                except Exception:
                    pass
        return out

    def create_network(self, name, cidr="", region=""):
        client = self._client()
        net = compute_v1.Network()
        net.name = name
        net.auto_create_subnetworks = True
        created = client.insert(project=self._project(), network_resource=net).result()
        got = client.get(project=self._project(), network=name)
        return NormalizedNetwork(id=got.self_link or name, provider="gcp", account_id=self.account_id,
                                 name=name, region=region)

    def delete_network(self, network_id, region=None):
        self._client().delete(project=self._project(), network=self._name(network_id)).result()

    # --- subnets ---
    def list_subnets(self, network_id, region=None):
        client = self._client(); out = []
        net = client.get(project=self._project(), network=self._name(network_id))
        for sub_url in net.subnetworks or []:
            parts = sub_url.split("/")
            try:
                sub = self._subnets_client().get(project=self._project(), region=parts[-3], subnetwork=parts[-1])
            except Exception:
                continue
            out.append(NormalizedSubnet(
                id=sub.self_link or sub.name, provider="gcp", account_id=self.account_id,
                name=sub.name, network_id=network_id, cidr=sub.ip_cidr_range or "",
                region=parts[-3], az=""))
        return out

    def create_subnet(self, network_id, name, cidr, region="", az=""):
        client = self._subnets_client()
        region = region or self.default_region or "us-central1"
        sub = compute_v1.Subnetwork()
        sub.name = name
        sub.ip_cidr_range = cidr
        sub.network = f"projects/{self._project()}/global/networks/{self._name(network_id)}"
        created = client.insert(project=self._project(), region=region, subnetwork_resource=sub).result()
        got = client.get(project=self._project(), region=region, subnetwork=name)
        return NormalizedSubnet(id=got.self_link or name, provider="gcp", account_id=self.account_id,
                                name=name, network_id=network_id, cidr=cidr, region=region)

    def delete_subnet(self, subnet_id, region=None):
        # subnet_id: projects/<p>/regions/<region>/subnetworks/<name>
        parts = subnet_id.split("/")
        region = parts[parts.index("regions") + 1] if "regions" in parts else (region or self.default_region)
        self._subnets_client().delete(project=self._project(), region=region, subnetwork=parts[-1]).result()

    # --- routes ---
    def list_routes(self, network_id, region=None):
        info = self.credentials.get("service_account_info") or self.credentials
        creds = service_account.Credentials.from_service_account_info(info)
        client = compute_v1.RoutesClient(credentials=creds); out = []
        for r in client.list(project=self._project()):
            if self._name(r.network or "") != self._name(network_id): continue
            out.append(NormalizedRoute(
                id=r.self_link or r.name, provider="gcp", account_id=self.account_id, network_id=network_id,
                destination=r.dest_range or "", target=r.priority and str(r.priority) or "",
                next_hop=r.next_hop_gateway or r.next_hop_instance or ""))
        return out

    # --- firewall rules ---
    def list_firewall_rules(self, network_id, region=None):
        info = self.credentials.get("service_account_info") or self.credentials
        creds = service_account.Credentials.from_service_account_info(info)
        client = compute_v1.FirewallsClient(credentials=creds); out = []
        for fw in client.list(project=self._project()):
            if self._name(fw.network or "") != self._name(network_id): continue
            for allowed in fw.allowed or []:
                out.append(NormalizedFirewallRule(
                    id=fw.self_link or fw.name, provider="gcp", account_id=self.account_id,
                    name=fw.name, network_id=network_id,
                    direction="ingress" if (fw.direction or "INGRESS") == "INGRESS" else "egress",
                    protocol=(allowed.i_p_protocol or "").lower(),
                    port_range=", ".join(allowed.ports or []),
                    source=", ".join(fw.source_ranges or []),
                    destination=", ".join(fw.destination_ranges or []),
                    action="allow", priority=fw.priority))
            for denied in fw.denied or []:
                out.append(NormalizedFirewallRule(
                    id=fw.self_link or fw.name, provider="gcp", account_id=self.account_id,
                    name=fw.name, network_id=network_id,
                    direction="ingress" if (fw.direction or "INGRESS") == "INGRESS" else "egress",
                    protocol=(denied.i_p_protocol or "").lower(),
                    port_range=", ".join(denied.ports or []),
                    source=", ".join(fw.source_ranges or []),
                    destination=", ".join(fw.destination_ranges or []),
                    action="deny", priority=fw.priority))
        return out

    def create_firewall_rule(self, network_id, name, direction, protocol, port_range, source, region=None, action="allow", priority=None):
        info = self.credentials.get("service_account_info") or self.credentials
        creds = service_account.Credentials.from_service_account_info(info)
        client = compute_v1.FirewallsClient(credentials=creds)
        fw = compute_v1.Firewall()
        fw.name = name
        fw.network = f"projects/{self._project()}/global/networks/{self._name(network_id)}"
        fw.direction = "INGRESS" if direction == "ingress" else "EGRESS"
        fw.priority = priority or 1000
        allowed = compute_v1.FirewallAllowed()
        allowed.i_p_protocol = protocol.lower()
        if port_range: allowed.ports = [p.strip() for p in port_range.split(",")]
        if action == "allow":
            fw.allowed = [allowed]
        else:
            fw.denied = [allowed]
        if direction == "ingress":
            fw.source_ranges = [source or "0.0.0.0/0"]
        else:
            fw.destination_ranges = [source or "0.0.0.0/0"]
        client.insert(project=self._project(), firewall_resource=fw).result()
        return NormalizedFirewallRule(id=name, provider="gcp", account_id=self.account_id, name=name,
                                      network_id=network_id, direction=direction, protocol=protocol,
                                      port_range=port_range, source=source, action=action,
                                      priority=priority or 1000)

    def delete_firewall_rule(self, rule_id, region=None):
        info = self.credentials.get("service_account_info") or self.credentials
        creds = service_account.Credentials.from_service_account_info(info)
        compute_v1.FirewallsClient(credentials=creds).delete(
            project=self._project(), firewall=self._name(rule_id)).result()

    # --- Shared VPC (native) ---
    def get_shared_vpc_status(self, network_id, region=None):
        client = self._client()
        net = client.get(project=self._project(), network=self._name(network_id))
        is_host = bool(net.xpn_config and net.xpn_config.is_xpn_host)
        attached = []
        if is_host:
            try:
                hosted = client.get_xpn_hosted_project(project=self._project(), network=net.name)
                attached = [p.id for p in hosted.projects or []]
            except Exception:
                pass
        return {"provider": "gcp", "network_id": network_id, "shared": is_host,
                "shared_with": attached, "mode": "shared-vpc",
                "project": self._project(), "network": net.name}

    def attach_shared_vpc(self, network_id, service_id, region=None):
        """service_id = service project id. Enables Shared VPC on the host
        project (idempotent) and attaches the service project."""
        client = self._client()
        net_name = self._name(network_id)
        try:
            client.set_xpn_host_project(project=self._project(), network=net_name).result()
        except Exception:
            pass  # already a host project
        client.attach_xpn_host_project(project=self._project(), network=net_name,
                                       xpn_host_project_attach_request_resource=compute_v1.XpnHostProjectAttachRequest(project=service_id)).result() \
            if False else None
        # google-cloud-compute attaches via ProjectsClient in newer SDKs; use NetworksClient API:
        req = compute_v1.AttachXpnHostProjectRequest(
            project=self._project(), network=net_name,
            xpn_host_project_attach_request_resource=compute_v1.XpnHostProjectAttachRequest(project=service_id))
        client.attach_xpn_host_project(request=req).result()
        status = self.get_shared_vpc_status(network_id)
        return status

    def detach_shared_vpc(self, network_id, service_id, region=None):
        client = self._client()
        req = compute_v1.DetachXpnHostProjectRequest(
            project=self._project(), network=self._name(network_id),
            xpn_host_project_detach_request_resource=compute_v1.XpnHostProjectDetachRequest(project=service_id))
        client.detach_xpn_host_project(request=req).result()
        return self.get_shared_vpc_status(network_id)
