from fastapi import APIRouter
from typing import Dict, List, Any
from pydantic import BaseModel
from services.policy import recommend_action

router = APIRouter()

class PolicyRequest(BaseModel):
    student_id: str
    scores4d: Dict[str, float]
    scores2d: Dict[str, float]
    context: Dict[str, Any] | None = None  # Support history: List[str] + omega_avg: float

@router.post("/recommend")
def policy_recommend(req: PolicyRequest):
    action, confidence, rationale = recommend_action(req.scores4d, req.scores2d, req.context or {})
    return {"action": action, "confidence": confidence, "rationale": rationale}
