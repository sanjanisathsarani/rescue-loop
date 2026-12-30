"""Verify risk persistence and rescue detection in one rollback-only transaction."""

import os
from datetime import datetime, timedelta, timezone
from unittest.mock import Mock

import pytest

from db import get_db
from logic import scheduler
from logic.risk_persistence import recalculate_food_risks


@pytest.mark.skipif(os.getenv("RUN_DB_TESTS") != "1", reason="Local database test only")
def test_risk_to_rescue_lifecycle(monkeypatch):
    conn = get_db()
    try:
        conn.start_transaction()
        # Give the detector a real cursor but keep ownership of this transaction.
        reader = Mock(spec=["cursor", "close"])
        reader.cursor.side_effect = conn.cursor
        monkeypatch.setattr(scheduler, "get_db", lambda: reader)
        now = datetime.now(timezone.utc).replace(tzinfo=None, microsecond=0)
        today = datetime.now().date()
        with conn.cursor() as cur:
            cur.execute("""
                INSERT INTO Users
                (name, role, phone, loc_east, loc_north, auto_share_consent)
                VALUES ('Risk rescue test', 'Household', 'TEST', 0, 0, 1)
            """)
            owner = cur.lastrowid
            cur.execute("""
                INSERT INTO Items
                (owner_id, name, category, storage, shelf_life_days, expiry_date, status)
                VALUES (%s, 'Test food', 'Produce', 'Fridge', 20, %s, 'Safe')
            """, (owner, today + timedelta(days=2)))
            item = cur.lastrowid

            def refresh(day, timestamp):
                recalculate_food_risks(conn, day, timestamp, owner_id=owner)
                cur.execute("SELECT status, critical_since FROM Items WHERE item_id=%s",
                            (item,))
                return cur.fetchone()

            def detected():
                return any(row["item_id"] == item for row in scheduler.process_auto_rescue())

            # Yesterday 3/20 days remained, so the item was already Critical.
            start = now - timedelta(hours=24)
            assert refresh(today - timedelta(days=1), start) == ("Critical", start)
            assert refresh(today, now) == ("Critical", start)
            assert detected()

            cur.execute("UPDATE Users SET auto_share_consent=0 WHERE user_id=%s", (owner,))
            assert not detected()
            cur.execute("UPDATE Users SET auto_share_consent=1 WHERE user_id=%s", (owner,))

            cur.execute("UPDATE Items SET expiry_date=%s WHERE item_id=%s", (today, item))
            assert refresh(today, now) == ("Expired", None)
            assert not detected()
    finally:
        try:
            conn.rollback()
        finally:
            conn.close()
