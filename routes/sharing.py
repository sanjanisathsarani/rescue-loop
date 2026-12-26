from datetime import datetime
from flask import Blueprint, flash, g, redirect, render_template, request, session, url_for
import mysql.connector

from db import get_db
from logic.sharing import (
    calculate_claim_expiry,
    can_user_claim_listing,
    is_both_confirmed,
    validate_claim_window,
    validate_listing_dates,
)
sharing_bp = Blueprint("sharing", __name__)


def _current_user_id():
    user = getattr(g, "user", None)
    if isinstance(user, dict) and user.get("user_id"):
        return int(user["user_id"])
    for key in ("user_id", "uid"):
        if session.get(key):
            return int(session[key])
    raw = request.args.get("user_id") or request.form.get("user_id")
    return int(raw) if raw else None


def _get_user(cursor, user_id):
    cursor.execute(
        "SELECT user_id, name, role FROM Users WHERE user_id = %s",
        (user_id,),
    )
    return cursor.fetchone()


def _expire_overdue_claims(conn, cursor):
    now = datetime.now()
    cursor.execute(
        """
        SELECT claim_id, listing_id
        FROM Claims
        WHERE status = 'active' AND expires_at <= %s
        """,
        (now,),
    )
    overdue = cursor.fetchall()
    for row in overdue:
        claim_id = row["claim_id"]
        listing_id = row["listing_id"]
        cursor.execute(
            "UPDATE Claims SET status = 'expired' WHERE claim_id = %s AND status = 'active'",
            (claim_id,),
        )
        cursor.execute(
            "UPDATE Listings SET status = 'open' WHERE listing_id = %s AND status = 'locked'",
            (listing_id,),
        )
        cursor.execute(
            """
            UPDATE Items i
            JOIN Listings l ON l.item_id = i.item_id
            SET i.status = 'Listed'
            WHERE l.listing_id = %s AND i.status = 'Claimed'
            """,
            (listing_id,),
        )
    if overdue:
        conn.commit()


@sharing_bp.route("/listings", methods=["GET", "POST"])
def listings_page():
    user_id = _current_user_id()
    conn = get_db()
    cursor = conn.cursor(dictionary=True)

    try:
        _expire_overdue_claims(conn, cursor)
        current_user = _get_user(cursor, user_id) if user_id else None

        if request.method == "POST":
            if not current_user:
                flash("Please log in first to create a listing.", "error")
                return redirect(url_for("sharing.listings_page"))

            item_id = request.form.get("item_id", type=int)
            pickup_start_raw = request.form.get("pickup_start", "").strip()
            pickup_end_raw = request.form.get("pickup_end", "").strip()

            if not item_id or not pickup_start_raw or not pickup_end_raw:
                flash("Item and pickup start/end times are required.", "error")
                return redirect(url_for("sharing.listings_page"))

            pickup_start = datetime.fromisoformat(pickup_start_raw)
            pickup_end = datetime.fromisoformat(pickup_end_raw)

            cursor.execute(
                "SELECT item_id, owner_id, expiry_date, status FROM Items WHERE item_id = %s",
                (item_id,),
            )
            item = cursor.fetchone()
            if not item or item["owner_id"] != current_user["user_id"]:
                flash("You can only list your own items.", "error")
                return redirect(url_for("sharing.listings_page"))

            if item["status"] in ("Listed", "Claimed"):
                flash("This item is already listed or claimed.", "error")
                return redirect(url_for("sharing.listings_page"))

            ok, msg = validate_listing_dates(pickup_start, pickup_end, item["expiry_date"])
            if not ok:
                flash(msg, "error")
                return redirect(url_for("sharing.listings_page"))

            cursor.execute(
                """
                INSERT INTO Listings (item_id, owner_id, pickup_start, pickup_end, status)
                VALUES (%s, %s, %s, %s, 'open')
                """,
                (item_id, current_user["user_id"], pickup_start, pickup_end),
            )
            cursor.execute(
                "UPDATE Items SET status = 'Listed' WHERE item_id = %s",
                (item_id,),
            )
            conn.commit()
            flash("Listing published successfully.", "success")
            return redirect(url_for("sharing.listings_page", user_id=current_user["user_id"]))

        cursor.execute(
            """
            SELECT l.listing_id, l.item_id, l.owner_id, l.pickup_start, l.pickup_end, l.status,
                   i.name AS item_name, i.quantity, i.category, i.expiry_date,
                   u.name AS owner_name, u.role AS owner_role
            FROM Listings l
            JOIN Items i ON i.item_id = l.item_id
            JOIN Users u ON u.user_id = l.owner_id
            WHERE l.status = 'open'
            ORDER BY l.created_at DESC
            """
        )
        open_listings = cursor.fetchall()

        user_items = []
        if current_user:
            cursor.execute(
                """
                SELECT item_id, name, quantity, category, expiry_date, status
                FROM Items
                WHERE owner_id = %s AND status IN ('Safe', 'Use Soon', 'Critical')
                ORDER BY expiry_date ASC
                """,
                (current_user["user_id"],),
            )
            user_items = cursor.fetchall()

        return render_template(
            "listings.html",
            listings=open_listings,
            user_items=user_items,
            current_user=current_user,
        )
    finally:
        cursor.close()
        conn.close()


