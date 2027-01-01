"""Live MySQL integration tests for automatic rescue."""

import os
import pytest

from datetime import datetime, timedelta, timezone
from unittest.mock import Mock
from db import get_db
from logic import scheduler


@pytest.mark.skipif(
    os.getenv("RUN_DB_TESTS") != "1",
    reason="Local database test only"
)
def test_scheduler_live_database(monkeypatch):

    conn = get_db()
    cur = conn.cursor()

    now = datetime.now(timezone.utc).replace(tzinfo=None)
    today = datetime.now().date()

    user_ids = []

    try:
        conn.start_transaction()

        reader = Mock(spec=["cursor", "close"])
        reader.cursor.side_effect = conn.cursor
        monkeypatch.setattr(scheduler, "get_db", lambda: reader)

        for consent in (1, 0):

            cur.execute("""
                INSERT INTO Users
                (name, role, phone, loc_east, loc_north,
                 auto_share_consent)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (
                "Scheduler Test User",
                "Household",
                "TEST",
                0,
                0,
                consent
            ))

            user_ids.append(cur.lastrowid)

        def create_item(owner_id, hours, expiry, status="Critical"):

            critical_since = (
                now - timedelta(hours=hours)
                if hours is not None else None
            )

            cur.execute("""
                INSERT INTO Items
                (owner_id, name, category, storage,
                 shelf_life_days, expiry_date, status,
                 critical_since)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """, (
                owner_id,
                "Scheduler Test Food",
                "Produce",
                "Fridge",
                10,
                expiry,
                status,
                critical_since
            ))

            return cur.lastrowid

        future = today + timedelta(days=2)

        eligible = create_item(user_ids[0], 25, future)

        create_item(user_ids[1], 25, future)
        create_item(user_ids[0], 23, future)
        create_item(user_ids[0], None, future)
        create_item(user_ids[0], 25, today)
        create_item(user_ids[0], 25, future, "Use Soon")

        for listing_status in ("open", "locked"):

            listed_item = create_item(
                user_ids[0], 25, future
            )

            cur.execute("""
                INSERT INTO Listings
                (item_id, owner_id, pickup_start,
                 pickup_end, status)
                VALUES (%s, %s, %s, %s, %s)
            """, (
                listed_item,
                user_ids[0],
                now,
                now + timedelta(hours=2),
                listing_status
            ))



        candidates = scheduler.process_auto_rescue()

        test_candidates = {
            item["item_id"]
            for item in candidates
            if item["owner_id"] in user_ids
        }

        assert test_candidates == {eligible}

    finally:
        try:
            conn.rollback()
        finally:
            try:
                cur.close()
            finally:
                conn.close()
