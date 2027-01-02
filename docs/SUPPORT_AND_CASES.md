# Support & Case Management

Tenant-isolated support ticket and case management integrated across all connected cloud
providers.

## Capabilities

- **Case lifecycle**: Create, list (with `status`, `severity`, and `provider` filters), view
  detail, update status/metadata/resolution summary, and delete support cases.
- **Comments**: Append threaded updates and internal notes to any tenant-owned case.
- **External ticket linking**: Store optional upstream provider case IDs (e.g., AWS Support,
  Google Cloud Customer Care, Azure Support, Baidu Cloud tickets).
- **Dashboard stats**: Aggregate counts by lifecycle status, severity, and provider.
- **Tenant isolation**: Every query and mutation is scoped by the authenticated user's
  `tenant_id`; cross-tenant access returns `404`.

## API endpoints (`/api/v1/support/cases`)

| Method | Path | Description |
| --- | --- | --- |
| `GET` | `/support/cases/stats` | Summary counts by status, severity, and provider |
| `GET` | `/support/cases` | List cases (`status`, `severity`, `provider`, `limit`) |
| `POST` | `/support/cases` | Create a new case |
| `GET` | `/support/cases/{case_id}` | Case detail with comment thread |
| `PATCH` | `/support/cases/{case_id}` | Update status, severity, category, or resolution |
| `DELETE` | `/support/cases/{case_id}` | Delete a case and its comments |
| `POST` | `/support/cases/{case_id}/comments` | Append a comment to the case |
