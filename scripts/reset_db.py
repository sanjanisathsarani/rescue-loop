import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from db import get_db
from scripts.migrate import run_migrations

def reset_database():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SET FOREIGN_KEY_CHECKS = 0")
    for table in ["ImpactLog", "Claims", "Listings", "Items", "Users", "schema_migrations"]:
        cur.execute(f"DROP TABLE IF EXISTS {table}")
    cur.execute("SET FOREIGN_KEY_CHECKS = 1")
    conn.commit()
    cur.close()
    conn.close()

    run_migrations()

    conn = get_db()
    cur = conn.cursor()
    with open(os.path.join("db", "seed.sql"), "r", encoding="utf-8") as f:
        seed_script = f.read()
    for statement in seed_script.split(";"):
        if statement.strip():
            cur.execute(statement)
    conn.commit()
    cur.close()
    conn.close()
    print("Database reset and seeded successfully.")

if __name__ == "__main__":
    reset_database()
