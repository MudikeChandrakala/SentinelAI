"""
Permit table model.

Represents a work permit (e.g. Hot Work Permit) active within a zone. Used
by the scenario engine to simulate permit-related risk scenarios such as
hot work being performed without adequate controls.
"""

from datetime import datetime
from typing import Optional

from sqlmodel import Field, SQLModel


class Permit(SQLModel, table=True):
    """A work permit associated with activity in a zone."""

    id: Optional[int] = Field(default=None, primary_key=True)
    zone_id: int = Field(foreign_key="zone.id", index=True)
    permit_type: str  # e.g. "Hot Work", "Confined Space"
    active: bool = Field(default=True)
    worker_name: str
    start_time: datetime = Field(default_factory=datetime.utcnow)
    end_time: Optional[datetime] = Field(default=None)
