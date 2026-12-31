
"""Automated tests for Rescue Management routes."""
from datetime import date, timedelta
from unittest.mock import MagicMock, patch
import pytest
from app import app
USER_ID = 1
ITEM_ID = 10
CSRF_TOKEN = "rescue-test-token"

USE_URL = f"/auto-rescue/use/{ITEM_ID}"
SHARE_URL = f"/auto-rescue/share/{ITEM_ID}"


@pytest.fixture
def client():
    """Create a Flask test client."""
    with app.test_client() as test_client:
        yield test_client


@pytest.fixture
def authenticated_client(client):
    """Create an authenticated session with a CSRF token."""
    with client.session_transaction() as session:
        session["user_id"] = USER_ID
        session["rescue_csrf_token"] = CSRF_TOKEN

    return client


@pytest.fixture
def mock_database():
    """Mock the database connection and cursor."""
    with patch("routes.rescue.get_db") as mock_get_db:
        connection = MagicMock()
        cursor = MagicMock()

        mock_get_db.return_value = connection
        connection.cursor.return_value = cursor

        cursor.fetchone.return_value = {
            "item_id": ITEM_ID,
            "status": "Critical",
            "expiry_date": date.today() + timedelta(days=2)
        }

        cursor.fetchall.return_value = []

        yield mock_get_db, connection, cursor


def get_flash_messages(client):
    """Retrieve flash messages from the session."""
    with client.session_transaction() as session:
        return session.get("_flashes", [])


def assert_database_cleanup(connection, cursor):
    """Verify transaction and connection cleanup."""
    connection.rollback.assert_called_once()
    cursor.close.assert_called_once()
    connection.close.assert_called_once()


# Authentication tests

def test_auto_rescue_requires_login(client, mock_database):
    mock_get_db, _, _ = mock_database

    response = client.get("/auto-rescue")

    assert response.status_code == 302
    assert response.location.endswith("/login")
    mock_get_db.assert_not_called()


@pytest.mark.parametrize("url", [USE_URL, SHARE_URL])
def test_rescue_actions_require_login(
    client, mock_database, url
):
    mock_get_db, _, _ = mock_database

    response = client.post(
        url,
        data={"csrf_token": CSRF_TOKEN}
    )

    assert response.status_code == 302
    assert response.location.endswith("/login")
    mock_get_db.assert_not_called()


# CSRF protection tests

@pytest.mark.parametrize("url", [USE_URL, SHARE_URL])
def test_rescue_actions_reject_missing_csrf_token(
    authenticated_client, mock_database, url
):
    mock_get_db, _, _ = mock_database

    response = authenticated_client.post(url)

    assert response.status_code == 302
    assert response.location.endswith("/auto-rescue")

    assert (
        "error",
        "Invalid security token. Please try again."
    ) in get_flash_messages(authenticated_client)

    mock_get_db.assert_not_called()


@pytest.mark.parametrize("url", [USE_URL, SHARE_URL])
def test_rescue_actions_reject_invalid_csrf_token(
    authenticated_client, mock_database, url
):
    mock_get_db, _, _ = mock_database

    response = authenticated_client.post(
        url,
        data={"csrf_token": "invalid-token"}
    )

    assert response.status_code == 302
    assert response.location.endswith("/auto-rescue")

    assert (
        "error",
        "Invalid security token. Please try again."
    ) in get_flash_messages(authenticated_client)

    mock_get_db.assert_not_called()


@pytest.mark.parametrize("url", [USE_URL, SHARE_URL])
def test_rescue_actions_reject_missing_session_token(
    authenticated_client, mock_database, url
):
    mock_get_db, _, _ = mock_database

    with authenticated_client.session_transaction() as session:
        session.pop("rescue_csrf_token", None)

    response = authenticated_client.post(
        url,
        data={"csrf_token": CSRF_TOKEN}
    )

    assert response.status_code == 302
    assert response.location.endswith("/auto-rescue")

    assert (
        "error",
        "Invalid security token. Please try again."
    ) in get_flash_messages(authenticated_client)

    mock_get_db.assert_not_called()


# Ownership and eligibility tests

@pytest.mark.parametrize("url", [USE_URL, SHARE_URL])
def test_rescue_actions_reject_item_not_found_for_owner(
    authenticated_client, mock_database, url
):
    _, connection, cursor = mock_database

    cursor.fetchone.return_value = None

    response = authenticated_client.post(
        url,
        data={"csrf_token": CSRF_TOKEN}
    )

    assert response.status_code == 302
    assert response.location.endswith("/auto-rescue")

    assert (
        "error",
        "This food item is not eligible for rescue."
    ) in get_flash_messages(authenticated_client)

    query, parameters = cursor.execute.call_args.args

    assert "owner_id = %s" in query
    assert "FOR UPDATE" in query
    assert parameters == (ITEM_ID, USER_ID)

    cursor.execute.assert_called_once()
    connection.commit.assert_not_called()

    assert_database_cleanup(connection, cursor)


