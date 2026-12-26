
import os
import logging
import atexit

from flask import Flask, jsonify
from dotenv import load_dotenv
from db import get_db

from routes.auth import auth_bp
from routes.rescue import rescue_bp
from routes.risk_recipes import risk_recipes_bp
from routes.items import items_bp
from routes.impact import impact_bp, impact_ui
from routes.sharing import sharing_bp

from logic.scheduler import start_scheduler, stop_scheduler

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY") or os.urandom(32)

app.register_blueprint(auth_bp)
app.register_blueprint(rescue_bp)
app.register_blueprint(risk_recipes_bp)
app.register_blueprint(items_bp)
app.register_blueprint(impact_bp)
app.register_blueprint(impact_ui)
app.register_blueprint(sharing_bp)


@app.route("/health")
def health():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM Users")
    user_count = cur.fetchone()[0]
    cur.close()
    conn.close()

    return jsonify({
        "status": "ok",
        "seeded_users": user_count
    })


if __name__ == "__main__":
    if os.environ.get("WERKZEUG_RUN_MAIN") == "true":
        start_scheduler()
        atexit.register(stop_scheduler)

    app.run(debug=True)
