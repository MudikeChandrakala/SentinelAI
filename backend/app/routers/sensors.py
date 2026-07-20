"""
Sensors API router.

Exposes `/api/sensors` — the latest sensor reading for every zone.
"""

from fastapi import APIRouter, Depends
from sqlmodel import Session

from app.database.connection import get_session
from app.services.data_service import get_latest_sensor_readings

router = APIRouter(prefix="/api/sensors", tags=["Sensors"])


@router.get("/")
async def list_latest_sensors(session: Session = Depends(get_session)) -> list[dict]:
    """Return the latest sensor reading per zone."""
    return get_latest_sensor_readings(session)
