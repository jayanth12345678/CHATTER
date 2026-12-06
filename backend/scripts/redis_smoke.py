"""Manual smoke check against the real Redis container (not a pytest test).

Run from the backend folder as a module, so `backend/` stays on sys.path:
    ..\\venv\\Scripts\\python.exe -m scripts.redis_smoke
"""

import asyncio

from db.redis import check_redis, close_redis, get_value, set_value


async def main() -> None:
    print("Health:", await check_redis())

    await set_value("learning:message", "Hello Redis")
    print("Retrieved value:", await get_value("learning:message"))

    await close_redis()


if __name__ == "__main__":
    asyncio.run(main())
