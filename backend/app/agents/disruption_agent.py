from typing import Dict, List, Any
from datetime import datetime, timedelta

def analyze_disruption_impact(
    event: Dict[str, Any],
    items: List[Dict[str, Any]],
    dependencies: List[Dict[str, Any]]
) -> Dict[str, Any]:
    """
    Traverses the inter-dependency graph to identify all direct and downstream
    affected itinerary items when a travel disruption occurs.
    """
    event_type = event.get("event_type", "FLIGHT_DELAY")
    delay_hours = event.get("delay_hours", 5)
    
    # 1. Identify primary affected item
    primary_item = None
    for item in items:
        if item.get("item_type") in ["FLIGHT", "BUS", "TRAIN"]:
            primary_item = item
            break
    if not primary_item and items:
        primary_item = items[0]

    if not primary_item:
        return {"affected_items": [], "impact_summary": "No items in itinerary to affect."}

    affected_items = []
    
    # Direct Impact on Flight/Transport
    affected_items.append({
        "itinerary_item_id": primary_item["id"],
        "title": primary_item["title"],
        "impact_type": "DIRECT_DELAY",
        "impact_score": 1.0,
        "details": f"Delayed by {delay_hours} hours"
    })

    # Traverse Dependencies
    source_to_dependents = {}
    for dep in dependencies:
        src = dep["source_item_id"]
        if src not in source_to_dependents:
            source_to_dependents[src] = []
        source_to_dependents[src].append(dep)

    # Queue traversal
    queue = [primary_item["id"]]
    visited = {primary_item["id"]}

    while queue:
        current_id = queue.pop(0)
        deps = source_to_dependents.get(current_id, [])
        for dep in deps:
            tgt_id = dep["dependent_item_id"]
            if tgt_id not in visited:
                visited.add(tgt_id)
                queue.append(tgt_id)

                # Find target item
                tgt_item = next((i for i in items if i["id"] == tgt_id), None)
                if tgt_item:
                    impact_type = "SCHEDULE_CONFLICT"
                    if tgt_item["item_type"] == "TAXI":
                        impact_type = "MISSED_TRANSFER"
                    elif tgt_item["item_type"] == "HOTEL":
                        impact_type = "HOTEL_LATE_CHECKIN"
                    elif tgt_item["item_type"] == "ACTIVITY":
                        impact_type = "ACTIVITY_CONFLICT"

                    affected_items.append({
                        "itinerary_item_id": tgt_item["id"],
                        "title": tgt_item["title"],
                        "impact_type": impact_type,
                        "impact_score": 0.85 if dep.get("severity_if_broken") == "CRITICAL" else 0.5,
                        "details": f"Affected due to upstream dependency on {primary_item['title']}"
                    })

    summary = (
        f"{event_type.replace('_', ' ').title()}: Primary travel segment '{primary_item['title']}' "
        f"delayed by {delay_hours} hours. This impacts {len(affected_items) - 1} downstream components "
        f"including transport transfers, hotel check-in, and scheduled activities."
    )

    return {
        "event_id": event.get("id"),
        "severity": "CRITICAL" if len(affected_items) >= 3 else "MEDIUM",
        "impact_summary": summary,
        "affected_items": affected_items
    }
