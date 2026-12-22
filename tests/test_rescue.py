
"""Unit tests for food rescue decision logic."""

from datetime import datetime, timedelta

from logic.rescue import (
    is_valid_rescue_action,
    is_rescue_eligible,
    is_food_expired,
    is_auto_rescue_due,
    is_auto_rescue_eligible,
)

NOW = datetime(2026, 12, 21, 12, 0)
RISK_TIME = NOW - timedelta(hours=25)

FUTURE_EXPIRY = NOW.date() + timedelta(days=2)
PAST_EXPIRY = NOW.date() - timedelta(days=1)
TODAY_EXPIRY = NOW.date()


def test_valid_use_action():
    assert is_valid_rescue_action("use") is True


def test_valid_share_action():
    assert is_valid_rescue_action("share") is True


def test_invalid_action():
    assert is_valid_rescue_action("delete") is False


def test_use_soon_eligible():
    assert is_rescue_eligible("Use Soon") is True


def test_critical_eligible():
    assert is_rescue_eligible("Critical") is True


def test_safe_not_eligible():
    assert is_rescue_eligible("Safe") is False


def test_resolved_not_eligible():
    assert is_rescue_eligible("Resolved") is False


def test_rescue_after_24_hours():
    assert is_auto_rescue_due(RISK_TIME, NOW) is True


def test_rescue_before_24_hours():
    risk_time = NOW - timedelta(hours=23)
    assert is_auto_rescue_due(risk_time, NOW) is False


def test_rescue_at_exactly_24_hours():
    risk_time = NOW - timedelta(hours=24)
    assert is_auto_rescue_due(risk_time, NOW) is True


def test_missing_risk_timestamp():
    assert is_auto_rescue_due(None, NOW) is False


def test_auto_rescue_with_consent():
    assert is_auto_rescue_eligible(
        "Critical", RISK_TIME, True,
        now=NOW, expiry_date=FUTURE_EXPIRY
    ) is True


def test_auto_rescue_without_consent():
    assert is_auto_rescue_eligible(
        "Critical", RISK_TIME, False,
        now=NOW, expiry_date=FUTURE_EXPIRY
    ) is False


def test_auto_rescue_with_active_listing():
    assert is_auto_rescue_eligible(
        "Critical", RISK_TIME, True,
        has_active_listing=True,
        now=NOW, expiry_date=FUTURE_EXPIRY
    ) is False


def test_auto_rescue_safe_item():
    assert is_auto_rescue_eligible(
        "Safe", RISK_TIME, True,
        now=NOW, expiry_date=FUTURE_EXPIRY
    ) is False


def test_auto_rescue_resolved_item():
    assert is_auto_rescue_eligible(
        "Resolved", RISK_TIME, True,
        now=NOW, expiry_date=FUTURE_EXPIRY
    ) is False


def test_auto_rescue_use_soon_item():
    assert is_auto_rescue_eligible(
        "Use Soon", RISK_TIME, True,
        now=NOW, expiry_date=FUTURE_EXPIRY
    ) is False


def test_auto_rescue_before_24_hours():
    risk_time = NOW - timedelta(hours=23)

    assert is_auto_rescue_eligible(
        "Critical", risk_time, True,
        now=NOW, expiry_date=FUTURE_EXPIRY
    ) is False


def test_auto_rescue_missing_timestamp():
    assert is_auto_rescue_eligible(
        "Critical", None, True,
        now=NOW, expiry_date=FUTURE_EXPIRY
    ) is False


def test_auto_rescue_at_exactly_24_hours():
    risk_time = NOW - timedelta(hours=24)

    assert is_auto_rescue_eligible(
        "Critical", risk_time, True,
        now=NOW, expiry_date=FUTURE_EXPIRY
    ) is True


# Expiry protection tests

def test_food_expired_yesterday():
    assert is_food_expired(PAST_EXPIRY, NOW) is True


def test_food_expiring_today():
    assert is_food_expired(TODAY_EXPIRY, NOW) is True


def test_food_with_future_expiry():
    assert is_food_expired(FUTURE_EXPIRY, NOW) is False


def test_food_missing_expiry():
    assert is_food_expired(None, NOW) is True


def test_food_invalid_expiry():
    assert is_food_expired("invalid", NOW) is True


def test_auto_rescue_expired_food():
    assert is_auto_rescue_eligible(
        "Critical", RISK_TIME, True,
        now=NOW, expiry_date=PAST_EXPIRY
    ) is False


def test_auto_rescue_food_expiring_today():
    assert is_auto_rescue_eligible(
        "Critical", RISK_TIME, True,
        now=NOW, expiry_date=TODAY_EXPIRY
    ) is False


def test_auto_rescue_future_expiry():
    assert is_auto_rescue_eligible(
        "Critical", RISK_TIME, True,
        now=NOW, expiry_date=FUTURE_EXPIRY
    ) is True


def test_auto_rescue_missing_expiry():
    assert is_auto_rescue_eligible(
        "Critical", RISK_TIME, True,
        now=NOW, expiry_date=None
    ) is False


def test_auto_rescue_invalid_expiry():
    assert is_auto_rescue_eligible(
        "Critical", RISK_TIME, True,
        now=NOW, expiry_date="invalid"
    ) is False
