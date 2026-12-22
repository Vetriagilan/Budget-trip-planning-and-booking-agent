from typing import TypedDict, List, Dict, Any, Optional

class TripState(TypedDict):
    trip_id: Optional[str]
    user_goal: Dict[str, Any]
    origin: str
    destination: str
    budget: float
    traveler_count: int
    duration_days: int
    preferences: Dict[str, Any]
    candidate_destinations: List[Dict[str, Any]]
    selected_destination: Optional[Dict[str, Any]]
    current_itinerary: List[Dict[str, Any]]
    dependencies: List[Dict[str, Any]]
    disruption_event: Optional[Dict[str, Any]]
    affected_items: List[Dict[str, Any]]
    candidate_recoveries: List[Dict[str, Any]]
    selected_recovery: Optional[Dict[str, Any]]
    requires_user_confirmation: bool
    status: str
    agent_logs: List[Dict[str, Any]]
