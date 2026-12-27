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