"""
SQLModel table definitions for SentinelAI.

Importing this package registers all table models with `SQLModel.metadata`,
so `SQLModel.metadata.create_all(engine)` in `app/database/connection.py`
picks them up automatically.
"""

from app.models.alert import Alert
from app.models.incident import Incident
from app.models.permit import Permit
from app.models.sensor_reading import SensorReading
from app.models.zone import Zone

__all__ = ["Zone", "SensorReading", "Alert", "Incident", "Permit"]
