# Rescue Decision Management

## 1. Overview

The Rescue Decision Management module supports food waste
prevention through manual and automatic rescue decisions.
It allows users to identify at-risk food items and take
appropriate rescue actions before food expires.

## 2. Module Responsibility

- Member: Member 4
- Module: Rescue Decision Management
- Development branch: `member4/rescue-management`
- Target: Semester 1
- Deadline: 5 January 2027
- Last updated: 27 December 2026

## 3. Technologies Used

- Python
- Flask
- MySQL
- HTML
- CSS
- Jinja2
- JavaScript
- Git and GitHub
- APScheduler
- Pytest

## 4. Current Implementation

### 4.1 Auto-Rescue Interface

- Displays food items belonging to the logged-in user.
- Displays items with Use Soon and Critical statuses.
- Sorts food items by expiry date.
- Displays the total number of at-risk food items.
- Provides rescue decision buttons.
- Supports light and dark themes.
- Includes responsive table styling.
- Displays colour-coded risk status badges.
- Highlights the active Auto-Rescue navigation link.
- Displays the current automatic sharing activation status.
- Explains automatic rescue eligibility requirements.
- Provides guidance on manual rescue decisions.
- Displays individual food expiry warnings.
- Includes food safety guidance.

### 4.2 Use It Functionality

- Allows users to record food items that have already been used.
- Displays a confirmation prompt before submission.
- Validates user authentication.
- Validates CSRF tokens.
- Validates food ownership.
- Validates rescue eligibility.
- Prevents resolution of items with active sharing listings.
- Updates the food item status to Resolved.
- Displays success and error messages.

The Use It action records previous food usage.

It does not recommend consuming expired or unsafe food.

### 4.3 Share It Functionality

The initial Share It backend route has been implemented.

Current validation includes:

- User authentication.
- CSRF token validation.
- Food ownership verification.
- Rescue eligibility verification.
- Active listing verification.

Actual listing creation is pending integration with
Member 5's Food Sharing and Claim Management module.

The Share It frontend button remains disabled until
integration is completed and tested.

### 4.4 Automatic Rescue Eligibility

Automatic rescue decision logic has been implemented
and integrated with the MySQL database.

An item must satisfy the following conditions:

- Food status must be Critical.
- The 24-hour waiting period must have passed.
- Explicit user consent must be provided.
- No active sharing listing must exist.
- A valid Critical timestamp must exist.
- The expiry date must be valid and in the future.

Items with Use Soon status remain eligible for manual
rescue but are not eligible for automatic rescue.

The scheduler retrieves user consent and Critical
timestamps directly from the database.

Automatic listing creation remains pending.

### 4.5 Expired Food Protection

Expiry-date validation has been implemented in the
automatic rescue decision logic.

The following items are excluded:

- Food with an expiry date in the past.
- Food expiring on the current date.
- Food with a missing expiry date.
- Food with an invalid expiry date.

Invalid expiry validation inputs are rejected
conservatively.

Food with a future expiry date may qualify only when
all other automatic rescue conditions are satisfied.

A conservative date-based rule is used because the
database stores expiry dates without expiry times.

A future expiry date alone does not guarantee food safety.

### 4.6 APScheduler Integration

The background scheduler has been implemented using
APScheduler.

Current functionality includes:

- Automatic rescue checks every five minutes.
- MySQL database connectivity.
- Detection of Critical food items.
- Retrieval of user automatic sharing consent.
- Retrieval of Critical timestamps.
- Validation of the 24-hour waiting period.
- Exclusion of items with open or locked listings.
- Expiry-date validation.
- UTC-based Critical timestamp comparisons.
- Separate local-date expiry validation.
- Logging of eligible rescue candidate counts.
- Logging of excluded ineligible items.
- Returning eligible automatic rescue candidates.
- Database error handling.
- Database connection and cursor cleanup.
- Prevention of overlapping instances of the rescue job
  within the scheduler.
- Scheduler shutdown handling.

The scheduler currently performs read-only detection.

It does not automatically create sharing listings or
modify food item records.

Scheduler overlap protection does not replace database
transaction and concurrency protection.

### 4.7 Timestamp Management

Critical timestamps are intended to be stored in UTC
using the critical_since database column.

The scheduler uses UTC when calculating the 24-hour
automatic rescue waiting period.

Food expiry dates are evaluated separately using the
application host's local date.

This prevents UTC date differences from incorrectly
affecting local expiry-date validation.

The production application timezone must be configured
consistently with the team's expiry-date policy.

Critical timestamp creation, preservation and clearing
during food status transitions require integration with
the Food Inventory and Food Risk Management modules.

### 4.8 Timestamp Normalization and Validation

Additional timestamp validation was implemented on
24 December 2026.

The normalize_utc_timestamp helper provides consistent
UTC timestamp handling.

Current functionality includes:

- Normalization of timezone-aware datetime values to UTC.
- Support for naive datetime values interpreted as UTC.
- Rejection of missing timestamps.
- Rejection of invalid timestamp types.
- Rejection of future Critical timestamps.
- Handling of timestamp conversion errors.
- Consistent comparison of aware and naive timestamps.
- Conservative rejection of invalid expiry validation inputs.

These improvements reduce incorrect eligibility decisions
caused by invalid or inconsistent timestamp values.

### 4.9 Sharing and Rescue Integration Contract

An integration contract has been prepared to coordinate
Rescue Management with Food Sharing and Claim Management.

Document:

`docs/sharing-rescue-integration.md`

The contract covers:

- Manual Share It integration.
- Automatic listing creation.
- Listing creation interface requirements.
- Active listing and duplicate prevention.
- Pickup window validation.
- Claim timeout coordination.
- Authentication requirements.
- Transaction and concurrency requirements.
- Timestamp conventions.
- Error handling expectations.
- Integration testing requirements.
- Automatic sharing activation conditions.

