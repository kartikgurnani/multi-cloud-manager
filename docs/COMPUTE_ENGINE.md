# Compute Engine segment

Unified VM management across AWS EC2, Azure Virtual Machines and Google Compute Engine.

## Normalised instance
`id, provider, account_id, name, status (running|stopped|pending|stopping|terminated), region, zone, size, public_ip, private_ip, tags`

## API
| Endpoint | Description |
|---|---|
| `GET /api/compute/instances?provider=&account_id=&region=` | List VMs for the caller's tenant (fans out to all accounts) |
| `GET /api/compute/instances/{id}?account_id=&region=` | Inspect one VM |
| `GET /api/compute/stats` | Totals by status/provider/region |
| `POST /api/compute/instances` | Create VM (provider-specific `image`/`size`) |
| `POST /api/compute/instances/{id}/start\|stop\|reboot\|delete?account_id=` | Power actions — audited |

## Provider notes
- **AWS:** EC2 `describe_instances` (paginated). Credentials: `access_key_id`, `secret_access_key`, optional `session_token`.
- **Azure:** `azure-mgmt-compute` VM list + `instanceView` for power state. Credentials: `tenant_id`, `client_id`, `client_secret`, `subscription_id`. Bare VM names are resolved to their resource group automatically.
- **GCP:** `google-cloud-compute` `InstancesClient.list` across zones. Credentials: full `service_account_info` JSON + `project_id`. Instance refs accept `zone/name` or a bare name.

## Frontend
`ComputeDashboard` — stat cards (total/running/stopped/per-provider), filters (provider, region, search), table with Start/Stop/Reboot/Delete per row.
