"""Componentes isolados do motor."""

from __future__ import annotations

from .gas_dynamics import (
    combustor_fuel_air_ratio,
    compressor_exit_pressure,
    compressor_exit_temperature,
    inlet_stagnation_pressure,
    nozzle_exit_velocity,
    stagnation_temperature,
    turbine_exit_pressure_from_actual_temperature,
)


def _require_positive(name: str, value: float) -> None:
    if value <= 0.0:
        raise ValueError(f"{name} deve ser positivo. Recebido: {value!r}")


def _require_efficiency(name: str, value: float) -> None:
    if value <= 0.0:
        raise ValueError(f"{name} deve ser positiva. Recebido: {value!r}")


def inlet(mach: float, T_a: float, P_a: float, eta_inlet: float, gamma: float) -> dict:
    """Calcula T02 e P02 na entrada de ar.

    Equacoes do roteiro:
    T02 = Ta * (1 + ((gamma - 1)/2) * M^2)
    P02 = Pa * [1 + eta_d * (T02/Ta - 1)]^(gamma/(gamma-1))
    """

    _require_positive("T_a", T_a)
    _require_positive("P_a", P_a)
    _require_efficiency("eta_inlet", eta_inlet)
    _require_positive("gamma", gamma)
    T02 = stagnation_temperature(T_a, mach, gamma)
    P02 = inlet_stagnation_pressure(P_a, T02, T_a, eta_inlet, gamma)
    return {"T02": T02, "P02": P02}


def fan(T02: float, P02: float, pi_fan: float, eta_fan: float, gamma_fan: float) -> dict:
    """Calcula o fan a partir da razao de pressao e eficiencia."""

    _require_positive("T02", T02)
    _require_positive("P02", P02)
    _require_positive("pi_fan", pi_fan)
    _require_efficiency("eta_fan", eta_fan)
    _require_positive("gamma_fan", gamma_fan)
    P08 = compressor_exit_pressure(P02, pi_fan)
    T08 = compressor_exit_temperature(T02, pi_fan, eta_fan, gamma_fan)
    return {"T08": T08, "P08": P08, "fan_work": T08 - T02}


def fan_nozzle(T08: float, P08: float, P_a: float, eta_fan_nozzle: float, gamma_fan: float, R: float) -> dict:
    """Calcula a velocidade de saida do escoamento frio.

    O modelo assume expansao simplificada ate a pressao ambiente, consistente com o roteiro.
    Se P08 <= Pa, a expansao nao e possivel no modelo simplificado e a velocidade e tomada como zero.
    """

    _require_positive("T08", T08)
    _require_positive("P08", P08)
    _require_positive("P_a", P_a)
    _require_efficiency("eta_fan_nozzle", eta_fan_nozzle)
    _require_positive("gamma_fan", gamma_fan)
    _require_positive("R", R)
    u_f = nozzle_exit_velocity(T08, P08, P_a, eta_fan_nozzle, gamma_fan, R)
    return {"u_f": u_f, "fan_nozzle_active": P08 > P_a}


def compressor(T08: float, P08: float, pi_compressor: float, eta_compressor: float, gamma_compressor: float) -> dict:
    """Calcula P03 e T03 do compressor."""

    _require_positive("T08", T08)
    _require_positive("P08", P08)
    _require_positive("pi_compressor", pi_compressor)
    _require_efficiency("eta_compressor", eta_compressor)
    _require_positive("gamma_compressor", gamma_compressor)
    P03 = compressor_exit_pressure(P08, pi_compressor)
    T03 = compressor_exit_temperature(T08, pi_compressor, eta_compressor, gamma_compressor)
    return {"T03": T03, "P03": P03, "compressor_work": T03 - T08}


