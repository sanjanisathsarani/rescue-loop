
"""Live MySQL integration tests for manual rescue actions."""

import os
from datetime import datetime, timedelta, timezone

import pytest

from app import app
from db import get_db


@pytest.mark.skipif(
    os.getenv("RUN_DB_TESTS") != "1",
    reason="Local database test only"
)
@pytest.mark.parametrize("status", ["Critical", "Use Soon"])
def test_use_item_clears_critical_timestamp(status):

    conn = get_db()
    cur = conn.cursor(dictionary=True)

    user_id = None
    csrf_token = "rescue-db-test-token"

    try:
        now = datetime.now(timezone.utc).replace(tzinfo=None)
        expiry = datetime.now().date() + timedelta(days=2)

        # Create a temporary test user.
        cur.execute("""
            INSERT INTO Users
            (name, role, phone, loc_east, loc_north,
             auto_share_consent)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (
            "Rescue Route Test User",
            "Household",
            "TEST",
            0,
            0,
            0
        ))

        user_id = cur.lastrowid

        # Create a temporary item with a Critical timestamp.
        cur.execute("""
            INSERT INTO Items
            (owner_id, name, category, storage,
             shelf_life_days, expiry_date, status,
             critical_since)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """, (
            user_id,
            "Rescue Route Test Food",
            "Produce",
            "Fridge",
            10,
            expiry,
            status,
            now - timedelta(hours=25)
        ))

        item_id = cur.lastrowid

        conn.commit()

        # Execute the actual Flask rescue route.
        with app.test_client() as client:

            with client.session_transaction() as session:
                session["user_id"] = user_id
                session["rescue_csrf_token"] = csrf_token

            response = client.post(
                f"/auto-rescue/use/{item_id}",
                data={"csrf_token": csrf_token}
            )

            assert response.status_code == 302
            assert response.location.endswith("/auto-rescue")

            with client.session_transaction() as session:
                assert (
                    "success",
                    "Food item marked as used successfully."
                ) in session.get("_flashes", [])

        # Verify the actual persisted database values.
        cur.execute("""
            SELECT status, critical_since
            FROM Items
            WHERE item_id = %s AND owner_id = %s
        """, (item_id, user_id))

        item = cur.fetchone()

        assert item is not None
        assert item["status"] == "Resolved"
        assert item["critical_since"] is None

    finally:
        try:
            conn.rollback()

            if user_id is not None:
                cur.execute(
                    "DELETE FROM Users WHERE user_id = %s",
                    (user_id,)
                )

                conn.commit()

        finally:
            cur.close()
            conn.close()
