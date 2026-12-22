
# Automatic Rescue Database Migration Proposal

## 1. Purpose

Introduce the database fields required for consent-based
automatic food rescue.

Proposed by: Member 4
Date: 22 December 2026
Status: Pending team approval

## 2. Proposed Database Changes

### Users Table

Column: auto_share_consent
Type: BOOLEAN
Default: FALSE

Stores explicit user permission for automatic sharing.

Existing users must not be automatically opted in.

### Items Table

Column: critical_since
Type: DATETIME
Default: NULL

Records when a food item enters Critical status.

Existing items without a verified Critical timestamp
must not qualify for automatic sharing.

## 3. Proposed SQL

```sql
ALTER TABLE Users
ADD COLUMN auto_share_consent BOOLEAN
NOT NULL DEFAULT FALSE;

ALTER TABLE Items
ADD COLUMN critical_since DATETIME
DEFAULT NULL;
```

## 4. Automatic Rescue Conditions

- Food status is Critical.
- The Critical timestamp is available.
- At least 24 hours have passed.
- Explicit user consent is enabled.
- No active sharing listing exists.
- The expiry date is valid and in the future.

## 5. Critical Timestamp Management

- Record the timestamp when an item enters Critical status.
- Preserve the timestamp while the item remains Critical.
- Clear the timestamp when the item leaves Critical status.
- Record a new timestamp if the item becomes Critical again.

## 6. Consent Management

- Automatic sharing is disabled by default.
- Users must explicitly enable automatic sharing.
- Users must be able to withdraw consent.
- Consent must be checked before automatic listing creation.

## 7. Team Coordination

- Member 1: Consent settings and user management.
- Member 2: Food inventory status updates.
- Member 3: Critical risk status and timestamp management.
- Member 4: Automatic rescue decision processing.
- Member 5: Automatic listing creation and duplicate protection.

## 8. Approval Requirements

Confirm the following before applying the migration:

- User-level consent storage.
- Critical timestamp storage.
- Timestamp and timezone handling.
- 24-hour waiting period.
- Expiry-date protection policy.
- Database migration numbering.
- Integration responsibilities.

## 9. Implementation Status

This document is a proposal only.

The SQL migration has not been executed.

Automatic sharing remains disabled until team approval
and integration testing are completed.
