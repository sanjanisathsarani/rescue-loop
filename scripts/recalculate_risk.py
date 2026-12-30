from db import get_db
from logic.risk_persistence import recalculate_food_risks


def run_risk_update():
    conn = get_db()

    try:
        conn.start_transaction()

        updated = recalculate_food_risks(conn)

        conn.commit()
        return updated

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


if __name__ == "__main__":
    updated = run_risk_update()
    print(f"Risk recalculation completed: {updated} items updated.")