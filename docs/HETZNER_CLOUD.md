# Hetzner Cloud compute support

This increment adds Hetzner Cloud server inventory and lifecycle actions through the
existing normalized compute contract.

## Account setup

For PostgreSQL deployments, apply [`20270102_add_hetzner_provider.sql`](../migrations/20270102_add_hetzner_provider.sql) before deploying this version. SQLite installations need no separate migration.

Create a Hetzner Cloud API token for the project and store it as the account credential
JSON: `{"token":"YOUR_PROJECT_API_TOKEN"}`. Use the narrowest token permissions that
match the operations enabled in the account. Credentials are encrypted by the existing
tenant-scoped credential vault and are not returned by the API.

The default location is optional. It is used as a fallback when a server response does
not include a location; region filtering compares against the normalized Hetzner
location name (for example, `fsn1` or `nbg1`).

## Supported compute operations

- Validate token access by requesting the first page of server inventory.
- Paginated server inventory and server detail lookup.
- Normalize server ID, name, lifecycle state, location, datacenter, server type,
  public/private IPv4 addresses and labels.
- Start, stop, reboot and delete servers.

## Capability boundaries

Volumes, networks, firewalls, load balancers, primary IPs, Kubernetes, object storage,
images, backups and billing are not implemented by this compute increment. They must
not be represented as supported UI actions until their provider-specific adapters and
tests are delivered. No Hetzner SDK dependency is required; the adapter uses the
existing HTTPX dependency and the official Hetzner Cloud API v1.

## Validation

Tests mock HTTPX and cover pagination, normalized server data, detail lookup and
lifecycle action dispatch. CI does not require a live Hetzner token or billable
resources.
