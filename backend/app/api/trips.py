from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional

from app.database import get_db
from app.models.models import Trip, TripPreference, Itinerary, ItineraryItem, Dependency, User
from app.schemas.schemas import (
    ApiResponse, TripCreate, TripOut, ItineraryOut, ItineraryItemOut,
    DependencyOut, BudgetCheckRequest, BudgetCheckResponse
)
from app.security import get_current_user
from app.agents.orchestrator import TravelAgentOrchestrator
from app.agents.planner_agent import check_budget_feasibility

router = APIRouter(prefix="/trips", tags=["Trips"])


@router.post("/check-budget", response_model=ApiResponse[BudgetCheckResponse])
def check_trip_budget(
    req: BudgetCheckRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    result = check_budget_feasibility(
        origin=req.origin,
        destination=req.destination,
        start_date=req.start_date,
        end_date=req.end_date,
        traveler_count=req.traveler_count,
        budget=req.budget,
        trip_type=req.trip_type,
        db=db,
        origin_lat=req.origin_lat,
        origin_lon=req.origin_lon,
    )
    return ApiResponse(data=BudgetCheckResponse(**result))

def build_trip_out(trip: Trip) -> TripOut:
    # Find active itinerary
    active_itin = next((i for i in trip.itineraries if i.status == "ACTIVE"), None)
    if not active_itin and trip.itineraries:
        active_itin = sorted(trip.itineraries, key=lambda x: x.version, reverse=True)[0]

    itin_out = None
    if active_itin:
        items_out = [ItineraryItemOut.model_validate(item) for item in active_itin.items]
        itin_out = ItineraryOut(
            id=active_itin.id,
            trip_id=active_itin.trip_id,
            version=active_itin.version,
            status=active_itin.status,
            total_estimated_cost=active_itin.total_estimated_cost,
            generated_by=active_itin.generated_by,
            created_at=active_itin.created_at,
            items=items_out
        )

    deps_out = [DependencyOut.model_validate(d) for d in trip.dependencies]

    return TripOut(
        id=trip.id,
        user_id=trip.user_id,
        title=trip.title,
        origin=trip.origin,
        destination=trip.destination,
        start_date=trip.start_date,
        end_date=trip.end_date,
        traveler_count=trip.traveler_count,
        budget=trip.budget,
        currency=trip.currency,
        trip_type=trip.trip_type,
        status=trip.status,
        primary_goal=trip.primary_goal,
        created_at=trip.created_at,
        active_itinerary=itin_out,
        dependencies=deps_out
    )

@router.post("", response_model=ApiResponse[TripOut])
def create_trip(
    trip_in: TripCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # 1. Create Trip Record
    trip = Trip(
        user_id=current_user.id,
        title=trip_in.title,
        origin=trip_in.origin,
        destination=trip_in.destination,
        start_date=trip_in.start_date,
        end_date=trip_in.end_date,
        traveler_count=trip_in.traveler_count,
        budget=trip_in.budget,
        currency=trip_in.currency,
        trip_type=trip_in.trip_type,
        status="PLANNED",
        primary_goal=trip_in.primary_goal
    )
    db.add(trip)
    db.commit()
    db.refresh(trip)

    # 2. Add Trip Preferences
    pref_in = trip_in.preferences or TripCreate.__fields__['preferences'].default
    if not pref_in:
        t_pref = TripPreference(trip_id=trip.id)
    else:
        t_pref = TripPreference(
            trip_id=trip.id,
            budget_weight=pref_in.budget_weight,
            comfort_weight=pref_in.comfort_weight,
            time_weight=pref_in.time_weight,
            experience_weight=pref_in.experience_weight,
            adventure_weight=pref_in.adventure_weight
        )
    db.add(t_pref)

    # 3. Trigger Agent Orchestrator to generate Itinerary V1
    orchestrator = TravelAgentOrchestrator(db)
    plan_res = orchestrator.execute_itinerary_planning(trip.id, trip_in.model_dump())

    # Save Itinerary V1
    itin = Itinerary(
        trip_id=trip.id,
        version=1,
        status="ACTIVE",
        total_estimated_cost=plan_res["total_estimated_cost"],
        generated_by="Autonomous Planner & Optimizer Agents"
    )
    db.add(itin)
    db.commit()
    db.refresh(itin)

    # Save Itinerary Items
    for item_data in plan_res["items"]:
        item = ItineraryItem(
            id=item_data["id"],
            itinerary_id=itin.id,
            item_type=item_data["item_type"],
            title=item_data["title"],
            description=item_data.get("description"),
            start_time=item_data["start_time"],
            end_time=item_data["end_time"],
            location=item_data["location"],
            latitude=item_data.get("latitude"),
            longitude=item_data.get("longitude"),
            estimated_cost=item_data["estimated_cost"],
            provider=item_data.get("provider"),
            external_reference=item_data.get("external_reference"),
            status=item_data.get("status", "SCHEDULED"),
            sequence_order=item_data["sequence_order"]
        )
        db.add(item)

    # Save Dependencies
    for dep_data in plan_res["dependencies"]:
        dep = Dependency(
            trip_id=trip.id,
            source_item_id=dep_data["source_item_id"],
            dependent_item_id=dep_data["dependent_item_id"],
            dependency_type=dep_data.get("dependency_type", "SCHEDULE_AFTER"),
            severity_if_broken=dep_data.get("severity_if_broken", "CRITICAL")
        )
        db.add(dep)

    db.commit()
    db.refresh(trip)

    return ApiResponse(data=build_trip_out(trip))

@router.get("", response_model=ApiResponse[List[TripOut]])
def list_user_trips(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    trips = db.query(Trip).filter(Trip.user_id == current_user.id).order_by(Trip.created_at.desc()).all()
    return ApiResponse(data=[build_trip_out(t) for t in trips])

@router.get("/{trip_id}", response_model=ApiResponse[TripOut])
def get_trip(
    trip_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    trip = db.query(Trip).filter(Trip.id == trip_id, Trip.user_id == current_user.id).first()
    if not trip:
        raise HTTPException(status_code=404, detail="Trip not found")
    return ApiResponse(data=build_trip_out(trip))

@router.delete("/{trip_id}", response_model=ApiResponse[dict])
def delete_trip(
    trip_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    trip = db.query(Trip).filter(Trip.id == trip_id, Trip.user_id == current_user.id).first()
    if not trip:
        raise HTTPException(status_code=404, detail="Trip not found")
    db.delete(trip)
    db.commit()
    return ApiResponse(data={"message": "Trip deleted successfully"})
