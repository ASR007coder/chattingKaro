
import uuid
from datetime import datetime, timezone
from backend.app.database.redis import redis_client
import json
from datetime import datetime, timedelta, timezone
from fastapi import Response
import jwt

from backend.app.core.config import SECRET_KEY
SESSION_TTL = 30 * 60 

def generate_session_id() -> str:
    """Generate a unique anonymous session ID."""
    return str(uuid.uuid4())


def create_anonymous_session() -> dict:
    """Create the initial data for an anonymous session."""

    session_id = generate_session_id()

    session_data = {
        "session_id": session_id,
        "user_id": None,
        "session_type": "anonymous",
        "status": "active",
        "created_at": datetime.now(timezone.utc).isoformat(),
    }

    return session_data

async def store_session(session_data: dict) -> None:
    """Store an anonymous session in Redis with a 30-minute TTL."""

    session_id = session_data["session_id"]

    redis_key = f"session:{session_id}"

    await redis_client.set(
        redis_key,
        json.dumps(session_data),
        ex=SESSION_TTL,
    )
TOKEN_EXPIRE_MINUTES = 30


def create_session_token(session_id: str) -> str:
    """Create a signed JWT for an anonymous session."""

    now = datetime.now(timezone.utc)

    payload = {
        "sub": session_id,
        "type": "anonymous",
        "iat": now,
        "exp": now + timedelta(minutes=TOKEN_EXPIRE_MINUTES),
    }

    token = jwt.encode(
        payload,
        SECRET_KEY,
        algorithm="HS256",
    )

    return token


def set_session_cookie(response: Response, token: str) -> None:
    """Set the signed session token in a secure cookie."""

    response.set_cookie(
        key="session_token",
        value=token,
        httponly=True,
        secure=False,  # True in HTTPS production
        samesite="lax",
        max_age=1800,
        path="/",
    )

def verify_session_token(token: str) -> dict:
    """Verify a signed session token."""

    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=["HS256"],
        )

        if payload.get("type") != "anonymous":
            raise ValueError("Invalid session type")

        session_id = payload.get("sub")

        if not session_id:
            raise ValueError("Session ID missing from token")

        return payload

    except jwt.InvalidTokenError as exc:
        raise ValueError("Invalid or expired session token") from exc


async def get_active_session(session_id: str) -> dict | None:
    """Retrieve an active anonymous session from Redis."""

    redis_key = f"session:{session_id}"

    stored_data = await redis_client.get(redis_key)

    if stored_data is None:
        return None

    session_data = json.loads(stored_data)

    if session_data.get("status") != "active":
        return None

    return session_data

async def authenticate_session(token: str) -> dict:
    """Authenticate an anonymous session using JWT and Redis."""

    # 1. Verify JWT signature and expiration
    payload = verify_session_token(token)

    # 2. Extract session ID from verified token
    session_id = payload["sub"]

    # 3. Check whether session exists and is active in Redis
    session_data = await get_active_session(session_id)

    if session_data is None:
        raise ValueError("Session does not exist or is inactive")

    # 4. Return authenticated session
    return session_data    

async def revoke_session(session_id: str) -> bool:
    """Revoke an active session immediately."""
    redis_key = f"session:{session_id}"

    deleted = await redis_client.delete(redis_key)

    return deleted == 1