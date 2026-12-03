from fastapi import Request, HTTPException, status

from backend.app.auth.session import authenticate_session


async def get_current_session(request: Request) -> dict:
    """Get the authenticated anonymous session from the cookie."""

    # 1. Read token from browser cookie
    token = request.cookies.get("session_token")

    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
        )

    # 2. Authenticate JWT and Redis session
    try:
        session = await authenticate_session(token)

    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired session",
        )

    # 3. Return authenticated session
    return session