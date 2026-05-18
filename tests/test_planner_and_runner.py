import unittest
from pathlib import Path

from invariantguard.agent import InvariantPlanner
from invariantguard.integrations import load_local_merge_request
from invariantguard.models import Domain, InvariantStatus
from invariantguard.runner import execute_plan


PROJECT_ROOT = Path(__file__).resolve().parents[1]


class PlannerAndRunnerTests(unittest.TestCase):
    def test_heat_bug_fixture_fails_physics_check(self):
        context = load_local_merge_request(PROJECT_ROOT / "examples" / "heat_boundary_bug_mr.json")
        plan = InvariantPlanner().plan(context)
        result = execute_plan(context, plan)

        self.assertEqual(plan.domain, Domain.HEAT)
        self.assertEqual(result.check.status, InvariantStatus.FAILED)
        self.assertIn("boundary", result.diagnosis.lower())

    def test_heat_fixed_fixture_passes_physics_check(self):
        context = load_local_merge_request(PROJECT_ROOT / "examples" / "heat_boundary_fixed_mr.json")
        plan = InvariantPlanner().plan(context)
        result = execute_plan(context, plan)

        self.assertEqual(plan.domain, Domain.HEAT)
        self.assertEqual(result.check.status, InvariantStatus.PASSED)

    def test_wave_fixture_detects_cfl_failure(self):
        context = load_local_merge_request(PROJECT_ROOT / "examples" / "wave_cfl_bug_mr.json")
        plan = InvariantPlanner().plan(context)
        result = execute_plan(context, plan)

        self.assertEqual(plan.domain, Domain.WAVE)
        self.assertEqual(result.check.status, InvariantStatus.FAILED)
        self.assertGreater(result.check.observed_value, 1.0)


if __name__ == "__main__":
    unittest.main()
