
from contextlib import asynccontextmanager

from fastapi import FastAPI
from sqlalchemy import text

from backend.app.database.connection import engine
from backend.app.database.redis import (
    check_redis_connection,
    close_redis_connection,
)


@asynccontextmanager
async def lifespan(app: FastAPI):

    # Startup: check SQLite
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        print("SQLite connection successful.")

    except Exception:
        print("SQLite connection failed.")
        raise

    # Startup: check Redis
    try:
        await check_redis_connection()
        print("Redis connection successful.")

    except Exception:
        print("Redis connection failed.")
        raise

    yield

    # Shutdown
    await close_redis_connection()
    engine.dispose()

    print("Application resources closed.")


app = FastAPI(
    title="chattingKaro API",
    description="Anonymous and registered one-to-one chat application",
    version="1.0.0",
    lifespan=lifespan,
)


from backend.app.routers.health import router as health_router

app.include_router(health_router)


@app.get("/")
async def root():
    return {
        "message": "Welcome to chattingKaro API"
    }
