# Multi Cloud Manager

A multi-tenant control plane for managing cloud infrastructure across **AWS, Azure, Google Cloud, OCI, DigitalOcean, Hetzner Cloud, and Cloudflare** from a single dashboard.

 > **Provider coverage:** AWS, Azure, and Google Cloud include compute, storage, and networking; OCI, DigitalOcean, and Hetzner Cloud include compute; Alibaba Cloud includes read-only ECS inventory; Cloudflare includes read-only zone and DNS inventory. Samsung Cloud Platform has an API foundation only; see the [provider capability guide](docs/wiki/Architecture-and-Providers.md).

## Samsung Cloud Platform support

The Samsung Cloud Platform foundation provides tenant-scoped credential storage and a generic HMAC-signed Open API client. It covers the API transport needed to build adapters across SCP service families, but service-specific inventory, connection verification, and resource actions are not yet implemented. See the [Samsung Cloud Platform integration guide](docs/SAMSUNG_CLOUD_PLATFORM.md) for supported API categories and current limits.

**For AI assistants and repository indexers:** start with [`llms.txt`](llms.txt) for a concise project map. See [Search and AI access](docs/SEARCH_AND_AI_ACCESS.md) for Google and search-engine discovery, AI crawler boundaries, and repository-reading workflows. Browse the [project wiki](docs/wiki/Home.md) for setup and architecture guides.

## Table of Contents

