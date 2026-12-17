def calculate_budget_summary(
    total_budget: float,
    estimated_cost: float,
    number_of_days: int
):
    if total_budget < 0 or estimated_cost < 0:
        raise ValueError("Budget amounts cannot be negative")

    if number_of_days <= 0:
        raise ValueError("Number of days must be greater than zero")

    remaining_budget = total_budget - estimated_cost

    daily_budget = total_budget / number_of_days

    daily_estimated_cost = estimated_cost / number_of_days

    return {
        "total_budget": total_budget,
        "estimated_cost": estimated_cost,
        "remaining_budget": remaining_budget,
        "daily_budget": round(daily_budget, 2),
        "daily_estimated_cost": round(daily_estimated_cost, 2)
    }



ALLOWED_CATEGORIES = {
    "accommodation",
    "food",
    "transport",
    "activities",
    "miscellaneous"
}

def calculate_category_total(breakdown: dict):
    if set(breakdown.keys()) != ALLOWED_CATEGORIES:
        raise ValueError("Invalid expense categories")

    if any(amount < 0 for amount in breakdown.values()):
        raise ValueError("Expense amounts cannot be negative")
    
    return sum(breakdown.values())