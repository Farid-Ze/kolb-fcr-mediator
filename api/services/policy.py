import numpy as np
from typing import Dict, Tuple, List, Any

ACTIONS = ["CE","RO","AC","AE"]

def select_axis(scores2d: Dict[str,float]) -> str:
    g = scores2d.get("Grasping", 0.0)
    t = scores2d.get("Transforming", 0.0)
    return "Grasping" if abs(g) >= abs(t) else "Transforming"

def safe_constraints(history: List[str]) -> List[str]:
    """
    ACADEMIC RATIONALE (Forced Cycle Rotation; Yamazaki, 2005):
    - Prevent lock-in: no 3× consecutive same quadrant (Evidence_Base.md §4).
    - Conservative: block after 2× repetition (fail-safe before 3rd).
    
    USAGE:
    - history: chronological list of past actions (most recent = history[-1]).
    - Returns: candidate actions (excluding banned quadrant if applicable).
    """
    if not isinstance(history, list):
        history = []  # Defensive: if context malformed, treat as empty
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

def recommend_action(scores4d: Dict[str,float], scores2d: Dict[str,float], context: Dict[str, Any]) -> Tuple[str,float,List[str]]:
    """
    ACADEMIC RATIONALE (LinTS + Safe Constraints):
    - Axis selection: max(|Grasping|, |Transforming|) per Kolb bipolar theory.
    - LinTS: Thompson Sampling from posterior (State_Machine_Diagram.md).
    - ω Gating: ω < 0.60 → fallback force-cycle (Evidence_Base.md §4).
    
    INPUTS:
    - context: expects {"history": List[str], "omega_avg": float} minimally.
    
    OUTPUTS:
    - (action, confidence, rationale)
    """
    axis = select_axis(scores2d)
    
    # ω GATING (McDonald, 1999; Evidence_Base.md §4)
    omega_avg = context.get("omega_avg", 1.0)  # Default 1.0 if not provided
    if omega_avg < 0.60:
        # FALLBACK: Force-cycle deterministik (AC→CE→RO→AE)
        history_list = context.get("history", [])
        if not isinstance(history_list, list):
            history_list = []
        last_action = history_list[-1] if history_list else None
        force_cycle = ["AC","CE","RO","AE"]
        if last_action in force_cycle:
            idx = force_cycle.index(last_action)
            action = force_cycle[(idx + 1) % 4]
        else:
            action = "AC"  # Start cycle
        rationale = [
            f"ω < 0.60 threshold → Force-cycle fallback (Evidence_Base.md §4)",
            f"Axis (ignored in fallback): {axis}",
            f"Next in cycle: {action}"
        ]
        return action, 1.0, rationale  # Confidence 1.0 for deterministic
    
    # NORMAL PATH: LinTS with safe constraints
    candidates = ["AC","CE"] if axis=="Grasping" else ["AE","RO"]
    history_list = context.get("history", [])
    if not isinstance(history_list, list):
        history_list = []
    candidates = [a for a in candidates if a in safe_constraints(history_list)]
    
    ctx_mag = abs(scores2d["Grasping"] if axis=="Grasping" else scores2d["Transforming"]) + 1e-3
    scored = [(a, score_action_linTS(ctx_mag, a)) for a in (candidates or ACTIONS)]
    action = max(scored, key=lambda x: x[1])[0]
    confidence = float(min(0.95, 0.5 + 0.5*np.tanh(ctx_mag)))
    rationale = [
        f"Axis targeted: {axis}",
        f"Imbalance magnitude: {ctx_mag:.3f}",
        f"Candidate set: {candidates or ACTIONS}",
        f"ω avg: {omega_avg:.2f} (≥ 0.60 threshold passed)"
    ]
    return action, confidence, rationale
