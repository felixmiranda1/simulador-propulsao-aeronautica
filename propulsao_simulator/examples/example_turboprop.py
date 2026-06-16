from pprint import pprint
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).resolve().parents[1]))

from propulsao import (
    ComponentEfficiencies,
    FlightCondition,
    GasProperties,
    TurbopropDesignParams,
    kjkg_to_jkg,
    kpa_to_pa,
    simulate_turboprop_design,
)


def main() -> None:
    flight = FlightCondition(mach=0.45, T_a=246.55, P_a=kpa_to_pa(45.0))
    efficiencies = ComponentEfficiencies(
        eta_inlet=0.85,
        eta_compressor=0.75,
        eta_burner=0.9995,
        eta_compressor_turbine=0.90,
        eta_hot_nozzle=0.98,
        eta_free_turbine=0.90,
        eta_gearbox=0.98,
        eta_propeller=0.85,
    )
    gas = GasProperties(
        gamma_compressor=1.37,
        gamma_compressor_turbine=1.33,
        gamma_hot_nozzle=1.36,
        gamma_free_turbine=1.33,
        cp_free_turbine=1110.0,
        cp_free_turbine_isentropic=1160.0,
        fuel_lhv=kjkg_to_jkg(45_000.0),
    )
    params = TurbopropDesignParams(
        pi_compressor=12.0,
        T04=1400.0,
        mass_flow_air_ref=6.7,
        free_turbine_pressure_ratio=3.0,
        gearbox_efficiency=0.98,
        propeller_efficiency=0.85,
        efficiencies=efficiencies,
        gas_properties=gas,
    )
    result = simulate_turboprop_design(params, flight)
    pprint(result["summary"])


if __name__ == "__main__":
    main()
