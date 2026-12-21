from flask import Blueprint, render_template, session, redirect, url_for
rescue_bp = Blueprint("rescue", __name__)
@rescue_bp.route("/auto-rescue")
def auto_rescue():
    if not session.get("user_id"):
        return redirect(url_for("auth.login"))

    return render_template("rescue.html")