"""Correcoes fora do ponto de projeto."""

from __future__ import annotations

from dataclasses import replace
from typing import Callable, Dict

from .types import JetEngineDesignParams, OffDesignControls, TurbopropDesignParams


def _normalize_to_one(fn: Callable[..., float], x: float, *extra_args: float) -> float:
    base = fn(1.0, *extra_args)
    if base == 0.0:
        raise ValueError("A funcao de normalizacao retornou zero em x=1.")
    return fn(x, *extra_args) / base


def _poly_n1_from_n2_raw(x: float) -> float:
    return 1.4166 * x - 0.40478


def _poly_bypass_raw(x: float) -> float:
    return -0.83241 * x**2 + 0.38824 * x + 1.4263


def _poly_prf_raw(x: float, corrected_bypass_ratio: float) -> float:
    a_coeff = -0.00179 * corrected_bypass_ratio**2 + 0.00687 * corrected_bypass_ratio + 0.5
    c_coeff = 0.011 * corrected_bypass_ratio + 0.53782
    return a_coeff * x**2 - 0.043317 * x + c_coeff


def _poly_eta_f_raw(x: float) -> float:
    return -6.6663 * x**4 + 17.752 * x**3 - 17.469 * x**2 + 7.7181 * x - 0.32985


def _poly_prc_raw(x: float) -> float:
    return -6.0730 * x**3 + 14.821 * x**2 - 10.042 * x + 2.2915


def _poly_eta_c_raw(x: float) -> float:
    return -1.1234 * x**2 + 2.1097 * x + 0.018617


def _poly_t04_raw(x: float) -> float:
    return 0.81821 * x**2 - 0.22401 * x + 0.41842


def _poly_eta_b_raw(x: float) -> float:
    return 1.1630 * x**3 - 3.0851 * x**2 + 2.7312 * x + 0.19130


def _poly_eta_t_raw(x: float) -> float:
    return -0.067490 * x**2 + 0.25640 * x + 0.81153


def _poly_mass_flow_raw(x: float) -> float:
    return -6.6970 * x**3 + 17.001 * x**2 - 12.170 * x + 2.8717


def _poly_eta_pt_raw(x: float) -> float:
    return 19.062 * x**3 - 52.456 * x**2 + 47.887 * x - 13.489


def _poly_rexp_raw(x: float) -> float:
    return -18.063 * x**3 + 42.469 * x**2 - 31.480 * x + 8.0681


def corrected_n1_from_n2(n2: float) -> float:
    return _normalize_to_one(_poly_n1_from_n2_raw, n2)


def build_off_design_factors(params: JetEngineDesignParams, controls: OffDesignControls) -> Dict[str, float]:
    n2 = controls.N2
    n1 = controls.N1 if controls.N1 is not None else corrected_n1_from_n2(n2)

    factor_bypass = _normalize_to_one(_poly_bypass_raw, n1)
    bypass_ratio = params.bypass_ratio * factor_bypass
    factor_prf = _normalize_to_one(_poly_prf_raw, n1, bypass_ratio)

    factors = {
        "N1": n1,
        "factor_bypass_ratio": factor_bypass,
        "factor_pi_fan": factor_prf,
        "factor_eta_fan": _normalize_to_one(_poly_eta_f_raw, n1),
        "factor_pi_compressor": _normalize_to_one(_poly_prc_raw, n2),
        "factor_eta_compressor": _normalize_to_one(_poly_eta_c_raw, n2),
        "factor_T04": _normalize_to_one(_poly_t04_raw, n2),
        "factor_eta_burner": _normalize_to_one(_poly_eta_b_raw, n2),
        "factor_eta_turbine_compressor": _normalize_to_one(_poly_eta_t_raw, n1),
        "factor_eta_turbine_fan": _normalize_to_one(_poly_eta_t_raw, n2),
        "factor_mass_flow_total": _normalize_to_one(_poly_mass_flow_raw, n2),
    }
    factors.update(controls.correction_factors)
    return factors


