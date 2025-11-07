from fastapi import FastAPI
from routers import auth, instrument, scoring, policy, resistance, mediator_training

app = FastAPI(title="Kolb-FCR Mediator API", version="0.1")

app.include_router(auth.router, prefix="/auth", tags=["auth"])
app.include_router(instrument.router, prefix="/instrument", tags=["instrument"])
app.include_router(scoring.router, prefix="/scoring", tags=["scoring"])
app.include_router(policy.router, prefix="/policy", tags=["policy"])
app.include_router(resistance.router, prefix="/resistance", tags=["resistance"])
app.include_router(mediator_training.router, prefix="/mediator/training", tags=["mediator-training"])

@app.get("/health")
def health():
    return {"status": "ok"}
