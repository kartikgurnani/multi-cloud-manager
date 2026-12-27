# Architecture

## Segments
The manager is organised into **segments** (Compute Engine, Storage, Networking, IAM…). Each segment is a vertical slice: `providers/<cloud>.py` adapter methods + `services/<segment>_service.py` + `api/<segment>.py` + a frontend page. Compute Engine is the first segment; adding a segment never touches tenancy, auth, or the credential vault.

## Multi-tenancy
- `tenants` → owns `users`, `cloud_accounts`, `audit_logs` (every row carries `tenant_id`).
- JWT carries `tenant_id` + `role`; FastAPI dependencies resolve the current user and every query is filtered by that tenant. Cross-tenant IDs resolve to `404`, never `403` (no existence leak).
- Roles: `owner` (full, incl. delete tenant resources) > `admin` (manage users/accounts) > `member` (operate) > `viewer` (read-only, enforced by `require_write_role`).
- Registration creates a personal tenant automatically; owners/admins can create further tenants and invite users (`POST /api/tenants/{id}/users`).

## Provider adapters
`providers/base.py` defines `ComputeProvider` (ABC) + `NormalizedInstance`. AWS/Azure/GCP classes implement `test_connection`, `list/get/create`, `start/stop/reboot/delete`. `providers.get_provider(account)` decrypts credentials in memory and instantiates the right adapter. A failing account is isolated — its error is returned in the response `errors[]` while other accounts still list.

## Credential vault
Credentials JSON → Fernet-encrypted (key derived from `SECRET_KEY`) → stored in `cloud_accounts.credentials_encrypted`. API schemas never include credentials. Rotate `SECRET_KEY` ⇒ re-encrypt (planned migration command).

## Adding a provider / segment
1. Implement the ABC in `providers/<name>.py`, register it in `PROVIDERS`.
2. Reuse tenancy/audit from the service layer; add API routes under `/api/<segment>`.
3. Add a frontend page and link it in `App.tsx` nav.
