import numpy as np
from typing import List, Dict, Tuple
from dataclasses import dataclass

REVERSED = {"V3","V6","V7","V8","V9","V10","V13","V14","V15","V16","V22","V24"}
BLUEPRINT = {
    "AC": ["V2","V6","V7"],
    "CE": ["V5","V9","V10","V11","V14","V21","V24"],
    "RO": ["V3","V8","V15","V16","V17","V22"],
    "AE": ["V1","V4a","V4b","V12","V13","V18","V20","V23","V25","V26","V27"],
}
ALL = sum(BLUEPRINT.values(), [])

@dataclass
class FactorModel:
    loadings: Dict[str, np.ndarray]
    uniq: Dict[str, float]

def reverse_score(v: int) -> int:
    return 8 - v

def zscore(x: np.ndarray) -> np.ndarray:
    m = np.nanmean(x); s = np.nanstd(x, ddof=1)
    return (x - m) / (s if s>0 else 1.0)

def build_item_vector(answers: List[dict]) -> Dict[str, float]:
    d = {a['code']: a['value'] for a in answers}
    vec = {}
    for code in ALL:
        v = d.get(code, np.nan)
        if code in REVERSED and not np.isnan(v):
            v = reverse_score(v)
        vec[code]=v
    return vec

def regression_factor_scores(Z: np.ndarray, L: np.ndarray, uniq: np.ndarray) -> np.ndarray:
    Psi_inv = np.diag(1.0/uniq)
    LtPsiInv = L.T @ Psi_inv
    M = np.linalg.pinv(LtPsiInv @ L) @ LtPsiInv
    Fhat = (M @ Z.T).T
    return Fhat

def approximate_model_from_blueprint() -> Tuple[np.ndarray, np.ndarray, list, list]:
    """
    ACADEMIC RATIONALE (McDonald, 1999; Kolb & Kolb, 2005):
    - Real ω requires CFA-derived loadings (λ) and error variances (ψ).
    - This approximation uses blueprint-based target loadings (0.70) as placeholder
      pending EFA/CFA with pilot data (N ≥ 200–300, per Power_and_Sampling.md).
    - Empirical validation: Kolb LSI v3.0 reports factor loadings 0.50–0.85
      (Kolb & Kolb, 2005); 0.70 is conservative midpoint.
    - Uniqueness (error variance) approximated as 1 - λ²_max per item
      (Brown, 2015, *CFA for Applied Research*, p. 112).
    
    USAGE CONSTRAINT:
    - ω estimates from this function are INDICATIVE only until replaced by
      pilot-data-derived L and Ψ matrices (see Measurement_Model_Spec.md §4).
    - For deployment: Run EFA/CFA → extract L, Ψ → replace this function.
    """
    items = ALL
    factors = ["AC","CE","RO","AE"]
    L = np.zeros((len(items), len(factors)))
    for j,f in enumerate(factors):
        for i,code in enumerate(items):
            if code in BLUEPRINT[f]:
                L[i,j] = 0.70  # Conservative midpoint from Kolb & Kolb (2005): λ ∈ [0.50, 0.85]
    uniq = 1 - (L**2).max(axis=1)  # Brown (2015): uniqueness ≈ 1 - communality
    uniq = np.clip(uniq, 0.20, 0.70)  # Bound within plausible CFA range
    return L, uniq, items, factors

def compute_factor_scores_advanced(answers: List[dict]) -> Dict:
    vec = build_item_vector(answers)
    X = np.array([vec[k] for k in ALL], dtype=float)
    subj_mean = np.nanmean(X)
    X[np.isnan(X)] = subj_mean
    Z = zscore(X).reshape(1,-1)

    L, uniq, items, factors = approximate_model_from_blueprint()
    Fhat = regression_factor_scores(Z, L, uniq)

    scores4d = {factors[j]: float(Fhat[0,j]) for j in range(len(factors))}
    ac, ce, ro, ae = scores4d["AC"], scores4d["CE"], scores4d["RO"], scores4d["AE"]
    scores2d = {"Grasping": float(ac - ce), "Transforming": float(ae - ro)}

    omega = {}
    for j,f in enumerate(factors):
        lam = L[[i for i,k in enumerate(items) if k in BLUEPRINT[f]], j]
        omega[f] = float((lam.sum())**2 / ((lam.sum())**2 + uniq.mean()*len(lam)))

    return {"scores4d": scores4d, "scores2d": scores2d, "omega": omega}