The initial contract was prepared on 24 December 2026.

It was updated on 26 December 2026 following a review
of Member 5's initial sharing implementation.

Current status:

Implementation reviewed; integration pending.

The contract does not represent an implemented
sharing or claim processing service.

### 4.10 Food Expiry Warnings

Individual food expiry warnings were implemented on
25 December 2026.

The get_expiry_warning helper supports:

- Food with past expiry dates.
- Food expiring on the current date.
- Food with future expiry dates.
- Missing expiry dates.
- Invalid expiry dates.
- Datetime expiry values.
- Invalid current-time inputs.

The Auto-Rescue interface displays appropriate expiry
warnings when required.

Warning styles support light and dark themes.

Manual rescue guidance distinguishes recording previous
food usage from recommendations about food consumption.

Expiry warnings do not replace automatic rescue
eligibility validation.

### 4.11 Automated Route Validation

Automated rescue route validation tests were added
on 25 December 2026.

Test file:

`tests/test_rescue_routes.py`

The tests provide automated coverage of rescue route
validation and existing security protections.

These tests supplement the previously performed
manual Flask test client checks.

Actual sharing listing creation remains outside
the current route implementation.

### 4.12 Scheduler Edge Cases and Failure Handling

Additional scheduler tests were implemented on
26 December 2026.

Test file:

`tests/test_scheduler_edge_cases.py`

The additional tests cover:

- Invalid automatic sharing consent values.
- Invalid expiry dates.
- Future Critical timestamps.
- Mixed eligible and ineligible rescue candidates.
- Database connection failures.
- Database cursor creation failures.
- Database failure handling.
- Database resource cleanup.
- Preservation of read-only scheduler behaviour.

All 16 additional scheduler tests passed.

These tests strengthen confidence in the existing
candidate detection process without activating
automatic listing creation.

## 5. Security Implementation

The module includes the following security measures:

- Session-based authentication.
- CSRF token generation and validation.
- Food ownership verification.
- Parameterized SQL queries.
- Rescue eligibility validation.
- Database row locking during rescue validation.
- Transaction management.
- Database connection and cursor cleanup.
- Active listing protection.
- Automatic rescue expiry-date validation.
- Rejection of missing or invalid expiry dates.
- Explicit automatic sharing consent validation.
- Automatic sharing disabled by default.
- Exclusion of items without Critical timestamps.
- Rejection of invalid Critical timestamps.
- Rejection of future Critical timestamps.
- UTC timestamp normalization.
- Read-only automatic rescue candidate detection.

Security protections must also be verified across
the integrated sharing and claim management module.

## 6. Application Routes

| Method | Route | Purpose |
|---|---|---|
| GET | `/auto-rescue` | Display at-risk food items |
| POST | `/auto-rescue/use/<item_id>` | Record food as already used |
| POST | `/auto-rescue/share/<item_id>` | Validate a sharing request |

## 7. Database Integration

The module currently interacts with the following
database tables:

### Users

- Retrieves automatic sharing consent.
- Associates food items with their owners.
- Validates explicit consent for automatic rescue.

### Items

- Retrieves at-risk food items.
- Validates food ownership.
- Checks food status.
- Retrieves food expiry dates.
- Retrieves Critical timestamps.
- Updates resolved food items.
- Detects eligible automatic rescue candidates.

### Listings

- Checks for existing open or locked listings.
- Rejects rescue actions when an active listing exists.
- Excludes items with active listings from automatic
  rescue candidate detection.

### 7.1 Automatic Rescue Database Migration

Migration file:

`db/migrations/003_add_auto_rescue_columns.sql`

The migration introduces the following columns:

| Table | Column | Data Type | Default |
|---|---|---|---|
| Users | auto_share_consent | BOOLEAN NOT NULL | FALSE |
| Items | critical_since | DATETIME | NULL |

The database migration was approved by the team,
implemented and applied to the local development database.

Verified migration results at the time of application:

- All seven existing users had consent disabled.
- All eleven existing food items had NULL Critical timestamps.
- No existing users were automatically opted in.
- No unverified Critical timestamps were assigned.

The migration was committed and pushed to GitHub.

Migration commit: `a7c0b49`

The migration must only be applied once to each database.

Additional migration information is available in:

`docs/auto-rescue-migration-proposal.md`

### 7.2 Pending Database Integration

- User-facing consent settings.
- Critical timestamp lifecycle management.
- Automatic listing creation.
- Claims integration.
- ImpactLog integration.
- Integrated transaction and concurrency protection.

Database changes require coordination with the relevant
team members.

## 8. Testing

### 8.1 Manual Testing

Manual testing was performed using the browser,
Flask test client and MySQL database.

| Test | Result |
|---|---|
| Auto-Rescue page loading | Passed |
| At-risk food display | Passed |
| Rescue eligibility validation | Passed |
| Use It status update | Passed |
| Use It missing CSRF token rejection | Passed |
| Share It missing CSRF token rejection | Passed |
| Share It invalid CSRF token rejection | Passed |
| Share It ownership rejection | Passed |
| Share It eligibility rejection | Passed |
| Active listing protection | Passed |
| Valid Share It request validation | Passed |
| Success and error messages | Passed |
| Sidebar highlighting | Passed |
| Light mode | Passed |
| Dark mode | Passed |
| Desktop table layout | Passed |
| Simulated mobile light mode | Passed |
| Simulated mobile dark mode | Passed |
| Mobile table horizontal scrolling | Passed |
| Browser console inspection | No issues observed |

Responsive browser testing was performed using a
simulated mobile viewport of 400 by 816 pixels.

