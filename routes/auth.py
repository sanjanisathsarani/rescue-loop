import re
from flask import Blueprint, render_template, request, redirect, url_for, session
from werkzeug.security import generate_password_hash, check_password_hash
from db import get_db

auth_bp = Blueprint("auth", __name__)

AREA_COORDS = {
    "Central": (2.0, 3.0),
    "North": (4.0, 7.0),
    "East": (7.0, 3.0),
    "Harbour": (9.0, 3.0),
}

@auth_bp.route("/")
def home():
    if "user_id" in session:
        return redirect(url_for("auth.users_list"))
    return render_template("home.html")

@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        form = request.form
        name = form.get("name", "").strip()
        email = form.get("email", "").strip().lower()
        phone = form.get("phone", "").strip()
        role = form.get("role", "Household")
        area = form.get("area", "Central")
        notifications = form.get("notifications", "Push")
        password = form.get("password", "")
        confirm = form.get("confirm_password", "")
        safety = form.get("safety_agreed")

        errors = []
        if not name:
            errors.append("Enter a name.")
        if not re.match(r"^\+?[0-9\s\-]{7,15}$", phone):
            errors.append("Enter a valid phone number (7 to 15 digits, e.g. +1 555-0100).")
        if not re.match(r"^[^@]+@[^@]+\.[^@]+$", email):
            errors.append("Enter a valid email address.")
        if len(password) < 8 or not re.search(r"[A-Za-z]", password) or not re.search(r"[0-9]", password):
            errors.append("Password needs at least 8 characters, with a letter and a number.")
        elif password != confirm:
            errors.append("Passwords do not match.")
        if not safety:
            errors.append("Please accept the food-safety notice to continue.")

        if errors:
            return render_template("register.html", errors=errors, form=form)

        loc_east, loc_north = AREA_COORDS.get(area, (2.0, 3.0))
        pw_hash = generate_password_hash(password)

        conn = get_db()
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT user_id FROM Users WHERE email = %s OR phone = %s", (email, phone))
        if cur.fetchone():
            cur.close()
            conn.close()
            return render_template(
                "register.html",
                errors=["An account with that email or phone number already exists."],
                form=form,
            )

        cur.execute(
            """
            INSERT INTO Users (name, email, password_hash, role, phone, area, loc_east, loc_north, notifications)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            """,
            (name, email, pw_hash, role, phone, area, loc_east, loc_north, notifications),
        )
        conn.commit()
        session["user_id"] = cur.lastrowid
        session["user_name"] = name
        session["user_role"] = role
        cur.close()
        conn.close()
        return redirect(url_for("auth.users_list"))

    return render_template("register.html", form={})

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
            return redirect(url_for("auth.users_list"))

        return render_template("login.html", errors=["Email or password is incorrect."], email=email)

    return render_template("login.html")

@auth_bp.route("/demo-login", methods=["POST"])
def demo_login():
    conn = get_db()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT * FROM Users WHERE email = 'maya@example.com'")
    user = cur.fetchone()

    if not user:
        pw_hash = generate_password_hash("rescue123")
        cur.execute(
            """
            INSERT INTO Users (name, email, password_hash, role, phone, area, loc_east, loc_north, notifications)
            VALUES ('Maya Fernando', 'maya@example.com', %s, 'Household', '+1 555-0101', 'Central', 2.0, 3.0, 'Push')
            """,
            (pw_hash,),
        )
        conn.commit()
        user_id = cur.lastrowid
        user_name = "Maya Fernando"
        user_role = "Household"
    else:
        user_id = user["user_id"]
        user_name = user["name"]
        user_role = user["role"]

    cur.close()
    conn.close()

    session["user_id"] = user_id
    session["user_name"] = user_name
    session["user_role"] = user_role
    return redirect(url_for("auth.users_list"))

@auth_bp.route("/users")
def users_list():
    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    edit_id = request.args.get("edit_id", type=int)
    conn = get_db()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT * FROM Users ORDER BY user_id ASC")
    users = cur.fetchall()

    edit_user = None
    if edit_id:
        cur.execute("SELECT * FROM Users WHERE user_id = %s", (edit_id,))
        edit_user = cur.fetchone()

    cur.close()
    conn.close()
    return render_template("users.html", users=users, edit_user=edit_user)

@auth_bp.route("/users/save", methods=["POST"])
def save_user():
    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    user_id = request.form.get("user_id")
    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip().lower()
    phone = request.form.get("phone", "").strip()
    role = request.form.get("role", "Household")
    loc_east = float(request.form.get("loc_east", 2.0))
    loc_north = float(request.form.get("loc_north", 3.0))
    notifications = request.form.get("notifications", "Push")

    conn = get_db()
    cur = conn.cursor(dictionary=True)

    if user_id:
        cur.execute(
            """
            UPDATE Users
            SET name = %s, email = %s, phone = %s, role = %s, loc_east = %s, loc_north = %s, notifications = %s
            WHERE user_id = %s
            """,
            (name, email, phone, role, loc_east, loc_north, notifications, user_id),
        )
    else:
        pw_hash = generate_password_hash("rescue123")
        cur.execute(
            """
            INSERT INTO Users (name, email, password_hash, role, phone, area, loc_east, loc_north, notifications)
            VALUES (%s, %s, %s, %s, %s, 'Central', %s, %s, %s)
            """,
            (name, email, pw_hash, role, phone, loc_east, loc_north, notifications),
        )

    conn.commit()
    cur.close()
    conn.close()
    return redirect(url_for("auth.users_list"))

@auth_bp.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("auth.home"))
