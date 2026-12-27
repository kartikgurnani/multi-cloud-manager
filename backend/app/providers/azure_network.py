from azure.identity import ClientSecretCredential
from azure.mgmt.network import NetworkManagementClient
from .network_base import (NetworkProvider, NormalizedNetwork, NormalizedSubnet,
                           NormalizedRoute, NormalizedFirewallRule)

class AzureNetworkProvider(NetworkProvider):
    """Azure VNets via azure-mgmt-network. credentials: {tenant_id, client_id,
    client_secret, subscription_id, resource_group?}
    Shared VPC equivalent == VNet peering (hub-spoke): attach creates a peering
    from this VNet to the remote VNet identified by service_id (full ARM id or
    'resourceGroup/vnetName')."""
    def _client(self):
        c = self.credentials
        cred = ClientSecretCredential(c["tenant_id"], c["client_id"], c["client_secret"])
        return NetworkManagementClient(cred, c["subscription_id"])

    def _rg(self):
        return self.credentials.get("resource_group") or self.default_region or "rg-shared"

    def _parse_vnet_id(self, vnet_id):
        # .../resourceGroups/<rg>/providers/Microsoft.Network/virtualNetworks/<name>
        if "/resourceGroups/" in vnet_id:
            parts = vnet_id.split("/")
            return parts[parts.index("resourceGroups") + 1], parts[-1]
        if "/" in vnet_id:
            rg, name = vnet_id.split("/", 1); return rg, name
        return self._rg(), vnet_id

    def _peerings(self, rg, name):
        client = self._client()
        try:
            return list(client.virtual_network_peerings.list(rg, name))
        except Exception:
            return []

    # --- networks (VNets) ---
    def list_networks(self, region=None):
        client = self._client(); out = []
        for vnet in client.virtual_networks.list_all():
            rg, _ = self._parse_vnet_id(vnet.id or "")
            peers = self._peerings(rg, vnet.name)
            cidrs = ", ".join(a.address_prefix for a in (vnet.address_space.address_prefixes or []))
            out.append(NormalizedNetwork(
                id=vnet.id or vnet.name, provider="azure", account_id=self.account_id,
                name=vnet.name, cidr=cidrs, region=vnet.location or "",
                shared=len(peers) > 0,
                shared_with=[p.remote_virtual_network.id for p in peers if p.remote_virtual_network],
                tags=vnet.tags or {}))
        return [n for n in out if not region or n.region == region]

    def create_network(self, name, cidr="", region=""):
        client = self._client()
        rg = self._rg()
        vnet = client.virtual_networks.begin_create_or_update(
            rg, name, {"location": region or self.default_region or "eastus",
                       "address_space": {"address_prefixes": [cidr or "10.0.0.0/16"]}}).result()
        return NormalizedNetwork(id=vnet.id or name, provider="azure", account_id=self.account_id,
                                 name=name, cidr=cidr or "10.0.0.0/16", region=vnet.location or region)

    def delete_network(self, network_id, region=None):
        rg, name = self._parse_vnet_id(network_id)
        self._client().virtual_networks.begin_delete(rg, name).result()

    # --- subnets ---
    def list_subnets(self, network_id, region=None):
        rg, vname = self._parse_vnet_id(network_id)
        client = self._client(); out = []
        for s in client.subnets.list(rg, vname):
            out.append(NormalizedSubnet(
                id=s.id or s.name, provider="azure", account_id=self.account_id,
                name=s.name, network_id=network_id, cidr=s.address_prefix or "",
                region=region or ""))
        return out

    def create_subnet(self, network_id, name, cidr, region="", az=""):
        rg, vname = self._parse_vnet_id(network_id)
        s = self._client().subnets.begin_create_or_update(
            rg, vname, name, {"address_prefix": cidr}).result()
        return NormalizedSubnet(id=s.id or name, provider="azure", account_id=self.account_id,
                                name=name, network_id=network_id, cidr=cidr, region=region)

    def delete_subnet(self, subnet_id, region=None):
        # subnet_id: full ARM id .../virtualNetworks/<vnet>/subnets/<name>
        parts = subnet_id.split("/")
        vname = parts[parts.index("virtualNetworks") + 1]
        rg = parts[parts.index("resourceGroups") + 1]
        self._client().subnets.begin_delete(rg, vname, parts[-1]).result()

    # --- routes (route tables attached to the VNet) ---
    def list_routes(self, network_id, region=None):
        rg, vname = self._parse_vnet_id(network_id)
        client = self._client(); out = []
        vnet = client.virtual_networks.get(rg, vname)
        for sub in client.subnets.list(rg, vname):
            if not sub.route_table or not sub.route_table.id: continue
            rt_name = sub.route_table.id.split("/")[-1]
            rt = client.route_tables.get(rg, rt_name)
            for r in rt.routes or []:
                out.append(NormalizedRoute(
                    id=r.id or r.name, provider="azure", account_id=self.account_id, network_id=network_id,
                    destination=r.address_prefix or "", target=r.next_hop_type or "",
                    next_hop=r.next_hop_ip_address or ""))
        return out

    # --- NSGs as firewall rules ---
    def list_firewall_rules(self, network_id, region=None):
        rg, vname = self._parse_vnet_id(network_id)
        client = self._client(); out = []
        vnet = client.virtual_networks.get(rg, vname)
        nsg_ids = set()
        for sub in client.subnets.list(rg, vname):
            if sub.network_security_group and sub.network_security_group.id:
                nsg_ids.add(sub.network_security_group.id)
        for nsg_id in nsg_ids:
            nsg = client.network_security_groups.get(rg, nsg_id.split("/")[-1])
            for rule in (nsg.security_rules or []):
                out.append(NormalizedFirewallRule(
                    id=rule.id or rule.name, provider="azure", account_id=self.account_id,
                    name=rule.name, network_id=network_id,
                    direction=(rule.direction or "Inbound").lower(),
                    protocol=(rule.protocol or "Tcp").lower(),
                    port_range=rule.destination_port_range or (",".join(rule.destination_port_ranges or [])),
                    source=rule.source_address_prefix or (",".join(rule.source_address_prefixes or [])),
                    destination=rule.destination_address_prefix or "",
                    action=(rule.access or "Allow").lower(), priority=rule.priority))
        return out

    def create_firewall_rule(self, network_id, name, direction, protocol, port_range, source, region=None, action="allow", priority=None):
        rg, vname = self._parse_vnet_id(network_id)
        client = self._client()
        # find or create an NSG named after the network in the VNet's RG
        nsg_name = f"nsg-{vname}"
        try:
            client.network_security_groups.get(rg, nsg_name)
        except Exception:
            client.network_security_groups.begin_create_or_update(
                rg, nsg_name, {"location": region or self.default_region or "eastus"}).result()
        rule = client.security_rules.begin_create_or_update(
            rg, nsg_name, name,
            {"protocol": protocol.capitalize(), "source_port_range": "*",
             "destination_port_range": port_range or "*", "source_address_prefix": source or "*",
             "destination_address_prefix": "*",
             "access": "Allow" if action == "allow" else "Deny",
             "priority": priority or 1000,
             "direction": "Inbound" if direction == "ingress" else "Outbound",
             "description": name}).result()
        return NormalizedFirewallRule(id=rule.id or name, provider="azure", account_id=self.account_id,
                                      name=name, network_id=network_id, direction=direction,
                                      protocol=protocol, port_range=port_range, source=source,
                                      action=action, priority=priority or 1000)

    def delete_firewall_rule(self, rule_id, region=None):
        # rule_id: .../networkSecurityGroups/<nsg>/securityRules/<rule>
        parts = rule_id.split("/")
        rg = parts[parts.index("resourceGroups") + 1]
        nsg = parts[parts.index("networkSecurityGroups") + 1]
        self._client().security_rules.begin_delete(rg, nsg, parts[-1]).result()

    # --- Shared VPC equivalent (VNet peering) ---
    def get_shared_vpc_status(self, network_id, region=None):
        rg, name = self._parse_vnet_id(network_id)
        peers = self._peerings(rg, name)
        return {"provider": "azure", "network_id": network_id, "shared": len(peers) > 0,
                "shared_with": [p.remote_virtual_network.id for p in peers if p.remote_virtual_network],
                "mode": "vnet-peering"}

    def attach_shared_vpc(self, network_id, service_id, region=None):
        """Create a one-way peering from this VNet to remote VNet service_id
        (full ARM id or 'resourceGroup/vnetName')."""
        rg, name = self._parse_vnet_id(network_id)
        remote_id = service_id if "/subscriptions/" in service_id else service_id
        peer_name = "mcm-peer-" + remote_id.split("/")[-1]
        peer = self._client().virtual_network_peerings.begin_create_or_update(
            rg, name, peer_name,
            {"remote_virtual_network": {"id": remote_id}, "allow_virtual_network_access": True}).result()
        return {"provider": "azure", "network_id": network_id, "shared_with": [remote_id], "mode": "vnet-peering",
                "peering": peer.name}

    def detach_shared_vpc(self, network_id, service_id, region=None):
        rg, name = self._parse_vnet_id(network_id)
        for p in self._peerings(rg, name):
            if p.remote_virtual_network and p.remote_virtual_network.id == service_id:
                self._client().virtual_network_peerings.begin_delete(rg, name, p.name).result()
        return {"provider": "azure", "network_id": network_id, "shared_with": [], "mode": "vnet-peering"}