Horizontal scrolling allowed access to the rescue
decision buttons on smaller screens.

Physical mobile device testing remains pending.

### 8.2 Rescue Decision Unit Testing

Automated tests are maintained in:

`tests/test_rescue.py`

| Test Category | Number of Tests |
|---|---:|
| Rescue action validation | 3 |
| Risk status validation | 4 |
| 24-hour timing validation | 4 |
| Automatic rescue eligibility | 9 |
| Expiry protection | 10 |
| Additional timestamp and eligibility edge cases | 15 |
| Total | 45 |

The additional tests cover:

- UTC timestamp normalization.
- Timezone-aware timestamp handling.
- Naive timestamp handling.
- Invalid timestamp rejection.
- Missing timestamp rejection.
- Future timestamp rejection.
- Timezone compatibility.
- Additional expiry validation edge cases.

Verified standalone results:

- Test date: 24 December 2026
- Total tests: 45
- Passed: 45
- Failed: 0
- Execution time: 0.11 seconds

Run the automated tests using:

    python -m pytest tests/test_rescue.py -v

### 8.3 Scheduler Unit Testing

Automated scheduler tests are maintained in:

`tests/test_scheduler.py`

The scheduler tests cover:

- Eligible automatic rescue candidates.
- Disabled automatic sharing consent.
- Items below the 24-hour waiting period.
- Items reaching exactly 24 hours.
- Missing Critical timestamps.
- Expired food protection.
- UTC and local-date midnight boundaries.
- Empty candidate results.
- Active listing exclusion query.

Latest verified standalone results:

- Test date: 26 December 2026
- Total tests: 9
- Passed: 9
- Failed: 0
- Execution time: 0.41 seconds

Run the scheduler tests using:

    python -m pytest tests/test_scheduler.py -v

### 8.4 Live Database Testing

Live scheduler database tests are maintained in:

`tests/test_scheduler_db.py`

The test verifies automatic rescue candidate detection
using actual MySQL database records.

Verified standalone results:

- Test date: 23 December 2026
- Total tests: 1
- Passed: 1
- Failed: 0
- Execution time: 0.29 seconds

Live database tests must only be executed against a
local development or dedicated test database.

Run the live database test using PowerShell:

    $env:RUN_DB_TESTS = "1"
    python -m pytest tests/test_scheduler_db.py -v

### 8.5 Rescue Route Testing

Automated route tests are maintained in:

`tests/test_rescue_routes.py`

These tests were added on 25 December 2026.

The tests cover existing rescue route validation
and security behaviour.

Run the route tests using:

    python -m pytest tests/test_rescue_routes.py -v

The route tests passed as part of the combined
project test suite on 26 December 2026.

### 8.6 Expiry Warning Testing

Automated expiry warning tests are maintained in:

`tests/test_rescue_expiry.py`

The tests were added on 25 December 2026.

Test coverage includes:

- Past expiry dates.
- Current-day expiry dates.
- Future expiry dates.
- Missing expiry dates.
- Invalid expiry dates.
- Datetime expiry values.
- Invalid current-time inputs.

Run the expiry warning tests using:

    python -m pytest tests/test_rescue_expiry.py -v

The expiry warning tests passed as part of the
combined project test suite on 26 December 2026.

### 8.7 Scheduler Edge Case Testing

Additional automated scheduler tests are maintained in:

`tests/test_scheduler_edge_cases.py`

Latest verified standalone results:

- Test date: 26 December 2026
- Total tests: 16
- Passed: 16
- Failed: 0
- Execution time: 0.14 seconds

Run the additional scheduler tests using:

    python -m pytest tests/test_scheduler_edge_cases.py -v

The scheduler now has 25 unit tests across its
two scheduler unit test files.

### 8.8 Combined Project Testing

The develop branch was merged into the Member 4
development branch on 23 December 2026.

The app.py merge conflict was resolved while preserving
both Rescue Management and Risk and Recipe functionality.

The complete project test suite was executed with
live database testing enabled on 26 December 2026.

| Test Category | Passed |
|---|---:|
| Rescue decision unit tests | 45 |
| Original scheduler unit tests | 9 |
| Additional scheduler edge case tests | 16 |
| Scheduler live database test | 1 |
| Other project tests, including rescue route and expiry tests | 72 |
| Total | 143 |

Latest verified results:

- Test date: 26 December 2026
- Total tests: 143
- Passed: 143
- Failed: 0
- Skipped: 0
- Success rate: 100%
- Execution time: 0.95 seconds

### 8.9 Test Progress History

| Date | Passing Project Tests |
|---|---:|
| 23 December 2026 | 77 |
| 24 December 2026 | 92 |
| 26 December 2026 | 143 |

Run the complete test suite using:

    python -m pytest -v

To include live database tests using PowerShell:

    $env:RUN_DB_TESTS = "1"
    python -m pytest -v

To disable live database testing afterward:

    Remove-Item Env:RUN_DB_TESTS

Passing the current test suite does not establish
that pending sharing and claim integration is complete.

Member 5's latest implementation has not yet been
integrated into the Member 4 development branch.

### 8.10 Pending Testing

- Physical mobile device testing.
- User-facing consent settings integration testing.
- Critical timestamp lifecycle integration testing.
- Automatic listing creation testing.
- Manual Share It listing creation testing.
- Duplicate listing prevention integration testing.
- Concurrent listing creation testing.
- Pickup window integration testing.
- Claim timeout integration testing.
- Expired listing reopening protection testing.
- Impact logging integration testing.
- Complete module integration testing.
- Production scheduler testing.

## 9. Planned Features

### Pending Core Integration

- Complete Share It integration.
- User-facing automatic sharing consent settings.
- Critical timestamp lifecycle management.
- Automatic listing creation.
- Automatic rescue action messages.
- Claim timeout coordination.
- Impact logging integration.
- Additional automated integration testing.
- Production scheduler configuration.

