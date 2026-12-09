from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from db import get_db

auth_bp = Blueprint("auth", __name__)

@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        role = request.form.get("role", "Household")
        phone = request.form.get("phone", "").strip()
        loc_east = float(request.form.get("loc_east", 0.0))
        loc_north = float(request.form.get("loc_north", 0.0))
        notifications = request.form.get("notifications", "Push")

        if not name or not phone:
            flash("Name and phone number are required.", "error")
            return redirect(url_for("auth.register"))

        conn = get_db()
        cur = conn.cursor()
        cur.execute(
            """
            INSERT INTO Users (name, role, phone, loc_east, loc_north, notifications)
            VALUES (%s, %s, %s, %s, %s, %s)
            """,
            (name, role, phone, loc_east, loc_north, notifications),
        )
        conn.commit()
        user_id = cur.lastrowid
        cur.close()
        conn.close()

        session["user_id"] = user_id
        session["user_name"] = name
        session["user_role"] = role
        return redirect(url_for("items.inventory"))

    return render_template("login.html")

@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    conn = get_db()
    cur = conn.cursor(dictionary=True)

    if request.method == "POST":
        user_id = request.form.get("user_id")
        cur.execute("SELECT * FROM Users WHERE user_id = %s", (user_id,))
        user = cur.fetchone()
        cur.close()
        conn.close()

        if user:
            session["user_id"] = user["user_id"]
            session["user_name"] = user["name"]
            session["user_role"] = user["role"]
            return redirect(url_for("items.inventory"))
        flash("User not found.", "error")
        return redirect(url_for("auth.login"))

    cur.execute("SELECT user_id, name, role FROM Users ORDER BY user_id")
    users = cur.fetchall()
    cur.close()
    conn.close()
    return render_template("login.html", users=users)

@auth_bp.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("auth.login"))
