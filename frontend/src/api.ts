const BASE = (import.meta as any).env?.VITE_API_URL || "http://localhost:8000";
let token = localStorage.getItem("mcm_token") || "";
export const setToken = (t: string) => { token = t; localStorage.setItem("mcm_token", t); };
async function req(path: string, opts: RequestInit = {}) {
  const r = await fetch(`${BASE}/api${path}`, { ...opts, headers: { "Content-Type": "application/json", ...(token ? { Authorization: `Bearer ${token}` } : {}), ...(opts.headers || {}) } });
  if (!r.ok) throw new Error((await r.text()) || r.statusText);
  return r.json();
}
export const api = {
  register: (email: string, password: string, full_name = "") => req("/auth/register", { method: "POST", body: JSON.stringify({ email, password, full_name }) }),
  login: (email: string, password: string) => req("/auth/login", { method: "POST", body: JSON.stringify({ email, password }) }),
  instances: (provider = "", region = "") => req(`/compute/instances?${new URLSearchParams({ ...(provider ? { provider } : {}), ...(region ? { region } : {}) })}`),
  stats: () => req("/compute/stats"),
  action: (accountId: string, id: string, action: string, region = "") => req(`/compute/instances/${encodeURIComponent(id)}/${action}?account_id=${accountId}${region ? `&region=${region}` : ""}`, { method: "POST" }),
  accounts: () => req("/cloud-accounts"),
  createAccount: (body: any) => req("/cloud-accounts", { method: "POST", body: JSON.stringify(body) }),
  testAccount: (id: string) => req(`/cloud-accounts/${id}/test`, { method: "POST" }),
  tenants: () => req("/tenants"),
  createTenant: (name: string) => req("/tenants", { method: "POST", body: JSON.stringify({ name }) }),
  // Storage segment
  buckets: (provider = "", accountId = "") => req(`/storage/buckets?${new URLSearchParams({ ...(provider ? { provider } : {}), ...(accountId ? { account_id: accountId } : {}) })}`),
  storageStats: () => req("/storage/stats"),
  createBucket: (account_id: string, name: string, region = "") => req("/storage/buckets", { method: "POST", body: JSON.stringify({ account_id, name, region }) }),
  deleteBucket: (accountId: string, name: string) => req(`/storage/buckets/${encodeURIComponent(name)}?account_id=${accountId}`, { method: "DELETE" }),
  objects: (accountId: string, bucket: string, prefix = "") => req(`/storage/objects?${new URLSearchParams({ account_id: accountId, bucket, prefix })}`),
  uploadText: (account_id: string, bucket: string, key: string, content: string, content_type = "text/plain") => req("/storage/objects/text", { method: "POST", body: JSON.stringify({ account_id, bucket, key, content, content_type }) }),
  uploadFile: async (accountId: string, bucket: string, file: File, key?: string) => {
    const fd = new FormData(); fd.append("account_id", accountId); fd.append("bucket", bucket);
    if (key) fd.append("key", key); fd.append("file", file);
    const r = await fetch(`${BASE}/api/storage/objects/upload`, { method: "POST", headers: token ? { Authorization: `Bearer ${token}` } : {}, body: fd });
    if (!r.ok) throw new Error((await r.text()) || r.statusText);
    return r.json();
  },
  downloadUrl: (accountId: string, bucket: string, key: string) => `${BASE}/api/storage/objects/download?account_id=${accountId}&bucket=${encodeURIComponent(bucket)}&key=${encodeURIComponent(key)}`,
  downloadObject: async (accountId: string, bucket: string, key: string) => {
    const r = await fetch(`${BASE}/api/storage/objects/download?${new URLSearchParams({ account_id: accountId, bucket, key })}`, { headers: token ? { Authorization: `Bearer ${token}` } : {} });
    if (!r.ok) throw new Error((await r.text()) || r.statusText);
    const blob = await r.blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a"); a.href = url; a.download = key.split("/").pop() || "download";
    a.click(); URL.revokeObjectURL(url);
  },
  presignedUrl: (accountId: string, bucket: string, key: string) => req(`/storage/objects/url?${new URLSearchParams({ account_id: accountId, bucket, key })}`),
  deleteObject: (accountId: string, bucket: string, key: string) => req(`/storage/objects?${new URLSearchParams({ account_id: accountId, bucket, key })}`, { method: "DELETE" }),
};
