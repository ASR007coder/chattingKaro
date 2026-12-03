# Anonymous Session Authentication

## 1. Overview

chattingKaro supports anonymous users who can communicate without creating a traditional user account.

However, the backend still needs a reliable way to identify each browser session and verify that incoming HTTP and WebSocket requests belong to an authenticated session.

To achieve this, the application uses:

- UUID (Universally Unique Identifier) for session identification.
- Redis for temporary session storage.
- JWT (JSON Web Token) for signed session authentication.
- HttpOnly cookies for securely transmitting the token.
- FastAPI dependencies for HTTP authentication.
- WebSocket authentication before accepting connections.

## 2. Authentication Architecture

The authentication process follows these steps:

1. The browser requests an anonymous session.
2. The backend generates a random UUID.
3. The backend creates anonymous session data.
4. The session is stored in Redis with a 30-minute expiration.
5. The backend generates a signed JWT containing the session ID.
6. The JWT is sent to the browser through an HttpOnly cookie.
7. Protected HTTP and WebSocket operations validate the token.
8. The backend checks Redis to confirm that the session still exists and is active.

## 3. Session Identification Using UUID

Each anonymous session receives a randomly generated UUID.

Example:

`550e8400-e29b-41d4-a716-446655440000`

Implementation:

```python
def generate_session_id() -> str:
    return str(uuid.uuid4())
```

### Why UUID?

- Provides a unique session identifier.
- Makes session IDs difficult to guess.
- Avoids sequential IDs that expose information about other sessions.
- Does not require a traditional user account.

A UUID is an identifier, not an authentication credential. The backend never trusts a UUID supplied by the frontend as proof of identity.

## 4. Anonymous Session Data

The backend creates an anonymous session object.

Example:

```python
session_data = {
    "session_id": session_id,
    "user_id": None,
    "session_type": "anonymous",
    "status": "active",
    "created_at": datetime.now(timezone.utc).isoformat(),
}
```

Explanation:

- `session_id`: Unique session identifier.
- `user_id`: NULL because the user is anonymous.
- `session_type`: Identifies the session as anonymous.
- `status`: Indicates whether the session is active.
- `created_at`: Records the session creation time.

## 5. Redis Session Storage

Redis is used to store temporary anonymous session data.

Redis key format:

`session:{session_id}`

Example:

`session:550e8400-e29b-41d4-a716-446655440000`

Session expiration:

```python
SESSION_TTL = 30 * 60
```

The session is stored using:

```python
await redis_client.set(
    redis_key,
    json.dumps(session_data),
    ex=SESSION_TTL,
)
```

### Why Redis?

- Fast in-memory data access.
- Supports automatic key expiration.
- Suitable for temporary session state.
- Supports asynchronous operations.
- Useful for future matchmaking and real-time chat functionality.

Redis automatically deletes the session key after its expiration time.

## 6. Signed JWT Session Token

After creating the session, the backend generates a signed JWT.

The token contains:

- `sub`: Session UUID.
- `type`: Session type.
- `iat`: Token creation time.
- `exp`: Token expiration time.

JWT expiration:

`TOKEN_EXPIRE_MINUTES = 30`

Implementation:

```python
payload = {
    "sub": session_id,
    "type": "anonymous",
    "iat": now,
    "exp": now + timedelta(minutes=TOKEN_EXPIRE_MINUTES),
}
```

The JWT is signed using the HS256 algorithm and the application's secret key.

### Why JWT?

- Allows the backend to verify token authenticity.
- Detects unauthorized token modifications.
- Contains the session identifier.
- Supports token expiration.

JWT is signed, not encrypted. Sensitive information must not be stored in its payload.

## 7. Secure Cookie Transmission

The JWT is sent to the browser through a cookie.

Cookie configuration:

```python
response.set_cookie(
    key="session_token",
    value=token,
    httponly=True,
    secure=False,
    samesite="lax",
    max_age=1800,
    path="/",
)
```

### Cookie attributes

| Attribute | Purpose |
|---|---|
| HttpOnly | Prevents JavaScript from directly reading the cookie |
| Secure | Ensures the cookie is sent only over HTTPS when enabled |
| SameSite | Helps protect against cross-site request forgery |
| Max-Age | Controls cookie lifetime |
| Path | Makes the cookie available across application paths |

**Important:** `secure=False` is used only for local HTTP development. Production HTTPS deployments must use `secure=True`.

If the frontend and backend are deployed on different sites, cookie and CORS configuration must be reviewed separately.

## 8. HTTP Session Authentication

Protected HTTP endpoints use a FastAPI dependency.

