from __future__ import annotations

from datetime import date, datetime, timedelta
from typing import Any

PRICE_PER_KG = 4.5
CO2_PER_KG = 2.5
WINDOW_DAYS = 30
REPEAT_WASTE_THRESHOLD = 3

CATEGORIES = (
    "Bakery",
    "Dairy",
    "Produce",
    "Meat & fish",
    "Cooked meals",
    "Pantry",
)

ADVICE = {
    "Bakery": "Buy smaller loaves and freeze half on day one.",
    "Dairy": "Buy smaller packs and check dates before restocking.",
    "Produce": "Plan meals for the week and freeze surplus early.",
    "Meat & fish": "Freeze portions on the day you buy.",
    "Cooked meals": "Cook smaller batches and freeze leftovers.",
    "Pantry": "Check the cupboard before you shop.",
}


def _to_date(value: Any) -> date:
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    return datetime.fromisoformat(str(value)).date()


def validate_impact_entry(
    entry: dict[str, Any],
    existing_rows: list[dict[str, Any]],
    ref_date: date,
    ignore_id: int | None = None,
) -> list[str]:
    errors: list[str] = []
    name = (entry.get("food_name") or "").strip()
    outcome = entry.get("outcome")
    category = entry.get("category")
    user_id = entry.get("user_id")

    try:
        weight_kg = float(entry.get("weight_kg", 0))
    except (TypeError, ValueError):
        weight_kg = 0.0

    if not name:
        errors.append("Enter a food name.")
    if category not in CATEGORIES:
        errors.append("Choose a valid food category.")
    if outcome not in ("used", "shared", "wasted"):
        errors.append("Outcome must be used, shared, or wasted.")
    if not (weight_kg > 0):
        errors.append("Weight must be more than 0 kg.")

    target_day = _to_date(entry.get("logged_date") or ref_date)
    for row in existing_rows:
        row_id = row.get("log_id") if "log_id" in row else row.get("id")
        if ignore_id is not None and row_id == ignore_id:
            continue
        if (
            row.get("user_id") == user_id
            and (row.get("food_name") or "").strip().lower() == name.lower()
            and row.get("outcome") == outcome
            and _to_date(row.get("logged_date")) == target_day
        ):
            errors.append(
                "Duplicate: the same outcome was already logged today for this item."
            )
            break

    return errors


def compute_insights(rows: list[dict[str, Any]], ref_date: date) -> dict[str, Any]:
    cutoff = ref_date - timedelta(days=WINDOW_DAYS)
    window_rows = [
        r
        for r in rows
        if cutoff < _to_date(r["logged_date"]) <= ref_date
    ]

    saved_kg = sum(
        float(r["weight_kg"])
        for r in window_rows
        if r["outcome"] in ("used", "shared")
    )
    wasted_kg = sum(
        float(r["weight_kg"])
        for r in window_rows
        if r["outcome"] == "wasted"
    )

    by_category = []
    repeat_waste = []

    for cat in CATEGORIES:
        cat_rows = [r for r in window_rows if r["category"] == cat]
        used_n = sum(1 for r in cat_rows if r["outcome"] == "used")
        shared_n = sum(1 for r in cat_rows if r["outcome"] == "shared")
        wasted_n = sum(1 for r in cat_rows if r["outcome"] == "wasted")
        total_n = used_n + shared_n + wasted_n
        waste_rate = (wasted_n / total_n) if total_n else 0.0

        by_category.append(
            {
                "category": cat,
                "used": used_n,
                "shared": shared_n,
                "wasted": wasted_n,
                "waste_rate": waste_rate,
            }
        )
        if wasted_n >= REPEAT_WASTE_THRESHOLD:
            repeat_waste.append(
                {
                    "category": cat,
                    "count": wasted_n,
                    "advice": ADVICE[cat],
                }
            )

    return {
        "saved_kg": round(saved_kg, 2),
        "wasted_kg": round(wasted_kg, 2),
        "money_saved": round(saved_kg * PRICE_PER_KG),
        "co2_avoided": round(saved_kg * CO2_PER_KG),
        "by_category": by_category,
        "repeat_waste": repeat_waste,
    }
