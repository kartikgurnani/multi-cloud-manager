import { useEffect, useState } from "react";
import { api } from "../api";
import type { Instance, Stats } from "../types";

const badge = (s: string) => s === "running" ? "running" : s === "stopped" ? "stopped" : "other";

export default function ComputeDashboard() {
  const [instances, setInstances] = useState<Instance[]>([]);
  const [errors, setErrors] = useState<any[]>([]);
  const [stats, setStats] = useState<Stats | null>(null);
  const [provider, setProvider] = useState(""); const [region, setRegion] = useState("");
  const [q, setQ] = useState(""); const [loading, setLoading] = useState(true); const [msg, setMsg] = useState("");

  const load = async () => {
    setLoading(true);
    try {
      const [a, b] = await Promise.all([api.instances(provider, region), api.stats()]);
      setInstances(a.instances); setErrors(a.errors || []); setStats(b);
    } catch (e: any) { setMsg(String(e.message || e)); } finally { setLoading(false); }
  };
  useEffect(() => { load(); }, [provider, region]);

  const act = async (i: Instance, action: string) => {
    if (!confirm(`${action} instance ${i.name}?`)) return;
    try { await api.action(i.account_id, i.id, action, i.region); setMsg(`${action} sent for ${i.name}`); load(); }
    catch (e: any) { setMsg(String(e.message || e)); }
  };

  const filtered = instances.filter(i => !q || `${i.name} ${i.public_ip} ${i.id}`.toLowerCase().includes(q.toLowerCase()));

  return (<div>
    <h1>Compute Engine</h1>
    <p className="muted">Virtual machines across AWS EC2, Azure VMs, Google Compute Engine and Alibaba ECS inventory — one unified view for your tenant.</p>
    {msg && <div className="error">{msg}</div>}
    {errors.map((e, k) => <div className="error" key={k}>Account {e.account_id} ({e.provider}): {e.error}</div>)}
    <div className="cards">
      <div className="card"><h3>Total instances</h3><div className="big">{stats?.total ?? "—"}</div></div>
      <div className="card"><h3>Running</h3><div className="big" style={{color:"#4ade80"}}>{stats?.running ?? "—"}</div></div>
      <div className="card"><h3>Stopped</h3><div className="big">{stats?.stopped ?? "—"}</div></div>
      <div className="card"><h3>AWS</h3><div className="big">{stats?.by_provider?.aws ?? 0}</div></div>
      <div className="card"><h3>Azure</h3><div className="big">{stats?.by_provider?.azure ?? 0}</div></div>
      <div className="card"><h3>GCP</h3><div className="big">{stats?.by_provider?.gcp ?? 0}</div></div>
      <div className="card"><h3>Alibaba Cloud</h3><div className="big">{stats?.by_provider?.alibaba ?? 0}</div></div>
    </div>
    <div className="toolbar">
      <select value={provider} onChange={e => setProvider(e.target.value)}>
        <option value="">All providers</option><option value="aws">AWS</option><option value="azure">Azure</option><option value="gcp">GCP</option><option value="alibaba">Alibaba Cloud</option>
      </select>
      <input placeholder="Filter by region (e.g. us-east-1)…" value={region} onChange={e => setRegion(e.target.value)} />
      <input placeholder="Search name, IP or id…" value={q} onChange={e => setQ(e.target.value)} />
      <button className="btn" onClick={load}>Refresh</button>
    </div>
    {loading ? <p>Loading instances…</p> : filtered.length === 0 ? (
      <p className="muted">No instances found. Add a cloud account under “Cloud Accounts”, then refresh.</p>
    ) : (
      <table><thead><tr><th>Instance</th><th>Provider</th><th>Status</th><th>Region / Zone</th><th>Size</th><th>Public IP</th><th>Private IP</th><th>Actions</th></tr></thead>
      <tbody>{filtered.map(i => (
        <tr key={i.provider + i.id}>
          <td><b>{i.name}</b><br/><span className="muted">{i.id}</span></td>
          <td className={`p-${i.provider}`}>{i.provider.toUpperCase()}</td>
          <td><span className={`badge ${badge(i.status)}`}>{i.status}</span></td>
          <td>{i.region}{i.zone && i.zone !== i.region ? ` / ${i.zone}` : ""}</td>
          <td>{i.size}</td><td>{i.public_ip || "—"}</td><td>{i.private_ip || "—"}</td>
          <td>
            {i.provider === "alibaba" ? <span className="muted">Read-only</span> : <>
              <button className="ghost" onClick={() => act(i, "start")}>Start</button>
              <button className="ghost" onClick={() => act(i, "stop")}>Stop</button>
              <button className="ghost" onClick={() => act(i, "reboot")}>Reboot</button>
              <button className="danger" onClick={() => act(i, "delete")}>Delete</button>
            </>}
          </td>
        </tr>))}</tbody></table>
    )}
  </div>);
}
