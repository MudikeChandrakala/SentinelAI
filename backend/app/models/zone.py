"""
Zone table model.

Represents a monitored physical area of the plant (e.g. a production zone
or the warehouse). Each zone carries a current status and risk score that
the simulation/scenario engine updates over time.
"""

from datetime import datetime
from typing import Optional

from sqlmodel import Field, SQLModel


class Zone(SQLModel, table=True):
    """A monitored physical zone within the plant."""

    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(index=True, unique=True)
    latitude: float
    longitude: float
    status: str = Field(default="Safe")  # Safe | Warning | Critical
    risk_score: int = Field(default=10)
    created_at: datetime = Field(default_factory=datetime.utcnow)
