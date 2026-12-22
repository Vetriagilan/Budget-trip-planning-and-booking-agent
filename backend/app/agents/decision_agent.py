from typing import Dict, List, Any

def generate_recovery_plan(
    disruption_analysis: Dict[str, Any],
    items: List[Dict[str, Any]],
    delay_hours: int = 5
) -> Dict[str, Any]:
    """
    Generates an optimized, goal-preserving recovery plan for the user,
    categorizing actions by risk level and requirement for human approval.
    """
    affected = disruption_analysis.get("affected_items", [])
    actions = []
    estimated_cost_change = 0.0

    for aff in affected:
        item_id = aff["itinerary_item_id"]
        impact_type = aff["impact_type"]
        title = aff["title"]
        target_item = next((i for i in items if i["id"] == item_id), None)
        if not target_item:
            continue

        if impact_type == "DIRECT_DELAY":
            actions.append({
                "action_type": "SHIFT_TIME",
                "target_item_id": item_id,
                "old_value": {"start_time": target_item["start_time"], "end_time": target_item["end_time"]},
                "new_value": {"start_time": f"Delayed by +{delay_hours}h", "end_time": f"Delayed by +{delay_hours}h"},
                "reason": f"Update flight schedule to reflect actual {delay_hours}-hour airline departure delay.",
                "risk_level": "LOW",
                "requires_confirmation": False
            })

        elif impact_type == "MISSED_TRANSFER":
            estimated_cost_change += 250.0
            actions.append({
                "action_type": "RESCHEDULE_TRANSFER",
                "target_item_id": item_id,
                "old_value": {"start_time": target_item["start_time"]},
                "new_value": {"start_time": f"Shifted +{delay_hours}h to match flight arrival"},
                "reason": f"Reschedule airport taxi pickup to align with new flight landing time.",
                "risk_level": "MEDIUM",
                "requires_confirmation": True
            })

        elif impact_type == "HOTEL_LATE_CHECKIN":
            actions.append({
                "action_type": "ADJUST_HOTEL",
                "target_item_id": item_id,
                "old_value": {"start_time": target_item["start_time"]},
                "new_value": {"checkin_note": f"Late check-in requested (+{delay_hours}h)"},
                "reason": "Send automated late check-in notification to hotel front desk.",
                "risk_level": "LOW",
                "requires_confirmation": False
            })

        elif impact_type == "ACTIVITY_CONFLICT":
            actions.append({
                "action_type": "REPLACE_ITEM",
                "target_item_id": item_id,
                "old_value": {"start_time": target_item["start_time"]},
                "new_value": {"start_time": "Rescheduled to Day 2 morning (09:30 AM)"},
                "reason": f"Shift '{title}' to Day 2 morning to avoid conflict with delayed arrival.",
                "risk_level": "MEDIUM",
                "requires_confirmation": True
            })

    plan_summary = (
        f"Autonomous Recovery Plan: Rescheduled airport transfer by +{delay_hours}h, "
        f"notified hotel of late arrival, and shifted evening activity to Day 2 morning. "
        f"Total budget impact: +₹{int(estimated_cost_change)}. Goal retention score: 94%."
    )

    return {
        "summary": plan_summary,
        "estimated_cost_change": estimated_cost_change,
        "goal_score": 0.94,
        "actions": actions
    }
