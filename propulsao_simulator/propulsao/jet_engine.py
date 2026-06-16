"""Simulacao de motores a jato."""

from __future__ import annotations

from copy import deepcopy
from typing import Iterable

from .atmosphere import correct_mass_flow_for_ambient, flight_speed
from .components import (
    afterburner,
    combustor,
    compressor,
    compressor_turbine,
    fan,
    fan_nozzle,
    fan_turbine,
    hot_nozzle,
    inlet,
)
from .off_design import build_off_design_factors, corrected_jet_design_params
from .types import FlightCondition, JetEngineDesignParams, OffDesignControls


def _tabularize(rows: list[dict]):
    try:
        import pandas as pd
    except ModuleNotFoundError:
        return rows
    return pd.DataFrame(rows)


def _validate_engine_topology(params: JetEngineDesignParams) -> None:
    if params.engine_type == "turbofan":
        if not (params.bypass_ratio > 0.0 and params.pi_fan > 1.0 and params.pi_compressor > 1.0):
            raise ValueError("Turbofan exige bypass_ratio > 0, pi_fan > 1 e pi_compressor > 1.")
    elif params.engine_type == "turbojet":
        if not (params.bypass_ratio == 0.0 and params.pi_fan == 1.0 and params.pi_compressor > 1.0):
            raise ValueError("Turbojet exige bypass_ratio = 0, pi_fan = 1 e pi_compressor > 1.")
    elif params.engine_type == "ramjet":
        if not (params.bypass_ratio == 0.0 and params.pi_fan == 1.0 and params.pi_compressor == 1.0):
            raise ValueError("Ramjet exige bypass_ratio = 0, pi_fan = 1 e pi_compressor = 1.")


def _states_template() -> dict:
    return {
        "0": {},
        "02": {},
        "08": {},
        "03": {},
        "04": {},
        "045": {},
        "05": {},
        "06": {},
    }


