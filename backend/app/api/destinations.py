from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models.models import Destination, User
from app.schemas.schemas import (
    ApiResponse, DestinationOut, DestinationRecommendation,
    NaturalGoalRequest, ExtractedGoal, LocationResolveRequest, LocationResolveResponse
)
from app.security import get_current_user
from app.agents.orchestrator import TravelAgentOrchestrator
from app.integrations.google_maps_provider import get_active_maps_provider
from app.agents.destination_agent import get_city_coords

router = APIRouter(prefix="/destinations", tags=["Destinations"])


@router.post("/resolve-location", response_model=ApiResponse[LocationResolveResponse])
def resolve_location(req: LocationResolveRequest):
    provider = get_active_maps_provider()
    resolved = None
    if req.latitude is not None and req.longitude is not None:
        resolved = provider.reverse_geocode(req.latitude, req.longitude)
        if not resolved:
            resolved = {
                "name": "Current Location",
                "state": None,
                "country": None,
                "formatted_address": f"{req.latitude:.4f}, {req.longitude:.4f}",
                "latitude": req.latitude,
                "longitude": req.longitude,
                "provider": "gps_raw",
            }
    elif req.query:
        resolved = provider.geocode_place(req.query)
        if not resolved:
            lat, lon = get_city_coords(req.query, use_remote_geocode=False)
            resolved = {
                "name": req.query.strip().title(),
                "state": None,
                "country": "India",
                "formatted_address": req.query.strip().title(),
                "latitude": lat,
                "longitude": lon,
                "provider": "local_coords",
            }
    else:
        raise HTTPException(status_code=400, detail="Provide either query or latitude/longitude")

    return ApiResponse(data=LocationResolveResponse(**resolved))

@router.post("/parse-goal", response_model=ApiResponse[ExtractedGoal])
def parse_goal(req: NaturalGoalRequest, db: Session = Depends(get_db)):
    orchestrator = TravelAgentOrchestrator(db)
    extracted = orchestrator.execute_goal_understanding(req.prompt)
    return ApiResponse(data=ExtractedGoal(**extracted))

@router.post("/recommend", response_model=ApiResponse[List[DestinationRecommendation]])
def recommend(goal: ExtractedGoal, db: Session = Depends(get_db)):
    orchestrator = TravelAgentOrchestrator(db)
    recs = orchestrator.execute_destination_discovery(goal.model_dump())
    return ApiResponse(data=[DestinationRecommendation(**r) for r in recs])

@router.get("", response_model=ApiResponse[List[DestinationOut]])
def list_destinations(db: Session = Depends(get_db)):
    destinations = db.query(Destination).all()
    return ApiResponse(data=[DestinationOut.model_validate(d) for d in destinations])

@router.get("/{destination_id}", response_model=ApiResponse[DestinationOut])
def get_destination(destination_id: str, db: Session = Depends(get_db)):
    dest = db.query(Destination).filter(Destination.id == destination_id).first()
    if not dest:
        raise HTTPException(status_code=404, detail="Destination not found")
    return ApiResponse(data=DestinationOut.model_validate(dest))