The dependency:

1. Reads the `session_token` cookie.
2. Rejects requests without a token.
3. Validates the JWT signature and expiration.
4. Extracts the session UUID from the verified JWT.
5. Checks the corresponding session in Redis.
6. Rejects inactive or missing sessions.

Example usage:

```python
@app.get("/protected")
async def protected_route(
    session: dict = Depends(get_current_session),
):
    return {
        "session_id": session["session_id"],
        "session_type": session["session_type"],
    }
```

Unauthorized requests receive HTTP `401 Unauthorized`.

## 9. WebSocket Session Authentication

WebSocket connections must also be authenticated.

Endpoint:

`/ws/chat`

Authentication flow:

1. Read the session token from the WebSocket handshake cookie.
2. Reject connections without a token.
3. Verify the JWT.
4. Check the session in Redis.
5. Accept the WebSocket only after successful authentication.

Connections that violate the authentication policy are closed using WebSocket close code `1008`.

The current WebSocket endpoint also includes a temporary echo loop for testing authenticated message exchange.

This is an authentication test endpoint, not the final matchmaking or chat implementation.

## 10. Session Expiration

Two expiration mechanisms are implemented.

### Redis expiration

Redis automatically removes the session key after 30 minutes.

### JWT expiration

JWT verification rejects tokens after their expiration time.

Both mechanisms are important:

- JWT expiration limits how long a token remains valid.
- Redis expiration ensures that the corresponding session no longer exists.

Even if a JWT is still cryptographically valid, the backend rejects it when the Redis session is missing.

## 11. Session Revocation

A session can be invalidated before its natural expiration.

Implementation:

```python
async def revoke_session(session_id: str) -> bool:
    redis_key = f"session:{session_id}"

    deleted = await redis_client.delete(redis_key)

    return deleted == 1
```

Revocation works by deleting the corresponding Redis key.

After deletion:

- The old JWT may still have a valid signature.
- JWT verification alone is not sufficient.
- Redis lookup fails.
- HTTP and WebSocket authentication reject the session.

Repeated revocation safely returns `False` if the session is already absent.

## 12. Protection Against Arbitrary Frontend Session IDs

The backend never accepts a frontend-provided session UUID as proof of identity.

Instead:

1. The backend verifies the JWT signature.
2. It extracts the session ID from the verified JWT's `sub` claim.
3. It retrieves the session from Redis.
4. It confirms that the session is active.

If an arbitrary session ID has no corresponding active Redis session, authentication fails.

This prevents users from authenticating simply by supplying another session's UUID.

## 13. Testing and Verification

The authentication implementation was tested using pytest.

### Test coverage

| Test | Expected result |
|---|---|
| Generate anonymous session | UUID generated |
| Store session in Redis | Session stored |
| Retrieve active session | Session returned |
| Retrieve missing session | Returns None |
| Authenticate valid session | Authentication succeeds |
| Authenticate deleted session | Authentication fails |
| Redis expiration | Session key expires |
| JWT expiration | Expired token rejected |
| JWT modification | Invalid token rejected |
| Invalid JWT | Authentication rejected |
| Session revocation | Session deleted |
| Repeated revocation | Returns False |
| Missing WebSocket cookie | Connection rejected |
| Valid WebSocket session | Connection accepted |
| WebSocket message exchange | Message echoed successfully |
| Arbitrary session ID | Authentication rejected |

All implemented authentication tests passed.

### Run tests

```powershell
pytest backend/tests/test_auth_session.py -v
pytest backend/tests/test_session_token.py -v
pytest backend/tests/test_session_cookie.py -v
pytest backend/tests/test_websocket_auth.py -v
```

## 14. Current Limitations and Future Improvements

The following items are separate future improvements and should not be considered completed:

1. Persist anonymous sessions in the SQLite `user_sessions` table, if required for reporting and administration.
2. Implement registered-user authentication.
3. Support conversion of an anonymous session into a registered session.
4. Configure production cookie security and deployment-specific CORS settings.
5. Implement CSRF protection for cookie-authenticated state-changing HTTP requests where applicable.
6. Integrate session revocation with administrator moderation.
7. Replace the temporary WebSocket echo loop with actual matchmaking and chat-room functionality.

## 15. Completion Status

**Task 2.1 — Design Anonymous Session Authentication**

Status: IMPLEMENTED AND TESTED.

The backend now supports anonymous session identification, Redis-backed session storage, signed JWT authentication, secure-cookie configuration, protected HTTP operations, authenticated WebSocket connections, session expiration, and session revocation.c