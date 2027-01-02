# Release Notes

Chronological changelog of Multi Cloud Manager features, provider integrations, security hardening, and upcoming pull requests.

> For standalone announcement docs, see [`docs/releases/`](../releases/).

---

## Upcoming / In Review (Open PRs)

These features are implemented with passing unit/build checks and are currently pending final merge to `main`:

### Support & Case Management ([PR #213](https://github.com/kartikgurnani/multi-cloud-manager/pull/213))
- **Tenant-isolated case tracking**: New `SupportCase` and `SupportCaseComment` SQLAlchemy models scoped strictly by `tenant_id`.
- **Full REST API (`/api/v1/support/cases`)**: List (filterable by `status`, `severity`, `provider`), stats aggregation, create, detail with comments, update status/resolution, delete, and append comments.
- **Upstream ticket linking**: Optional `external_case_id` field for correlating platform cases with AWS, GCP, Azure, or Baidu Cloud support tickets.
- **Frontend UI**: New `SupportCasesPage.tsx` with stats bar, status dropdown updates, comment thread viewer, and new case form.
- **Tests**: Cross-tenant isolation and full CRUD lifecycle coverage in `backend/tests/test_support_cases.py`.

### Google Cloud Platform Fraud Defense ([PR #221](https://github.com/kartikgurnani/multi-cloud-manager/pull/221))
- **reCAPTCHA Enterprise integration**: Reuses existing tenant GCP service-account credentials, `google-auth`, and `httpx` (no new third-party SDK dependencies).
- **Site-key inventory & metrics**: Paginated `GET /api/v1/gcp/fraud-defense/keys` with normalized platform classification (`web`, `android`, `ios`, `express`) and `GET /api/v1/gcp/fraud-defense/keys/{site_key}/metrics`.
- **Risk assessments & feedback annotations**: `POST /assessments` for token scoring/verdict reasons and `POST /assessments/annotate` (`LEGITIMATE`, `FRAUDULENT`, `PASSWORD_CORRECT`, `PASSWORD_INCORRECT`) restricted strictly to the configured GCP project.
- **Security**: Strict regex validation on `project_id`, `site_key`, and `assessment_name`, tenant-ownership enforcement, HTTP `400` rejection for non-GCP accounts, and sanitized error messages.
- **Frontend UI**: New `FraudDefensePage.tsx` for viewing site keys, running assessments, and submitting feedback annotations.

---

## Released on `main` — January 2027

### Baidu AI Cloud (BCC) Compute Integration ([PR #205](https://github.com/kartikgurnani/multi-cloud-manager/pull/205))
- **BCE V1 HMAC-SHA256 signer** (`backend/app/providers/baidu_client.py`): Pure stdlib + `httpx` implementation supporting `access_key_id`, `secret_access_key`, and optional STS `security_token`.
- **SSRF protection**: Strict allowlist of public Baidu Cloud regions (`bj`, `gz`, `su`, `hkg`, `fwh`, `bd`, `fsh`, `sin`, `cd`).
- **BCC Compute Adapter** (`backend/app/providers/baidu_compute.py`): Connection check, marker-paginated instance inventory with duplicate-marker protection, detail lookup, normalized states/IPs/tags, and lifecycle actions (`start`, `stop`, `reboot`, `delete`).
- **Registry consolidation**: Fixed a pre-existing duplicate `PROVIDERS` dictionary overwrite in `backend/app/providers/__init__.py` so `hetzner`, `alibaba`, and `baidu` are all active together.
- **Migration & UI**: Added `migrations/20270102_add_baidu_provider.sql` and Baidu AI Cloud onboarding in `CloudAccountsPage.tsx`.
- **Docs**: [`docs/BAIDU_CLOUD.md`](../BAIDU_CLOUD.md).

