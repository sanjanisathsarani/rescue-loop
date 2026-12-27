import os
from flask import Flask, jsonify
from dotenv import load_dotenv
from db import get_db
from routes.items import items_bp
from routes.impact import impact_bp, impact_ui
from routes.auth import auth_bp
from routes.risk_recipes import risk_recipes_bp

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY") or os.urandom(32)

app.register_blueprint(impact_bp)
app.register_blueprint(impact_ui)
app.register_blueprint(auth_bp)
app.register_blueprint(risk_recipes_bp)
app.register_blueprint(items_bp)

try:
    from routes.sharing import sharing_bp
    app.register_blueprint(sharing_bp)
except ImportError as e:
    print(f"Skipping sharing_bp (missing file): {e}")

@app.route("/health")
def health():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM Users")
    user_count = cur.fetchone()[0]
    cur.close()
    conn.close()
    return jsonify({"status": "ok", "seeded_users": user_count})

if __name__ == "__main__":
    app.run(debug=True)