@sharing_bp.route("/listings/<int:listing_id>/edit", methods=["POST"])
def edit_listing(listing_id):
    user_id = _current_user_id()
    conn = get_db()
    cursor = conn.cursor(dictionary=True)

    try:
        current_user = _get_user(cursor, user_id) if user_id else None
        if not current_user:
            flash("Please log in first.", "error")
            return redirect(url_for("sharing.listings_page"))

        cursor.execute(
            """
            SELECT l.listing_id, l.owner_id, l.status, i.expiry_date
            FROM Listings l
            JOIN Items i ON i.item_id = l.item_id
            WHERE l.listing_id = %s
            """,
            (listing_id,),
        )
        listing = cursor.fetchone()
        if not listing or listing["owner_id"] != current_user["user_id"]:
            flash("Only the listing owner can edit this listing.", "error")
            return redirect(url_for("sharing.listings_page", user_id=current_user["user_id"]))

        if listing["status"] == "closed":
            flash("Closed listings cannot be edited.", "error")
            return redirect(url_for("sharing.listings_page", user_id=current_user["user_id"]))

        pickup_start = datetime.fromisoformat(request.form["pickup_start"])
        pickup_end = datetime.fromisoformat(request.form["pickup_end"])

        ok, msg = validate_listing_dates(pickup_start, pickup_end, listing["expiry_date"])
        if not ok:
            flash(msg, "error")
            return redirect(url_for("sharing.listings_page", user_id=current_user["user_id"]))

        cursor.execute(
            """
            UPDATE Listings
            SET pickup_start = %s, pickup_end = %s
            WHERE listing_id = %s
            """,
            (pickup_start, pickup_end, listing_id),
        )
        conn.commit()
        flash("Pickup window updated.", "success")
        return redirect(url_for("sharing.listings_page", user_id=current_user["user_id"]))
    finally:
        cursor.close()
        conn.close()


@sharing_bp.route("/listings/<int:listing_id>/close", methods=["POST"])
def close_listing(listing_id):
    user_id = _current_user_id()
    conn = get_db()
    cursor = conn.cursor(dictionary=True)

    try:
        current_user = _get_user(cursor, user_id) if user_id else None
        if not current_user:
            flash("Please log in first.", "error")
            return redirect(url_for("sharing.listings_page"))

        cursor.execute(
            "SELECT listing_id, item_id, owner_id, status FROM Listings WHERE listing_id = %s",
            (listing_id,),
        )
        listing = cursor.fetchone()
        if not listing or listing["owner_id"] != current_user["user_id"]:
            flash("Only the owner can close this listing.", "error")
            return redirect(url_for("sharing.listings_page", user_id=current_user["user_id"]))

        cursor.execute(
            "SELECT claim_id FROM Claims WHERE listing_id = %s AND status = 'active'",
            (listing_id,),
        )
        if cursor.fetchone():
            flash("Cannot close a listing while a claim is active.", "error")
            return redirect(url_for("sharing.listings_page", user_id=current_user["user_id"]))

        cursor.execute(
            "UPDATE Listings SET status = 'closed' WHERE listing_id = %s",
            (listing_id,),
        )
        cursor.execute(
            "UPDATE Items SET status = 'Safe' WHERE item_id = %s AND status = 'Listed'",
            (listing["item_id"],),
        )
        conn.commit()
        flash("Listing closed.", "success")
        return redirect(url_for("sharing.listings_page", user_id=current_user["user_id"]))
    finally:
        cursor.close()
        conn.close()