### Samsung Cloud Platform Foundation ([PR #204](https://github.com/kartikgurnani/multi-cloud-manager/pull/204))
- Added `samsung_cloud_client.py`, `samsung_cloud` provider enum value, connection validation scaffolding, PostgreSQL migration (`migrations/20270103_add_samsung_cloud_provider.sql`), and UI onboarding entry.
- Fixed the `test_hetzner_compute.py::test_server_region_filter_and_detail` mock payload so CI backend tests pass cleanly.
- **Docs**: [`docs/SAMSUNG_CLOUD_PLATFORM.md`](../SAMSUNG_CLOUD_PLATFORM.md).

### Security Policy & Dependabot ([PR #203](https://github.com/kartikgurnani/multi-cloud-manager/pull/203))
- Updated `SECURITY.md` with vulnerability reporting guidelines and configured `.github/dependabot.yml` for automated dependency updates across backend Python, frontend npm, Docker, and GitHub Actions.

### Alibaba Cloud ECS Release Notes & Inventory ([PR #202](https://github.com/kartikgurnani/multi-cloud-manager/pull/202))
- Published [`docs/releases/alibaba-ecs-release-notes.md`](../releases/alibaba-ecs-release-notes.md) documenting Alibaba Cloud RAM-scoped read-only ECS inventory, STS token support, pagination, and migration steps (`migrations/20270101_add_alibaba_provider.sql`).

### Hetzner Cloud Compute Integration ([PR #196](https://github.com/kartikgurnani/multi-cloud-manager/pull/196))
- Added `HetznerComputeProvider` using `httpx` and Hetzner Cloud API v1 (`token` auth).
- Supports paginated server inventory, region filtering, detail lookup, and lifecycle actions (`poweron`, `poweroff`, `reboot`, `delete`).
- Added `migrations/20270102_add_hetzner_provider.sql` and [`docs/HETZNER_CLOUD.md`](../HETZNER_CLOUD.md).

### OAuth2 / JWT Hardening & Cost Optimization ([PR #198](https://github.com/kartikgurnani/multi-cloud-manager/pull/198))
- Added OAuth2/JWT API routes and cost-optimization recommendation engine (`/api/v1/cost-optimization`) with unit test coverage.
- **Docs**: [`docs/OAUTH2_AND_COST_OPTIMIZATION.md`](../OAUTH2_AND_COST_OPTIMIZATION.md).

### Fastly CDN Manager ([PR #199](https://github.com/kartikgurnani/multi-cloud-manager/pull/199))
- Added Fastly CDN Manager backend router (`/api/v1/cdn`), environment configuration examples, `CdnManager.tsx` frontend dashboard, and tests.
- Supports service listing, domain inspection, version listing, and cache purge actions.
- **Docs**: [`docs/CDN_MANAGER.md`](../CDN_MANAGER.md).

### Application Scaffold & Core Architecture ([PR #192](https://github.com/kartikgurnani/multi-cloud-manager/pull/192))
- Established the modular FastAPI + SQLAlchemy + React/Vite architecture with API versioning (`/api/v1`), health/readiness probes (`/health/live`, `/health/ready`), rate limiting, and security headers middleware.
- **Docs**: [`docs/architecture/application-scaffold.md`](../architecture/application-scaffold.md).

---

## Earlier Milestones

- **GitHub Control Plane**: Repository, pull request, issue, and GitHub Actions workflow-run visibility ([`docs/GITHUB_CONTROL_PLANE.md`](../GITHUB_CONTROL_PLANE.md)).
- **Cloudflare Edge Inventory**: Read-only zone and DNS record inspection scoped by 32-character account ID ([`docs/CLOUDFLARE_EDGE_INVENTORY.md`](../CLOUDFLARE_EDGE_INVENTORY.md)).
- **SAML SSO & Session Timeouts**: Multi-provider SAML SSO (Google, Microsoft Entra ID, Okta, Cisco) with configurable tenant session timeouts ([`docs/releases/saml-sso-release-notes.md`](../releases/saml-sso-release-notes.md), [`docs/SESSION_TIMEOUTS.md`](../SESSION_TIMEOUTS.md)).
- **Core Hyperscalers (AWS, Azure, GCP)**: Unified compute, object storage, and networking (including Shared VPC / RAM / VNet peering abstractions).
