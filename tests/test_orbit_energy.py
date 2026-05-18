import unittest

from invariantguard.checkers.energy_drift import check_energy_drift
from invariantguard.models import InvariantStatus
from invariantguard.simulations.orbit import run_orbit_energy_trace


class OrbitEnergyTests(unittest.TestCase):
    def test_nominal_orbit_energy_is_stable(self):
        energies = run_orbit_energy_trace(unit_bug=False, steps=120)
        result = check_energy_drift(energies, tolerance=1e-2)

        self.assertEqual(result.status, InvariantStatus.PASSED)

    def test_unit_bug_creates_abnormal_energy_drift(self):
        energies = run_orbit_energy_trace(unit_bug=True, steps=120)
        result = check_energy_drift(energies, tolerance=1e-2)

        self.assertEqual(result.status, InvariantStatus.FAILED)


if __name__ == "__main__":
    unittest.main()
