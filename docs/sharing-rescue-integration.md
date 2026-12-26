
# Sharing and Rescue Integration Contract

## 1. Purpose

This document defines the integration requirements
between Rescue Decision Management and Food Sharing
and Claim Management.

- Prepared by: Member 4
- Created: 24 December 2026
- Last updated: 26 December 2026
- Target: Semester 1
- Deadline: 5 January 2027
- Status: Implementation reviewed; integration pending

The detailed interfaces require confirmation from
Member 5 before integration and activation.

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

Missing Critical timestamps must not be replaced
with item creation timestamps.

Any additional database changes require team coordination.

## 4. Member 5 Implementation Review

### Review Date

26 December 2026

### Reviewed Branch

member5/sharing-claims

### Reviewed Commit

78896d1

Commit message:

Complete Member 5 food sharing and claim management

### Files Introduced

- routes/sharing.py
- templates/listings.html
- templates/claims.html

The reviewed commit introduced 699 lines across
three files.

### Implemented Functionality Observed

The sharing routes contain implementations for:

- Listing creation.
- Listing display.
- Pickup window editing.
- Listing closure.
- Claim creation.
- Claim display.
- Claim window updates.
- Owner and receiver pickup confirmation.
- Request-triggered expired claim processing.
- Shared food impact logging.

These features were identified through source code
review. Their runtime behaviour has not yet been
verified by Member 4.

### Missing Business Logic Module

The sharing routes import the following functions
from logic/sharing.py:

- calculate_claim_expiry
- can_user_claim_listing
- is_both_confirmed
- validate_claim_window
- validate_listing_dates

The logic/sharing.py file was not present in the
reviewed remote branch.

This prevents verification of the imported functions
and would cause an import failure when loading the
sharing routes if the module remains unavailable.

Member 5 has been informed.

## 5. Integration Issues Identified

### 5.1 Reusable Listing Creation

Listing creation is currently implemented directly
inside the Flask listings route.

A reusable listing creation service is required so
that Member 4 can create listings without simulating
HTTP requests or duplicating database operations.

### 5.2 Duplicate Listing Prevention

The current listing route checks the item status
before inserting a listing.

The reviewed implementation does not demonstrate
row-level locking during listing creation or an
explicit check for existing open or locked listings.

Concurrent manual and automatic requests must not
create duplicate active listings.

### 5.3 Claim Timeout Processing

The current implementation contains:

    _expire_overdue_claims(conn, cursor)

This helper is invoked by sharing routes.

A reusable background-compatible timeout service
is required for APScheduler integration.

The current helper reopens locked listings without
checking food expiry or pickup window eligibility.

Expired food and expired pickup windows must not
be reopened.

The helper also commits internally. Transaction
ownership must be clarified to avoid committing
an enclosing operation prematurely.

### 5.4 Timestamp Consistency

The timeout helper currently uses datetime.now().

The timestamp conventions of the missing sharing
logic functions cannot yet be verified.

UTC timestamp handling must be agreed and verified
before integration.

### 5.5 Authentication and Authorization

The current user identification helper accepts
a user ID from request parameters when authenticated
session information is unavailable.

User identity must be obtained from a trusted
authenticated session or authentication context.

Request-supplied user IDs must not establish
authenticated identity.

Access control for listing and claim information
must follow the agreed application policy.

### 5.6 CSRF Protection

Sharing routes that modify database records must
have appropriate CSRF protection.

CSRF protection is not demonstrated in the
reviewed sharing route implementations.

### 5.7 Claim and Pickup Deadline Validation

Claim creation must verify:

- The listing remains open.
- The food remains eligible.
- The pickup window has not expired.
- No conflicting active claim exists.
- The claim expiry does not exceed the pickup deadline.

Claim window updates and pickup confirmations
must revalidate the current claim state and deadlines.

### 5.8 Food Item Status Consistency

Closing a listing currently restores Listed
items to Safe status.

The correct status must instead follow the agreed
inventory and risk classification rules.

Expired or Critical food must not automatically
be classified as Safe.

### 5.9 Impact Logging

The reviewed pickup confirmation route records
a fixed weight of 0.50 kg.

Impact weight calculation must be coordinated
with Member 6.

The fixed value must not be represented as a
verified measurement of the actual food weight.

### 5.10 Invalid Input Handling

Invalid pickup datetime values must be rejected
with appropriate validation messages.

Malformed user IDs and missing form fields must
not cause unhandled application errors.

## 6. Proposed Listing Creation Interface

