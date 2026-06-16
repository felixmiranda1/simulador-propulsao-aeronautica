import math
import unittest
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).resolve().parents[1]))

from propulsao import (
    ComponentEfficiencies,
    FlightCondition,
    GasProperties,
    JetEngineDesignParams,
    OffDesignControls,
    simulate_jet_engine_design,
    simulate_jet_engine_off_design,
)


def build_efficiencies():
    return ComponentEfficiencies(
        eta_inlet=0.97,
        eta_fan=0.93,
        eta_compressor=0.90,
        eta_burner=0.9995,
        eta_compressor_turbine=0.95,
        eta_fan_turbine=0.95,
        eta_hot_nozzle=0.98,
        eta_fan_nozzle=0.98,
    )


def build_flight():
    return FlightCondition(mach=0.2, T_a=288.15, P_a=101300.0)


class JetEngineTests(unittest.TestCase):
    def test_turbojet_has_no_cold_flow(self):
        params = JetEngineDesignParams(
            engine_type="turbojet",
            pi_fan=1.0,
            pi_compressor=12.0,
            bypass_ratio=0.0,
            T04=1400.0,
            mass_flow_total_ref=20.0,
            efficiencies=build_efficiencies(),
            gas_properties=GasProperties(),
        )
        result = simulate_jet_engine_design(params, build_flight())
        self.assertEqual(result["summary"]["bypass_air_flow"], 0.0)

    def test_ramjet_runs_without_error(self):
        params = JetEngineDesignParams(
            engine_type="ramjet",
            pi_fan=1.0,
            pi_compressor=1.0,
            bypass_ratio=0.0,
            T04=1400.0,
            mass_flow_total_ref=20.0,
            efficiencies=build_efficiencies(),
            gas_properties=GasProperties(),
        )
        result = simulate_jet_engine_design(params, build_flight())
        self.assertGreater(result["performance"]["specific_thrust"], 0.0)

    def test_turbofan_has_hot_and_cold_flow(self):
        params = JetEngineDesignParams(
            engine_type="turbofan",
            pi_fan=1.5,
            pi_compressor=10.0,
            bypass_ratio=3.0,
            T04=1450.0,
            mass_flow_total_ref=50.0,
            efficiencies=build_efficiencies(),
            gas_properties=GasProperties(),
        )
        result = simulate_jet_engine_design(params, build_flight())
        self.assertGreater(result["summary"]["core_air_flow"], 0.0)
        self.assertGreater(result["summary"]["bypass_air_flow"], 0.0)

    def test_off_design_n2_one_reproduces_design_approximately(self):
        params = JetEngineDesignParams(
            engine_type="turbofan",
            pi_fan=1.5,
            pi_compressor=10.0,
            bypass_ratio=3.0,
            T04=1450.0,
            mass_flow_total_ref=50.0,
            efficiencies=build_efficiencies(),
            gas_properties=GasProperties(),
        )
        flight = build_flight()
        design = simulate_jet_engine_design(params, flight)
        off = simulate_jet_engine_off_design(params, flight, OffDesignControls(N2=1.0))
        self.assertTrue(
            math.isclose(
                design["performance"]["specific_thrust"],
                off["performance"]["specific_thrust"],
                rel_tol=1e-6,
            )
        )


if __name__ == "__main__":
    unittest.main()
