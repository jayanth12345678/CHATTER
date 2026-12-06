"""Create missing tables. Safe to run again; never drops data."""

import asyncio

from db.connection import engine
from models.entities import Base


async def main() -> None:
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
    print("Done. Tables exist in Postgres.")


if __name__ == "__main__":
    asyncio.run(main())
