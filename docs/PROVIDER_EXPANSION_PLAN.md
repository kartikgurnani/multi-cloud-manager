# Provider expansion plan: Alibaba Cloud, Huawei Cloud, and OCI

**Status:** Proposed roadmap. This document plans future provider support; it does not add cloud adapters.

The next provider expansion should add Alibaba Cloud, Huawei Cloud, and Oracle Cloud Infrastructure (OCI) to the existing AWS/Azure/GCP control plane. Deliver the work in independently reviewable phases, using the current compute, storage, and networking interfaces while preserving tenant isolation and encrypted credential storage.

## Scope and delivery order

Implement these services in order for each provider:

1. **Provider foundation:** account setup, credential validation, regions and endpoints, display labels, and dependency isolation.
2. **Compute:** list and inspect instances first, followed by the supported lifecycle actions and creation flow.
3. **Object storage:** buckets, objects, upload/download, deletion, and provider-appropriate temporary download links.
4. **Networking:** networks, subnets, routes, and firewall controls. Map native sharing features only where they match the existing action model; do not imply feature parity where the cloud products differ.

Make the first release read-only for each segment where practical. Add mutating operations after provider-specific request/response behavior and permissions have been tested. Each provider/segment can ship as its own PR after the shared foundation is agreed.

## Provider mapping

| Provider | Compute | Object storage | Network | Important account context |
|---|---|---|---|---|
| Alibaba Cloud | Elastic Compute Service (ECS) | Object Storage Service (OSS) | Virtual Private Cloud (VPC), vSwitches, route tables, and security groups | Region and service endpoints; RAM permissions; AccessKey or temporary STS credentials |
| Huawei Cloud | Elastic Cloud Server (ECS) | Object Storage Service (OBS) | Virtual Private Cloud (VPC), subnets, routes, and security groups | Region-specific project ID and endpoints; AK/SK, optionally with a security token |
| Oracle Cloud Infrastructure | Compute instances | Object Storage | Virtual Cloud Networks (VCNs), subnets, route tables, security lists and network security groups | Region, tenancy and compartment scope; API signing-key identity for the initial account flow |

Treat each vendor's region names, endpoint patterns, identifiers, error codes, and pagination as provider-specific. Keep those details inside the adapter. Normalize only concepts the existing product can represent without losing essential provider context.

## Shared foundation work

Before adding the first adapter, resolve these integration requirements:

- **Provider identity and persistence:** extend the provider enum and API validation to include the new providers. The current SQLAlchemy enum and database setup use `create_all`; adding enum values to an existing PostgreSQL database may require an explicit migration. Decide on and test the migration path before shipping account creation for the new values.
- **Credentials:** define validated, provider-specific credential schemas. Reuse the existing credential vault. Never return secrets from account endpoints or include them in logs, exception text, fixtures, or test snapshots.
- **Region and endpoint context:** store the selected region and any required project, tenancy, compartment, namespace, or service endpoint context. Avoid assuming one endpoint pattern works across regions or services.
- **Adapter registration:** add provider adapters to the existing registries in `backend/app/providers/__init__.py`. Services and API routes should continue to call the shared interfaces rather than vendor SDKs directly.
- **UI and API validation:** add provider labels and credential forms in one place. Connection-test errors should identify actionable configuration issues without exposing credential material.
- **Dependencies:** add only the SDK packages required for the first segment. Pin and test package versions against the repository's supported Python version. Keep vendor SDK imports inside provider adapter modules.

## Phased work plan

### Phase 0 — compatibility and design spike

- Confirm how SQLAlchemy provider values will be migrated in SQLite and PostgreSQL deployments.
- Document the required and optional fields for each provider's first supported authentication mode.
- Verify regional API endpoints and identity scope using mocked clients and, where available, a disposable least-privilege test account.
- Decide how account test, region selection, and capability gaps appear in the existing UI.

**Exit criteria:** migration strategy, credential schemas, SDK choices, and one read-only discovery spike per provider are reviewed before provider implementations begin.

### Phase 1 — provider foundation and account validation

- Extend `Provider`, account request/response schemas, frontend provider selection, and provider labels.
- Add client factories that accept decrypted credentials and region context, with no network work at import time.
- Implement connection tests that perform a small identity or list operation and return sanitized errors.
- Add mocked tests for valid configuration, missing fields, bad credentials, wrong region, and tenant isolation.

**Exit criteria:** users can save and test one account for each provider; credentials remain encrypted at rest and absent from API responses.

### Phase 2 — compute adapters

- Add `AlibabaComputeProvider`, `HuaweiComputeProvider`, and `OciComputeProvider` implementing the current `ComputeProvider` contract.
- Start with paginated instance listing and normalized IDs, names, regions/zones, sizes, IP addresses, tags, and lifecycle states.
- Add instance detail and supported actions one by one. Validate destructive actions and provider-specific required parameters.
- Test pagination, empty results, unsupported states, throttling, authorization failures, and partial failures with mocked SDK responses.

**Exit criteria:** normalized compute reads work across all three providers, followed by separately tested lifecycle operations. Existing AWS, Azure, and GCP behavior remains unchanged.

