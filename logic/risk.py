from datetime import date


def calculate_food_risk(expiry_date, shelf_life_days, today=None):

    if today is None:
        today = date.today()

    if shelf_life_days <= 0:
        raise ValueError("Shelf life must be greater than zero")

    days_left = (expiry_date - today).days

    remaining_ratio = max(
        0, min(1, days_left / shelf_life_days)
    )

    if days_left <= 0:
        risk_status = "Expired"

    elif remaining_ratio > 0.5:
        risk_status = "Safe"

    elif remaining_ratio >= 0.2:
        risk_status = "Use Soon"

    else:
        risk_status = "Critical"

    return {
        "days_left": days_left,
        "remaining_percentage": round(remaining_ratio * 100, 2),
        "risk_status": risk_status
    }