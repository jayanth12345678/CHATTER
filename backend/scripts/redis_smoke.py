"""Manual smoke check against the real Redis container (not a pytest test).

Run from the backend folder as a module, so `backend/` stays on sys.path:
    ..\\venv\\Scripts\\python.exe -m scripts.redis_smoke
"""

import asyncio

from db.redis import check_redis, close_redis, get_value, set_value, add_to_queue, get_queue, pop_from_queue, add_online_user, get_online_users, remove_online_user


async def main() -> None:
    print("Health:", await check_redis())

    await set_value("learning:message", "Hello Redis")
    print("Retrieved value:", await get_value("learning:message"))

    await set_value("learning:temporary", "I will disappear", expiry=10)

    print("Before expiry:", await get_value("learning:temporary"))

    await asyncio.sleep(12)

    print("After expiry:", await get_value("learning:temporary"))

    print("\n--- Redis List Experiment ---")

    await add_to_queue("waiting_queue", "User_A")
    await add_to_queue("waiting_queue", "User_B")
    await add_to_queue("waiting_queue", "User_C")

    queue = await get_queue("waiting_queue")

    print("Waiting users:", queue)

    print("\n--- Queue Removal Experiment ---")

    removed_user = await pop_from_queue("waiting_queue")
    print("Matched user:", removed_user)

    remaining_users = await get_queue("waiting_queue")
    print("Remaining queue:", remaining_users)

    print("\n--- Redis Set Experiment ---")

    first = await add_online_user("User_A")
    second = await add_online_user("User_B")
    duplicate = await add_online_user("User_A")

    print("First insertion:", first)
    print("Second insertion:", second)
    print("Duplicate insertion:", duplicate)

    online_users = await get_online_users()
    print("Online users:", online_users)

    print("\n--- Redis Set Removal ---")

    removed = await remove_online_user("User_A")
    print("User_A removed:", removed)

    online_users = await get_online_users()
    print("Remaining online users:", online_users)

    await close_redis()


if __name__ == "__main__":
    asyncio.run(main())
