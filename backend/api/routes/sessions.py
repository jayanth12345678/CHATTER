"""Terms gate endpoints. HTTP concerns only."""

import os

from fastapi import APIRouter, HTTPException, Request, Response

from schemas.session import (
    EXPECTED_PRIVACY_VERSION,
    EXPECTED_TERMS_VERSION,
    SessionRequest,
    SessionResponse,
)
from services.session_service import create_session, get_session_by_token

router = APIRouter(prefix="/v1/sessions", tags=["sessions"])
COOKIE_NAME = "chatter_session"
COOKIE_SECURE = os.getenv("ENVIRONMENT") == "production"


@router.post("", status_code=201, response_model=SessionResponse)
async def create_session_route(payload: SessionRequest, response: Response) -> SessionResponse:
    """Validate, call the service, put the returned token in an HttpOnly cookie."""
    if (
        payload.terms_version != EXPECTED_TERMS_VERSION
        or payload.privacy_version != EXPECTED_PRIVACY_VERSION
    ):
        raise HTTPException(status_code=409, detail="Terms have changed, please reload")

    result, token = await create_session(payload)

    # Never let a proxy cache an identity response.
    response.headers["Cache-Control"] = "no-store"
    # No max_age: this is a session cookie — it dies when the browser closes.
    response.set_cookie(
        key=COOKIE_NAME,
        value=token,
        httponly=True,
        secure=COOKIE_SECURE,
        samesite="lax",
        path="/",
    )
    return result


@router.get("/me", response_model=SessionResponse)
async def read_me(request: Request, response: Response) -> SessionResponse:
    """Resume the anonymous identity using only the cookie the browser sends."""
    token = request.cookies.get(COOKIE_NAME)
    if token is None:
        raise HTTPException(status_code=401, detail="No session cookie")

    result = await get_session_by_token(token)
    if result is None:
        raise HTTPException(status_code=401, detail="Session not found or ended")

    response.headers["Cache-Control"] = "no-store"
    return result
