import math
import unittest
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).resolve().parents[1]))

from propulsao.atmosphere import flight_speed
from propulsao.types import FlightCondition


class GasDynamicsTests(unittest.TestCase):
    def test_mach_zero_gives_zero_flight_speed(self):
        flight = FlightCondition(mach=0.0, T_a=288.15, P_a=101300.0)
        self.assertTrue(math.isclose(flight_speed(flight), 0.0, abs_tol=1e-12))


if __name__ == "__main__":
    unittest.main()
