from __future__ import annotations

from datetime import date
from typing import Any
from flask import Blueprint, jsonify, render_template, request
from db import get_db
from logic.impact_insights import CATEGORIES, compute_insights, validate_impact_entry

impact_bp = Blueprint("impact", __name__, url_prefix="/api")


def _safe_fetch_rows(user_id: int | None = None) -> tuple[list[dict[str, Any]], bool]:
    """Fetch ImpactLog rows; fall back cleanly if DB/table isn't ready yet."""
    try:
        conn = get_db()
        cur = conn.cursor(dictionary=True)
        try:
            if user_id is not None:
                cur.execute(
                    "SELECT * FROM ImpactLog WHERE user_id = %s ORDER BY logged_date DESC",
                    (user_id,),
                )
            else:
                cur.execute("SELECT * FROM ImpactLog ORDER BY logged_date DESC")
            return cur.fetchall(), True
        finally:
            cur.close()
            conn.close()
    except Exception:
        return [], False


def _get_optional_member_fallbacks(user_id: int | None) -> dict[str, Any]:
    """Fallback values until Members 2-5 wire live endpoints/tables."""
    return {
        "user_id": user_id,
        "rescue_score": None,          # Member 4
        "auto_rescue_counts": {},      # Member 4
        "at_risk_items": 0,            # Member 2
        "alerts": [],                  # Member 3
        "live_listings": 0,            # Member 5
        "pending_claims": 0,           # Member 5
    }


@impact_bp.get("/impact-log")
def list_impact_log():
    user_id = request.args.get("user_id", type=int)
    rows, db_ok = _safe_fetch_rows(user_id)
    return jsonify({"items": rows, "db_connected": db_ok})


@impact_bp.post("/impact-log")
def create_impact_log():
    payload = request.get_json(silent=True) or {}
    user_id = payload.get("user_id")
    existing, db_ok = _safe_fetch_rows(user_id)
    errors = validate_impact_entry(payload, existing, date.today())
    if errors:
        return jsonify({"errors": errors}), 400

    if not db_ok:
        return jsonify({"status": "fallback_validated", "id": None}), 202

    conn = get_db()
    cur = conn.cursor()
    try:
        cur.execute(
            """
            INSERT INTO ImpactLog (user_id, food_name, category, outcome, weight_kg, logged_date)
            VALUES (%s, %s, %s, %s, %s, COALESCE(%s, CURDATE()))
            """,
            (
                user_id,
                payload["food_name"].strip(),
                payload["category"],
                payload["outcome"],
                float(payload["weight_kg"]),
                payload.get("logged_date"),
            ),
        )
        conn.commit()
        return jsonify({"id": cur.lastrowid, "status": "created"}), 201
    finally:
        cur.close()
        conn.close()


@impact_bp.post("/shared-pickup-hook")
def record_shared_pickup_hook():
    """Idempotent hook for Member 5: prevents duplicate 'shared' rows per claim."""
    payload = request.get_json(silent=True) or {}
    claim_id = payload.get("claim_id")
    if claim_id is None:
        return jsonify({"errors": ["claim_id is required."]}), 400

    existing, db_ok = _safe_fetch_rows(payload.get("user_id"))
    for row in existing:
        if row.get("source_claim_id") == claim_id and row.get("outcome") == "shared":
            return jsonify({"status": "already_recorded", "claim_id": claim_id}), 200

    if not db_ok:
        return jsonify({"status": "fallback_idempotent_ok", "claim_id": claim_id}), 202

    conn = get_db()
    cur = conn.cursor()
    try:
        cur.execute(
            """
            INSERT INTO ImpactLog (user_id, food_name, category, outcome, weight_kg, logged_date)
            VALUES (%s, %s, %s, 'shared', %s, CURDATE())
            """,
            (
                payload.get("user_id"),
                (payload.get("food_name") or "Shared rescue").strip(),
                payload.get("category") or "Pantry",
                float(payload.get("weight_kg") or 0.5),
            ),
        )
        conn.commit()
        return jsonify({"id": cur.lastrowid, "status": "created", "claim_id": claim_id}), 201
    finally:
        cur.close()
        conn.close()


@impact_bp.get("/insights")
def get_insights():
    user_id = request.args.get("user_id", type=int)
    rows, db_ok = _safe_fetch_rows(user_id)
    summary = compute_insights(rows, date.today())
    summary["db_connected"] = db_ok
    summary["dependencies"] = _get_optional_member_fallbacks(user_id)
    return jsonify(summary)


impact_ui = Blueprint("impact_ui", __name__)


@impact_ui.get("/impact")
def impact_dashboard():
    user_id = request.args.get("user_id", type=int)
    rows, db_ok = _safe_fetch_rows(user_id)
    summary = compute_insights(rows, date.today())
    summary["db_connected"] = db_ok
    summary["dependencies"] = _get_optional_member_fallbacks(user_id)
    return render_template("impact_dashboard.html", summary=summary)


@impact_ui.route("/impact/log", methods=["GET", "POST"])
def impact_log_page():
    user_id = request.args.get("user_id", type=int)
    errors: list[str] = []
    message: str | None = None

    if request.method == "POST":
        payload = {
            "user_id": user_id,
            "food_name": request.form.get("food_name", ""),
            "category": request.form.get("category", ""),
            "outcome": request.form.get("outcome", ""),
            "weight_kg": request.form.get("weight_kg", 0),
            "logged_date": date.today(),
        }
        existing, db_ok = _safe_fetch_rows(user_id)
        errors = validate_impact_entry(payload, existing, date.today())
        if not errors:
            if not db_ok:
                message = "Validated in fallback mode (DB not connected yet)."
            else:
                conn = get_db()
                cur = conn.cursor()
                try:
                    cur.execute(
                        """
                        INSERT INTO ImpactLog (user_id, food_name, category, outcome, weight_kg, logged_date)
                        VALUES (%s, %s, %s, %s, %s, CURDATE())
                        """,
                        (
                            user_id,
                            payload["food_name"].strip(),
                            payload["category"],
                            payload["outcome"],
                            float(payload["weight_kg"]),
                        ),
                    )
                    conn.commit()
                    message = "Entry saved."
                finally:
                    cur.close()
                    conn.close()

    rows, _ = _safe_fetch_rows(user_id)
    return render_template(
        "impact_log.html",
        items=rows,
        categories=CATEGORIES,
        errors=errors,
        message=message,
    )


@impact_ui.get("/impact/insights")
def impact_insights_page():
    user_id = request.args.get("user_id", type=int)
    rows, db_ok = _safe_fetch_rows(user_id)
    summary = compute_insights(rows, date.today())
    summary["db_connected"] = db_ok
    return render_template("impact_insights.html", summary=summary)
