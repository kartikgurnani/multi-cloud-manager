# Multi Cloud Manager

A multi-tenant control plane for managing cloud infrastructure across **AWS, Azure, and GCP** from a single dashboard.

> **Current release scope:** Compute Engine + Storage + Networking segments — manage VMs, object storage, and networks (incl. Shared VPC) across all three providers, with full tenant isolation.

## Features

- **Native multi-cloud support** — first-class adapters for AWS (EC2, S3, VPC), Azure (VMs, Blob Storage, VNets), and Google Cloud (Compute Engine, Cloud Storage, VPC networks)
- **Multi-tenancy built in** — organisations (tenants), per-tenant users & roles, strict data isolation on every query and API route
- **Credential vault** — cloud credentials encrypted at rest (Fernet/AES) and never returned by the API
- **Unified Compute Engine** — one normalised instance model (`provider`, `region/zone`, `status`, `size`, `public_ip`, tags…) regardless of the underlying cloud
- **Unified Storage** — one normalised bucket/object model across S3, Azure Blob containers, and GCS buckets, with presigned/SAS/signed URLs
- **Unified Networking + Shared VPC** — VPCs/VNets, subnets, routes, and firewall/security-group rules in one model, plus Shared VPC management (GCP host/service projects · AWS RAM sharing · Azure VNet peering)
- **Audit log** — every mutating compute, storage, and network action is recorded per tenant
- **Connection testing** — verify an AWS/Azure/GCP account before saving it
- **Login-protected frontend + SAML SSO** — every dashboard action sits behind a session: email/password (self-registration creates your tenant) or SAML 2.0 SSO via Google Workspace, Microsoft Entra ID, Okta, or Cisco Duo, with just-in-time user provisioning (see [docs/SAML_SSO.md](docs/SAML_SSO.md))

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
| `frontend/` | React + TypeScript + Vite SPA (Login + SAML callback, Compute, Storage & Networking dashboards, Tenants, Cloud Accounts) |
| `docs/` | Architecture, Compute Engine, Storage, Networking & SAML SSO docs |
| `docker-compose.yml` | One-command local stack (Postgres + backend + frontend) |

## Quick start

### Option A — Docker Compose (recommended)

```bash
cp backend/.env.example backend/.env   # set SECRET_KEY + DATABASE_URL
docker compose up --build
# Frontend: http://localhost:5173   Backend: http://localhost:8000/docs
```

### Option B — Local development

```bash
# Backend
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env            # edit SECRET_KEY, DATABASE_URL
uvicorn app.main:app --reload --port 8000

# Frontend (new terminal)
cd frontend
npm install
npm run dev                     # http://localhost:5173
```

The backend defaults to SQLite when `DATABASE_URL` is unset, so it runs with zero infra for a first look. Use Postgres (as in `docker-compose.yml`) for real deployments.

## Using it

0. **Log in** — open the frontend (`http://localhost:5173`). You'll land on the login page; **no dashboard or action is reachable without a session**. Sign in with email/password (`POST /api/auth/login`, or **Create account + tenant** to register), or use an SSO button when your deployment has SAML configured — only IdPs present in the backend env render a button, so password login always works. The header shows how you signed in (`via password` / `via okta` / …). Setup per IdP: [docs/SAML_SSO.md](docs/SAML_SSO.md).
1. **Register** — `POST /api/auth/register` with `{"email": "...", "password": "...", "full_name": "..."}`. A personal tenant is created automatically and you become its `owner`.
2. **Add a cloud account** — `POST /api/cloud-accounts` (scoped to your tenant):
   - **AWS:** `access_key_id`, `secret_access_key`, optional `session_token`, `region`
   - **Azure:** `tenant_id`, `client_id`, `client_secret`, `subscription_id`
   - **GCP:** `service_account_info` (the full service-account JSON), `project_id`
   Credentials are encrypted before storage. Use `POST /api/cloud-accounts/{id}/test` to verify them against the provider.
3. **Open the Compute Engine segment** — the dashboard lists VMs from every account in your tenant. Filter by provider / region / status, search by name or IP, and start, stop, reboot, or delete instances. Every action is written to the audit log.

4. **Open the Storage segment** — browse S3 buckets, Azure Blob containers, and GCS buckets in one view. Create/delete buckets, list objects by prefix, upload text or files, download objects, copy presigned URLs, and delete objects. Storage reuses the same cloud accounts and credential vault — no separate credentials to manage. Details: [docs/STORAGE.md](docs/STORAGE.md).

5. **Open the Networking segment** — browse VPCs/VNets across providers (shared networks are badged), then click **Manage** to work with subnets, routes, and firewall/security-group rules. The **Shared VPC** panel shows host status and attachments and lets you attach/detach a service project (GCP), AWS account (RAM), or remote VNet (Azure peering). Details: [docs/NETWORKING.md](docs/NETWORKING.md).

Full endpoint list: `GET /docs` (Swagger UI) once the backend is running. Segment details: [docs/COMPUTE_ENGINE.md](docs/COMPUTE_ENGINE.md) · [docs/STORAGE.md](docs/STORAGE.md) · [docs/NETWORKING.md](docs/NETWORKING.md).

## Multi-tenancy model

- Every user belongs to exactly one tenant (a user can be invited into others later via the `users` API).
- Every cloud account, compute/storage/network operation, and audit row carries a `tenant_id`.
- The API derives the tenant from the authenticated JWT — clients cannot read or mutate another tenant's data by guessing IDs; cross-tenant access returns `404`.
- Roles: `owner` > `admin` > `member` > `viewer` (viewers are read-only).

## Roadmap

- [x] Multi-tenancy, auth, credential vault
- [x] Compute Engine segment (AWS EC2 · Azure VM · GCP GCE)
- [x] Storage segment (S3 / Azure Blob / GCS)
- [x] Networking segment (VPC/VNET, subnets, routes, security groups / NSGs / firewall rules, Shared VPC)
- [x] Frontend login gate (password + SAML SSO: Google · Entra ID · Okta · Cisco) protecting all actions
- [ ] Scheduled sync of instance inventory + cost roll-up per tenant
- [ ] Terraform plan/apply preview per segment

## License

Source-available under the [Multi Cloud Manager Licence](LICENSE) — © 2026 Kartik Gurnani. All rights reserved.

Anyone may view, study, and use the code for personal, educational, evaluation, and non-commercial purposes, and may suggest improvements via issues and pull requests. All modifications and any revenue arising from the software or works derived from it belong exclusively to Kartik Gurnani; commercial use, redistribution, or sale requires prior written permission. See [LICENSE](LICENSE) for the full terms.
