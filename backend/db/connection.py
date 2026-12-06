"""The connection pool and a tiny reachability check."""

from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine

# driver://user:password@host:port/database
DATABASE_URL = "postgresql+asyncpg://chatter:chatter@localhost:5433/chatter"

# Creating the engine does not connect yet. It builds a pool of connections.
engine = create_async_engine(DATABASE_URL)


async def check_connection() -> str:
    """Borrow one connection, run a trivial query, give the connection back."""
    async with engine.connect() as connection:
        result = await connection.execute(text("SELECT 1"))
        return str(result.scalar_one())
