# Sharing and Rescue Integration Contract

## 1. Purpose

This document defines the proposed integration requirements
between Rescue Decision Management and Food Sharing and
Claim Management.

- Prepared by: Member 4
- Date: 24 December 2026
- Target: Semester 1
- Deadline: 5 January 2027
- Status: Proposed integration contract

The detailed interfaces require confirmation from Member 5
before implementation.

## 2. Module Responsibilities

### Member 4 - Rescue Decision Management

- Manual rescue decision validation.
- Automatic rescue eligibility.
- Critical-only automatic rescue.
- 24-hour waiting period validation.
- Automatic sharing consent validation.
- Expiry-date protection.
- APScheduler management.
- Automatic rescue action messages.
- Coordination of claim timeout scheduling.

### Member 5 - Food Sharing and Claim Management

- Sharing listing creation.
- Available listing display.
- Claim creation and validation.
- Duplicate claim prevention.
- Pickup window management.
- Pickup confirmation.
- Listing and claim status management.
- Expired claim processing.
- Reopening eligible listings.

### Shared Responsibilities

- Automatic listing creation integration.
- Claim timeout integration.
- Database transaction consistency.
- Duplicate listing prevention.
- Integration testing.

## 3. Database Requirements

The integration must use the existing database migrations:

- db/migrations/001_create_tables.sql
- db/migrations/002_add_auth_columns.sql
- db/migrations/003_add_auto_rescue_columns.sql

The relevant database tables are:

- Users
- Items
- Listings
- Claims
- ImpactLog

### Automatic Rescue Columns

| Table | Column | Purpose |
|---|---|---|
| Users | auto_share_consent | Explicit automatic sharing consent |
| Items | critical_since | UTC timestamp of entry into Critical status |

Automatic sharing consent is disabled by default.

Missing Critical timestamps must not be replaced with
item creation timestamps.

Any additional database changes require team coordination.

## 4. Proposed Listing Creation Interface

Suggested service interface:

    create_listing(
        item_id,
        owner_id,
        pickup_start,
        pickup_end,
        source
    )

The source parameter identifies whether the request
originated from manual or automatic rescue.

Supported proposed source values:

- manual
- automatic

The source parameter does not require a new database
column unless separately approved by the team.

The final function name, location, parameters and return
format must be confirmed with Member 5.

### Required Validation

Before creating a listing, the service must verify:

- The food item exists.
- The owner is valid.
- The food item belongs to the owner.
- The item has an eligible rescue status.
- The expiry date is valid and in the future.
- No open or locked listing already exists.
- The pickup window is valid.
- The pickup window ends before the expiry date.
- Applicable food safety requirements are satisfied.

Automatic requests must additionally verify:

- The item status is Critical.
- Explicit automatic sharing consent is enabled.
- A valid Critical timestamp exists.
- At least 24 hours have passed since entering Critical.

All relevant conditions must be checked again immediately
before listing creation within the transaction.

## 5. Automatic Rescue Integration Flow

1. APScheduler runs the automatic rescue detection job.
2. The scheduler retrieves potential rescue candidates.
3. Member 4 validates automatic rescue eligibility.
4. Eligible candidates are passed to the listing service.
5. The listing service revalidates current database records.
6. A valid pickup window is established.
7. The listing is created within a database transaction.
8. The food item status is updated to Listed.
9. The transaction is committed.
10. A successful automatic rescue action is recorded.

If validation or listing creation fails, no partial
database changes should remain.

Automatic rescue detection currently remains read-only.

## 6. Manual Share It Integration

The existing Share It route performs initial validation.

After Member 5 integration, the route should call the
shared listing creation service.

Manual sharing requires an authenticated owner and
a valid CSRF token.

Manual sharing may support Use Soon and Critical items
subject to expiry and food safety validation.

Manual sharing does not require automatic sharing consent
or the automatic 24-hour waiting period.

The Share It button must remain disabled until the
listing creation service is integrated and tested.

## 7. Claim Management Requirements

When a receiver claims an available listing:

- The receiver must be authenticated.
- The listing must exist.
- The listing must be open.
- The receiver must not be the listing owner.
- The pickup window must remain valid.
- The food item must remain eligible for sharing.
- No other active claim may exist for the listing.

Successful claim creation should atomically:

- Create an active claim.
- Update the listing status to locked.
- Update the food item status to Claimed.

The claim expiry time must not exceed the valid
pickup deadline.

Concurrent claim requests must not create multiple
active claims for the same listing.

## 8. Proposed Claim Timeout Interface

Suggested service interface:

    process_expired_claims(now_utc)

The service should identify active claims whose
expiration time has been reached.

The final interface requires confirmation from Member 5.

### Expected Behaviour

- Identify expired active claims.
- Revalidate the current claim and listing state.
- Mark eligible expired claims as expired.
- Reopen listings only when sharing remains valid.
- Restore the item status to Listed when reopened.
- Close listings that are no longer eligible.
- Prevent expired food from becoming available again.
- Preserve completed claims.
- Prevent repeated processing of the same expired claim.

