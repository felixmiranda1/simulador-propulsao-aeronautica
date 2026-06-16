"""Dataclasses de entrada para o simulador."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, Optional

from .constants import DEFAULT_AIR_GAMMA, DEFAULT_GAS_CONSTANT


def _check_positive(name: str, value: float) -> None:
    if value <= 0.0:
        raise ValueError(f"{name} deve ser positivo. Recebido: {value!r}")


def _check_efficiency(name: str, value: float) -> None:
    if not (0.0 < value <= 1.5):
        raise ValueError(f"{name} deve estar no intervalo fisico (0, 1.5]. Recebido: {value!r}")


@dataclass
class FlightCondition:
    mach: float
    T_a: float
    P_a: float
    gamma_air: float = DEFAULT_AIR_GAMMA
    R: float = DEFAULT_GAS_CONSTANT

    def __post_init__(self) -> None:
        if self.mach < 0.0:
            raise ValueError(f"mach nao pode ser negativo. Recebido: {self.mach!r}")
        _check_positive("T_a", self.T_a)
        _check_positive("P_a", self.P_a)
        _check_positive("gamma_air", self.gamma_air)
        _check_positive("R", self.R)


@dataclass
class ComponentEfficiencies:
    eta_inlet: float
    eta_fan: float = 1.0
    eta_compressor: float = 1.0
    eta_burner: float = 1.0
    eta_compressor_turbine: float = 1.0
    eta_fan_turbine: float = 1.0
    eta_hot_nozzle: float = 1.0
    eta_fan_nozzle: float = 1.0
    eta_free_turbine: float = 1.0
    eta_gearbox: float = 1.0
    eta_propeller: float = 1.0

    def __post_init__(self) -> None:
        for name, value in self.__dict__.items():
            _check_efficiency(name, value)


@dataclass
class GasProperties:
    gamma_inlet: float = 1.4
    gamma_fan: float = 1.4
    gamma_compressor: float = 1.37
    gamma_burner: float = 1.35
    gamma_compressor_turbine: float = 1.33
    gamma_fan_turbine: float = 1.33
    gamma_hot_nozzle: float = 1.36
    gamma_fan_nozzle: float = 1.4
    gamma_free_turbine: float = 1.33
    cp_burner: float = 1110.0
    cp_compressor: float = 1004.0
    cp_fan: float = 1004.0
    cp_turbine: float = 1110.0
    cp_free_turbine: float = 1110.0
    cp_free_turbine_isentropic: float = 1160.0
    fuel_lhv: float = 45_000_000.0
    R: float = DEFAULT_GAS_CONSTANT

    def __post_init__(self) -> None:
        for name, value in self.__dict__.items():
            _check_positive(name, value)


@dataclass
class JetEngineDesignParams:
    engine_type: str
    pi_fan: float = 1.0
    pi_compressor: float = 1.0
    bypass_ratio: float = 0.0
    T04: float = 1400.0
    afterburner_delta_T: float = 0.0
    mass_flow_total_ref: Optional[float] = None
    efficiencies: ComponentEfficiencies = field(default_factory=lambda: ComponentEfficiencies(eta_inlet=0.97))
    gas_properties: GasProperties = field(default_factory=GasProperties)
    burner_pressure_ratio: float = 1.0
    afterburner_pressure_ratio: float = 1.0

    def __post_init__(self) -> None:
        if self.engine_type not in {"turbofan", "turbojet", "ramjet"}:
            raise ValueError(f"engine_type invalido: {self.engine_type!r}")
        _check_positive("pi_fan", self.pi_fan)
        _check_positive("pi_compressor", self.pi_compressor)
        if self.bypass_ratio < 0.0:
            raise ValueError(f"bypass_ratio nao pode ser negativo. Recebido: {self.bypass_ratio!r}")
        _check_positive("T04", self.T04)
        _check_positive("burner_pressure_ratio", self.burner_pressure_ratio)
        _check_positive("afterburner_pressure_ratio", self.afterburner_pressure_ratio)
        if self.afterburner_delta_T < 0.0:
            raise ValueError(
                f"afterburner_delta_T nao pode ser negativo. Recebido: {self.afterburner_delta_T!r}"
            )
        if self.mass_flow_total_ref is not None:
            _check_positive("mass_flow_total_ref", self.mass_flow_total_ref)


@dataclass
class TurbopropDesignParams:
    pi_compressor: float
    T04: float
    mass_flow_air_ref: Optional[float]
    free_turbine_pressure_ratio: float
    gearbox_efficiency: float
    propeller_efficiency: float
    efficiencies: ComponentEfficiencies
    gas_properties: GasProperties
    burner_pressure_ratio: float = 1.0
    propulsive_speed: Optional[float] = None

    def __post_init__(self) -> None:
        _check_positive("pi_compressor", self.pi_compressor)
        _check_positive("T04", self.T04)
        if self.mass_flow_air_ref is not None:
            _check_positive("mass_flow_air_ref", self.mass_flow_air_ref)
        _check_positive("free_turbine_pressure_ratio", self.free_turbine_pressure_ratio)
        _check_efficiency("gearbox_efficiency", self.gearbox_efficiency)
        _check_efficiency("propeller_efficiency", self.propeller_efficiency)
        _check_positive("burner_pressure_ratio", self.burner_pressure_ratio)
        if self.propulsive_speed is not None:
            _check_positive("propulsive_speed", self.propulsive_speed)


@dataclass
class OffDesignControls:
    N2: float
    N1: Optional[float] = None
    correction_factors: Dict[str, float] = field(default_factory=dict)
    reference_result: Optional[dict] = None
    gearbox_power_ratio: float = 1.0
    propeller_efficiency: Optional[float] = None
    propulsive_speed: Optional[float] = None

    def __post_init__(self) -> None:
        if self.N2 <= 0.0 or self.N2 > 1.2:
            raise ValueError(f"N2 deve estar em (0, 1.2]. Recebido: {self.N2!r}")
        if self.N1 is not None and (self.N1 <= 0.0 or self.N1 > 1.2):
            raise ValueError(f"N1 deve estar em (0, 1.2]. Recebido: {self.N1!r}")
        _check_positive("gearbox_power_ratio", self.gearbox_power_ratio)
        if self.propeller_efficiency is not None:
            _check_efficiency("propeller_efficiency", self.propeller_efficiency)
        if self.propulsive_speed is not None:
            _check_positive("propulsive_speed", self.propulsive_speed)
