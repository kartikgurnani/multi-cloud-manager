# Cloud Provider Integration Catalogue

This catalogue is the provider-by-provider planning index for Multi-Cloud Manager. Each provider has an independent GitHub issue with detailed discovery, implementation, security, testing, documentation and acceptance criteria. Provider issues are intentionally separate so integrations can ship incrementally without coupling unrelated adapters.

> **Important qualification:** inclusion in this catalogue does not assert that public signup is available in every country, that a provider exposes a self-service API, or that every candidate service is currently offered. The first issue phase must verify official product identity, signup eligibility, API documentation, API access requirements, regions, service availability and account prerequisites. Managed-service, partner, connectivity and colocation providers must not be represented as public IaaS unless verified.

## Existing provider coverage

The repository already has AWS, Microsoft Azure, Google Cloud, Oracle Cloud Infrastructure, DigitalOcean and Cloudflare integration work. Preserve these implementations and their shared adapter/credential contracts. Alibaba Cloud account foundation has also merged; its new issue is for follow-up service inventory and capability work, not duplicate account onboarding. Akamai Connected Cloud is a distinct provider from Cloudflare.

## Delivery principles

1. Verify official API docs and account eligibility before coding; use official documentation as the authority.
2. Implement provider-specific adapters behind shared contracts and capability flags.
3. Prefer least-privilege, read-only inventory first; only add write operations after authorization, idempotency, audit, rollback and cost/safety review.
4. Reuse encrypted credentials; redact secrets; enforce tenant isolation across credentials, caches, jobs, inventory and actions.
5. Handle pagination, throttling, bounded concurrency, timeouts, retries, revoked credentials and partial failures.
6. Mock provider APIs in CI. Live tests must be opt-in and use isolated accounts with controlled spend.
7. Update the status and PR links in this catalogue as each provider increment is delivered.

## Provider integration sections

