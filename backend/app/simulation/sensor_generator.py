"""
Sensor value generator.

Produces realistic sensor readings within normal operating ranges, with an
occasional randomized abnormal spike per sensor to drive scenario
detection. No AI — pure randomized numeric generation.
"""

import random
from dataclasses import dataclass

# Normal operating ranges.
TEMPERATURE_RANGE = (20.0, 35.0)
GAS_RANGE = (5.0, 25.0)
SMOKE_RANGE = (0.0, 8.0)
PRESSURE_RANGE = (950.0, 1020.0)

# Abnormal spike ranges, used when a spike is rolled for a given sensor.
TEMPERATURE_SPIKE_RANGE = (36.0, 55.0)
GAS_SPIKE_RANGE = (26.0, 60.0)
SMOKE_SPIKE_RANGE = (8.5, 20.0)
PRESSURE_SPIKE_RANGE = (900.0, 949.0)

# Chance that any individual sensor rolls an abnormal spike this tick.
SPIKE_CHANCE = 0.12


@dataclass
class GeneratedReading:
    """A freshly generated set of sensor values for one zone/tick."""

    temperature: float
    gas: float
    smoke: float
    pressure: float
    spiked_sensors: list[str]


def _value_for(range_normal: tuple[float, float], range_spike: tuple[float, float], name: str, spiked: list[str]) -> float:
    if random.random() < SPIKE_CHANCE:
        spiked.append(name)
        return round(random.uniform(*range_spike), 2)
    return round(random.uniform(*range_normal), 2)


def generate_reading() -> GeneratedReading:
    """Generate one set of sensor values, occasionally spiking a sensor
    into its abnormal range to drive downstream scenario detection."""
    spiked: list[str] = []

    temperature = _value_for(TEMPERATURE_RANGE, TEMPERATURE_SPIKE_RANGE, "temperature", spiked)
    gas = _value_for(GAS_RANGE, GAS_SPIKE_RANGE, "gas", spiked)
    smoke = _value_for(SMOKE_RANGE, SMOKE_SPIKE_RANGE, "smoke", spiked)
    pressure = _value_for(PRESSURE_RANGE, PRESSURE_SPIKE_RANGE, "pressure", spiked)

    return GeneratedReading(
        temperature=temperature,
        gas=gas,
        smoke=smoke,
        pressure=pressure,
        spiked_sensors=spiked,
    )
