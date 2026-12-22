from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime

from app.database import get_db
from app.models.models import RecoveryPlan, DisruptionCase, Trip, Itinerary, ItineraryItem, Notification, AuditLog, User
from app.schemas.schemas import ApiResponse, RecoveryPlanOut, TripOut
from app.security import get_current_user
from app.api.trips import build_trip_out

router = APIRouter(prefix="/recovery-plans", tags=["Recovery"])

@router.post("/{plan_id}/approve", response_model=ApiResponse[TripOut])
def approve_recovery_plan(
    plan_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    plan = db.query(RecoveryPlan).filter(RecoveryPlan.id == plan_id).first()
    if not plan:
        raise HTTPException(status_code=404, detail="Recovery plan not found")

    disruption = db.query(DisruptionCase).filter(DisruptionCase.id == plan.disruption_id).first()
    if not disruption:
        raise HTTPException(status_code=404, detail="Disruption case not found")

    trip = db.query(Trip).filter(Trip.id == disruption.trip_id, Trip.user_id == current_user.id).first()
    if not trip:
        raise HTTPException(status_code=404, detail="Trip not found")

    # 1. Update Recovery Plan Status
    plan.status = "APPROVED"
    disruption.status = "RESOLVED"
    disruption.resolved_at = datetime.utcnow()
    trip.status = "RECOVERED"

    # 2. Get current active itinerary V1
    v1_itin = next((i for i in trip.itineraries if i.status == "ACTIVE"), None)
    if not v1_itin:
        v1_itin = sorted(trip.itineraries, key=lambda x: x.version, reverse=True)[0]

    v1_itin.status = "SUPERSEDED"

    # 3. Create Itinerary Version 2
    new_version = v1_itin.version + 1
    new_total_cost = v1_itin.total_estimated_cost + plan.estimated_cost_change

    v2_itin = Itinerary(
        trip_id=trip.id,
        version=new_version,
        status="ACTIVE",
        total_estimated_cost=new_total_cost,
        generated_by="Autonomous Disruption Recovery Engine"
    )
    db.add(v2_itin)
    db.commit()
    db.refresh(v2_itin)

    # Map actions by target item ID
    actions_by_target = {action.target_item_id: action for action in plan.actions}

    # Clone items into V2 and apply recovery actions
    for item in v1_itin.items:
        new_title = item.title
        new_start = item.start_time
        new_end = item.end_time
        new_status = item.status
        new_desc = item.description

        if item.id in actions_by_target:
            act = actions_by_target[item.id]
            act.status = "EXECUTED"

            if act.action_type == "SHIFT_TIME":
                new_status = "CONFIRMED"
                new_title = f"{item.title} (Flight Delayed +5h)"
                new_start = f"{item.start_time[:11]}13:00:00"
                new_end = f"{item.end_time[:11]}15:45:00"

            elif act.action_type == "RESCHEDULE_TRANSFER":
                new_status = "CONFIRMED"
                new_title = f"{item.title} (Rescheduled Cab)"
                new_start = f"{item.start_time[:11]}16:15:00"
                new_end = f"{item.end_time[:11]}17:15:00"

            elif act.action_type == "ADJUST_HOTEL":
                new_status = "CONFIRMED"
                new_desc = f"{item.description or ''} [Late check-in note confirmed with front desk]"
                new_start = f"{item.start_time[:11]}17:30:00"

            elif act.action_type == "REPLACE_ITEM":
                new_status = "SCHEDULED"
                new_title = f"{item.title} (Rescheduled Day 2 Morning)"
                new_start = "Day 2 Morning (09:30 AM)"

        v2_item = ItineraryItem(
            itinerary_id=v2_itin.id,
            item_type=item.item_type,
            title=new_title,
            description=new_desc,
            start_time=new_start,
            end_time=new_end,
            location=item.location,
            latitude=item.latitude,
            longitude=item.longitude,
            estimated_cost=item.estimated_cost,
            provider=item.provider,
            external_reference=item.external_reference,
            status=new_status,
            sequence_order=item.sequence_order
        )
        db.add(v2_item)

    # 4. Create Notification & Audit Log
    notif = Notification(
        user_id=current_user.id,
        trip_id=trip.id,
        type="RECOVERY_APPLIED",
        title="✅ Recovery Plan Applied Successfully",
        message=f"Itinerary upgraded to Version {new_version}. Airport cab rescheduled, late hotel check-in logged, and activity moved to Day 2 morning."
    )
    db.add(notif)

    audit = AuditLog(
        user_id=current_user.id,
        trip_id=trip.id,
        action="APPROVE_RECOVERY_PLAN",
        resource_type="RECOVERY_PLAN",
        resource_id=plan.id,
        log_metadata={"new_itinerary_version": new_version, "cost_change": plan.estimated_cost_change}
    )

    db.add(audit)

    db.commit()
    db.refresh(trip)

    return ApiResponse(data=build_trip_out(trip))
