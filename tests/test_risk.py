from datetime import date, timedelta

import pytest

from logic.risk import calculate_food_risk


@pytest.mark.parametrize(
    "days, percentage, status",
    [
        (8, 80.0, "Safe"),
        (4, 40.0, "Use Soon"),
        (1, 10.0, "Critical"),
        (-1, 0, "Expired"),
        (5, 50.0, "Use Soon"),
        (2, 20.0, "Use Soon"),
        (0, 0, "Expired"),
        (12, 100.0, "Safe"),
    ]
)
def test_food_risk(days, percentage, status):
    today = date(2027, 1, 1)
    expiry = today + timedelta(days=days)

    result = calculate_food_risk(expiry, 10, today)

    assert result["days_left"] == days
    assert result["remaining_percentage"] == percentage
    assert result["risk_status"] == status


@pytest.mark.parametrize("shelf_life", [0, -1])
def test_invalid_shelf_life(shelf_life):
    with pytest.raises(ValueError):
        calculate_food_risk(
            date(2027, 1, 5),
            shelf_life,
            date(2027, 1, 1)
        )