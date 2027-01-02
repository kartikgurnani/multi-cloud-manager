# Architecture and Providers

## High-level structure

- `backend/app/api/`: FastAPI routers and HTTP endpoints (served under `/api/v1`, with legacy `/api` aliases).
- `backend/app/models/`: SQLAlchemy persistence models.
- `backend/app/schemas/`: Pydantic request/response schemas and validation rules.
- `backend/app/providers/`: Provider adapters, request signers, and normalized resource dataclasses.
- `backend/app/services/`: Tenant, account, credential, and domain services.
- `backend/tests/`: Automated pytest suite using mocked provider APIs (no live cloud credentials needed in CI).
- `frontend/src/`: React + TypeScript (Vite) application.
- `migrations/`: Additive PostgreSQL migrations for enum and schema changes.

The frontend calls the FastAPI API. API handlers authenticate the caller and scope every resource lookup and mutation to `user.tenant_id`. Provider adapters translate vendor-specific API/SDK responses into common normalized schemas.

## Provider capability matrix

| Provider | Compute | Storage | Networking | Edge / CDN | Connection Validation | Status |
|---|---|---|---|---|---|---|
| **AWS** | Full | Full | Full | — | Yes | Active |
| **Azure** | Full | Full | Full | — | Yes | Active |
| **Google Cloud (GCP)** | Full | Full | Full | — | Yes | Active (Fraud Defense in [PR #221](https://github.com/kartikgurnani/multi-cloud-manager/pull/221)) |
| **OCI** | Inventory + Lifecycle | Planned | Planned | — | Yes | Active |
| **DigitalOcean** | Inventory + Lifecycle | Planned | Planned | — | Yes | Active |
| **Hetzner Cloud** | Inventory + Lifecycle | Planned | Planned | — | Yes | Active |
| **Alibaba Cloud** | Inventory (read-only) | Planned | Planned | — | Yes | Active |
| **Baidu AI Cloud** | Inventory + Lifecycle (BCC) | Planned (BOS) | Planned (VPC) | — | Yes | Active |
| **Cloudflare** | — | Planned (R2) | — | Zones & DNS (read-only) | Yes | Active |
| **Samsung Cloud Platform** | Foundation only | Foundation only | Foundation only | — | Foundation | In progress |

## Platform control-plane modules

| Module | Guide | Status |
|---|---|---|
| Fastly CDN Manager | [CDN Manager](../CDN_MANAGER.md) | Merged (PR #199) |
| GitHub Control Plane | [GitHub Control Plane](../GITHUB_CONTROL_PLANE.md) | Merged |
| OAuth2 / JWT & Cost Optimization | [OAuth2 & Cost Optimization](../OAUTH2_AND_COST_OPTIMIZATION.md) | Merged (PR #198) |
| SAML SSO | [SAML SSO](../SAML_SSO.md) | Merged |
| Async Jobs | `/api/v1/jobs` | Merged |
| Support & Case Management | — | In review ([PR #213](https://github.com/kartikgurnani/multi-cloud-manager/pull/213)) |
| GCP Fraud Defense (reCAPTCHA Enterprise) | — | In review ([PR #221](https://github.com/kartikgurnani/multi-cloud-manager/pull/221)) |

## Security and tenancy invariants

- Treat tenant scoping as a server-side invariant, never a frontend filter.
- Store cloud credentials encrypted at rest in the credential vault; never return secrets from APIs.
- Use least-privilege cloud identities and short-lived credentials (STS / OAuth2 tokens) where supported.
- Restrict provider API hostnames with strict region allowlists to prevent SSRF.
- Sanitize provider errors; never log authorization headers, cookies, API keys, private keys, or raw service-account documents.

## Adding a new provider

Follow [Adding a cloud provider](../development/adding-cloud-provider.md):
1. Define the capability surface and credential model.
2. Implement the adapter contract in `backend/app/providers/`.
3. Register the adapter once in `backend/app/providers/__init__.py` without overwriting existing entries.
4. Add additive PostgreSQL enum migration in `migrations/`.
5. Update schemas, service validation, and frontend onboarding UI.
6. Add mocked unit, pagination, error-sanitization, and tenant-isolation tests.
7. Document credentials, minimum IAM permissions, regions, and capability boundaries.
