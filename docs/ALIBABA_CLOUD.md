# Alibaba Cloud integration foundation

This is the first, account-foundation increment for Alibaba Cloud. It allows a tenant to save an Alibaba Cloud account and test its credentials with one read-only ECS request. It does **not** yet list or manage ECS instances, OSS buckets, VPCs, vSwitches, routes, or security groups. The compute, storage, and networking APIs continue to report those capabilities as unavailable until their respective adapters are implemented.

## Account configuration

Choose **Alibaba Cloud** in Cloud Accounts, set the default ECS region (for example, `cn-hangzhou`), and enter credentials in this shape:

```json
{
  "access_key_id": "your-ram-user-access-key-id",
  "access_key_secret": "your-access-key-secret",
  "security_token": "optional-temporary-sts-token"
}
```

`security_token` is optional for long-lived AccessKey credentials and should be supplied for temporary STS credentials. Credentials are encrypted by the existing tenant-scoped credential vault and are not returned by the account API. Custom endpoints are not accepted; the ECS endpoint is derived from the validated region.

Use a dedicated RAM user or short-lived credentials with least privilege. The connection test calls `DescribeInstances` with `MaxResults=10` (the API's minimum page size); the result is discarded and never returned to callers. The check performs no mutations and requires `ecs:DescribeInstances` in the selected region. Use Alibaba Cloud's ECS read-only policy or a narrower custom policy. Avoid root-account AccessKeys.

## Current scope and follow-up

The provider is intentionally not registered as an active compute, object-storage, or network adapter yet. Saving and testing an account should work; compute inventory and actions, OSS, and networking require later provider-segment PRs. This follows the phased rollout in [the provider expansion plan](PROVIDER_EXPANSION_PLAN.md): account foundation first, then ECS read-only discovery, then OSS and VPC/vSwitch networking.

Existing PostgreSQL installations must apply [`20270101_add_alibaba_provider.sql`](../migrations/20270101_add_alibaba_provider.sql) before deploying this version. SQLite uses the expanded enum on table creation and needs no separate migration.

## SDK and references

The ECS SDK is pinned in `backend/requirements.txt`; vendor SDK imports remain lazy and inside the Alibaba client module. Official references:

- [ECS SDK V2.0 Python call example](https://www.alibabacloud.com/help/doc-detail/93108.htm)
- [DescribeInstances API](https://www.alibabacloud.com/help/en/ecs/developer-reference/api-ecs-2014-05-26-describeinstances)
- [Python V2 SDK credential configuration](https://www.alibabacloud.com/help/en/sdk/developer-reference/v2-manage-python-access-credentials)
