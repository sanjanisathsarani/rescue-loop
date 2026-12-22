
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

Automatic rescue decision logic has been implemented.

An item must satisfy the following conditions:

- Food status must be Critical.
- The 24-hour waiting period must have passed.
- Explicit user consent must be provided.
- No active sharing listing must exist.
- A valid risk detection timestamp must exist.
- The expiry date must be valid and in the future.

Items with Use Soon status remain eligible for manual
rescue but are not eligible for automatic rescue.

The 24-hour waiting period and expiry policy require
final team confirmation.

Consent and risk timestamp database integration remain
pending.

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

This policy requires team confirmation. A future expiry
date alone does not guarantee food safety.

### 4.6 APScheduler Integration

The background scheduler has been implemented using
APScheduler.

Current functionality includes:

- Automatic rescue checks every five minutes.
- MySQL database connectivity.
- Detection of Critical food items.
- Exclusion of items with open or locked listings.
- Expiry-date validation.
- Logging of potential rescue candidate counts.
- Logging of excluded expired or invalid items.
- Database error handling.
- Database connection and cursor cleanup.
- Prevention of overlapping instances of the rescue job
  within the scheduler.
- Graceful scheduler shutdown.

The scheduler currently performs read-only detection.

It does not automatically create sharing listings or
modify food item records.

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
- Consent validation in automatic rescue decision logic.

## 6. Application Routes

| Method | Route | Purpose |
|---|---|---|
| GET | `/auto-rescue` | Display at-risk food items |
| POST | `/auto-rescue/use/<item_id>` | Mark food as used |
| POST | `/auto-rescue/share/<item_id>` | Validate a sharing request |

## 7. Database Integration

The module currently interacts with the following
database tables:

### Items

- Retrieves at-risk food items.
- Validates food ownership.
- Checks food status.
- Retrieves food expiry dates.
- Updates resolved food items.
- Detects potential automatic rescue candidates.

### Listings

- Checks for existing open or locked listings.
- Rejects rescue actions when an active listing exists.
- Excludes items with active listings from automatic
  rescue candidate detection.

### Pending Database Integration

- Automatic sharing consent storage.
- Critical risk detection timestamp storage.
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

### 8.2 Automated Unit Testing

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

Latest verified test results:

- Test date: 22 December 2026
- Total tests: 30
- Passed: 30
- Failed: 0
- Success rate: 100%
- Execution time: 0.10 seconds

Run the automated tests using:

    python -m pytest tests/test_rescue.py -v

### 8.3 Scheduler Testing

The updated scheduler was manually executed and
successfully connected to the MySQL database.

Latest verified results:

- Critical items without active listings: 0
- Excluded expired or invalid items: 0
- Potential rescue candidates: 0
- Scheduler execution: Successful

The test confirmed successful database connectivity
and scheduler execution.

Additional database integration tests with eligible
and expired Critical items remain pending.

### 8.4 Pending Testing

- Mobile layout testing.
- Scheduler testing with actual candidate records.
- Consent database integration testing.
- Critical timestamp integration testing.
- Automatic listing creation testing.
- Claim timeout integration testing.
- Complete module integration testing.

## 9. Planned Features

### Pending Core Integration

- Complete Share It integration.
- Automatic sharing consent storage.
- Critical risk detection timestamp storage.
- Complete 24-hour automatic rescue processing.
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

- Member 1: User Management.
- Member 2: Food Inventory Management.
- Member 3: Food Risk Management.
- Member 5: Food Sharing and Claim Management.
- Member 6: Impact and Insights Management.

## 11. Development Status

Last updated: 22 December 2026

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
- 30 passing automated unit tests.
- Successful scheduler execution with MySQL.

### Pending

- Team confirmation of automatic rescue policies.
- Consent database integration.
- Critical timestamp database integration.
- Complete Share It functionality.
- Automatic listing creation.
- Claim timeout processing.
- Additional database integration testing.
- Production scheduler configuration.

Automatic sharing remains disabled until the required
database fields, integration and safety policies are
confirmed.

Current development focuses on Semester 1 requirements
for the 5 January 2027 deadline.
