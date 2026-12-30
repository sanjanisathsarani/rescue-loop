"""Background scheduler for automatic food rescue."""

import logging
import os
from datetime import datetime, timezone
from apscheduler.schedulers.background import BackgroundScheduler
from db import get_db
from scripts.recalculate_risk import run_risk_update
from logic.rescue import (
    is_auto_rescue_eligible,
    AUTO_RESCUE_STATUS
)

logger = logging.getLogger(__name__)

scheduler = BackgroundScheduler()


def process_auto_rescue():
    """Detect eligible rescue candidates without modifying records."""

    logger.info("Automatic rescue check started.")

    conn = None
    cursor = None

    try:
        conn = get_db()
        cursor = conn.cursor(dictionary=True)

        cursor.execute("""
            SELECT
                i.item_id,
                i.owner_id,
                i.name,
                i.status,
                i.expiry_date,
                i.critical_since,
                u.auto_share_consent
            FROM Items i
            JOIN Users u ON i.owner_id = u.user_id
            WHERE i.status = %s
            AND NOT EXISTS (
                SELECT 1
                FROM Listings l
                WHERE l.item_id = i.item_id
                AND l.status IN ('open', 'locked')
            )
        """, (AUTO_RESCUE_STATUS,))

        items = cursor.fetchall()

        now_utc = datetime.now(timezone.utc).replace(tzinfo=None)
        now_local = datetime.now()

        candidates = []
        excluded_count = 0

        for item in items:

            if not is_auto_rescue_eligible(
                status=item["status"],
                risk_detected_at=item["critical_since"],
                consent=item["auto_share_consent"] == 1,
                has_active_listing=False,
                now=now_utc,
                expiry_date=item["expiry_date"],
                expiry_now=now_local
            ):
                excluded_count += 1
                continue

            candidates.append(item)

        logger.info(
            "Found %s Critical items without active listings.",
            len(items)
        )

        logger.info(
            "Excluded %s ineligible items.",
            excluded_count
        )

        logger.info(
            "Found %s eligible automatic rescue candidates.",
            len(candidates)
        )

        logger.info("Automatic rescue check completed.")

        return candidates

    except Exception:
        logger.exception("Automatic rescue check failed.")
        raise

    finally:
        if cursor is not None:
            cursor.close()

        if conn is not None:
            conn.close()


def run_rescue_cycle():
    """Optionally refresh risk before running the read-only detector."""
    if os.getenv("RESCUE_REFRESH_RISK") == "1":
        # Let failures propagate so we never scan after a failed refresh.
        updated = run_risk_update()
        logger.info("Refreshed risk for %s changed items.", updated)
    return process_auto_rescue()


def start_scheduler():
    """Start the background rescue scheduler."""

    if scheduler.running:
        return

    scheduler.add_job(
        run_rescue_cycle,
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