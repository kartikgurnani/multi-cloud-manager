# Google Cloud Platform Fraud Defense

Integrates Google Cloud Fraud Defense (reCAPTCHA Enterprise REST API) using existing
tenant-scoped GCP service-account credentials. No new third-party SDK dependencies are
required; the adapter reuses `google-auth` and `httpx`.

## Capabilities

- **List site keys**: Paginated listing of reCAPTCHA Enterprise keys with normalized platform
  classification (`web`, `android`, `ios`, `express`).
- **Create risk assessments**: Evaluate client tokens against an expected action and optional
  IP address, user agent, and hashed account ID; returns normalized validity, risk score, and
  reason codes.
- **Annotate assessments**: Submit feedback annotations (`LEGITIMATE`, `FRAUDULENT`,
  `PASSWORD_CORRECT`, `PASSWORD_INCORRECT`) scoped strictly to the account's GCP project.
- **Key metrics**: Retrieve score and challenge metrics for a site key.

## Security & isolation

- Tenant ownership of the referenced GCP `CloudAccount` is enforced on every endpoint.
- Non-GCP accounts are rejected with HTTP `400`.
- `project_id`, `site_key`, and `assessment_name` are strictly validated to prevent path
  injection and cross-project access.
- API errors from Google Cloud are mapped to sanitized messages without exposing credentials.

## API endpoints (`/api/v1/gcp/fraud-defense`)

| Method | Path | Description |
| --- | --- | --- |
| `GET` | `/gcp/fraud-defense/keys?account_id=...` | List site keys for a GCP account |
| `GET` | `/gcp/fraud-defense/keys/{site_key}/metrics?account_id=...` | Retrieve site key metrics |
| `POST` | `/gcp/fraud-defense/assessments` | Create a fraud/risk assessment |
| `POST` | `/gcp/fraud-defense/assessments/annotate` | Annotate a completed assessment |
