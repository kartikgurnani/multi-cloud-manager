-- Additive PostgreSQL migration for Hetzner Cloud account types.
-- Run before deploying the Hetzner-enabled application version.
-- SQLite installations need no migration; create_all creates the expanded enum.
ALTER TYPE provider ADD VALUE IF NOT EXISTS 'hetzner';
