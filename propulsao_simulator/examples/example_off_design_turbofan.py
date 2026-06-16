from pprint import pprint
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).resolve().parents[1]))

from propulsao import (
    ComponentEfficiencies,
    FlightCondition,
    GasProperties,
    JetEngineDesignParams,
    OffDesignControls,
    kjkg_to_jkg,
    kpa_to_pa,
    simulate_jet_engine_off_design,
    sweep_N2_jet_engine,
)


def build_case():
    flight = FlightCondition(mach=0.85, T_a=216.7, P_a=kpa_to_pa(18.75))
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
    gas = GasProperties(fuel_lhv=kjkg_to_jkg(45_000.0))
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
    return params, flight


def main() -> None:
    params, flight = build_case()
    result = simulate_jet_engine_off_design(params, flight, OffDesignControls(N2=0.85))
    pprint(result["summary"])
    df = sweep_N2_jet_engine(params, flight, [1.0, 0.85, 0.7])
    print(df)


if __name__ == "__main__":
    main()