def combustor(
    T03: float,
    P03: float,
    T04: float,
    cp_burner: float,
    eta_burner: float,
    fuel_lhv: float,
    burner_pressure_ratio: float = 1.0,
) -> dict:
    """Calcula a razao combustivel/ar na camara de combustao.

    Usa o balanco de energia:
    f = cp * (T04 - T03) / (eta_b * PCI - cp * T04)
    """

    _require_positive("T03", T03)
    _require_positive("P03", P03)
    _require_positive("T04", T04)
    _require_positive("cp_burner", cp_burner)
    _require_efficiency("eta_burner", eta_burner)
    _require_positive("fuel_lhv", fuel_lhv)
    _require_positive("burner_pressure_ratio", burner_pressure_ratio)
    f_main = combustor_fuel_air_ratio(T03, T04, cp_burner, eta_burner, fuel_lhv)
    P04 = P03 * burner_pressure_ratio
    return {"T04": T04, "P04": P04, "f_main": f_main}


def compressor_turbine(
    T04: float,
    P04: float,
    f_main: float,
    compressor_delta_T: float,
    cp_compressor: float,
    cp_turbine: float,
    eta_turbine: float,
    gamma_turbine: float,
) -> dict:
    """Calcula a turbina que aciona o compressor por balanco de trabalho."""

    _require_positive("T04", T04)
    _require_positive("P04", P04)
    _require_positive("cp_compressor", cp_compressor)
    _require_positive("cp_turbine", cp_turbine)
    _require_efficiency("eta_turbine", eta_turbine)
    _require_positive("gamma_turbine", gamma_turbine)
    turbine_delta_T = (cp_compressor * compressor_delta_T) / ((1.0 + f_main) * cp_turbine)
    T045 = T04 - turbine_delta_T
    P045 = turbine_exit_pressure_from_actual_temperature(P04, T04, T045, eta_turbine, gamma_turbine)
    return {
        "T045": T045,
        "P045": P045,
        "compressor_turbine_delta_T": turbine_delta_T,
    }


def fan_turbine(
    T045: float,
    P045: float,
    f_total_before_fan_turbine: float,
    fan_delta_T: float,
    bypass_ratio: float,
    cp_fan: float,
    cp_turbine: float,
    eta_turbine: float,
    gamma_turbine: float,
) -> dict:
    """Calcula a turbina que aciona o fan por balanco de trabalho."""

    _require_positive("T045", T045)
    _require_positive("P045", P045)
    _require_positive("cp_fan", cp_fan)
    _require_positive("cp_turbine", cp_turbine)
    _require_efficiency("eta_turbine", eta_turbine)
    _require_positive("gamma_turbine", gamma_turbine)
    turbine_delta_T = ((1.0 + bypass_ratio) * cp_fan * fan_delta_T) / (
        (1.0 + f_total_before_fan_turbine) * cp_turbine
    )
    T05 = T045 - turbine_delta_T
    P05 = turbine_exit_pressure_from_actual_temperature(P045, T045, T05, eta_turbine, gamma_turbine)
    return {"T05": T05, "P05": P05, "fan_turbine_delta_T": turbine_delta_T}


def afterburner(
    T05: float,
    P05: float,
    afterburner_delta_T: float,
    cp_afterburner: float,
    eta_afterburner: float,
    fuel_lhv: float,
    afterburner_pressure_ratio: float = 1.0,
) -> dict:
    """Calcula o pos-combustor.

    Se afterburner_delta_T = 0, T06 = T05 e f_ab = 0.
    """

    _require_positive("T05", T05)
    _require_positive("P05", P05)
    _require_positive("cp_afterburner", cp_afterburner)
    _require_efficiency("eta_afterburner", eta_afterburner)
    _require_positive("fuel_lhv", fuel_lhv)
    _require_positive("afterburner_pressure_ratio", afterburner_pressure_ratio)
    T06 = T05 + afterburner_delta_T
    P06 = P05 * afterburner_pressure_ratio
    if afterburner_delta_T == 0.0:
        f_ab = 0.0
    else:
        f_ab = combustor_fuel_air_ratio(T05, T06, cp_afterburner, eta_afterburner, fuel_lhv)
    return {"T06": T06, "P06": P06, "f_ab": f_ab}


