from flask import Flask, jsonify
from db import get_db
from routes.items import items_bp
from routes.auth import auth_bp
import os

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY") or os.urandom(32)

app.register_blueprint(auth_bp)
app.register_blueprint(items_bp)

@app.route("/")
def index():
    return "Rescue Loop is running! Visit /health to test the database connection."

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
