"""
Scenario engine.

Given a zone and its freshly generated sensor reading, decides whether a
safety scenario is triggered this tick (Gas Leak, High Temperature, Smoke,
Hot Work Permit, Worker without PPE). This module contains no AI — purely
randomized, threshold-aware rule logic — by design for this sprint.
"""

import random
from dataclasses import dataclass
from typing import Optional

from app.core.logger import get_logger
from app.models.sensor_reading import SensorReading
from app.models.zone import Zone

logger = get_logger(__name__)

# Baseline chance (per zone, per tick) that a random scenario fires,
# independent of sensor readings (covers permit / PPE scenarios that have
# no direct sensor signal).
BASELINE_EVENT_CHANCE = 0.06

# Sensor thresholds above which a matching scenario becomes much more
# likely to fire this tick (these align with the "abnormal spike" ranges
# produced by the simulation engine).
GAS_LEAK_THRESHOLD = 25
HIGH_TEMPERATURE_THRESHOLD = 35
SMOKE_THRESHOLD = 8

SENSOR_TRIGGER_CHANCE = 0.65


@dataclass
class ScenarioEvent:
    """Represents a single triggered safety scenario."""

    name: str
    title: str
    description: str
    severity: str  # "Warning" | "Critical"
    risk_delta: int
    create_incident: bool
    create_permit: bool = False
    permit_type: Optional[str] = None
    worker_name: Optional[str] = None


_PPE_WORKER_NAMES = [
    "R. Kumar",
    "S. Patel",
    "A. Reddy",
    "M. Singh",
    "K. Rao",
    "V. Sharma",
]

_HOT_WORK_TYPES = ["Hot Work", "Welding", "Cutting"]


def evaluate_zone(zone: Zone, reading: SensorReading) -> Optional[ScenarioEvent]:
    """Decide whether a scenario fires for this zone this tick.

    Sensor-driven scenarios (gas leak, high temperature, smoke) are checked
    first and weighted toward firing when the corresponding sensor value is
    abnormally high. If none of those fire, a small baseline chance covers
    scenarios unrelated to the sensor payload (hot work permit issues,
    worker PPE violations).
    """
    if reading.gas >= GAS_LEAK_THRESHOLD and random.random() < SENSOR_TRIGGER_CHANCE:
        return _gas_leak_event(zone, reading)

    if reading.temperature >= HIGH_TEMPERATURE_THRESHOLD and random.random() < SENSOR_TRIGGER_CHANCE:
        return _high_temperature_event(zone, reading)

    if reading.smoke >= SMOKE_THRESHOLD and random.random() < SENSOR_TRIGGER_CHANCE:
        return _smoke_event(zone, reading)

    if random.random() < BASELINE_EVENT_CHANCE:
        return random.choice(
            [
                _hot_work_permit_event(zone),
                _ppe_violation_event(zone),
            ]
        )

    return None


def _gas_leak_event(zone: Zone, reading: SensorReading) -> ScenarioEvent:
    return ScenarioEvent(
        name="gas_leak",
        title="Gas Leak Detected",
        description=(
            f"Gas concentration reached {reading.gas:.1f} ppm in {zone.name}, "
            "exceeding the safe operating threshold."
        ),
        severity="Critical",
        risk_delta=30,
        create_incident=True,
    )


def _high_temperature_event(zone: Zone, reading: SensorReading) -> ScenarioEvent:
    return ScenarioEvent(
        name="high_temperature",
        title="High Temperature Warning",
        description=(
            f"Temperature reached {reading.temperature:.1f}°C in {zone.name}, "
            "above the normal operating range."
        ),
        severity="Warning",
        risk_delta=15,
        create_incident=False,
    )


def _smoke_event(zone: Zone, reading: SensorReading) -> ScenarioEvent:
    return ScenarioEvent(
        name="smoke_detected",
        title="Smoke Detected",
        description=(
            f"Smoke levels reached {reading.smoke:.1f} in {zone.name}, "
            "indicating a possible fire risk."
        ),
        severity="Critical",
        risk_delta=25,
        create_incident=True,
    )


def _hot_work_permit_event(zone: Zone) -> ScenarioEvent:
    worker = random.choice(_PPE_WORKER_NAMES)
    permit_type = random.choice(_HOT_WORK_TYPES)
    return ScenarioEvent(
        name="hot_work_permit",
        title="Hot Work Permit Activated",
        description=(
            f"{permit_type} permit opened for {worker} in {zone.name}. "
            "Elevated ignition risk while active."
        ),
        severity="Warning",
        risk_delta=12,
        create_incident=False,
        create_permit=True,
        permit_type=permit_type,
        worker_name=worker,
    )


def _ppe_violation_event(zone: Zone) -> ScenarioEvent:
    worker = random.choice(_PPE_WORKER_NAMES)
    return ScenarioEvent(
        name="ppe_violation",
        title="Worker Without PPE Detected",
        description=(
            f"Simulated vision check flagged {worker} in {zone.name} "
            "without required personal protective equipment."
        ),
        severity="Warning",
        risk_delta=10,
        create_incident=False,
    )
