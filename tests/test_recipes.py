import pytest

from logic.recipes import get_recipe_suggestion


@pytest.mark.parametrize(
    "category, expected",
    [
        ("Produce", "Stir-fry or smoothie"),
        ("Dairy", "Pancakes or creamy sauce"),
        ("Bakery", "French toast or croutons"),
        ("Cooked meals", "Fried rice"),
        ("Meat & fish", "Curry"),
        ("Pantry", "One-pot meal"),
    ]
)
def test_recipe_suggestions(category, expected):
    assert get_recipe_suggestion(category, "Use Soon") == expected


def test_expired_food():
    assert get_recipe_suggestion("Produce", "Expired") is None


def test_safe_food():
    assert get_recipe_suggestion("Bakery", "Safe") == "French toast or croutons"


def test_critical_food():
    assert get_recipe_suggestion("Dairy", "Critical") == "Pancakes or creamy sauce"


def test_invalid_category():
    with pytest.raises(ValueError):
        get_recipe_suggestion("Unknown", "Safe")


def test_invalid_risk_status():
    with pytest.raises(ValueError):
        get_recipe_suggestion("Produce", "Unknown")