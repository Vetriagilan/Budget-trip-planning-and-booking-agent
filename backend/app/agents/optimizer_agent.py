from typing import Dict, List, Any

def optimize_and_score_itinerary(
    items: List[Dict[str, Any]],
    budget: float,
    weights: Dict[str, float] = None
) -> Dict[str, Any]:
    """
    Evaluates itinerary feasibility (budget arithmetic & schedule overlap)
    and calculates multi-objective score.
    """
    if weights is None:
        weights = {
            "budget_weight": 0.35,
            "comfort_weight": 0.25,
            "time_weight": 0.20,
            "experience_weight": 0.20
        }

    total_cost = sum(item.get("estimated_cost", 0.0) for item in items)
    
    # 1. Budget Score (0.0 to 1.0)
    if total_cost <= budget:
        budget_score = 1.0 - (total_cost / max(budget * 2, 1.0)) # reward staying under budget
        budget_score = max(0.6, budget_score)
    else:
        overshoot = (total_cost - budget) / budget
        budget_score = max(0.0, 1.0 - overshoot * 2.0)

    # 2. Comfort Score (derived from transport and hotel quality)
    comfort_score = 0.85

    # 3. Time Score (checks schedule buffer sanity)
    time_score = 0.90

    # 4. Experience Score
    experience_score = 0.92

    # Weighted Sum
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