@sharing_bp.route("/listings/<int:listing_id>/claim", methods=["POST"])
def claim_listing(listing_id):
    user_id = _current_user_id()
    conn = get_db()
    cursor = conn.cursor(dictionary=True)

    try:
        conn.start_transaction()
        _expire_overdue_claims(conn, cursor)

        current_user = _get_user(cursor, user_id) if user_id else None
        if not current_user:
            conn.rollback()
            flash("Please log in first to claim a listing.", "error")
            return redirect(url_for("sharing.listings_page"))

        claim_hours = request.form.get("claim_window_hours", 6)
        ok, msg = validate_claim_window(claim_hours)
        if not ok:
            conn.rollback()
            flash(msg, "error")
            return redirect(url_for("sharing.listings_page", user_id=current_user["user_id"]))
        claim_hours = int(claim_hours)

        cursor.execute(
            """
            SELECT listing_id, item_id, owner_id, status
            FROM Listings
            WHERE listing_id = %s
            FOR UPDATE
            """,
            (listing_id,),
        )
        listing = cursor.fetchone()
        if not listing:
            conn.rollback()
            flash("Listing not found.", "error")
            return redirect(url_for("sharing.listings_page", user_id=current_user["user_id"]))

        ok, msg = can_user_claim_listing(
            current_user["role"], current_user["user_id"], listing["owner_id"]
        )
        if not ok:
            conn.rollback()
            flash(msg, "error")
            return redirect(url_for("sharing.listings_page", user_id=current_user["user_id"]))

        if listing["status"] != "open":
            conn.rollback()
            flash("This listing is no longer open for claiming.", "error")
            return redirect(url_for("sharing.listings_page", user_id=current_user["user_id"]))

        expires_at = calculate_claim_expiry(claim_hours)

        cursor.execute(
            """
            INSERT INTO Claims (listing_id, receiver_id, claim_window_hours, expires_at, status)
            VALUES (%s, %s, %s, %s, 'active')
            """,
            (listing_id, current_user["user_id"], claim_hours, expires_at),
        )
        cursor.execute(
            "UPDATE Listings SET status = 'locked' WHERE listing_id = %s AND status = 'open'",
            (listing_id,),
        )
        cursor.execute(
            "UPDATE Items SET status = 'Claimed' WHERE item_id = %s",
            (listing["item_id"],),
        )
        conn.commit()
        flash("Listing claimed! Claim window started.", "success")
        return redirect(url_for("sharing.claims_page", user_id=current_user["user_id"]))
    except mysql.connector.Error:
        conn.rollback()
        flash("Could not claim listing due to a database error.", "error")
        return redirect(url_for("sharing.listings_page"))
    finally:
        cursor.close()
        conn.close()


@sharing_bp.route("/claims")
def claims_page():
    user_id = _current_user_id()
    conn = get_db()
    cursor = conn.cursor(dictionary=True)

    try:
        _expire_overdue_claims(conn, cursor)
        current_user = _get_user(cursor, user_id) if user_id else None

        cursor.execute(
            """
            SELECT c.claim_id, c.listing_id, c.receiver_id, c.claim_window_hours,
                   c.expires_at, c.owner_confirmed, c.receiver_confirmed, c.status,
                   l.owner_id, l.pickup_start, l.pickup_end,
                   i.name AS item_name, i.category, i.quantity,
                   r.name AS receiver_name, o.name AS owner_name
            FROM Claims c
            JOIN Listings l ON l.listing_id = c.listing_id
            JOIN Items i ON i.item_id = l.item_id
            JOIN Users r ON r.user_id = c.receiver_id
            JOIN Users o ON o.user_id = l.owner_id
            ORDER BY c.created_at DESC
            """
        )
        claims = cursor.fetchall()
        return render_template("claims.html", claims=claims, current_user=current_user)
    finally:
        cursor.close()
        conn.close()


