
import secrets
from datetime import date, datetime

from flask import Blueprint, render_template, session, redirect, url_for, request, flash
from db import get_db
from logic.rescue import (
    ACTION_USE,
    ACTION_SHARE,
    is_valid_rescue_action,
    is_rescue_eligible,
    is_food_expired
)

rescue_bp = Blueprint("rescue", __name__)


def get_csrf_token():
    """Generate or retrieve the rescue CSRF token."""
    if not session.get("rescue_csrf_token"):
        session["rescue_csrf_token"] = secrets.token_hex(32)

    return session["rescue_csrf_token"]


def get_expiry_warning(expiry_date, now=None):
    """Return an expiry warning for the rescue interface."""

    if now is None:
        now = datetime.now()

    if not is_food_expired(expiry_date, now):
        return None

    if isinstance(expiry_date, datetime):
        expiry_date = expiry_date.date()

    if not isinstance(expiry_date, date):
        return "Expiry date unavailable or invalid"

    if not isinstance(now, datetime):
        return "Expiry date could not be verified"

    if expiry_date == now.date():
        return "Expires today"

    return "Expired"


# Auto-Rescue page
@rescue_bp.route("/auto-rescue")
def auto_rescue():
    if not session.get("user_id"):
        return redirect(url_for("auth.login"))

    conn = get_db()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT *
        FROM Items
        WHERE owner_id = %s
        AND status IN ('Use Soon', 'Critical')
        ORDER BY expiry_date ASC
    """, (session["user_id"],))

    items = cursor.fetchall()

    cursor.close()
    conn.close()

    expiry_now = datetime.now()

    for item in items:
        item["expiry_warning"] = get_expiry_warning(
            item.get("expiry_date"),
            expiry_now
        )

    return render_template(
        "rescue.html",
        items=items,
        csrf_token=get_csrf_token()
    )


# Use It functionality
@rescue_bp.route("/auto-rescue/use/<int:item_id>", methods=["POST"])
def use_item(item_id):
    if not session.get("user_id"):
        return redirect(url_for("auth.login"))

    submitted_token = request.form.get("csrf_token", "")
    expected_token = session.get("rescue_csrf_token", "")

    if not expected_token or not secrets.compare_digest(
        submitted_token.encode("utf-8"),
        expected_token.encode("utf-8")
    ):
        flash("Invalid security token. Please try again.", "error")
        return redirect(url_for("rescue.auto_rescue"))

    conn = get_db()
    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT item_id, status
            FROM Items
            WHERE item_id = %s AND owner_id = %s
            FOR UPDATE
        """, (item_id, session["user_id"]))

        item = cursor.fetchone()

        if not item or not is_rescue_eligible(item["status"]):
            flash("This food item is not eligible for rescue.", "error")
            return redirect(url_for("rescue.auto_rescue"))

        cursor.execute("""
            SELECT listing_id
            FROM Listings
            WHERE item_id = %s
            AND status IN ('open', 'locked')
            FOR UPDATE
        """, (item_id,))

        if cursor.fetchall():
            flash("This food item has an active listing.", "error")
            return redirect(url_for("rescue.auto_rescue"))

        # Resolve the item and clear its Critical timestamp atomically.
        cursor.execute("""
            UPDATE Items
            SET status = 'Resolved',
                critical_since = NULL
            WHERE item_id = %s AND owner_id = %s
        """, (item_id, session["user_id"]))

        conn.commit()

        flash("Food item marked as used successfully.", "success")

    finally:
        conn.rollback()
        cursor.close()
        conn.close()

    return redirect(url_for("rescue.auto_rescue"))


# Share It functionality
@rescue_bp.route("/auto-rescue/share/<int:item_id>", methods=["POST"])
def share_item(item_id):
    if not session.get("user_id"):
        return redirect(url_for("auth.login"))

    submitted_token = request.form.get("csrf_token", "")
    expected_token = session.get("rescue_csrf_token", "")

    if not expected_token or not secrets.compare_digest(
        submitted_token.encode("utf-8"),
        expected_token.encode("utf-8")
    ):
        flash("Invalid security token. Please try again.", "error")
        return redirect(url_for("rescue.auto_rescue"))

    conn = get_db()
    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute("""
           SELECT item_id, status, expiry_date
            FROM Items
            WHERE item_id = %s AND owner_id = %s
            FOR UPDATE
        """, (item_id, session["user_id"]))

        item = cursor.fetchone()

        if not item or not is_rescue_eligible(item["status"]):
            flash("This food item is not eligible for rescue.", "error")
            return redirect(url_for("rescue.auto_rescue"))
        if is_food_expired(item.get("expiry_date")):
            flash("Expired food or food with an invalid expiry date cannot be shared.", "error")
            return redirect(url_for("rescue.auto_rescue"))
        cursor.execute("""
            SELECT listing_id
            FROM Listings
            WHERE item_id = %s
            AND status IN ('open', 'locked')
            FOR UPDATE
        """, (item_id,))

        if cursor.fetchall():
            flash("This food item has an active listing.", "error")
            return redirect(url_for("rescue.auto_rescue"))

        # Temporary placeholder until Member 5 integration
        flash("Sharing functionality is coming soon.", "info")

    finally:
        conn.rollback()
        cursor.close()
        conn.close()

    return redirect(url_for("rescue.auto_rescue"))
