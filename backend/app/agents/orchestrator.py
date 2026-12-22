import time
import uuid
from typing import Dict, Any
from sqlalchemy.orm import Session

from app.models.models import AgentRun
from app.agents.goal_parser import parse_natural_goal
from app.agents.destination_agent import recommend_destinations
from app.agents.planner_agent import generate_itinerary_plan
from app.agents.optimizer_agent import optimize_and_score_itinerary
from app.agents.disruption_agent import analyze_disruption_impact
from app.agents.decision_agent import generate_recovery_plan

def log_agent_run(db: Session, trip_id: str, agent_name: str, input_summary: dict, output_summary: dict, latency_ms: int, status: str = "SUCCESS"):
    try:
        run = AgentRun(
            trip_id=trip_id,
            agent_name=agent_name,
            run_id=str(uuid.uuid4())[:8],
            input_summary=input_summary,
            output_summary=output_summary,
            status=status,
            latency_ms=latency_ms
        )
        db.add(run)
        db.commit()
    except Exception:
        db.rollback()

class TravelAgentOrchestrator:
    def __init__(self, db: Session):
        self.db = db

    def execute_goal_understanding(self, prompt: str) -> Dict[str, Any]:
        start = time.time()
        extracted = parse_natural_goal(prompt)
        latency = int((time.time() - start) * 1000)
        log_agent_run(
            self.db, None, "Goal Parser Agent",
            {"prompt": prompt},
            extracted,
            latency
        )
        return extracted

    def execute_destination_discovery(self, goal: Dict[str, Any]) -> list:
        start = time.time()
        recs = recommend_destinations(
            self.db,
            origin=goal.get("origin", "Chennai"),
            budget=goal.get("budget", 5000.0),
            traveler_count=goal.get("traveler_count", 1),
            duration=goal.get("duration", "1 day"),
            preferences=goal.get("preferences", []),
            trip_type=goal.get("trip_type", "DAY_TRIP"),
            target_destination=goal.get("destination"),
            budget_tier=goal.get("budget_tier"),
            origin_lat=goal.get("origin_lat"),
            origin_lon=goal.get("origin_lon")
        )
        latency = int((time.time() - start) * 1000)
        log_agent_run(
            self.db, None, "Destination Agent",
            {"origin": goal.get("origin"), "budget": goal.get("budget")},
            {"recommendations_count": len(recs), "top_match": recs[0]["destination"]["name"] if recs else None},
            latency
        )
        return recs

    def execute_itinerary_planning(self, trip_id: str, trip_data: Dict[str, Any]) -> Dict[str, Any]:
        start = time.time()
        plan = generate_itinerary_plan(
            origin=trip_data.get("origin", "Chennai"),
            destination=trip_data.get("destination", "Pondicherry"),
            start_date=trip_data.get("start_date", "2026-09-12"),
            end_date=trip_data.get("end_date", "2026-09-12"),
            traveler_count=trip_data.get("traveler_count", 1),
            budget=trip_data.get("budget", 3000.0),
            trip_type=trip_data.get("trip_type", "DAY_TRIP"),
            primary_goal=trip_data.get("primary_goal", "Peaceful day trip"),
            db=self.db,
            origin_lat=trip_data.get("origin_lat"),
            origin_lon=trip_data.get("origin_lon")
        )
        latency = int((time.time() - start) * 1000)
        log_agent_run(
            self.db, trip_id, "Planner Agent",
            {"destination": trip_data.get("destination"), "budget": trip_data.get("budget")},
            {"items_count": len(plan["items"]), "dependencies_count": len(plan["dependencies"])},
            latency
        )

        # Optimization step
        start_opt = time.time()
        score_res = optimize_and_score_itinerary(plan["items"], trip_data.get("budget", 3000.0))
        latency_opt = int((time.time() - start_opt) * 1000)
        log_agent_run(
            self.db, trip_id, "Optimization Agent",
            {"items_count": len(plan["items"])},
            score_res,
            latency_opt
        )

        plan["optimization"] = score_res
        return plan

    def execute_disruption_recovery(self, trip_id: str, event: Dict[str, Any], items: list, dependencies: list) -> Dict[str, Any]:
        # Disruption Analysis
        start_dis = time.time()
        analysis = analyze_disruption_impact(event, items, dependencies)
        latency_dis = int((time.time() - start_dis) * 1000)
        log_agent_run(
            self.db, trip_id, "Disruption Agent",
            {"event_type": event.get("event_type"), "delay_hours": event.get("delay_hours")},
            {"affected_count": len(analysis.get("affected_items", [])), "severity": analysis.get("severity")},
            latency_dis
        )

        # Recovery Decision
        start_dec = time.time()
        recovery = generate_recovery_plan(analysis, items, delay_hours=event.get("delay_hours", 5))
        latency_dec = int((time.time() - start_dec) * 1000)
        log_agent_run(
            self.db, trip_id, "Decision Agent",
            {"affected_count": len(analysis.get("affected_items", []))},
            {"actions_count": len(recovery.get("actions", [])), "goal_score": recovery.get("goal_score")},
            latency_dec
        )

        return {
            "analysis": analysis,
            "recovery_plan": recovery
        }
