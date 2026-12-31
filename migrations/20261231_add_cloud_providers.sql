-- Additive PostgreSQL migration for OCI, DigitalOcean and Cloudflare account types.
-- Run once before deploying this application version to an existing PostgreSQL database.
-- SQLite installations need no migration; create_all creates the expanded string enum.
ALTER TYPE provider ADD VALUE IF NOT EXISTS 'oci';
ALTER TYPE provider ADD VALUE IF NOT EXISTS 'digitalocean';
ALTER TYPE provider ADD VALUE IF NOT EXISTS 'cloudflare';
