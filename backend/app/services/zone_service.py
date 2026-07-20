"""
Zone service — helpers for reading and updating Zone state.

Encapsulates the risk-score-to-status mapping and clamping logic so both
the simulation engine and any future API code apply the exact same rules.
"""

from sqlmodel import Session, select

from app.core.logger import get_logger
from app.models.zone import Zone

logger = get_logger(__name__)

RISK_MIN = 0
RISK_MAX = 100

STATUS_SAFE = "Safe"
STATUS_WARNING = "Warning"
STATUS_CRITICAL = "Critical"

WARNING_THRESHOLD = 34
CRITICAL_THRESHOLD = 70


def clamp_risk(value: int) -> int:
    """Clamp a risk score into the valid [0, 100] range."""
    return max(RISK_MIN, min(RISK_MAX, value))


def status_for_risk(risk_score: int) -> str:
    """Map a numeric risk score to a status label."""
    if risk_score >= CRITICAL_THRESHOLD:
        return STATUS_CRITICAL
    if risk_score >= WARNING_THRESHOLD:
        return STATUS_WARNING
    return STATUS_SAFE


def get_all_zones(session: Session) -> list[Zone]:
    """Return all zones ordered by name."""
    return list(session.exec(select(Zone).order_by(Zone.name)).all())


def get_zone_by_id(session: Session, zone_id: int) -> Zone | None:
    """Return a single zone by its ID, or None if not found."""
    return session.get(Zone, zone_id)


def update_zone_risk(session: Session, zone: Zone, risk_delta: int) -> Zone:
    """Apply a risk delta to a zone, clamp it, recompute status, and persist.

    Positive `risk_delta` raises risk (an event occurred); negative values
    represent natural decay back toward baseline during quiet periods.
    """
    new_risk = clamp_risk(zone.risk_score + risk_delta)
    new_status = status_for_risk(new_risk)

    if new_status != zone.status or new_risk != zone.risk_score:
        logger.info(
            "Zone '%s' updated: risk %d -> %d, status %s -> %s",
            zone.name,
            zone.risk_score,
            new_risk,
            zone.status,
            new_status,
        )

    zone.risk_score = new_risk
    zone.status = new_status

    session.add(zone)
    session.commit()
    session.refresh(zone)
    return zone
