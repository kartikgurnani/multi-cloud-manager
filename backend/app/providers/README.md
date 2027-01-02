# Provider adapter package

This package is the only layer that should communicate directly with cloud-provider SDKs and APIs.

## Existing contracts

- `base.py`: normalized compute instance model and `ComputeProvider` contract.
- `storage_base.py`: storage provider contract and normalized bucket/object models.
- `network_base.py`: networking provider contract and normalized network models.
- Provider modules (for example `aws.py`, `azure.py`, and `gcp.py`): provider-specific implementations.
- `__init__.py`: adapter exports and provider selection helpers.

## Rules for new adapters

1. Implement the relevant abstract contract; do not invent a parallel interface for one provider.
2. Keep credentials scoped to a single cloud account and never log them.
3. Normalize provider results at the adapter boundary.
4. Make unsupported capabilities explicit.
5. Add the adapter to the correct registry exactly once and test the mapping.
6. Keep SDK calls out of API routers, SQLAlchemy models, and frontend code.
7. Add mocked unit tests for normalization, pagination, errors, and credential failures.

For the full process and pull request checklist, see [Adding a cloud provider](../../../docs/development/adding-cloud-provider.md).
