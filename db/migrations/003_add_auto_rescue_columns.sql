-- Migration 003: Automatic Rescue Columns
-- Author: Member 4
-- Date: 22 December 2026
-- Store critical_since in UTC.
-- Apply this migration only once.

ALTER TABLE Users
ADD COLUMN auto_share_consent BOOLEAN NOT NULL DEFAULT FALSE;

ALTER TABLE Items
ADD COLUMN critical_since DATETIME DEFAULT NULL;