def corrected_jet_design_params(params: JetEngineDesignParams, controls: OffDesignControls) -> JetEngineDesignParams:
    factors = build_off_design_factors(params, controls)
    eff = replace(
        params.efficiencies,
        eta_fan=params.efficiencies.eta_fan * factors["factor_eta_fan"],
        eta_compressor=params.efficiencies.eta_compressor * factors["factor_eta_compressor"],
        eta_burner=params.efficiencies.eta_burner * factors["factor_eta_burner"],
        eta_compressor_turbine=params.efficiencies.eta_compressor_turbine
        * factors["factor_eta_turbine_compressor"],
        eta_fan_turbine=params.efficiencies.eta_fan_turbine * factors["factor_eta_turbine_fan"],
    )

    mass_flow_total_ref = params.mass_flow_total_ref
    if mass_flow_total_ref is not None:
        mass_flow_total_ref = mass_flow_total_ref * factors["factor_mass_flow_total"]

    return replace(
        params,
        pi_fan=max(1.0, params.pi_fan * factors["factor_pi_fan"]),
        pi_compressor=max(1.0, params.pi_compressor * factors["factor_pi_compressor"]),
        bypass_ratio=max(0.0, params.bypass_ratio * factors["factor_bypass_ratio"]),
        T04=params.T04 * factors["factor_T04"],
        mass_flow_total_ref=mass_flow_total_ref,
        efficiencies=eff,
    )


def corrected_turboprop_design_params(
    params: TurbopropDesignParams, controls: OffDesignControls
) -> tuple[TurbopropDesignParams, Dict[str, float]]:
    n2 = controls.N2
    factors = {
        "factor_pi_compressor": _normalize_to_one(_poly_prc_raw, n2),
        "factor_eta_compressor": _normalize_to_one(_poly_eta_c_raw, n2),
        "factor_T04": _normalize_to_one(_poly_t04_raw, n2),
        "factor_eta_burner": _normalize_to_one(_poly_eta_b_raw, n2),
        "factor_eta_compressor_turbine": _normalize_to_one(_poly_eta_t_raw, corrected_n1_from_n2(n2)),
        "factor_mass_flow_air": _normalize_to_one(_poly_mass_flow_raw, n2),
        "factor_eta_free_turbine": _normalize_to_one(_poly_eta_pt_raw, n2),
        "factor_free_turbine_pressure_ratio": _normalize_to_one(_poly_rexp_raw, n2),
    }
    factors.update(controls.correction_factors)

    mass_flow_air_ref = params.mass_flow_air_ref
    if mass_flow_air_ref is not None:
        mass_flow_air_ref = mass_flow_air_ref * factors["factor_mass_flow_air"]

    eff = replace(
        params.efficiencies,
        eta_compressor=params.efficiencies.eta_compressor * factors["factor_eta_compressor"],
        eta_burner=params.efficiencies.eta_burner * factors["factor_eta_burner"],
        eta_compressor_turbine=params.efficiencies.eta_compressor_turbine
        * factors["factor_eta_compressor_turbine"],
        eta_free_turbine=params.efficiencies.eta_free_turbine * factors["factor_eta_free_turbine"],
        eta_gearbox=params.gearbox_efficiency * controls.gearbox_power_ratio,
        eta_propeller=controls.propeller_efficiency
        if controls.propeller_efficiency is not None
        else params.propeller_efficiency,
    )

    corrected = replace(
        params,
        pi_compressor=max(1.0, params.pi_compressor * factors["factor_pi_compressor"]),
        T04=params.T04 * factors["factor_T04"],
        mass_flow_air_ref=mass_flow_air_ref,
        free_turbine_pressure_ratio=max(
            1.0, params.free_turbine_pressure_ratio * factors["factor_free_turbine_pressure_ratio"]
        ),
        efficiencies=eff,
        gearbox_efficiency=eff.eta_gearbox,
        propeller_efficiency=eff.eta_propeller,
        propulsive_speed=controls.propulsive_speed if controls.propulsive_speed is not None else params.propulsive_speed,
    )
    return corrected, factors
