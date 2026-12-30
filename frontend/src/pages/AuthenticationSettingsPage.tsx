import { FormEvent, useEffect, useState } from "react";
import { api } from "../api";

type AuthSettings = {
  session_timeout_minutes: number;
  source: "tenant" | "deployment";
  options: number[];
  can_manage: boolean;
};

function formatMinutes(minutes: number) {
  if (minutes < 60) return `${minutes} minutes`;
  if (minutes % 60 === 0) {
    const hours = minutes / 60;
    return `${hours} ${hours === 1 ? "hour" : "hours"}`;
  }
  return `${Math.floor(minutes / 60)} hours ${minutes % 60} minutes`;
}

export default function AuthenticationSettingsPage() {
  const [settings, setSettings] = useState<AuthSettings | null>(null);
  const [selected, setSelected] = useState("");
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const [saving, setSaving] = useState(false);

  const load = () => api.authSettings().then((value: AuthSettings) => {
    setSettings(value);
    setSelected(String(value.session_timeout_minutes));
  }).catch((err: any) => setError(String(err.message || err)));

  useEffect(() => { load(); }, []);

  const save = async (event: FormEvent) => {
    event.preventDefault();
    if (!settings) return;
    setSaving(true);
    setError("");
    setMessage("");
    try {
      const value = await api.updateSessionTimeout(Number(selected)) as AuthSettings;
      setSettings(value);
      setSelected(String(value.session_timeout_minutes));
      setMessage("Session timeout saved. It applies to new sign-ins; current sessions keep their existing expiry.");
    } catch (err: any) {
      setError(String(err.message || err));
    } finally {
      setSaving(false);
    }
  };

  return <section className="settings-page">
    <h1>Authentication settings</h1>
    <p className="muted">Control how long newly issued sign-in sessions remain valid for this tenant.</p>
    {error && <div className="error" role="alert">{error}</div>}
    {message && <div className="success" role="status">{message}</div>}
    {!settings ? <p className="muted">Loading authentication settings…</p> : <div className="card settings-card">
      <h2>Session timeout</h2>
      <p className="muted">Current effective timeout: <strong>{formatMinutes(settings.session_timeout_minutes)}</strong> ({settings.source === "tenant" ? "tenant setting" : "deployment default"}).</p>
      {settings.can_manage ? <form onSubmit={save}>
        <label htmlFor="session-timeout">New session lifetime
          <select id="session-timeout" value={selected} onChange={event => setSelected(event.target.value)}>
            {settings.options.map(minutes => <option key={minutes} value={minutes}>{formatMinutes(minutes)}{minutes === settings.session_timeout_minutes && ![15, 30, 60, 120, 240, 480, 720, 1440].includes(minutes) ? " (current deployment default)" : ""}</option>)}
          </select>
        </label>
        <button className="btn" disabled={saving}>{saving ? "Saving…" : "Save session timeout"}</button>
      </form> : <p className="muted">Only a tenant owner or administrator can change this setting.</p>}
      <p className="settings-note">Supported choices range from 15 minutes to 24 hours. The deployment default is used until an owner or administrator sets a tenant-specific value.</p>
    </div>}
  </section>;
}
