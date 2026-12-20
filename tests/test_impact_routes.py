import sys
import types
import unittest
from unittest.mock import patch
from flask import Flask

if "db" not in sys.modules:
    fake_db = types.ModuleType("db")
    fake_db.get_db = lambda: (_ for _ in ()).throw(RuntimeError("DB unavailable in unit test"))
    sys.modules["db"] = fake_db

from routes.impact import impact_bp


class ImpactRoutesTests(unittest.TestCase):
    def setUp(self):
        app = Flask(__name__)
        app.register_blueprint(impact_bp)
        self.client = app.test_client()

    @patch("routes.impact._safe_fetch_rows", return_value=([], False))
    def test_insights_fallback(self, _mock_fetch):
        res = self.client.get("/api/insights?user_id=1")
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertFalse(data["db_connected"])
        self.assertEqual(data["saved_kg"], 0)
        self.assertEqual(data["dependencies"]["live_listings"], 0)

    @patch("routes.impact._safe_fetch_rows", return_value=([], False))
    def test_shared_pickup_hook_fallback(self, _mock_fetch):
        res = self.client.post("/api/shared-pickup-hook", json={"claim_id": 99, "user_id": 1})
        self.assertEqual(res.status_code, 202)
        self.assertEqual(res.get_json()["claim_id"], 99)

    def test_shared_pickup_hook_missing_claim_id(self):
        res = self.client.post("/api/shared-pickup-hook", json={})
        self.assertEqual(res.status_code, 400)


if __name__ == "__main__":
    unittest.main()
