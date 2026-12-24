"""Food rescue decision management module."""

from datetime import date, datetime, timedelta, timezone

ACTION_USE = "use"
ACTION_SHARE = "share"
AUTO_RESCUE_HOURS = 24

AT_RISK_STATUSES = ("Use Soon", "Critical")
AUTO_RESCUE_STATUS = "Critical"


def is_valid_rescue_action(action):
    """Check whether a rescue action is supported."""
    return action in (ACTION_USE, ACTION_SHARE)


def is_rescue_eligible(status):
    """Check whether a food item has an eligible risk status."""
    return status in AT_RISK_STATUSES


def normalize_utc_timestamp(value):
    """Convert a valid timestamp to timezone-naive UTC."""

    if not isinstance(value, datetime):
        return None

    try:
        if value.utcoffset() is not None:
            return value.astimezone(timezone.utc).replace(
                tzinfo=None
            )

        return value.replace(tzinfo=None)

    except (ValueError, TypeError, OverflowError):
        return None


def is_food_expired(expiry_date, now=None):
    """Check whether food is expired or has an invalid expiry date."""

    if now is None:
        now = datetime.now()

    if not isinstance(now, datetime):
        return True

    if isinstance(expiry_date, datetime):
        expiry_date = expiry_date.date()

    if not isinstance(expiry_date, date):
        return True

    return expiry_date <= now.date()


def is_auto_rescue_due(risk_detected_at, now=None):
    """Check whether the 24-hour rescue period has passed."""

    if now is None:
        now = datetime.now(timezone.utc)

    risk_detected_at = normalize_utc_timestamp(
        risk_detected_at
    )

    now = normalize_utc_timestamp(now)

    if risk_detected_at is None or now is None:
        return False

    if risk_detected_at > now:
        return False

    elapsed_time = now - risk_detected_at

    return elapsed_time >= timedelta(
        hours=AUTO_RESCUE_HOURS
    )


def is_auto_rescue_eligible(
    status,
    risk_detected_at,
    consent,
    has_active_listing=False,
    now=None,
    expiry_date=None,
    expiry_now=None
):
    """Check whether an item qualifies for automatic rescue."""

    if expiry_now is None:
        expiry_now = now if now is not None else datetime.now()

    if now is None:
        now = datetime.now(timezone.utc)

    return (
        status == AUTO_RESCUE_STATUS
        and consent is True
        and not has_active_listing
        and not is_food_expired(expiry_date, expiry_now)
        and is_auto_rescue_due(risk_detected_at, now)
    )
