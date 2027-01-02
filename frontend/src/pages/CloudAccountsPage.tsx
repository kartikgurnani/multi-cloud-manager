import { useEffect, useState } from "react";
import { api } from "../api";
import type { CloudAccount, Provider } from "../types";

const PROVIDERS: { id: Provider; label: string; placeholder: string; regionHint: string }[] = [
  { id: "aws", label: "AWS", regionHint: "us-east-1", placeholder: JSON.stringify({ access_key_id: "", secret_access_key: "", region: "us-east-1" }, null, 2) },
  { id: "azure", label: "Azure", regionHint: "eastus", placeholder: JSON.stringify({ tenant_id: "", client_id: "", client_secret: "", subscription_id: "" }, null, 2) },
  { id: "gcp", label: "Google Cloud", regionHint: "us-central1", placeholder: JSON.stringify({ project_id: "", service_account_info: {} }, null, 2) },
  { id: "oci", label: "Oracle Cloud Infrastructure", regionHint: "ap-mumbai-1", placeholder: JSON.stringify({ user: "", fingerprint: "", tenancy: "", region: "ap-mumbai-1", key_content: "", pass_phrase: "" }, null, 2) },
  { id: "digitalocean", label: "DigitalOcean", regionHint: "blr1", placeholder: JSON.stringify({ token: "" }, null, 2) },
  { id: "hetzner", label: "Hetzner Cloud", regionHint: "fsn1", placeholder: JSON.stringify({ token: "" }, null, 2) },
  { id: "cloudflare", label: "Cloudflare", regionHint: "Global", placeholder: JSON.stringify({ api_token: "", account_id: "" }, null, 2) },
  { id: "alibaba", label: "Alibaba Cloud", regionHint: "cn-hangzhou", placeholder: JSON.stringify({ access_key_id: "", access_key_secret: "", security_token: "" }, null, 2) },
  { id: "baidu", label: "Baidu AI Cloud", regionHint: "bj", placeholder: JSON.stringify({ access_key_id: "", secret_access_key: "", security_token: "" }, null, 2) },
  { id: "samsung_cloud", label: "Samsung Cloud Platform", regionHint: "kr-west1", placeholder: JSON.stringify({ access_key_id: "", access_key_secret: "", security_token: "", environment: "s" }, null, 2) },
];

export default function CloudAccountsPage() {
  const [accounts, setAccounts] = useState<CloudAccount[]>([]);
  const [provider, setProvider] = useState<Provider>("aws");
  const [name, setName] = useState("");
  const [region, setRegion] = useState("");
  const [creds, setCreds] = useState(PROVIDERS[0].placeholder);
  const [msg, setMsg] = useState("");
  const selected = PROVIDERS.find(p => p.id === provider)!;
  const load = () => api.accounts().then(setAccounts).catch((e: any) => setMsg(String(e.message || e)));
  useEffect(() => { load(); }, []);
  const submit = async (e: any) => {
    e.preventDefault();
    try {
      await api.createAccount({ provider, name, default_region: region, credentials: JSON.parse(creds) });
      setMsg("Cloud account saved. Credentials are encrypted at rest.");
      setName("");
      load();
    } catch (err: any) { setMsg(String(err.message || err)); }
  };
  return (<div><h1>Cloud Accounts</h1><p className="muted">Connect cloud accounts using tenant-scoped encrypted credentials. Provider connection checks and resource inventory depend on each integration's current capability stage.</p>
    {msg && <div className="error">{msg}</div>}
    <table><thead><tr><th>Name</th><th>Provider</th><th>Default region</th><th>Status</th><th></th></tr></thead>
    <tbody>{accounts.map(a => (<tr key={a.id}><td>{a.name}</td><td className={`p-${a.provider}`}>{PROVIDERS.find(p => p.id === a.provider)?.label || a.provider}</td>
      <td>{a.default_region || "—"}</td><td>{a.status}</td>
      <td><button className="ghost" onClick={async () => { try { await api.testAccount(a.id); setMsg("Connection validated."); } catch (e: any) { setMsg(String(e.message || e)); } load(); }}>Test connection</button></td></tr>))}</tbody></table>
    <h2>Add cloud account</h2>
    <form onSubmit={submit}>
      <label>Provider<select value={provider} onChange={e => { const next = e.target.value as Provider; setProvider(next); setCreds(PROVIDERS.find(p => p.id === next)!.placeholder); }}>
        {PROVIDERS.map(p => <option key={p.id} value={p.id}>{p.label}</option>)}</select></label>
      <label>Account name<input value={name} onChange={e => setName(e.target.value)} required placeholder="e.g. Production" /></label>
      <label>Default region / location<input value={region} onChange={e => setRegion(e.target.value)} placeholder={selected.regionHint} /></label>
      <label>Credentials (JSON)<textarea rows={9} value={creds} onChange={e => setCreds(e.target.value)} spellCheck={false} /></label>
      <button className="btn">Save account</button>
    </form></div>);
}
