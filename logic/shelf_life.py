DEMO_SHELF_LIFE = {
    "Bakery": 5,
    "Dairy": 10,
    "Produce": 7,
    "Meat & fish": 4,
    "Cooked meals": 4,
    "Pantry": 120
}

VALID_STORAGE = ["Fridge", "Freezer", "Pantry"]


def get_demo_shelf_life(category, storage):

    if category not in DEMO_SHELF_LIFE:
        raise ValueError("Invalid food category")

    if storage not in VALID_STORAGE:
        raise ValueError("Invalid storage type")

    shelf_life = DEMO_SHELF_LIFE[category]

    if storage == "Freezer":
        shelf_life = shelf_life * 6

    return shelf_life