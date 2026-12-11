"""FastAPI application setup, security middleware, exception handlers, and v1 routers."""

from collections import defaultdict, deque
import time

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.v1.router import api_v1_router
from app.core.config import get_settings
from app.core.errors import register_exception_handlers

settings = get_settings()
settings.validate_runtime_security()

_is_prod = settings.environment.strip().lower() == "production"
_show_docs = (not _is_prod) or settings.enable_api_docs

app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
    description=(
        "Transparent, evidence-backed FastAPI data access layer for the Neighbourhood Quality Score "
        "for NCR Homebuyers (Ghaziabad V1 Pilot). Enforces 99acres publication gate and explicit disclosures."
    ),
    docs_url="/docs" if _show_docs else None,
    redoc_url="/redoc" if _show_docs else None,
    openapi_url="/openapi.json" if _show_docs else None,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.frontend_origin,
    allow_credentials=False,
    allow_methods=["GET", "POST", "HEAD", "OPTIONS"],
    allow_headers=["Content-Type", "Accept"],
)

_RATE_LIMIT_BUCKETS: dict[str, deque[float]] = defaultdict(deque)


@app.middleware("http")
async def security_and_limits_middleware(request: Request, call_next):
    """Enforce request-size limits, basic rate limiting, and security headers."""
    content_length = request.headers.get("content-length")
    if content_length is not None:
        try:
            if int(content_length) > settings.max_request_body_bytes:
                return JSONResponse(
                    status_code=413,
                    content={
                        "error": {
                            "code": "PAYLOAD_TOO_LARGE",
                            "message": "Request body exceeds allowed size limit.",
                        }
                    },
                )
        except ValueError:
            return JSONResponse(
                status_code=400,
                content={
                    "error": {
                        "code": "INVALID_PARAMETER",
                        "message": "Invalid Content-Length header.",
                    }
                },
            )

    rpm = settings.rate_limit_requests_per_minute
    if rpm > 0:
        client_ip = request.client.host if request.client else "unknown"
        now = time.monotonic()
        bucket = _RATE_LIMIT_BUCKETS[client_ip]
        while bucket and (now - bucket[0]) > 60.0:
            bucket.popleft()
        if len(bucket) >= rpm:
            return JSONResponse(
                status_code=429,
                headers={"Retry-After": "60"},
                content={
                    "error": {
                        "code": "RATE_LIMIT_EXCEEDED",
                        "message": "Too many requests; please retry shortly.",
                    }
                },
            )
        bucket.append(now)

    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"] = "geolocation=(), camera=(), microphone=()"
    return response


register_exception_handlers(app)
app.include_router(api_v1_router)
