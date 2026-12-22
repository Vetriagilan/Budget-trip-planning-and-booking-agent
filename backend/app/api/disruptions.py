from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime

from app.database import get_db
from app.models.models import Trip, TravelEvent, DisruptionCase, AffectedItem, RecoveryPlan, RecoveryAction, Notification, User
from app.schemas.schemas import ApiResponse, SimulateDisruptionRequest, DisruptionCaseOut, TravelEventOut, RecoveryPlanOut, RecoveryActionOut
from app.security import get_current_user
from app.agents.orchestrator import TravelAgentOrchestrator

router = APIRouter(prefix="/trips", tags=["Disruptions"])

@router.post("/{trip_id}/simulate-disruption", response_model=ApiResponse[DisruptionCaseOut])
def simulate_disruption(
    trip_id: str,
    req: SimulateDisruptionRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    trip = db.query(Trip).filter(Trip.id == trip_id, Trip.user_id == current_user.id).first()
    if not trip:
        raise HTTPException(status_code=404, detail="Trip not found")

    # Find active itinerary items
    active_itin = next((i for i in trip.itineraries if i.status == "ACTIVE"), None)
    if not active_itin:
        raise HTTPException(status_code=400, detail="Trip has no active itinerary")

    items_data = [
        {
            "id": item.id,
            "item_type": item.item_type,
            "title": item.title,
            "start_time": item.start_time,
            "end_time": item.end_time,
            "estimated_cost": item.estimated_cost
        } for item in active_itin.items
    ]
    deps_data = [
        {
            "source_item_id": dep.source_item_id,
            "dependent_item_id": dep.dependent_item_id,
            "dependency_type": dep.dependency_type,
            "severity_if_broken": dep.severity_if_broken
        } for dep in trip.dependencies
    ]

    # 1. Create Travel Event
    event = TravelEvent(
        trip_id=trip.id,
        event_type=req.event_type,
        severity="CRITICAL" if (req.delay_hours or 0) >= 4 else "MEDIUM",
        title=req.title or f"{req.event_type.replace('_', ' ').title()} Detected",
        description=req.description or f"Travel event delay of {req.delay_hours} hours reported.",
        source="SIMULATION",
        raw_data={"delay_hours": req.delay_hours, "affected_item_id": req.affected_item_id},
        processed=True
    )
    db.add(event)
    db.commit()
    db.refresh(event)

    # 2. Mark Trip as DISRUPTED
    trip.status = "DISRUPTED"

    # 3. Run Agent Disruption Recovery Pipeline
    orchestrator = TravelAgentOrchestrator(db)
    res = orchestrator.execute_disruption_recovery(
        trip.id,
        {"id": event.id, "event_type": req.event_type, "delay_hours": req.delay_hours or 5},
        items_data,
        deps_data
    )

    analysis = res["analysis"]
    recovery_data = res["recovery_plan"]

    # 4. Create Disruption Case
    disruption = DisruptionCase(
        trip_id=trip.id,
        event_id=event.id,
        status="OPEN",
        impact_summary=analysis["impact_summary"],
        severity=analysis["severity"]
    )
    db.add(disruption)
    db.commit()
    db.refresh(disruption)

    # 5. Create Affected Items
    for aff in analysis.get("affected_items", []):
        aff_obj = AffectedItem(
            disruption_id=disruption.id,
            itinerary_item_id=aff["itinerary_item_id"],
            impact_type=aff["impact_type"],
            impact_score=aff["impact_score"]
        )
        db.add(aff_obj)

    # 6. Create Candidate Recovery Plan
    rec_plan = RecoveryPlan(
        disruption_id=disruption.id,
        summary=recovery_data["summary"],
        estimated_cost_change=recovery_data["estimated_cost_change"],
        goal_score=recovery_data["goal_score"],
        status="PENDING_APPROVAL"
    )
    db.add(rec_plan)
    db.commit()
    db.refresh(rec_plan)

    # 7. Create Recovery Actions
    for act in recovery_data.get("actions", []):
        act_obj = RecoveryAction(
            recovery_plan_id=rec_plan.id,
            action_type=act["action_type"],
            target_item_id=act["target_item_id"],
            old_value=act["old_value"],
            new_value=act["new_value"],
            reason=act["reason"],
            risk_level=act["risk_level"],
            requires_confirmation=act["requires_confirmation"],
            status="PENDING"
        )
        db.add(act_obj)

    # 8. Create In-App Notification
    notif = Notification(
        user_id=current_user.id,
        trip_id=trip.id,
        type="DISRUPTIVE",
        title=f"⚠️ Travel Disruption: {event.title}",
        message=f"{analysis['impact_summary']} Autonomous recovery plan proposed."
    )
    db.add(notif)
    db.commit()
    db.refresh(disruption)

    actions_out = [RecoveryActionOut.model_validate(a) for a in rec_plan.actions]
    rec_plan_out = RecoveryPlanOut(
        id=rec_plan.id,
        disruption_id=rec_plan.disruption_id,
        summary=rec_plan.summary,
        estimated_cost_change=rec_plan.estimated_cost_change,
        goal_score=rec_plan.goal_score,
        status=rec_plan.status,
        created_at=rec_plan.created_at,
        actions=actions_out
    )

    return ApiResponse(data=DisruptionCaseOut(
        id=disruption.id,
        trip_id=disruption.trip_id,
        event_id=disruption.event_id,
        status=disruption.status,
        impact_summary=disruption.impact_summary,
        severity=disruption.severity,
        created_at=disruption.created_at,
        event=TravelEventOut.model_validate(event),
        recovery_plans=[rec_plan_out]
    ))
