import math
import unittest
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).resolve().parents[1]))

from propulsao.components import compressor, fan
from propulsao.types import ComponentEfficiencies


class ComponentTests(unittest.TestCase):
    def test_unit_fan_pressure_ratio_keeps_pressure(self):
        result = fan(T02=300.0, P02=101300.0, pi_fan=1.0, eta_fan=0.9, gamma_fan=1.4)
        self.assertTrue(math.isclose(result["P08"], 101300.0, rel_tol=1e-12))

    def test_unit_compressor_pressure_ratio_keeps_pressure(self):
        result = compressor(T08=320.0, P08=180000.0, pi_compressor=1.0, eta_compressor=0.9, gamma_compressor=1.37)
        self.assertTrue(math.isclose(result["P03"], 180000.0, rel_tol=1e-12))

    def test_invalid_efficiency_raises_error(self):
        with self.assertRaises(ValueError):
            ComponentEfficiencies(eta_inlet=0.0)

    def test_invalid_pressure_ratio_raises_error(self):
        with self.assertRaises(ValueError):
            fan(T02=300.0, P02=101300.0, pi_fan=0.0, eta_fan=0.9, gamma_fan=1.4)


if __name__ == "__main__":
    unittest.main()
