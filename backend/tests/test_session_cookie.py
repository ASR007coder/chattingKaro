from fastapi import Response

from backend.app.auth.session import (
    generate_session_id,
    create_session_token,
    set_session_cookie,
)
import pytest

from backend.app.auth.session import (
    generate_session_id,
    create_session_token,
    verify_session_token,
)


def test_session_cookie():
    session_id = generate_session_id()
    token = create_session_token(session_id)

    response = Response()

    set_session_cookie(response, token)

    cookie = response.headers.get("set-cookie")

    assert cookie is not None
    assert "session_token=" in cookie
    assert "HttpOnly" in cookie
    assert "SameSite=lax" in cookie
    assert "Max-Age=1800" in cookie
    assert "Path=/" in cookie

    print("\nCookie created successfully:")
    print(cookie)


def test_valid_session_token():
    session_id = generate_session_id()
    token = create_session_token(session_id)

    payload = verify_session_token(token)

    assert payload["sub"] == session_id
    assert payload["type"] == "anonymous"


def test_modified_token_is_rejected():
    session_id = generate_session_id()
    token = create_session_token(session_id)

    modified_token = token[:-1] + (
        "a" if token[-1] != "a" else "b"
    )

    with pytest.raises(ValueError):
        verify_session_token(modified_token)


def test_invalid_token_is_rejected():
    with pytest.raises(ValueError):
        verify_session_token("invalid.token.value")