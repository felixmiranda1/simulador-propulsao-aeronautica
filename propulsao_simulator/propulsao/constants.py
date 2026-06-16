"""Constantes fisicas e conversoes de unidades."""

STANDARD_SEA_LEVEL_TEMPERATURE_K = 288.15
STANDARD_SEA_LEVEL_PRESSURE_PA = 101_300.0
DEFAULT_AIR_GAMMA = 1.4
DEFAULT_GAS_CONSTANT = 288.3
G0 = 9.80665


def kpa_to_pa(value: float) -> float:
    return value * 1_000.0


def pa_to_kpa(value: float) -> float:
    return value / 1_000.0


def kjkg_to_jkg(value: float) -> float:
    return value * 1_000.0


def jkg_to_kjkg(value: float) -> float:
    return value / 1_000.0


def kw_to_w(value: float) -> float:
    return value * 1_000.0


def w_to_kw(value: float) -> float:
    return value / 1_000.0