For closed listings, the food item status must be
determined using the agreed inventory and risk rules.

Claim timeout processing must not incorrectly mark
food as used, shared or wasted.

## 9. Database Transaction Consistency

Listing creation, claiming and timeout processing
must preserve database consistency.

Required protections include:

- Parameterized SQL queries.
- Database transactions.
- Appropriate row-level locking.
- Consistent lock acquisition order.
- Validation after acquiring relevant locks.
- Commit only after successful operations.
- Rollback when an operation fails.
- Database connection and cursor cleanup.

Concurrent manual and automatic listing requests must
not create duplicate active listings.

Repeated scheduler execution must not create duplicate
listings or repeatedly process completed actions.

Scheduler overlap protection alone is insufficient
to guarantee database-level consistency.

## 10. Timestamp Conventions

The following timestamps should use UTC:

- Critical timestamps.
- Pickup start timestamps.
- Pickup end timestamps.
- Claim expiration timestamps.
- Scheduler processing timestamps.

Existing timestamp conventions must be reviewed before
integrating or converting existing database records.

Food expiry dates are stored as DATE values.

Expiry dates must be evaluated using the agreed local
application date rather than the UTC calendar date.

The current conservative rescue policy excludes food
expiring on or before the current local date.

Pickup deadlines must be checked against the beginning
of the expiry date in the agreed application timezone.

A future expiry date alone does not guarantee food safety.

## 11. Consent and Timestamp Dependencies

Member 1 integration is required for:

- Explicit automatic sharing opt-in.
- Automatic sharing consent withdrawal.
- Saving consent preferences.

Member 2 and Member 3 integration is required for:

- Setting critical_since when entering Critical.
- Preserving critical_since while remaining Critical.
- Clearing critical_since when leaving Critical.
- Assigning a new timestamp when re-entering Critical.

Consent and Critical timestamps must be revalidated
before automatic listing creation.

## 12. Proposed Integration Test Plan

| Test Scenario | Expected Result |
|---|---|
| Eligible automatic rescue candidate | Listing created |
| Use Soon automatic rescue request | Rejected |
| Critical item below 24 hours | Rejected |
| Critical item at exactly 24 hours | Eligible if other conditions pass |
| Consent disabled | Rejected |
| Consent withdrawn before creation | Rejected |
| Missing Critical timestamp | Rejected |
| Expired food | Rejected |
| Food expiring today | Rejected |
| Existing open listing | Duplicate prevented |
| Existing locked listing | Duplicate prevented |
| Invalid pickup window | Rejected |
| Pickup deadline reaches expiry date | Rejected |
| Valid manual sharing request | Listing created |
| Unauthorized manual sharing request | Rejected |
| Valid claim request | Claim created |
| Concurrent claim requests | Only one active claim created |
| Expired claim with valid listing | Listing reopened |
| Expired claim with expired food | Listing closed |
| Completed claim timeout check | No modification |
| Repeated scheduler execution | No duplicate actions |
| Concurrent listing requests | No duplicate active listings |
| Database transaction failure | Changes rolled back |

These tests are planned integration tests.

They have not yet been executed against Member 5's
implementation.

## 13. Integration Activation Checklist

- [ ] Member 5 listing creation service available.
- [ ] Listing creation interface confirmed.
- [ ] Claim timeout interface confirmed.
- [ ] User-facing consent settings integrated.
- [ ] Critical timestamp lifecycle integrated.
- [ ] Pickup window policy confirmed.
- [ ] Food safety validation confirmed.
- [ ] Database transaction protection verified.
- [ ] Duplicate listing prevention verified.
- [ ] Duplicate claim prevention verified.
- [ ] Manual Share It integration completed.
- [ ] Automatic listing creation tested.
- [ ] Claim timeout processing tested.
- [ ] Automatic rescue action messages implemented.
- [ ] Impact logging integration coordinated.
- [ ] Complete regression test suite passed.
- [ ] Team integration approval obtained.

Automatic listing creation must remain disabled until
the required activation conditions are satisfied.

## 14. Coordination Status

### 23 December 2026

- Member 5 confirmed that sharing and claim management
  implementation had not yet been completed.
- Integration responsibilities were discussed.
- UTC timestamp conventions were discussed.
- All three database migration files were shared
  with Member 5.
- Listing creation and claim timeout interfaces
  were requested.

### 24 December 2026

- Latest remote Member 5 branch was checked.
- No new sharing implementation commits were found.
- The develop branch was checked.
- No additional develop commits required merging.
- Proposed sharing and rescue integration requirements
  were documented.

## 15. Current Limitations

- Member 5 implementation is not yet available.
- Listing creation interfaces remain unconfirmed.
- Claim timeout interfaces remain unconfirmed.
- Automatic listing creation remains disabled.
- Share It remains pending integration.
- End-to-end integration tests remain pending.

This document prepares the integration requirements
without implementing or duplicating Member 5's module.

## 16. Related Documentation

- docs/rescue-management.md
- docs/auto-rescue-migration-proposal.md

Last updated: 24 December 2026
