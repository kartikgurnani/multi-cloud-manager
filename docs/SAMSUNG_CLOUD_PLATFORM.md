# Samsung Cloud Platform integration foundation

This increment adds Samsung Cloud Platform account identity and a reusable Open API transport foundation. It does not yet provide service-specific resource inventory or management. The generic client can sign requests for SCP service endpoints, while each service adapter still needs its own verified endpoint, API version, permissions, resource mapping, and tests.

## Account configuration

Add a Samsung Cloud Platform account with these credential fields:

| Field | Required | Description |
| --- | --- | --- |
| `access_key_id` | Yes | SCP Access Key |
| `access_key_secret` | Yes | SCP Access Secret Key used to create the request signature |
| `security_token` | No | Session token for temporary credentials |
| `environment` | Yes | SCP environment identifier: `s`, `g`, `e`, or `k` |
| Default region | Yes for regional services | Example: `kr-west1` |

Credentials use the existing tenant-scoped encrypted credential vault. Do not use a root identity for application calls. Prefer a least-privilege identity and temporary credentials where available.

The account form can save credentials, but the **Test connection** operation intentionally reports that live credential verification is not implemented yet. This prevents a local format check from being presented as a successful cloud connection.

## Generic Open API transport

`SamsungCloudPlatformClient` in `backend/app/providers/samsung_cloud_client.py` provides a bounded-timeout JSON request method for service-specific adapters. It builds regional service hosts using the selected environment, and it uses the regionless `identity` host for identity-service calls. Confirm each product's actual endpoint before using the transport for a resource operation.

The client creates the common SCP authentication headers. It signs the HTTP method, full request URL, UTC millisecond timestamp, Access Key, and client type with HMAC-SHA256, then Base64-encodes the signature. It adds `Scp-Api-Version` on every request and includes `Scp-Session-Token` only when supplied. Non-success responses and network errors are returned as sanitized messages without provider response bodies.

SCP API versions are service-specific. Pass an explicit version with each request and verify whether the service uses a micro-version header before adding an adapter. Do not assume one version or endpoint applies to every product.

## Documented API categories

Samsung SDS's API reference organizes Open APIs into these categories:

- Compute
- Storage
- Container
- Networking
- Database
- Data Analytics
- Application Service
- Security
- Management
- Platform
- Financial Management
- AI/ML
- Developer Tools

The generic transport is intended as a shared foundation for these areas. This list is an API-reference taxonomy, not a claim that this application already manages every listed product. Compute, storage, networking, container, database, security, analytics, management, finance, and AI/ML resource adapters remain follow-up work.

## Current capability status

| Capability | Status |
| --- | --- |
| Account record and encrypted credentials | Foundation added |
| Generic signed Open API request transport | Foundation added |
| Live credential/permission test | Not implemented |
| Compute, storage, networking, container, database, security, analytics, management, finance, and AI/ML inventory | Not implemented |
| Resource creation, updates, and deletion | Not implemented |

Existing PostgreSQL installations must apply [`20270103_add_samsung_cloud_provider.sql`](../migrations/20270103_add_samsung_cloud_provider.sql) before deploying this provider identity. SQLite installations need no separate migration.

## Official references

- [Samsung Cloud Platform common Open API guide](https://docs.k.samsungsdscloud.com/apireference/api-common/) — environment and regional endpoints, Access Key creation, optional temporary credentials, common headers, HMAC-SHA256 signature construction, and API versioning.
- [Samsung Cloud Platform API reference](https://docs.k.samsungsdscloud.com/apireference/) — service-category navigation and product-specific APIs.
- [Samsung Cloud Platform service directory](https://cloud.samsungsds.com/serviceportal/services.html) — service descriptions and current product offering.
