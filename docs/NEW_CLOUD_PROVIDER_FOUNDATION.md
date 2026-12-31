# New cloud provider foundation

This increment adds Oracle Cloud Infrastructure (OCI), DigitalOcean and Cloudflare to
cloud-account onboarding. It does **not** claim compute, storage or networking resource
inventory for these providers yet; those adapters are separate follow-up increments.

## Initial provider connection support

| Provider | Credential fields | Connection validation | Resource operations in this increment |
| --- | --- | --- | --- |
| OCI | `user`, `fingerprint`, `tenancy`, `region`, and inline `key_content`; optional `pass_phrase` | OCI Identity API validates the configured user | None yet |
| DigitalOcean | `token` (or `access_token`) | `GET /v2/account` | None yet |
| Cloudflare | `api_token`, `account_id` | `GET /client/v4/accounts/{account_id}` | None yet |

Use narrowly scoped credentials. DigitalOcean tokens and Cloudflare API tokens should
have only the account-read permissions required for connection validation. OCI should
use a least-privilege API signing identity. Supply OCI private-key content through the encrypted credential form or a secret-management workflow. Local filesystem key paths are intentionally not accepted. Never commit credentials to source control.

## Database migration

Existing PostgreSQL installations must apply
`migrations/20261231_add_cloud_providers.sql` before deploying this version. The
migration adds values to the existing SQLAlchemy `provider` enum. SQLite test and
local databases are recreated through SQLAlchemy metadata and do not need this step.

## Security and tenant isolation

- Account credentials continue to use the existing encrypted credential vault.
- Account list and create responses do not return credential material.
- Account lookups remain tenant-scoped.
- Provider test failures return sanitized messages rather than SDK response bodies
  that might contain request metadata or credential material.
- Provider calls use a bounded 10-second HTTP timeout for DigitalOcean and Cloudflare.

## Next increments

1. OCI compute inventory and lifecycle operations behind the existing compute contract.
2. DigitalOcean Droplet inventory and lifecycle operations.
3. Cloudflare account/zone, DNS, CDN, WAF and R2 inventory using a dedicated edge
   capability contract (Cloudflare is not an IaaS compute substitute).
4. Provider-specific storage and networking adapters with capability flags and
   contract tests. Do not expose actions until provider semantics and permissions
   are explicitly mapped.
