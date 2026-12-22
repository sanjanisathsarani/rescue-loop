
# Automatic Rescue Database Migration Proposal

## 1. Purpose

Introduce the database fields required for consent-based
automatic food rescue.

Proposed by: Member 4
Date: 22 December 2026
Status: Group approved; implementation confirmation pending.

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

Proposed migration filename:

`003_add_auto_rescue_columns.sql`

The migration number requires final team confirmation.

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
- Store Critical timestamps in UTC, subject to final
  team confirmation.
- Use consistent timezone handling during eligibility checks.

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

| Requirement | Status |
|---|---|
| Database migration proposal | Group approved |
| User-level consent storage | Group approved |
| Critical timestamp storage | Group approved |
| Migration number 003 | Member 3 confirmed; others pending |
| UTC timestamp handling | Member 3 confirmed; others pending |
| Critical timestamp implementation | Pending coordination |
| Integration responsibilities | Pending final coordination |

## 9. Implementation Status

The database migration proposal has received group approval.

The SQL migration has not been executed.

Automatic sharing remains disabled until the required
database changes, module integration and testing
are completed.

## 10. Team Approval Updates

Date: 22 December 2026

### Group Approval

- Group approval for the database proposal received.

### Member 3 Confirmation

- Member 3 has not reserved migration number 003.
- Member 3 agreed to store Critical timestamps in UTC.
- Member 3 reported that the current food risk calculation
  does not require database schema changes.

### Pending Confirmations

- Confirm migration number 003 with remaining members.
- Confirm UTC timestamp handling with remaining members.
- Coordinate Critical timestamp updates with Member 3.
- Confirm implementation responsibilities.

## 11. Next Development Tasks

- Confirm migration numbering.
- Confirm timezone handling.
- Create the approved SQL migration file.
- Apply the migration to the local development database.
- Verify the new database columns.
- Implement consent integration.
- Implement Critical timestamp integration.
- Perform automated and database integration testing.

Development remains focused on Semester 1 requirements
for the 5 January 2027 deadline.
