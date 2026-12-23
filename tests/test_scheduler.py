"""Unit tests for automatic rescue scheduler."""

from datetime import datetime, timedelta, timezone
from unittest.mock import MagicMock

import pytest
from logic import scheduler


NOW_UTC = datetime(2026, 12, 23, 20, 0)
NOW_LOCAL = datetime(2026, 12, 24, 1, 30)


class FixedDatetime(datetime):

    @classmethod
    def now(cls, tz=None):
        if tz is not None:
            return NOW_UTC.replace(tzinfo=timezone.utc)

        return NOW_LOCAL


def make_item(**changes):
    """Create a sample eligible food item."""

    item = {
        "item_id": 1,
        "owner_id": 1,
        "name": "Test Food",
        "status": "Critical",
        "expiry_date": NOW_LOCAL.date() + timedelta(days=2),
        "critical_since": NOW_UTC - timedelta(hours=25),
        "auto_share_consent": 1
    }

    item.update(changes)

    return item


@pytest.fixture
def mock_database(monkeypatch):
    """Provide a simulated database connection."""

    conn = MagicMock()
    cursor = MagicMock()

    conn.cursor.return_value = cursor

    monkeypatch.setattr(scheduler, "get_db", lambda: conn)
    monkeypatch.setattr(scheduler, "datetime", FixedDatetime)

    return conn, cursor


def test_scheduler_eligible_item(mock_database):

    conn, cursor = mock_database

    item = make_item()
    cursor.fetchall.return_value = [item]

    assert scheduler.process_auto_rescue() == [item]

    cursor.close.assert_called_once()
    conn.close.assert_called_once()
    conn.commit.assert_not_called()


def test_scheduler_no_consent(mock_database):

    conn, cursor = mock_database

    cursor.fetchall.return_value = [
        make_item(auto_share_consent=0)
    ]

    assert scheduler.process_auto_rescue() == []


def test_scheduler_before_24_hours(mock_database):

    conn, cursor = mock_database

    cursor.fetchall.return_value = [
        make_item(
            critical_since=NOW_UTC - timedelta(hours=23)
        )
    ]

    assert scheduler.process_auto_rescue() == []


def test_scheduler_exactly_24_hours(mock_database):

    conn, cursor = mock_database

    item = make_item(
        critical_since=NOW_UTC - timedelta(hours=24)
    )

    cursor.fetchall.return_value = [item]

    assert scheduler.process_auto_rescue() == [item]


def test_scheduler_missing_timestamp(mock_database):

    conn, cursor = mock_database

    cursor.fetchall.return_value = [
        make_item(critical_since=None)
    ]

    assert scheduler.process_auto_rescue() == []


def test_scheduler_expired_food(mock_database):

    conn, cursor = mock_database

    cursor.fetchall.return_value = [
        make_item(
            expiry_date=NOW_LOCAL.date() - timedelta(days=1)
        )
    ]

    assert scheduler.process_auto_rescue() == []


def test_scheduler_midnight_boundary(mock_database):

    conn, cursor = mock_database

    cursor.fetchall.return_value = [
        make_item(expiry_date=NOW_LOCAL.date())
    ]

    assert scheduler.process_auto_rescue() == []


def test_scheduler_no_candidates(mock_database):

    conn, cursor = mock_database

    cursor.fetchall.return_value = []

    assert scheduler.process_auto_rescue() == []


def test_scheduler_active_listing_query(mock_database):

    conn, cursor = mock_database

    cursor.fetchall.return_value = []

    scheduler.process_auto_rescue()

    query, parameters = cursor.execute.call_args.args

    assert "NOT EXISTS" in query
    assert "('open', 'locked')" in query
    assert parameters == ("Critical",)