import secrets
from unittest.mock import MagicMock

from datetime import date, timedelta
from app import app


def test_login_required():
    with app.test_client() as client:
        response = client.get("/api/risk-recipes")

        assert response.status_code == 401
        assert response.get_json()["error"] == "Login required"


def test_risk_recipes_api(monkeypatch):

    monkeypatch.setitem(
        app.config, "SECRET_KEY", secrets.token_hex(32)
    )

    mock_connection = MagicMock()
    mock_cursor = mock_connection.cursor.return_value

    mock_cursor.fetchall.return_value = [
        {
            "item_id": 1,
            "name": "Carrots",
            "category": "Produce",
            "storage": "Fridge",
            "shelf_life_days": 10,
            "expiry_date": date.today() + timedelta(days=4),
            "status": "Safe"
        }
    ]

    monkeypatch.setattr(
        "routes.risk_recipes.get_db",
        lambda: mock_connection
    )

    with app.test_client() as client:

        with client.session_transaction() as session:
            session["user_id"] = 1

        response = client.get("/api/risk-recipes")

        assert response.status_code == 200

        item = response.get_json()["items"][0]

        assert item["days_left"] == 4
        assert item["remaining_percentage"] == 40.0
        assert item["risk_status"] == "Use Soon"
        assert item["recipe_suggestion"] == "Stir-fry or smoothie"

        assert mock_cursor.execute.call_args.args[1] == (1,)