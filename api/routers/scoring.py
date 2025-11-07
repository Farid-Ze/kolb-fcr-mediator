from fastapi import APIRouter
from pydantic import BaseModel
from typing import List, Dict
from services.scoring import compute_factor_scores_advanced

router = APIRouter()

class Answer(BaseModel):
    code: str
    value: int

class ScoreRequest(BaseModel):
    answers: List[Answer]

@router.post("/run")
def run_scoring(req: ScoreRequest):
    # Convert Pydantic models to dicts
    answers = [a.model_dump() for a in req.answers]
    result = compute_factor_scores_advanced(answers)
    return result
