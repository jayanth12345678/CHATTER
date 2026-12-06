"""Simple endpoints used to check the app and the database."""

from fastapi import APIRouter

from db.connection import check_connection
from db.redis import check_redis

router = APIRouter(tags=["health"])


@router.get("/")
def home() -> dict[str, str]:
    """The front door."""
    return {"message": "Hello from Chatter"}


@router.get("/db-check")
async def db_check() -> dict[str, str]:
    """Prove the REST service can reach Postgres."""
    return {"database": await check_connection()}


@router.get("/redis-check")
async def redis_check() -> dict[str, str]:
    """Prove the REST service can reach Redis (fails loudly via the error handlers)."""
    return {"redis": await check_redis()}