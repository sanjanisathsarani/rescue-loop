"""Automated interface tests for Rescue Management."""

from datetime import date, timedelta
from unittest.mock import MagicMock, patch

import pytest

from app import app


@pytest.fixture
def rescue_page():
    """Render the rescue page with a mocked food item."""

    with app.test_client() as client:
        with client.session_transaction() as session:
            session["user_id"] = 1
            session["rescue_csrf_token"] = "rescue-ui-test-token"

        with patch("routes.rescue.get_db") as mock_get_db:
            connection = MagicMock()
            cursor = MagicMock()

            mock_get_db.return_value = connection
            connection.cursor.return_value = cursor

            cursor.fetchall.return_value = [
                {
                    "item_id": 10,
                    "name": "Test Yogurt",
                    "quantity": "1 kg",
                    "category": "Dairy",
                    "status": "Critical",
                    "expiry_date": date.today() - timedelta(days=1)
                }
            ]

            response = client.get("/auto-rescue")

            assert response.status_code == 200

            return response.get_data(as_text=True)


def test_mark_as_used_button_is_displayed(rescue_page):
    """Verify the clearer manual rescue button label."""

    assert "Mark as Used" in rescue_page


def test_previous_use_guidance_is_displayed(rescue_page):
    """Verify that the action records previous food use."""

    assert "Only select this action to record previous use." in rescue_page


def test_expired_food_warning_is_displayed(rescue_page):
    """Verify expired food safety guidance."""

    assert "rescue-expiry-warning" in rescue_page
    assert "Expired" in rescue_page
    assert "Do not consume or share expired food." in rescue_page


def test_share_button_remains_disabled(rescue_page):
    """Verify that sharing is not prematurely enabled."""

    assert "Sharing integration coming soon" in rescue_page

    button = rescue_page.split(
        'class="rescue-btn rescue-btn-share"', 1
    )[1].split("</button>", 1)[0]

    assert "disabled" in button
    assert "Share It" in button


def test_automatic_sharing_remains_inactive(rescue_page):
    """Verify the automatic sharing availability notice."""

    assert "Automatic Sharing: Not Yet Active" in rescue_page


def test_manual_rescue_confirmation_is_displayed(rescue_page):
    """Verify confirmation before recording previous use."""

    assert "Has this food item already been used?" in rescue_page
    assert "Only confirm to record previous use." in rescue_page
    assert "Do not consume expired or unsafe food." in rescue_page