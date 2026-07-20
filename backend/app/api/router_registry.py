"""
Central router registry.

Aggregates all API routers and the WebSocket router into a single
`api_router` that `main.py` includes once. This keeps `main.py` clean and
makes it trivial to add new routers as the API surface grows.
"""

from fastapi import APIRouter

from app.routers import alerts, copilot, dashboard, incidents, sensors, zones
from app.websocket.routes import router as websocket_router

api_router = APIRouter()

# --- REST routers ---
api_router.include_router(dashboard.router)
api_router.include_router(zones.router)
api_router.include_router(sensors.router)
api_router.include_router(alerts.router)
api_router.include_router(copilot.router)
api_router.include_router(incidents.router)

# --- WebSocket router ---
api_router.include_router(websocket_router)
