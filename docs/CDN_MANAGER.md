# CDN Manager — Fastly

The first Fastly integration provides a tenant-authenticated CDN operations view backed by a server-side Fastly API token.

## Configure

Set `FASTLY_API_TOKEN` in the backend environment. Use a Fastly API token scoped to the required service read permissions and purge permission only if URL purging is required. Never place this token in a `VITE_*` variable or browser storage.

## Included capabilities

- Verify the configured token using Fastly's current-user endpoint.
- List Fastly services.
- Inspect service domains and version history.
- Request a purge for one HTTPS URL (write-role protected).
- Bounded service listing and timeouts; provider error messages are sanitized.

## API

- `GET /api/v1/cdn/status`
- `GET /api/v1/cdn/services?limit=50`
- `GET /api/v1/cdn/services/{service_id}/versions`
- `GET /api/v1/cdn/services/{service_id}/domains`
- `POST /api/v1/cdn/purge` with `{"url":"https://www.example.com/path"}`

The service, domain and version operations are read-only. Configuration changes, version activation, purge-by-key, TLS and logging integrations are intentionally left for subsequent increments with explicit audit logging and finer-grained permission checks.
