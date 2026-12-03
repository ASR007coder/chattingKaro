
from contextlib import asynccontextmanager

from fastapi import FastAPI,Depends
from sqlalchemy import text
from backend.app.auth.dependencies import get_current_session
from backend.app.database.connection import engine
from backend.app.database.redis import (
    check_redis_connection,
    close_redis_connection,
)
from fastapi.responses import JSONResponse

from backend.app.auth.session import (
    create_anonymous_session,
    store_session,
    create_session_token,
    set_session_cookie,
)


from backend.app.api.websocket.chat import router as websocket_router
from backend.app.routers.health import router as health_router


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



app.include_router(health_router)
app.include_router(websocket_router)

@app.get("/")
async def root():
    return {
        "message": "Welcome to chattingKaro API"
    }

# @app.get("/test-auth")
# async def test_auth(
#     session: dict = Depends(get_current_session),
# ):
#     return {
#         "message": "Authentication successful",
#         "session_id": session["session_id"],
#         "session_type": session["session_type"],
#     }
# @app.post("/test-auth-session")
# async def create_test_auth_session():
#     session = create_anonymous_session()

#     await store_session(session)

#     token = create_session_token(session["session_id"])

#     response = JSONResponse(
#         {"message": "Test session created"}
#     )

#     set_session_cookie(response, token)

#     return response