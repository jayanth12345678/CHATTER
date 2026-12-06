import redis.asyncio as redis

client = redis.from_url(
    "redis://localhost:6379/0",
    decode_responses=True,
)

async def check_redis() -> str:
    response = await client.ping()
    return "PONG" if response else "Redis unavailable"


async def close_redis() -> None:
    await client.aclose()

async def set_value(key: str, value: str) -> None:
    await client.set(key, value)

async def get_value(key: str) -> str | None:
    return await client.get(key)
