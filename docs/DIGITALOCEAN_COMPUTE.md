# DigitalOcean compute support

This increment adds DigitalOcean Droplets to the shared compute contract.

## Supported operations

- Paginated Droplet inventory (up to 200 resources per API page).
- Droplet detail lookup.
- Start, stop, reboot and destroy actions.
- Normalization of Droplet status, region, size, public/private IPv4 addresses and tags.

## Credentials

Uses the encrypted DigitalOcean personal access token already stored with the tenant's
cloud account. The token should be scoped to only the read/write Droplet permissions
needed by the actions enabled for the account.

## Capability boundary

Droplet creation, volumes, VPC inventory, load balancers and Spaces object storage are
not part of this increment. The global DigitalOcean API does not use the account's
region as a request endpoint; the optional region filter is applied to normalized
Droplet inventory results.

## Validation

Unit tests mock HTTPX responses and cover pagination, normalization, detail lookup
and lifecycle action dispatch. No live DigitalOcean token is required.
