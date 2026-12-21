import pytest

from logic.shelf_life import get_demo_shelf_life


@pytest.mark.parametrize(
    "category, storage, expected",
    [
        ("Bakery", "Fridge", 5),
        ("Dairy", "Fridge", 10),
        ("Produce", "Fridge", 7),
        ("Meat & fish", "Fridge", 4),
        ("Cooked meals", "Fridge", 4),
        ("Pantry", "Pantry", 120),
        ("Bakery", "Freezer", 30),
        ("Produce", "Freezer", 42),
    ]
)
def test_shelf_life(category, storage, expected):
    result = get_demo_shelf_life(category, storage)
    assert result == expected


def test_invalid_category():
    with pytest.raises(ValueError):
        get_demo_shelf_life("Unknown", "Fridge")


def test_invalid_storage():
    with pytest.raises(ValueError):
        get_demo_shelf_life("Dairy", "Unknown")