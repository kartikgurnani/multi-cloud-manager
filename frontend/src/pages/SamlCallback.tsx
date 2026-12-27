import { useEffect, useState } from "react";
import { setToken } from "../api";

/**
 * Landing route for the SAML ACS redirect: {FRONTEND_URL}/auth/callback#access_token=…
 * The token arrives in the URL fragment (never sent to a server), we store it
 * exactly like a password-login token, scrub the URL, and enter the app.
 */
export default function SamlCallback({ onAuthed }: { onAuthed: () => void }) {
  const [error, setError] = useState("");

  useEffect(() => {
    const params = new URLSearchParams(window.location.hash.replace(/^#/, ""));
    const token = params.get("access_token");
    const provider = params.get("provider");
    if (token) {
      sessionStorage.setItem("mcm_auth_provider", provider || "saml");
      setToken(token);
      window.history.replaceState({}, document.title, "/");
      onAuthed();
    } else {
      setError(decodeURIComponent(params.get("error") || "SAML sign-in did not return a session token."));
    }
  }, [onAuthed]);

  return (<main style={{ maxWidth: 440, margin: "10vh auto", textAlign: "center" }}>
    {error ? (<div>
      <h1>Sign-in failed</h1>
      <div className="error">{error}</div>
      <a className="btn" style={{ display: "inline-block", textDecoration: "none" }} href="/">Back to login</a>
    </div>) : (<div>
      <h1>Signing you in…</h1>
      <p className="muted">Completing SSO authentication.</p>
    </div>)}
  </main>);
}
