# SAML SSO (Google · Microsoft Entra ID · Okta · Cisco)

The login page supports **email/password** plus **SAML 2.0 single sign-on** via four preset identity providers. SAML sign-in issues the same internal JWT as password login, so every Compute/Storage/Networking action is protected identically regardless of how the user authenticated.

> **Slide deck:** [saml-sso-pr4-slides.pptx](presentations/saml-sso-pr4-slides.pptx) — an 8-slide summary of this feature and its implementation in PR #4 (problem, delivered scope, sign-in flow, IdP setup table, security design, verification, enablement steps).
>
> **Release materials:** [release notes](releases/saml-sso-release-notes.md) · [customer announcement](releases/saml-sso-announcement.md) · [customer email draft](releases/saml-sso-release-announcement.md).

## How it works

```
Browser ──► GET  /api/auth/saml/{provider}/login        (302 → IdP)
IdP     ──► POST /api/auth/saml/{provider}/acs          (assertion)
Backend ──► JIT-provision/match user ──► mint app JWT
        └─► 302 → {FRONTEND_URL}/auth/callback#access_token=…   (fragment, never sent to a server)
Frontend ─► stores token, lands on the dashboard
```

- **JIT provisioning:** if the assertion email matches an existing user, that user signs in. Otherwise a new user is created — in `SAML_DEFAULT_TENANT_ID` as `member` when that env var is set, else in a new personal tenant as `owner` (same behaviour as password registration). SSO-only users get an unusable random password hash.
- **Unconfigured providers** simply don't render a button: `GET /api/auth/saml/providers` reports `configured: true/false` per IdP, and hitting an unconfigured `/login` returns `503`.

## Configure an IdP

1. Set the SP base URL env vars (below) and restart the backend.
2. Download the SP metadata: `GET /api/auth/saml/{provider}/metadata` — or copy these values into your IdP app manually:
   - **Entity ID:** `multi-cloud-manager` (override with `SAML_SP_ENTITY_ID`)
   - **ACS URL:** `https://<your-backend>/api/auth/saml/{provider}/acs`
3. In your IdP, create a SAML app, set the above, map attributes `email` and `name` (several common aliases are accepted), and copy the IdP **entity ID**, **SSO URL**, and **X.509 signing certificate** into the env vars below.
4. Restart the backend — the provider button appears on the login page automatically.

### Per-provider notes

| Provider | Env prefix | Where to find the values |
|---|---|---|
| Google Workspace | `GOOGLE_SAML_*` | Admin console → Apps → Web apps → SAML app → IdP metadata (entity ID `https://accounts.google.com`) |
| Microsoft Entra ID | `ENTRA_*` ( `AZURE_AD_*` also accepted) | Portal → Enterprise applications → SSO → SAML: *Identifier (Entity ID)*, *Sign on URL*, *Certificate (Base64)*. Setting `ENTRA_TENANT_ID` alone fills entity ID + SSO URL defaults |
| Okta | `OKTA_*` | Okta Admin → Applications → SAML app: *IdP Issuer URL*, *IdP SSO URL*, signing certificate |
| Cisco Duo Access Gateway | `CISCO_*` | Duo Admin → Applications → SAML app (or Secure Access): entity ID, SSO URL, certificate |

### Environment variables

| Variable | Purpose |
|---|---|
| `SAML_SP_BASE_URL` | Public base URL of the backend used to build ACS URLs (default `http://localhost:8000`) |
| `SAML_SP_ENTITY_ID` | SP entity ID (default `multi-cloud-manager`) |
| `SAML_SP_PRIVATE_KEY` / `SAML_SP_CERTIFICATE` | Optional SP signing key/cert (PEM contents or file paths) — enables signed AuthnRequests/metadata |
| `SAML_NAME_ID_FORMAT` | NameID format (default `…:emailAddress`) |
| `SAML_WANT_ASSERTIONS_SIGNED` | Require signed assertions (default `true`) |
| `SAML_DEFAULT_TENANT_ID` | Tenant that JIT-provisioned users join as `member` (unset = personal tenant as `owner`) |
| `FRONTEND_URL` | Where the ACS redirects after login (default `http://localhost:5173`) |
| `GOOGLE_SAML_ENTITY_ID` / `_SSO_URL` / `_X509_CERT` | Google IdP values |
| `ENTRA_TENANT_ID`, `ENTRA_SAML_ENTITY_ID` / `_SSO_URL` / `_X509_CERT` | Entra ID values (`AZURE_AD_*` aliases accepted) |
| `OKTA_SAML_ENTITY_ID` / `_SSO_URL` / `_X509_CERT` | Okta values |
| `CISCO_SAML_ENTITY_ID` / `_SSO_URL` / `_X509_CERT` | Cisco Duo values |

## API

| Endpoint | Description |
|---|---|
| `GET /api/auth/saml/providers` | `[{id, label, configured}]` for `google`, `entra`, `okta`, `cisco` |
| `GET /api/auth/saml/{provider}/login` | 302 redirect to the IdP (503 if unconfigured, 404 if unknown) |
| `POST /api/auth/saml/{provider}/acs` | Assertion consumer: validates, provisions, redirects to frontend callback with JWT fragment (or `#error=…`) |
| `GET /api/auth/saml/{provider}/metadata` | SP metadata XML for IdP setup |

## Security notes

- Assertions are validated with `strict: true` (signature, audience, expiry) via python3-saml.
- The JWT is delivered in the URL **fragment**, which browsers never send to servers — it won't appear in backend access logs. The frontend stores it in `localStorage` like password-login tokens.
- SSO-provisioned users have unusable password hashes, so they cannot fall back to password login with a guessed password.
