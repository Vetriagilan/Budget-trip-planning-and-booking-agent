from datetime import datetime
from typing import List, Optional, Generic, TypeVar, Any, Dict
from pydantic import BaseModel, EmailStr, Field, ConfigDict

T = TypeVar("T")

class ErrorDetail(BaseModel):
    code: str
    message: str
    details: Optional[Any] = None

class ApiResponse(BaseModel, Generic[T]):
    success: bool = True
    data: Optional[T] = None
    error: Optional[ErrorDetail] = None

# --- AUTH & USERS ---
class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6)
    full_name: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class RefreshTokenRequest(BaseModel):
    refresh_token: str

class UserPreferenceSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    budget_preference: str = "BALANCED"
    travel_style: str = "PEACEFUL"
    preferred_transport: str = "ANY"
    preferred_accommodation: str = "HOTEL"
    food_preferences: List[str] = []
    activity_preferences: List[str] = []
    comfort_level: str = "STANDARD"

class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    email: EmailStr
    full_name: str
    role: str
    avatar_url: Optional[str] = None
    is_active: bool
    created_at: datetime
    preferences: Optional[UserPreferenceSchema] = None

class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: UserOut

# --- NATURAL LANGUAGE GOAL EXTRACTION ---
class NaturalGoalRequest(BaseModel):
    prompt: str = Field(..., json_schema_extra={"example": "I have Saturday free, ₹3,000, I'm in Chennai and I want to get out of the city with two friends."})

class ExtractedGoal(BaseModel):
    origin: str
    destination: Optional[str] = None
    traveler_count: int = 1
    budget: float
    currency: str = "INR"
    duration: str = "1 day"
    available_date: Optional[str] = None
    preferences: List[str] = []
    trip_type: str = "DAY_TRIP"
    budget_tier: Optional[str] = None
    origin_lat: Optional[float] = None
    origin_lon: Optional[float] = None

# --- DESTINATIONS & PLACES ---
class PlaceOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    category: str
    description: Optional[str] = None
    latitude: float
    longitude: float
    average_duration: int
    estimated_cost: float
    rating: float
    tags: List[str] = []

class DestinationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    country: str
    state: Optional[str] = None
    description: Optional[str] = None
    latitude: float
    longitude: float
    destination_type: str
    average_cost: float
    tags: List[str] = []
    places: List[PlaceOut] = []

class DestinationRecommendation(BaseModel):
    destination: DestinationOut
    match_score: int
    match_reasons: List[str]
    estimated_travel_time: str
    estimated_total_cost: float
    distance_km: Optional[float] = None
    duration_minutes: Optional[int] = None
    budget_tier: Optional[str] = None
    fits_budget: Optional[bool] = None
    maps_directions_url: Optional[str] = None
    route_provider: Optional[str] = None
    weather: Optional[Dict[str, Any]] = None


class LocationResolveRequest(BaseModel):
    query: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None


class LocationResolveResponse(BaseModel):
    name: str
    state: Optional[str] = None
    country: Optional[str] = None
    formatted_address: str
    latitude: float
    longitude: float
    provider: str


class BudgetCheckRequest(BaseModel):
    origin: str
    destination: str
    start_date: str
    end_date: str
    traveler_count: int = 1
    budget: float
    trip_type: str = "DAY_TRIP"
    origin_lat: Optional[float] = None
    origin_lon: Optional[float] = None


class BudgetCheckResponse(BaseModel):
    is_feasible: bool
    destination: str
    origin: str
    traveler_count: int
    requested_days: int
    user_budget: float
    estimated_cost: float
    budget_shortfall: float
    suggested_days: Optional[int] = None
    suggested_days_cost: Optional[float] = None
    suggested_end_date: Optional[str] = None
    raised_budget: float
    budget_tier: str
    distance_km: float
    duration_minutes: int
    route_provider: str
    message: str


# --- TRIPS ---
class TripPreferenceCreate(BaseModel):
    budget_weight: float = 0.35
    comfort_weight: float = 0.25
    time_weight: float = 0.20
    experience_weight: float = 0.20
    adventure_weight: float = 0.0

class TripCreate(BaseModel):
    title: str
    origin: str
    destination: str
    start_date: str
    end_date: str
    traveler_count: int = 1
    budget: float
    currency: str = "INR"
    trip_type: str = "DAY_TRIP"
    primary_goal: str
    origin_lat: Optional[float] = None
    origin_lon: Optional[float] = None
    preferences: Optional[TripPreferenceCreate] = None

class TripUpdate(BaseModel):
    title: Optional[str] = None
    status: Optional[str] = None
    budget: Optional[float] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None

# --- ITINERARY & ITEMS ---
class ItineraryItemOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    item_type: str
    title: str
    description: Optional[str] = None
    start_time: str
    end_time: str
    location: str
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    estimated_cost: float
    provider: Optional[str] = None
    external_reference: Optional[str] = None
    status: str
    sequence_order: int

class DependencyOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    source_item_id: str
    dependent_item_id: str
    dependency_type: str
    severity_if_broken: str

class ItineraryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    trip_id: str
    version: int
    status: str
    total_estimated_cost: float
    generated_by: str
    created_at: datetime
    items: List[ItineraryItemOut] = []

class TripOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    user_id: str
    title: str
    origin: str
    destination: str
    start_date: str
    end_date: str
    traveler_count: int
    budget: float
    currency: str
    trip_type: str
    status: str
    primary_goal: str
    created_at: datetime
    active_itinerary: Optional[ItineraryOut] = None
    dependencies: List[DependencyOut] = []

# --- DISRUPTIONS & EVENTS ---
class SimulateDisruptionRequest(BaseModel):
    event_type: str = Field(..., json_schema_extra={"example": "FLIGHT_DELAY"})
    delay_hours: Optional[int] = 5
    title: Optional[str] = "5-Hour Flight Delay Detected"
    description: Optional[str] = "Inbound flight delayed due to severe air traffic congestion."
    affected_item_id: Optional[str] = None

class TravelEventOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    trip_id: str
    event_type: str
    severity: str
    title: str
    description: str
    source: str
    occurred_at: datetime
    raw_data: Dict[str, Any] = {}
    processed: bool

class RecoveryActionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    action_type: str
    target_item_id: str
    old_value: Dict[str, Any] = {}
    new_value: Dict[str, Any] = {}
    reason: str
    risk_level: str
    requires_confirmation: bool
    status: str

class RecoveryPlanOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    disruption_id: str
    summary: str
    estimated_cost_change: float
    goal_score: float
    status: str
    created_at: datetime
    actions: List[RecoveryActionOut] = []

class DisruptionCaseOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    trip_id: str
    event_id: str
    status: str
    impact_summary: str
    severity: str
    created_at: datetime
    event: Optional[TravelEventOut] = None
    recovery_plans: List[RecoveryPlanOut] = []

# --- AGENT RUNS & NOTIFICATIONS ---
class AgentRunOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    trip_id: Optional[str] = None
    agent_name: str
    run_id: str
    input_summary: Dict[str, Any] = {}
    output_summary: Dict[str, Any] = {}
    status: str
    latency_ms: int
    created_at: datetime

class NotificationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    type: str
    title: str
    message: str
    is_read: bool
    created_at: datetime