### Advanced Features

- Item Journey.
- Rescue Chain tracking.
- Rescue Score calculation and breakdown.
- Rescue Forecast.
- What-if Simulator.
- Rescue preview and acceptance.

Advanced functionality is outside the current
Semester 1 implementation milestone.

No advanced feature implementation has been started.

## 10. Module Dependencies

- Member 1: User Management and consent settings.
- Member 2: Food Inventory Management.
- Member 3: Food Risk Management and Critical timestamps.
- Member 5: Food Sharing and Claim Management.
- Member 6: Impact and Insights Management.

### 10.1 Sharing Integration Dependency

On 26 December 2026, Member 5 reported completion
of the sharing and claim management implementation.

The latest remote sharing branch was fetched and reviewed.

Branch:

`origin/member5/sharing-claims`

Latest reviewed commit:

`78896d1`

Commit description:

Complete Member 5 food sharing and claim management

The commit introduces:

- routes/sharing.py
- templates/listings.html
- templates/claims.html

The sharing route implementation was reviewed before
integration with the Member 4 module.

### 10.2 Identified Integration Blockers

The following issues were identified during the review:

- logic/sharing.py is missing from the remote branch.
- Sharing routes import functions from the missing module.
- A reusable listing creation service is not yet available.
- Claim timeout processing is currently implemented
  within the sharing routes.
- Independent background timeout processing is pending.
- Expired food reopening protection requires improvement.
- Pickup window expiry protection requires improvement.
- Authentication safeguards require review.
- CSRF protection requires verification.
- Duplicate listing protection requires improvement.
- Transaction and row-locking consistency require review.
- UTC timestamp conventions require confirmation.

The missing logic module could prevent the sharing
routes from being imported successfully.

These findings were communicated to Member 5.

Member 5 acknowledged the missing module and proposed
reusable service interfaces for further implementation.

The proposed interfaces have not yet been confirmed
or verified through executable integration tests.

### 10.3 Integration Decision

Member 5's implementation will not be merged into
the Member 4 branch until the required fixes and
integration safeguards are available for review.

The following features remain inactive:

- Manual Share It listing creation.
- Automatic sharing listing creation.
- Background claim timeout processing.

The existing read-only rescue scheduler remains
independent of the incomplete sharing implementation.

Detailed findings and integration requirements are
maintained in:

`docs/sharing-rescue-integration.md`

### 10.4 Shared Development Branch Status

The remote develop branch was checked on
26 December 2026.

No additional develop commits were missing from
the Member 4 development branch at the time
of verification.

No additional develop merge was required.

### 10.5 Proposed Integration Sequence

1. Member 5 completes the missing sharing logic.
2. Member 5 commits and pushes the required fixes.
3. Member 4 reviews the updated implementation.
4. The team confirms the reusable service interfaces.
5. The team verifies timestamp and pickup window policies.
6. The required branches are integrated through develop.
7. Manual Share It is connected to the listing service.
8. Automatic listing creation is connected to the scheduler.
9. Claim timeout processing is connected to the scheduler.
10. Integration and regression tests are executed.
11. Automatic sharing is activated only after approval
    and successful verification.

## 11. Development Status

Last updated: 27 December 2026

### Completed

- Manual Auto-Rescue interface.
- Use It functionality.
- Initial Share It backend validation.
- Authentication and CSRF protection.
- Active listing protection.
- Background scheduler implementation.
- Critical-only automatic rescue eligibility.
- 24-hour decision logic.
- Consent decision logic.
- Expired food protection.
- Automatic rescue database migration.
- Consent database retrieval.
- Critical timestamp database retrieval.
- UTC timestamp handling.
- Separate local-date expiry validation.
- Database-backed automatic rescue candidate detection.
- Scheduler unit testing.
- Scheduler live database testing.
- Develop branch integration.
- Merge conflict resolution.
- Automatic sharing status and eligibility guidance.
- Simulated mobile responsive layout testing.
- UTC timestamp normalization.
- Invalid and future timestamp rejection.
- Additional timestamp and eligibility edge-case tests.
- Sharing and rescue integration contract.
- Automated rescue route validation tests.
- Individual food expiry warnings.
- Improved food safety guidance.
- Automated expiry warning tests.
- Additional scheduler edge case tests.
- Scheduler database failure handling tests.
- Member 5 initial implementation review.
- Integration blocker documentation.
- Integration safeguard documentation.
- 143 passing project tests.

### Pending

- Member 5 missing sharing logic implementation.
- Confirmation of sharing integration interfaces.
- User-facing consent settings integration.
- Critical timestamp lifecycle integration.
- Complete Share It functionality.
- Automatic listing creation.
- Automatic rescue action messages.
- Claim timeout processing.
- Impact logging integration.
- Final module integration testing.
- Physical mobile device testing.
- Production scheduler configuration.

Automatic sharing remains disabled until listing
creation, consent settings, timestamp lifecycle
management and required safety checks are integrated.

Current development focuses on Semester 1 requirements
for the 5 January 2027 deadline.

## 12. Recent Development Milestones

### 22 December 2026

- Implemented Critical-only automatic rescue eligibility.
- Implemented expired food protection.
- Documented automatic rescue database migration proposal.
- Documented team approval.
- Implemented and verified database migration 003.

### 23 December 2026

- Merged the latest develop branch.
- Resolved the app.py merge conflict.
- Integrated automatic rescue eligibility with MySQL.
- Implemented UTC timestamp comparisons.
- Separated local expiry-date validation.
- Added nine scheduler unit tests.
- Added one scheduler live database test.
- Successfully passed all 77 project tests.
- Improved the Auto-Rescue interface.
- Added automatic sharing activation guidance.
- Verified desktop and simulated mobile layouts.
- Committed and pushed scheduler and interface improvements.

