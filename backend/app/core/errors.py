"""Sanitized HTTP exception handlers and domain exceptions."""

import logging

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse

logger = logging.getLogger("app.api")


class ResourceNotFoundError(Exception):
    """Raised when a requested locality or resource does not exist."""


class InvalidParameterError(Exception):
    """Raised when query parameters violate domain rules."""


def register_exception_handlers(app: FastAPI) -> None:
    """Register consistent, sanitized JSON error handlers on the FastAPI app."""

    @app.exception_handler(ResourceNotFoundError)
    async def _not_found_handler(_: Request, exc: ResourceNotFoundError) -> JSONResponse:
        return JSONResponse(
            status_code=404,
            content={"error": {"code": "NOT_FOUND", "message": str(exc)}},
        )

    @app.exception_handler(InvalidParameterError)
    async def _bad_param_handler(_: Request, exc: InvalidParameterError) -> JSONResponse:
        return JSONResponse(
            status_code=400,
            content={"error": {"code": "INVALID_PARAMETER", "message": str(exc)}},
        )

    @app.exception_handler(HTTPException)
    async def _http_exc_handler(_: Request, exc: HTTPException) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content={"error": {"code": f"HTTP_{exc.status_code}", "message": str(exc.detail)}},
        )

    @app.exception_handler(Exception)
    async def _unhandled_exc_handler(_: Request, exc: Exception) -> JSONResponse:
        logger.exception("Unhandled internal error: %s", exc)
        return JSONResponse(
            status_code=500,
            content={
                "error": {
                    "code": "INTERNAL_ERROR",
                    "message": "An unexpected internal error occurred.",
                }
            },
        )
