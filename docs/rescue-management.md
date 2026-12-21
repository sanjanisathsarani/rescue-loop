# Rescue Decision Management

## 1. Overview

The Rescue Decision Management module supports food waste prevention through manual and automatic rescue decisions. It allows users to identify at-risk food items and take appropriate rescue actions before food expires.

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
- APScheduler (planned integration)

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

Actual listing creation is pending integration with Member 5's Food Sharing and Claim Management module.

The Share It frontend button remains disabled until integration is completed.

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

## 6. Application Routes

| Method | Route | Purpose |
|---|---|---|
| GET | `/auto-rescue` | Display at-risk food items |
| POST | `/auto-rescue/use/<item_id>` | Mark food as used |
| POST | `/auto-rescue/share/<item_id>` | Validate a sharing request |

## 7. Database Integration

The module currently interacts with the following database tables:

### Items

- Retrieves at-risk food items.
- Validates food ownership.
- Checks food status.
- Updates resolved food items.

### Listings

- Checks for existing open or locked listings.
- Rejects rescue actions when an active listing exists.

### Future Integration

- Claims
- ImpactLog

## 8. Testing

Manual testing was performed using the browser, Flask test client and MySQL database.

| Test | Result |
|---|---|
| Auto-Rescue page loading | Passed |
| At-risk food display | Passed |
| Rescue eligibility validation | Passed |
| Use It status update | Passed |
| Use It missing CSRF token rejection | Passed |
| Share It missing CSRF token rejection | Passed |
| Share It invalid CSRF token rejection | Passed |
| Share It ownership rejection | Passed using existing seed data |
| Share It eligibility rejection | Passed |
| Active listing protection | Passed |
| Valid Share It request validation | Passed |
| Success and error messages | Passed |
| Sidebar highlighting | Passed for Auto-Rescue |
| Light mode | Passed |
| Dark mode | Passed |
| Desktop table layout | Passed |

Automated regression testing, mobile layout testing and complete integration testing remain pending.

## 9. Planned Features

- Complete Share It integration.
- Consent-based automatic food sharing.
- 24-hour automatic rescue processing.
- Background scheduling using APScheduler.
- Automatic rescue eligibility checks.
- Claim timeout coordination.
- Rescue Chain tracking.
- Rescue Score calculation.
- Rescue Forecast.
- What-if Simulator.
- Impact logging integration.
- Automated unit and integration testing.

## 10. Module Dependencies

- Member 1: User Management.
- Member 2: Food Inventory Management.
- Member 3: Food Risk Management.
- Member 5: Food Sharing and Claim Management.
- Member 6: Impact and Insights Management.

## 11. Development Status

The initial manual Auto-Rescue interface, Use It functionality and Share It validation have been implemented and manually tested.

Automatic rescue processing, background scheduling, sharing integration and advanced rescue features remain under development.
## APScheduler Integration

- Background scheduler implemented using APScheduler.
- Automatic rescue checks execute every five minutes.
- Scheduler connects to the MySQL database.
- Detects food items with Use Soon or Critical status.
- Excludes items with existing open or locked listings.
- Logs potential rescue candidate counts.
- Handles database errors and closes connections.

## Automatic Rescue Eligibility

- Provisional 24-hour waiting period.
- User consent validation.
- Risk status validation.
- Duplicate listing prevention.
- Missing risk timestamp protection.

## Automated Testing

- Added tests/test_rescue.py.
- Implemented 16 unit tests for rescue decision logic.
- Successfully verified scheduled database detection.

## Pending Integration

- Confirm the 24-hour rule with the team.
- Add automatic sharing consent storage.
- Add risk detection timestamp storage.
- Integrate automatic listing creation.
- Implement claim timeout processing.
- Configure production scheduler execution.