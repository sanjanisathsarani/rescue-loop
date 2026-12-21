"""Background scheduler for automatic food rescue."""

import logging
from apscheduler.schedulers.background import BackgroundScheduler
from db import get_db

logger = logging.getLogger(__name__)

scheduler = BackgroundScheduler()


def process_auto_rescue():
    """Detect at-risk food items without modifying records."""

    logger.info("Automatic rescue check started.")

    conn = None
    cursor = None

    try:
        conn = get_db()
        cursor = conn.cursor(dictionary=True)

        cursor.execute("""
            SELECT item_id, owner_id, name, status, expiry_date
            FROM Items
            WHERE status IN ('Use Soon', 'Critical')
            AND NOT EXISTS (
                SELECT 1
                FROM Listings
                WHERE Listings.item_id = Items.item_id
                AND Listings.status IN ('open', 'locked')
            )
        """)

        items = cursor.fetchall()

        logger.info(
            "Found %s potential rescue candidates.",
            len(items)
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