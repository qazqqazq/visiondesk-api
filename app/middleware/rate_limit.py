from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse

from app.core.config import get_settings
from app.utils.redis_client import get_redis

SKIP = {"/health", "/docs", "/openapi.json"}


class RateLimitMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        if request.url.path in SKIP:
            return await call_next(request)
        cfg = get_settings()
        ip = request.client.host if request.client else "?"
        r = await get_redis()
        n = await r.incr(f"vd:rl:{ip}")
        if n == 1:
            await r.expire(f"vd:rl:{ip}", cfg.rate_limit_window_seconds)
        if n > cfg.rate_limit_requests:
            return JSONResponse(429, {"detail": "slow down"})
        return await call_next(request)
