
"""Automated tests for rescue expiry warnings."""

from datetime import date, datetime, timedelta

import pytest

from routes.rescue import get_expiry_warning


NOW = datetime(2026, 12, 25, 12, 0)
TODAY = NOW.date()


def test_expired_food_warning():
    expiry = TODAY - timedelta(days=1)
    assert get_expiry_warning(expiry, NOW) == "Expired"


def test_expiring_today_warning():
    assert get_expiry_warning(TODAY, NOW) == "Expires today"


def test_future_expiry_has_no_warning():
    expiry = TODAY + timedelta(days=1)
    assert get_expiry_warning(expiry, NOW) is None


@pytest.mark.parametrize(
    "expiry",
    [None, "", "invalid", "2026-12-26", 123]
)
def test_invalid_expiry_warning(expiry):
    assert get_expiry_warning(expiry, NOW) == (
        "Expiry date unavailable or invalid"
    )


def test_datetime_expiry_warning():
    expiry = datetime(2026, 12, 24, 12, 0)
    assert get_expiry_warning(expiry, NOW) == "Expired"


def test_invalid_current_time():
    assert get_expiry_warning(TODAY, "invalid") == (
        "Expiry date could not be verified"
    )
