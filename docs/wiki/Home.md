# Multi Cloud Manager Wiki

Welcome to the documentation hub for Multi Cloud Manager, a multi-tenant control plane for managing cloud resources across AWS, Azure, Google Cloud, OCI, DigitalOcean, Hetzner Cloud, and Cloudflare.

> This wiki is maintained in the main repository under `docs/wiki/` so documentation changes are reviewed, versioned, and released with code. GitHub's separate Wiki feature is not required.

## Start here

- [Getting started](Getting-Started.md) — prerequisites, local setup, first login, and connecting providers.
- [Architecture and providers](Architecture-and-Providers.md) — service boundaries, adapters, tenancy, and provider capability overview.
- [Search and AI access](../SEARCH_AND_AI_ACCESS.md) — Google and other search-engine discoverability, AI crawlers, and repository-reading workflows.
- [Architecture reference](../ARCHITECTURE.md)
- [Cloud integration roadmap](../CLOUD_INTEGRATION_ROADMAP.md)
- [Provider expansion plan](../PROVIDER_EXPANSION_PLAN.md)

## Core product areas

| Area | Guide |
|---|---|
| Compute | [Compute Engine](../COMPUTE_ENGINE.md) |
| Storage | [Storage](../STORAGE.md) |
| Networking | [Networking](../NETWORKING.md) |
| OCI compute | [OCI Compute](../OCI_COMPUTE.md) |
| DigitalOcean compute | [DigitalOcean Compute](../DIGITALOCEAN_COMPUTE.md) |
| Hetzner Cloud compute | [Hetzner Cloud](../HETZNER_CLOUD.md) |
| Cloudflare zones and DNS | [Cloudflare Edge inventory](../CLOUDFLARE_EDGE_INVENTORY.md) |
| SAML SSO | [SAML SSO](../SAML_SSO.md) |
| Session management | [Session timeouts](../SESSION_TIMEOUTS.md) |
| API security | [Security headers](../API_SECURITY_HEADERS.md) |

## Contribution workflow

1. Search existing issues and pull requests.
2. Use the issue templates for bugs and feature requests.
3. Create a focused branch and pull request.
4. Include tests and documentation for behavior changes.
5. Never commit credentials, tenant data, production exports, or unredacted logs.

## Important project boundaries

- All management APIs must enforce authentication and tenant authorization on the server.
- Provider capabilities differ; do not assume every provider supports every operation.
- Cloudflare Edge inventory is read-only in the current implementation.
- The repository is public but distributed under a custom source-available license. Read [LICENSE](../../LICENSE) before reuse.
