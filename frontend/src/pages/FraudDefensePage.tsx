import { useEffect, useState } from "react";
import { api } from "../api";
import type { CloudAccount } from "../types";

interface FraudKey {
  name: string;
  key_id: string;
  display_name: string;
  platform: string;
  create_time: string;
}

interface AssessmentResult {
  name: string;
  valid: boolean;
  invalid_reason: string;
  action: string;
  score: number;
  reasons: string[];
}

export default function FraudDefensePage() {
  const [accounts, setAccounts] = useState<CloudAccount[]>([]);
  const [accountId, setAccountId] = useState("");
  const [keys, setKeys] = useState<FraudKey[]>([]);
  const [siteKey, setSiteKey] = useState("");
  const [token, setToken] = useState("");
  const [expectedAction, setExpectedAction] = useState("login");
  const [assessment, setAssessment] = useState<AssessmentResult | null>(null);
  const [msg, setMsg] = useState("");

  useEffect(() => {
    api.accounts()
      .then((list: CloudAccount[]) => {
        const gcpAccounts = list.filter(a => a.provider === "gcp");
        setAccounts(gcpAccounts);
        if (gcpAccounts.length > 0) setAccountId(gcpAccounts[0].id);
      })
      .catch((e: any) => setMsg(String(e.message || e)));
  }, []);

  const loadKeys = async () => {
    if (!accountId) return;
    try {
      const list = await api.fraudDefenseKeys(accountId);
      setKeys(list);
      if (list.length > 0 && !siteKey) setSiteKey(list[0].key_id);
      setMsg("");
    } catch (e: any) {
      setMsg(String(e.message || e));
    }
  };

  useEffect(() => { loadKeys(); }, [accountId]);

  const runAssessment = async (e: any) => {
    e.preventDefault();
    try {
      const res = await api.createFraudAssessment({
        account_id: accountId,
        site_key: siteKey,
        token,
        expected_action: expectedAction,
      });
      setAssessment(res);
      setMsg("Assessment completed.");
    } catch (err: any) {
      setMsg(String(err.message || err));
    }
  };

  const annotate = async (annotation: "LEGITIMATE" | "FRAUDULENT") => {
    if (!assessment?.name) return;
    try {
      await api.annotateFraudAssessment({
        account_id: accountId,
        assessment_name: assessment.name,
        annotation,
      });
      setMsg(`Assessment annotated as ${annotation}.`);
    } catch (err: any) {
      setMsg(String(err.message || err));
    }
  };

  return (
    <div>
      <h1>GCP Fraud Defense</h1>
      <p className="muted">Manage Google Cloud Fraud Defense (reCAPTCHA Enterprise) site keys, risk assessments, and feedback annotations using your tenant-scoped GCP accounts.</p>
      {msg && <div className="error">{msg}</div>}
      {accounts.length === 0 ? (
        <p className="muted">No Google Cloud accounts connected yet. Add a GCP account under Cloud Accounts to get started.</p>
      ) : (
        <>
          <label>
            GCP Account
            <select value={accountId} onChange={e => setAccountId(e.target.value)}>
              {accounts.map(a => <option key={a.id} value={a.id}>{a.name} ({a.default_region || "global"})</option>)}
            </select>
          </label>
          <h2>Site Keys</h2>
          <table>
            <thead><tr><th>Display Name</th><th>Key ID</th><th>Platform</th><th>Created</th></tr></thead>
            <tbody>
              {keys.map(k => (
                <tr key={k.name}><td>{k.display_name}</td><td>{k.key_id}</td><td>{k.platform}</td><td>{k.create_time || "—"}</td></tr>
              ))}
            </tbody>
          </table>

          <h2 style={{ marginTop: 24 }}>Run Risk Assessment</h2>
          <form onSubmit={runAssessment}>
            <label>Site Key<input value={siteKey} onChange={e => setSiteKey(e.target.value)} required placeholder="6L..." /></label>
            <label>Expected Action<input value={expectedAction} onChange={e => setExpectedAction(e.target.value)} required /></label>
            <label>Client Token<textarea rows={3} value={token} onChange={e => setToken(e.target.value)} required /></label>
            <button className="btn">Assess token</button>
          </form>

          {assessment && (
            <div style={{ marginTop: 16, padding: 16, border: "1px solid #ddd", borderRadius: 8 }}>
              <p><b>Valid:</b> {assessment.valid ? "Yes" : `No (${assessment.invalid_reason})`}</p>
              <p><b>Action:</b> {assessment.action || "—"}</p>
              <p><b>Risk Score:</b> {assessment.score.toFixed(2)}</p>
              <p><b>Reasons:</b> {assessment.reasons.join(", ") || "None"}</p>
              <div style={{ display: "flex", gap: 8 }}>
                <button className="ghost" onClick={() => annotate("LEGITIMATE")}>Mark Legitimate</button>
                <button className="ghost" onClick={() => annotate("FRAUDULENT")}>Mark Fraudulent</button>
              </div>
            </div>
          )}
        </>
      )}
    </div>
  );
}
