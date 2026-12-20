"""Food rescue decision management module."""

ACTION_USE = "use"
ACTION_SHARE = "share"
AUTO_RESCUE_HOURS = 24
def is_valid_rescue_action(action):
    """Check whether a rescue action is supported."""
    return action in (ACTION_USE, ACTION_SHARE)