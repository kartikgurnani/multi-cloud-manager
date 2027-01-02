# Baidu AI Cloud (BCE) compute support

This increment adds Baidu AI Cloud (Baidu Cloud Compute / BCC) account onboarding,
connection validation, paginated instance inventory, and lifecycle actions through the
existing normalized compute contract.

## Account setup

For PostgreSQL deployments, apply
[`20270102_add_baidu_provider.sql`](../migrations/20270102_add_baidu_provider.sql) before
deploying this version. SQLite installations need no separate migration.

Create an IAM user Access Key / Secret Key (or temporary STS credentials) with least-privilege
BCC permissions and store it as the account credential JSON:

```json
{
  "access_key_id": "YOUR_ACCESS_KEY_ID",
  "secret_access_key": "YOUR_SECRET_ACCESS_KEY",
  "security_token": ""
}
```

`security_token` is optional and used when authenticating with short-lived STS credentials.
Credentials are encrypted at rest by the existing tenant-scoped credential vault and are never
returned by the API or logged in error messages.

## Supported regions

The adapter restricts API hostnames to known public Baidu AI Cloud regions to prevent SSRF via
untrusted region values:

`bj` (Beijing, default), `gz` (Guangzhou), `su` (Suzhou), `hkg` (Hong Kong), `fwh` (Wuhan),
`bd` (Baoding), `fsh` (Shanghai), `sin` (Singapore), `cd` (Chengdu).

## Supported compute operations

- BCE V1 HMAC-SHA256 request signing using only the Python standard library and existing `httpx`
  dependency (no third-party Baidu SDK required).
- Connection validation via `GET /v2/instance?maxKeys=1`.
- Marker-paginated BCC instance inventory with duplicate-marker protection.
- Instance detail lookup (`GET /v2/instance/{instance_id}`).
- Normalization of instance ID, name, lifecycle state, region, availability zone, instance type,
  public/internal IPv4 addresses, and tags.
- Lifecycle actions: start, stop, reboot, and delete.

## Minimum permissions

For read-only onboarding and inventory, grant BCC read permissions (`bcc:instance:list` and
`bcc:instance:get` / equivalent read-only policy). Grant `bcc:instance:start`,
`bcc:instance:stop`, `bcc:instance:reboot`, and `bcc:instance:delete` only if lifecycle actions
are required.

## Capability boundaries

BOS object storage, VPC networking, load balancers, CCE Kubernetes, and AI services are not
implemented by this compute increment. They remain tracked under
[#101 — Baidu AI Cloud integration](https://github.com/kartikgurnani/multi-cloud-manager/issues/101)
and are not exposed as supported UI actions yet.

## Validation

Unit and API tests in `backend/tests/test_baidu_compute.py` mock HTTPX and cover BCE V1
signing, credential and region validation, pagination, normalization, lifecycle dispatch,
sanitized error handling (401/403, 404, 429, timeout), and tenant-scoped account API
integration. CI does not require live Baidu AI Cloud credentials or billable resources.
