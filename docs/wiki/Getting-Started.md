# Getting Started

## Prerequisites

- Git
- Docker and Docker Compose (recommended), or Python 3.10+ and Node.js 18+
- A supported cloud account only when you want to inspect live resources

## Run with Docker Compose

```bash
git clone https://github.com/kartikgurnani/multi-cloud-manager.git
cd multi-cloud-manager
cp backend/.env.example backend/.env
```

Set a strong, unique `SECRET_KEY` in `backend/.env`. Do not commit the file or share its value.

```bash
docker compose up --build
```

Open the frontend at http://localhost:5173. The API is available at http://localhost:8000 and interactive API docs at http://localhost:8000/docs.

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
npm install
npm run dev
```

## Connect a provider

Sign in, open Cloud Accounts, and add a provider using its required credentials. Credentials are encrypted at rest and should never be included in issue reports or logs.

| Provider | Credential model |
|---|---|
| AWS | Access key, secret key, optional session token, region |
| Azure | Tenant, client, client secret, subscription |
| Google Cloud | Service-account JSON and project ID |
| OCI | Tenancy, user, fingerprint, region, API signing key |
| DigitalOcean | Personal access token |
| Cloudflare | API token and account ID |

Use least-privilege provider credentials. Validate connectivity before attempting resource operations.

## Verify the installation

```bash
curl http://localhost:8000/health
curl http://localhost:8000/health/ready
```

Run backend tests from `backend/` with `pytest`, and build the frontend from `frontend/` with `npm run build`.

## Next steps

- Review [Architecture and providers](Architecture-and-Providers.md).
- Read the relevant [feature guides](Home.md#core-product-areas).
- Use the OpenAPI docs at `/docs` to inspect the deployed API contract.
