import { useEffect, useState } from "react";
import { api } from "../api";
import type { Bucket, CloudAccount, StorageObject, StorageStats } from "../types";

const fmtSize = (n: number) => n < 1024 ? `${n} B` : n < 1048576 ? `${(n / 1024).toFixed(1)} KB` : `${(n / 1048576).toFixed(1)} MB`;

export default function StorageDashboard() {
  const [buckets, setBuckets] = useState<Bucket[]>([]);
  const [errors, setErrors] = useState<any[]>([]);
  const [stats, setStats] = useState<StorageStats | null>(null);
  const [accounts, setAccounts] = useState<CloudAccount[]>([]);
  const [provider, setProvider] = useState("");
  const [selected, setSelected] = useState<Bucket | null>(null);
  const [objects, setObjects] = useState<StorageObject[]>([]);
  const [prefix, setPrefix] = useState("");
  const [loading, setLoading] = useState(true);
  const [msg, setMsg] = useState("");
  // create bucket form
  const [newName, setNewName] = useState(""); const [newAccount, setNewAccount] = useState(""); const [newRegion, setNewRegion] = useState("");
  // upload text form
  const [upKey, setUpKey] = useState(""); const [upContent, setUpContent] = useState("");

  const loadBuckets = async () => {
    setLoading(true);
    try {
      const [a, b, accts] = await Promise.all([api.buckets(provider), api.storageStats(), api.accounts()]);
      setBuckets(a.buckets); setErrors(a.errors || []); setStats(b); setAccounts(accts);
      if (!newAccount && accts.length) setNewAccount(accts[0].id);
    } catch (e: any) { setMsg(String(e.message || e)); } finally { setLoading(false); }
  };
  useEffect(() => { loadBuckets(); }, [provider]);

  const loadObjects = async (b: Bucket, pfx = prefix) => {
    try {
      const r = await api.objects(b.account_id, b.name, pfx);
      setObjects(r.objects); setSelected(b);
    } catch (e: any) { setMsg(String(e.message || e)); }
  };

  const createBucket = async (e: any) => {
    e.preventDefault();
    try { await api.createBucket(newAccount, newName, newRegion); setMsg(`Bucket ${newName} created`); setNewName(""); loadBuckets(); }
    catch (err: any) { setMsg(String(err.message || err)); }
  };

  const delBucket = async (b: Bucket) => {
    if (!confirm(`Delete bucket ${b.name}? It must be empty.`)) return;
    try { await api.deleteBucket(b.account_id, b.name); setMsg(`Bucket ${b.name} deleted`); if (selected?.name === b.name) { setSelected(null); setObjects([]); } loadBuckets(); }
    catch (err: any) { setMsg(String(err.message || err)); }
  };

  const uploadText = async (e: any) => {
    e.preventDefault(); if (!selected) return;
    try { await api.uploadText(selected.account_id, selected.name, upKey, upContent); setMsg(`Uploaded ${upKey}`); setUpKey(""); setUpContent(""); loadObjects(selected); }
    catch (err: any) { setMsg(String(err.message || err)); }
  };

  const uploadFile = async (file: File) => {
    if (!selected) return;
    try { await api.uploadFile(selected.account_id, selected.name, file); setMsg(`Uploaded ${file.name}`); loadObjects(selected); }
    catch (err: any) { setMsg(String(err.message || err)); }
  };

  const delObject = async (o: StorageObject) => {
    if (!selected || !confirm(`Delete ${o.key}?`)) return;
    try { await api.deleteObject(o.account_id, o.bucket, o.key); loadObjects(selected); }
    catch (err: any) { setMsg(String(err.message || err)); }
  };

  const copyUrl = async (o: StorageObject) => {
    try {
      const r = await api.presignedUrl(o.account_id, o.bucket, o.key);
      await navigator.clipboard.writeText(r.url);
      setMsg(`Presigned URL copied (expires in ${r.expires_seconds}s)`);
    } catch (err: any) { setMsg(String(err.message || err)); }
  };

  const download = async (o: StorageObject) => {
    try { await api.downloadObject(o.account_id, o.bucket, o.key); }
    catch (err: any) { setMsg(String(err.message || err)); }
  };

  return (<div>
    <h1>Storage</h1>
    <p className="muted">S3 buckets · Azure Blob containers · Google Cloud Storage buckets — one unified view for your tenant.</p>
    {msg && <div className="error">{msg}</div>}
    {errors.map((e, k) => <div className="error" key={k}>Account {e.account_id} ({e.provider}): {e.error}</div>)}
    <div className="cards">
      <div className="card"><h3>Total buckets</h3><div className="big">{stats?.total_buckets ?? "—"}</div></div>
      <div className="card"><h3>AWS S3</h3><div className="big">{stats?.by_provider?.aws ?? 0}</div></div>
      <div className="card"><h3>Azure Blob</h3><div className="big">{stats?.by_provider?.azure ?? 0}</div></div>
      <div className="card"><h3>GCP Storage</h3><div className="big">{stats?.by_provider?.gcp ?? 0}</div></div>
    </div>

    <div className="toolbar">
      <select value={provider} onChange={e => setProvider(e.target.value)}>
        <option value="">All providers</option><option value="aws">AWS S3</option><option value="azure">Azure Blob</option><option value="gcp">Google Cloud Storage</option>
      </select>
      <button className="btn" onClick={loadBuckets}>Refresh</button>
    </div>

    <h2>Buckets & containers</h2>
    {loading ? <p>Loading buckets…</p> : buckets.length === 0 ? (
      <p className="muted">No buckets found. Add a cloud account under “Cloud Accounts”, then refresh.</p>
    ) : (
      <table><thead><tr><th>Bucket</th><th>Provider</th><th>Region</th><th>Storage class</th><th>Created</th><th>Actions</th></tr></thead>
      <tbody>{buckets.map(b => (
        <tr key={b.provider + b.id} style={selected?.name === b.name ? { outline: "2px solid #2563eb" } : undefined}>
          <td><b>{b.name}</b></td>
          <td className={`p-${b.provider}`}>{b.provider.toUpperCase()}</td>
          <td>{b.region || "—"}</td><td>{b.storage_class || "—"}</td><td>{b.created_at || "—"}</td>
          <td>
            <button className="ghost" onClick={() => loadObjects(b)}>Browse</button>
            <button className="danger" onClick={() => delBucket(b)}>Delete</button>
          </td>
        </tr>))}</tbody></table>
    )}

    <h2>Create bucket</h2>
    <form onSubmit={createBucket} style={{ gridTemplateColumns: "1fr 1fr 1fr auto", alignItems: "end", maxWidth: "none" }}>
      <label>Cloud account<select value={newAccount} onChange={e => setNewAccount(e.target.value)}>
        {accounts.map(a => <option key={a.id} value={a.id}>{a.name} ({a.provider})</option>)}
      </select></label>
      <label>Bucket name<input value={newName} onChange={e => setNewName(e.target.value)} required placeholder="my-assets" /></label>
      <label>Region (optional)<input value={newRegion} onChange={e => setNewRegion(e.target.value)} placeholder="us-east-1 / EU" /></label>
      <button className="btn">Create</button>
    </form>

    {selected && (<div>
      <h2>Objects in {selected.name}</h2>
      <div className="toolbar">
        <input placeholder="Prefix filter…" value={prefix} onChange={e => setPrefix(e.target.value)} />
        <button className="btn" onClick={() => loadObjects(selected)}>List</button>
        <label className="ghost" style={{ cursor: "pointer" }}>Upload file
          <input type="file" style={{ display: "none" }} onChange={e => { if (e.target.files?.[0]) uploadFile(e.target.files[0]); }} />
        </label>
      </div>
      {objects.length === 0 ? <p className="muted">No objects. Upload a file or use the text upload below.</p> : (
        <table><thead><tr><th>Key</th><th>Size</th><th>Type</th><th>Last modified</th><th>Actions</th></tr></thead>
        <tbody>{objects.map(o => (
          <tr key={o.key}><td>{o.key}</td><td>{fmtSize(o.size_bytes)}</td><td>{o.content_type || "—"}</td><td>{o.last_modified || "—"}</td>
          <td>
            <button className="ghost" onClick={() => download(o)}>Download</button>
            <button className="ghost" onClick={() => copyUrl(o)}>Copy URL</button>
            <button className="danger" onClick={() => delObject(o)}>Delete</button>
          </td></tr>))}</tbody></table>
      )}
      <h3>Upload text / JSON</h3>
      <form onSubmit={uploadText}>
        <label>Object key<input value={upKey} onChange={e => setUpKey(e.target.value)} required placeholder="hello.txt" /></label>
        <label>Content<textarea rows={4} value={upContent} onChange={e => setUpContent(e.target.value)} required /></label>
        <button className="btn">Upload text</button>
      </form>
    </div>)}
  </div>);
}
