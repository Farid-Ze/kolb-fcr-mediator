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
    items = []  # TODO: isi dari DB; placeholder kosong
    return Instrument(id="v2.0", version="2.0", items=items, shuffle_seed=2025)
