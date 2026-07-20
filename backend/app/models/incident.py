"""
Incident table model.

Represents a more serious, tracked safety event for a zone, typically
created when a scenario escalates a zone to "Critical" status. Incidents
are meant to persist for reporting/timeline purposes.
"""

from datetime import datetime
from typing import Optional

from sqlmodel import Field, SQLModel


class Incident(SQLModel, table=True):
    """A tracked safety incident for a zone."""

    id: Optional[int] = Field(default=None, primary_key=True)
    zone_id: int = Field(foreign_key="zone.id", index=True)
    title: str
    description: str
    severity: str = Field(default="Critical")  # Warning | Critical
    status: str = Field(default="Open")  # Open | Resolved
    created_at: datetime = Field(default_factory=datetime.utcnow, index=True)
