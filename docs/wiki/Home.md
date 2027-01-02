# Multi Cloud Manager Wiki

Welcome to the documentation hub for **Multi Cloud Manager**, a multi-tenant control plane for managing cloud resources across AWS, Azure, Google Cloud, OCI, DigitalOcean, Hetzner Cloud, Alibaba Cloud, Baidu AI Cloud, Samsung Cloud Platform (foundation), and Cloudflare.

> This wiki is maintained directly in the repository under `docs/wiki/` so every documentation update is reviewed, versioned, and released alongside code. Use [`_Sidebar.md`](_Sidebar.md) for quick navigation.

## Start here

| Page | Purpose |
|---|---|
| [Getting started](Getting-Started.md) | Prerequisites, Docker & local setup, connecting providers, verification |
| [Architecture and providers](Architecture-and-Providers.md) | Service boundaries, adapter contracts, tenancy, capability matrix |
| [Release notes](Release-Notes.md) | Detailed chronological release notes for merged features & open PRs |
| [Planned feature sets](Planned-Feature-Sets.md) | Phased roadmap across cloud providers, platform services, and security |
| [API reference](API-Reference.md) | Organized catalog of `/api/v1` endpoints and health probes |
| [Security and operations](Security-and-Operations.md) | Tenant isolation, credential vault, SSRF guards, rate limits, CI/CD |

## Core product areas

| Area | Guide |
|---|---|
| Compute | [Compute Engine](../COMPUTE_ENGINE.md) |
| Storage | [Storage](../STORAGE.md) |
| Networking | [Networking](../NETWORKING.md) |
| OCI compute | [OCI Compute](../OCI_COMPUTE.md) |
| DigitalOcean compute | [DigitalOcean Compute](../DIGITALOCEAN_COMPUTE.md) |
| Hetzner Cloud compute | [Hetzner Cloud](../HETZNER_CLOUD.md) |
| Alibaba Cloud ECS | [Alibaba Cloud](../ALIBABA_CLOUD.md) |
| Baidu AI Cloud BCC | [Baidu AI Cloud](../BAIDU_CLOUD.md) |
| Samsung Cloud Platform | [Samsung Cloud Platform](../SAMSUNG_CLOUD_PLATFORM.md) |
| Cloudflare zones and DNS | [Cloudflare Edge inventory](../CLOUDFLARE_EDGE_INVENTORY.md) |
| Fastly CDN Manager | [CDN Manager](../CDN_MANAGER.md) |
| GitHub Control Plane | [GitHub Control Plane](../GITHUB_CONTROL_PLANE.md) |
| SAML SSO | [SAML SSO](../SAML_SSO.md) |
| OAuth2 & Cost Optimization | [OAuth2 and Cost Optimization](../OAUTH2_AND_COST_OPTIMIZATION.md) |
| Session management | [Session timeouts](../SESSION_TIMEOUTS.md) |
| API security | [Security headers](../API_SECURITY_HEADERS.md) |

## Deep-dive references

- [Architecture reference](../ARCHITECTURE.md)
- [Cloud integration roadmap](../CLOUD_INTEGRATION_ROADMAP.md)
- [Cloud provider integration catalog](../CLOUD_PROVIDER_INTEGRATION_CATALOG.md)
- [Provider expansion plan](../PROVIDER_EXPANSION_PLAN.md)
- [Adding a cloud provider](../development/adding-cloud-provider.md)
- [Search and AI access](../SEARCH_AND_AI_ACCESS.md)

## Contribution workflow

1. Search existing issues and pull requests.
2. Use the issue templates for bugs and feature requests.
3. Create a focused branch and pull request.
4. Include unit/contract tests and documentation for behavior changes.
5. Never commit credentials, tenant data, production exports, or unredacted logs.

## Important project boundaries

- All management APIs enforce authentication and tenant authorization on the server.
- Provider capabilities differ; never assume every provider supports every operation.
- Cloudflare Edge inventory and Alibaba Cloud ECS are currently read-only.
- Distributed under a custom source-available license — see [LICENSE](../../LICENSE) before reuse.