### 24 December 2026

- Prepared the proposed sharing and rescue integration contract.
- Improved timestamp normalization.
- Improved automatic rescue eligibility validation.
- Added invalid and future timestamp protection.
- Improved expiry validation.
- Added 15 automated edge-case tests.
- Increased rescue decision unit tests from 30 to 45.
- Increased combined project tests from 77 to 92.
- Verified zero failed or skipped tests.
- Committed and pushed all three development improvements.

### 25 December 2026

- Checked the latest Member 5 remote branch.
- Checked the latest shared develop branch.
- Updated Rescue Management implementation documentation.
- Recorded current integration dependencies.
- Added automated rescue route validation tests.
- Implemented individual food expiry warnings.
- Improved food safety and manual rescue guidance.
- Added expiry warning styles for light and dark themes.
- Added automated expiry warning tests.
- Committed and pushed development improvements.

### 26 December 2026

- Fetched Member 5's latest sharing implementation.
- Reviewed sharing route implementation.
- Identified the missing logic/sharing.py module.
- Identified authentication and transaction safeguards.
- Identified claim timeout integration requirements.
- Communicated integration blockers to Member 5.
- Added 16 scheduler edge case and failure handling tests.
- Verified all nine original scheduler unit tests.
- Verified all 16 additional scheduler tests.
- Executed the complete project test suite.
- Successfully passed all 143 project tests.
- Verified zero failed or skipped tests.
- Updated the sharing and rescue integration contract.
- Recorded integration safeguards and activation conditions.
- Updated Rescue Management documentation.

### Recent Commit References

| Commit ID | Description |
|---|---|
| 6157451 | Implement Critical-only auto-rescue and expiry protection |
| dc45aaf | Document automatic rescue database migration proposal |
| a7c0b49 | Add automatic rescue database migration |
| 4b65aab | Merge develop into Member 4 development branch |
| 0398703 | Integrate automatic rescue eligibility with database |
| fbe4f35 | Update rescue management integration documentation |
| 251e2b8 | Improve Auto-Rescue interface and eligibility guidance |
| 93bae5b | Document sharing and rescue integration contract |
| a4f798a | Improve rescue timestamp and eligibility validation |
| 4429522 | Add rescue timestamp and eligibility edge case tests |
| b3f8575 | Improve rescue expiry warnings and food safety guidance |
| d8bf7b7 | Add scheduler edge case and failure handling tests |
| d502cd9 | Document sharing integration review and safeguards |

## 13. Semester 1 Scope Control

The current implementation focuses on core Rescue
Decision Management functionality and its required
integration with other team modules.

Advanced forecasting, simulation, rescue scoring and
other advanced functionality are not included in
the current development milestone.

The remaining development effort will prioritize
functional integration, database consistency,
security, testing and reliable operation.

## 14. Current Limitations

- Automatic rescue detection remains read-only.
- Automatic listing creation is not active.
- Share It listing creation remains pending.
- Member 5's sharing logic module is available, but full integration remains pending.
- Claim timeout scheduling remains pending.
- User-facing consent management requires integration.
- Critical timestamp lifecycle management requires integration.
- Impact logging requires coordination.
- End-to-end sharing integration tests remain pending.
- Physical mobile device testing remains pending.
- Production scheduler configuration remains pending.

The current passing test suite validates the existing
implementation, not the unfinished integrated system.

## 15. Related Documentation

- docs/auto-rescue-migration-proposal.md
- docs/sharing-rescue-integration.md

Last updated: 27 December 2026


## 16. Development Update - 27 December 2026

### 16.1 Team Integration

- Merged the latest develop branch.
- Resolved conflicts in app.py and templates/base.html.
- Preserved the Auto-Rescue blueprint and scheduler.
- Verified registration of the integrated application routes.
- Verified the Auto-Rescue interface in light and dark modes.
- Verified successful background scheduler execution and shutdown.

### 16.2 Critical Timestamp Management

The manual Use It action now updates the food item
status to Resolved and clears critical_since within
the same database transaction.

This prevents outdated Critical timestamps from
remaining on resolved food items.

### 16.3 Regression Testing

Updated existing rescue route tests and introduced
two live MySQL regression tests covering:

- Resolving Critical food items.
- Resolving Use Soon food items.
- Clearing outdated Critical timestamps.
- Successful database transaction completion.

### 16.4 Latest Test Results

| Result | Count |
|---|---:|
| Total tests | 151 |
| Passed | 151 |
| Failed | 0 |
| Skipped | 0 |

Full test suite execution time: 1.04 seconds.

Live database testing was enabled during verification.

The previous test results are retained as historical
development records.

### 16.5 Integration Dependencies

Member 3:

- Persist calculated food risk statuses.
- Record UTC timestamps when items enter Critical.
- Preserve timestamps while items remain Critical.
- Clear timestamps when items leave Critical.
- Record new timestamps when items re-enter Critical.
- Protect Listed, Claimed and Resolved statuses.

Member 5:

- The logic/sharing.py module is now available.
- Reusable sharing listing creation remains pending.
- Independent claim timeout processing remains pending.
- Transactional eligibility validation remains required.
- Duplicate listing prevention requires verification.
- Pickup deadlines and food expiry safeguards require
  further integration.

Member 1:

- Explicit automatic sharing consent management
  remains an integration dependency.

Member 6:

- Impact logging integration requires coordination.

### 16.6 Development Commits

| Commit | Description |
|---|---|
| b4a2fd0 | Merge develop and preserve Auto-Rescue integration |
| a2b761f | Clear Critical timestamp when resolving food and add regression tests |

