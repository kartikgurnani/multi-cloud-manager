export type Provider = "aws" | "azure" | "gcp" | "oci" | "digitalocean" | "cloudflare" | "alibaba" | "hetzner" | "baidu" | "samsung_cloud";
export interface Instance { id: string; provider: Provider; account_id: string; name: string; status: string; region: string; zone: string; size: string; public_ip: string; private_ip: string; tags: Record<string,string>; }
export interface CloudAccount { id: string; tenant_id: string; provider: Provider; name: string; default_region: string; regions: string[]; status: string; }
export interface Stats { total: number; running: number; stopped: number; by_provider: Record<string,number>; by_region: Record<string,number>; }
export interface Bucket { id: string; provider: Provider; account_id: string; name: string; region: string; storage_class: string; created_at: string; }
export interface StorageObject { key: string; bucket: string; provider: Provider; account_id: string; size_bytes: number; content_type: string; last_modified: string; etag: string; }
export interface StorageStats { total_buckets: number; total_objects: number | null; by_provider: Record<string,number>; }
export interface Network { id: string; provider: Provider; account_id: string; name: string; cidr: string; region: string; shared: boolean; shared_with: string[]; tags: Record<string,string>; }
export interface Subnet { id: string; provider: Provider; account_id: string; name: string; network_id: string; cidr: string; region: string; az: string; shared: boolean; }
export interface NetRoute { id: string; provider: Provider; account_id: string; network_id: string; destination: string; target: string; next_hop: string; }
export interface FirewallRule { id: string; provider: Provider; account_id: string; name: string; network_id: string; direction: string; protocol: string; port_range: string; source: string; destination: string; action: string; priority: number | null; }
export interface NetworkingStats { total_networks: number; shared_networks: number; by_provider: Record<string,number>; }
export interface SharedVpcStatus { provider: Provider; network_id: string; shared: boolean; shared_with: string[]; mode: string; }
export type CaseSeverity = "low" | "normal" | "high" | "urgent" | "critical";
export type CaseStatus = "open" | "in_progress" | "pending_customer" | "resolved" | "closed";
export type CaseCategory = "technical" | "billing" | "security" | "quota" | "account";
export interface SupportCaseComment { id: string; case_id: string; author_user_id: string; author_email: string; body: string; is_internal: boolean; created_at?: string; }
export interface SupportCase { id: string; tenant_id: string; created_by_user_id: string; account_id?: string | null; provider: string; title: string; description: string; severity: CaseSeverity; status: CaseStatus; category: CaseCategory; external_case_id?: string | null; resolution_summary?: string | null; created_at?: string; updated_at?: string; comments?: SupportCaseComment[]; }
export interface SupportCaseStats { total: number; open: number; in_progress: number; pending_customer: number; resolved: number; closed: number; by_severity: Record<string, number>; by_provider: Record<string, number>; }
