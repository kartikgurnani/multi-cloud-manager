# Cloud Integration Roadmap

## Purpose
Expand Multi-Cloud Manager through a consistent provider integration model rather than adding one-off cloud-specific code. The roadmap prioritizes broad customer value, operational maturity, security, and maintainability.

## Target provider portfolio

| Priority | Provider / platform | Initial scope |
| --- | --- | --- |
| P0 | AWS, Azure, GCP | Harden existing integrations and preserve compatibility. |
| P1 | Oracle Cloud Infrastructure (OCI) | Account validation, compartments, compute, object storage and networking inventory. |
| P1 | DigitalOcean | Account validation, projects, Droplets, volumes, VPCs and Spaces inventory. |
| P2 | Cloudflare | Account and zone inventory, DNS, CDN, WAF and R2 storage visibility. |
| P2 | IBM Cloud | IAM, resource groups, virtual servers and object storage. |
| P3 | Alibaba Cloud | RAM, ECS, OSS and VPC inventory. |
| P3 | Kubernetes | Cluster, namespace, workload and node inventory; platform integration rather than IaaS. |

## Delivery increments

1. **Provider account foundation:** secure credential onboarding, connection validation, database enum migration and UI selection for OCI, DigitalOcean and Cloudflare. Delivered by the cloud-provider-foundation PR.
2. **OCI compute:** paginated instance inventory, normalized IDs and states, then lifecycle actions after read-only parity tests.
3. **DigitalOcean compute:** Droplet inventory and safe lifecycle actions.
4. **Cloudflare edge foundation:** account/zone inventory, DNS/CDN/WAF configuration visibility and R2 inventory using edge-specific contracts.
5. **Storage and networking:** provider-specific adapters with capability declarations, pagination, throttling handling and contract tests.
6. **IBM Cloud and Alibaba Cloud:** account foundations followed by read-only inventory and separately reviewed write operations.

## Integration requirements

- Reuse tenant-scoped cloud accounts and encrypted credentials.
- Keep provider SDK imports inside provider adapters; do not make vendor calls at module import time.
- Use least-privilege credentials, sanitized errors, bounded timeouts, pagination and rate-limit-aware retries.
- Add contract tests for normalized data, pagination, permission failures, throttling and partial responses.
- Keep unsupported capabilities explicit; never silently approximate provider-specific semantics.
- Add dry-run, approval, audit and rollback design before destructive operations.
- Existing AWS, Azure and GCP behavior must remain unchanged.
