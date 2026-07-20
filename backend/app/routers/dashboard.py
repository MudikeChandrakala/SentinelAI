"""
Dashboard API router.

Exposes `/api/dashboard` — the aggregate plant-wide summary (overall risk,
total zones, active alerts, active incidents, and per-zone status).
"""

from fastapi import APIRouter, Depends
from sqlmodel import Session

from app.database.connection import get_session
from app.services.data_service import get_dashboard_summary

router = APIRouter(prefix="/api/dashboard", tags=["Dashboard"])


@router.get("/")
async def get_dashboard(session: Session = Depends(get_session)) -> dict:
    """Return the aggregate dashboard summary."""
    summary = get_dashboard_summary(session)
    return {
        "overall_risk": summary["overall_risk"],
        "total_zones": summary["total_zones"],
        "active_alerts": summary["active_alerts"],
        "active_incidents": summary["active_incidents"],
        "zones": [
            {
                "id": zone.id,
                "name": zone.name,
                "latitude": zone.latitude,
                "longitude": zone.longitude,
                "status": zone.status,
                "risk_score": zone.risk_score,
                "created_at": zone.created_at,
            }
            for zone in summary["zones"]
        ],
    }
