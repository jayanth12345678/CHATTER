"""One JSON error contract for every failure path."""

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import OperationalError
from starlette.exceptions import HTTPException as StarletteHTTPException


async def http_error(request: Request, exc: Exception) -> JSONResponse:
    """Normalise 401/404/etc. into the same shape as every other error."""
    assert isinstance(exc, StarletteHTTPException)
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": {
                "code": "HTTP_ERROR",
                "message": str(exc.detail),
                "status": exc.status_code,
            }
        },
    )


async def validation_error(request: Request, exc: Exception) -> JSONResponse:
    """Report which fields failed without leaking internal validator objects."""
    assert isinstance(exc, RequestValidationError)
    fields = [
        {"field": ".".join(str(part) for part in item["loc"]), "message": item["msg"]}
        for item in exc.errors()
    ]
    return JSONResponse(
        status_code=422,
        content={"error": {"code": "VALIDATION_ERROR", "message": "Invalid request", "fields": fields}},
    )


async def database_error(request: Request, exc: Exception) -> JSONResponse:
    """The database being down is a retryable infrastructure problem, not a client bug."""
    return JSONResponse(
        status_code=503,
        content={"error": {"code": "DATABASE_UNAVAILABLE", "message": "Database unavailable"}},
    )


async def unhandled_error(request: Request, exc: Exception) -> JSONResponse:
    """Never return a traceback to a browser, but still return a valid JSON answer."""
    return JSONResponse(
        status_code=500,
        content={"error": {"code": "INTERNAL", "message": "Internal server error"}},
    )


def install_error_handlers(app: FastAPI) -> None:
    """Register once in main.py so every route inherits the same behaviour."""
    app.add_exception_handler(StarletteHTTPException, http_error)
    app.add_exception_handler(RequestValidationError, validation_error)
    app.add_exception_handler(OperationalError, database_error)
    app.add_exception_handler(Exception, unhandled_error)
