"""Per-user request limiting with Redis-backed shared counters in production.

When REDIS_URL is unset, a process-local fallback is used for development only.
"""
import asyncio
import hashlib
import json
import time
from collections import defaultdict
from typing import Callable

from .config import settings
from .security import decode_access_token

try:
    from redis.asyncio import Redis
except ImportError:  # pragma: no cover - dependency is declared in requirements
    Redis = None


class RateLimitMiddleware:
    _local_hits: dict[str, list[float]] = defaultdict(list)
    _local_lock = asyncio.Lock()
    _redis = None

    def __init__(self, app, limit: int | None = None, window_seconds: int | None = None):
        self.app = app
        self.limit = limit or settings.rate_limit_requests
        self.window = window_seconds or settings.rate_limit_window_seconds
        if self.limit < 1 or self.window < 1:
            raise ValueError("rate limit and window must be positive")

    def _key(self, scope) -> str:
        headers = {k.lower(): v for k, v in scope.get("headers", [])}
        authorization = headers.get(b"authorization", b"").decode("latin-1")
        if authorization.lower().startswith("bearer "):
            try:
                subject = decode_access_token(authorization[7:]).get("sub")
                if subject:
                    return f"user:{subject}"
            except Exception:
                pass
        client = scope.get("client")
        return f"ip:{client[0] if client else 'unknown'}"

    async def _consume_local(self, key: str, now: float) -> tuple[bool, int]:
        cutoff = now - self.window
        async with self._local_lock:
            hits = [stamp for stamp in self._local_hits[key] if stamp > cutoff]
            allowed = len(hits) < self.limit
            if allowed:
                hits.append(now)
            self._local_hits[key] = hits
            retry_after = max(1, int(self.window - (now - hits[0]))) if not allowed and hits else 0
            return allowed, retry_after

    async def _consume_redis(self, key: str) -> tuple[bool, int, int]:
        if Redis is None:
            raise RuntimeError("redis package is required when RATE_LIMIT_REDIS_URL is configured")
        if self.__class__._redis is None:
            self.__class__._redis = Redis.from_url(settings.rate_limit_redis_url, decode_responses=True)
        bucket = f"mcm:rate:{hashlib.sha256(key.encode()).hexdigest()}"
        script = """
        local count = redis.call('INCR', KEYS[1])
        if count == 1 then redis.call('PEXPIRE', KEYS[1], ARGV[1]) end
        local ttl = redis.call('PTTL', KEYS[1])
        return {count, ttl}
        """
        count, ttl = await self.__class__._redis.eval(script, 1, bucket, self.window * 1000)
        return count <= self.limit, max(1, (ttl + 999) // 1000), count

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http" or scope.get("method") == "OPTIONS" or scope.get("path") in {"/health", "/health/live", "/health/ready", "/docs", "/openapi.json"}:
            await self.app(scope, receive, send)
            return

        key = self._key(scope)
        try:
            if settings.rate_limit_redis_url:
                allowed, retry_after, count = await self._consume_redis(key)
                remaining = max(0, self.limit - count)
            else:
                allowed, retry_after = await self._consume_local(key, time.monotonic())
                remaining = max(0, self.limit - len(self._local_hits[key]))
        except Exception:
            body = json.dumps({"detail": "Rate limit service unavailable"}).encode()
            await self._respond(send, 503, body, [(b"content-type", b"application/json")])
            return

        headers = [
            (b"x-ratelimit-limit", str(self.limit).encode()),
            (b"x-ratelimit-remaining", str(remaining).encode()),
        ]
        if not allowed:
            headers.append((b"retry-after", str(retry_after).encode()))
            body = json.dumps({"detail": "Rate limit exceeded"}).encode()
            await self._respond(send, 429, body, headers + [(b"content-type", b"application/json")])
            return

        async def send_with_headers(message):
            if message["type"] == "http.response.start":
                message["headers"] = list(message.get("headers", [])) + headers
            await send(message)

        await self.app(scope, receive, send_with_headers)

    @staticmethod
    async def _respond(send, status_code: int, body: bytes, headers: list[tuple[bytes, bytes]]):
        await send({"type": "http.response.start", "status": status_code, "headers": headers})
        await send({"type": "http.response.body", "body": body})