Both commits have been pushed to the Member 4
development branch.

### 16.7 Current Implementation Status

- Manual Use It functionality: Implemented.
- Critical timestamp cleanup: Implemented.
- Automatic rescue eligibility detection: Implemented.
- Background scheduler: Implemented and verified locally.
- Manual Share It listing creation: Pending integration.
- Automatic listing creation: Not active.
- Claim timeout scheduling: Pending integration.
- End-to-end sharing verification: Pending.

Automatic rescue detection remains read-only until
the required integration safeguards are implemented
and verified.

All development remains within Semester 1 scope.
## 17. Development Update — 28 December 2026

### 17.1 Member 3 Integration Review

Reviewed the risk persistence implementation associated with PR #12, including:

- Critical timestamp lifecycle management.
- Protection of Listed, Claimed and Resolved statuses.
- Expired status handling.
- UTC timestamp normalization.
- Transaction ownership and rollback handling.
- Unit tests and live MySQL lifecycle tests.
- Recipe suggestion restrictions for expired food.

The implementation is compatible in principle with Member 4 automatic rescue eligibility requirements.

Full integration testing remains pending until the changes are merged into develop.

### 17.2 Migration 003 Integration

Received approval to publish migration 003 independently of the unfinished Member 4 functionality.

Created the separate member4/migration-003 branch from develop and cherry-picked the original migration commit a7c0b49.

Verified that the migration contains only:

- Users.auto_share_consent with a default value of FALSE.
- Items.critical_since with a default value of NULL.

The migration-only branch was published successfully.

During pull request preparation, develop was found to already contain commit 840688d. Consequently, the pull request comparison showed no remaining changes.

No separate pull request was created. The mechanism responsible for updating develop was not independently confirmed.

The team leader and Member 3 were informed of the verified migration availability.

Migration 003 was not reapplied to the local database.

### 17.3 Branch Synchronization

Synchronized member4/rescue-management with the latest develop branch.

Verified that both branches contained identical migration 003 files.

The merge completed successfully with:

- No merge conflicts.
- No unintended file changes.
- No whitespace validation errors.
- A clean working tree.

The synchronization commit was pushed successfully to the Member 4 remote branch.

### 17.4 Regression Test Results

| Result | Count |
|---|---:|
| Total tests | 151 |
| Passed | 151 |
| Failed | 0 |
| Skipped | 0 |

Full regression test execution time: 1.10 seconds.

Live MySQL database testing was enabled during verification and disabled afterward.

These results confirm that the existing Member 4 implementation remains functional following migration synchronization.

They do not yet establish compatibility with the unmerged Member 3 implementation.

### 17.5 Development Commits

| Commit | Description |
|---|---|
| 840688d | Add automatic rescue database migration |
| 7046640 | Synchronize develop migration 003 with rescue management |

Both commits are available on GitHub.

The first commit is a cherry-picked copy of the previously implemented migration. The second records branch synchronization.

Neither commit introduces additional rescue functionality.

The verified personal commit count before this documentation update is 30, including merge and cherry-picked commits.

### 17.6 Remaining Integration Dependencies

Member 3:

- Synchronize the risk persistence branch with develop.
- Verify migration compatibility.
- Complete regression testing and PR #12 review.

Member 5:

- Confirm Semester 1 sharing and claim management integration requirements.
- Verify transactional listing eligibility and duplicate prevention.
- Confirm pickup deadline and claim timeout safeguards.

Member 1:

- Confirm explicit automatic sharing consent management requirements.

Member 6:

- Coordinate impact logging integration where required.

### 17.7 Current Implementation Status

- Manual Use It functionality: Implemented.
- Critical timestamp cleanup: Implemented.
- Migration 003 availability in develop: Confirmed.
- Automatic rescue eligibility detection: Implemented.
- Background scheduler: Implemented.
- Existing regression tests: All passing.
- Member 3 risk persistence integration: Pending.
- Manual Share It listing creation: Pending integration.
- Automatic listing creation: Not active.
- Independent claim timeout scheduling: Pending integration and scope confirmation.

Automatic rescue detection remains read-only.

No additional Semester 2 functionality has been introduced. Further implementation will follow the confirmed Semester 1 requirements and team integration decisions.

## 18. Risk Persistence Compatibility Testing — 28 December 2026

### 18.1 Testing Objective

Verify compatibility between Member 3's risk persistence implementation and Member 4's automatic rescue eligibility detection without prematurely integrating unmerged team changes.

### 18.2 Isolated Testing Environment

A temporary local branch, `member4/risk-compatibility-test`, was used to evaluate the combined implementation.

Member 3's changes were temporarily merged for compatibility testing without permanently modifying the original Member 4 development branch.

### 18.3 Database Backup and Migration 004

Before applying migration 004, a database backup was created using MySQL Workbench.

Backup details:

- File: `rescue_loop_before_migration_004.sql`
- Tables exported: 5 of 5
- File size: 10,730 bytes
- Export date: 28 December 2026
- Export status: Successful

Migration 004 was applied successfully to the local database.

The migration adds the Expired status to the Items status ENUM while preserving the existing status values, nullable configuration and Safe default value.

The updated database schema was verified successfully.

The database backup remains outside the Git repository.

### 18.4 Risk Persistence Compatibility

The combined implementation was evaluated against the following requirements:

- Critical status detection.
- Initial Critical timestamp assignment.
- Preservation of an existing Critical timestamp.
- Timestamp reset when leaving Critical status.
- Timestamp reassignment when re-entering Critical status.
- Expired status handling.
- Protection of Listed, Claimed and Resolved statuses.
- Compatibility with automatic rescue eligibility detection.

### 18.5 New Live Database Integration Test

A new integration test was developed:

