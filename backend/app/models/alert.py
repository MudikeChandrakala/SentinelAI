"""
Alert table model.

Represents a short-lived safety alert raised by the scenario engine for a
specific zone (e.g. "Gas Leak Detected"). Alerts are lighter-weight than
Incidents and are meant to surface quickly in the UI.
"""

from datetime import datetime
from typing import Optional

from sqlmodel import Field, SQLModel


class Alert(SQLModel, table=True):
    """A safety alert raised for a zone."""

    id: Optional[int] = Field(default=None, primary_key=True)
    zone_id: int = Field(foreign_key="zone.id", index=True)
    title: str
    description: str
    severity: str = Field(default="Warning")  # Warning | Critical
    status: str = Field(default="Active")  # Active | Resolved
    created_at: datetime = Field(default_factory=datetime.utcnow, index=True)
