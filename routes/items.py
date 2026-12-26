from flask import Blueprint, request, render_template, redirect, url_for, session
from db import get_db
from datetime import date, timedelta

items_bp = Blueprint("items", __name__)


@items_bp.route("/inventory")
def inventory():
    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    conn = get_db()
    cur = conn.cursor(dictionary=True)

    cur.execute(
        "SELECT * FROM Items WHERE owner_id = %s ORDER BY expiry_date",
        (session["user_id"],)
    )

    items = cur.fetchall()
    cur.close()
    conn.close()

    return render_template("inventory.html", items=items)


@items_bp.route("/inventory/add", methods=["POST"])
def add_item():
    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    name = request.form["name"]
    quantity = request.form["quantity"]
    category = request.form["category"]
    storage = request.form["storage"]
    shelf_life = int(request.form["shelf_life_days"])
    expiry = date.today() + timedelta(days=shelf_life)

    conn = get_db()
    cur = conn.cursor()

    cur.execute("""
        INSERT INTO Items
        (owner_id, name, quantity, category, storage,
        shelf_life_days, expiry_date)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
    """, (
        session["user_id"], name, quantity,
        category, storage, shelf_life, expiry
    ))

    conn.commit()
    cur.close()
    conn.close()

    return redirect(url_for("items.inventory"))


@items_bp.route("/inventory/edit/<int:item_id>", methods=["POST"])
def edit_item(item_id):
    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    conn = get_db()
    cur = conn.cursor()

    cur.execute("""
        UPDATE Items
        SET name = %s, quantity = %s,
            category = %s, storage = %s
        WHERE item_id = %s AND owner_id = %s
    """, (
        request.form["name"],
        request.form["quantity"],
        request.form["category"],
        request.form["storage"],
        item_id,
        session["user_id"]
    ))

    conn.commit()
    cur.close()
    conn.close()

    return redirect(url_for("items.inventory"))


@items_bp.route("/inventory/delete/<int:item_id>", methods=["POST"])
def delete_item(item_id):
    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    conn = get_db()
    cur = conn.cursor()

    cur.execute(
        "DELETE FROM Items WHERE item_id = %s AND owner_id = %s",
        (item_id, session["user_id"])
    )

    conn.commit()
    cur.close()
    conn.close()

    return redirect(url_for("items.inventory"))