from pprint import pprint
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).resolve().parents[1]))

from propulsao import (
    ComponentEfficiencies,
    FlightCondition,
    GasProperties,
    JetEngineDesignParams,
    kjkg_to_jkg,
    kpa_to_pa,
    simulate_jet_engine_design,
)


def main() -> None:
    flight = FlightCondition(mach=0.0, T_a=290.0, P_a=kpa_to_pa(101.63))
    efficiencies = ComponentEfficiencies(
        eta_inlet=0.97,
        eta_fan=0.93,
        eta_compressor=0.90,
        eta_burner=0.9995,
        eta_compressor_turbine=0.95,
        eta_fan_turbine=0.95,
        eta_hot_nozzle=0.98,
        eta_fan_nozzle=0.98,
    )
    gas = GasProperties(
        cp_burner=1110.0,
        cp_compressor=1004.0,
        cp_fan=1004.0,
        cp_turbine=1110.0,
        fuel_lhv=kjkg_to_jkg(45_000.0),
    )
    params = JetEngineDesignParams(
        engine_type="turbofan",
        pi_fan=1.69,
        pi_compressor=17.2,
        bypass_ratio=4.749,
        T04=1550.0,
        mass_flow_total_ref=756.0,
        efficiencies=efficiencies,
        gas_properties=gas,
    )
    result = simulate_jet_engine_design(params, flight)
    pprint(result["summary"])


if __name__ == "__main__":
    main()
