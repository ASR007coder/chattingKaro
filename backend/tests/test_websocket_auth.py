import pytest

from fastapi.testclient import TestClient
from starlette.websockets import WebSocketDisconnect

from backend.app.main import app
from backend.app.auth.session import (
    create_anonymous_session,
    create_session_token,
    store_session,
)
from backend.app.database.redis import redis_client

def test_websocket_rejects_missing_cookie():
    client = TestClient(app)

    with pytest.raises(WebSocketDisconnect) as exc_info:
        with client.websocket_connect("/ws/chat"):
            pass

    assert exc_info.value.code == 1008


def test_websocket_accepts_valid_session():
    client = TestClient(app)

    with client:
        session = create_anonymous_session()

        # Store the session in Redis on the TestClient event loop.
        client.portal.call(store_session, session)

        token = create_session_token(session["session_id"])
        client.cookies.set("session_token", token)

        try:
            with client.websocket_connect("/ws/chat") as websocket:
                response = websocket.receive_json()

                assert response["message"] == (
                    "WebSocket authentication successful"
                )
                assert response["session_id"] == session["session_id"]

                # Test that the connection can exchange messages.
                websocket.send_text("Hello server")
                assert websocket.receive_text() == (
                    "Server received: Hello server"
                )
        finally:
            client.portal.call(
                redis_client.delete,
                f"session:{session['session_id']}",
            )
            