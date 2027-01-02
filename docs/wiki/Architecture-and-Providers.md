# Architecture and Providers

## High-level structure

- `backend/app/api/`: FastAPI routers and HTTP endpoints.
- `backend/app/models/`: SQLAlchemy persistence models.
- `backend/app/providers/`: provider adapters and normalized resource behavior.
- `backend/app/services/`: tenant, account, credential, and domain services.
- `backend/tests/`: automated tests, primarily using mocked provider APIs.
- `frontend/src/`: React and TypeScript application.

The frontend calls the FastAPI API. API handlers authenticate the caller and scope resource access to the caller's tenant. Provider adapters translate vendor-specific SDK responses into common application models.

## Provider capability snapshot

| Provider | Compute | Storage | Networking | Edge inventory |
|---|---:|---:|---:|---:|
| AWS | Yes | Yes | Yes | — |
| Azure | Yes | Yes | Yes | — |
| Google Cloud | Yes | Yes | Yes | — |
| OCI | Yes | Not yet | Not yet | — |
| DigitalOcean | Yes | Not yet | Not yet | — |
| Hetzner Cloud | Yes | Not yet | Not yet | — |
| Cloudflare | — | Not yet | — | Zones and DNS (read-only) |
| Samsung Cloud Platform | Foundation only | Foundation only | Foundation only | — |

Capabilities are not interchangeable. Check the provider adapter and feature-specific documentation before assuming a lifecycle action is available.

## Security and tenancy

- Treat tenant scoping as a server-side invariant, not a frontend filter.
- Keep cloud credentials in the credential vault; never return secrets from APIs.
- Use least-privilege cloud identities and short-lived credentials where supported.
- Record mutating operations in the audit trail.
- Avoid logging authorization headers, cookies, API keys, private keys, or raw service-account documents.

## Adding a provider

1. Define the provider's supported capability surface.
2. Implement the relevant adapter contract in `backend/app/providers/`.
3. Normalize provider resources into existing application schemas.
4. Enforce tenant ownership in service and API layers.
5. Add mocked contract tests for success, empty results, pagination, provider errors, and unauthorized access.
6. Document credentials, permissions, limitations, and lifecycle behavior.
7. Add the provider to connection validation and capability discovery only for implemented features.

## AI and search tooling

The repository includes a root `llms.txt` index and an AI discoverability guide. These help tools navigate the code and documentation; they do not provide an embedded LLM runtime or guarantee that Google, another search engine, or an AI assistant will index the project. See [Search and AI access](../SEARCH_AND_AI_ACCESS.md).
