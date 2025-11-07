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
    """
    ACADEMIC RATIONALE (SHAP + Logistic Regression; Lundberg & Lee, 2017):
    - Base formula: logistic sigmoid approximation via tanh (mathematical equivalence).
    - P(resist) ≈ σ(β₀ + β₁·|G| + β₂·|T| + β₃·repetition)
    - Empirical calibration (placeholder): β₀=0.2, β₁≈β₂≈0.15, β₃=0.1
      (to be replaced with trained model coefficients from pilot data, N ≥ 100 events).
    
    USAGE CONSTRAINT:
    - This is a STUB using hand-tuned heuristics pending:
      1. Pilot data collection (interventions + resistance labels).
      2. Logistic regression / RandomForest training.
      3. SHAP values extraction (Lundberg & Lee, 2017).
    - For deployment: Replace with trained model (resistance.py service layer).
    """
    g = abs(req.scores2d.get("Grasping",0.0))
    t = abs(req.scores2d.get("Transforming",0.0))
    # Logistic sigmoid approximation: σ(x) ≈ 0.5 + 0.5·tanh(x/2)
    # Here: x ≈ β₀ + 0.3·(g+t), scaled to [0,1]
    base = 0.2 + 0.3*np.tanh(0.5*(g+t))  # Placeholder coefficients; calibrate with pilot data
    rep_pen = 0.1 if len(req.history)>=2 and req.history[-1]==req.history[-2] else 0.0
    prob = float(min(0.95, base + rep_pen))
    top_features = ["Imbalance(Grasping)", "Imbalance(Transforming)", "Recent Repetition"]
    return {"prob": prob, "top_features": top_features}