### Phase 3 — object storage adapters

- Add `AlibabaStorageProvider` for OSS, `HuaweiStorageProvider` for OBS, and `OciStorageProvider` for Object Storage.
- Implement bucket listing and object listing before create, upload, download, and delete operations.
- Map bucket namespace, region, object metadata, pagination, and provider-specific URL signing rules explicitly.
- Return temporary URLs only when the provider supports the required operation safely. Keep URL expiry and errors consistent with the existing API contract.
- Test large/multipart uploads, empty objects, missing buckets, access-denied behavior, and URL expiry without real cloud calls.

**Exit criteria:** shared storage operations work where semantics match; unsupported operations are clearly reported rather than silently approximated.

### Phase 4 — networking adapters

- Add `AlibabaNetworkProvider`, `HuaweiNetworkProvider`, and `OciNetworkProvider` for networks, subnets, routes, and firewall rules.
- Map Alibaba vSwitches and security groups, Huawei subnets and security groups, and OCI VCN/subnet, route-table, security-list, and network-security-group resources.
- Preserve native IDs and parent relationships in normalized models or documented provider detail fields.
- Treat shared-network and attachment concepts as provider-specific capabilities. Do not expose an attach/detach action unless the provider supports an equivalent safe workflow.
- Test dependency ordering and deletion constraints, including subnets/routes/security controls that prevent network deletion.

**Exit criteria:** read and supported write operations are tenant-scoped, auditable, and return safe, actionable provider errors.

### Phase 5 — release readiness

- Update setup, credential, region, and troubleshooting docs for each provider.
- Add mocked provider tests to CI and run the full backend suite plus frontend production build.
- Run a smoke test against dedicated least-privilege accounts in isolated projects/compartments when credentials and budget are available.
- Verify cloud-account deletion, credential replacement, logs, error responses, and tenant isolation for each provider.
- Publish a capability matrix that distinguishes supported actions from provider-specific gaps.

## Credential and operational requirements

- Prefer short-lived credentials and workload identity where the deployment environment supports them. The initial UI credential flow may use explicitly supplied keys, but it must not imply that static keys are the only supported deployment model.
- Alibaba Cloud documents AccessKey, STS, RAM role, ECS RAM role, and default credential options. Begin with a narrowly scoped RAM user or temporary STS credential flow; design role-based credential refresh as a follow-on if the application can support refresh safely.
- Huawei Cloud's SDK distinguishes regional project credentials from global domain credentials. OBS has its own endpoint and SDK setup. Keep this scope visible in account fields rather than inferring it from a display name.
- OCI supports API key, session-token, instance-principal, and resource-principal authentication. Begin with API signing-key authentication for configured cloud accounts. Add instance/resource principals only for deployments where the application runtime can obtain and refresh those identities safely.
- Use least-privilege policies. Connection tests and list operations should not require mutation permissions. Keep user-facing errors free of secret values and signing material.
- Apply explicit timeouts, pagination, bounded retries for retryable service errors, and rate-limit-aware behavior. Do not retry destructive calls unless the operation is known to be idempotent.

## Acceptance criteria for each provider PR

- Implements the established adapter interface without changing existing provider behavior.
- Has unit tests with SDK calls mocked; no test requires live cloud credentials.
- Covers pagination, normalized data, provider errors, authorization failures, and supported region behavior.
- Reuses tenant-scoped `CloudAccount` records and encrypted credential storage.
- Does not expose credentials in API output, logs, raised errors, or frontend state.
- Adds provider documentation that states supported operations, configuration requirements, limitations, and least-privilege permissions.
- Passes the complete backend test suite and frontend production build.

## Official implementation references

- Alibaba Cloud [ECS SDK V2.0 overview](https://help.aliyun.com/en/ecs/developer-reference/ecs-v2-0-sdk-overview), [Python OSS SDK](https://www.alibabacloud.com/help/en/oss/developer-reference/python-sdk-v1/), and [credential configuration](https://www.alibabacloud.com/help/en/sdk/developer-reference/instantiate-a-client-and-configure-a-credential).
- Huawei Cloud [Python SDK repository](https://github.com/huaweicloud/huaweicloud-sdk-python-v3), [OBS Python SDK guide](https://support.huaweicloud.com/intl/en-us/sdk-python-devg-obs/obs_22_0500.html), and [VPC documentation](https://support.huaweicloud.com/intl/en-us/vpc/index.html).
- Oracle Cloud [Python SDK guide](https://docs.oracle.com/iaas/Content/API/SDKDocs/pythonsdk.htm), [SDK authentication methods](https://docs.oracle.com/iaas/Content/API/Concepts/sdk_authentication_methods.htm), [Compute client reference](https://docs.oracle.com/en-us/iaas/tools/python/latest/api/core/client/oci.core.ComputeClient.html), [Virtual Network client reference](https://docs.oracle.com/en-us/iaas/tools/python/latest/api/core/client/oci.core.VirtualNetworkClient.html), and [Object Storage client reference](https://docs.oracle.com/en-us/iaas/tools/python/latest/api/object_storage/client/oci.object_storage.ObjectStorageClient.html).
