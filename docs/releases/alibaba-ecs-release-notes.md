# Alibaba Cloud ECS inventory release notes

Alibaba Cloud accounts can now discover and inspect Elastic Compute Service (ECS) instances in the selected region. The integration uses read-only ECS API permissions and keeps Alibaba inventory visible in the shared compute dashboard.

## What is included

- Paginated instance discovery through ECS `DescribeInstances`, with a page size of 100 and protection against repeated pagination tokens.
- Normalized instance IDs, names, lifecycle states, regions, zones, instance types, public and private IP addresses, and tags.
- Instance detail lookup by ECS instance ID.
- Dashboard provider filtering and counts for Alibaba Cloud. Alibaba rows are labeled read-only.
- Support for AccessKey credentials and temporary STS credentials through the optional security token.
- Sanitized provider errors that do not expose SDK diagnostics or credential values.

## Permissions and configuration

Use a dedicated RAM identity or temporary credentials with the least privilege needed. Inventory and connection checks require `ecs:DescribeInstances` in the selected region. Avoid root-account AccessKeys. See the [Alibaba Cloud setup guide](../ALIBABA_CLOUD.md) for credential fields, region selection, database migration notes, and SDK references.

## Current limits

This release supports read-only inventory and detail lookup. Creating, starting, stopping, rebooting, and deleting Alibaba ECS instances are not supported. Those requests return HTTP 501. OSS and networking inventory are also outside this release.

## Pull requests

- [Alibaba ECS inventory implementation, PR #191](https://github.com/kartikgurnani/multi-cloud-manager/pull/191)
- [Alibaba ECS client and STS tests, PR #195](https://github.com/kartikgurnani/multi-cloud-manager/pull/195)
