# OCI compute support

This increment adds Oracle Cloud Infrastructure Compute to the existing normalized
compute interface.

## Supported operations

- Paginated instance inventory scoped to the configured tenancy/compartment.
- Instance detail lookup.
- Start, stop and soft-reset (reboot) actions.
- Terminate instance (boot volume is not preserved).

The adapter normalizes OCI lifecycle states, availability domains, shapes, freeform
tags and defined tags. It keeps OCI SDK calls inside the provider adapter and uses
the tenant's existing encrypted cloud-account credentials.

## Credential requirements

Use the OCI API-key fields documented in
[NEW_CLOUD_PROVIDER_FOUNDATION.md](NEW_CLOUD_PROVIDER_FOUNDATION.md): `user`,
`fingerprint`, `tenancy`, `region`, `key_content`, and optional `pass_phrase`.
Inline key content is required; local filesystem key paths are not accepted.

## Capability boundary

Instance creation, boot-volume management, VNIC/IP discovery, and OCI storage and
networking are not part of this increment. The generic create endpoint remains
unsupported by this adapter and should return an explicit unsupported-operation
response until a separately reviewed implementation is added.

## Validation

Tests mock the OCI SDK and cover connection validation, pagination wrapper use,
normalized instance fields, region overrides, and lifecycle action mapping. No live
OCI credentials are required for unit tests.
