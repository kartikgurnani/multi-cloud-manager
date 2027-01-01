-- Additive PostgreSQL migration for Alibaba Cloud account types.
-- Run once before deploying the Alibaba-enabled application version.
-- SQLite installations need no migration; create_all creates the expanded enum.
ALTER TYPE provider ADD VALUE IF NOT EXISTS 'alibaba';
