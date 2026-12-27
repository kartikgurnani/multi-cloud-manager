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
};
