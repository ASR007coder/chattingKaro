
from contextlib import asynccontextmanager

from fastapi import FastAPI, APIRouter
from sqlalchemy import text

from backend.app.database.connection import engine


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Runs when the application starts and shuts down.
    """

    # Startup: verify database connectivity
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        print("Database connection successful.")

    except Exception:
        print("Database connection failed.")
        raise

    yield

    # Shutdown: release database resources
    engine.dispose()
    print("Database connections closed.")


app = FastAPI(
    title="chattingKaro API",
    description="Anonymous and registered one-to-one chat application",
    version="1.0.0",
    lifespan=lifespan,
)


# Register routers
from backend.app.routers.health import router as health_router

app.include_router(health_router)


@app.get("/")
async def root():
    return {
        "message": "Welcome to chattingKaro API"
    }
