# Security and Operations

## Core security invariants

1. **Server-side tenant isolation**: Every query and mutation derives `tenant_id` from the authenticated user's verified token — never from a client-supplied parameter. Cross-tenant lookups return `404`.
2. **Encrypted credential vault**: Cloud provider credentials are encrypted at rest before persistence and decrypted only in memory inside the adapter layer. Secrets are never returned by API responses.
3. **Strict input & hostname validation**: Region-scoped providers (e.g., Baidu AI Cloud) restrict API hostnames to an explicit allowlist. Project-scoped APIs (e.g., GCP Fraud Defense) validate `project_id`, `site_key`, and resource paths strictly to prevent SSRF and cross-project access.
4. **Sanitized error handling**: Raw upstream SDK exceptions, authorization headers, signing keys, and tokens are never surfaced to callers or written to logs.
5. **Security middleware**: Global rate limiting (`rate_limit.py`) and HTTP security headers (`security_headers.py`) protect all routes. See [`docs/API_SECURITY_HEADERS.md`](../API_SECURITY_HEADERS.md).
6. **Least-privilege identities**: Always configure read-only or narrowly scoped IAM/RAM/service-account credentials and prefer short-lived STS/OAuth2 tokens where supported.

## Dependency & CI hygiene

- **Automated updates**: `.github/dependabot.yml` monitors Python, npm, Docker, and GitHub Actions dependencies.
- **Vulnerability reporting**: Follow [`SECURITY.md`](../../SECURITY.md) for responsible disclosure.
- **CI suite**: All provider tests run against mocked HTTP/SDK responses (`pytest` for backend, `tsc && vite build` for frontend). Live cloud credentials are never required in CI.

## Operational health checks

- `/health/live`: Confirms the FastAPI process is responsive without touching external dependencies.
- `/health/ready`: Confirms database connectivity (`SELECT 1`); returns HTTP `503` when unavailable.
- `/health`: Reports API version, active segments, supported providers, and auth mechanisms.

## Pre-deployment checklist

- [ ] Set a strong, unique `SECRET_KEY` in production environment configuration.
- [ ] Apply all pending additive PostgreSQL migrations under `migrations/` before rolling out new provider versions.
- [ ] Configure restrictive `CORS_ORIGINS` for production frontend domains.
- [ ] Confirm `/health/ready` returns `200 OK`.
- [ ] Review Dependabot and GitGuardian alerts prior to release.
