# Multi-Cloud Manager application scaffold

This document defines the supported application structure and the conventions for extending it. It describes the existing FastAPI + React application; it is not a replacement implementation.

## Architecture at a glance

```text
Browser
  |
  v
React + TypeScript + Vite (frontend/)
  |
  | /api/v1/*
  v
FastAPI application (backend/app/)
  |-- API routers          Request validation and HTTP responses
  |-- service/domain code  Tenant-aware application orchestration
  |-- provider adapters    Cloud SDK/API integration boundary
  |-- models + schemas     Persistence and API data contracts
  |
  v
SQLAlchemy --> PostgreSQL (Docker Compose)
```

The API is the control-plane boundary. The frontend must not call cloud-provider SDKs or hold provider credentials. Cloud-specific behavior belongs behind backend adapters and is selected using a stored cloud account.

## Repository layout

| Path | Responsibility |
| --- | --- |
| `backend/app/main.py` | FastAPI app construction, middleware, router registration, health endpoints |
| `backend/app/config.py` | Environment-backed application settings |
| `backend/app/api/` | HTTP routers; keep handlers thin and validate inputs |
| `backend/app/models/` | SQLAlchemy persistence models |
| `backend/app/schemas/` | Pydantic request/response contracts |
| `backend/app/providers/` | Provider contracts, SDK adapters, and provider selection |
| `backend/app/security.py` and related modules | Authentication and credential protection |
| `backend/tests/` | Backend automated tests |
| `frontend/src/api/ ` | Typed API client and request handling |
| `frontend/src/pages/` | Route/page-level UI |
| `frontend/src/components/` | Reusable UI components |
| `docs/` | Architecture and contributor documentation |
| `.github/workflows/ci.yml` | Pull-request and main-branch CI |

Preserve the existing paths and public API contracts when adding features. If a new domain needs a module, add it alongside the matching existing domain rather than creating a parallel application entry point.

## Backend conventions

1. Add or extend a Pydantic schema for every external request and response.
2. Keep FastAPI routers focused on HTTP concerns. Put multi-step orchestration in a service module when it becomes reusable or complex.
3. Scope every tenant-owned read and write to the authenticated tenant. Never trust a tenant identifier supplied by a client without checking authorization.
4. Use the existing SQLAlchemy session/dependency conventions. Do not create an engine or session per request or per provider operation.
5. Keep provider SDK calls in `backend/app/providers/`; do not import provider SDKs in routers or frontend code.
6. Translate provider-specific results into normalized application schemas before returning them.
7. Add tests for success, invalid input, authorization boundaries, provider errors, and unsupported capabilities.

## Provider adapter boundary

The provider layer exposes shared contracts such as `ComputeProvider`, `StorageProvider`, and `NetworkProvider`. An adapter receives credentials for one cloud account and its default region. Credentials must be decrypted only for the operation that needs them and must never be logged, serialized into API responses, or stored in frontend state.

Provider-specific capabilities are not assumed to be identical. If an operation is unsupported, return a clear capability/validation error; do not silently emulate a destructive operation. Keep provider registration explicit and test that each provider key resolves to the intended adapter.

See [Adding a cloud provider](../development/adding-cloud-provider.md) for the implementation checklist.

## Frontend conventions

- Keep API access in the existing API client modules.
- Use typed request and response shapes; avoid duplicating provider SDK concepts in UI state.
- Render loading, empty, permission-denied, and provider-error states explicitly.
- Do not store cloud credentials in local storage, session storage, URL parameters, or browser logs.
- Keep authentication and tenant context centralized; pages should consume the established application flow.

## Configuration and local development

The repository includes `docker-compose.yml`, backend environment examples, and a Makefile. Use the existing commands:

```bash
# Start the full stack
docker compose up --build

# Or run services separately
make backend
make frontend

# Run backend tests
make test
```

Copy the backend environment example to a local `.env` file and replace development secrets before exposing the service. Never commit real credentials, tokens, private keys, or production connection strings.

## API and compatibility

- Treat `/api/v1` as the documented API contract.
- Existing unversioned `/api` routes are compatibility routes; do not remove or change them without a migration plan.
- Keep liveness (`/health/live`) separate from readiness (`/health/ready`).
- New endpoints should have explicit tags, schemas, authorization, and tests.

## Quality gates for scaffold changes

Before opening a pull request:

- Run backend tests with `make test`.
- Run the frontend production build with `cd frontend && npm ci && npm run build`.
- Check that Docker Compose configuration remains valid.
- Confirm no secrets or local state files were added.
- Document new environment variables and operational behavior.
- Keep changes additive and preserve existing cloud-provider behavior.
