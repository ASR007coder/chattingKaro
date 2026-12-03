
from fastapi import APIRouter
from sqlalchemy import text

from backend.app.database.connection import engine
from backend.app.database.redis import redis_client

router = APIRouter()


@router.get("/health")
async def health_check():

    # Check SQLite
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        database_status = "healthy"

    except Exception:
        database_status = "unhealthy"

    # Check Redis
    try:
        await redis_client.ping()
        redis_status = "healthy"

    except Exception:
        redis_status = "unhealthy"

    # Overall status
    overall_status = (
        "healthy"
        if database_status == "healthy" and redis_status == "healthy"
        else "unhealthy"
    )

    return {
        "status": overall_status,
        "dependencies": {
            "database": database_status,
            "redis": redis_status,
        },
    }