@sharing_bp.route("/claims/<int:claim_id>/window", methods=["POST"])
def update_claim_window(claim_id):
    user_id = _current_user_id()
    conn = get_db()
    cursor = conn.cursor(dictionary=True)

    try:
        current_user = _get_user(cursor, user_id) if user_id else None
        if not current_user:
            flash("Please log in first.", "error")
            return redirect(url_for("sharing.claims_page"))

        hours_raw = request.form.get("claim_window_hours")
        ok, msg = validate_claim_window(hours_raw)
        if not ok:
            flash(msg, "error")
            return redirect(url_for("sharing.claims_page", user_id=current_user["user_id"]))
        hours = int(hours_raw)

        cursor.execute(
            """
            SELECT c.claim_id, c.receiver_id, c.status, l.owner_id
            FROM Claims c
            JOIN Listings l ON l.listing_id = c.listing_id
            WHERE c.claim_id = %s
            """,
            (claim_id,),
        )
        claim = cursor.fetchone()
        if not claim or claim["status"] != "active":
            flash("Only active claims can have their window updated.", "error")
            return redirect(url_for("sharing.claims_page", user_id=current_user["user_id"]))

        if current_user["user_id"] not in (claim["receiver_id"], claim["owner_id"]):
            flash("Not authorized to update this claim window.", "error")
            return redirect(url_for("sharing.claims_page", user_id=current_user["user_id"]))

        new_expiry = calculate_claim_expiry(hours)
        cursor.execute(
            """
            UPDATE Claims
            SET claim_window_hours = %s, expires_at = %s
            WHERE claim_id = %s
            """,
            (hours, new_expiry, claim_id),
        )
        conn.commit()
        flash("Claim window updated.", "success")
        return redirect(url_for("sharing.claims_page", user_id=current_user["user_id"]))
    finally:
        cursor.close()
        conn.close()


@sharing_bp.route("/claims/<int:claim_id>/confirm", methods=["POST"])
def confirm_pickup(claim_id):
    user_id = _current_user_id()
    conn = get_db()
    cursor = conn.cursor(dictionary=True)

    try:
        conn.start_transaction()
        current_user = _get_user(cursor, user_id) if user_id else None
        if not current_user:
            conn.rollback()
            flash("Please log in first.", "error")
            return redirect(url_for("sharing.claims_page"))

        cursor.execute(
            """
            SELECT c.claim_id, c.listing_id, c.receiver_id, c.owner_confirmed,
                   c.receiver_confirmed, c.status, l.owner_id, l.item_id,
                   i.name AS item_name, i.category
            FROM Claims c
            JOIN Listings l ON l.listing_id = c.listing_id
            JOIN Items i ON i.item_id = l.item_id
            WHERE c.claim_id = %s
            FOR UPDATE
            """,
            (claim_id,),
        )
        claim = cursor.fetchone()
        if not claim or claim["status"] != "active":
            conn.rollback()
            flash("Claim is not active.", "error")
            return redirect(url_for("sharing.claims_page", user_id=current_user["user_id"]))

        uid = current_user["user_id"]
        owner_conf = bool(claim["owner_confirmed"])
        recv_conf = bool(claim["receiver_confirmed"])

        if uid == claim["owner_id"]:
            owner_conf = True
            cursor.execute(
                "UPDATE Claims SET owner_confirmed = TRUE WHERE claim_id = %s",
                (claim_id,),
            )
        elif uid == claim["receiver_id"]:
            recv_conf = True
            cursor.execute(
                "UPDATE Claims SET receiver_confirmed = TRUE WHERE claim_id = %s",
                (claim_id,),
            )
        else:
            conn.rollback()
            flash("Only the owner or receiver can confirm pickup.", "error")
            return redirect(url_for("sharing.claims_page", user_id=uid))

        if is_both_confirmed(owner_conf, recv_conf):
            cursor.execute(
                "UPDATE Claims SET status = 'completed' WHERE claim_id = %s",
                (claim_id,),
            )
            cursor.execute(
                "UPDATE Listings SET status = 'closed' WHERE listing_id = %s",
                (claim["listing_id"],),
            )
            cursor.execute(
                "UPDATE Items SET status = 'Resolved' WHERE item_id = %s",
                (claim["item_id"],),
            )
            cursor.execute(
                """
                INSERT INTO ImpactLog (user_id, food_name, category, outcome, weight_kg, logged_date)
                VALUES (%s, %s, %s, 'shared', 0.50, CURDATE())
                """,
                (claim["owner_id"], claim["item_name"], claim["category"]),
            )
            flash("Pickup confirmed by both parties! Claim completed.", "success")
        else:
            flash("Confirmation recorded. Waiting for the other party.", "success")

        conn.commit()
        return redirect(url_for("sharing.claims_page", user_id=uid))
    except mysql.connector.Error:
        conn.rollback()
        flash("Could not confirm pickup due to a database error.", "error")
        return redirect(url_for("sharing.claims_page"))
    finally:
        cursor.close()
        conn.close()