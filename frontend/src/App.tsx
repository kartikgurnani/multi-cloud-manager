import { useCallback, useEffect, useState } from "react";
import { getAuthProvider, setToken } from "./api";
import LoginPage from "./pages/LoginPage";
import SamlCallback from "./pages/SamlCallback";
import ComputeDashboard from "./pages/ComputeDashboard";
import StorageDashboard from "./pages/StorageDashboard";
import NetworkingDashboard from "./pages/NetworkingDashboard";
import CloudAccountsPage from "./pages/CloudAccountsPage";
import TenantsPage from "./pages/TenantsPage";
import AuthenticationSettingsPage from "./pages/AuthenticationSettingsPage";
import CloudflareEdgeDashboard from "./pages/CloudflareEdgeDashboard";
import GitHubControlPlane from "./pages/GitHubControlPlane";
import CdnManager from "./pages/CdnManager";
import FraudDefensePage from "./pages/FraudDefensePage";

export default function App() {
  const [authed, setAuthed] = useState(!!localStorage.getItem("mcm_token"));
  const [page, setPage] = useState("compute");
  const onAuthed = useCallback(() => setAuthed(true), []);
  const logout = useCallback(() => {
    setToken("");
    sessionStorage.removeItem("mcm_auth_provider");
    setAuthed(false);
  }, []);

  useEffect(() => {
    if (!authed) return;
    const token = localStorage.getItem("mcm_token") || "";
    try {
      const payload = JSON.parse(atob(token.split(".")[1].replace(/-/g, "+").replace(/_/g, "/")));
      const expiresAt = Number(payload.exp) * 1000;
      if (!Number.isFinite(expiresAt)) throw new Error("Token expiry is missing");
      let timer = 0;
      const checkExpiry = () => {
        const remaining = expiresAt - Date.now();
        if (remaining <= 0) logout();
        else timer = window.setTimeout(checkExpiry, Math.min(remaining, 2_147_000_000));
      };
      checkExpiry();
      return () => window.clearTimeout(timer);
    } catch {
      logout();
    }
  }, [authed, logout]);

  // SAML ACS redirects here with the JWT in the URL fragment.
  if (window.location.pathname === "/auth/callback") {
    return <SamlCallback onAuthed={onAuthed} />;
  }

  // Every action in the app sits behind this login gate (password or SAML SSO).
  if (!authed) return <LoginPage onAuthed={onAuthed} />;

  return (<div>
    <header><b>☁ Multi Cloud Manager</b>
      <nav>
        <button className={page === "compute" ? "active" : ""} onClick={() => setPage("compute")}>Compute Engine</button>
        <button className={page === "storage" ? "active" : ""} onClick={() => setPage("storage")}>Storage</button>
        <button className={page === "networking" ? "active" : ""} onClick={() => setPage("networking")}>Networking</button>
        <button className={page === "edge" ? "active" : ""} onClick={() => setPage("edge")}>Cloudflare Edge</button>
        <button className={page === "github" ? "active" : ""} onClick={() => setPage("github")}>GitHub Control Plane</button>
        <button className={page === "cdn" ? "active" : ""} onClick={() => setPage("cdn")}>CDN Manager</button>
        <button className={page === "fraud-defense" ? "active" : ""} onClick={() => setPage("fraud-defense")}>Fraud Defense</button>
        <button className={page === "accounts" ? "active" : ""} onClick={() => setPage("accounts")}>Cloud Accounts</button>
        <button className={page === "tenants" ? "active" : ""} onClick={() => setPage("tenants")}>Tenants</button>
        <button className={page === "auth-settings" ? "active" : ""} onClick={() => setPage("auth-settings")}>Authentication</button>
        <span className="muted" style={{ fontSize: 13, alignSelf: "center" }}>via {getAuthProvider()}</span>
        <button onClick={logout}>Log out</button>
      </nav></header>
    <main>{page === "compute" && <ComputeDashboard />}{page === "storage" && <StorageDashboard />}{page === "networking" && <NetworkingDashboard />}{page === "edge" && <CloudflareEdgeDashboard />}{page === "github" && <GitHubControlPlane />}{page === "cdn" && <CdnManager />}{page === "fraud-defense" && <FraudDefensePage />}{page === "accounts" && <CloudAccountsPage />}{page === "tenants" && <TenantsPage />}{page === "auth-settings" && <AuthenticationSettingsPage />}</main>
  </div>);
}
