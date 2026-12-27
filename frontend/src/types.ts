export type Provider = "aws" | "azure" | "gcp";
export interface Instance { id: string; provider: Provider; account_id: string; name: string; status: string; region: string; zone: string; size: string; public_ip: string; private_ip: string; tags: Record<string,string>; }
export interface CloudAccount { id: string; tenant_id: string; provider: Provider; name: string; default_region: string; regions: string[]; status: string; }
export interface Stats { total: number; running: number; stopped: number; by_provider: Record<string,number>; by_region: Record<string,number>; }
