from datetime import datetime, timedelta

import pytest

from logic.risk_persistence import calculate_status_transition


NOW = datetime(2026, 12, 27, 8, 0)
OLD = NOW - timedelta(hours=24)


@pytest.mark.parametrize("status", ["Safe", "Use Soon", "Expired"])
def test_enter_critical(status):
    assert calculate_status_transition(
        status, None, "Critical", NOW
    ) == ("Critical", NOW)


def test_remain_critical():
    assert calculate_status_transition(
        "Critical", OLD, "Critical", NOW
    ) == ("Critical", OLD)


@pytest.mark.parametrize("status", ["Safe", "Use Soon", "Expired"])
def test_leave_critical(status):
    assert calculate_status_transition(
        "Critical", OLD, status, NOW
    ) == (status, None)


def test_reenter_critical():
    status, timestamp = calculate_status_transition(
        "Critical", OLD, "Safe", NOW
    )

    later = NOW + timedelta(hours=2)

    assert calculate_status_transition(
        status, timestamp, "Critical", later
    ) == ("Critical", later)


@pytest.mark.parametrize("status", ["Listed", "Claimed", "Resolved"])
def test_protected_status(status):
    assert calculate_status_transition(
        status, OLD, "Critical", NOW
    ) == (status, None)


def test_missing_critical_timestamp():
    assert calculate_status_transition(
        "Critical", None, "Critical", NOW
    ) == ("Critical", NOW)