Original suggested service interface:

    create_listing(
        item_id,
        owner_id,
        pickup_start,
        pickup_end,
        source
    )

Member 5 subsequently proposed the following
reusable service name:

    create_sharing_listing(...)

The final function name, location, parameters,
transaction ownership and return format remain
subject to confirmation.

Supported proposed source values:

- manual
- automatic

The source parameter does not require a new
database column unless separately approved.

### Required Validation

Before creating a listing, the service must verify:

- The food item exists.
- The owner is valid.
- The food item belongs to the owner.
- The item has an eligible sharing status.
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

All relevant conditions must be checked again
within the transaction before listing creation.

## 7. Automatic Rescue Integration Flow

1. APScheduler runs automatic rescue detection.
2. The scheduler retrieves potential candidates.
3. Member 4 validates automatic rescue eligibility.
4. Eligible candidates are passed to the listing service.
5. The service revalidates current database records.
6. A valid pickup window is established.
7. The listing is created within a transaction.
8. The item status is updated to Listed.
9. The transaction is committed.
10. A successful automatic rescue action is recorded.

If validation or listing creation fails, no partial
database changes should remain.

Automatic rescue detection currently remains read-only.

## 8. Manual Share It Integration

The existing Share It route performs initial validation.

After Member 5 integration, the route should call
the shared listing creation service.

Manual sharing requires an authenticated owner
and a valid CSRF token.

Manual rescue sharing supports eligible Use Soon
and Critical items subject to expiry and food
safety validation.

Manual sharing does not require automatic sharing
consent or the automatic 24-hour waiting period.

The Share It button must remain disabled until
the listing creation service is integrated and tested.

## 9. Claim Management Requirements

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

## 10. Proposed Claim Timeout Interface

Suggested service interface:

    process_expired_claims(now_utc)

The service must operate independently of Flask
request and session contexts.

The final interface requires confirmation
from Member 5.

### Expected Behaviour

- Identify expired active claims.
- Revalidate the current claim and listing state.
- Mark expired active claims as expired.
- Reopen listings only when sharing remains valid.
- Restore the item status to Listed when reopened.
- Close listings that are no longer eligible.
- Prevent expired food from becoming available again.
- Prevent reopening expired pickup windows.
- Preserve completed claims.
- Prevent repeated processing of expired claims.

For closed listings, the food item status must
follow the agreed inventory and risk rules.

Claim timeout processing must not incorrectly mark
food as used, shared or wasted.

## 11. Database Transaction Consistency

Listing creation, claiming and timeout processing
must preserve database consistency.

Required protections include:

- Parameterized SQL queries.
- Database transactions.
- Appropriate row-level locking.
- Consistent lock acquisition order.
- Validation after acquiring relevant locks.
- Clearly defined transaction ownership.
- Commit only after successful operations.
- Rollback when an operation fails.
- Database connection and cursor cleanup.

Concurrent manual and automatic listing requests
must not create duplicate active listings.

Repeated scheduler execution must not create
duplicate listings or repeatedly process actions.

Scheduler overlap protection alone is insufficient
to guarantee database-level consistency.

## 12. Timestamp Conventions

The following timestamps should use UTC:

- Critical timestamps.
- Pickup start timestamps.
- Pickup end timestamps.
- Claim expiration timestamps.
- Scheduler processing timestamps.

Existing timestamp conventions must be reviewed
before integrating or converting database records.

Food expiry dates are stored as DATE values.

Expiry dates must be evaluated using the agreed
local application date rather than the UTC
calendar date.

The current conservative rescue policy excludes
food expiring on or before the current local date.

Pickup deadlines must be checked against the
beginning of the expiry date in the agreed
application timezone.

A future expiry date alone does not guarantee
food safety.

## 13. Consent and Timestamp Dependencies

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

## 14. Proposed Integration Test Plan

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
| Malformed pickup datetime | Validation error |
| Pickup deadline reaches expiry date | Rejected |
| Valid manual sharing request | Listing created |
| Unauthorized manual sharing request | Rejected |
| Unauthenticated request with supplied user ID | Rejected |
| Missing or invalid CSRF token | Rejected |
| Valid claim request | Claim created |
| Concurrent claim requests | Only one active claim created |
| Claim expiry exceeds pickup deadline | Rejected or safely limited |
| Expired claim with valid listing | Listing reopened |
| Expired claim with expired food | Listing closed |
| Expired claim with expired pickup window | Listing closed |
| Completed claim timeout check | No modification |
| Overdue claim confirmation | Rejected |
| Repeated scheduler execution | No duplicate actions |
| Concurrent listing requests | No duplicate active listings |
| Database transaction failure | Changes rolled back |
| Repeated pickup confirmation | No duplicate impact records |
| Listing closure | Correct risk status restored |

