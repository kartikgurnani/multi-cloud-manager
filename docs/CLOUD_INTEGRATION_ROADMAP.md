# Cloud Integration Roadmap

## Purpose

Expand Multi-Cloud Manager through a consistent provider integration model rather than adding one-off cloud-specific code. The roadmap prioritizes broad customer value, operational maturity, security, and maintainability.

This is a proposed delivery sequence, not a commitment to dates. Each phase should be scheduled only after its entry criteria and dependencies are met.

## Integration principles

- **Common provider contract:** implement capabilities behind shared interfaces for identity, compute, storage, networking, billing/usage, and resource inventory where supported.
- **Capability-aware UX and APIs:** expose provider-specific differences explicitly; do not imply that a feature is supported when an adapter cannot perform it.
- **Least privilege:** document minimum IAM permissions, support read-only credentials where possible, and never persist or return secret values in API responses or logs.
- **Resilience:** use timeouts, bounded retries with jitter, rate limits, pagination, idempotency, and clear handling of provider throttling and partial failures.
- **Testability:** provide adapter contract tests, mocked API tests, and opt-in live smoke tests using dedicated test accounts.
- **Operational visibility:** standardize health, request IDs, audit events, metrics, and provider error normalization.

## Target provider portfolio

| Priority | Provider / platform | Initial scope | Rationale |
| --- | --- | --- | --- |
| P0 | AWS | Harden existing integration | Validate the reference adapter and close capability, security, and reliability gaps. |
| P0 | Microsoft Azure | Harden existing integration | Establish parity for core inventory and compute workflows. |
| P0 | Google Cloud Platform (GCP) | Harden existing integration | Establish parity for core inventory and compute workflows. |
| P1 | Oracle Cloud Infrastructure (OCI) | Identity, compartments, compute, object storage, networking inventory | Adds a major enterprise cloud with a distinct tenancy and compartment model. |
| P1 | DigitalOcean | Projects, droplets, volumes, VPCs, object storage inventory | Provides a simpler provider experience for smaller teams and developers. |
| P2 | IBM Cloud | IAM, resource groups, virtual server and object storage inventory | Extends enterprise and hybrid-cloud coverage. |
| P2 | Cloudflare | Account/zone inventory, DNS, CDN, WAF and R2 storage visibility | Adds edge, security, and storage operations alongside infrastructure clouds. |
| P3 | Alibaba Cloud | RAM, regions, ECS, OSS and VPC inventory | Supports organizations operating workloads in Alibaba Cloud markets. |
| P3 | Kubernetes platforms | Cluster connection, namespaces, workloads and node inventory | Adds a workload orchestration layer; treat as a platform integration, not an IaaS provider. |

Provider ordering should be revisited using customer demand, regional requirements, API maturity, SDK support, and implementation cost.

## Delivery phases

### Phase 0 — Provider foundation and parity

- Audit the current AWS, Azure, and GCP adapters against the shared provider contract.
- Publish a capability matrix for compute, storage, networking, identity, inventory, and cost data.
- Standardize credential validation, secret redaction, pagination, timeout/retry behavior, and normalized errors.
- Add contract tests for every adapter and fixtures for common success, permission-denied, throttling, timeout, and partial-result cases.
- Define a provider onboarding checklist and a versioned adapter interface.

**Exit criteria:** existing providers pass the same contract suite; unsupported capabilities are explicit; secrets are absent from logs and API responses.

### Phase 1 — OCI and DigitalOcean

For each provider, deliver in small increments:
1. Secure credential onboarding and connection validation.
2. Region/project/compartment discovery and read-only resource inventory.
3. Compute and storage inventory with normalized resource identifiers.
4. Network inventory and resource relationship mapping.
5. Provider-specific documentation, dashboards, and contract tests.

**Exit criteria:** users can connect, validate, list supported resources, handle revoked credentials and throttling safely, and disconnect without leaving credentials behind.

### Phase 2 — IBM Cloud and Cloudflare

- Add IBM Cloud resource-group and IAM-aware inventory, then compute and object storage.
- Add Cloudflare account and zone discovery, DNS/CDN/security configuration visibility, and R2 bucket inventory.
- Keep configuration-changing operations disabled until permission scopes, auditability, and rollback behavior are reviewed.
- Distinguish global edge resources from region-scoped infrastructure resources in the data model.

**Exit criteria:** read-only use cases are stable; capability flags and audit events are consistent; provider-specific limits are documented.

### Phase 3 — Alibaba Cloud and Kubernetes

- Add Alibaba Cloud RAM-scoped access and ECS, OSS, and VPC inventory.
- Add Kubernetes cluster registration with explicit context/credential handling.
- Inventory namespaces, nodes, workloads, and services; define how cluster resources relate to underlying cloud resources.
- Evaluate managed Kubernetes integrations (EKS, AKS, GKE) after the generic cluster contract is proven.

