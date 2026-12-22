from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models.models import AgentRun
from app.schemas.schemas import ApiResponse, AgentRunOut

router = APIRouter(prefix="/agent-runs", tags=["Observability"])

@router.get("", response_model=ApiResponse[List[AgentRunOut]])
def list_agent_runs(db: Session = Depends(get_db)):
    runs = db.query(AgentRun).order_by(AgentRun.created_at.desc()).limit(100).all()
    return ApiResponse(data=[AgentRunOut.model_validate(r) for r in runs])
