import os
import secrets
import pytest

from datetime import date, timedelta
from app import app
from db import get_db


@pytest.mark.skipif(
    os.getenv("RUN_DB_TESTS") != "1",
    reason="Local database test only"
)
def test_live_database(monkeypatch):

    monkeypatch.setitem(
        app.config, "SECRET_KEY", secrets.token_hex(32)
    )

    conn = get_db()
    cur = conn.cursor()
    user_id = None

    try:
        cur.execute(
            """
            INSERT INTO Users
            (name, role, phone, loc_east, loc_north)
            VALUES (%s, %s, %s, %s, %s)
            """,
            ("Test User", "Household", "TEST", 0, 0)
        )

        user_id = cur.lastrowid

        cur.execute(
            """
            INSERT INTO Items
            (owner_id, name, category, storage,
             shelf_life_days, expiry_date)
            VALUES (%s, %s, %s, %s, %s, %s)
            """,
            (
                user_id,
                "Test Carrots",
                "Produce",
                "Fridge",
                10,
                date.today() + timedelta(days=4)
            )
        )

        conn.commit()

        with app.test_client() as client:

            with client.session_transaction() as session:
                session["user_id"] = user_id

            response = client.get("/api/risk-recipes")

            assert response.status_code == 200

            items = response.get_json()["items"]

            assert len(items) == 1
            assert items[0]["name"] == "Test Carrots"
            assert items[0]["risk_status"] == "Use Soon"
            assert items[0]["remaining_percentage"] == 40.0
            assert items[0]["recipe_suggestion"] == "Stir-fry or smoothie"

    finally:
        conn.rollback()

        if user_id is not None:
            cur.execute(
                "DELETE FROM Users WHERE user_id = %s",
                (user_id,)
            )
            conn.commit()

        cur.close()
        conn.close()