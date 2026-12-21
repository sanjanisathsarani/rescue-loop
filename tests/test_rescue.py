"""Unit tests for food rescue decision logic."""

from datetime import datetime, timedelta

from logic.rescue import (
    is_valid_rescue_action,
    is_rescue_eligible,
    is_auto_rescue_due,
    is_auto_rescue_eligible,
)

NOW = datetime(2026, 12, 21, 12, 0)
RISK_TIME = NOW - timedelta(hours=25)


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
        "Critical", RISK_TIME, True, now=NOW
    ) is True


def test_auto_rescue_without_consent():
    assert is_auto_rescue_eligible(
        "Critical", RISK_TIME, False, now=NOW
    ) is False


def test_auto_rescue_with_active_listing():
    assert is_auto_rescue_eligible(
        "Critical", RISK_TIME, True,
        has_active_listing=True, now=NOW
    ) is False


def test_auto_rescue_safe_item():
    assert is_auto_rescue_eligible(
        "Safe", RISK_TIME, True, now=NOW
    ) is False


def test_auto_rescue_resolved_item():
    assert is_auto_rescue_eligible(
        "Resolved", RISK_TIME, True, now=NOW
    ) is False