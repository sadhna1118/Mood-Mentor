"""Enterprise security middleware: Security headers and payload size protection."""
import logging
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response, JSONResponse
from app.config import settings

logger = logging.getLogger("moodmentor.security.middleware")


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """Enforce OWASP recommended HTTP response security headers."""

    async def dispatch(self, request: Request, call_next):
        response: Response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "no-referrer"
        response.headers["Content-Security-Policy"] = "default-src 'self'; frame-ancestors 'none';"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
        return response


class MaxBodySizeMiddleware(BaseHTTPMiddleware):
    """Enforce request body size limits to prevent Denial of Service (DoS)."""

    def __init__(self, app, max_bytes: int = settings.MAX_UPLOAD_SIZE_BYTES):
        super().__init__(app)
        self.max_bytes = max_bytes

    async def dispatch(self, request: Request, call_next):
        content_length = request.headers.get("content-length")
        if content_length:
            try:
                length = int(content_length)
                if length > self.max_bytes:
                    logger.warning("Request payload too large: %d bytes (limit: %d bytes)", length, self.max_bytes)
                    return JSONResponse(
                        status_code=413,
                        content={
                            "error": "Payload Too Large",
                            "message": f"Request body exceeds the maximum permitted size of {self.max_bytes} bytes.",
                        },
                    )
            except ValueError:
                pass
        return await call_next(request)
