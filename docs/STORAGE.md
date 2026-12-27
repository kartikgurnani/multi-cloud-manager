# Storage segment

Unified object-storage management across **AWS S3**, **Azure Blob Storage**, and **Google Cloud Storage**, reusing the same per-tenant cloud accounts and encrypted credential vault as Compute Engine.

## Unified model

| Concept | AWS | Azure | GCP |
|---|---|---|---|
| Bucket | S3 bucket | Blob container, referenced as `<storage-account>/<container>` | GCS bucket |
| Object | S3 object | Blob | GCS object |
| Presigned URL | `generate_presigned_url` | SAS (read) | Signed URL |

Azure refs accept `account/container` or a bare container name (resolved across the subscription's storage accounts). Set `storage_account` in the account credentials to pin one account.

## API

| Endpoint | Description |
|---|---|
| `GET /api/storage/buckets?provider=&account_id=` | List buckets/containers for the caller's tenant (fans out to all accounts) |
| `GET /api/storage/stats` | Bucket totals by provider |
| `POST /api/storage/buckets` | Create bucket `{account_id, name, region}` — audited |
| `DELETE /api/storage/buckets/{name}?account_id=` | Delete bucket (must be empty on AWS/GCS) — audited |
| `GET /api/storage/objects?bucket=&account_id=&prefix=` | List objects |
| `POST /api/storage/objects/text` | Upload small text/JSON `{account_id, bucket, key, content, content_type}` — audited |
| `POST /api/storage/objects/upload` | Multipart file upload (`account_id`, `bucket`, `key?`, `file`) — audited |
| `GET /api/storage/objects/download?bucket=&key=&account_id=` | Stream object bytes |
| `GET /api/storage/objects/url?bucket=&key=&account_id=&expires_seconds=` | Presigned/SAS/signed URL |
| `DELETE /api/storage/objects?bucket=&key=&account_id=` | Delete object — audited |

One failing cloud account never breaks the dashboard: its error appears in the response `errors[]` while other accounts still list.

## Frontend
`StorageDashboard` — bucket cards per provider, bucket table (Create/Delete), click a bucket to browse objects, upload text or file, download, copy presigned URL, delete objects.
