import { useCallback, useState } from "react";
import { getAuthProvider, setToken } from "./api";
import LoginPage from "./pages/LoginPage";
import SamlCallback from "./pages/SamlCallback";
import ComputeDashboard from "./pages/ComputeDashboard";
import StorageDashboard from "./pages/StorageDashboard";
import NetworkingDashboard from "./pages/NetworkingDashboard";
import CloudAccountsPage from "./pages/CloudAccountsPage";
import TenantsPage from "./pages/TenantsPage";

export default function App() {
  const [authed, setAuthed] = useState(!!localStorage.getItem("mcm_token"));
  const [page, setPage] = useState("compute");
  const onAuthed = useCallback(() => setAuthed(true), []);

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
        <button className={page === "accounts" ? "active" : ""} onClick={() => setPage("accounts")}>Cloud Accounts</button>
        <button className={page === "tenants" ? "active" : ""} onClick={() => setPage("tenants")}>Tenants</button>
        <span className="muted" style={{ fontSize: 13, alignSelf: "center" }}>via {getAuthProvider()}</span>
        <button onClick={() => { setToken(""); localStorage.removeItem("mcm_token"); sessionStorage.removeItem("mcm_auth_provider"); setAuthed(false); }}>Log out</button>
      </nav></header>
    <main>{page === "compute" && <ComputeDashboard />}{page === "storage" && <StorageDashboard />}{page === "networking" && <NetworkingDashboard />}{page === "accounts" && <CloudAccountsPage />}{page === "tenants" && <TenantsPage />}</main>
  </div>);
}
