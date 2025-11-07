from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, HTTPException
from fastapi.exceptions import RequestValidationError
from starlette.responses import JSONResponse
from routers import auth, instrument, scoring, policy, resistance, mediator_training
from database import lifespan_context


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    ASGI lifespan manager: startup/shutdown hooks.
    
    ACADEMIC RATIONALE:
    - Async context manager pattern ensures resource cleanup even on error (PEP 492).
    - DB connection pool initialized on startup → reduced first-request latency.
    - Engine disposal on shutdown → prevents connection leaks (SQLAlchemy best practice).
    
    REFERENCE:
    - FastAPI Lifespan Events: https://fastapi.tiangolo.com/advanced/events/
    - PEP 492 (Coroutines with async/await): https://peps.python.org/pep-0492/
    """
    async with lifespan_context():
        yield


app = FastAPI(
    title="Kolb-FCR Mediator API",
    version="0.1",
    lifespan=lifespan,
)

app.include_router(auth.router, prefix="/auth", tags=["auth"])
app.include_router(instrument.router, prefix="/instrument", tags=["instrument"])
app.include_router(scoring.router, prefix="/scoring", tags=["scoring"])
app.include_router(policy.router, prefix="/policy", tags=["policy"])
app.include_router(resistance.router, prefix="/resistance", tags=["resistance"])
app.include_router(mediator_training.router, prefix="/mediator/training", tags=["mediator-training"])

@app.get("/health")
def health():
    return {"status": "ok"}


def _problem_response(request: Request, status: int, title: str, detail: str | dict | list, type_url: str = "about:blank"):
    """
    RFC 7807 Problem Details response helper.
    detail may be a string, dict, or list (for validation errors we also add an `errors` member).
    """
    content: dict = {
        "type": type_url,
        "title": title,
        "status": status,
        "detail": detail if isinstance(detail, str) else "See `errors` for details.",
        "instance": str(request.url),
    }
    if not isinstance(detail, str):
        content["errors"] = detail
    return JSONResponse(status_code=status, content=content, media_type="application/problem+json")


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    # Normalize FastAPI HTTPException to RFC 7807
    detail = exc.detail if isinstance(exc.detail, (str, dict)) else str(exc.detail)
    return _problem_response(request, exc.status_code, title="HTTPException", detail=detail)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    # 422 Unprocessable Entity with structured errors
    return _problem_response(
        request,
        422,
        title="Unprocessable Entity",
        detail=list(exc.errors()),  # Convert Sequence to list (compatible with dict type)
        type_url="https://datatracker.ietf.org/doc/html/rfc4918",
    )
