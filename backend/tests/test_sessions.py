"""End-to-end proof of the session slice: create, reject, resume."""

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from db.connection import engine
from main import app
from models.entities import AnonymousSession, Consent

PAYLOAD = {
    "terms_version": "2026-01-01",
    "privacy_version": "2026-01-01",
    "age_confirmed": True,
}


async def clear_tables() -> None:
    """Child rows first, then parent rows — the foreign key demands that order."""
    async with engine.begin() as connection:
        await connection.execute(delete(AnonymousSession))
        await connection.execute(delete(Consent))


@pytest.fixture(autouse=True)
async def clean_database() -> None:
    """Fresh tables AND fresh connections: pytest uses a new event loop per test."""
    await engine.dispose()
    await clear_tables()
    yield
    await clear_tables()
    await engine.dispose()


@pytest.fixture
async def client() -> AsyncClient:
    """Talk to the real app in-process; no second server needed."""
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        yield ac


async def test_create_writes_both_rows_and_sets_cookie(client: AsyncClient) -> None:
    response = await client.post("/v1/sessions", json=PAYLOAD)
    assert response.status_code == 201

    body = response.json()
    assert "token" not in body
    assert "chatter_session" in response.cookies

    async with AsyncSession(engine) as db:
        consent = (await db.execute(select(Consent))).scalar_one()
        session = (await db.execute(select(AnonymousSession))).scalar_one()

    assert consent.terms_version == PAYLOAD["terms_version"]
    assert consent.privacy_version == PAYLOAD["privacy_version"]
    assert consent.age_confirmed is True
    assert session.consent_id == consent.id
    assert session.display_name == body["display_name"]
    assert session.token_hash != response.cookies["chatter_session"]


async def test_age_must_be_confirmed(client: AsyncClient) -> None:
    response = await client.post("/v1/sessions", json={**PAYLOAD, "age_confirmed": False})
    assert response.status_code == 422

    async with AsyncSession(engine) as db:
        count = (await db.execute(select(func.count()).select_from(Consent))).scalar_one()
    assert count == 0


async def test_resume_with_cookie_and_reject_without(client: AsyncClient) -> None:
    missing = await client.get("/v1/sessions/me")
    assert missing.status_code == 401
    assert missing.json()["error"]["code"] == "HTTP_ERROR"

    created = await client.post("/v1/sessions", json=PAYLOAD)
    resumed = await client.get("/v1/sessions/me")

    assert resumed.status_code == 200
    assert resumed.json()["session_id"] == created.json()["session_id"]
    assert resumed.headers["cache-control"] == "no-store"


async def test_stale_legal_versions_are_rejected(client: AsyncClient) -> None:
    response = await client.post("/v1/sessions", json={**PAYLOAD, "terms_version": "1999-01-01"})
    assert response.status_code == 409
    assert response.json()["error"]["code"] == "HTTP_ERROR"

    async with AsyncSession(engine) as db:
        count = (await db.execute(select(func.count()).select_from(Consent))).scalar_one()
    assert count == 0


async def test_extra_field_is_rejected(client: AsyncClient) -> None:
    response = await client.post("/v1/sessions", json={**PAYLOAD, "terms_verison": "typo"})
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"


async def test_overlong_version_is_a_validation_error(client: AsyncClient) -> None:
    response = await client.post("/v1/sessions", json={**PAYLOAD, "terms_version": "x" * 33})
    assert response.status_code == 422


async def test_random_cookie_is_rejected(client: AsyncClient) -> None:
    client.cookies.set("chatter_session", "not-a-real-token")
    response = await client.get("/v1/sessions/me")
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "HTTP_ERROR"
