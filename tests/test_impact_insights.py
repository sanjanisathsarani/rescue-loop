import unittest
from datetime import date, timedelta
from logic.impact_insights import compute_insights, validate_impact_entry


class ImpactInsightsTests(unittest.TestCase):
    def test_window_and_totals(self):
        today = date(2026, 12, 20)
        rows = [
            {"user_id": 1, "food_name": "Milk", "category": "Dairy", "outcome": "used", "weight_kg": 2.0, "logged_date": today},
            {"user_id": 1, "food_name": "Bread", "category": "Bakery", "outcome": "shared", "weight_kg": 2.0, "logged_date": today - timedelta(days=30)},
            {"user_id": 1, "food_name": "Old Soup", "category": "Cooked meals", "outcome": "wasted", "weight_kg": 1.0, "logged_date": today - timedelta(days=2)},
            {"user_id": 1, "food_name": "Ancient Rice", "category": "Pantry", "outcome": "wasted", "weight_kg": 5.0, "logged_date": today - timedelta(days=31)},
        ]
        res = compute_insights(rows, today)
        self.assertEqual(res["saved_kg"], 2.0)
        self.assertEqual(res["wasted_kg"], 1.0)
        self.assertEqual(res["money_saved"], 9)
        self.assertEqual(res["co2_avoided"], 5)

    def test_repeat_waste_advice(self):
        today = date(2026, 12, 20)
        rows = [
            {"user_id": 1, "food_name": f"Loaf {i}", "category": "Bakery", "outcome": "wasted", "weight_kg": 0.4, "logged_date": today - timedelta(days=i)}
            for i in range(3)
        ]
        res = compute_insights(rows, today)
        self.assertEqual(len(res["repeat_waste"]), 1)
        self.assertEqual(res["repeat_waste"][0]["category"], "Bakery")

    def test_duplicate_same_day(self):
        today = date(2026, 12, 20)
        existing = [{"log_id": 1, "user_id": 1, "food_name": "Milk", "category": "Dairy", "outcome": "used", "weight_kg": 1.0, "logged_date": today}]
        errs = validate_impact_entry(
            {"user_id": 1, "food_name": "milk", "category": "Dairy", "outcome": "used", "weight_kg": 1.0, "logged_date": today},
            existing,
            today,
        )
        self.assertEqual(len(errs), 1)


if __name__ == "__main__":
    unittest.main()
