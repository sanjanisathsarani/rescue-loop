
"""Background scheduler for automatic food rescue."""

import logging
from datetime import datetime
from apscheduler.schedulers.background import BackgroundScheduler
from db import get_db
from logic.rescue import is_food_expired, AUTO_RESCUE_STATUS

logger = logging.getLogger(__name__)

scheduler = BackgroundScheduler()


def process_auto_rescue():
    """Detect potential rescue candidates without modifying records."""

    logger.info("Automatic rescue check started.")

    conn = None
    cursor = None

    try:
        conn = get_db()
        cursor = conn.cursor(dictionary=True)

        cursor.execute("""
            SELECT item_id, owner_id, name, status, expiry_date
            FROM Items
            WHERE status = %s
            AND NOT EXISTS (
                SELECT 1
                FROM Listings
                WHERE Listings.item_id = Items.item_id
                AND Listings.status IN ('open', 'locked')
            )
        """, (AUTO_RESCUE_STATUS,))

        items = cursor.fetchall()

        now = datetime.now()

        candidates = []
        excluded_count = 0

        for item in items:
            if is_food_expired(item["expiry_date"], now):
                excluded_count += 1
                continue

            candidates.append(item)

        logger.info(
            "Found %s Critical items without active listings.",
            len(items)
        )

        logger.info(
            "Excluded %s items with expired or invalid expiry dates.",
            excluded_count
        )

        logger.info(
            "Found %s potential rescue candidates.",
            len(candidates)
        )

        logger.info("Automatic rescue check completed.")

    except Exception:
        logger.exception("Automatic rescue check failed.")
        raise

    finally:
        if cursor is not None:
            cursor.close()

        if conn is not None:
            conn.close()


def start_scheduler():
    """Start the background rescue scheduler."""

    if scheduler.running:
        return

    scheduler.add_job(
        process_auto_rescue,
        trigger="interval",
        minutes=5,
        id="auto_rescue_job",
        replace_existing=True,
        max_instances=1,
        coalesce=True
    )

    scheduler.start()

    logger.info("Rescue scheduler started successfully.")


def stop_scheduler():
    """Stop the background rescue scheduler."""

    if scheduler.running:
        scheduler.shutdown(wait=False)
        logger.info("Rescue scheduler stopped.")
