"""
Data service — read-side query helpers backing the REST API routers.

Keeps SQL/query logic out of the routers themselves, per the project's
separation-of-concerns rule (no business logic in presentation modules).
"""

from sqlmodel import Session, func, select

from app.models.alert import Alert
from app.models.incident import Incident
from app.models.sensor_reading import SensorReading
from app.models.zone import Zone


def get_dashboard_summary(session: Session) -> dict:
    """Compute the aggregate dashboard summary payload."""
    zones = list(session.exec(select(Zone).order_by(Zone.name)).all())

    total_zones = len(zones)
    overall_risk = round(sum(z.risk_score for z in zones) / total_zones, 2) if total_zones else 0.0

    active_alerts = session.exec(
        select(func.count()).select_from(Alert).where(Alert.status == "Active")
    ).one()

    active_incidents = session.exec(
        select(func.count()).select_from(Incident).where(Incident.status == "Open")
    ).one()

    return {
        "overall_risk": overall_risk,
        "total_zones": total_zones,
        "active_alerts": active_alerts,
        "active_incidents": active_incidents,
        "zones": zones,
    }


def get_latest_sensor_readings(session: Session) -> list[dict]:
    """Return the single most recent SensorReading per zone, newest first,
    with the owning zone's name attached for convenient display."""
    zones = {zone.id: zone.name for zone in session.exec(select(Zone)).all()}

    results: list[dict] = []
    for zone_id in zones:
        latest = session.exec(
            select(SensorReading)
            .where(SensorReading.zone_id == zone_id)
            .order_by(SensorReading.timestamp.desc())
            .limit(1)
        ).first()
        if latest:
            results.append(_reading_with_zone_name(latest, zones.get(zone_id)))

    results.sort(key=lambda r: r["timestamp"], reverse=True)
    return results


def get_all_alerts(session: Session) -> list[dict]:
    """Return all alerts, newest first, with zone names attached."""
    zones = {zone.id: zone.name for zone in session.exec(select(Zone)).all()}
    alerts = session.exec(select(Alert).order_by(Alert.created_at.desc())).all()
    return [_alert_with_zone_name(alert, zones.get(alert.zone_id)) for alert in alerts]


def get_all_incidents(session: Session) -> list[dict]:
    """Return all incidents, newest first, with zone names attached."""
    zones = {zone.id: zone.name for zone in session.exec(select(Zone)).all()}
    incidents = session.exec(select(Incident).order_by(Incident.created_at.desc())).all()
    return [_incident_with_zone_name(incident, zones.get(incident.zone_id)) for incident in incidents]


def _reading_with_zone_name(reading: SensorReading, zone_name: str | None) -> dict:
    return {
        "id": reading.id,
        "zone_id": reading.zone_id,
        "zone_name": zone_name,
        "temperature": reading.temperature,
        "gas": reading.gas,
        "smoke": reading.smoke,
        "pressure": reading.pressure,
        "timestamp": reading.timestamp,
    }


def _alert_with_zone_name(alert: Alert, zone_name: str | None) -> dict:
    return {
        "id": alert.id,
        "zone_id": alert.zone_id,
        "zone_name": zone_name,
        "title": alert.title,
        "description": alert.description,
        "severity": alert.severity,
        "status": alert.status,
        "created_at": alert.created_at,
    }


def _incident_with_zone_name(incident: Incident, zone_name: str | None) -> dict:
    return {
        "id": incident.id,
        "zone_id": incident.zone_id,
        "zone_name": zone_name,
        "title": incident.title,
        "description": incident.description,
        "severity": incident.severity,
        "status": incident.status,
        "created_at": incident.created_at,
    }
