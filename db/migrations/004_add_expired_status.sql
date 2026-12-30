-- Migration 004: Add Expired item status
-- Author: Member 3
-- Preserve all existing status values.

ALTER TABLE Items
MODIFY COLUMN status ENUM(
    'Safe',
    'Use Soon',
    'Critical',
    'Listed',
    'Claimed',
    'Resolved',
    'Expired'
) DEFAULT 'Safe';