import os
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

router = APIRouter()

class LoginCallback(BaseModel):
    email: str
    name: str
    sub: str

@router.post("/google/callback")
def google_callback(payload: LoginCallback):
    # NOTE: Production: verify Google ID token; ini stub domain check.
    allowed = os.getenv("ALLOWED_EMAIL_DOMAIN", "")
    if allowed and not payload.email.endswith(f"@{allowed}"):
        raise HTTPException(status_code=403, detail="Email domain not allowed")
    # issue session/JWT (omitted)
    return {"ok": True, "email": payload.email}
