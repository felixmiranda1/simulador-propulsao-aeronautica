"""Simulacao de motores turbo-helice."""

from __future__ import annotations

from typing import Iterable

from .atmosphere import correct_mass_flow_for_ambient, flight_speed
from .components import (
    combustor,
    compressor,
    compressor_turbine,
    free_turbine,
    hot_nozzle,
    inlet,
    propeller_and_gearbox,
)
from .off_design import corrected_turboprop_design_params
from .types import FlightCondition, OffDesignControls, TurbopropDesignParams


def _tabularize(rows: list[dict]):
    try:
        import pandas as pd
    except ModuleNotFoundError:
        return rows
    return pd.DataFrame(rows)


def simulate_turboprop_design(params: TurbopropDesignParams, flight: FlightCondition) -> dict:
    gp = params.gas_properties
    eff = params.efficiencies
    u0 = flight_speed(flight)

    inlet_result = inlet(flight.mach, flight.T_a, flight.P_a, eff.eta_inlet, gp.gamma_inlet)
    compressor_result = compressor(
        inlet_result["T02"],
        inlet_result["P02"],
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

    mass_flow_air = None
    if params.mass_flow_air_ref is not None:
        mass_flow_air = correct_mass_flow_for_ambient(params.mass_flow_air_ref, flight.P_a, flight.T_a)

    free_turbine_result = None
    nozzle_result = None
    gearbox_result = None
    fuel_flow = None
    nozzle_thrust = None
    total_thrust = None
    bsfc = None
    ebsfc = None
    tsfc = None

    if mass_flow_air is not None:
        free_turbine_result = free_turbine(
            compressor_turbine_result["T045"],
            compressor_turbine_result["P045"],
            params.free_turbine_pressure_ratio,
            eff.eta_free_turbine,
            gp.gamma_free_turbine,
            gp.cp_free_turbine,
            gp.cp_free_turbine_isentropic,
            mass_flow_air,
            combustor_result["f_main"],
        )
        nozzle_result = hot_nozzle(
            free_turbine_result["T06"],
            free_turbine_result["P06"],
            flight.P_a,
            eff.eta_hot_nozzle,
            gp.gamma_hot_nozzle,
            gp.R,
        )
        nozzle_thrust = mass_flow_air * ((1.0 + combustor_result["f_main"]) * nozzle_result["u_s"] - u0)
        gearbox_result = propeller_and_gearbox(
            free_turbine_result["thermodynamic_power"],
            params.gearbox_efficiency,
            params.propeller_efficiency,
            u0,
            params.propulsive_speed,
        )
        total_thrust = gearbox_result["propeller_thrust"] + nozzle_thrust
        fuel_flow = combustor_result["f_main"] * mass_flow_air
        bsfc = fuel_flow / free_turbine_result["thermodynamic_power"]
        ebsfc = fuel_flow / (free_turbine_result["thermodynamic_power"] + total_thrust * u0)
        tsfc = fuel_flow / total_thrust if total_thrust > 0.0 else float("inf")

    states = {
        "0": {"T": flight.T_a, "P": flight.P_a},
        "02": {"T": inlet_result["T02"], "P": inlet_result["P02"]},
        "03": {"T": compressor_result["T03"], "P": compressor_result["P03"]},
        "04": {"T": combustor_result["T04"], "P": combustor_result["P04"]},
        "05": {"T": compressor_turbine_result["T045"], "P": compressor_turbine_result["P045"]},
        "06": (
            {"T": free_turbine_result["T06"], "P": free_turbine_result["P06"]}
            if free_turbine_result is not None
            else {}
        ),
    }
    summary = {
        "flight_speed": u0,
        "T02": inlet_result["T02"],
        "P02": inlet_result["P02"],
        "T03": compressor_result["T03"],
        "P03": compressor_result["P03"],
        "T04": combustor_result["T04"],
        "P04": combustor_result["P04"],
        "T05": compressor_turbine_result["T045"],
        "P05": compressor_turbine_result["P045"],
        "fuel_air_ratio": combustor_result["f_main"],
        "fuel_flow": fuel_flow,
        "T06s": None if free_turbine_result is None else free_turbine_result["T06s"],
        "T06": None if free_turbine_result is None else free_turbine_result["T06"],
        "P06": None if free_turbine_result is None else free_turbine_result["P06"],
        "free_turbine_work": None if free_turbine_result is None else free_turbine_result["Wtl"],
        "thermodynamic_power": None
        if free_turbine_result is None
        else free_turbine_result["thermodynamic_power"],
        "shaft_power": None if gearbox_result is None else gearbox_result["shaft_power"],
        "propeller_thrust": None if gearbox_result is None else gearbox_result["propeller_thrust"],
        "nozzle_thrust": nozzle_thrust,
        "total_thrust": total_thrust,
        "BSFC": bsfc,
        "EBSFC": ebsfc,
        "TSFC": tsfc,
        "mass_flow_air": mass_flow_air,
    }
    return {
        "summary": summary,
        "states": states,
        "performance": {
            "total_thrust": total_thrust,
            "propeller_thrust": None if gearbox_result is None else gearbox_result["propeller_thrust"],
            "nozzle_thrust": nozzle_thrust,
            "BSFC": bsfc,
            "EBSFC": ebsfc,
            "TSFC": tsfc,
            "fuel_flow": fuel_flow,
            "thermodynamic_power": None
            if free_turbine_result is None
            else free_turbine_result["thermodynamic_power"],
            "shaft_power": None if gearbox_result is None else gearbox_result["shaft_power"],
        },
        "intermediate": {
            "inlet": inlet_result,
            "compressor": compressor_result,
            "combustor": combustor_result,
            "compressor_turbine": compressor_turbine_result,
            "free_turbine": free_turbine_result,
            "nozzle": nozzle_result,
            "gearbox_propeller": gearbox_result,
        },
    }


def _normalize(result: dict, reference: dict | None) -> dict:
    if reference is None:
        return {}
    output = {}
    for key in ("total_thrust", "propeller_thrust", "nozzle_thrust", "fuel_flow", "shaft_power"):
        ref_value = reference.get("performance", {}).get(key)
        value = result.get("performance", {}).get(key)
        output[f"{key}_normalized"] = None if ref_value in (None, 0) else value / ref_value
    return output


def simulate_turboprop_off_design(
    params_design: TurbopropDesignParams, flight: FlightCondition, controls: OffDesignControls
) -> dict:
    corrected_params, factors = corrected_turboprop_design_params(params_design, controls)
    result = simulate_turboprop_design(corrected_params, flight)
    result["off_design"] = {
        "controls": controls.__dict__.copy(),
        "factors": factors,
        "corrected_params": corrected_params,
        "normalized_performance": _normalize(result, controls.reference_result),
    }
    return result


def sweep_N2_turboprop(params: TurbopropDesignParams, flight: FlightCondition, N2_values: Iterable[float]):
    reference = simulate_turboprop_off_design(params, flight, OffDesignControls(N2=1.0))
    rows = []
    for n2 in N2_values:
        result = simulate_turboprop_off_design(
            params, flight, OffDesignControls(N2=n2, reference_result=reference)
        )
        row = {
            "N2": n2,
            "total_thrust": result["performance"]["total_thrust"],
            "propeller_thrust": result["performance"]["propeller_thrust"],
            "nozzle_thrust": result["performance"]["nozzle_thrust"],
            "fuel_flow": result["performance"]["fuel_flow"],
            "shaft_power": result["performance"]["shaft_power"],
            "BSFC": result["performance"]["BSFC"],
            "EBSFC": result["performance"]["EBSFC"],
            "TSFC": result["performance"]["TSFC"],
        }
        row.update(result["off_design"]["normalized_performance"])
        rows.append(row)
    return _tabularize(rows)
