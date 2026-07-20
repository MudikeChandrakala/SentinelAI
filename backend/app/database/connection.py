"""
SQLite database configuration and session management using SQLModel.

Sets up the engine, session factory, table creation, and zone seed data.
Table models live under `app/models/` — importing that package here
registers them with `SQLModel.metadata` before `create_all` runs.
"""

from typing import Generator

from sqlmodel import Session, SQLModel, create_engine, select

from app.core.config import settings
from app.core.logger import get_logger

# Importing app.models registers Zone, SensorReading, Alert, Incident, and
# Permit with SQLModel.metadata so create_all() below creates their tables.
from app.models import Zone

logger = get_logger(__name__)

# `check_same_thread` must be False for SQLite when used with FastAPI's
# threaded request handling. SQL echo is kept off (independent of DEBUG) to
# avoid drowning the simulation engine's own logs in raw SQL statements.
connect_args = {"check_same_thread": False}

engine = create_engine(
    settings.DATABASE_URL,
    echo=False,
    connect_args=connect_args,
)

# Default zones seeded on first startup, with realistic Hyderabad-area
# coordinates spread across a notional plant campus.
DEFAULT_ZONES = [
    {"name": "Zone A", "latitude": 17.3860, "longitude": 78.4867},
    {"name": "Zone B", "latitude": 17.3872, "longitude": 78.4881},
    {"name": "Zone C", "latitude": 17.3849, "longitude": 78.4890},
    {"name": "Warehouse", "latitude": 17.3835, "longitude": 78.4855},
]


def init_db() -> None:
    """Create database tables from SQLModel metadata and seed zones."""
    logger.info("Initializing database at %s", settings.DATABASE_URL)
    SQLModel.metadata.create_all(engine)
    logger.info("Database tables created/verified successfully.")
    seed_zones()


def seed_zones() -> None:
    """Insert the four default zones if the zones table is empty.

    Safe to call on every startup — it only writes when no zones exist yet,
    so it never duplicates or resets zones across restarts.
    """
    with Session(engine) as session:
        existing_count = len(session.exec(select(Zone)).all())
        if existing_count > 0:
            logger.info("Zones already seeded (%d found). Skipping seed.", existing_count)
            return

        for zone_data in DEFAULT_ZONES:
            zone = Zone(
                name=zone_data["name"],
                latitude=zone_data["latitude"],
                longitude=zone_data["longitude"],
                status="Safe",
                risk_score=10,
            )
            session.add(zone)

        session.commit()
        logger.info("Seeded %d default zones.", len(DEFAULT_ZONES))


def dispose_db() -> None:
    """Dispose of the database engine's connection pool on shutdown."""
    logger.info("Disposing database engine connections.")
    engine.dispose()


def get_session() -> Generator[Session, None, None]:
    """FastAPI dependency that yields a SQLModel session per request."""
    with Session(engine) as session:
        yield session


def get_session_context() -> Session:
    """Return a new SQLModel Session for use outside of FastAPI DI,
    e.g. from the background simulation loop. Caller is responsible for
    closing the session (use as a context manager)."""
    return Session(engine)
