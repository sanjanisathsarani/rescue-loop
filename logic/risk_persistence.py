from datetime import date, datetime, timezone
from logic.risk import calculate_food_risk
PROTECTED_STATUSES = {"Listed", "Claimed", "Resolved"}


def calculate_status_transition(
    current_status,
    critical_since,
    calculated_status,
    now_utc
):
    if current_status in PROTECTED_STATUSES:
        return current_status, None

    if calculated_status == "Critical":

        if current_status == "Critical" and critical_since is not None:
            return "Critical", critical_since

        return "Critical", now_utc

    return calculated_status, None

def recalculate_food_risks(conn, today=None, now_utc=None):
    cur = conn.cursor(dictionary=True)

    try:
        cur.execute("""
            SELECT item_id, status, critical_since,
                   expiry_date, shelf_life_days
            FROM Items
            WHERE status IN (
                'Safe', 'Use Soon', 'Critical', 'Expired'
            )
            OR (
                status IN ('Listed', 'Claimed', 'Resolved')
                AND critical_since IS NOT NULL
            )
            ORDER BY item_id
            FOR UPDATE
        """)

        items = cur.fetchall()

        if today is None:
            today = date.today()

        if now_utc is None:
            now_utc = datetime.now(timezone.utc)

        if now_utc.tzinfo is not None:
            now_utc = now_utc.astimezone(timezone.utc)

        now_utc = now_utc.replace(tzinfo=None, microsecond=0)

        updated = 0

        for item in items:
            current_status = item["status"]
            timestamp = item["critical_since"]

            if current_status in PROTECTED_STATUSES:
                new_status = current_status
                new_timestamp = None

            else:
                try:
                    risk = calculate_food_risk(
                        item["expiry_date"],
                        item["shelf_life_days"],
                        today
                    )

                    new_status, new_timestamp = calculate_status_transition(
                        current_status,
                        timestamp,
                        risk["risk_status"],
                        now_utc
                    )

                except ValueError:
                    new_status = current_status
                    new_timestamp = None

            if (
                new_status != current_status
                or new_timestamp != timestamp
            ):
                cur.execute("""
                    UPDATE Items
                    SET status = %s, critical_since = %s
                    WHERE item_id = %s
                """, (
                    new_status,
                    new_timestamp,
                    item["item_id"]
                ))

                updated += 1

        return updated

    finally:
        cur.close()