@pytest.mark.parametrize("url", [USE_URL, SHARE_URL])
@pytest.mark.parametrize(
    "status",
    ["Safe", "Listed", "Claimed", "Resolved"]
)
def test_rescue_actions_reject_ineligible_status(
    authenticated_client, mock_database, url, status
):
    _, connection, cursor = mock_database

    cursor.fetchone.return_value = {
        "item_id": ITEM_ID,
        "status": status
    }

    response = authenticated_client.post(
        url,
        data={"csrf_token": CSRF_TOKEN}
    )

    assert response.status_code == 302
    assert response.location.endswith("/auto-rescue")

    assert (
        "error",
        "This food item is not eligible for rescue."
    ) in get_flash_messages(authenticated_client)

    cursor.execute.assert_called_once()
    connection.commit.assert_not_called()

    assert_database_cleanup(connection, cursor)


# Active listing protection tests

@pytest.mark.parametrize("url", [USE_URL, SHARE_URL])
def test_rescue_actions_reject_active_listing(
    authenticated_client, mock_database, url
):
    _, connection, cursor = mock_database

    cursor.fetchall.return_value = [
        {"listing_id": 100}
    ]

    response = authenticated_client.post(
        url,
        data={"csrf_token": CSRF_TOKEN}
    )

    assert response.status_code == 302
    assert response.location.endswith("/auto-rescue")

    assert (
        "error",
        "This food item has an active listing."
    ) in get_flash_messages(authenticated_client)

    listing_query, parameters = (
        cursor.execute.call_args_list[1].args
    )

    assert "FROM Listings" in listing_query
    assert "status IN ('open', 'locked')" in listing_query
    assert "FOR UPDATE" in listing_query
    assert parameters == (ITEM_ID,)

    assert cursor.execute.call_count == 2
    connection.commit.assert_not_called()

    assert_database_cleanup(connection, cursor)


# Successful Use It tests

@pytest.mark.parametrize("status", ["Use Soon", "Critical"])
def test_use_item_resolves_eligible_food(
    authenticated_client, mock_database, status
):
    _, connection, cursor = mock_database

    cursor.fetchone.return_value = {
        "item_id": ITEM_ID,
        "status": status
    }

    response = authenticated_client.post(
        USE_URL,
        data={"csrf_token": CSRF_TOKEN}
    )

    assert response.status_code == 302
    assert response.location.endswith("/auto-rescue")

    assert (
        "success",
        "Food item marked as used successfully."
    ) in get_flash_messages(authenticated_client)

    update_query, parameters = (
        cursor.execute.call_args_list[2].args
    )

    assert "UPDATE Items" in update_query
    assert "SET status = 'Resolved'" in update_query
    assert "critical_since = NULL" in update_query
    assert "owner_id = %s" in update_query
    assert parameters == (ITEM_ID, USER_ID)

    assert cursor.execute.call_count == 3
    connection.commit.assert_called_once()

    assert_database_cleanup(connection, cursor)


# Share It placeholder tests

@pytest.mark.parametrize("status", ["Use Soon", "Critical"])
def test_share_item_validates_without_creating_listing(
    authenticated_client, mock_database, status
):
    _, connection, cursor = mock_database

    cursor.fetchone.return_value = {
        "item_id": ITEM_ID,
        "status": status,
        "expiry_date": date.today() + timedelta(days=2)
    }

    response = authenticated_client.post(
        SHARE_URL,
        data={"csrf_token": CSRF_TOKEN}
    )

    assert response.status_code == 302
    assert response.location.endswith("/auto-rescue")

    assert (
        "info",
        "Sharing functionality is coming soon."
    ) in get_flash_messages(authenticated_client)

    assert cursor.execute.call_count == 2

    for executed_call in cursor.execute.call_args_list:
        query = executed_call.args[0].strip().upper()
        assert query.startswith("SELECT")

    connection.commit.assert_not_called()

    assert_database_cleanup(connection, cursor)

@pytest.mark.parametrize("expiry_date", [
    date.today() - timedelta(days=1),
    date.today(),
    None,
    "invalid-date"
])
def test_share_item_rejects_invalid_expiry(
    authenticated_client, mock_database, expiry_date
):
    _, connection, cursor = mock_database

    cursor.fetchone.return_value = {
        "item_id": ITEM_ID,
        "status": "Critical",
        "expiry_date": expiry_date
    }

    response = authenticated_client.post(
        SHARE_URL,
        data={"csrf_token": CSRF_TOKEN}
    )

    assert response.status_code == 302
    assert response.location.endswith("/auto-rescue")

    assert (
        "error",
        "Expired food or food with an invalid expiry date cannot be shared."
    ) in get_flash_messages(authenticated_client)

    assert cursor.execute.call_count == 1
    connection.commit.assert_not_called()

    assert_database_cleanup(connection, cursor)