from fastapi import FastAPI, Request, HTTPException
from fastapi.exceptions import RequestValidationError
from starlette.responses import JSONResponse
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


def _problem_response(request: Request, status: int, title: str, detail: str | dict, type_url: str = "about:blank"):
    """
    RFC 7807 Problem Details response helper.
    detail may be a string or a dict (for validation errors we also add an `errors` member).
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
        detail=exc.errors(),
        type_url="https://datatracker.ietf.org/doc/html/rfc4918",
    )
