import unittest

from invariantguard.checkers.mass_conservation import check_mass_conservation
from invariantguard.models import InvariantStatus
from invariantguard.simulations.heat import default_heat_initial_state, run_heat_simulation


class MassConservationTests(unittest.TestCase):
    def test_noflux_heat_solver_preserves_mass(self):
        initial = default_heat_initial_state()
        final = run_heat_simulation(initial, boundary_mode="noflux")

        result = check_mass_conservation(initial, final, tolerance=1e-3)

        self.assertEqual(result.status, InvariantStatus.PASSED)
        self.assertLessEqual(result.observed_value, 1e-3)

    def test_absorbing_boundary_violates_mass_conservation(self):
        initial = default_heat_initial_state()
        final = run_heat_simulation(initial, boundary_mode="absorbing")

        result = check_mass_conservation(initial, final, tolerance=1e-3)

        self.assertEqual(result.status, InvariantStatus.FAILED)
        self.assertGreater(result.observed_value, 0.05)


if __name__ == "__main__":
    unittest.main()
