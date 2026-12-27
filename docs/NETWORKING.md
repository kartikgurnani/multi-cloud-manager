# Networking segment (incl. Shared VPC)

Unified network management across **AWS VPC**, **Azure VNet**, and **GCP VPC networks** — with first-class **Shared VPC** support on all three clouds, reusing the same per-tenant cloud accounts and encrypted credential vault as Compute/Storage.

## Unified model

| Concept | AWS | Azure | GCP |
|---|---|---|---|
| Network | VPC | Virtual Network (VNet) | VPC network |
| Subnet | Subnet | Subnet | Subnetwork |
| Route | Route table route | Route (route table on a subnet) | Route |
| Firewall | Security group rules | NSG security rules | Firewall rules (allow/deny, priority) |
| **Shared VPC** | **RAM share** of VPC/subnets to another account | **VNet peering** (hub-spoke) | **Shared VPC host/service projects** (native) |

## Shared VPC per provider

- **GCP (native):** `GET /shared-vpc` reports `isXpnHost` + attached service projects (`getXpnHostedProject`). Attach enables the host project (`setXpnHostProject`, idempotent) and attaches the service project; detach removes it. `service_id` = **service project id**.
- **AWS:** sharing is detected from RAM resource shares owned by the account (`shared_with` = principal account ids). Attach creates a RAM share for the VPC and associates the principal. `service_id` = **AWS account id** (the account must have RAM enabled; the VPC owner account id is taken from credentials `account_id` when present).
- **Azure:** the equivalent hub-spoke construct is VNet peering. Attach creates a one-way peering from this VNet to the remote VNet. `service_id` = **remote VNet ARM id** or `resourceGroup/vnetName`. Note peering is directional — peer both ways for full connectivity; the manager records/creates the hub→spoke direction.

## API

| Endpoint | Description |
|---|---|
| `GET /api/networking/networks?provider=&account_id=&region=` | List VPCs/VNets/networks for the caller's tenant (fans out; per-account errors in `errors[]`) |
| `GET /api/networking/stats` | Network totals + shared count by provider |
| `POST /api/networking/networks` | Create network `{account_id, name, cidr, region}` — audited |
| `DELETE /api/networking/networks/{id}?account_id=` | Delete network — audited |
| `GET /api/networking/subnets?network_id=&account_id=` | List subnets |
| `POST /api/networking/subnets` / `DELETE /api/networking/subnets/{id}` | Create/delete subnet — audited |
| `GET /api/networking/routes?network_id=&account_id=` | List routes |
| `POST /api/networking/routes` | Create route (AWS/GCP; Azure returns 501 in v1) — audited |
| `GET /api/networking/firewall-rules?network_id=&account_id=` | List SG/NSG/firewall rules |
| `POST /api/networking/firewall-rules` | Create rule `{direction, protocol, port_range, source, action, priority}` — audited |
| `DELETE /api/networking/firewall-rules/{id}?account_id=` | Delete rule — audited |
| `GET /api/networking/shared-vpc?network_id=&account_id=` | Shared-VPC status (`shared`, `shared_with`, `mode`) |
| `POST /api/networking/shared-vpc/attach` | Attach service project/account/VNet `{account_id, network_id, service_id}` — audited |
| `POST /api/networking/shared-vpc/detach` | Detach — audited |

## Frontend
`NetworkingDashboard` — network cards (total/shared/per-provider), network table with **Shared** badges, click a network to browse subnets, routes and firewall rules, create subnets/rules, and manage Shared VPC attach/detach inline.
