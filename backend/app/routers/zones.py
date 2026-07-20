"""
Zones API router.

Exposes `/api/zones` — returns every zone with its current status and
risk score.
"""

from fastapi import APIRouter, Depends
from sqlmodel import Session

from app.database.connection import get_session
from app.services.zone_service import get_all_zones

router = APIRouter(prefix="/api/zones", tags=["Zones"])


@router.get("/")
async def list_zones(session: Session = Depends(get_session)) -> list[dict]:
    """Return every zone with its current status and risk score."""
    zones = get_all_zones(session)
    return [
        {
            "id": zone.id,
            "name": zone.name,
            "latitude": zone.latitude,
            "longitude": zone.longitude,
            "status": zone.status,
            "risk_score": zone.risk_score,
            "created_at": zone.created_at,
        }
        for zone in zones
    ]
