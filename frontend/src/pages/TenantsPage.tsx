import { useEffect, useState } from "react";
import { api } from "../api";
export default function TenantsPage() {
  const [tenants, setTenants] = useState<any[]>([]); const [name, setName] = useState(""); const [msg, setMsg] = useState("");
  const load = () => api.tenants().then(setTenants).catch((e: any) => setMsg(String(e.message || e)));
  useEffect(() => { load(); }, []);
  return (<div><h1>Tenants</h1><p className="muted">Your tenant owns its users, cloud accounts and audit log. Data is strictly isolated per tenant.</p>
    {msg && <div className="error">{msg}</div>}
    {tenants.map(t => <div className="card" key={t.id} style={{marginBottom:10}}><b>{t.name}</b> <span className="muted">@{t.slug} · {t.id}</span></div>)}
    <form onSubmit={async e => { e.preventDefault(); try { await api.createTenant(name); setMsg("Tenant created."); setName(""); load(); } catch (err: any) { setMsg(String(err.message || err)); } }}>
      <label>New tenant name<input value={name} onChange={e => setName(e.target.value)} placeholder="e.g. Acme Staging" /></label>
      <button className="btn">Create tenant</button></form></div>);
}
