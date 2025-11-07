import numpy as np
from typing import Dict, Tuple, List

ACTIONS = ["CE","RO","AC","AE"]

def select_axis(scores2d: Dict[str,float]) -> str:
    g = scores2d.get("Grasping", 0.0)
    t = scores2d.get("Transforming", 0.0)
    return "Grasping" if abs(g) >= abs(t) else "Transforming"

def safe_constraints(history: List[str]) -> List[str]:
    if len(history) >= 2 and history[-1]==history[-2]:
        banned = {history[-1]}
    else:
        banned = set()
    return [a for a in ACTIONS if a not in banned]

STATE = {"theta": {a: np.zeros(1) for a in ACTIONS}, "sigma": {a: 1.0 for a in ACTIONS}}

def score_action_linTS(ctx: float, a: str) -> float:
    mu = STATE["theta"][a][0]
    sigma = STATE["sigma"][a]
    sample = np.random.normal(mu, sigma)
    return sample * ctx

def recommend_action(scores4d: Dict[str,float], scores2d: Dict[str,float], context: Dict[str,float]) -> Tuple[str,float,List[str]]:
    axis = select_axis(scores2d)
    candidates = ["AC","CE"] if axis=="Grasping" else ["AE","RO"]
    candidates = [a for a in candidates if a in safe_constraints(context.get("history", []))]
    ctx_mag = abs(scores2d["Grasping"] if axis=="Grasping" else scores2d["Transforming"]) + 1e-3
    scored = [(a, score_action_linTS(ctx_mag, a)) for a in (candidates or ACTIONS)]
    action = max(scored, key=lambda x: x[1])[0]
    confidence = float(min(0.95, 0.5 + 0.5*np.tanh(ctx_mag)))
    rationale = [
        f"Axis targeted: {axis}",
        f"Imbalance magnitude: {ctx_mag:.3f}",
        f"Candidate set: {candidates or ACTIONS}"
    ]
    return action, confidence, rationale
