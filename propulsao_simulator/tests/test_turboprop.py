import unittest
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).resolve().parents[1]))

from propulsao import (
    ComponentEfficiencies,
    FlightCondition,
    GasProperties,
    OffDesignControls,
    TurbopropDesignParams,
    simulate_turboprop_design,
    simulate_turboprop_off_design,
)


def build_params():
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
    )
    return TurbopropDesignParams(
        pi_compressor=12.0,
        T04=1400.0,
        mass_flow_air_ref=6.7,
        free_turbine_pressure_ratio=3.0,
        gearbox_efficiency=0.98,
        propeller_efficiency=0.85,
        efficiencies=efficiencies,
        gas_properties=gas,
        propulsive_speed=120.0,
    )


class TurbopropTests(unittest.TestCase):
    def test_turboprop_positive_power_with_free_turbine_expansion(self):
        result = simulate_turboprop_design(
            build_params(),
            FlightCondition(mach=0.45, T_a=246.55, P_a=45000.0),
        )
        self.assertGreater(result["performance"]["thermodynamic_power"], 0.0)

    def test_turboprop_off_design_n2_one_matches_design(self):
        params = build_params()
        flight = FlightCondition(mach=0.45, T_a=246.55, P_a=45000.0)
        design = simulate_turboprop_design(params, flight)
        off = simulate_turboprop_off_design(params, flight, OffDesignControls(N2=1.0))
        self.assertLess(abs(design["performance"]["shaft_power"] - off["performance"]["shaft_power"]), 1e-6)


if __name__ == "__main__":
    unittest.main()
