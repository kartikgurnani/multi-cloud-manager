# Adding a cloud provider

Use this guide when introducing a new provider into Multi-Cloud Manager. The goal is to extend the control plane without leaking provider-specific behavior into API routers or the React frontend.

## 1. Confirm the capability and credential model

Before writing code, document:

- Provider identifier (stable lowercase key) and display name.
- Supported services: compute, storage, networking, edge, or other.
- Authentication mechanism and minimum required permissions.
- Regions, zones, and account/project/subscription identifiers.
- Read-only versus mutating operations.
- Provider API rate limits, pagination, retry behavior, and relevant quotas.
- Which capabilities are unavailable or have materially different semantics.

Request the least-privileged credentials possible. Never add live credentials to fixtures, tests, documentation, or environment examples.

## 2. Implement the existing adapter contract

1. Review the relevant contract in `backend/app/providers/` (for example `base.py`, `storage_base.py`, or `network_base.py`).
2. Add a provider-specific adapter in that directory.
3. Implement the contract's required methods and map results into the existing normalized dataclasses/schemas.
4. Keep SDK construction and provider API calls inside the adapter.
5. Make region selection explicit and handle provider pagination.
6. Raise clear, sanitized errors. Do not return raw SDK exceptions or credential material to callers.
7. Avoid pretending that a provider supports an operation when its API does not.

## 3. Register the adapter

Update the appropriate provider registry in `backend/app/providers/__init__.py` (or the existing registry module if it has been refactored).

- Add the provider key exactly once to the relevant registry.
- Verify that no existing mapping is overwritten.
- Keep compute, storage, and networking capability registries separate where their support differs.
- Add a registry test asserting that the provider key resolves to the expected adapter.
- Do not register a provider in a capability it does not implement.

## 4. Add credentials and account validation

- Extend the cloud-account validation and supported-provider schema in the appropriate existing modules.
- Validate required credential fields before attempting SDK calls.
- Reuse the existing encrypted credential storage and decryption path.
- Ensure credential test values are fake and clearly marked.
- Test invalid credentials, insufficient permissions, and unreachable endpoints.
- Ensure tenant ownership is checked before loading or using a cloud account.

## 5. Add API and UI support only for implemented capabilities

Expose the provider through the existing API/service path. Reuse normalized response schemas and existing authorization dependencies. Add UI choices and capability-aware actions only after the backend path is implemented.

Do not show an enabled action that will fail because the provider adapter is incomplete. Use an explicit unsupported-capability state instead.

## 6. Dependencies and configuration

- Pin or bound the provider SDK version in the backend dependency manifest.
- Add environment variables only when required; document safe defaults in the environment example.
- Keep provider secrets out of frontend build-time variables.
- Review dependency licenses, security advisories, package maintenance, and transitive dependencies.

## 7. Test matrix

At minimum, add tests for:

| Area | Expected coverage |
| --- | --- |
| Registry | Provider key resolves to the correct adapter |
| Normalization | Provider responses map to stable normalized fields |
| Authentication | Valid, invalid, and insufficient-permission credentials |
| Regions | Default region, explicit region, and invalid region |
| Pagination | Multiple pages and empty result sets |
| Errors | Throttling, timeout, not-found, and permission errors |
| Tenant isolation | One tenant cannot access another tenant's cloud account |
| Capabilities | Unsupported operations fail clearly and safely |
| API | Authenticated endpoint contract and validation behavior |

Mock provider network calls in unit tests. Keep live-cloud integration tests opt-in and isolated from the default CI suite.

## 8. Pull request checklist

- [ ] Adapter follows the existing provider contract.
- [ ] Registry entry is correct and does not overwrite another provider.
- [ ] Credential handling reuses the existing encryption boundary.
- [ ] Tenant authorization is enforced.
- [ ] Normalized schemas are reused or deliberately extended.
- [ ] Unsupported capabilities are explicit.
- [ ] Unit tests cover mapping, errors, and authorization.
- [ ] Dependency and environment changes are documented.
- [ ] Backend tests and frontend build pass.
- [ ] No real credentials or sensitive account data are included.
