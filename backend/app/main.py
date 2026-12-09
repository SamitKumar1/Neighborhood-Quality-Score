"""FastAPI application setup, middleware, exception handlers, and v1 routers."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.router import api_v1_router
from app.core.config import get_settings
from app.core.errors import register_exception_handlers

settings = get_settings()
app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
    description=(
        "Transparent, evidence-backed FastAPI data access layer for the Neighbourhood Quality Score "
        "for NCR Homebuyers (Ghaziabad V1 Pilot). Enforces 99acres publication gate and explicit disclosures."
    ),
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.frontend_origin,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

register_exception_handlers(app)
app.include_router(api_v1_router)
