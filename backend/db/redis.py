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


async def set_value(key: str, value: str, expiry: int | None = None) -> None:
    await client.set(key, value, ex=expiry)


async def get_value(key: str) -> str | None:
    """Read a key. Returns None when it is missing or has expired."""
    return await client.get(key)

async def add_to_queue(queue_name: str, user_id: str) -> int:
    return await client.rpush(queue_name, user_id)

async def get_queue(queue_name: str) -> list[str]:
    return await client.lrange(queue_name, 0, -1)

async def pop_from_queue(queue_name: str) -> str | None:
    return await client.lpop(queue_name)

async def add_online_user(user_id: str) -> int:
    return await client.sadd("online_users", user_id)

async def get_online_users() -> set[str]:
    return await client.smembers("online_users")

async def remove_online_user(user_id: str) -> int:
    return await client.srem("online_users", user_id)