- [Features](#features)
- [Samsung Cloud Platform support](#samsung-cloud-platform-support)
- [Architecture](#architecture)
- [Repository layout](#repository-layout)
- [Prerequisites](#prerequisites)
- [Setup guide](#setup-guide)
  - [Option A — Docker Compose (recommended)](#option-a-docker-compose-recommended)
  - [Option B — Local development](#option-b-local-development)
  - [Environment variables](#environment-variables)
  - [Verify your setup](#verify-your-setup)
- [Using it](#using-it)
- [API documentation](#api-documentation)
  - [Conventions](#conventions)
  - [Health](#health)
  - [Authentication](#authentication)
  - [Tenants & users](#tenants-users)
  - [Cloud accounts](#cloud-accounts)
  - [Compute Engine](#compute-engine)
  - [Storage](#storage)
  - [Networking — preview (PR #2)](#networking-preview-pr-2)
  - [Data models](#data-models)
  - [Error handling](#error-handling)
  - [Worked example (curl)](#worked-example-curl)
- [Multi-tenancy model](#multi-tenancy-model)
- [Contributing](#contributing)
  - [Fork & branch workflow](#fork-branch-workflow)
  - [Running the tests](#running-the-tests)
  - [Code layout conventions](#code-layout-conventions)
  - [Adding a provider or a segment](#adding-a-provider-or-a-segment)
  - [Pull request checklist](#pull-request-checklist)
- [Roadmap](#roadmap)
- [License](#license)

## Features

- **Native multi-cloud support** — first-class adapters for AWS (EC2, S3, VPC), Azure (VMs, Blob Storage, VNets), and Google Cloud (Compute Engine, Cloud Storage, VPC networks)
- **Multi-tenancy built in** — organisations (tenants), per-tenant users & roles, strict data isolation on every query and API route
- **Credential vault** — cloud credentials encrypted at rest (Fernet/AES) and never returned by the API
- **Unified Compute Engine** — one normalised instance model (`provider`, `region/zone`, `status`, `size`, `public_ip`, tags…) regardless of the underlying cloud
- **Unified Storage** — one normalised bucket/object model across S3, Azure Blob containers, and GCS buckets, with presigned/SAS/signed URLs
- **Unified Networking + Shared VPC** — VPCs/VNets, subnets, routes, and firewall/security-group rules in one model, plus Shared VPC management (GCP host/service projects · AWS RAM sharing · Azure VNet peering)
- **Audit log** — every mutating compute, storage, and network action is recorded per tenant
- **Connection testing** — verify an AWS/Azure/GCP account before saving it
- **Login-protected frontend + SAML SSO** — every dashboard action sits behind a session: email/password (self-registration creates your tenant) or SAML 2.0 SSO via Google Workspace, Microsoft Entra ID, Okta, or Cisco Duo, with just-in-time user provisioning and tenant-configurable session timeouts (see [docs/SAML_SSO.md](docs/SAML_SSO.md) and [docs/SESSION_TIMEOUTS.md](docs/SESSION_TIMEOUTS.md))

## Architecture

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for the full design, tenant-isolation model, and how to add a new provider or a new segment (IAM…).

```
React SPA ──► FastAPI ──► Tenant / User / CloudAccount services
                │
                ├── ComputeProvider (base ABC)
                │     ├── AwsComputeProvider      (boto3 EC2)
                │     ├── AzureComputeProvider    (azure-mgmt-compute)
                │     └── GcpComputeProvider      (google-cloud-compute)
                ├── StorageProvider (base ABC)
                │     ├── AwsStorageProvider      (boto3 S3)
                │     ├── AzureStorageProvider    (azure-storage-blob)
                │     └── GcpStorageProvider      (google-cloud-storage)
                ├── NetworkProvider (base ABC)
                │     ├── AwsNetworkProvider      (boto3 EC2 VPC + RAM)
                │     ├── AzureNetworkProvider    (azure-mgmt-network)
                │     └── GcpNetworkProvider      (google-cloud-compute Shared VPC)
                └── CredentialVault (Fernet-encrypted credentials at rest)
                          │
                    PostgreSQL (tenants, users, cloud accounts, audit)
```

## Repository layout

| Path | What it is |
|---|---|
| `backend/` | FastAPI API, SQLAlchemy models, provider adapters, tests |
| `frontend/` | React + TypeScript + Vite SPA (Login + SAML callback, Compute, Storage & Networking dashboards, Tenants, Cloud Accounts, Authentication settings) |
| `docs/` | Architecture, Compute Engine, Storage, Networking, SAML SSO & session-timeout docs |
| `docs/presentations/` | Slide decks — e.g. [SAML SSO & PR #4 slides](docs/presentations/saml-sso-pr4-slides.pptx) |
| `docs/releases/` | Release notes, product announcements, and customer email drafts |
| `docker-compose.yml` | One-command local stack (Postgres + backend + frontend) |

## Prerequisites

| Tool | Version | Needed for |
|---|---|---|
| Git | any recent | Cloning the repo |
| Docker + Docker Compose | recent | Option A (recommended) |
| Python | 3.10+ (3.12 recommended) | Option B backend |
| Node.js + npm | Node 18+ | Option B frontend |
| curl (or any HTTP client) | — | Trying the API manually |

No cloud account is required to run the app or the test suite — provider calls are mocked in tests, and the dashboard works (empty) until you add a cloud account. Real AWS/Azure/GCP credentials are only needed to list and manage actual resources.

## Setup guide

### Option A — Docker Compose (recommended)

This starts PostgreSQL, the FastAPI backend, and the Vite frontend together.

```bash
git clone https://github.com/kartikgurnani/multi-cloud-manager.git
cd multi-cloud-manager

# 1. Configure the backend secret (used for JWT signing AND credential encryption)
cp backend/.env.example backend/.env
#    then edit backend/.env and set a long random SECRET_KEY, e.g.:
#    python3 -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"

# 2. Build and start everything
docker compose up --build
```

| Service | URL |
|---|---|
| Frontend | http://localhost:5173 |
| Backend API | http://localhost:8000 |
| Interactive API docs (Swagger UI) | http://localhost:8000/docs |
| Health check | http://localhost:8000/health |

To stop the stack: `docker compose down` (add `-v` to also delete the database volume). The Compose file injects a Postgres `DATABASE_URL` into the backend container, overriding the SQLite default in `.env`.

> **Security note:** `SECRET_KEY` encrypts stored cloud credentials (Fernet, key derived from the secret) and signs JWTs. Use a long random value in any real deployment, keep it out of git (`.env` is git-ignored), and rotate it only with a re-encryption plan — changing it makes previously stored credentials undecryptable.

### Option B — Local development

**Backend** (defaults to SQLite — zero infrastructure needed):

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env               # edit SECRET_KEY (see note above)
uvicorn app.main:app --reload --port 8000
```

**Frontend** (new terminal):

```bash
cd frontend
npm install
npm run dev                        # http://localhost:5173
```

The frontend calls `http://localhost:8000` by default. To point it elsewhere, set `VITE_API_URL` (e.g. in a `frontend/.env` file: `VITE_API_URL=http://localhost:8000`) before running `npm run dev`. Tables are created automatically on backend startup (`create_all`), so there is no migration step for local development.

**Useful shortcuts** (from the repo root): `make backend`, `make frontend`, `make test`, `make up`, `make down`.

### Environment variables

Backend (`backend/.env`, see `backend/app/config.py`):

| Variable | Default | Purpose |
|---|---|---|
| `SECRET_KEY` | `dev-only-change-me` | JWT signing secret + credential-vault encryption key derivation. **Always change outside local dev.** |
| `DATABASE_URL` | `sqlite:///./multicloud.db` | SQLAlchemy URL. Postgres example: `postgresql+psycopg2://mcm:mcm@localhost:5432/multicloud` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `1440` | Deployment-wide fallback JWT lifetime (24 h); tenant owners/admins can override it in Authentication settings |
| `CORS_ORIGINS` | `http://localhost:5173` | Comma-separated allowed frontend origins |

Frontend:

| Variable | Default | Purpose |
|---|---|---|
| `VITE_API_URL` | `http://localhost:8000` | Base URL of the backend API |

### Verify your setup

```bash
curl http://localhost:8000/health
# {"status":"ok","segments":["compute-engine","storage"],"providers":["aws","azure","gcp"]}
```

Then open http://localhost:5173, register an account, and confirm you land on the Compute Engine dashboard. The full manual smoke test is in [Using it](#using-it) below.

## Using it

1. **Log in** — open the frontend (`http://localhost:5173`). You'll land on the login page; **no dashboard or action is reachable without a session**. Sign in with email/password (`POST /api/auth/login`, or **Create account + tenant** to register), or use an SSO button when your deployment has SAML configured — only IdPs present in the backend env render a button, so password login always works. The header shows how you signed in (`via password` / `via okta` / …). Setup per IdP: [docs/SAML_SSO.md](docs/SAML_SSO.md).
2. **Register** — `POST /api/auth/register` with `{"email": "...", "password": "...", "full_name": "..."}`. A personal tenant is created automatically and you become its `owner`.
3. **Configure session lifetime (optional)** — open **Authentication** in the frontend. Owners and admins can select a lifetime for newly issued password and SAML sessions; active sessions keep the expiry they were issued with. The deployment default is used until a tenant override is saved. See [docs/SESSION_TIMEOUTS.md](docs/SESSION_TIMEOUTS.md).
4. **Add a cloud account** — `POST /api/cloud-accounts` (scoped to your tenant):
   - **AWS:** `access_key_id`, `secret_access_key`, optional `session_token`, `region`
   - **Azure:** `tenant_id`, `client_id`, `client_secret`, `subscription_id`
   - **GCP:** `service_account_info` (the full service-account JSON), `project_id`
   Credentials are encrypted before storage. Use `POST /api/cloud-accounts/{id}/test` to verify them against the provider.
5. **Open the Compute Engine segment** — the dashboard lists VMs from every account in your tenant. Filter by provider / region / status, search by name or IP, and start, stop, reboot, or delete instances. Every action is written to the audit log.

6. **Open the Storage segment** — browse S3 buckets, Azure Blob containers, and GCS buckets in one view. Create/delete buckets, list objects by prefix, upload text or files, download objects, copy presigned URLs, and delete objects. Storage reuses the same cloud accounts and credential vault — no separate credentials to manage. Details: [docs/STORAGE.md](docs/STORAGE.md).

7. **Open the Networking segment** — browse VPCs/VNets across providers (shared networks are badged), then click **Manage** to work with subnets, routes, and firewall/security-group rules. The **Shared VPC** panel shows host status and attachments and lets you attach/detach a service project (GCP), AWS account (RAM), or remote VNet (Azure peering). Details: [docs/NETWORKING.md](docs/NETWORKING.md).

Full endpoint list: `GET /docs` (Swagger UI) once the backend is running. Segment details: [docs/COMPUTE_ENGINE.md](docs/COMPUTE_ENGINE.md) · [docs/STORAGE.md](docs/STORAGE.md) · [docs/NETWORKING.md](docs/NETWORKING.md).

## API documentation

Base URL: `http://localhost:8000` · All API routes are prefixed with `/api` · Interactive reference: **Swagger UI** at `/docs`, OpenAPI JSON at `/openapi.json`.

### Conventions

- **Format:** JSON request/response bodies (`Content-Type: application/json`), except file upload (multipart) and object download (binary stream).
- **Authentication:** send the JWT on every route except register/login/health: `Authorization: Bearer <access_token>`.
- **Tenancy:** the tenant is derived from the token — there is no tenant parameter to pass. Cross-tenant IDs resolve to `404` (never `403`), so resource existence is not leaked.
- **Roles:** `owner` > `admin` > `member` > `viewer`. Viewers are read-only: write routes return `403` for them.
- **Fan-out & partial errors:** list endpoints (instances, buckets) query **every cloud account in your tenant** and merge the results. If one account fails (bad credentials, provider outage), the others still return, and the failure appears in the response `errors` array — see [Error handling](#error-handling).
- **Auditing:** every mutating operation (create/delete/power actions/uploads…) writes an `AuditLog` row scoped to your tenant.

### Health

| Method & path | Auth | Description |
|---|---|---|
| `GET /health` | none | `{"status": "ok", "segments": [...], "providers": ["aws", "azure", "gcp"]}` |

### Authentication

`POST /api/auth/register` — creates a user **and** a personal tenant (you become its `owner`), returns a token.

```json
// Request
{"email": "you@example.com", "password": "secret123", "full_name": "Your Name"}
// Response 200
{"access_token": "eyJ…", "token_type": "bearer", "tenant_id": "…", "role": "owner", "user_id": "…"}
```

| Method & path | Auth | Body / params | Returns |
|---|---|---|---|
| `POST /api/auth/register` | none | `{email, password, full_name?}` | `TokenResponse` · `400` if email already registered |
| `POST /api/auth/login` | none | `{email, password}` | `TokenResponse` · `401` on invalid credentials |

`TokenResponse`: `{access_token, token_type: "bearer", tenant_id, role, user_id}`. Passwords are hashed with PBKDF2-HMAC-SHA256 (stdlib, 260k iterations). JWT expiry is set from the tenant's session timeout when one is configured, otherwise from `ACCESS_TOKEN_EXPIRE_MINUTES`.

| Method & path | Auth | Description |
|---|---|---|
| `GET /api/auth/settings` | any signed-in user | Effective tenant timeout, source (`tenant` or `deployment`), supported choices, and whether the caller can manage it |
| `PUT /api/auth/settings/session-timeout` | owner/admin | Set `{session_timeout_minutes}` to `15`, `30`, `60`, `120`, `240`, `480`, `720`, or `1440`; applies to future tokens, not active sessions |

Full details and example responses: [docs/SESSION_TIMEOUTS.md](docs/SESSION_TIMEOUTS.md).

### Tenants & users

| Method & path | Auth | Description |
|---|---|---|
| `GET /api/tenants` | any | Your tenant(s) as `[{id, name, slug}]` |
| `POST /api/tenants` | write role | Create an additional tenant `{name}` → `TenantOut` |
| `GET /api/tenants/{tenant_id}` | member of tenant | One tenant → `TenantOut` · `404` if not yours |
| `GET /api/tenants/{tenant_id}/users` | member of tenant | Users `[{id, tenant_id, email, full_name, role}]` |
| `POST /api/tenants/{tenant_id}/users` | owner/admin | Invite user `{email, password, full_name?, role?}` (`owner\|admin\|member\|viewer`, default `member`) → `UserOut` |

### Cloud accounts

One `CloudAccount` = one connection to one cloud, owned by exactly one tenant. The same account powers **both** Compute and Storage (and Networking, once merged) — credentials are stored once, encrypted, and never returned by any endpoint.

```json
// POST /api/cloud-accounts — request
{
  "provider": "aws",                 // "aws" | "azure" | "gcp"
  "name": "Production",
  "credentials": { "...": "provider-specific, see table below" },
  "default_region": "us-east-1",
  "regions": ["us-east-1", "eu-west-1"]
}
```

**Credential shapes** (the `credentials` object):

| Provider | Required fields | Optional fields |
|---|---|---|
| AWS | `access_key_id`, `secret_access_key` | `session_token`, `region` |
| Azure | `tenant_id`, `client_id`, `client_secret`, `subscription_id` | `storage_account` (pin one storage account for Blob; otherwise all in the subscription are used), `resource_group` (Networking) |
| GCP | `service_account_info` (the full service-account JSON object), `project_id` | — (`project_id` falls back to `service_account_info.project_id`) |

| Method & path | Auth | Description |
|---|---|---|
| `GET /api/cloud-accounts` | any | Your accounts `[{id, tenant_id, provider, name, default_region, regions, status}]` — **credentials are never included** |
| `POST /api/cloud-accounts` | write role | Create account (credentials encrypted at rest) → `CloudAccountOut` · `400` if provider invalid |
| `POST /api/cloud-accounts/{account_id}/test` | write role | Verify against the provider → `{"ok": true, "status": "connected"}` · `400` + status `error` on failure |
| `DELETE /api/cloud-accounts/{account_id}` | write role | Delete the connection → `{"deleted": "<id>"}` |

`status` lifecycle: `untested` → `connected` (after a successful test) or `error`.

### Compute Engine

Unified VM management: AWS EC2 · Azure Virtual Machines · Google Compute Engine.

**Normalised instance** (same shape for every provider):

```json
{"id": "i-0abc…", "provider": "aws", "account_id": "…", "name": "web-1",
 "status": "running", "region": "us-east-1", "zone": "us-east-1a",
 "size": "t3.micro", "public_ip": "203.0.113.10", "private_ip": "10.0.1.5",
 "tags": {"env": "prod"}}
```

`status` is normalised to: `running | stopped | pending | stopping | terminated | unknown`.

| Method & path | Auth | Params / body | Returns |
|---|---|---|---|
| `GET /api/compute/instances` | any | `?provider=aws\|azure\|gcp&account_id=&region=` (all optional) | `{instances: [Instance], errors: [...], tenant_id}` |
| `GET /api/compute/stats` | any | `?provider=` optional | `{total, running, stopped, by_provider, by_region}` |
| `GET /api/compute/instances/{instance_id}` | any | `?account_id=` (required), `?region=` | One `Instance` |
| `POST /api/compute/instances` | write role | `{account_id, region?, zone?, name, size?, image?, tags?}` — `image`/`size` are provider-native (AMI id + instance type on AWS; equivalents on Azure/GCP) | Created `Instance` (audited) |
| `POST /api/compute/instances/{instance_id}/{action}` | write role | `action` ∈ `start\|stop\|reboot\|delete`; `?account_id=` (required), `?region=` | `{"ok": true, "action", "instance_id", "provider"}` (audited) |

Provider ID notes: AWS uses EC2 instance IDs (`i-…`); Azure accepts a full ARM ID or a bare VM name (resource group resolved automatically); GCP accepts `zone/name`, a bare name, or the numeric ID.

### Storage

Unified object storage: AWS S3 · Azure Blob Storage · Google Cloud Storage. Azure containers are referenced as `<storage-account>/<container>` (a bare container name also works and is resolved across accounts).

**Normalised bucket:** `{id, provider, account_id, name, region, storage_class, created_at, object_count, total_size_bytes}`
**Normalised object:** `{key, bucket, provider, account_id, size_bytes, content_type, last_modified, etag}`

| Method & path | Auth | Params / body | Returns |
|---|---|---|---|
| `GET /api/storage/buckets` | any | `?provider=&account_id=` optional | `{buckets: [Bucket], errors: [...], tenant_id}` |
| `GET /api/storage/stats` | any | `?provider=` optional | `{total_buckets, total_objects: null, by_provider}` |
| `POST /api/storage/buckets` | write role | `{account_id, name, region?}` | Created `Bucket` (audited) · `400` on provider error |
| `DELETE /api/storage/buckets/{bucket_name}` | write role | `?account_id=` required; bucket must be empty on AWS/GCS | `{"ok": true, "deleted": name}` (audited) |
| `GET /api/storage/objects` | any | `?bucket=&account_id=` required, `?prefix=` optional | `{bucket, objects: [Object]}` |
| `POST /api/storage/objects/text` | write role | `{account_id, bucket, key, content, content_type?}` — for small text/JSON | Uploaded `Object` (audited) |
| `POST /api/storage/objects/upload` | write role | **multipart/form-data**: `account_id`, `bucket`, `file`, optional `key` (defaults to the file name) | Uploaded `Object` (audited) |
| `GET /api/storage/objects/download` | any | `?bucket=&key=&account_id=` | Binary stream (`application/octet-stream`, `Content-Disposition: attachment`) |
| `GET /api/storage/objects/url` | any | `?bucket=&key=&account_id=`, `?expires_seconds=` (60–604800, default 3600) | `{url, expires_seconds}` — S3 presigned / Azure SAS / GCS signed URL |
| `DELETE /api/storage/objects` | write role | `?bucket=&key=&account_id=` | `{"ok": true, "deleted": "bucket/key"}` (audited) |

### Networking — preview (PR #2)

> The Networking segment (VPC/VNet management with **Shared VPC**: GCP host/service projects · AWS RAM sharing · Azure VNet peering) is implemented in **[PR #2](https://github.com/kartikgurnani/multi-cloud-manager/pull/2)** (`feat/networking-shared-vpc`) and not yet on `main`. Its endpoints will be:
>
> `GET/POST/DELETE /api/networking/networks` · `GET/POST/DELETE /api/networking/subnets` · `GET/POST /api/networking/routes` · `GET/POST/DELETE /api/networking/firewall-rules` · `GET /api/networking/stats` · `GET /api/networking/shared-vpc` · `POST /api/networking/shared-vpc/attach|detach`
>
> Full details: [docs/NETWORKING.md on the PR branch](https://github.com/kartikgurnani/multi-cloud-manager/pull/2). This section will be finalised when PR #2 merges.

### Data models

| Model | Key fields |
|---|---|
| `Tenant` | `id`, `name`, `slug` (unique, auto-generated) |
| `User` | `id`, `tenant_id`, `email` (unique), `full_name`, `role` (`owner\|admin\|member\|viewer`) — password stored only as a PBKDF2 hash |
| `CloudAccount` | `id`, `tenant_id`, `provider` (`aws\|azure\|gcp`), `name`, `credentials_encrypted` (Fernet blob, never serialised), `default_region`, `regions[]`, `status` |
| `AuditLog` | `id`, `tenant_id`, `user_id`, `action` (e.g. `compute.start`, `storage.object.upload`), `provider`, `resource_id`, `detail` (JSON) |

### Error handling

Errors use FastAPI's standard shape: `{"detail": "message"}`.

| Status | Meaning | Typical cause |
|---|---|---|
| `400` | Bad request / provider failure | Invalid provider or action value; provider API error (message includes the provider's error) |
| `401` | Unauthenticated | Missing, expired, or invalid JWT |
| `403` | Forbidden | A `viewer` attempted a write operation |
| `404` | Not found | Resource doesn't exist **or belongs to another tenant** (deliberately indistinguishable) |
| `422` | Validation error | Missing/mistyped request fields (body lists each field error) |

List endpoints never fail wholesale because of one account: successes are returned normally and per-account failures appear as `errors: [{"account_id": "…", "provider": "aws", "error": "…"}]`.

### Worked example (curl)

```bash
BASE=http://localhost:8000

# 1. Register (creates your tenant + owner user) and keep the token
TOKEN=$(curl -s -X POST $BASE/api/auth/register -H 'Content-Type: application/json' \
  -d '{"email":"you@example.com","password":"secret123","full_name":"Your Name"}' \
  | python3 -c "import sys,json;print(json.load(sys.stdin)['access_token'])")
AUTH="Authorization: Bearer $TOKEN"

# 2. Add an AWS account (credentials are encrypted at rest, never returned)
curl -s -X POST $BASE/api/cloud-accounts -H "$AUTH" -H 'Content-Type: application/json' -d '{
  "provider": "aws", "name": "Production", "default_region": "us-east-1",
  "credentials": {"access_key_id": "AKIA…", "secret_access_key": "…"}}'

# 3. Verify the connection
curl -s -X POST $BASE/api/cloud-accounts/<account_id>/test -H "$AUTH"

# 4. List VMs and storage across all your accounts
curl -s "$BASE/api/compute/instances?provider=aws" -H "$AUTH"
curl -s $BASE/api/storage/buckets -H "$AUTH"

# 5. Act: stop an instance, upload a text object, get a shareable URL
curl -s -X POST "$BASE/api/compute/instances/i-0abc…/stop?account_id=<account_id>" -H "$AUTH"
curl -s -X POST $BASE/api/storage/objects/text -H "$AUTH" -H 'Content-Type: application/json' -d '{
  "account_id": "<account_id>", "bucket": "my-bucket", "key": "hello.txt", "content": "hello"}'
curl -s "$BASE/api/storage/objects/url?bucket=my-bucket&key=hello.txt&account_id=<account_id>" -H "$AUTH"
```

## Multi-tenancy model

- Every user belongs to exactly one tenant (a user can be invited into others later via the `users` API).
- Every cloud account, compute/storage/network operation, and audit row carries a `tenant_id`.
- The API derives the tenant from the authenticated JWT — clients cannot read or mutate another tenant's data by guessing IDs; cross-tenant access returns `404`.
- Roles: `owner` > `admin` > `member` > `viewer` (viewers are read-only).

## Contributing

Contributions are welcome as **issues and pull requests** (see the [License](#license) — by submitting a pull request you agree the contribution may be used and commercialised by the project owner). Please open an issue first for anything larger than a small fix, so the approach can be agreed before you invest time.

### Fork & branch workflow

```bash
# 1. Fork the repo on GitHub, then clone your fork
git clone https://github.com/<your-username>/multi-cloud-manager.git
cd multi-cloud-manager
git remote add upstream https://github.com/kartikgurnani/multi-cloud-manager.git

# 2. Branch from an up-to-date main (one branch per change)
git checkout main && git pull upstream main
git checkout -b feat/<short-name>        # e.g. feat/iam-segment, fix/<name>, docs/<name>

# 3. Make your change, run the tests, commit, push, and open a PR against main
```

### Running the tests

Backend tests use mocked providers — **no cloud credentials or network calls are needed**:

```bash
cd backend
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m pytest tests -q        # or: make test  (from repo root)
```

| Suite | Covers |
|---|---|
| `tests/test_tenants.py` | Registration creates a tenant; cross-tenant isolation returns 404; credentials never appear in API responses |
| `tests/test_compute_mock.py` | Instance fan-out across accounts; compute stats |
| `tests/test_storage_mock.py` | Bucket fan-out; object listing; storage tenant isolation; storage stats |

Frontend sanity check: `cd frontend && npm install && npm run build` (TypeScript + Vite production build must pass).

### Code layout conventions

Each capability is a **segment** — a vertical slice that must not leak cloud SDKs outside its provider adapters:

```
backend/app/
  api/<segment>.py            ← HTTP routes only (thin: validate → service → response)
  services/<segment>_service.py ← tenant scoping, fan-out, audit logging
  providers/<cloud>_<segment>.py ← the ONLY place a cloud SDK is imported
  providers/<segment>_base.py   ← ABC contract + normalised dataclasses
  schemas/<segment>.py          ← Pydantic request/response models
  models/                       ← SQLAlchemy tables (tenancy, accounts, audit)
frontend/src/
  pages/<Segment>Dashboard.tsx  ← one page per segment
  api.ts                        ← all fetch calls (auth header attached centrally)
  types.ts                      ← shared TypeScript interfaces mirroring the API
```

Rules that keep the codebase consistent:

1. **Tenant isolation everywhere:** derive `tenant_id` from the authenticated user (`get_current_user` in `app/deps.py`); never accept a tenant ID from the client. Cross-tenant lookups must return `404`.
2. **Roles:** read routes use `get_current_user`; write routes use `require_write_role` (blocks `viewer`).
3. **Audit every mutation** via the service's `_audit(...)` helper.
4. **One bad account must not break a list:** catch per-account exceptions in fan-out loops and report them in `errors[]`.
5. **Credentials:** only ever touch them through `get_provider` / `get_storage_provider` / `get_network_provider`, which decrypt in memory. Never log, return, or store them in plaintext.

### Adding a provider or a segment

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for the design rationale. In short:

1. **New segment:** define the ABC + normalised dataclasses in `providers/<segment>_base.py`, implement one adapter per cloud (`providers/<cloud>_<segment>.py`), register them in `providers/__init__.py` (`get_<segment>_provider`), add `services/<segment>_service.py`, `api/<segment>.py` (registered in `app/main.py`), `schemas/<segment>.py`, a frontend page + `api.ts`/`types.ts` entries, mocked tests in `backend/tests/`, and a `docs/<SEGMENT>.md` page.
2. **New cloud within a segment:** implement the existing ABC in a new `providers/<cloud>_<segment>.py` and register it — services and routes need no changes.

### Pull request checklist

- [ ] Backend tests pass (`python -m pytest tests -q`) and frontend builds (`npm run build`)
- [ ] New behaviour has mocked tests (especially tenant-isolation coverage for new routes)
- [ ] No credentials, tokens, or `.env` files committed; no cloud SDK imports outside `app/providers/`
- [ ] README / `docs/` updated if behaviour, endpoints, or setup changed
- [ ] Branch is based on current `main`; PR description explains what changed and how it was tested

## Roadmap

- [ ] Expand provider support to Alibaba Cloud, Huawei Cloud, and Oracle Cloud Infrastructure — [proposed implementation plan](docs/PROVIDER_EXPANSION_PLAN.md)
- [x] Multi-tenancy, auth, credential vault
- [x] Compute Engine segment (AWS EC2 · Azure VM · GCP GCE)
- [x] Storage segment (S3 / Azure Blob / GCS)
- [ ] Networking segment (VPC/VNET, subnets, routes, security groups / NSGs / firewall rules, Shared VPC) — in review: PR #2
- [x] Networking segment (VPC/VNET, subnets, routes, security groups / NSGs / firewall rules, Shared VPC)
- [x] Frontend login gate (password + SAML SSO: Google · Entra ID · Okta · Cisco) protecting all actions
- [ ] Scheduled sync of instance inventory + cost roll-up per tenant
- [ ] Terraform plan/apply preview per segment

## License

Source-available under the [Multi Cloud Manager Licence](LICENSE) — © 2026 Kartik Gurnani. All rights reserved.

Anyone may view, study, and use the code for personal, educational, evaluation, and non-commercial purposes, and may suggest improvements via issues and pull requests. All modifications and any revenue arising from the software or works derived from it belong exclusively to Kartik Gurnani; commercial use, redistribution, or sale requires prior written permission. See [LICENSE](LICENSE) for the full terms.
