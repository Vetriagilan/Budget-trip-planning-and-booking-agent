from typing import Dict, List, Any

def optimize_and_score_itinerary(
    items: List[Dict[str, Any]],
    budget: float,
    weights: Dict[str, float] = None
) -> Dict[str, Any]:
    """
    Evaluates itinerary feasibility (budget arithmetic, transport/stay comfort,
    schedule balance, and activity variety) and calculates multi-objective score.
    """
    if weights is None:
        weights = {
            "budget_weight": 0.35,
            "comfort_weight": 0.25,
            "time_weight": 0.20,
            "experience_weight": 0.20
        }

    total_cost = sum(item.get("estimated_cost", 0.0) for item in items)
    safe_budget = max(budget, 1.0)

    # 1. Budget Score (0.0 to 1.0)
    if total_cost <= safe_budget:
        budget_score = max(0.68, 1.0 - (total_cost / (safe_budget * 2.2)))
    else:
        overshoot = (total_cost - safe_budget) / safe_budget
        budget_score = max(0.1, 1.0 - overshoot * 1.4)

    # 2. Comfort Score derived from transport/stay types
    item_types = [i.get("item_type", "") for i in items]
    comfort_score = 0.78
    if "HOTEL" in item_types:
        comfort_score += 0.08
    if "TAXI" in item_types or "FLIGHT" in item_types or "TRAIN" in item_types:
        comfort_score += 0.06
    comfort_score = min(0.96, comfort_score)

    # 3. Time Score based on itinerary pacing
    n_items = len(items)
    if 3 <= n_items <= 12:
        time_score = 0.91
    elif n_items > 12:
        time_score = 0.80
    else:
        time_score = 0.72

    # 4. Experience Score based on category diversity
    unique_types = len(set(item_types))
    experience_score = min(0.96, 0.70 + unique_types * 0.06)

    total_score = (
        weights["budget_weight"] * budget_score +
        weights["comfort_weight"] * comfort_score +
        weights["time_weight"] * time_score +
        weights["experience_weight"] * experience_score
    ) * 100.0

    return {
        "total_estimated_cost": total_cost,
        "within_budget": total_cost <= budget,
        "budget_remaining": max(0.0, budget - total_cost),
        "overall_score": int(total_score),
        "breakdown": {
            "budget_score": round(budget_score, 2),
            "comfort_score": round(comfort_score, 2),
            "time_score": round(time_score, 2),
            "experience_score": round(experience_score, 2)
        }
    }
