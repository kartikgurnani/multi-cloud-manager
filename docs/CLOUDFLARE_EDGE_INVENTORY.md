# Cloudflare edge inventory

This increment adds a read-only Cloudflare edge view to the Multi-Cloud Manager UI.

## Included

- Tenant-scoped Cloudflare zone listing for a connected account.
- Pagination for zone and DNS record APIs.
- Read-only DNS record inspection, including type, name, content, TTL and proxy status.
- A dedicated Cloudflare Edge dashboard in the frontend.
- Sanitized provider errors and bounded API timeouts.

## Permissions

Use a Cloudflare API token scoped to the target account with only the read permissions
needed for zone and DNS record inspection. The token is stored using the existing
encrypted cloud-account credential vault.

## Deliberate limitations

This increment does not modify DNS records, zone settings, CDN cache, WAF rules, or R2
buckets. Those controls need separate permissions, audit events, approval and rollback
behavior. The current dashboard is read-only by design.
