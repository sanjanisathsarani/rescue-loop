from datetime import datetime, timedelta


ALLOWED_RECEIVER_ROLES = {"Household", "Charity"}
MIN_CLAIM_HOURS = 1
MAX_CLAIM_HOURS = 48


def validate_listing_dates(pickup_start, pickup_end, item_expiry_date):
    if pickup_end <= pickup_start:
        return False, "Pickup end time must be after pickup start time."

    if pickup_end.date() > item_expiry_date:
        return False, "Pickup window must end on or before the item expiry date."

    return True, ""


def validate_claim_window(claim_window_hours):
    try:
        hours = int(claim_window_hours)
    except (TypeError, ValueError):
        return False, "Claim window must be a whole number of hours."

    if hours < MIN_CLAIM_HOURS or hours > MAX_CLAIM_HOURS:
        return False, f"Claim window must be between {MIN_CLAIM_HOURS} and {MAX_CLAIM_HOURS} hours."

    return True, ""


def can_user_claim_listing(user_role, user_id, listing_owner_id):
    if user_role not in ALLOWED_RECEIVER_ROLES:
        return False, "Only Household and Charity accounts can claim listings."

    if user_id == listing_owner_id:
        return False, "You cannot claim your own listing."

    return True, ""


def calculate_claim_expiry(claim_window_hours, now=None):
    base_time = now or datetime.now()
    return base_time + timedelta(hours=int(claim_window_hours))


def is_both_confirmed(owner_confirmed, receiver_confirmed):
    return bool(owner_confirmed) and bool(receiver_confirmed)