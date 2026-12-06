import logging
import time
import uuid
from contextvars import ContextVar

request_id = ContextVar("request_id", default="-")
logger = logging.getLogger("portfolio.request")


class RequestIdFilter(logging.Filter):
    def filter(self, record):
        record.request_id = request_id.get()
        return True


class SecurityHeadersMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request.request_id = uuid.uuid4().hex[:12]
        context = request_id.set(request.request_id)
        started = time.monotonic()
        try:
            response = self.get_response(request)
            response.headers["X-Request-ID"] = request.request_id
            level = logging.WARNING if response.status_code >= 400 else logging.INFO
            if request.path.startswith("/static/"):
                level = logging.DEBUG
            logger.log(
                level, "request.complete method=%s path=%r status=%s duration_ms=%.0f",
                request.method, request.path[:300], response.status_code,
                (time.monotonic() - started) * 1000,
            )
        finally:
            request_id.reset(context)
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; script-src 'self'; style-src 'self'; "
            "img-src 'self' https://raw.githubusercontent.com https://github.com "
            "https://user-images.githubusercontent.com https://camo.githubusercontent.com "
            "https://img.shields.io; font-src 'self'; connect-src 'self'; "
            "object-src 'none'; base-uri 'none'; frame-ancestors 'none'; form-action 'self'"
        )
        response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
        return response
