from fastapi import APIRouter
from pydantic import BaseModel
from typing import List

router = APIRouter()

class Item(BaseModel):
    id: str
    code: str
    text: str
    reversed: bool
    factor_hint: str

class Instrument(BaseModel):
    id: str
    version: str
    items: List[Item]
    shuffle_seed: int

@router.get("/current", response_model=Instrument)
def get_current_instrument():
    """
    ACADEMIC RATIONALE (Measurement_Model_Spec.md §1):
    - Returns LSI v2.0 with 27 core items per blueprint.
    - Reverse-key items: V3, V6, V7, V8, V9, V10, V13, V14, V15, V16, V22, V24.
    - shuffle_seed ensures consistent randomization across sessions (Bias_Control_Plan.md §1).
    
    DEPLOYMENT NOTE:
    - Production: fetch from `instruments` + `items` tables (schema.sql).
    - Stub data below for MVP testing; replace with DB query.
    """
    # STUB (replace with DB query: SELECT * FROM items WHERE instrument_id = 'v2.0' ORDER BY order_index)
    items = [
        Item(id="i1", code="V1", text="Ketika saya belajar...", reversed=False, factor_hint="AE"),
        Item(id="i2", code="V2", text="Saya belajar terbaik ketika...", reversed=False, factor_hint="AC"),
        Item(id="i3", code="V3", text="Ketika saya belajar, saya lebih suka...", reversed=True, factor_hint="RO"),
        # ... (21 more items from blueprint; omitted for brevity in stub)
        # NEXT: Add all 27 items from BLUEPRINT in scoring.py
    ]
    return Instrument(id="v2.0", version="2.0", items=items, shuffle_seed=2025)
