import asyncio

from db.redis import set_value, get_value


async def main():
    await set_value("learning:message", "Hello Redis")

    result = await get_value("learning:message")

    print("Retrieved value:", result)


asyncio.run(main())