from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from db import get_db

auth_bp = Blueprint("auth", __name__)

@auth_bp.route("/register", methods=["POST"])
def register():
    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")
    role = request.form.get("role", "Household")
    phone = request.form.get("phone", "").strip()
    address = request.form.get("address", "").strip()

    if not name or not email or len(password) < 6:
        flash("Please fill in your name, email, and a password of at least 6 characters.")
        return redirect(url_for("auth.login"))

    pw_hash = generate_password_hash(password)
    conn = get_db()
    cur = conn.cursor()
    try:
        cur.execute(
            """
            INSERT INTO Users (name, email, password_hash, role, phone, address)
            VALUES (%s, %s, %s, %s, %s, %s)
            """,
            (name, email, pw_hash, role, phone, address),
        )
        conn.commit()
        session["user_id"] = cur.lastrowid
        session["user_name"] = name
        session["user_role"] = role
        return redirect(url_for("auth.profile"))
    except Exception as e:
        flash(f"Registration failed: {e}")
        return redirect(url_for("auth.login"))
    finally:
        cur.close()
        conn.close()

@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        conn = get_db()
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT * FROM Users WHERE email = %s", (email,))
        user = cur.fetchone()
        cur.close()
        conn.close()

        if user and user.get("password_hash") and check_password_hash(user["password_hash"], password):
            session["user_id"] = user["user_id"]
            session["user_name"] = user["name"]
            session["user_role"] = user["role"]
            return redirect(url_for("auth.profile"))

        flash("Invalid email or password.")
        return redirect(url_for("auth.login"))

    return render_template("login.html")

@auth_bp.route("/profile", methods=["GET", "POST"])
def profile():
    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    conn = get_db()
    cur = conn.cursor(dictionary=True)

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        phone = request.form.get("phone", "").strip()
        address = request.form.get("address", "").strip()

        cur.execute(
            """
            UPDATE Users
            SET name = %s, phone = %s, address = %s
            WHERE user_id = %s
            """,
            (name, phone, address, session["user_id"]),
        )
        conn.commit()
        session["user_name"] = name
        flash("Profile updated successfully!")

    cur.execute("SELECT * FROM Users WHERE user_id = %s", (session["user_id"],))
    user = cur.fetchone()
    cur.close()
    conn.close()
    return render_template("profile.html", user=user)

@auth_bp.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("auth.login"))
