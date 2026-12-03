from datetime import datetime, timedelta, timezone
import jwt

from backend.app.core.config import SECRET_KEY
from backend.app.auth.session import verify_session_token

import pytest
def test_expired_session_token():
    now = datetime.now(timezone.utc)

    payload = {
        "sub": "test-session-id",
        "type": "anonymous",
        "iat": now - timedelta(minutes=10),
        "exp": now - timedelta(minutes=5),
    }

    expired_token = jwt.encode(
        payload,
        SECRET_KEY,
        algorithm="HS256",
    )

    with pytest.raises(ValueError, match="Invalid or expired"):
        verify_session_token(expired_token)