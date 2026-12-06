"""Redis connection and the small helpers the learning steps use.

Redis is a *transient* store here: presence, queue and later pub/sub may disappear on
restart. Postgres remains the only durable database. The client is async because a
blocking client would stall FastAPI's event loop (and therefore every socket).
"""

import redis.asyncio as redis

REDIS_URL = "redis://localhost:6379/0"

# from_url builds a connection pool lazily — no connection is opened at import time,
# just like the SQLAlchemy engine in db/connection.py.
client = redis.from_url(REDIS_URL, decode_responses=True)


async def check_redis() -> str:
    """Return PONG only when Redis really answers.

    A health check must fail loudly: returning "unavailable" with HTTP 200 would tell
    monitoring that everything is fine while the realtime features are broken.
    Connection errors bubble up to the global error handler instead.
    """
    if not await client.ping():
        raise RuntimeError("Redis did not answer PING")
    return "PONG"


async def close_redis() -> None:
    """Close the pool on shutdown so we do not leak connections."""
    await client.aclose()


async def set_value(key: str, value: str) -> None:
    """Tiny key/value helper used by scripts/redis_smoke.py to learn the Redis model."""
    await client.set(key, value)


async def get_value(key: str) -> str | None:
    """Read a key. Returns None when it is missing or has expired."""
    return await client.get(key)
