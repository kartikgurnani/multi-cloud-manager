import { useEffect, useState } from "react";
import { api } from "../api";
import type { CaseCategory, CaseSeverity, CaseStatus, SupportCase, SupportCaseStats } from "../types";

const SEVERITIES: CaseSeverity[] = ["low", "normal", "high", "urgent", "critical"];
const STATUSES: CaseStatus[] = ["open", "in_progress", "pending_customer", "resolved", "closed"];
const CATEGORIES: CaseCategory[] = ["technical", "billing", "security", "quota", "account"];

export default function SupportCasesPage() {
  const [cases, setCases] = useState<SupportCase[]>([]);
  const [stats, setStats] = useState<SupportCaseStats | null>(null);
  const [selected, setSelected] = useState<SupportCase | null>(null);
  const [statusFilter, setStatusFilter] = useState("");
  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [provider, setProvider] = useState("platform");
  const [severity, setSeverity] = useState<CaseSeverity>("normal");
  const [category, setCategory] = useState<CaseCategory>("technical");
  const [externalCaseId, setExternalCaseId] = useState("");
  const [commentBody, setCommentBody] = useState("");
  const [msg, setMsg] = useState("");

  const load = async () => {
    try {
      const params: Record<string, string> = {};
      if (statusFilter) params.status = statusFilter;
      const [list, summary] = await Promise.all([api.supportCases(params), api.supportCaseStats()]);
      setCases(list);
      setStats(summary);
    } catch (e: any) {
      setMsg(String(e.message || e));
    }
  };

  useEffect(() => { load(); }, [statusFilter]);

  const openDetail = async (id: string) => {
    try {
      setSelected(await api.supportCaseDetail(id));
    } catch (e: any) {
      setMsg(String(e.message || e));
    }
  };

  const create = async (e: any) => {
    e.preventDefault();
    try {
      await api.createSupportCase({
        title,
        description,
        provider,
        severity,
        category,
        external_case_id: externalCaseId || null,
      });
      setTitle("");
      setDescription("");
      setExternalCaseId("");
      setMsg("Support case created.");
      await load();
    } catch (err: any) {
      setMsg(String(err.message || err));
    }
  };

  const changeStatus = async (id: string, nextStatus: CaseStatus) => {
    try {
      await api.updateSupportCase(id, { status: nextStatus });
      setMsg(`Case status updated to ${nextStatus}.`);
      await load();
      if (selected?.id === id) await openDetail(id);
    } catch (err: any) {
      setMsg(String(err.message || err));
    }
  };

  const postComment = async (e: any) => {
    e.preventDefault();
    if (!selected || !commentBody.trim()) return;
    try {
      await api.addSupportCaseComment(selected.id, commentBody);
      setCommentBody("");
      await openDetail(selected.id);
    } catch (err: any) {
      setMsg(String(err.message || err));
    }
  };

  return (
    <div>
      <h1>Support &amp; Case Management</h1>
      <p className="muted">Track tenant-isolated support cases, upstream cloud ticket references, status transitions, and comment threads.</p>
      {msg && <div className="error">{msg}</div>}
      {stats && (
        <div style={{ display: "flex", gap: 16, marginBottom: 16, flexWrap: "wrap" }}>
          <div><b>Total:</b> {stats.total}</div>
          <div><b>Open:</b> {stats.open}</div>
          <div><b>In Progress:</b> {stats.in_progress}</div>
          <div><b>Pending Customer:</b> {stats.pending_customer}</div>
          <div><b>Resolved:</b> {stats.resolved}</div>
          <div><b>Closed:</b> {stats.closed}</div>
        </div>
      )}
      <label style={{ display: "inline-block", marginBottom: 12 }}>
        Filter by status{" "}
        <select value={statusFilter} onChange={e => setStatusFilter(e.target.value)}>
          <option value="">All</option>
          {STATUSES.map(s => <option key={s} value={s}>{s}</option>)}
        </select>
      </label>
      <table>
        <thead>
          <tr><th>Title</th><th>Provider</th><th>Severity</th><th>Category</th><th>Status</th><th>External ID</th><th></th></tr>
        </thead>
        <tbody>
          {cases.map(c => (
            <tr key={c.id}>
              <td>{c.title}</td>
              <td>{c.provider}</td>
              <td>{c.severity}</td>
              <td>{c.category}</td>
              <td>
                <select value={c.status} onChange={e => changeStatus(c.id, e.target.value as CaseStatus)}>
                  {STATUSES.map(s => <option key={s} value={s}>{s}</option>)}
                </select>
              </td>
              <td>{c.external_case_id || "—"}</td>
              <td><button className="ghost" onClick={() => openDetail(c.id)}>View</button></td>
            </tr>
          ))}
        </tbody>
      </table>

      {selected && (
        <div style={{ marginTop: 24, padding: 16, border: "1px solid #ddd", borderRadius: 8 }}>
          <h2>{selected.title}</h2>
          <p>{selected.description}</p>
          <p className="muted">Status: {selected.status} · Severity: {selected.severity} · Category: {selected.category}</p>
          <h3>Comments</h3>
          {(selected.comments || []).length === 0 && <p className="muted">No comments yet.</p>}
          {(selected.comments || []).map(cm => (
            <div key={cm.id} style={{ padding: "8px 0", borderBottom: "1px solid #eee" }}>
              <b>{cm.author_email}</b>: {cm.body}
            </div>
          ))}
          <form onSubmit={postComment} style={{ marginTop: 12 }}>
            <textarea rows={3} value={commentBody} onChange={e => setCommentBody(e.target.value)} placeholder="Add a comment or update..." required />
            <button className="btn">Post comment</button>
          </form>
        </div>
      )}

      <h2 style={{ marginTop: 24 }}>Open new support case</h2>
      <form onSubmit={create}>
        <label>Title<input value={title} onChange={e => setTitle(e.target.value)} required placeholder="e.g. Quota increase for GPU instances" /></label>
        <label>Description<textarea rows={4} value={description} onChange={e => setDescription(e.target.value)} required /></label>
        <label>Provider<input value={provider} onChange={e => setProvider(e.target.value)} placeholder="platform, aws, gcp, azure, baidu..." /></label>
        <label>Severity<select value={severity} onChange={e => setSeverity(e.target.value as CaseSeverity)}>{SEVERITIES.map(s => <option key={s} value={s}>{s}</option>)}</select></label>
        <label>Category<select value={category} onChange={e => setCategory(e.target.value as CaseCategory)}>{CATEGORIES.map(c => <option key={c} value={c}>{c}</option>)}</select></label>
        <label>External provider case ID (optional)<input value={externalCaseId} onChange={e => setExternalCaseId(e.target.value)} placeholder="e.g. AWS-123456" /></label>
        <button className="btn">Create case</button>
      </form>
    </div>
  );
}