def simulate_jet_engine_design(params: JetEngineDesignParams, flight: FlightCondition) -> dict:
    _validate_engine_topology(params)
    gp = params.gas_properties
    eff = params.efficiencies
    u0 = flight_speed(flight)

    inlet_result = inlet(flight.mach, flight.T_a, flight.P_a, eff.eta_inlet, gp.gamma_inlet)
    fan_result = fan(inlet_result["T02"], inlet_result["P02"], params.pi_fan, eff.eta_fan, gp.gamma_fan)
    fan_nozzle_result = fan_nozzle(
        fan_result["T08"],
        fan_result["P08"],
        flight.P_a,
        eff.eta_fan_nozzle,
        gp.gamma_fan_nozzle,
        gp.R,
    )
    compressor_result = compressor(
        fan_result["T08"],
        fan_result["P08"],
        params.pi_compressor,
        eff.eta_compressor,
        gp.gamma_compressor,
    )
    combustor_result = combustor(
        compressor_result["T03"],
        compressor_result["P03"],
        params.T04,
        gp.cp_burner,
        eff.eta_burner,
        gp.fuel_lhv,
        params.burner_pressure_ratio,
    )
    compressor_turbine_result = compressor_turbine(
        combustor_result["T04"],
        combustor_result["P04"],
        combustor_result["f_main"],
        compressor_result["compressor_work"],
        gp.cp_compressor,
        gp.cp_turbine,
        eff.eta_compressor_turbine,
        gp.gamma_compressor_turbine,
    )
    fan_turbine_result = fan_turbine(
        compressor_turbine_result["T045"],
        compressor_turbine_result["P045"],
        combustor_result["f_main"],
        fan_result["fan_work"],
        params.bypass_ratio,
        gp.cp_fan,
        gp.cp_turbine,
        eff.eta_fan_turbine,
        gp.gamma_fan_turbine,
    )
    afterburner_result = afterburner(
        fan_turbine_result["T05"],
        fan_turbine_result["P05"],
        params.afterburner_delta_T,
        gp.cp_turbine,
        eff.eta_burner,
        gp.fuel_lhv,
        params.afterburner_pressure_ratio,
    )
    hot_nozzle_result = hot_nozzle(
        afterburner_result["T06"],
        afterburner_result["P06"],
        flight.P_a,
        eff.eta_hot_nozzle,
        gp.gamma_hot_nozzle,
        gp.R,
    )

    f_total = combustor_result["f_main"] + afterburner_result["f_ab"]
    hot_specific = (1.0 + f_total) * hot_nozzle_result["u_s"] - u0
    cold_specific = params.bypass_ratio * (fan_nozzle_result["u_f"] - u0)
    specific_thrust = hot_specific + cold_specific
    tsfc = f_total / specific_thrust if specific_thrust > 0.0 else float("inf")

    total_mass_flow = None
    core_air_flow = None
    bypass_air_flow = None
    thrust = None
    fuel_flow = None
    if params.mass_flow_total_ref is not None:
        total_mass_flow = correct_mass_flow_for_ambient(params.mass_flow_total_ref, flight.P_a, flight.T_a)
        core_air_flow = total_mass_flow / (1.0 + params.bypass_ratio)
        bypass_air_flow = params.bypass_ratio * core_air_flow
        thrust = core_air_flow * specific_thrust
        fuel_flow = f_total * core_air_flow

    states = _states_template()
    states["0"] = {"T": flight.T_a, "P": flight.P_a}
    states["02"] = {"T": inlet_result["T02"], "P": inlet_result["P02"]}
    states["08"] = {"T": fan_result["T08"], "P": fan_result["P08"]}
    states["03"] = {"T": compressor_result["T03"], "P": compressor_result["P03"]}
    states["04"] = {"T": combustor_result["T04"], "P": combustor_result["P04"]}
    states["045"] = {"T": compressor_turbine_result["T045"], "P": compressor_turbine_result["P045"]}
    states["05"] = {"T": fan_turbine_result["T05"], "P": fan_turbine_result["P05"]}
    states["06"] = {"T": afterburner_result["T06"], "P": afterburner_result["P06"]}

    summary = {
        "engine_type": params.engine_type,
        "flight_speed": u0,
        "T02": inlet_result["T02"],
        "P02": inlet_result["P02"],
        "T08": fan_result["T08"],
        "P08": fan_result["P08"],
        "fan_nozzle_exit_velocity": fan_nozzle_result["u_f"],
        "T03": compressor_result["T03"],
        "P03": compressor_result["P03"],
        "T04": combustor_result["T04"],
        "P04": combustor_result["P04"],
        "fuel_air_ratio": combustor_result["f_main"],
        "T045": compressor_turbine_result["T045"],
        "P045": compressor_turbine_result["P045"],
        "T05": fan_turbine_result["T05"],
        "P05": fan_turbine_result["P05"],
        "T06": afterburner_result["T06"],
        "P06": afterburner_result["P06"],
        "hot_nozzle_exit_velocity": hot_nozzle_result["u_s"],
        "specific_thrust": specific_thrust,
        "TSFC": tsfc,
        "total_thrust": thrust,
        "fuel_flow": fuel_flow,
        "core_air_flow": core_air_flow,
        "bypass_air_flow": bypass_air_flow,
        "total_mass_flow": total_mass_flow,
    }
    performance = {
        "specific_thrust": specific_thrust,
        "TSFC": tsfc,
        "thrust": thrust,
        "fuel_flow": fuel_flow,
        "hot_specific_thrust_component": hot_specific,
        "cold_specific_thrust_component": cold_specific,
    }
    intermediate = {
        "inlet": inlet_result,
        "fan": fan_result,
        "fan_nozzle": fan_nozzle_result,
        "compressor": compressor_result,
        "combustor": combustor_result,
        "compressor_turbine": compressor_turbine_result,
        "fan_turbine": fan_turbine_result,
        "afterburner": afterburner_result,
        "hot_nozzle": hot_nozzle_result,
    }
    return {
        "summary": summary,
        "states": states,
        "performance": performance,
        "intermediate": intermediate,
    }


def _normalize_performance(result: dict, reference: dict | None) -> dict:
    if reference is None:
        return {}
    performance = {}
    for key in ("specific_thrust", "TSFC", "thrust", "fuel_flow"):
        ref_value = reference.get("performance", {}).get(key)
        value = result.get("performance", {}).get(key)
        if ref_value in (None, 0):
            performance[f"{key}_normalized"] = None
        else:
            performance[f"{key}_normalized"] = value / ref_value
    return performance


def simulate_jet_engine_off_design(
    params_design: JetEngineDesignParams, flight: FlightCondition, controls: OffDesignControls
) -> dict:
    corrected_params = corrected_jet_design_params(params_design, controls)
    factors = build_off_design_factors(params_design, controls)
    result = simulate_jet_engine_design(corrected_params, flight)
    result["off_design"] = {
        "controls": deepcopy(controls.__dict__),
        "factors": factors,
        "corrected_params": corrected_params,
        "normalized_performance": _normalize_performance(result, controls.reference_result),
    }
    return result


def sweep_N2_jet_engine(params: JetEngineDesignParams, flight: FlightCondition, N2_values: Iterable[float]):
    reference = simulate_jet_engine_off_design(params, flight, OffDesignControls(N2=1.0))
    rows = []
    for n2 in N2_values:
        result = simulate_jet_engine_off_design(
            params, flight, OffDesignControls(N2=n2, reference_result=reference)
        )
        row = {
            "N2": n2,
            "N1": result["off_design"]["factors"]["N1"],
            "specific_thrust": result["performance"]["specific_thrust"],
            "TSFC": result["performance"]["TSFC"],
            "thrust": result["performance"]["thrust"],
            "fuel_flow": result["performance"]["fuel_flow"],
        }
        row.update(result["off_design"]["normalized_performance"])
        rows.append(row)
    return _tabularize(rows)
