"""
Application entry point.

This file now only assembles the app. Every endpoint lives under api/routes/.
Adding a new feature = add a route file + one include_router line here.
"""

from fastapi import FastAPI

from api.errors import install_error_handlers
from api.routes import health, sessions

from contextlib import asynccontextmanager
from db.redis import client, close_redis

from api.routes import websocket

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    print("Chatter is starting...")
    await client.ping()

    yield

    # Shutdown
    await close_redis()
    print("Chatter is shutting down...")

app = FastAPI(lifespan=lifespan)

install_error_handlers(app)






app.include_router(health.router)
app.include_router(sessions.router)
app.include_router(websocket.router)
