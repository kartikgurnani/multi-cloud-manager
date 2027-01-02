-- Additive PostgreSQL migration for Samsung Cloud Platform account types.
-- Run once before deploying the Samsung Cloud Platform-enabled application version.
-- SQLite installations need no migration; create_all creates the expanded enum.
ALTER TYPE provider ADD VALUE IF NOT EXISTS 'samsung_cloud';
