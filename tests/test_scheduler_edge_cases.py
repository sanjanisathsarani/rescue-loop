"""Additional edge case tests for the automatic rescue scheduler."""

from datetime import timedelta

import pytest

from logic import scheduler
from tests.test_scheduler import (
    NOW_UTC,
    NOW_LOCAL,
    make_item,
    mock_database,
)


@pytest.mark.parametrize(
    "consent",
    [None, 2, -1, "1", "yes", ""]
)
def test_scheduler_invalid_consent(mock_database, consent):

    conn, cursor = mock_database

    cursor.fetchall.return_value = [
        make_item(auto_share_consent=consent)
    ]

    assert scheduler.process_auto_rescue() == []
    conn.commit.assert_not_called()


def test_scheduler_future_timestamp(mock_database):

    conn, cursor = mock_database

    cursor.fetchall.return_value = [
        make_item(
            critical_since=NOW_UTC + timedelta(hours=1)
        )
    ]

    assert scheduler.process_auto_rescue() == []


@pytest.mark.parametrize(
    "expiry",
    [None, "", "invalid", 123]
)
def test_scheduler_invalid_expiry(mock_database, expiry):

    conn, cursor = mock_database

    cursor.fetchall.return_value = [
        make_item(expiry_date=expiry)
    ]

    assert scheduler.process_auto_rescue() == []


def test_scheduler_mixed_candidates(mock_database):

    conn, cursor = mock_database

    eligible_one = make_item(item_id=1)

    eligible_two = make_item(item_id=2)

    no_consent = make_item(
        item_id=3,
        auto_share_consent=0
    )

    expired = make_item(
        item_id=4,
        expiry_date=NOW_LOCAL.date() - timedelta(days=1)
    )

    too_early = make_item(
        item_id=5,
        critical_since=NOW_UTC - timedelta(hours=10)
    )

    cursor.fetchall.return_value = [
        eligible_one,
        no_consent,
        expired,
        eligible_two,
        too_early
    ]

    assert scheduler.process_auto_rescue() == [
        eligible_one,
        eligible_two
    ]

    conn.commit.assert_not_called()


def test_scheduler_query_failure(mock_database):

    conn, cursor = mock_database

    cursor.execute.side_effect = RuntimeError(
        "Database query failed"
    )

    with pytest.raises(RuntimeError):
        scheduler.process_auto_rescue()

    cursor.close.assert_called_once()
    conn.close.assert_called_once()
    conn.commit.assert_not_called()


def test_scheduler_fetch_failure(mock_database):

    conn, cursor = mock_database

    cursor.fetchall.side_effect = RuntimeError(
        "Database fetch failed"
    )

    with pytest.raises(RuntimeError):
        scheduler.process_auto_rescue()

    cursor.close.assert_called_once()
    conn.close.assert_called_once()
    conn.commit.assert_not_called()


def test_scheduler_cursor_creation_failure(mock_database):

    conn, cursor = mock_database

    conn.cursor.side_effect = RuntimeError(
        "Cursor creation failed"
    )

    with pytest.raises(RuntimeError):
        scheduler.process_auto_rescue()

    conn.close.assert_called_once()
    conn.commit.assert_not_called()


def test_scheduler_connection_failure(monkeypatch):

    def failing_connection():
        raise RuntimeError("Database connection failed")

    monkeypatch.setattr(
        scheduler,
        "get_db",
        failing_connection
    )

    with pytest.raises(RuntimeError):
        scheduler.process_auto_rescue()