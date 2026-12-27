import { useEffect, useState } from "react";
import { api } from "../api";
import type { CloudAccount, FirewallRule, Network, NetworkingStats, NetRoute, SharedVpcStatus, Subnet } from "../types";

const SERVICE_HINT: Record<string, string> = {
  gcp: "Service project ID (e.g. my-service-project)",
  aws: "AWS account ID to share with (12 digits)",
  azure: "Remote VNet ARM id, or resourceGroup/vnetName",
};

export default function NetworkingDashboard() {
  const [networks, setNetworks] = useState<Network[]>([]);
  const [errors, setErrors] = useState<any[]>([]);
  const [stats, setStats] = useState<NetworkingStats | null>(null);
  const [accounts, setAccounts] = useState<CloudAccount[]>([]);
  const [provider, setProvider] = useState("");
  const [selected, setSelected] = useState<Network | null>(null);
  const [subnets, setSubnets] = useState<Subnet[]>([]);
  const [routes, setRoutes] = useState<NetRoute[]>([]);
  const [rules, setRules] = useState<FirewallRule[]>([]);
  const [shared, setShared] = useState<SharedVpcStatus | null>(null);
  const [loading, setLoading] = useState(true);
  const [msg, setMsg] = useState("");
  // create network
  const [newAccount, setNewAccount] = useState(""); const [newName, setNewName] = useState(""); const [newCidr, setNewCidr] = useState(""); const [newRegion, setNewRegion] = useState("");
  // create subnet
  const [subName, setSubName] = useState(""); const [subCidr, setSubCidr] = useState(""); const [subRegion, setSubRegion] = useState(""); const [subAz, setSubAz] = useState("");
  // create route
  const [routeDest, setRouteDest] = useState(""); const [routeTarget, setRouteTarget] = useState("");
  // firewall rule
  const [fwName, setFwName] = useState(""); const [fwDir, setFwDir] = useState("ingress"); const [fwProto, setFwProto] = useState("tcp");
  const [fwPort, setFwPort] = useState("443"); const [fwSource, setFwSource] = useState("0.0.0.0/0"); const [fwAction, setFwAction] = useState("allow");
  // shared vpc
  const [serviceId, setServiceId] = useState("");

  const loadNetworks = async () => {
    setLoading(true);
    try {
      const [a, b, accts] = await Promise.all([api.networks(provider), api.networkingStats(), api.accounts()]);
      setNetworks(a.networks); setErrors(a.errors || []); setStats(b); setAccounts(accts);
      if (!newAccount && accts.length) setNewAccount(accts[0].id);
    } catch (e: any) { setMsg(String(e.message || e)); } finally { setLoading(false); }
  };
  useEffect(() => { loadNetworks(); }, [provider]);

  const loadDetail = async (n: Network) => {
    setSelected(n);
    try {
      const [s, r, f, sh] = await Promise.all([
        api.subnets(n.account_id, n.id), api.routes(n.account_id, n.id),
        api.firewallRules(n.account_id, n.id), api.sharedVpcStatus(n.account_id, n.id),
      ]);
      setSubnets(s.subnets); setRoutes(r.routes); setRules(f.rules); setShared(sh);
    } catch (e: any) { setMsg(String(e.message || e)); }
  };

  const refreshDetail = () => { if (selected) loadDetail(selected); };

  const createNetwork = async (e: any) => {
    e.preventDefault();
    try { await api.createNetwork(newAccount, newName, newCidr, newRegion); setMsg(`Network ${newName} created`); setNewName(""); loadNetworks(); }
    catch (err: any) { setMsg(String(err.message || err)); }
  };

  const delNetwork = async (n: Network) => {
    if (!confirm(`Delete network ${n.name}?`)) return;
    try { await api.deleteNetwork(n.account_id, n.id); setMsg(`Network ${n.name} deleted`); if (selected?.id === n.id) setSelected(null); loadNetworks(); }
    catch (err: any) { setMsg(String(err.message || err)); }
  };

  const createSubnet = async (e: any) => {
    e.preventDefault(); if (!selected) return;
    try { await api.createSubnet({ account_id: selected.account_id, network_id: selected.id, name: subName, cidr: subCidr, region: subRegion, az: subAz }); setMsg(`Subnet ${subName} created`); setSubName(""); setSubCidr(""); refreshDetail(); }
    catch (err: any) { setMsg(String(err.message || err)); }
  };

  const delSubnet = async (s: Subnet) => {
    if (!confirm(`Delete subnet ${s.name}?`)) return;
    try { await api.deleteSubnet(s.account_id, s.id); refreshDetail(); }
    catch (err: any) { setMsg(String(err.message || err)); }
  };

  const createRoute = async (e: any) => {
    e.preventDefault(); if (!selected) return;
    try { await api.createRoute({ account_id: selected.account_id, network_id: selected.id, destination: routeDest, target: routeTarget }); setMsg("Route created"); setRouteDest(""); setRouteTarget(""); refreshDetail(); }
    catch (err: any) { setMsg(String(err.message || err)); }
  };

  const createRule = async (e: any) => {
    e.preventDefault(); if (!selected) return;
    try { await api.createFirewallRule({ account_id: selected.account_id, network_id: selected.id, name: fwName, direction: fwDir, protocol: fwProto, port_range: fwPort, source: fwSource, action: fwAction }); setMsg(`Firewall rule ${fwName} created`); setFwName(""); refreshDetail(); }
    catch (err: any) { setMsg(String(err.message || err)); }
  };

  const delRule = async (r: FirewallRule) => {
    if (!confirm(`Delete firewall rule ${r.name}?`)) return;
    try { await api.deleteFirewallRule(r.account_id, r.id); refreshDetail(); }
    catch (err: any) { setMsg(String(err.message || err)); }
  };

  const attach = async (e: any) => {
    e.preventDefault(); if (!selected) return;
    try { const st = await api.attachSharedVpc(selected.account_id, selected.id, serviceId); setShared(st); setMsg("Shared VPC attach succeeded"); setServiceId(""); loadNetworks(); }
    catch (err: any) { setMsg(String(err.message || err)); }
  };

  const detach = async (sid: string) => {
    if (!selected || !confirm(`Detach ${sid}?`)) return;
    try { const st = await api.detachSharedVpc(selected.account_id, selected.id, sid); setShared(st); setMsg("Detached"); loadNetworks(); }
    catch (err: any) { setMsg(String(err.message || err)); }
  };

  return (<div>
    <h1>Networking</h1>
    <p className="muted">AWS VPCs · Azure VNets · GCP VPC networks — with Shared VPC management (GCP host/service projects · AWS RAM sharing · Azure VNet peering).</p>
    {msg && <div className="error">{msg}</div>}
    {errors.map((e, k) => <div className="error" key={k}>Account {e.account_id} ({e.provider}): {e.error}</div>)}
    <div className="cards">
      <div className="card"><h3>Total networks</h3><div className="big">{stats?.total_networks ?? "—"}</div></div>
      <div className="card"><h3>Shared VPCs</h3><div className="big" style={{ color: "#4ade80" }}>{stats?.shared_networks ?? "—"}</div></div>
      <div className="card"><h3>AWS VPC</h3><div className="big">{stats?.by_provider?.aws ?? 0}</div></div>
      <div className="card"><h3>Azure VNet</h3><div className="big">{stats?.by_provider?.azure ?? 0}</div></div>
      <div className="card"><h3>GCP VPC</h3><div className="big">{stats?.by_provider?.gcp ?? 0}</div></div>
    </div>

    <div className="toolbar">
      <select value={provider} onChange={e => setProvider(e.target.value)}>
        <option value="">All providers</option><option value="aws">AWS VPC</option><option value="azure">Azure VNet</option><option value="gcp">GCP VPC</option>
      </select>
      <button className="btn" onClick={loadNetworks}>Refresh</button>
    </div>

    <h2>Networks</h2>
    {loading ? <p>Loading networks…</p> : networks.length === 0 ? (
      <p className="muted">No networks found. Add a cloud account under “Cloud Accounts”, then refresh.</p>
    ) : (
      <table><thead><tr><th>Network</th><th>Provider</th><th>CIDR</th><th>Region</th><th>Shared VPC</th><th>Shared with</th><th>Actions</th></tr></thead>
      <tbody>{networks.map(n => (
        <tr key={n.provider + n.id} style={selected?.id === n.id ? { outline: "2px solid #2563eb" } : undefined}>
          <td><b>{n.name}</b><br/><span className="muted">{n.id}</span></td>
          <td className={`p-${n.provider}`}>{n.provider.toUpperCase()}</td>
          <td>{n.cidr || "—"}</td><td>{n.region || "—"}</td>
          <td>{n.shared ? <span className="badge running">shared</span> : <span className="badge other">private</span>}</td>
          <td>{n.shared_with?.length ? n.shared_with.join(", ") : "—"}</td>
          <td>
            <button className="ghost" onClick={() => loadDetail(n)}>Manage</button>
            <button className="danger" onClick={() => delNetwork(n)}>Delete</button>
          </td>
        </tr>))}</tbody></table>
    )}

    <h2>Create network</h2>
    <form onSubmit={createNetwork} style={{ gridTemplateColumns: "1fr 1fr 1fr 1fr auto", alignItems: "end", maxWidth: "none" }}>
      <label>Cloud account<select value={newAccount} onChange={e => setNewAccount(e.target.value)}>
        {accounts.map(a => <option key={a.id} value={a.id}>{a.name} ({a.provider})</option>)}
      </select></label>
      <label>Name<input value={newName} onChange={e => setNewName(e.target.value)} required placeholder="hub-vpc" /></label>
      <label>CIDR<input value={newCidr} onChange={e => setNewCidr(e.target.value)} placeholder="10.0.0.0/16" /></label>
      <label>Region<input value={newRegion} onChange={e => setNewRegion(e.target.value)} placeholder="us-east-1 / eastus" /></label>
      <button className="btn">Create</button>
    </form>

    {selected && (<div>
      <h2>Managing {selected.name} <span className="muted">({selected.provider.toUpperCase()})</span></h2>

      <div className="card" style={{ marginBottom: 16 }}>
        <h3>Shared VPC {shared?.mode ? `· ${shared.mode}` : ""}</h3>
        {shared ? (<div>
          <p>{shared.shared ? <span className="badge running">shared</span> : <span className="badge other">not shared</span>}
            {" "}<span className="muted">Shared with: {shared.shared_with?.length ? shared.shared_with.join(", ") : "—"}</span></p>
          {shared.shared_with?.map(sid => (
            <button key={sid} className="danger" style={{ marginRight: 6 }} onClick={() => detach(sid)}>Detach {sid}</button>
          ))}
        </div>) : <p className="muted">Status unavailable</p>}
        <form onSubmit={attach} style={{ display: "flex", gap: 10, alignItems: "end", maxWidth: "none" }}>
          <label style={{ flex: 1 }}>Attach — {SERVICE_HINT[selected.provider]}
            <input value={serviceId} onChange={e => setServiceId(e.target.value)} required placeholder={SERVICE_HINT[selected.provider]} /></label>
          <button className="btn">Attach to Shared VPC</button>
        </form>
      </div>

      <h3>Subnets</h3>
      {subnets.length === 0 ? <p className="muted">No subnets.</p> : (
        <table><thead><tr><th>Name</th><th>CIDR</th><th>Region / AZ</th><th></th></tr></thead>
        <tbody>{subnets.map(s => (<tr key={s.id}><td>{s.name}</td><td>{s.cidr}</td><td>{s.region}{s.az ? ` / ${s.az}` : ""}</td>
          <td><button className="danger" onClick={() => delSubnet(s)}>Delete</button></td></tr>))}</tbody></table>
      )}
      <form onSubmit={createSubnet} style={{ gridTemplateColumns: "1fr 1fr 1fr 1fr auto", alignItems: "end", maxWidth: "none", marginTop: 10 }}>
        <label>Name<input value={subName} onChange={e => setSubName(e.target.value)} required placeholder="public-1" /></label>
        <label>CIDR<input value={subCidr} onChange={e => setSubCidr(e.target.value)} required placeholder="10.0.1.0/24" /></label>
        <label>Region<input value={subRegion} onChange={e => setSubRegion(e.target.value)} placeholder="us-east-1" /></label>
        <label>AZ (AWS)<input value={subAz} onChange={e => setSubAz(e.target.value)} placeholder="us-east-1a" /></label>
        <button className="btn">Add subnet</button>
      </form>

      <h3>Routes</h3>
      {routes.length === 0 ? <p className="muted">No routes.</p> : (
        <table><thead><tr><th>Destination</th><th>Target</th><th>Next hop</th></tr></thead>
        <tbody>{routes.map((r, i) => (<tr key={r.id + i}><td>{r.destination}</td><td>{r.target || "—"}</td><td>{r.next_hop || "—"}</td></tr>))}</tbody></table>
      )}
      <form onSubmit={createRoute} style={{ display: "flex", gap: 10, alignItems: "end", maxWidth: "none", marginTop: 10 }}>
        <label style={{ flex: 1 }}>Destination CIDR<input value={routeDest} onChange={e => setRouteDest(e.target.value)} required placeholder="0.0.0.0/0" /></label>
        <label style={{ flex: 1 }}>Target<input value={routeTarget} onChange={e => setRouteTarget(e.target.value)} required placeholder="igw-…" /></label>
        <button className="btn">Add route</button>
      </form>

      <h3>Firewall / security group rules</h3>
      {rules.length === 0 ? <p className="muted">No rules.</p> : (
        <table><thead><tr><th>Name</th><th>Direction</th><th>Protocol</th><th>Port</th><th>Source</th><th>Action</th><th></th></tr></thead>
        <tbody>{rules.map((r, i) => (<tr key={r.id + i}><td>{r.name}</td><td>{r.direction}</td><td>{r.protocol}</td><td>{r.port_range || "—"}</td><td>{r.source || "—"}</td><td>{r.action}</td>
          <td><button className="danger" onClick={() => delRule(r)}>Delete</button></td></tr>))}</tbody></table>
      )}
      <form onSubmit={createRule} style={{ gridTemplateColumns: "1fr 1fr 1fr 1fr 1fr 1fr auto", alignItems: "end", maxWidth: "none", marginTop: 10 }}>
        <label>Rule / SG name<input value={fwName} onChange={e => setFwName(e.target.value)} required placeholder="web-https" /></label>
        <label>Direction<select value={fwDir} onChange={e => setFwDir(e.target.value)}><option value="ingress">ingress</option><option value="egress">egress</option></select></label>
        <label>Protocol<select value={fwProto} onChange={e => setFwProto(e.target.value)}><option value="tcp">tcp</option><option value="udp">udp</option><option value="icmp">icmp</option><option value="all">all</option></select></label>
        <label>Port range<input value={fwPort} onChange={e => setFwPort(e.target.value)} placeholder="443 or 8000-9000" /></label>
        <label>Source CIDR<input value={fwSource} onChange={e => setFwSource(e.target.value)} /></label>
        <label>Action<select value={fwAction} onChange={e => setFwAction(e.target.value)}><option value="allow">allow</option><option value="deny">deny</option></select></label>
        <button className="btn">Add rule</button>
      </form>
    </div>)}
  </div>);
}
