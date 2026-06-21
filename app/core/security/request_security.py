import logging
from typing import Awaitable, Callable, Optional

from fastapi import HTTPException, Request, Response
from starlette.middleware.base import BaseHTTPMiddleware

from app.core.config.settings import settings
from app.core.infrastructure.redis import AsyncRedisService

logger = logging.getLogger(__name__)


def get_client_ip(request: Request) -> str:
    forwarded_for = request.headers.get("x-forwarded-for")
    if forwarded_for:
        return forwarded_for.split(",")[0].strip()
    if request.client and request.client.host:
        return request.client.host
    return "unknown"


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    async def dispatch(
        self,
        request: Request,
        call_next: Callable[[Request], Awaitable[Response]],
    ) -> Response:
        response = await call_next(request)

        response.headers.setdefault(
            "X-Content-Type-Options",
            settings.security_content_type_options,
        )
        response.headers.setdefault("X-Frame-Options", settings.security_frame_options)
        response.headers.setdefault("Referrer-Policy", settings.security_referrer_policy)
        response.headers.setdefault(
            "Permissions-Policy",
            settings.security_permissions_policy,
        )

        if request.url.path not in {"/docs", "/openapi.json", "/redoc"}:
            response.headers.setdefault("Content-Security-Policy", settings.security_csp)

        if request.url.scheme == "https":
            response.headers.setdefault(
                "Strict-Transport-Security",
                f"max-age={settings.security_hsts_max_age}; includeSubDomains",
            )

        return response


class RedisFixedWindowRateLimiter:
    def __init__(
        self,
        namespace: str,
        limit: int,
        window_seconds: int,
    ):
        self.namespace = namespace
        self.limit = limit
        self.window_seconds = window_seconds

    async def __call__(self, request: Request) -> None:
        if not settings.rate_limit_enabled:
            return

        container = getattr(request.app.state, "container", None)
        if container is None:
            return

        try:
            redis_service: AsyncRedisService = await container.async_redis()
            client_ip = get_client_ip(request)
            key = f"ratelimit:{self.namespace}:{client_ip}"
            current_count = await redis_service.incr(key)

            if current_count == 1:
                await redis_service.expire(key, self.window_seconds)

            if current_count <= self.limit:
                return

            retry_after = await redis_service.ttl(key)
            raise HTTPException(
                status_code=429,
                detail="Too many requests",
                headers={
                    "Retry-After": str(max(retry_after, 1)),
                },
            )
        except HTTPException:
            raise
        except Exception as exc:
            logger.warning(
                "Rate limiter failed open for namespace '%s': %s",
                self.namespace,
                exc,
            )


def rate_limit(namespace: str, limit: int, window_seconds: int) -> RedisFixedWindowRateLimiter:
    return RedisFixedWindowRateLimiter(
        namespace=namespace,
        limit=limit,
        window_seconds=window_seconds,
    )
