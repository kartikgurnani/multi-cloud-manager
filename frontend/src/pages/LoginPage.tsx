import { useEffect, useState } from "react";
import { api, samlLoginUrl, setToken } from "../api";

interface SamlProvider { id: string; label: string; configured: boolean; }

const PROVIDER_STYLE: Record<string, { bg: string; mark: string }> = {
  google: { bg: "#ffffff", mark: "G" },
  entra: { bg: "#00adef", mark: "▦" },
  okta: { bg: "#007dc1", mark: "O" },
  cisco: { bg: "#049fd9", mark: "C" },
};

export default function LoginPage({ onAuthed }: { onAuthed: () => void }) {
  const [email, setEmail] = useState(""); const [password, setPassword] = useState(""); const [name, setName] = useState("");
  const [err, setErr] = useState("");
  const [providers, setProviders] = useState<SamlProvider[]>([]);

  useEffect(() => {
    api.samlProviders()
      .then((r: any) => setProviders((r.providers || []).filter((p: SamlProvider) => p.configured)))
      .catch(() => setProviders([]));
  }, []);

  const auth = async (mode: "login" | "register") => {
    try {
      const r = mode === "login" ? await api.login(email, password) : await api.register(email, password, name);
      sessionStorage.setItem("mcm_auth_provider", "password");
      setToken(r.access_token); onAuthed();
    } catch (e: any) { setErr(String(e.message || e)); }
  };

  return (<main style={{ maxWidth: 440, margin: "6vh auto" }}>
    <h1>Multi Cloud Manager</h1>
    <p className="muted">AWS · Azure · GCP — one control plane, multi-tenant by design. Sign in to manage your cloud infrastructure.</p>
    {err && <div className="error">{err}</div>}

    {providers.length > 0 && (<div style={{ marginBottom: 18 }}>
      <p className="muted" style={{ fontSize: 13, textTransform: "uppercase", letterSpacing: ".06em" }}>Continue with SSO</p>
      <div style={{ display: "grid", gap: 10 }}>
        {providers.map(p => {
          const s = PROVIDER_STYLE[p.id] || { bg: "#1d2f52", mark: p.label[0] };
          return (
            <a key={p.id} href={samlLoginUrl(p.id)}
              style={{ display: "flex", alignItems: "center", gap: 12, padding: "11px 14px", borderRadius: 10, background: "#121e36", border: "1px solid #2a3f63", color: "#e6edf7", textDecoration: "none", fontWeight: 600 }}>
              <span style={{ width: 26, height: 26, borderRadius: 6, background: s.bg, color: p.id === "google" ? "#4285f4" : "#fff", display: "inline-flex", alignItems: "center", justifyContent: "center", fontWeight: 800 }}>{s.mark}</span>
              {p.label}
            </a>
          );
        })}
      </div>
      <p className="muted" style={{ textAlign: "center", margin: "14px 0 4px" }}>— or continue with password —</p>
    </div>)}

    <form onSubmit={e => e.preventDefault()}>
      <label>Full name (register only)<input value={name} onChange={e => setName(e.target.value)} /></label>
      <label>Email<input type="email" value={email} onChange={e => setEmail(e.target.value)} required /></label>
      <label>Password<input type="password" value={password} onChange={e => setPassword(e.target.value)} required /></label>
      <button className="btn" onClick={() => auth("login")}>Log in</button>
      <button className="ghost" onClick={() => auth("register")}>Create account + tenant</button>
    </form>
    <p className="muted" style={{ fontSize: 13, marginTop: 16 }}>
      All actions (Compute, Storage, Networking) are protected by your session. SSO users are provisioned automatically on first sign-in.
    </p>
  </main>);
}
