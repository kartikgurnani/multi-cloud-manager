# Getting Started

## Prerequisites

- Git
- Docker and Docker Compose (recommended), or Python 3.12+ and Node.js 18+
- A supported cloud account only when you want to inspect live resources (CI and unit tests use mocks)

## Run with Docker Compose

```bash
git clone https://github.com/kartikgurnani/multi-cloud-manager.git
cd multi-cloud-manager
cp backend/.env.example backend/.env
```

Set a strong, unique `SECRET_KEY` in `backend/.env`. Do not commit `.env` or share its value.

```bash
docker compose up --build
```

Open the frontend at `http://localhost:5173`. The API is available at `http://localhost:8000` and interactive OpenAPI docs at `http://localhost:8000/docs`.

## Local development

Backend:

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload --port 8000
```

Frontend, in a second terminal:

```bash
cd frontend
npm ci
npm run dev
```

## Connect a provider

Sign in, open **Cloud Accounts**, and add a provider using its required credentials. Credentials are encrypted at rest and are never returned by the API.

| Provider | Credential model | Default region hint |
|---|---|---|
| AWS | Access key, secret key, optional session token, region | `us-east-1` |
| Azure | Tenant ID, client ID, client secret, subscription ID | `eastus` |
| Google Cloud | Service-account JSON and project ID | `us-central1` |
| OCI | Tenancy, user, fingerprint, region, inline API signing key | `ap-mumbai-1` |
| DigitalOcean | Personal access token | `blr1` |
| Hetzner Cloud | Project API token | `fsn1` |
| Alibaba Cloud | Access key ID, access key secret, optional STS token | `cn-hangzhou` |
| Baidu AI Cloud | Access key ID, secret access key, optional STS token | `bj` |
| Samsung Cloud Platform | Access key ID, access key secret, optional STS token, environment | `kr-west1` |
| Cloudflare | API token and 32-char hexadecimal account ID | `Global` |

## PostgreSQL migrations

SQLite installations automatically create tables via SQLAlchemy `create_all`. For PostgreSQL deployments, apply additive migrations in `migrations/` before deploying:

- `migrations/20261231_add_cloud_providers.sql`
- `migrations/20270101_add_alibaba_provider.sql`
- `migrations/20270102_add_hetzner_provider.sql`
- `migrations/20270102_add_baidu_provider.sql`
- `migrations/20270103_add_samsung_cloud_provider.sql`

## Verify the installation

```bash
curl http://localhost:8000/health
curl http://localhost:8000/health/live
curl http://localhost:8000/health/ready
```

Run backend tests with `pytest` and build the frontend with `npm run build` from `frontend/`.

## Next steps

- Review [Architecture and providers](Architecture-and-Providers.md).
- Read [Release notes](Release-Notes.md) and [Planned feature sets](Planned-Feature-Sets.md).
- Inspect [API reference](API-Reference.md) and [Security & operations](Security-and-Operations.md).
