from flask import Blueprint, jsonify, session
from db import get_db
from logic.risk import calculate_food_risk
from logic.recipes import get_recipe_suggestion


risk_recipes_bp = Blueprint("risk_recipes", __name__)


@risk_recipes_bp.route("/api/risk-recipes", methods=["GET"])
def risk_recipes():

    user_id = session.get("user_id")

    if user_id is None:
        return jsonify({"error": "Login required"}), 401

    conn = get_db()
    cur = conn.cursor(dictionary=True)

    try:
        cur.execute(
            """
            SELECT item_id, name, category, storage,
                   shelf_life_days, expiry_date, status
            FROM Items
            WHERE owner_id = %s
              AND status IN ('Safe', 'Use Soon', 'Critical', 'Expired')
            ORDER BY expiry_date ASC
            """,
            (user_id,)
        )

        items = cur.fetchall()

    finally:
        cur.close()
        conn.close()

    results = []

    for item in items:

        try:
            risk = calculate_food_risk(
                item["expiry_date"],
                item["shelf_life_days"]
            )

            recipe = get_recipe_suggestion(
                item["category"],
                risk["risk_status"]
            )

        except ValueError:
            risk = {
                "days_left": None,
                "remaining_percentage": None,
                "risk_status": "Unknown"
            }
            recipe = None

        results.append({
            "item_id": item["item_id"],
            "name": item["name"],
            "category": item["category"],
            "storage": item["storage"],
            "expiry_date": item["expiry_date"].isoformat(),
            "days_left": risk["days_left"],
            "remaining_percentage": risk["remaining_percentage"],
            "risk_status": risk["risk_status"],
            "recipe_suggestion": recipe
        })

    return jsonify({
        "items": results,
        "notice": "Expiry estimates do not establish food safety."
    })