import os
import time
from collections import defaultdict, deque
from fastapi import HTTPException, Request, status

from app.core.config import get_settings


class InMemoryRateLimiter:
    def __init__(self, max_keys: int = 5000) -> None:
        self._hits: dict[str, deque[float]] = defaultdict(deque)
        self._max_keys = max_keys

    def check(self, key: str, limit: int | None = None, window_seconds: int = 60) -> None:
        max_requests = limit or get_settings().RATE_LIMIT_PER_MINUTE
        now = time.monotonic()
        if len(self._hits) > self._max_keys:
            stale_keys = [k for k, q in self._hits.items() if not q or now - q[-1] > window_seconds]
            for k in stale_keys:
                del self._hits[k]

        bucket = self._hits[key]
        while bucket and now - bucket[0] > window_seconds:
            bucket.popleft()
        if len(bucket) >= max_requests:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Rate limit exceeded. Please retry shortly.",
            )
        bucket.append(now)


class HybridRateLimiter:
    """Uses Redis sliding counter when REDIS_URL is configured and reachable, else bounded in-memory limiter."""

    def __init__(self) -> None:
        self._memory = InMemoryRateLimiter()
        self._redis = None
        redis_url = os.environ.get("REDIS_URL", "").strip()
        if redis_url:
            try:
                import redis  # type: ignore[import-not-found]
                self._redis = redis.from_url(redis_url, decode_responses=True, socket_timeout=0.5)
            except Exception:
                self._redis = None

    def check(self, key: str, limit: int | None = None, window_seconds: int = 60) -> None:
        max_requests = limit or get_settings().RATE_LIMIT_PER_MINUTE
        if self._redis is not None:
            try:
                bucket_key = f"pui:rl:{key}:{int(time.time() // window_seconds)}"
                count = self._redis.incr(bucket_key)
                if count == 1:
                    self._redis.expire(bucket_key, window_seconds)
                if count > max_requests:
                    raise HTTPException(
                        status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                        detail="Rate limit exceeded. Please retry shortly.",
                    )
                return
            except HTTPException:
                raise
            except Exception:
                pass
        self._memory.check(key, limit=max_requests, window_seconds=window_seconds)


rate_limiter = HybridRateLimiter()


async def rate_limit_dependency(request: Request) -> None:
    forwarded = request.headers.get("x-forwarded-for", "")
    client_ip = forwarded.split(",")[0].strip() if forwarded else (request.client.host if request.client else "unknown")
    rate_limiter.check(client_ip)
