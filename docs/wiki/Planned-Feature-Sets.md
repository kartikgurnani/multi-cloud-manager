# Planned Feature Sets

This page tracks planned capabilities across cloud providers, security/fraud services, support operations, and core control-plane infrastructure. It complements [`docs/CLOUD_INTEGRATION_ROADMAP.md`](../CLOUD_INTEGRATION_ROADMAP.md) and [`docs/CLOUD_PROVIDER_INTEGRATION_CATALOG.md`](../CLOUD_PROVIDER_INTEGRATION_CATALOG.md).

> Ordering reflects priority and architectural dependencies, not fixed delivery dates.

---

## 1. Platform Services & Operations

### Support & Case Management (Phase 2+)
- **Phase 1 (In review — [PR #213](https://github.com/kartikgurnani/multi-cloud-manager/pull/213))**: Tenant-isolated case CRUD, threaded comments, status/severity/provider filters, summary stats, and manual `external_case_id` linking.
- **Phase 2 (Planned)**:
  - Automated two-way sync with **AWS Support API**, **Google Cloud Customer Care (Cloud Support API)**, **Azure Support REST API**, and **Baidu Cloud ticket APIs**.
  - SLA timer tracking, escalation alerts, and webhook/email notifications on status changes.
  - Role-based internal vs. customer-visible comment filtering (`is_internal` enforcement).
  - Case attachment uploads stored in encrypted tenant-scoped object storage.

### Fraud Defense & Edge Security (Phase 2+)
- **Phase 1 (In review — [PR #221](https://github.com/kartikgurnani/multi-cloud-manager/pull/221))**: GCP Fraud Defense (reCAPTCHA Enterprise) site-key discovery, token risk assessments, project-scoped feedback annotations, and key metrics.
- **Phase 2 (Planned)**:
  - Site-key creation, rotation, and domain-allowlist management with audit logging.
  - Account Defender and transaction-fraud risk signal surfaces.
  - Automated threshold-based alerting and integration with Support Cases for high-risk incident triage.
  - Multi-cloud WAF/bot-defense unification (Cloudflare Bot Management, AWS WAF, Azure WAF).

### Cost Optimization & FinOps
- Normalized multi-cloud billing and usage ingestion with currency conversion, billing periods, and source timestamps.
- Automated idle-resource detection across EC2, Azure VMs, GCE, Hetzner, DigitalOcean, Alibaba ECS, and Baidu BCC.
- Budget alerts and anomaly detection dashboards per tenant and cloud account.

### Governance, Search & Automation
- Cross-cloud resource relationship graph (instances ↔ subnets ↔ VPCs ↔ firewalls ↔ storage buckets).
- Policy and compliance rule evaluation mapped to CIS benchmarks and provider-native controls.
- Event-driven inventory refresh (webhooks / cloud audit streams) with scheduled reconciliation fallback.
- Gated write operations (bulk tagging, scheduled start/stop, remediation) with dry-run, approval workflow, audit trail, and rollback design.

---

## 2. Cloud Provider Expansion Roadmap

| Priority | Provider | Current State | Planned Next Feature Set |
|---|---|---|---|
| **P0** | **AWS** | Compute, Storage, Networking | Cost ingestion, Support API sync, WAF/Security Hub inventory, contract-test parity |
| **P0** | **Azure** | Compute, Storage, Networking | Azure Monitor metrics, Support API sync, Defender/WAF posture |
| **P0** | **Google Cloud (GCP)** | Compute, Storage, Networking + Fraud Defense ([PR #221](https://github.com/kartikgurnani/multi-cloud-manager/pull/221)) | Cloud Support API sync, Armor WAF posture, reCAPTCHA key lifecycle & Account Defender |
| **P1** | **Baidu AI Cloud (BCE)** | BCC compute + lifecycle + connection validation | BOS object storage, VPC networking, CCE Kubernetes, AI service inventory (tracking [#101](https://github.com/kartikgurnani/multi-cloud-manager/issues/101)) |
| **P1** | **Alibaba Cloud** | Read-only ECS inventory | Opt-in ECS lifecycle actions, OSS object storage, VPC networking, ACK Kubernetes |
| **P1** | **Hetzner Cloud** | Compute inventory + lifecycle | Volumes, Networks, Firewalls, Load Balancers, Primary IPs, Object Storage |
| **P1** | **OCI** | Compute inventory + lifecycle | Compartment discovery, Object Storage, VCN Networking |
| **P1** | **DigitalOcean** | Compute inventory + lifecycle | Projects, Volumes, VPCs, Spaces Object Storage, App Platform |
| **P2** | **Samsung Cloud Platform** | Foundation + client scaffold | Virtual Server compute inventory, Object Storage, VPC networking |
| **P2** | **Cloudflare** | Zones & DNS (read-only) | R2 Storage, Workers overview, WAF / Bot Management rules |
| **P2** | **IBM Cloud** | Planned | IAM, Resource Groups, Virtual Servers, Cloud Object Storage |
| **P3** | **Kubernetes Platforms** | Planned | Generic cluster registration, namespaces, nodes, workloads, EKS/AKS/GKE mapping |
| **P3** | **Regional Providers** | Tracked in [Catalog](../CLOUD_PROVIDER_INTEGRATION_CATALOG.md) | China Unicom Cloud ([#102](https://github.com/kartikgurnani/multi-cloud-manager/issues/102)), Kingsoft Cloud ([#103](https://github.com/kartikgurnani/multi-cloud-manager/issues/103)), KT Cloud, and others |

---

## 3. Cross-Cutting Engineering Initiatives

1. **Async worker execution**: Expand `/api/v1/jobs` with a background worker queue for large multi-region inventory syncs and retries with exponential backoff + jitter.
2. **Provider-aware rate limiting**: Enforce per-account request budgets and bounded concurrency to prevent upstream throttling and noisy-neighbor effects.
3. **Observability**: Standardize structured logs, correlation/request IDs, sync freshness timestamps, and per-provider latency/error metrics (always secret-redacted).
4. **Live smoke-test harness**: Maintain opt-in integration tests against isolated disposable cloud accounts, separate from the mocked default CI suite.
5. **OpenAPI contract governance**: Automate breaking-change checks on `/api/v1` schemas in CI.