def hot_nozzle(T06: float, P06: float, P_a: float, eta_hot_nozzle: float, gamma_hot: float, R: float) -> dict:
    """Calcula a velocidade de saida do jato quente."""

    _require_positive("T06", T06)
    _require_positive("P06", P06)
    _require_positive("P_a", P_a)
    _require_efficiency("eta_hot_nozzle", eta_hot_nozzle)
    _require_positive("gamma_hot", gamma_hot)
    _require_positive("R", R)
    u_s = nozzle_exit_velocity(T06, P06, P_a, eta_hot_nozzle, gamma_hot, R)
    return {"u_s": u_s, "hot_nozzle_active": P06 > P_a}


def free_turbine(
    T05: float,
    P05: float,
    free_turbine_pressure_ratio: float,
    eta_free_turbine: float,
    gamma_free_turbine: float,
    cp_free_turbine: float,
    cp_free_turbine_isentropic: float,
    mass_flow_air: float,
    fuel_air_ratio: float,
) -> dict:
    """Calcula a turbina livre do turbo-helice.

    Equacoes do roteiro:
    Prtl = P05/P06
    T06s = T05 * (P06/P05)^((gamma-1)/gamma)
    Wtls = cp_tls * (T05 - T06s)
    Wtl = eta_tl * Wtls
    mtl = mar * (1 + f)
    Pottl = Wtl * mtl
    T06 = T05 - Wtl / cp_tl
    """

    _require_positive("T05", T05)
    _require_positive("P05", P05)
    _require_positive("free_turbine_pressure_ratio", free_turbine_pressure_ratio)
    _require_efficiency("eta_free_turbine", eta_free_turbine)
    _require_positive("gamma_free_turbine", gamma_free_turbine)
    _require_positive("cp_free_turbine", cp_free_turbine)
    _require_positive("cp_free_turbine_isentropic", cp_free_turbine_isentropic)
    _require_positive("mass_flow_air", mass_flow_air)
    P06 = P05 / free_turbine_pressure_ratio
    T06s = T05 * (P06 / P05) ** ((gamma_free_turbine - 1.0) / gamma_free_turbine)
    Wtls = cp_free_turbine_isentropic * (T05 - T06s)
    Wtl = eta_free_turbine * Wtls
    mtl = mass_flow_air * (1.0 + fuel_air_ratio)
    thermodynamic_power = Wtl * mtl
    T06 = T05 - Wtl / cp_free_turbine
    return {
        "P06": P06,
        "T06s": T06s,
        "T06": T06,
        "Wtls": Wtls,
        "Wtl": Wtl,
        "mtl": mtl,
        "thermodynamic_power": thermodynamic_power,
    }


def propeller_and_gearbox(
    thermodynamic_power: float,
    eta_gearbox: float,
    eta_propeller: float,
    flight_speed: float,
    propulsive_speed: float | None = None,
) -> dict:
    """Calcula potencia mecanica e empuxo da helice.

    A expressao do roteiro T = eta_pr * Pot_g / u e singular para u = 0.
    O codigo exige uma velocidade propulsiva positiva, seja a velocidade de voo,
    seja um valor equivalente informado para calibracao estatica.
    """

    _require_positive("thermodynamic_power", thermodynamic_power)
    _require_efficiency("eta_gearbox", eta_gearbox)
    _require_efficiency("eta_propeller", eta_propeller)
    shaft_power = eta_gearbox * thermodynamic_power
    effective_speed = propulsive_speed if propulsive_speed is not None else flight_speed
    if effective_speed <= 0.0:
        raise ValueError(
            "A formula do roteiro para empuxo da helice exige velocidade propulsiva positiva. "
            "Forneca propulsive_speed para condicao estatica ou trabalhe apenas com potencia."
        )
    propeller_thrust = eta_propeller * shaft_power / effective_speed
    return {
        "shaft_power": shaft_power,
        "propeller_thrust": propeller_thrust,
        "effective_propulsive_speed": effective_speed,
    }
