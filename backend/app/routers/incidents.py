"""
Incidents API router.

Exposes `/api/incidents` — all incidents, newest first, with zone names
attached.
"""

from fastapi import APIRouter, Depends
from sqlmodel import Session

from app.database.connection import get_session
from app.services.data_service import get_all_incidents

router = APIRouter(prefix="/api/incidents", tags=["Incidents"])


@router.get("/")
async def list_incidents(session: Session = Depends(get_session)) -> list[dict]:
    """Return all incidents, newest first."""
    return get_all_incidents(session)