**Exit criteria:** tenant isolation, credential lifecycle, pagination, and high-cardinality inventory performance are validated.

### Phase 4 — Advanced capabilities

- Cost and usage ingestion with normalized currencies, billing periods, and source timestamps.
- Resource relationship graph and cross-cloud search.
- Policy/compliance checks mapped to provider-native controls.
- Event-driven inventory refresh where provider APIs support it, with scheduled reconciliation as a fallback.
- Carefully gated write operations such as tagging, start/stop, and policy remediation, each with dry-run, approval, audit, and rollback design.

## Standard integration checklist

Every new provider pull request should include:

- [ ] Provider adapter implementing the shared contract.
- [ ] Explicit capability declarations and unsupported-operation behavior.
- [ ] Secure credential schema, validation, rotation/revocation guidance, and secret redaction.
- [ ] Least-privilege IAM/RBAC setup documentation.
- [ ] Region, project, account, or compartment discovery as applicable.
- [ ] Pagination, throttling, timeout, retry, and partial-failure handling.
- [ ] Normalized resource identifiers, timestamps, status, and error model.
- [ ] Unit tests and provider contract tests; live tests are opt-in and isolated.
- [ ] API and UI coverage, including empty states and permission errors.
- [ ] Health/metrics/audit instrumentation and operator runbook.
- [ ] Documentation of quotas, known gaps, and provider-specific behavior.

## Cross-cutting work required before broad rollout

1. **Tenant isolation:** ensure credentials, jobs, cached inventory, and provider resources are scoped to the authenticated tenant.
2. **Secret management:** encrypt credentials at rest, restrict access, support rotation, and redact tokens from logs/traces.
3. **Async ingestion:** use bounded background jobs for large inventories; expose job status and safe retry semantics.
4. **Rate limiting:** apply provider-aware concurrency and request budgets to avoid throttling and noisy-neighbor effects.
5. **Data model:** use stable provider/resource identifiers and retain source account, region, and collection timestamp.
6. **Observability:** capture provider latency, error rates, throttling, sync freshness, and job outcomes without recording secrets.
7. **Security and governance:** threat-model each adapter, review SDK dependencies, and audit all configuration-changing operations.

## Suggested success measures

- 100% of provider adapters pass the shared contract suite.
- No cross-tenant access to credentials, jobs, or inventory in isolation tests.
- Provider credentials and tokens are never present in application logs or API payloads.
- Inventory sync success rate, freshness, latency, and throttling are measured per provider.
- Each provider documents supported capabilities and known limitations.
- New adapters can be added without changing unrelated provider implementations.

## Open decisions

- Which providers are required by the first target customers and deployment regions?
- Should cost management use provider billing exports/APIs directly or a normalized ingestion pipeline?
- Which secret store and encryption/key-rotation approach should be the platform standard?
- Should Kubernetes be delivered as a separate integration category and navigation area?
- Which write operations, if any, are in scope for the first production release?

## Maintenance

Review this roadmap quarterly and after significant customer-demand, provider API, security, or architecture changes. Track implementation as separate provider-specific issues and pull requests so each integration can be reviewed and released independently.


## Cloud provider delivery increments

The initial provider-account foundation for OCI, DigitalOcean and Cloudflare is delivered in
the cloud-provider-foundation PR. It adds encrypted credential onboarding and account
connection validation; it does not yet claim compute, storage or networking inventory.

Next increments:

1. **OCI compute:** paginated instance inventory and normalized states, followed by separately tested lifecycle actions.
2. **DigitalOcean compute:** Droplet inventory and safe lifecycle actions.
3. **Cloudflare edge:** account/zone inventory, DNS/CDN/WAF configuration visibility and R2 inventory using edge-specific contracts.
4. **Storage and networking:** provider-specific adapters with capability declarations, pagination, throttling handling and contract tests.
5. **IBM Cloud and Alibaba Cloud:** account foundations followed by read-only inventory and separately reviewed write operations.

Every increment must preserve tenant isolation, encrypted credentials, least-privilege access,
sanitized errors, bounded timeouts, auditability and existing AWS/Azure/GCP behavior.
Unsupported provider capabilities must remain explicit rather than being approximated.


## Global provider catalogue and issue tracking

The provider-by-provider planning index is maintained in [`docs/CLOUD_PROVIDER_INTEGRATION_CATALOG.md`](./CLOUD_PROVIDER_INTEGRATION_CATALOG.md). It contains a dedicated section and detailed tracking issue for every newly scoped provider, including Akamai Connected Cloud (Linode), GPU clouds, regional/sovereign providers and application platforms. Each issue must pass the signup/API/product validation gate before implementation is committed. Existing AWS, Azure, GCP, OCI, DigitalOcean and Cloudflare integrations remain in place; Alibaba Cloud account foundation is already delivered and its issue tracks subsequent service inventory.
