"""Contract test for GET /redis-check — no live Redis required.

We inject a fake at the route boundary. The real connection is proven by
scripts/redis_smoke.py and by the live server check, not by pytest.
"""

import pytest
from httpx import ASGITransport, AsyncClient

from main import app


@pytest.fixture
async def client() -> AsyncClient:
    """Talk to the real app in-process."""
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        yield ac


async def test_redis_check_returns_pong(client: AsyncClient, monkeypatch: pytest.MonkeyPatch) -> None:
    """The route should simply report what the health helper tells it."""

    async def fake_check_redis() -> str:
        return "PONG"

    monkeypatch.setattr("api.routes.health.check_redis", fake_check_redis)

    response = await client.get("/redis-check")

    assert response.status_code == 200
    assert response.json() == {"redis": "PONG"}
