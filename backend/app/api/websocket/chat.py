from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from backend.app.auth.session import authenticate_session


router = APIRouter()


@router.websocket("/ws/chat")
async def chat_websocket(websocket: WebSocket):

    # 1. Read session token from browser cookie
    token = websocket.cookies.get("session_token")

    if not token:
        await websocket.close(code=1008)
        return

    # 2. Authenticate JWT and Redis session
    try:
        session = await authenticate_session(token)

    except ValueError:
        await websocket.close(code=1008)
        return

    # 3. Accept connection only after authentication
    await websocket.accept()

    try:
        await websocket.send_json({
            "message": "WebSocket authentication successful",
            "session_id": session["session_id"],
            "session_type": session["session_type"],
        })

        # Temporary echo loop for testing
        while True:
            message = await websocket.receive_text()

            await websocket.send_text(
                f"Server received: {message}"
            )

    except WebSocketDisconnect:
        print("WebSocket disconnected")