These are planned integration tests.

They have not yet been executed against
Member 5's implementation.

## 15. Member 4 Testing Status

### 26 December 2026

The existing Member 4 scheduler remains read-only.

Additional scheduler edge case tests were added
in tests/test_scheduler_edge_cases.py.

The tests cover additional scenarios involving:

- Invalid consent values.
- Invalid expiry dates.
- Future Critical timestamps.
- Mixed rescue candidates.
- Database failure handling.
- Database connection cleanup.

### Verified Test Results

| Test Suite | Result |
|---|---|
| Existing scheduler unit tests | 9 passed |
| Additional scheduler edge case tests | 16 passed |
| Complete current project test suite | 143 passed |
| Failed tests | 0 |
| Skipped tests | 0 |

The complete current project test suite passed
with database testing enabled.

These results apply to the current Member 4
development branch before Member 5 integration.

They do not establish that Member 5's sharing
implementation has passed integration testing.

### Related Commit

d8bf7b7

Add scheduler edge case and failure handling tests

## 16. Integration Activation Checklist

- [x] Initial Member 5 sharing implementation reviewed.
- [x] Missing sharing logic module identified.
- [x] Integration issues communicated to Member 5.
- [x] Current Member 4 regression test suite passed.
- [ ] Member 5 sharing logic module available.
- [ ] Sharing route imports verified.
- [ ] Listing creation service available.
- [ ] Listing creation interface confirmed.
- [ ] Claim timeout interface confirmed.
- [ ] Authentication safeguards verified.
- [ ] CSRF protection verified.
- [ ] User-facing consent settings integrated.
- [ ] Critical timestamp lifecycle integrated.
- [ ] Pickup window policy confirmed.
- [ ] Food safety validation confirmed.
- [ ] UTC timestamp consistency verified.
- [ ] Database transaction protection verified.
- [ ] Duplicate listing prevention verified.
- [ ] Duplicate claim prevention verified.
- [ ] Manual Share It integration completed.
- [ ] Automatic listing creation tested.
- [ ] Claim timeout processing tested.
- [ ] Automatic rescue action messages implemented.
- [ ] Impact logging integration coordinated.
- [ ] Post-integration regression test suite passed.
- [ ] Team integration approval obtained.

Automatic listing creation must remain disabled
until the required activation conditions are satisfied.

## 17. Coordination Status

### 23 December 2026

- Member 5 confirmed that sharing and claim
  management implementation was incomplete.
- Integration responsibilities were discussed.
- UTC timestamp conventions were discussed.
- All three database migration files were shared.
- Listing creation and timeout interfaces were requested.

### 24 December 2026

- The remote Member 5 branch was checked.
- No new sharing implementation commits were found.
- The develop branch was checked.
- No additional develop commits required merging.
- Proposed integration requirements were documented.

### 26 December 2026

- Member 5 reported completing the sharing module.
- Remote commit 78896d1 was identified.
- The sharing route implementation was reviewed.
- The missing logic/sharing.py module was identified.
- Reusable service requirements were communicated.
- Claim timeout safety requirements were communicated.
- Member 5 acknowledged the missing implementation.
- Member 5 proposed reusable sharing service interfaces.
- Final service signatures remain unconfirmed.
- No additional develop commits required merging
  at the time of the branch check.
- Member 4 scheduler edge case tests were completed.
- All 143 current project tests passed.
- Automatic listing creation remains disabled.

## 18. Current Limitations

- Member 5 has provided an initial implementation,
  but the reviewed branch is incomplete.
- The required sharing logic module is missing
  from the reviewed commit.
- Listing creation interfaces remain unconfirmed.
- Claim timeout interfaces remain unconfirmed.
- Identified security and consistency issues
  require resolution and verification.
- Automatic listing creation remains disabled.
- Share It remains pending integration.
- End-to-end sharing integration tests remain pending.

Member 4 will not duplicate Member 5's implementation.

Integration will proceed after the required services
are available, reviewed and tested.

## 19. Scope Control

This document covers Semester 1 integration only.

Advanced rescue forecasting, simulation and other
Semester 2 functionality are outside the current
implementation scope.

## 20. Related Documentation

- docs/rescue-management.md
- docs/auto-rescue-migration-proposal.md

Last updated: 26 December 2026
