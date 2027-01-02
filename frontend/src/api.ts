const BASE = (import.meta as any).env?.VITE_API_URL || "http://localhost:8000";
let token = localStorage.getItem("mcm_token") || "";
export const setToken = (t: string) => {
  token = t;
  if (t) localStorage.setItem("mcm_token", t);
  else localStorage.removeItem("mcm_token");
};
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
  edgeZones: (accountId: string) => req(`/edge/zones?${new URLSearchParams({ account_id: accountId })}`),
  edgeDnsRecords: (accountId: string, zoneId: string) => req(`/edge/dns-records?${new URLSearchParams({ account_id: accountId, zone_id: zoneId })}`),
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
  // Networking segment (incl. Shared VPC)
  networks: (provider = "", region = "") => req(`/networking/networks?${new URLSearchParams({ ...(provider ? { provider } : {}), ...(region ? { region } : {}) })}`),
  networkingStats: () => req("/networking/stats"),
  createNetwork: (account_id: string, name: string, cidr = "", region = "") => req("/networking/networks", { method: "POST", body: JSON.stringify({ account_id, name, cidr, region }) }),
  deleteNetwork: (accountId: string, id: string) => req(`/networking/networks/${encodeURIComponent(id)}?account_id=${accountId}`, { method: "DELETE" }),
  subnets: (accountId: string, networkId: string) => req(`/networking/subnets?${new URLSearchParams({ account_id: accountId, network_id: networkId })}`),
  createSubnet: (body: any) => req("/networking/subnets", { method: "POST", body: JSON.stringify(body) }),
  deleteSubnet: (accountId: string, id: string) => req(`/networking/subnets/${encodeURIComponent(id)}?account_id=${accountId}`, { method: "DELETE" }),
  routes: (accountId: string, networkId: string) => req(`/networking/routes?${new URLSearchParams({ account_id: accountId, network_id: networkId })}`),
  createRoute: (body: any) => req("/networking/routes", { method: "POST", body: JSON.stringify(body) }),
  firewallRules: (accountId: string, networkId: string) => req(`/networking/firewall-rules?${new URLSearchParams({ account_id: accountId, network_id: networkId })}`),
  createFirewallRule: (body: any) => req("/networking/firewall-rules", { method: "POST", body: JSON.stringify(body) }),
  deleteFirewallRule: (accountId: string, id: string) => req(`/networking/firewall-rules/${encodeURIComponent(id)}?account_id=${accountId}`, { method: "DELETE" }),
  sharedVpcStatus: (accountId: string, networkId: string) => req(`/networking/shared-vpc?${new URLSearchParams({ account_id: accountId, network_id: networkId })}`),
  attachSharedVpc: (account_id: string, network_id: string, service_id: string) => req("/networking/shared-vpc/attach", { method: "POST", body: JSON.stringify({ account_id, network_id, service_id }) }),
  detachSharedVpc: (account_id: string, network_id: string, service_id: string) => req("/networking/shared-vpc/detach", { method: "POST", body: JSON.stringify({ account_id, network_id, service_id }) }),
  // SAML SSO (Google, Microsoft Entra ID, Okta, Cisco)
  samlProviders: () => req("/auth/saml/providers"),
  authSettings: () => req("/auth/settings"),
  updateSessionTimeout: (session_timeout_minutes: number) => req("/auth/settings/session-timeout", { method: "PUT", body: JSON.stringify({ session_timeout_minutes }) }),
  cdnStatus: () => req("/cdn/status"),
  cdnServices: () => req("/cdn/services"),
  cdnDomains: (serviceId: string) => req(`/cdn/services/${encodeURIComponent(serviceId)}/domains`),
  cdnVersions: (serviceId: string) => req(`/cdn/services/${encodeURIComponent(serviceId)}/versions`),
  cdnPurge: (url: string) => req("/cdn/purge", { method: "POST", body: JSON.stringify({ url }) }),
  githubStatus: () => req("/github/status"),
  githubRepositories: () => req("/github/repositories"),
  githubPulls: (owner: string, repo: string) => req(`/github/repositories/${encodeURIComponent(owner)}/${encodeURIComponent(repo)}/pulls`),
  githubIssues: (owner: string, repo: string) => req(`/github/repositories/${encodeURIComponent(owner)}/${encodeURIComponent(repo)}/issues`),
  githubWorkflowRuns: (owner: string, repo: string) => req(`/github/repositories/${encodeURIComponent(owner)}/${encodeURIComponent(repo)}/workflow-runs`),
  // Support & Case Management
  supportCaseStats: () => req("/support/cases/stats"),
  supportCases: (params: Record<string, string> = {}) => {
    const qs = new URLSearchParams(params).toString();
    return req(`/support/cases${qs ? `?${qs}` : ""}`);
  },
  supportCaseDetail: (id: string) => req(`/support/cases/${encodeURIComponent(id)}`),
  createSupportCase: (body: any) => req("/support/cases", { method: "POST", body: JSON.stringify(body) }),
  updateSupportCase: (id: string, body: any) => req(`/support/cases/${encodeURIComponent(id)}`, { method: "PATCH", body: JSON.stringify(body) }),
  deleteSupportCase: (id: string) => req(`/support/cases/${encodeURIComponent(id)}`, { method: "DELETE" }),
  addSupportCaseComment: (id: string, body: string, is_internal = false) =>
    req(`/support/cases/${encodeURIComponent(id)}/comments`, { method: "POST", body: JSON.stringify({ body, is_internal }) }),
};

export const samlLoginUrl = (provider: string) => `${BASE}/api/auth/saml/${provider}/login`;
export const getAuthProvider = () => sessionStorage.getItem("mcm_auth_provider") || "password";
