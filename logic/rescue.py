"""Food rescue decision management module."""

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