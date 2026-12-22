import uuid
from datetime import datetime
from typing import Optional, List
from sqlalchemy import (
    Column, String, Boolean, Integer, Float, Numeric, DateTime, Text, ForeignKey, JSON
)
from sqlalchemy.orm import relationship
from app.database import Base

def generate_uuid():
    return str(uuid.uuid4())

class User(Base):
    __tablename__ = "users"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=False)
    avatar_url = Column(String(512), nullable=True)
    role = Column(String(50), default="USER", nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    preferences = relationship("UserPreference", back_populates="user", uselist=False, cascade="all, delete-orphan")
    refresh_tokens = relationship("RefreshToken", back_populates="user", cascade="all, delete-orphan")
    trips = relationship("Trip", back_populates="user", cascade="all, delete-orphan")
    notifications = relationship("Notification", back_populates="user", cascade="all, delete-orphan")
    audit_logs = relationship("AuditLog", back_populates="user")


class RefreshToken(Base):
    __tablename__ = "refresh_tokens"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    token_hash = Column(String(255), nullable=False, index=True)
    expires_at = Column(DateTime, nullable=False)
    revoked_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    user = relationship("User", back_populates="refresh_tokens")


class UserPreference(Base):
    __tablename__ = "user_preferences"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    budget_preference = Column(String(50), default="BALANCED") # BUDGET, BALANCED, LUXURY
    travel_style = Column(String(50), default="BALANCED") # PEACEFUL, ADVENTUROUS, CULTURAL, FAST_PACED
    preferred_transport = Column(String(50), default="ANY")
    preferred_accommodation = Column(String(50), default="HOTEL")
    food_preferences = Column(JSON, default=list) # e.g. ["VEGETARIAN", "LOCAL"]
    activity_preferences = Column(JSON, default=list) # e.g. ["BEACH", "HISTORICAL", "NATURE"]
    accessibility_preferences = Column(JSON, default=dict)
    comfort_level = Column(String(50), default="STANDARD")
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    user = relationship("User", back_populates="preferences")


class Trip(Base):
    __tablename__ = "trips"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(255), nullable=False)
    origin = Column(String(255), nullable=False)
    destination = Column(String(255), nullable=False)
    start_date = Column(String(50), nullable=False) # YYYY-MM-DD
    end_date = Column(String(50), nullable=False) # YYYY-MM-DD
    traveler_count = Column(Integer, default=1, nullable=False)
    budget = Column(Float, nullable=False)
    currency = Column(String(10), default="INR", nullable=False)
    trip_type = Column(String(50), default="DAY_TRIP", nullable=False) # MICRO_TRIP, DAY_TRIP, DOMESTIC, INTERNATIONAL, MULTI_CITY
    status = Column(String(50), default="PLANNED", nullable=False) # DRAFT, PLANNED, ACTIVE, DISRUPTED, RECOVERED, COMPLETED
    primary_goal = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    user = relationship("User", back_populates="trips")
    trip_preferences = relationship("TripPreference", back_populates="trip", uselist=False, cascade="all, delete-orphan")
    itineraries = relationship("Itinerary", back_populates="trip", cascade="all, delete-orphan")
    dependencies = relationship("Dependency", back_populates="trip", cascade="all, delete-orphan")
    travel_events = relationship("TravelEvent", back_populates="trip", cascade="all, delete-orphan")
    disruption_cases = relationship("DisruptionCase", back_populates="trip", cascade="all, delete-orphan")
    agent_runs = relationship("AgentRun", back_populates="trip", cascade="all, delete-orphan")


class TripPreference(Base):
    __tablename__ = "trip_preferences"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    trip_id = Column(String(36), ForeignKey("trips.id", ondelete="CASCADE"), unique=True, nullable=False)
    budget_weight = Column(Float, default=0.35)
    comfort_weight = Column(Float, default=0.25)
    time_weight = Column(Float, default=0.20)
    experience_weight = Column(Float, default=0.20)
    adventure_weight = Column(Float, default=0.0)
    custom_constraints = Column(JSON, default=dict)

    trip = relationship("Trip", back_populates="trip_preferences")


