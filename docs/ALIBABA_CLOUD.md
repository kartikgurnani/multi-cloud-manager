# Alibaba Cloud integration foundation

Alibaba Cloud supports tenant-scoped account setup and read-only ECS inventory discovery, instance listing, and detail lookup. ECS lifecycle actions and creation, OSS buckets, VPCs, vSwitches, routes, and security groups are not implemented in this increment.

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

Use a dedicated RAM user or short-lived credentials with least privilege. Both the connection test and inventory reader use the read-only `DescribeInstances` API, which requires `ecs:DescribeInstances` in the selected region. The inventory adapter paginates with `MaxResults=100` and maps ECS IDs, names, states, region/zone, instance type, IP addresses, and tags into the shared compute model. Avoid root-account AccessKeys.

## Current scope and follow-up

Alibaba ECS is registered for compute reads only. The UI marks Alibaba rows as read-only, and attempts to create or change instances return HTTP 501. OSS and networking remain unavailable and require later provider-segment PRs. This follows the phased rollout in [the provider expansion plan](PROVIDER_EXPANSION_PLAN.md): account foundation, ECS read-only discovery, then OSS and VPC/vSwitch networking.

Existing PostgreSQL installations must apply [`20270101_add_alibaba_provider.sql`](../migrations/20270101_add_alibaba_provider.sql) before deploying this version. SQLite uses the expanded enum on table creation and needs no separate migration.

## SDK and references

The ECS SDK is pinned in `backend/requirements.txt`; vendor SDK imports remain lazy and inside the Alibaba client module. Official references:

- [ECS SDK V2.0 Python call example](https://www.alibabacloud.com/help/doc-detail/93108.htm)
- [DescribeInstances API](https://www.alibabacloud.com/help/en/ecs/developer-reference/api-ecs-2014-05-26-describeinstances)
- [Python V2 SDK credential configuration](https://www.alibabacloud.com/help/en/sdk/developer-reference/v2-manage-python-access-credentials)
