import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from db import get_db

def run_migrations():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS schema_migrations (
            filename VARCHAR(255) PRIMARY KEY,
            applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    cur.execute("SELECT filename FROM schema_migrations")
    applied = {row[0] for row in cur.fetchall()}

    migrations_dir = os.path.join("db", "migrations")
    for filename in sorted(os.listdir(migrations_dir)):
        if filename.endswith(".sql") and filename not in applied:
            print(f"Applying {filename}...")
            with open(os.path.join(migrations_dir, filename), "r", encoding="utf-8") as f:
                sql_script = f.read()
            for statement in sql_script.split(";"):
                if statement.strip():
                    cur.execute(statement)
            cur.execute("INSERT INTO schema_migrations (filename) VALUES (%s)", (filename,))
            conn.commit()
    cur.close()
    conn.close()
    print("Migrations complete.")

if __name__ == "__main__":
    run_migrations()
