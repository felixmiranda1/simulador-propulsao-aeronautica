"""Relacoes termodinamicas basicas."""

from __future__ import annotations

from math import sqrt


def stagnation_temperature(temperature: float, mach: float, gamma: float) -> float:
    return temperature * (1.0 + ((gamma - 1.0) / 2.0) * mach**2)


def inlet_stagnation_pressure(pressure: float, T0: float, T: float, eta_inlet: float, gamma: float) -> float:
    return pressure * (1.0 + eta_inlet * ((T0 / T) - 1.0)) ** (gamma / (gamma - 1.0))


def compressor_exit_temperature(T_in: float, pressure_ratio: float, eta: float, gamma: float) -> float:
    return T_in * (1.0 + (pressure_ratio ** ((gamma - 1.0) / gamma) - 1.0) / eta)


def compressor_exit_pressure(P_in: float, pressure_ratio: float) -> float:
    return P_in * pressure_ratio


def combustor_fuel_air_ratio(
    T03: float,
    T04: float,
    cp_burner: float,
    eta_burner: float,
    fuel_lhv: float,
) -> float:
    denominator = eta_burner * fuel_lhv - cp_burner * T04
    if denominator <= 0.0:
        raise ValueError(
            "O denominador do calculo de combustivel/ar ficou nao positivo. "
            "Verifique T04, cp_burner, eta_burner e fuel_lhv."
        )
    f = cp_burner * (T04 - T03) / denominator
    if f < 0.0:
        raise ValueError(f"Razao combustivel/ar negativa calculada: {f!r}")
    return f


def turbine_exit_pressure_from_actual_temperature(
    P_in: float, T_in: float, T_out: float, eta_turbine: float, gamma: float
) -> float:
    if T_out > T_in:
        raise ValueError(f"T_out nao pode ser maior que T_in em uma turbina. Recebido: {T_out!r} > {T_in!r}")
    base = 1.0 - (1.0 / eta_turbine) * (1.0 - T_out / T_in)
    if base <= 0.0:
        raise ValueError(
            "A base da relacao de pressao da turbina ficou nao positiva. "
            "Verifique o balanco de trabalho e a eficiencia da turbina."
        )
    return P_in * base ** (gamma / (gamma - 1.0))


def nozzle_exit_velocity(
    Tt_in: float,
    Pt_in: float,
    P_ambient: float,
    eta_nozzle: float,
    gamma: float,
    gas_constant: float,
) -> float:
    if Pt_in <= P_ambient:
        return 0.0
    pressure_term = 1.0 - (P_ambient / Pt_in) ** ((gamma - 1.0) / gamma)
    pressure_term = max(0.0, pressure_term)
    factor = 2.0 * eta_nozzle * (gamma / (gamma - 1.0)) * gas_constant * Tt_in
    return sqrt(max(0.0, factor * pressure_term))
