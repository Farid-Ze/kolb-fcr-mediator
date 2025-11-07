from fastapi import APIRouter
from pydantic import BaseModel
from typing import Dict

router = APIRouter()

class TrainReq(BaseModel):
    theme: str
    context: Dict[str,float] | None = None

@router.post("/trigger")
def trigger_training(req: TrainReq):
    content = f"""# Micro-Training: {req.theme}
- Tujuan: Mengurangi bias & meningkatkan presisi intervensi.
- Langkah 1 (1 menit): Review skor 2D → identifikasi ketidakseimbangan terbesar.
- Langkah 2 (2 menit): Pilih modul pada poros tersebut, hindari repetisi kuadran.
- Langkah 3 (2 menit): Catatan observasi objektif (tanpa label kepribadian).
Checklist:
[ ] Poros target dipilih berdasar data
[ ] Tidak mengulang kuadran >2x berturut
[ ] Catatan berbasis perilaku
"""
    return {"content_md": content}
