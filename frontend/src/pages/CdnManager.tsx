import { useEffect, useState } from "react";
import { api } from "../api";

type Service = { id: string; name?: string; type?: string; active_version?: number; versions?: unknown[] };
type Domain = { name: string; comment?: string };
type Version = { number: number; active: boolean; locked: boolean; comment?: string };

export default function CdnManager() {
  const [configured, setConfigured] = useState(false);
  const [login, setLogin] = useState("");
  const [services, setServices] = useState<Service[]>([]);
  const [selected, setSelected] = useState("");
  const [domains, setDomains] = useState<Domain[]>([]);
  const [versions, setVersions] = useState<Version[]>([]);
  const [purgeUrl, setPurgeUrl] = useState("");
  const [message, setMessage] = useState("");
  const [busy, setBusy] = useState(false);

  const refresh = async () => {
    setBusy(true); setMessage("");
    try {
      const state = await api.cdnStatus();
      setConfigured(!!state.configured); setLogin(state.login || "");
      if (state.configured) {
        const result = await api.cdnServices();
        setServices(result.services || []);
        if (!selected && result.services?.length) setSelected(result.services[0].id);
      } else setServices([]);
    } catch (e: any) { setMessage(String(e.message || e)); }
    finally { setBusy(false); }
  };
  useEffect(() => { refresh(); }, []);
  useEffect(() => {
    if (!selected) { setDomains([]); setVersions([]); return; }
    Promise.all([api.cdnDomains(selected), api.cdnVersions(selected)]).then(([d, v]) => {
      setDomains(d.domains || []); setVersions(v.versions || []);
    }).catch((e: any) => setMessage(String(e.message || e)));
  }, [selected]);

  const purge = async (e: React.FormEvent) => {
    e.preventDefault(); setBusy(true);
    try { await api.cdnPurge(purgeUrl); setMessage("Fastly cache purge requested."); setPurgeUrl(""); }
    catch (err: any) { setMessage(String(err.message || err)); }
    finally { setBusy(false); }
  };

  return <div>
    <h1>CDN Manager</h1>
    <p className="muted">Manage CDN service inventory, domains, versions and on-demand URL cache purges. Fastly credentials stay on the backend.</p>
    {message && <div className="muted" role="status">{message}</div>}
    {!configured ? <section className="card"><h2>Fastly not configured</h2><p>Set <code>FASTLY_API_TOKEN</code> in the backend environment and restart the API.</p></section> :
      <>
        <section className="card"><h2>Fastly connection</h2><p>Connected as {login || "Fastly account"}</p><button className="ghost" disabled={busy} onClick={refresh}>Refresh services</button></section>
        <section className="card"><h2>Services</h2>
          <label>Fastly service<select value={selected} onChange={e => setSelected(e.target.value)}>{services.map(s => <option key={s.id} value={s.id}>{s.name || s.id} ({s.id})</option>)}</select></label>
          <table><thead><tr><th>Service</th><th>ID</th><th>Active version</th></tr></thead><tbody>{services.map(s => <tr key={s.id}><td>{s.name || "—"}</td><td>{s.id}</td><td>{s.active_version ?? "—"}</td></tr>)}</tbody></table>
        </section>
        {selected && <div className="grid">
          <section className="card"><h2>Domains</h2><ul>{domains.map(d => <li key={d.name}>{d.name}{d.comment ? ` — ${d.comment}` : ""}</li>)}</ul>{!domains.length && <p className="muted">No domains returned.</p>}</section>
          <section className="card"><h2>Versions</h2><table><thead><tr><th>Version</th><th>State</th><th>Locked</th></tr></thead><tbody>{versions.map(v => <tr key={v.number}><td>{v.number}</td><td>{v.active ? "Active" : "Draft"}</td><td>{v.locked ? "Yes" : "No"}</td></tr>)}</tbody></table></section>
        </div>}
        <section className="card"><h2>Purge URL cache</h2><p className="muted">Purges one exact HTTPS URL. This is a write operation and requires an account role with write permissions.</p><form onSubmit={purge}><label>HTTPS URL<input type="url" required value={purgeUrl} onChange={e => setPurgeUrl(e.target.value)} placeholder="https://www.example.com/path" /></label><button className="btn" disabled={busy || !purgeUrl}>Purge URL</button></form></section>
      </>}
  </div>;
}
