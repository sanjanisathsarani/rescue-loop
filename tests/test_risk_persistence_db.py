import os
from datetime import date, datetime, timedelta

import pytest

from db import get_db
from logic.risk_persistence import recalculate_food_risks


@pytest.mark.skipif(
    os.getenv("RUN_DB_TESTS") != "1",
    reason="Local database test only"
)
def test_live_risk_lifecycle():
    conn = get_db()
    cur = conn.cursor()

    today = date(2026, 12, 27)
    now = datetime(2026, 12, 27, 8, 0)
    later = now + timedelta(hours=2)

    try:
        conn.start_transaction()

        cur.execute("""
            INSERT INTO Users
            (name, role, phone, loc_east, loc_north)
            VALUES (%s, %s, %s, %s, %s)
        """, ("Risk Test User", "Household", "TEST", 0, 0))

        user_id = cur.lastrowid

        cur.execute("""
            INSERT INTO Items
            (owner_id, name, category, storage,
             shelf_life_days, expiry_date, status)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """, (
            user_id, "Test Food", "Produce", "Fridge",
            10, today + timedelta(days=1), "Safe"
        ))

        item_id = cur.lastrowid

        def refresh(timestamp):
            recalculate_food_risks(
                conn, today, timestamp, owner_id=user_id
            )

            cur.execute("""
                SELECT status, critical_since
                FROM Items WHERE item_id = %s
            """, (item_id,))

            return cur.fetchone()

        # Enter Critical
        assert refresh(now) == ("Critical", now)

        # Preserve timestamp
        assert refresh(later) == ("Critical", now)

        # Leave Critical
        cur.execute("""
            UPDATE Items SET expiry_date = %s
            WHERE item_id = %s
        """, (today + timedelta(days=4), item_id))

        assert refresh(later) == ("Use Soon", None)

        # Re-enter Critical
        cur.execute("""
            UPDATE Items SET expiry_date = %s
            WHERE item_id = %s
        """, (today + timedelta(days=1), item_id))

        assert refresh(later) == ("Critical", later)

        # Become Expired
        cur.execute("""
            UPDATE Items SET expiry_date = %s
            WHERE item_id = %s
        """, (today - timedelta(days=1), item_id))

        assert refresh(later) == ("Expired", None)

        # Preserve protected statuses
        for status in ["Listed", "Claimed", "Resolved"]:
            cur.execute("""
                UPDATE Items
                SET status = %s, critical_since = %s
                WHERE item_id = %s
            """, (status, now, item_id))

            assert refresh(later) == (status, None)

    finally:
        conn.rollback()
        cur.close()
        conn.close()