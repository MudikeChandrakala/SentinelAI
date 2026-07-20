"""
Simulation engine.

Background asyncio loop that, every 3 seconds, generates a sensor reading
per zone, runs it through the scenario engine, persists any resulting
alerts/incidents/permits, updates zone risk/status, and broadcasts the
full tick payload over the `/ws/live` WebSocket channel.

No AI, no LangGraph, no Gemini — pure scripted infrastructure, as intended
for this sprint.
"""

import asyncio
from datetime import datetime

from sqlmodel import Session, select

from app.core.logger import get_logger
from app.database.connection import get_session_context
from app.models.alert import Alert
from app.models.incident import Incident
from app.models.permit import Permit
from app.models.sensor_reading import SensorReading
from app.models.zone import Zone
from app.services.zone_service import update_zone_risk
from app.simulation.scenario_engine import ScenarioEvent, evaluate_zone
from app.simulation.sensor_generator import generate_reading
from app.websocket.manager import manager

logger = get_logger(__name__)

TICK_INTERVAL_SECONDS = 3
RISK_DECAY_PER_TICK = 2  # natural risk decay toward baseline when no event fires

_simulation_task: asyncio.Task | None = None


async def start_simulation_loop() -> None:
    """Start the background simulation loop as an asyncio task.

    Safe to call once at application startup; stores the task so
    `stop_simulation_loop` can cancel it cleanly on shutdown.
    """
    global _simulation_task
    if _simulation_task is not None:
        logger.warning("Simulation loop already running; skipping duplicate start.")
        return

    logger.info("Starting SentinelAI simulation loop (tick every %ds).", TICK_INTERVAL_SECONDS)
    _simulation_task = asyncio.create_task(_run_loop())


async def stop_simulation_loop() -> None:
    """Cancel the background simulation loop task, if running."""
    global _simulation_task
    if _simulation_task is None:
        return

    logger.info("Stopping SentinelAI simulation loop.")
    _simulation_task.cancel()
    try:
        await _simulation_task
    except asyncio.CancelledError:
        pass
    _simulation_task = None


async def _run_loop() -> None:
    """Main loop body: sleep, tick, repeat, until cancelled."""
    try:
        while True:
            await asyncio.sleep(TICK_INTERVAL_SECONDS)
            try:
                await _run_tick()
            except Exception:  # noqa: BLE001
                logger.exception("Simulation tick failed; continuing loop.")
    except asyncio.CancelledError:
        logger.info("Simulation loop cancelled.")
        raise


async def _run_tick() -> None:
    """Run a single simulation tick across all zones and broadcast results."""
    logger.info("Simulation tick starting.")

    with get_session_context() as session:
        zones = list(session.exec(select(Zone)).all())

        tick_readings: list[dict] = []
        tick_alerts: list[dict] = []
        tick_incidents: list[dict] = []
        tick_zones: list[dict] = []

        for zone in zones:
            reading = generate_reading()
            logger.info(
                "Generated sensor values for zone '%s': temp=%.1f gas=%.1f smoke=%.1f pressure=%.1f%s",
                zone.name,
                reading.temperature,
                reading.gas,
                reading.smoke,
                reading.pressure,
                f" (spiked: {', '.join(reading.spiked_sensors)})" if reading.spiked_sensors else "",
            )

            sensor_row = SensorReading(
                zone_id=zone.id,
                temperature=reading.temperature,
                gas=reading.gas,
                smoke=reading.smoke,
                pressure=reading.pressure,
            )
            session.add(sensor_row)
            session.commit()
            session.refresh(sensor_row)
            logger.info("Database write: SensorReading id=%s zone='%s'.", sensor_row.id, zone.name)

            tick_readings.append(
                {
                    "id": sensor_row.id,
                    "zone_id": zone.id,
                    "zone_name": zone.name,
                    "temperature": sensor_row.temperature,
                    "gas": sensor_row.gas,
                    "smoke": sensor_row.smoke,
                    "pressure": sensor_row.pressure,
                    "timestamp": sensor_row.timestamp.isoformat(),
                }
            )

            event = evaluate_zone(zone, sensor_row)

            if event is not None:
                logger.info("Generated event '%s' for zone '%s'.", event.name, zone.name)
                alert_payload, incident_payload = _apply_event(session, zone, event)
                tick_alerts.append(alert_payload)
                if incident_payload is not None:
                    tick_incidents.append(incident_payload)
                updated_zone = update_zone_risk(session, zone, event.risk_delta)
            else:
                updated_zone = update_zone_risk(session, zone, -RISK_DECAY_PER_TICK)

            tick_zones.append(
                {
                    "id": updated_zone.id,
                    "name": updated_zone.name,
                    "latitude": updated_zone.latitude,
                    "longitude": updated_zone.longitude,
                    "status": updated_zone.status,
                    "risk_score": updated_zone.risk_score,
                }
            )

        payload = {
            "type": "simulation_tick",
            "timestamp": datetime.utcnow().isoformat(),
            "zones": tick_zones,
            "readings": tick_readings,
            "alerts": tick_alerts,
            "incidents": tick_incidents,
        }

    await manager.broadcast(payload)
    logger.info(
        "Simulation tick complete. Broadcast sent: %d zones, %d alerts, %d incidents.",
        len(tick_zones),
        len(tick_alerts),
        len(tick_incidents),
    )


def _apply_event(session: Session, zone: Zone, event: ScenarioEvent) -> tuple[dict, dict | None]:
    """Persist the Alert (always) and Incident/Permit (conditionally) for a
    triggered scenario event, returning their broadcast-ready payloads."""
    alert = Alert(
        zone_id=zone.id,
        title=event.title,
        description=event.description,
        severity=event.severity,
        status="Active",
    )
    session.add(alert)
    session.commit()
    session.refresh(alert)
    logger.info("Created alert '%s' for zone '%s' (id=%s).", alert.title, zone.name, alert.id)

    incident_payload = None
    if event.create_incident:
        incident = Incident(
            zone_id=zone.id,
            title=event.title,
            description=event.description,
            severity=event.severity,
            status="Open",
        )
        session.add(incident)
        session.commit()
        session.refresh(incident)
        logger.info("Created incident '%s' for zone '%s' (id=%s).", incident.title, zone.name, incident.id)
        incident_payload = {
            "id": incident.id,
            "zone_id": incident.zone_id,
            "zone_name": zone.name,
            "title": incident.title,
            "description": incident.description,
            "severity": incident.severity,
            "status": incident.status,
            "created_at": incident.created_at.isoformat(),
        }

    if event.create_permit:
        permit = Permit(
            zone_id=zone.id,
            permit_type=event.permit_type or "Hot Work",
            active=True,
            worker_name=event.worker_name or "Unknown",
        )
        session.add(permit)
        session.commit()
        logger.info("Created permit '%s' for zone '%s'.", permit.permit_type, zone.name)

    alert_payload = {
        "id": alert.id,
        "zone_id": alert.zone_id,
        "zone_name": zone.name,
        "title": alert.title,
        "description": alert.description,
        "severity": alert.severity,
        "status": alert.status,
        "created_at": alert.created_at.isoformat(),
    }

    return alert_payload, incident_payload
