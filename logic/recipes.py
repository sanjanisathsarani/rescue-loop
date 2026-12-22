RECIPE_IDEAS = {
    "Produce": "Stir-fry or smoothie",
    "Dairy": "Pancakes or creamy sauce",
    "Bakery": "French toast or croutons",
    "Cooked meals": "Fried rice",
    "Meat & fish": "Curry",
    "Pantry": "One-pot meal"
}


def get_recipe_suggestion(category, risk_status):

    if category not in RECIPE_IDEAS:
        raise ValueError("Invalid food category")

    if risk_status not in ["Safe", "Use Soon", "Critical", "Expired"]:
        raise ValueError("Invalid risk status")

    if risk_status == "Expired":
        return None

    return RECIPE_IDEAS[category]