class Destination(Base):
    __tablename__ = "destinations"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    name = Column(String(255), nullable=False, index=True)
    country = Column(String(100), default="India", nullable=False)
    state = Column(String(100), nullable=True)
    description = Column(Text, nullable=True)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    destination_type = Column(String(50), default="DOMESTIC") # NEARBY, DOMESTIC, INTERNATIONAL
    average_cost = Column(Float, default=2000.0)
    tags = Column(JSON, default=list) # ["peaceful", "beach", "food", "heritage"]
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    places = relationship("Place", back_populates="destination", cascade="all, delete-orphan")


class Place(Base):
    __tablename__ = "places"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    destination_id = Column(String(36), ForeignKey("destinations.id", ondelete="CASCADE"), nullable=False)
    name = Column(String(255), nullable=False)
    category = Column(String(50), nullable=False) # ATTRACTION, RESTAURANT, HOTEL, TRANSPORT_HUB
    description = Column(Text, nullable=True)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    average_duration = Column(Integer, default=60) # minutes
    estimated_cost = Column(Float, default=0.0)
    rating = Column(Float, default=4.5)
    tags = Column(JSON, default=list)

    destination = relationship("Destination", back_populates="places")


class Itinerary(Base):
    __tablename__ = "itineraries"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    trip_id = Column(String(36), ForeignKey("trips.id", ondelete="CASCADE"), nullable=False, index=True)
    version = Column(Integer, default=1, nullable=False)
    status = Column(String(50), default="ACTIVE", nullable=False) # ACTIVE, SUPERSEDED
    total_estimated_cost = Column(Float, default=0.0, nullable=False)
    generated_by = Column(String(100), default="Autonomous Planner Agent", nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    trip = relationship("Trip", back_populates="itineraries")
    items = relationship("ItineraryItem", back_populates="itinerary", cascade="all, delete-orphan", order_by="ItineraryItem.sequence_order")


class ItineraryItem(Base):
    __tablename__ = "itinerary_items"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    itinerary_id = Column(String(36), ForeignKey("itineraries.id", ondelete="CASCADE"), nullable=False, index=True)
    item_type = Column(String(50), nullable=False) # FLIGHT, TRAIN, BUS, TAXI, HOTEL, ACTIVITY, RESTAURANT, FREE_TIME, OTHER
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    start_time = Column(String(50), nullable=False) # ISO String or HH:MM
    end_time = Column(String(50), nullable=False)
    location = Column(String(255), nullable=False)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    estimated_cost = Column(Float, default=0.0, nullable=False)
    provider = Column(String(100), nullable=True)
    external_reference = Column(String(100), nullable=True)
    status = Column(String(50), default="SCHEDULED", nullable=False) # SCHEDULED, AFFECTED, CONFIRMED, CANCELLED, REPLACED
    sequence_order = Column(Integer, nullable=False, default=1)

    itinerary = relationship("Itinerary", back_populates="items")


class Dependency(Base):
    __tablename__ = "dependencies"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    trip_id = Column(String(36), ForeignKey("trips.id", ondelete="CASCADE"), nullable=False, index=True)
    source_item_id = Column(String(36), nullable=False) # ID of prerequisite item
    dependent_item_id = Column(String(36), nullable=False) # ID of dependent item
    dependency_type = Column(String(50), default="SCHEDULE_AFTER") # SCHEDULE_AFTER, LOCATION_TRANSFER, CHECKIN_CHECKOUT, RESERVATION_TIMING
    severity_if_broken = Column(String(50), default="CRITICAL") # LOW, MEDIUM, CRITICAL
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    trip = relationship("Trip", back_populates="dependencies")


class TravelEvent(Base):
    __tablename__ = "travel_events"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    trip_id = Column(String(36), ForeignKey("trips.id", ondelete="CASCADE"), nullable=False, index=True)
    event_type = Column(String(50), nullable=False) # FLIGHT_DELAY, FLIGHT_CANCELLED, WEATHER_ALERT, PRICE_CHANGE, TRAFFIC_DELAY, HOTEL_CHANGE
    severity = Column(String(50), default="MEDIUM", nullable=False) # LOW, MEDIUM, HIGH, CRITICAL
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    source = Column(String(100), default="SIMULATION", nullable=False)
    occurred_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    raw_data = Column(JSON, default=dict)
    processed = Column(Boolean, default=False, nullable=False)

    trip = relationship("Trip", back_populates="travel_events")
    disruption_case = relationship("DisruptionCase", back_populates="event", uselist=False)


class DisruptionCase(Base):
    __tablename__ = "disruption_cases"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    trip_id = Column(String(36), ForeignKey("trips.id", ondelete="CASCADE"), nullable=False, index=True)
    event_id = Column(String(36), ForeignKey("travel_events.id", ondelete="CASCADE"), nullable=False)
    status = Column(String(50), default="OPEN", nullable=False) # OPEN, RECOVERING, RESOLVED
    impact_summary = Column(Text, nullable=False)
    severity = Column(String(50), default="MEDIUM", nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    resolved_at = Column(DateTime, nullable=True)

    trip = relationship("Trip", back_populates="disruption_cases")
    event = relationship("TravelEvent", back_populates="disruption_case")
    affected_items = relationship("AffectedItem", back_populates="disruption_case", cascade="all, delete-orphan")
    recovery_plans = relationship("RecoveryPlan", back_populates="disruption_case", cascade="all, delete-orphan")


class AffectedItem(Base):
    __tablename__ = "affected_items"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    disruption_id = Column(String(36), ForeignKey("disruption_cases.id", ondelete="CASCADE"), nullable=False)
    itinerary_item_id = Column(String(36), nullable=False)
    impact_type = Column(String(50), nullable=False) # DIRECT_DELAY, MISSED_TRANSFER, HOTEL_LATE_CHECKIN, ACTIVITY_CONFLICT
    impact_score = Column(Float, default=1.0) # 0.0 to 1.0

    disruption_case = relationship("DisruptionCase", back_populates="affected_items")


class RecoveryPlan(Base):
    __tablename__ = "recovery_plans"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    disruption_id = Column(String(36), ForeignKey("disruption_cases.id", ondelete="CASCADE"), nullable=False)
    summary = Column(Text, nullable=False)
    estimated_cost_change = Column(Float, default=0.0, nullable=False)
    goal_score = Column(Float, default=0.9, nullable=False)
    status = Column(String(50), default="PENDING_APPROVAL", nullable=False) # PENDING_APPROVAL, APPROVED, REJECTED, APPLIED
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    disruption_case = relationship("DisruptionCase", back_populates="recovery_plans")
    actions = relationship("RecoveryAction", back_populates="recovery_plan", cascade="all, delete-orphan")


class RecoveryAction(Base):
    __tablename__ = "recovery_actions"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    recovery_plan_id = Column(String(36), ForeignKey("recovery_plans.id", ondelete="CASCADE"), nullable=False)
    action_type = Column(String(50), nullable=False) # SHIFT_TIME, RESCHEDULE_TRANSFER, CANCEL_ITEM, REPLACE_ITEM, ADJUST_HOTEL
    target_item_id = Column(String(36), nullable=False)
    old_value = Column(JSON, default=dict)
    new_value = Column(JSON, default=dict)
    reason = Column(Text, nullable=False)
    risk_level = Column(String(50), default="MEDIUM", nullable=False) # LOW, MEDIUM, HIGH
    requires_confirmation = Column(Boolean, default=True, nullable=False)
    status = Column(String(50), default="PENDING", nullable=False) # PENDING, EXECUTED, SKIPPED

    recovery_plan = relationship("RecoveryPlan", back_populates="actions")


class AgentRun(Base):
    __tablename__ = "agent_runs"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    trip_id = Column(String(36), ForeignKey("trips.id", ondelete="CASCADE"), nullable=True, index=True)
    agent_name = Column(String(100), nullable=False)
    run_id = Column(String(100), nullable=False)
    input_summary = Column(JSON, default=dict)
    output_summary = Column(JSON, default=dict)
    status = Column(String(50), default="SUCCESS", nullable=False)
    latency_ms = Column(Integer, default=0, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    trip = relationship("Trip", back_populates="agent_runs")


class Notification(Base):
    __tablename__ = "notifications"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    trip_id = Column(String(36), nullable=True)
    type = Column(String(50), default="INFO", nullable=False) # INFO, WARNING, DISRUPTIVE, RECOVERY_PROPOSED, RECOVERY_APPLIED
    title = Column(String(255), nullable=False)
    message = Column(Text, nullable=False)
    is_read = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    user = relationship("User", back_populates="notifications")


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    trip_id = Column(String(36), nullable=True)
    action = Column(String(100), nullable=False)
    resource_type = Column(String(100), nullable=False)
    resource_id = Column(String(36), nullable=True)
    log_metadata = Column(JSON, default=dict)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    user = relationship("User", back_populates="audit_logs")

