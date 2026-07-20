"""
SentinelAI Backend - FastAPI Application Entrypoint.

Run locally with:
    uvicorn main:app --reload
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.health import router as health_router
from app.api.router_registry import api_router
from app.core.config import settings
from app.core.logger import get_logger
from app.database.connection import dispose_db, init_db
from app.simulation.engine import start_simulation_loop, stop_simulation_loop

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application startup and shutdown lifecycle handler."""
    # --- Startup ---
    logger.info("Starting %s (env=%s)...", settings.APP_NAME, settings.APP_ENV)
    init_db()
    await start_simulation_loop()
    logger.info("%s startup complete.", settings.APP_NAME)

    yield

    # --- Shutdown ---
    logger.info("Shutting down %s...", settings.APP_NAME)
    await stop_simulation_loop()
    dispose_db()
    logger.info("%s shutdown complete.", settings.APP_NAME)


app = FastAPI(
    title=settings.APP_NAME,
    description="Multi-Agent Industrial Safety Intelligence Platform API",
    version="0.1.0",
    lifespan=lifespan,
)

# --- CORS Configuration ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Routers ---
app.include_router(health_router)
app.include_router(api_router)


@app.get("/")
async def root() -> dict:
    """Root endpoint with basic API metadata."""
    return {
        "project": settings.APP_NAME,
        "status": "running",
        "docs": "/docs",
    }
