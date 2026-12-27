from datetime import date, datetime, timedelta
from unittest.mock import MagicMock

import pytest

from logic.risk_persistence import (
    calculate_status_transition,
    recalculate_food_risks
)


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


def test_recalculate_food_risks():
    today = date(2026, 12, 27)

    conn = MagicMock()
    cur = conn.cursor.return_value

    def item(item_id, status, timestamp, days):
        return {
            "item_id": item_id,
            "status": status,
            "critical_since": timestamp,
            "expiry_date": today + timedelta(days=days),
            "shelf_life_days": 10
        }

    cur.fetchall.return_value = [
        item(1, "Safe", None, 1),
        item(2, "Critical", OLD, 1),
        item(3, "Critical", OLD, 4),
        item(4, "Critical", OLD, -1),
        item(5, "Listed", OLD, 1),
        item(6, "Expired", None, 1)
    ]

    updated = recalculate_food_risks(conn, today, NOW)

    updates = [
        call.args[1]
        for call in cur.execute.call_args_list[1:]
    ]

    assert updated == 5

    assert updates == [
        ("Critical", NOW, 1),
        ("Use Soon", None, 3),
        ("Expired", None, 4),
        ("Listed", None, 5),
        ("Critical", NOW, 6)
    ]

    conn.commit.assert_not_called()
    cur.close.assert_called_once()