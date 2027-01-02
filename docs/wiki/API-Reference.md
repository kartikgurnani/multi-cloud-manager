# API Reference

All supported management endpoints are served under **`/api/v1`**. Legacy unversioned `/api` routes remain temporarily available for backwards compatibility. Interactive OpenAPI docs are served at `/docs` and the schema at `/openapi.json`.

## Health & Readiness

| Method | Path | Auth | Description |
|---|---|---|---|
| `GET` | `/health` | Public | API version, enabled segments, providers, and auth modes |
| `GET` | `/health/live` | Public | Liveness probe (no DB check) |
| `GET` | `/health/ready` | Public | Readiness probe (verifies database connectivity; `503` if down) |

## Authentication & Tenancy (`/api/v1`)

| Prefix | Area | Notes |
|---|---|---|
| `/auth` | Local auth, registration, session settings | Returns JWT bearer token |
| `/auth/saml` | SAML SSO | Google, Microsoft Entra ID, Okta, Cisco |
| `/oauth` | OAuth2 / JWT flows | See [`OAUTH2_AND_COST_OPTIMIZATION.md`](../OAUTH2_AND_COST_OPTIMIZATION.md) |
| `/tenants` | Tenant management | All downstream data is scoped by `user.tenant_id` |

## Cloud Accounts & Infrastructure (`/api/v1`)

| Prefix | Area | Notes |
|---|---|---|
| `/cloud-accounts` | Account CRUD & connection testing | Credentials encrypted at rest, never returned |
| `/compute` | Normalized compute inventory & lifecycle | AWS, Azure, GCP, OCI, DigitalOcean, Hetzner, Alibaba (RO), Baidu BCC |
| `/storage` | Buckets & objects | AWS S3, Azure Blob, GCP GCS |
| `/networking` | VPCs/VNets, subnets, routes, firewalls, Shared VPC | AWS, Azure, GCP |
| `/edge` | Cloudflare zones & DNS | Read-only |
| `/cdn` | Fastly CDN services, domains, versions, purge | Requires Fastly token configuration |
| `/github` | GitHub Control Plane | Repos, PRs, issues, workflow runs |
| `/cost-optimization` | Cost recommendations | Multi-cloud optimization insights |
| `/jobs` | Async job requests | Tenant-scoped background job queue |

## Upcoming Endpoints (Open PRs)

### Support & Case Management ([PR #213](https://github.com/kartikgurnani/multi-cloud-manager/pull/213))

| Method | Path | Description |
|---|---|---|
| `GET` | `/api/v1/support/cases/stats` | Counts by status, severity, and provider |
| `GET` | `/api/v1/support/cases` | List cases (`status`, `severity`, `provider`, `limit`) |
| `POST` | `/api/v1/support/cases` | Create a new case |
| `GET` | `/api/v1/support/cases/{case_id}` | Case detail with comment thread |
| `PATCH` | `/api/v1/support/cases/{case_id}` | Update status, severity, category, or resolution |
| `DELETE` | `/api/v1/support/cases/{case_id}` | Delete a case and its comments |
| `POST` | `/api/v1/support/cases/{case_id}/comments` | Append a comment |

### GCP Fraud Defense ([PR #221](https://github.com/kartikgurnani/multi-cloud-manager/pull/221))

| Method | Path | Description |
|---|---|---|
| `GET` | `/api/v1/gcp/fraud-defense/keys?account_id=...` | List reCAPTCHA Enterprise site keys |
| `GET` | `/api/v1/gcp/fraud-defense/keys/{site_key}/metrics?account_id=...` | Fetch site-key score & challenge metrics |
| `POST` | `/api/v1/gcp/fraud-defense/assessments` | Run a token risk assessment |
| `POST` | `/api/v1/gcp/fraud-defense/assessments/annotate` | Annotate an assessment (`LEGITIMATE`, `FRAUDULENT`, etc.) |
