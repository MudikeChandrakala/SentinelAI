"""
Pydantic response schemas for the SentinelAI REST API.

Kept separate from the SQLModel table models so persistence and API
response shapes can evolve independently.
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class ZoneOut(BaseModel):
    """API representation of a Zone."""

    id: int
    name: str
    latitude: float
    longitude: float
    status: str
    risk_score: int
    created_at: datetime


class SensorReadingOut(BaseModel):
    """API representation of a single sensor reading."""

    id: int
    zone_id: int
    zone_name: Optional[str] = None
    temperature: float
    gas: float
    smoke: float
    pressure: float
    timestamp: datetime


class AlertOut(BaseModel):
    """API representation of an Alert."""

    id: int
    zone_id: int
    zone_name: Optional[str] = None
    title: str
    description: str
    severity: str
    status: str
    created_at: datetime


class IncidentOut(BaseModel):
    """API representation of an Incident."""

    id: int
    zone_id: int
    zone_name: Optional[str] = None
    title: str
    description: str
    severity: str
    status: str
    created_at: datetime


class DashboardSummaryOut(BaseModel):
    """Aggregate dashboard summary payload."""

    overall_risk: float
    total_zones: int
    active_alerts: int
    active_incidents: int
    zones: list[ZoneOut]