`tests/test_risk_rescue_integration_db.py`

The test evaluates the interaction between Member 3's risk persistence logic and Member 4's automatic rescue detection using a live MySQL database.

The test uses temporary database records and includes cleanup logic.

Individual integration test result:

- Passed: 1
- Failed: 0
- Execution time: 0.40 seconds

### 18.6 Combined Regression Test Results

| Result | Count |
|---|---:|
| Total tests | 168 |
| Passed | 168 |
| Failed | 0 |
| Skipped | 0 |

Execution time: 1.08 seconds.

Live MySQL database testing was enabled.

These results demonstrate compatibility under the tested conditions.

### 18.7 Safe Restoration of the Development Branch

The new integration test was backed up outside the repository.

The original test file and backup were verified using matching SHA-256 hashes.

The temporary merge was aborted successfully.

The temporary integration test was removed from the working tree after its backup was verified.

The original `member4/rescue-management` branch was restored successfully.

Member 3's unmerged implementation was not permanently integrated or pushed from the compatibility testing branch.

### 18.8 Final Member 4 Regression Testing

Following restoration of the original development branch, the full regression test suite was executed again.

| Result | Count |
|---|---:|
| Total tests | 151 |
| Passed | 151 |
| Failed | 0 |
| Skipped | 0 |

Execution time: 1.19 seconds.

Live MySQL database testing was disabled after verification.

The working tree was confirmed clean and synchronized with the remote Member 4 branch.

### 18.9 Current Limitations and Remaining Dependencies

- Member 3's permanent risk persistence integration remains pending.
- Migration 004 remains applied to the local database.
- The new integration test remains backed up separately until its dependencies are available.
- The 168 passing tests represent the temporary combined implementation, not the current Member 4 branch.
- Automatic rescue detection remains read-only.
- Automatic listing creation remains inactive.
- Sharing and claim timeout integration remain subject to team coordination and confirmed Semester 1 requirements.

### 18.10 Conclusion

Compatibility testing between risk persistence and automatic rescue detection was successful under the tested conditions.

The original Member 4 implementation remains stable, with all 151 existing regression tests passing.

No premature integration of Member 3's implementation was performed.

No additional Semester 2 functionality was introduced.

## 19. Rescue Interface Improvements and Regression Testing

Date: 29 December 2026
Branch: member4/rescue-management
Scope: Semester 1

### 19.1 Manual Rescue Interface Improvements

- Renamed the Use It button to Mark as Used.
- Clarified that the action records previous food use.
- Improved food safety guidance.
- Updated the confirmation message.
- Retained expiry warnings.
- Kept Share It disabled pending integration.

### 19.2 Interface Verification

The Auto-Rescue interface was checked in both
light and dark modes.

The updated button, expiry warnings, safety guidance
and automatic sharing notice displayed correctly.

### 19.3 Automated UI Regression Tests

Added tests/test_rescue_ui.py with six tests covering:

- Mark as Used button visibility.
- Previous-use guidance.
- Expired food warnings.
- Disabled Share It button.
- Automatic sharing availability notice.
- Manual rescue confirmation message.

All six UI tests passed in 0.22 seconds.

### 19.4 Full Regression Testing

The full test suite was executed with live MySQL
database testing enabled.

Results:

- Total tests passed: 157
- Failed tests: 0
- Skipped tests: 0
- Execution time: 1.12 seconds

The database testing environment variable was
removed after testing.

### 19.5 Scheduler Verification

The automatic rescue scheduler executed successfully
during local application testing.

No eligible automatic rescue candidates were found.

The scheduler and Flask application were stopped
successfully after verification.

### 19.6 Development Commits

- 44bcfa5: Clarify manual rescue actions and food safety guidance
- a9ff86b: Add automated rescue UI and food safety regression tests

Both commits were pushed to the Member 4 branch.

Personal commit count before this documentation
update: 34.

### 19.7 Remaining Integration Dependencies

- Permanent risk persistence integration.
- Sharing module integration.
- Automatic listing creation.
- Confirmation of remaining Semester 1 requirements.

Automatic sharing remains disabled.

### 19.8 Conclusion

The manual rescue interface provides clearer
instructions and food safety guidance.

All 157 regression tests passed successfully.

No additional Semester 2 functionality was introduced.

## 20. Scheduler Lifecycle Testing and Integration Review

**Date:** 30 December 2026

### 20.1 Objective

Improve automated test coverage for the background rescue scheduler without modifying existing production functionality.

### 20.2 Scheduler Lifecycle Tests

Added `tests/test_scheduler_lifecycle.py` containing six automated tests covering:

- Successful scheduler startup.
- Five-minute interval job configuration.
- Job registration before scheduler startup.
- Duplicate scheduler startup prevention.
- Shutdown of a running scheduler.
- Protection against unnecessary shutdown of a stopped scheduler.

The tests use mocked scheduler objects and do not execute real background jobs.

### 20.3 Regression Test Results

| Test category | Result |
|---|---|
| Scheduler lifecycle tests | 6 passed |
| Complete regression suite | 163 passed |
| Failed tests | 0 |
| Skipped tests | 0 |
| Full suite execution time | 1.16 seconds |
| Live MySQL testing | Enabled |

Database test mode was disabled after successful verification.

### 20.4 Version Control

- Branch: `member4/rescue-management`
- Commit: `45730a6`
- Message: Add automated scheduler lifecycle and configuration tests
- Successfully pushed to GitHub.
- Local and remote branches synchronized.

### 20.5 Team Integration Status

Member 3's PR #12 remains open and awaits team approval and merging into develop.

Migration 003 is already available in develop. Migration 004 was previously tested locally and must not be reapplied to the same database.

The previous temporary integration achieved 168 passing tests. Today's 163 passing tests represent the independent Member 4 branch.

