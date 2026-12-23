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

### 4.2 Use It Functionality

- Allows users to mark food items as used.
- Displays a confirmation prompt before submission.
- Validates food ownership.
- Validates rescue eligibility.
- Prevents resolution of items with active sharing listings.
- Updates the food item status to Resolved.
- Displays success and error messages.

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
integration is completed.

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

### 4.7 Timestamp Management

Critical timestamps are stored in UTC using the
critical_since database column.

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
- Read-only automatic rescue candidate detection.

## 6. Application Routes

| Method | Route | Purpose |
|---|---|---|
| GET | `/auto-rescue` | Display at-risk food items |
| POST | `/auto-rescue/use/<item_id>` | Mark food as used |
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

Verified migration results:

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
| Total | 30 |

Latest verified results:

- Total tests: 30
- Passed: 30
- Failed: 0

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

Latest verified results:

- Test date: 23 December 2026
- Total tests: 9
- Passed: 9
- Failed: 0
- Execution time: 0.12 seconds

Run the scheduler tests using:

    python -m pytest tests/test_scheduler.py -v

### 8.4 Live Database Testing

Live scheduler database tests are maintained in:

`tests/test_scheduler_db.py`

The test verifies automatic rescue candidate detection
using actual MySQL database records.

Latest verified results:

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

### 8.5 Combined Project Testing

The latest develop branch was merged into the
Member 4 development branch.

The app.py merge conflict was resolved while preserving
both Rescue Management and Risk and Recipe functionality.

The complete project test suite was executed with
live database testing enabled.

| Test Category | Passed |
|---|---:|
| Rescue decision unit tests | 30 |
| Scheduler unit tests | 9 |
| Scheduler live database test | 1 |
| Other project tests | 37 |
| Total | 77 |

Latest verified results:

- Test date: 23 December 2026
- Total tests: 77
- Passed: 77
- Failed: 0
- Skipped: 0
- Success rate: 100%
- Execution time: 0.67 seconds

Run the complete test suite using:

    python -m pytest -v

To include live database tests, enable RUN_DB_TESTS
before running the test suite.

To disable live database testing afterward:

    Remove-Item Env:RUN_DB_TESTS

### 8.6 Pending Testing

- Mobile layout testing.
- User-facing consent settings integration testing.
- Critical timestamp lifecycle integration testing.
- Automatic listing creation testing.
- Claim timeout integration testing.
- Complete module integration testing.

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

The implementation schedule for advanced features
requires confirmation of the Semester 1 scope.

## 10. Module Dependencies

- Member 1: User Management and consent settings.
- Member 2: Food Inventory Management.
- Member 3: Food Risk Management and Critical timestamps.
- Member 5: Food Sharing and Claim Management.
- Member 6: Impact and Insights Management.

## 11. Development Status

Last updated: 23 December 2026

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
- 77 passing project tests.

### Pending

- User-facing consent settings integration.
- Critical timestamp lifecycle integration.
- Complete Share It functionality.
- Automatic listing creation.
- Automatic rescue action messages.
- Claim timeout processing.
- Impact logging integration.
- Final module integration testing.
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
- Committed and pushed scheduler improvements.

### Recent Commit References

| Commit ID | Description |
|---|---|
| 6157451 | Implement Critical-only auto-rescue and expiry protection |
| dc45aaf | Document automatic rescue database migration proposal |
| a7c0b49 | Add automatic rescue database migration |
| 4b65aab | Merge develop into Member 4 development branch |
| 0398703 | Integrate automatic rescue eligibility with database |