"""Baseline browser-facing security headers for API and documentation responses."""
from collections.abc import Callable


class SecurityHeadersMiddleware:
    """Add defensive headers without changing response bodies or CORS behavior."""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        headers = [
            (b"x-content-type-options", b"nosniff"),
            (b"x-frame-options", b"DENY"),
            (b"referrer-policy", b"strict-origin-when-cross-origin"),
            (b"permissions-policy", b"camera=(), microphone=(), geolocation=()"),
        ]
        if scope.get("scheme") == "https":
            headers.append((b"strict-transport-security", b"max-age=31536000; includeSubDomains"))

        async def send_with_security_headers(message):
            if message["type"] == "http.response.start":
                current = list(message.get("headers", []))
                existing = {key.lower() for key, _ in current}
                current.extend((key, value) for key, value in headers if key not in existing)
                message["headers"] = current
            await send(message)

        await self.app(scope, receive, send_with_security_headers)