### IBM Cloud
- **Category:** Enterprise
- **Planned scope:** IAM, resource groups, VPC, virtual servers, bare metal, object storage, Kubernetes and billing.
- **Tracking issue:** [#97 — IBM Cloud integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/97)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### Alibaba Cloud
- **Category:** Hyperscale / Asia
- **Planned scope:** Existing account foundation; follow-up ECS inventory/lifecycle, OSS, VPC/vSwitch, security groups, ACK and billing.
- **Tracking issue:** [#98 — Alibaba Cloud integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/98)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### Huawei Cloud
- **Category:** Hyperscale / Asia
- **Planned scope:** IAM, regions, ECS, OBS, VPC/subnets, security groups, ELB, CCE and billing.
- **Tracking issue:** [#99 — Huawei Cloud integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/99)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### Tencent Cloud
- **Category:** Hyperscale / Asia
- **Planned scope:** CAM, regions, CVM, COS, VPC/subnets, security groups, CLB, TKE and billing.
- **Tracking issue:** [#100 — Tencent Cloud integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/100)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### Baidu AI Cloud
- **Category:** Hyperscale / AI
- **Planned scope:** BCC, BOS, VPC, Kubernetes and AI services; validate public API coverage.
- **Tracking issue:** [#101 — Baidu AI Cloud integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/101)
- **Implementation status:** BCC compute inventory, connection validation, and lifecycle actions implemented (see [BAIDU_CLOUD.md](BAIDU_CLOUD.md)). BOS, VPC, Kubernetes, and AI services remain planned under #101.

### China Unicom Cloud
- **Category:** Regional / telecom
- **Planned scope:** Tenant, regions, compute, object storage, network and managed Kubernetes; verify API/signup.
- **Tracking issue:** [#102 — China Unicom Cloud integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/102)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### Kingsoft Cloud
- **Category:** Regional / China
- **Planned scope:** KEC, KS3, VPC, load balancing, Kubernetes and IAM.
- **Tracking issue:** [#103 — Kingsoft Cloud integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/103)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### KT Cloud
- **Category:** Regional / telecom
- **Planned scope:** Account, zones, server, storage, network, Kubernetes and billing.
- **Tracking issue:** [#104 — KT Cloud integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/104)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### Vultr
- **Category:** Developer IaaS
- **Planned scope:** Instances, regions, block/object storage, VPC, firewalls, load balancers, Kubernetes, DNS and billing.
- **Tracking issue:** [#105 — Vultr integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/105)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### Hetzner Cloud
- **Category:** Developer IaaS
- **Planned scope:** Projects, locations, servers, volumes, networks, firewalls, load balancers and IPs.
- **Tracking issue:** [#84 — Hetzner Cloud integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/84)
- **Implementation status:** Compute inventory and server lifecycle adapter implemented in the linked PR; volumes, networks, firewalls, load balancers, IPs and pricing remain planned.

### OVHcloud
- **Category:** European hyperscaler
- **Planned scope:** IAM, projects, regions, instances, volumes, object storage, networks and Kubernetes.
- **Tracking issue:** [#107 — OVHcloud integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/107)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### Scaleway
- **Category:** European developer cloud
- **Planned scope:** Organizations, projects, zones, instances, storage, VPC, security groups and Kubernetes.
- **Tracking issue:** [#108 — Scaleway integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/108)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### IONOS Cloud
- **Category:** European enterprise
- **Planned scope:** Data centres, servers, volumes, LANs, firewalls, load balancers and Kubernetes.
- **Tracking issue:** [#109 — IONOS Cloud integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/109)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### Leaseweb
- **Category:** Hosting / IaaS
- **Planned scope:** Cloud/dedicated servers, networks, IPs, storage, firewall and billing.
- **Tracking issue:** [#110 — Leaseweb integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/110)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### UpCloud
- **Category:** Developer IaaS
- **Planned scope:** Servers, zones, storage, networks, firewalls, load balancers and Kubernetes.
- **Tracking issue:** [#111 — UpCloud integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/111)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### Exoscale
- **Category:** European IaaS
- **Planned scope:** IAM, zones, compute, block/object storage, private networks, security groups and SKS.
- **Tracking issue:** [#112 — Exoscale integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/112)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### Civo
- **Category:** Kubernetes / developer
- **Planned scope:** Kubernetes, instances, volumes, networks, firewalls, load balancers and object storage.
- **Tracking issue:** [#113 — Civo integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/113)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### Aruba Cloud
- **Category:** European regional
- **Planned scope:** VPS/cloud servers, locations, storage, networks, snapshots and billing; verify API.
- **Tracking issue:** [#114 — Aruba Cloud integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/114)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### Gcore
- **Category:** Edge / cloud / GPU
- **Planned scope:** Instances, GPU, regions, storage, CDN, DNS, WAF and load balancing.
- **Tracking issue:** [#115 — Gcore integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/115)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### CloudSigma
- **Category:** IaaS
- **Planned scope:** Cloud servers, drives, networks, firewall, locations and billing.
- **Tracking issue:** [#116 — CloudSigma integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/116)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### CloudFerro
- **Category:** European sovereign / research
- **Planned scope:** OpenStack identity, compute, volumes, object storage, networks and quotas.
- **Tracking issue:** [#117 — CloudFerro integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/117)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### Brightbox
- **Category:** UK IaaS
- **Planned scope:** Cloud servers, zones, cloud IPs, load balancers, firewall groups and storage.
- **Tracking issue:** [#118 — Brightbox integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/118)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### Mythic Beasts
- **Category:** UK hosting / cloud
- **Planned scope:** Cloud servers, DNS, IPs, storage; assess API and self-service scope.
- **Tracking issue:** [#119 — Mythic Beasts integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/119)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### STACKIT
- **Category:** European sovereign
- **Planned scope:** IAM, projects, regions, compute, object storage, networks, Kubernetes and key management.
- **Tracking issue:** [#120 — STACKIT integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/120)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### T-Systems Cloud
- **Category:** Managed / sovereign
- **Planned scope:** Tenant, identity, compute, storage, network and Kubernetes; define product/API boundaries.
- **Tracking issue:** [#121 — T-Systems Cloud integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/121)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### Cloud Temple
- **Category:** French sovereign
- **Planned scope:** OpenStack-compatible compute, storage, network, Kubernetes, IAM and audit.
- **Tracking issue:** [#122 — Cloud Temple integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/122)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### OUTSCALE
- **Category:** French sovereign
- **Planned scope:** API/IAM, regions, instances, volumes, networks, security groups and object storage.
- **Tracking issue:** [#123 — OUTSCALE integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/123)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### S3NS
- **Category:** French sovereign
- **Planned scope:** Validate API, regions, IAM, compute, storage, network and compliance metadata.
- **Tracking issue:** [#124 — S3NS integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/124)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### Bleu
- **Category:** French sovereign
- **Planned scope:** Validate Azure-based service/API surface, tenant onboarding and data residency.
- **Tracking issue:** [#125 — Bleu integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/125)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### NumSpot
- **Category:** French sovereign
- **Planned scope:** Tenant/IAM, compute, storage, network, Kubernetes and sovereign controls.
- **Tracking issue:** [#126 — NumSpot integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/126)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### Cleura
- **Category:** Nordic cloud
- **Planned scope:** OpenStack identity, projects, compute, volumes, object storage, networks and Kubernetes.
- **Tracking issue:** [#127 — Cleura integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/127)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### Infomaniak
- **Category:** Swiss cloud
- **Planned scope:** Public Cloud instances, regions, storage, networks, API/CLI and billing.
- **Tracking issue:** [#128 — Infomaniak integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/128)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### Leaf Cloud
- **Category:** European cloud
- **Planned scope:** OpenStack-compatible identity, compute, storage, network, regions and quotas.
- **Tracking issue:** [#129 — Leaf Cloud integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/129)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### Clever Cloud
- **Category:** PaaS
- **Planned scope:** Applications, deployments, add-ons, environments, logs, metrics and scaling.
- **Tracking issue:** [#130 — Clever Cloud integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/130)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### Catalyst Cloud
- **Category:** New Zealand cloud
- **Planned scope:** OpenStack identity, compute, volumes, object storage, networks and Kubernetes.
- **Tracking issue:** [#131 — Catalyst Cloud integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/131)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### Naver Cloud Platform
- **Category:** Korean hyperscaler
- **Planned scope:** IAM, regions, servers, storage, VPC, firewall, load balancer and Kubernetes.
- **Tracking issue:** [#132 — Naver Cloud Platform integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/132)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### Kakao Cloud
- **Category:** Korean cloud
- **Planned scope:** Projects, IAM, compute, storage, VPC, Kubernetes, monitoring and usage.
- **Tracking issue:** [#133 — Kakao Cloud integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/133)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### NTT Cloud
- **Category:** Japan enterprise
- **Planned scope:** Identify current NTT cloud product/API; tenant, compute, storage, network and IAM.
- **Tracking issue:** [#134 — NTT Cloud integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/134)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### Fujitsu Cloud
- **Category:** Japan enterprise
- **Planned scope:** Public cloud product/API, regions, compute, storage, network, IAM and managed services.
- **Tracking issue:** [#135 — Fujitsu Cloud integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/135)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### NEC Cloud
- **Category:** Japan enterprise
- **Planned scope:** Public cloud/API products, tenant onboarding, compute, storage, network and security.
- **Tracking issue:** [#136 — NEC Cloud integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/136)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### Sakura Cloud
- **Category:** Japan developer
- **Planned scope:** Zones, servers, disks, archives, networks, routers, firewalls and load balancers.
- **Tracking issue:** [#137 — Sakura Cloud integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/137)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### IIJ GIO
- **Category:** Japan enterprise
- **Planned scope:** Tenant, service catalogue, compute, storage, networks, IAM and billing; validate API.
- **Tracking issue:** [#138 — IIJ GIO integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/138)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### NHN Cloud
- **Category:** Korean cloud
- **Planned scope:** IAM, regions, instances, storage, VPC, security groups and Kubernetes.
- **Tracking issue:** [#139 — NHN Cloud integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/139)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### E2E Networks
- **Category:** India cloud / GPU
- **Planned scope:** GPU/CPU instances, regions, networks, storage, images, SSH keys and billing.
- **Tracking issue:** [#140 — E2E Networks integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/140)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### Yotta Cloud
- **Category:** India enterprise
- **Planned scope:** Shakti compute, storage, networking, Kubernetes, IAM and data residency.
- **Tracking issue:** [#141 — Yotta Cloud integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/141)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### CtrlS Cloud
- **Category:** India enterprise
- **Planned scope:** Tenant, compute, storage, network, security, backup and monitoring.
- **Tracking issue:** [#142 — CtrlS Cloud integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/142)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### Tata Communications IZO Cloud
- **Category:** India / global enterprise
- **Planned scope:** Cloud zones, compute, storage, network, identity, managed services and billing.
- **Tracking issue:** [#143 — Tata Communications IZO Cloud integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/143)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### NTT DATA India
- **Category:** India managed cloud
- **Planned scope:** Product-specific control plane/API, tenant, inventory, compute, storage and operations.
- **Tracking issue:** [#144 — NTT DATA India integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/144)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### Sify Cloud
- **Category:** India enterprise
- **Planned scope:** Compute, storage, network, security, backup, Kubernetes and tenant.
- **Tracking issue:** [#145 — Sify Cloud integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/145)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### Aptira
- **Category:** Australia / OpenStack
- **Planned scope:** OpenStack identity, compute, volumes, object storage, networks and quotas.
- **Tracking issue:** [#146 — Aptira integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/146)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### Macquarie Cloud Services
- **Category:** Australia managed cloud
- **Planned scope:** Product/API discovery, tenant, compute, storage, network, backup, security and monitoring.
- **Tracking issue:** [#147 — Macquarie Cloud Services integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/147)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### e& enterprise Cloud
- **Category:** UAE enterprise
- **Planned scope:** Tenant, IAM, compute, storage, network, Kubernetes and data residency.
- **Tracking issue:** [#148 — e& enterprise Cloud integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/148)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### G42 Cloud
- **Category:** UAE sovereign / AI
- **Planned scope:** Tenant, AI/GPU compute, storage, network, Kubernetes, identity and compliance.
- **Tracking issue:** [#149 — G42 Cloud integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/149)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### du Cloud
- **Category:** UAE telecom
- **Planned scope:** Tenant, compute, storage, network, security, backup and API onboarding.
- **Tracking issue:** [#150 — du Cloud integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/150)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### stc Cloud
- **Category:** Saudi regional
- **Planned scope:** Tenant, regions, compute, storage, network, Kubernetes, IAM and billing.
- **Tracking issue:** [#151 — stc Cloud integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/151)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### solutions by stc
- **Category:** Saudi managed cloud
- **Planned scope:** Product/API boundaries, tenant, infrastructure inventory, compute, storage and network.
- **Tracking issue:** [#152 — solutions by stc integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/152)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### CNTXT
- **Category:** Saudi cloud partner ecosystem
- **Planned scope:** Classify partner vs first-party platform; only integrate first-party APIs if exposed.
- **Tracking issue:** [#153 — CNTXT integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/153)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### Beyon Solutions
- **Category:** Bahrain regional
- **Planned scope:** Tenant, compute, storage, networking, identity and service catalogue.
- **Tracking issue:** [#154 — Beyon Solutions integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/154)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### Ooredoo Cloud
- **Category:** Qatar / telecom
- **Planned scope:** Tenant, compute, storage, network, Kubernetes, IAM and billing.
- **Tracking issue:** [#155 — Ooredoo Cloud integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/155)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### Moro Hub
- **Category:** UAE digital cloud
- **Planned scope:** Tenant, compute, storage, network, managed services and data residency.
- **Tracking issue:** [#156 — Moro Hub integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/156)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### Liquid Intelligent Technologies
- **Category:** Africa regional
- **Planned scope:** Cloud regions, compute, storage, network, IAM and connectivity.
- **Tracking issue:** [#157 — Liquid Intelligent Technologies integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/157)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### Africa Data Centres
- **Category:** Africa data centre ecosystem
- **Planned scope:** Verify public IaaS control plane; separate colocation/connectivity if no IaaS API.
- **Tracking issue:** [#158 — Africa Data Centres integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/158)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### MTN Business Cloud
- **Category:** Africa telecom
- **Planned scope:** Country-specific tenant, service catalogue, compute, storage, network and IAM.
- **Tracking issue:** [#159 — MTN Business Cloud integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/159)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### Open Access Data Centres
- **Category:** Africa data centre ecosystem
- **Planned scope:** Validate cloud control-plane availability; do not treat colocation as IaaS.
- **Tracking issue:** [#160 — Open Access Data Centres integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/160)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### Rackspace Technology
- **Category:** Managed cloud
- **Planned scope:** Customer accounts, platform inventory, compute/storage/network, support and billing APIs.
- **Tracking issue:** [#161 — Rackspace Technology integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/161)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### Equinix Metal
- **Category:** Bare metal cloud
- **Planned scope:** Projects, facilities, servers, VLANs, IPs, BGP and billing; verify current availability.
- **Tracking issue:** [#162 — Equinix Metal integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/162)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### PhoenixNAP
- **Category:** Bare metal / IaaS
- **Planned scope:** Instances, bare metal, locations, networks, IPs, storage and firewall.
- **Tracking issue:** [#163 — PhoenixNAP integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/163)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### Aptum
- **Category:** Canada managed cloud
- **Planned scope:** Tenant, compute, storage, network, backup, security and billing.
- **Tracking issue:** [#164 — Aptum integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/164)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### TIVIT
- **Category:** Brazil managed cloud
- **Planned scope:** Tenant, compute, storage, network, managed services and identity.
- **Tracking issue:** [#165 — TIVIT integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/165)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### UOL Cloud
- **Category:** Brazil cloud
- **Planned scope:** Account, compute, storage, networking, managed database and API/SDK.
- **Tracking issue:** [#166 — UOL Cloud integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/166)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### Lumen Cloud
- **Category:** Americas enterprise
- **Planned scope:** Validate current portfolio/API; inventory compute, storage, network and managed services.
- **Tracking issue:** [#167 — Lumen Cloud integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/167)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### KIO Networks
- **Category:** Mexico / LatAm
- **Planned scope:** Tenant, regions, compute, storage, network, IAM and managed services.
- **Tracking issue:** [#168 — KIO Networks integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/168)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### Cirion Technologies
- **Category:** Latin America cloud/network
- **Planned scope:** Separate cloud from connectivity; validate tenant, compute/storage/network APIs.
- **Tracking issue:** [#169 — Cirion Technologies integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/169)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### Gtd Cloud
- **Category:** Chile / LatAm
- **Planned scope:** Tenant, compute, storage, networking, IAM, billing and API.
- **Tracking issue:** [#170 — Gtd Cloud integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/170)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### CoreWeave
- **Category:** GPU cloud
- **Planned scope:** GPU instances, clusters, Kubernetes, storage, networks, quotas, utilization and pricing.
- **Tracking issue:** [#171 — CoreWeave integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/171)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### Lambda Cloud
- **Category:** GPU cloud
- **Planned scope:** GPU instances, regions, SSH keys, filesystems, networks, quotas and pricing.
- **Tracking issue:** [#172 — Lambda Cloud integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/172)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### Crusoe Cloud
- **Category:** GPU / AI cloud
- **Planned scope:** GPU instances, clusters, storage, networks, quotas, usage and inference.
- **Tracking issue:** [#173 — Crusoe Cloud integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/173)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### Nebius AI
- **Category:** AI cloud
- **Planned scope:** Projects, GPU compute, Kubernetes, object storage, networks, IAM and quotas.
- **Tracking issue:** [#174 — Nebius AI integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/174)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### RunPod
- **Category:** GPU cloud / marketplace
- **Planned scope:** Pods, serverless endpoints, GPU types, templates, volumes, networking and pricing.
- **Tracking issue:** [#175 — RunPod integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/175)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### Vast.ai
- **Category:** GPU marketplace
- **Planned scope:** Instances, offers, hosts, templates, volumes, SSH, pricing and usage.
- **Tracking issue:** [#176 — Vast.ai integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/176)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### TensorDock
- **Category:** GPU marketplace
- **Planned scope:** GPU instances, regions, storage, networking, SSH, pricing and capacity.
- **Tracking issue:** [#177 — TensorDock integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/177)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### Hyperstack
- **Category:** GPU cloud
- **Planned scope:** GPU instances, regions, volumes, networks, images, quotas and billing.
- **Tracking issue:** [#178 — Hyperstack integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/178)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### DataCrunch
- **Category:** GPU cloud
- **Planned scope:** GPU instances, clusters, storage, networks, regions, quotas and billing.
- **Tracking issue:** [#179 — DataCrunch integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/179)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### Fluidstack
- **Category:** GPU infrastructure
- **Planned scope:** Enterprise tenant, clusters, GPU capacity, storage, network and usage.
- **Tracking issue:** [#180 — Fluidstack integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/180)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### Voltage Park
- **Category:** GPU cloud
- **Planned scope:** GPU cluster/instance provisioning, storage, network, availability and API access.
- **Tracking issue:** [#181 — Voltage Park integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/181)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### TensorWave
- **Category:** GPU cloud
- **Planned scope:** AMD GPU instances/clusters, storage, networks, quotas and usage.
- **Tracking issue:** [#182 — TensorWave integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/182)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### Nscale
- **Category:** AI infrastructure
- **Planned scope:** GPU clusters, regions, storage, networks, Kubernetes, tenant and usage.
- **Tracking issue:** [#183 — Nscale integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/183)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### Latitude.sh
- **Category:** Bare metal cloud
- **Planned scope:** Servers, facilities, VLANs, IPs, BGP, OS provisioning and billing.
- **Tracking issue:** [#184 — Latitude.sh integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/184)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### SaladCloud
- **Category:** Distributed GPU cloud
- **Planned scope:** GPU containers, jobs, endpoints, images, storage, networking and autoscaling.
- **Tracking issue:** [#185 — SaladCloud integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/185)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### Vercel
- **Category:** Application / edge cloud
- **Planned scope:** Projects, deployments, domains, environments, functions, edge config, logs and usage.
- **Tracking issue:** [#186 — Vercel integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/186)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### Netlify
- **Category:** Application / edge cloud
- **Planned scope:** Sites, deploys, builds, domains, functions, logs and usage.
- **Tracking issue:** [#187 — Netlify integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/187)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### Render
- **Category:** Application cloud
- **Planned scope:** Services, deployments, environments, databases, disks, cron jobs, logs and metrics.
- **Tracking issue:** [#188 — Render integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/188)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### Fly.io
- **Category:** Distributed application cloud
- **Planned scope:** Organizations, apps, machines, regions, volumes, networks, metrics and billing.
- **Tracking issue:** [#189 — Fly.io integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/189)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### Heroku
- **Category:** PaaS
- **Planned scope:** Apps, dynos, releases, add-ons, pipelines, logs, metrics and token scopes.
- **Tracking issue:** [#190 — Heroku integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/190)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### Platform.sh
- **Category:** PaaS
- **Planned scope:** Projects, environments, applications, deployments, routes, services, logs and usage.
- **Tracking issue:** [#193 — Platform.sh integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/193)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.

### Akamai Cloud (Akamai Connected Cloud / Linode)
- **Category:** Developer IaaS / edge
- **Planned scope:** Linode instances, regions, volumes, object storage, VPCs, firewalls, node balancers, Kubernetes, DNS, images and backups.
- **Tracking issue:** [#194 — Akamai Cloud (Akamai Connected Cloud / Linode) integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/194)
- **Implementation status:** Planned / discovery required. The issue is the source of truth for acceptance criteria and PR links.


## Cross-provider architecture work

The existing [Cloud Integration Roadmap](https://github.com/kartikgurnani/multi-cloud-manager/blob/main/docs/CLOUD_INTEGRATION_ROADMAP.md) remains the architecture and sequencing reference. Shared work includes adapter contracts, provider capability registry, credential lifecycle, tenant isolation, asynchronous inventory synchronization, rate limiting, normalized resource identity, cost/usage ingestion, monitoring, audit, security posture and contract tests.

## Status vocabulary

- **Planned:** issue exists; no provider-specific implementation claim.
- **Discovery:** official docs/signup/API/service support being validated.
- **Foundation:** account and connection validation are implemented.
- **Inventory:** read-only resource inventory is implemented for named capabilities.
- **Operational:** approved write operations, audit and recovery behavior are implemented.
- **Not applicable / blocked:** no public API, no eligible self-service access, product retired, or only partner/colocation capability; record evidence in the issue.

Review this catalogue quarterly and whenever provider APIs, product availability, signup eligibility or repository architecture changes.
