"""Rotinas de atmosfera e velocidade de voo."""

from __future__ import annotations

from math import sqrt

from .constants import STANDARD_SEA_LEVEL_PRESSURE_PA, STANDARD_SEA_LEVEL_TEMPERATURE_K
from .types import FlightCondition


def speed_of_sound(temperature: float, gamma: float, gas_constant: float) -> float:
    if temperature <= 0.0:
        raise ValueError(f"temperature deve ser positiva. Recebido: {temperature!r}")
    return sqrt(gamma * gas_constant * temperature)


def flight_speed(flight: FlightCondition) -> float:
    return flight.mach * speed_of_sound(flight.T_a, flight.gamma_air, flight.R)


def correct_mass_flow_for_ambient(mass_flow_ref: float, pressure_pa: float, temperature_k: float) -> float:
    if mass_flow_ref <= 0.0:
        raise ValueError(f"mass_flow_ref deve ser positivo. Recebido: {mass_flow_ref!r}")
    return mass_flow_ref * (STANDARD_SEA_LEVEL_TEMPERATURE_K / STANDARD_SEA_LEVEL_PRESSURE_PA) * (
        pressure_pa / temperature_k
    )


def isa_troposphere(altitude_m: float) -> tuple[float, float]:
    if altitude_m < 0.0:
        raise ValueError(f"altitude_m nao pode ser negativa. Recebido: {altitude_m!r}")
    lapse_rate = 0.0065
    g_over_r = 5.25588
    temperature = STANDARD_SEA_LEVEL_TEMPERATURE_K - lapse_rate * altitude_m
    pressure = STANDARD_SEA_LEVEL_PRESSURE_PA * (temperature / STANDARD_SEA_LEVEL_TEMPERATURE_K) ** g_over_r
    return temperature, pressure
