-- Additive PostgreSQL migration for Baidu AI Cloud account types.
-- Run before deploying the Baidu-enabled application version.
-- SQLite installations need no migration; create_all creates the expanded enum.
ALTER TYPE provider ADD VALUE IF NOT EXISTS 'baidu';
