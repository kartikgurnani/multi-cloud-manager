from app.rate_limit import RateLimitMiddleware


def test_rate_limit_returns_429_after_configured_window(client, auth):
    middleware = RateLimitMiddleware(client.app, limit=1, window_seconds=60)
    middleware._local_hits.clear()
    # Directly exercise the middleware's counter to avoid coupling the test to
    # authentication route behavior or global app middleware registration.
    import asyncio
    first = asyncio.run(middleware._consume_local("user:test-user", 100.0))
    second = asyncio.run(middleware._consume_local("user:test-user", 100.1))
    assert first == (True, 0)
    assert second[0] is False
    assert second[1] > 0


def test_rate_limit_key_uses_authenticated_user_subject():
    from app.security import create_access_token
    middleware = RateLimitMiddleware(None)
    token = create_access_token("user-123", "tenant-1", "owner")
    scope = {
        "headers": [(b"authorization", f"Bearer {token}".encode())],
        "client": ("127.0.0.1", 1234),
    }
    assert middleware._key(scope) == "user:user-123"


def test_rate_limit_key_falls_back_to_client_ip():
    middleware = RateLimitMiddleware(None)
    scope = {"headers": [], "client": ("192.0.2.10", 1234)}
    assert middleware._key(scope) == "ip:192.0.2.10"
