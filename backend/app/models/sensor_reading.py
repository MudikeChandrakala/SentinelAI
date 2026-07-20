"""
SensorReading table model.

Stores a single point-in-time reading of temperature, gas, smoke, and
pressure for a given zone. Generated continuously by the simulation
engine.
"""

from datetime import datetime
from typing import Optional

from sqlmodel import Field, SQLModel


class SensorReading(SQLModel, table=True):
    """A single sensor reading snapshot for one zone."""

    id: Optional[int] = Field(default=None, primary_key=True)
    zone_id: int = Field(foreign_key="zone.id", index=True)
    temperature: float
    gas: float
    smoke: float
    pressure: float
    timestamp: datetime = Field(default_factory=datetime.utcnow, index=True)
