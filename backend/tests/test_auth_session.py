
import json

import pytest
import pytest
import asyncio

from backend.app.database.redis import redis_client
from backend.app.auth.session import (
    create_anonymous_session,
    store_session,
    revoke_session
)
from backend.app.auth.session import (
    authenticate_session,
    create_session_token,
)
from backend.app.database.redis import redis_client
from backend.app.auth.session import get_active_session

@pytest.mark.asyncio(loop_scope="session")
async def test_store_anonymous_session():
    # 1. Create an anonymous session
    session = create_anonymous_session()

    # 2. Store it in Redis
    await store_session(session)

    # 3. Build its Redis key
    redis_key = f"session:{session['session_id']}"

    # 4. Retrieve the stored session
    stored_data = await redis_client.get(redis_key)

    # 5. Retrieve its remaining TTL
    ttl = await redis_client.ttl(redis_key)

    # 6. Verify the result
    assert stored_data is not None
    assert json.loads(stored_data) == session
    assert 0 < ttl <= 1800

    # 7. Clean up the test data
    await redis_client.delete(redis_key)
@pytest.mark.asyncio(loop_scope="session")
async def test_get_active_session():
    session = create_anonymous_session()

    await store_session(session)

    active_session = await get_active_session(
        session["session_id"]
    )

    assert active_session is not None
    assert active_session["session_id"] == session["session_id"]
    assert active_session["status"] == "active"

    await redis_client.delete(
        f"session:{session['session_id']}"
    )

@pytest.mark.asyncio(loop_scope="session")
async def test_get_missing_session():
    session = create_anonymous_session()

    active_session = await get_active_session(
        session["session_id"]
    )

    assert active_session is None

@pytest.mark.asyncio(loop_scope="session")
async def test_authenticate_valid_session():
    session = create_anonymous_session()

    await store_session(session)

    token = create_session_token(session["session_id"])

    authenticated_session = await authenticate_session(token)

    assert authenticated_session["session_id"] == session["session_id"]
    assert authenticated_session["status"] == "active"

    await redis_client.delete(
        f"session:{session['session_id']}"
    )


@pytest.mark.asyncio(loop_scope="session")
async def test_authenticate_deleted_session():
    session = create_anonymous_session()

    token = create_session_token(session["session_id"])

    with pytest.raises(ValueError):
        await authenticate_session(token)


@pytest.mark.asyncio(loop_scope="session")
async def test_redis_session_expiration():
    key = "test:session:expiration"

    await redis_client.set(key, "active", ex=3)

    assert await redis_client.get(key) == "active"

    await asyncio.sleep(4)

    assert await redis_client.get(key) is None

@pytest.mark.asyncio(loop_scope="session")
async def test_revoke_session():
    session = create_anonymous_session()
    await store_session(session)

    session_id = session["session_id"]
    token = create_session_token(session_id)

    # 1. Verify session works before revocation
    authenticated = await authenticate_session(token)
    assert authenticated["status"] == "active"

    # 2. Revoke the session
    result = await revoke_session(session_id)
    assert result is True

    # 3. Verify authentication now fails
    with pytest.raises(ValueError):
        await authenticate_session(token)

    # 4. Revoking it again should safely return False
    result = await revoke_session(session_id)
    assert result is False
@pytest.mark.asyncio(loop_scope="session")
async def test_arbitrary_session_id_rejected():
    # Create and store a real session
    session = create_anonymous_session()
    await store_session(session)

    real_session_id = session["session_id"]

    # Generate a token for a different, arbitrary session ID
    arbitrary_session_id = "somebody-elses-session-id"
    token = create_session_token(arbitrary_session_id)

    # Authentication must fail because that session isn't in Redis
    with pytest.raises(ValueError):
        await authenticate_session(token)

    # Clean up the real session
    await revoke_session(real_session_id)