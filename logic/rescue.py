"""Food rescue decision management module."""

from datetime import datetime, timedelta

ACTION_USE = "use"
ACTION_SHARE = "share"
AUTO_RESCUE_HOURS = 24

AT_RISK_STATUSES = ("Use Soon", "Critical")


def is_valid_rescue_action(action):
    """Check whether a rescue action is supported."""
    return action in (ACTION_USE, ACTION_SHARE)


def is_rescue_eligible(status):
    """Check whether a food item has an eligible risk status."""
    return status in AT_RISK_STATUSES


def is_auto_rescue_due(risk_detected_at, now=None):
    """Check whether the 24-hour rescue period has passed."""

    if risk_detected_at is None:
        return False

    if now is None:
        now = datetime.now()

    rescue_deadline = risk_detected_at + timedelta(
        hours=AUTO_RESCUE_HOURS
    )

    return now >= rescue_deadline


def is_auto_rescue_eligible(
    status,
    risk_detected_at,
    consent,
    has_active_listing=False,
    now=None
):
    """Check whether an item qualifies for automatic rescue."""

    return (
        is_rescue_eligible(status)
        and consent is True
        and not has_active_listing
        and is_auto_rescue_due(risk_detected_at, now)
    )