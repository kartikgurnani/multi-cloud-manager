import { useEffect, useState } from "react";
import { api } from "../api";
import type { CloudAccount } from "../types";

const PLACEHOLDER: Record<string, string> = {
  aws: JSON.stringify({ access_key_id: "", secret_access_key: "", region: "us-east-1" }, null, 2),
  azure: JSON.stringify({ tenant_id: "", client_id: "", client_secret: "", subscription_id: "" }, null, 2),
  gcp: JSON.stringify({ project_id: "", service_account_info: { /* paste service-account JSON */ } }, null, 2),
};

export default function CloudAccountsPage() {
  const [accounts, setAccounts] = useState<CloudAccount[]>([]);
  const [provider, setProvider] = useState("aws"); const [name, setName] = useState("");
  const [region, setRegion] = useState(""); const [creds, setCreds] = useState(PLACEHOLDER.aws);
  const [msg, setMsg] = useState("");
  const load = () => api.accounts().then(setAccounts).catch((e: any) => setMsg(String(e.message || e)));
  useEffect(() => { load(); }, []);
  const submit = async (e: any) => {
    e.preventDefault();
    try {
      await api.createAccount({ provider, name, default_region: region, credentials: JSON.parse(creds) });
      setMsg("Cloud account saved (credentials encrypted at rest)."); load();
    } catch (err: any) { setMsg(String(err.message || err)); }
  };
  return (<div><h1>Cloud Accounts</h1><p className="muted">One account per tenant per cloud. Credentials are encrypted and never shown again.</p>
    {msg && <div className="error">{msg}</div>}
    <table><thead><tr><th>Name</th><th>Provider</th><th>Default region</th><th>Status</th><th></th></tr></thead>
    <tbody>{accounts.map(a => (<tr key={a.id}><td>{a.name}</td><td className={`p-${a.provider}`}>{a.provider.toUpperCase()}</td>
      <td>{a.default_region || "—"}</td><td>{a.status}</td>
      <td><button className="ghost" onClick={async () => { try { await api.testAccount(a.id); } catch (e: any) { setMsg(String(e.message || e)); } load(); }}>Test connection</button></td></tr>))}</tbody></table>
    <h2>Add cloud account</h2>
    <form onSubmit={submit}>
      <label>Provider<select value={provider} onChange={e => { setProvider(e.target.value); setCreds(PLACEHOLDER[e.target.value]); }}>
        <option value="aws">AWS</option><option value="azure">Azure</option><option value="gcp">GCP</option></select></label>
      <label>Account name<input value={name} onChange={e => setName(e.target.value)} required placeholder="e.g. Production" /></label>
      <label>Default region<input value={region} onChange={e => setRegion(e.target.value)} placeholder="us-east-1 / eastus / us-central1" /></label>
      <label>Credentials (JSON)<textarea rows={8} value={creds} onChange={e => setCreds(e.target.value)} /></label>
      <button className="btn">Save account</button>
    </form></div>);
}
