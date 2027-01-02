import { useEffect, useState } from "react";
import { api } from "../api";

type Repo = { id: number; full_name: string; private: boolean; description: string | null; default_branch: string; html_url: string; updated_at: string; open_issues_count: number };
type Item = { number?: number; id?: number; title?: string; name?: string; state?: string; status?: string; conclusion?: string | null; branch?: string; event?: string; user?: string; head?: string; base?: string; labels?: string[]; draft?: boolean; html_url: string; updated_at?: string; created_at?: string };

export default function GitHubControlPlane() {
  const [configured, setConfigured] = useState<boolean | null>(null);
  const [login, setLogin] = useState("");
  const [repos, setRepos] = useState<Repo[]>([]);
  const [selected, setSelected] = useState("");
  const [tab, setTab] = useState<"pulls" | "issues" | "actions">("pulls");
  const [items, setItems] = useState<Item[]>([]);
  const [message, setMessage] = useState("");
  const [busy, setBusy] = useState(false);
  const load = async () => {
    setBusy(true); setMessage("");
    try {
      const status = await api.githubStatus(); setConfigured(status.configured); setLogin(status.login || "");
      if (status.configured) { const data = await api.githubRepositories(); setRepos(data.repositories || []); if (!selected && data.repositories?.length) setSelected(data.repositories[0].full_name); }
    } catch (e: any) { setMessage(e.message || "Unable to load GitHub data."); }
    finally { setBusy(false); }
  };
  useEffect(() => { load(); }, []);
  useEffect(() => {
    if (!selected || !configured) return;
    setBusy(true); setMessage("");
    const parts = selected.split("/");
    const request = tab === "pulls" ? api.githubPulls(parts[0], parts[1]) : tab === "issues" ? api.githubIssues(parts[0], parts[1]) : api.githubWorkflowRuns(parts[0], parts[1]);
    request.then(data => setItems(data.pull_requests || data.issues || data.workflow_runs || [])).catch((e: any) => setMessage(e.message || "Unable to load repository data.")).finally(() => setBusy(false));
  }, [selected, tab, configured]);
  return <section>
    <h1>GitHub Management &amp; Control Plane</h1>
    <p className="muted">Centralized repository visibility, pull-request tracking, issue triage and GitHub Actions monitoring. This first increment is read-only.</p>
    {message && <div className="error">{message}</div>}
    {configured === false && <div className="card"><h2>Connect GitHub</h2><p>Configure a fine-grained GitHub personal access token as <code>GITHUB_TOKEN</code> in the backend environment. Grant read access to repository metadata, pull requests, issues and Actions. The token remains server-side and is never sent to the browser.</p></div>}
    {configured && <>
      <div className="cards">
        <div className="card"><h3>Connected account</h3><div className="big">{login}</div></div>
        <div className="card"><h3>Repositories loaded</h3><div className="big">{repos.length}</div></div>
        <div className="card"><h3>Open issues (GitHub count)</h3><div className="big">{repos.reduce((sum, repo) => sum + repo.open_issues_count, 0)}</div></div>
      </div>
      <div className="toolbar"><label>Repository<select value={selected} onChange={e => setSelected(e.target.value)}>{repos.map(repo => <option key={repo.id} value={repo.full_name}>{repo.full_name}</option>)}</select></label><button className="ghost" disabled={busy} onClick={load}>Refresh repositories</button></div>
      <div className="toolbar">{(["pulls", "issues", "actions"] as const).map(value => <button key={value} className={tab === value ? "btn" : "ghost"} onClick={() => setTab(value)}>{value === "pulls" ? "Pull requests" : value === "issues" ? "Issues" : "Actions runs"}</button>)}</div>
      {busy ? <p className="muted">Loading GitHub data…</p> : <table><thead><tr><th>{tab === "actions" ? "Workflow" : "Title"}</th><th>Status</th><th>{tab === "actions" ? "Branch / event" : "Author"}</th><th>Updated</th><th>GitHub</th></tr></thead><tbody>{items.map(item => <tr key={item.number || item.id}><td>{item.title || item.name} {item.draft ? "(draft)" : ""}{item.labels?.length ? <div className="muted">{item.labels.join(", ")}</div> : null}</td><td>{item.status ? item.status + (item.conclusion ? " · " + item.conclusion : "") : item.state}</td><td>{tab === "actions" ? item.branch + " · " + item.event : item.user}</td><td>{new Date(item.updated_at || item.created_at || "").toLocaleString()}</td><td><a href={item.html_url} target="_blank" rel="noreferrer">Open ↗</a></td></tr>)}</tbody></table>}
      {!busy && !items.length && <p className="muted">No matching {tab === "pulls" ? "pull requests" : tab === "issues" ? "issues" : "workflow runs"} found.</p>}
    </>}
    {configured === null && !message && <p className="muted">Checking GitHub connection…</p>}
    <div className="toolbar"><button className="ghost" disabled={busy} onClick={load}>Check connection</button></div>
  </section>;
}