### 20.6 Proposed Semester 1 Priorities

Member 3 recommended the following priorities:

- Complete Auto-Rescue scheduler integration.
- Integrate safe automatic listing creation.
- Integrate explicit user consent settings.
- Consider deferring claim timeout integration to Semester 2.

These recommendations remain subject to team leader approval.

### 20.7 Remaining Dependencies

- Member 3: Official risk persistence merge.
- Member 1: Explicit user consent settings.
- Member 5: Safe and reusable listing creation integration.
- Team leader: Confirmation of Semester 1 scope.

Automatic sharing remains disabled until the required integrations and safeguards are verified.

### 20.8 Conclusion

Scheduler lifecycle test coverage has been improved successfully. All 163 regression tests passed, including live MySQL tests.

No production scheduler behavior was changed. No additional Semester 2 functionality was introduced.

## 21. Risk integration – 31 December 2026

The merged branch passed 179 tests with MySQL enabled. A separate rollback-only
MySQL test passed for Critical timestamp preservation, rescue detection after
24 hours, consent withdrawal and expiry. It uses one transaction and does
not exercise a background job.

The five-minute job defaults to read-only detection. Setting
`RESCUE_REFRESH_RISK=1` before starting the app enables Member 3's
transactional risk refresh for all owners before each scan. It can lock
and update inventory rows. Confirm migration 004 and coordinate with the
team to avoid duplicate refresh jobs before enabling it. Leave the variable
unset or set it to 0 and restart to return to detection only.

A failed refresh rolls back and skips that scan. A successful refresh commits
before detection. Neither mode creates listings. The scheduler still needs
a running scheduler process.

### Final verification

The complete regression test suite passed successfully
with live MySQL testing enabled.

- Total tests: 183
- Passed: 183
- Failed: 0
- Skipped: 0

Risk persistence and rescue detection integration
were verified successfully.

Automatic risk recalculation remains disabled by
default pending team approval. Automatic sharing
remains disabled until the required integrations
and safeguards are completed.

## 22. Manual sharing expiry protection – 1 January 2027

### Implementation

Added backend expiry validation to the manual Share It
route in routes/rescue.py.

The route now retrieves the expiry date from the database
and validates it before checking for active listings.

Sharing is rejected when:

- The food has already expired.
- The food expires today.
- The expiry date is missing.
- The expiry date is invalid.

### Testing

Updated existing mock database records to include valid
future expiry dates.

Added four new automated tests covering expired food,
same-day expiry, missing dates and invalid dates.

### Final verification

The complete regression test suite passed successfully
with live MySQL testing enabled.

- Total tests: 187
- Passed: 187
- Failed: 0
- Skipped: 0
- Execution time: 1.15 seconds

### Integration status

Manual and automatic sharing remain disabled pending
integration with Member 5's reusable listing service.

The new expiry validation was verified using mocked
database records. Actual listing creation has not yet
been tested through the rescue route.

## 23. Automatic rescue safeguards and database test safety - 2 January 2027

### Objective

Review automatic rescue eligibility safeguards and improve
the safety of live MySQL integration testing.

### Safeguards reviewed

- Critical status validation.
- User consent validation.
- 24-hour waiting period.
- Food expiry validation.
- Existing open and locked listing exclusion.
- Database exception handling.
- Read-only automatic rescue detection.

### Database testing improvements

Updated `tests/test_scheduler_db.py` to use a
rollback-only transaction.

- Started an explicit database transaction.
- Configured the scheduler to use the same test connection.
- Removed permanent commits of temporary test records.
- Removed manual deletion of temporary users.
- Added rollback and reliable connection cleanup.
- Preserved all eight existing database test scenarios.

These changes reduce the risk of leaving temporary test
records in the database.

### Final verification

Targeted live MySQL integration test:

- Passed: 1
- Failed: 0
- Execution time: 0.28 seconds

Complete regression test suite with live database tests enabled:

- Total tests: 187
- Passed: 187
- Failed: 0
- Skipped: 0
- Execution time: 1.32 seconds

Git whitespace validation completed successfully.

### Integration status

Automatic rescue remains in detection-only mode.

Manual and automatic listing creation remain pending
integration with Member 5's reusable listing service.

Consent, expiry, eligibility and duplicate listing checks
must be revalidated during actual listing creation.

No production scheduler behaviour was changed.

## 24. Background scheduler execution verification - 3 January 2027

### Objective

Verify real background scheduler execution and review
cross-module application integration.

### Application integration review

- Reviewed Flask application blueprint registration.
- Verified scheduler startup configuration in debug mode.
- Reviewed duplicate scheduler startup prevention.
- Reviewed scheduler shutdown registration.
- Reviewed existing scheduler lifecycle tests.

### New integration test

Created `tests/test_scheduler_execution.py`.

The test uses a real APScheduler BackgroundScheduler
instance with mocked rescue detection and risk refresh
functions.

The following behaviours were verified:

- Successful background scheduler startup.
- Automatic rescue job registration.
- Successful background job execution.
- Default detection-only behaviour.
- No unwanted risk refresh.
- Successful scheduler shutdown.

The scheduled job was triggered immediately during testing
without changing the production five-minute interval.

### Final verification

Individual scheduler execution test:

- Passed: 1
- Failed: 0
- Execution time: 0.42 seconds

Full regression testing with MySQL integration enabled:

- Total tests: 188
- Passed: 188
- Failed: 0
- Skipped: 0
- Execution time: 1.50 seconds

### Integration status

Automatic rescue remains in detection-only mode.

Manual and automatic listing creation remain pending
integration with Member 5's reusable listing service.

Production application startup and end-to-end automatic
listing creation have not yet been verified.

No production scheduler behaviour was changed.