from fastapi import APIRouter
from pydantic import BaseModel
from typing import Dict, List
import numpy as np

router = APIRouter()

class ResistRequest(BaseModel):
    scores4d: Dict[str, float]
    scores2d: Dict[str, float]
    history: List[str] = []

@router.post("/predict")
def predict_resistance(req: ResistRequest):
    g = abs(req.scores2d.get("Grasping",0.0))
    t = abs(req.scores2d.get("Transforming",0.0))
    base = 0.2 + 0.3*np.tanh(0.5*(g+t))
    rep_pen = 0.1 if len(req.history)>=2 and req.history[-1]==req.history[-2] else 0.0
    prob = float(min(0.95, base + rep_pen))
    top_features = ["Imbalance(Grasping)", "Imbalance(Transforming)", "Recent Repetition"]
    return {"prob": prob, "top_features": top_features}
