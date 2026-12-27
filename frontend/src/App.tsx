import { useState } from "react";
import { api, setToken } from "./api";
import ComputeDashboard from "./pages/ComputeDashboard";
import StorageDashboard from "./pages/StorageDashboard";
import NetworkingDashboard from "./pages/NetworkingDashboard";
import CloudAccountsPage from "./pages/CloudAccountsPage";
import TenantsPage from "./pages/TenantsPage";

export default function App() {
  const [authed, setAuthed] = useState(!!localStorage.getItem("mcm_token"));
  const [page, setPage] = useState("compute");
  const [email, setEmail] = useState(""); const [password, setPassword] = useState(""); const [name, setName] = useState("");
  const [err, setErr] = useState("");

  const auth = async (mode: "login" | "register") => {
    try {
      const r = mode === "login" ? await api.login(email, password) : await api.register(email, password, name);
      setToken(r.access_token); setAuthed(true);
    } catch (e: any) { setErr(String(e.message || e)); }
  };

  if (!authed) return (<main style={{maxWidth:440}}>
    <h1>Multi Cloud Manager</h1><p className="muted">AWS · Azure · GCP — one control plane, multi-tenant by design.</p>
    {err && <div className="error">{err}</div>}
    <form onSubmit={e => e.preventDefault()}>
      <label>Full name (register)<input value={name} onChange={e => setName(e.target.value)} /></label>
      <label>Email<input value={email} onChange={e => setEmail(e.target.value)} required /></label>
      <label>Password<input type="password" value={password} onChange={e => setPassword(e.target.value)} required /></label>
      <button className="btn" onClick={() => auth("login")}>Log in</button>
      <button className="ghost" onClick={() => auth("register")}>Create account + tenant</button>
    </form></main>);

  return (<div>
    <header><b>☁ Multi Cloud Manager</b>
      <nav>
        <button className={page === "compute" ? "active" : ""} onClick={() => setPage("compute")}>Compute Engine</button>
        <button className={page === "storage" ? "active" : ""} onClick={() => setPage("storage")}>Storage</button>
        <button className={page === "networking" ? "active" : ""} onClick={() => setPage("networking")}>Networking</button>
        <button className={page === "accounts" ? "active" : ""} onClick={() => setPage("accounts")}>Cloud Accounts</button>
        <button className={page === "tenants" ? "active" : ""} onClick={() => setPage("tenants")}>Tenants</button>
        <button onClick={() => { setToken(""); localStorage.removeItem("mcm_token"); setAuthed(false); }}>Log out</button>
      </nav></header>
    <main>{page === "compute" && <ComputeDashboard />}{page === "storage" && <StorageDashboard />}{page === "networking" && <NetworkingDashboard />}{page === "accounts" && <CloudAccountsPage />}{page === "tenants" && <TenantsPage />}</main>
  </div>);
}
