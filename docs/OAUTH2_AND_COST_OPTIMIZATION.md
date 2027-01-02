# OAuth 2.0 / OpenID Connect and JWT

Multi Cloud Manager keeps its existing password and SAML sign-in flows and adds an optional OpenID Connect (OIDC) authorization-code flow. OAuth 2.0 is used for delegated authorization; OIDC supplies the authenticated identity. The backend validates the provider ID token and issues the application's existing tenant-scoped JWT. Cloud-provider credentials remain separate and must never be placed in application JWT claims.

## Configure an identity provider

Set these environment variables on the backend (never commit real values):

```env
OIDC_AUTHORIZE_URL=https://identity.example.com/oauth2/authorize
OIDC_TOKEN_URL=https://identity.example.com/oauth2/token
OIDC_JWKS_URL=https://identity.example.com/.well-known/jwks.json
OIDC_ISSUER=https://identity.example.com/
OIDC_CLIENT_ID=your-confidential-client-id
OIDC_CLIENT_SECRET=load-from-secret-manager
OIDC_REDIRECT_URI=https://manager.example.com/api/v1/auth/oauth2/callback
OIDC_SCOPE=openid email profile
OIDC_COOKIE_SECURE=true
```

Register the exact redirect URI at the identity provider. Use HTTPS in production, keep the client secret in a secret manager, and enable authorization-code flow with OIDC. The callback currently links only to an existing active user with a verified matching email; it does not auto-provision accounts or permit email-domain-only trust.

## Endpoints

- `GET /api/v1/auth/oauth2/login` — redirects to the configured identity provider.
- `GET /api/v1/auth/oauth2/callback?code=...&state=...` — validates state, exchanges the code, validates the signed ID token against JWKS/audience/issuer/nonce and returns the local `TokenResponse`.
- Protected APIs continue to accept `Authorization: Bearer <access_token>`.

The unversioned `/api` compatibility route is also mounted. Existing local JWT expiry and tenant-role authorization remain in force. Logout/revocation of an already issued stateless JWT is not provided by this integration; use short lifetimes and the existing session-timeout policy.

## Security notes

- Use a confidential OIDC client and TLS end-to-end.
- Configure an exact redirect URI; do not use wildcard callbacks.
- Keep issuer, audience, signature, expiry, nonce and verified-email checks enabled.
- Do not log authorization codes, access tokens, ID tokens or client secrets.
- For high-assurance production use, add refresh-token rotation/revocation and a server-side session/JTI denylist before enabling long-lived sessions.
