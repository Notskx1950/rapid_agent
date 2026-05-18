from __future__ import annotations

from invariantguard.models import CheckPlan, Domain, MergeRequestContext


class InvariantPlanner:
    """Heuristic MVP planner.

    The production version can replace this with a GitLab MCP plus LLM planner
    that returns the same CheckPlan contract.
    """

    def plan(self, context: MergeRequestContext) -> CheckPlan:
        text = context.searchable_text
        added_text = _added_lines(context.diff)

        if _contains_any(text, ["heat", "diffusion", "neumann", "no-flux", "noflux"]):
            scenario = (
                "absorbing_boundary_bug"
                if _contains_any(added_text, ["absorbing", "u_next[0] = 0", "u_next[-1] = 0", "zero edge"])
                else "noflux_boundary"
            )
            return CheckPlan(
                domain=Domain.HEAT,
                invariant_name="mass_conservation",
                reason="diff touches a heat or diffusion solver where no-flux boundaries should conserve total mass",
                scenario=scenario,
            )

        if _contains_any(text, ["orbit", "orbital", "two-body", "gravity", "mu_m3_s2", "radius_km"]):
            scenario = (
                "unit_mismatch"
                if _contains_any(added_text, ["radius_m = radius_km", "radius = radius_km", "kilometer"])
                else "nominal_orbit"
            )
            return CheckPlan(
                domain=Domain.ORBIT,
                invariant_name="energy_drift",
                reason="diff touches orbital dynamics where total mechanical energy should remain approximately stable",
                scenario=scenario,
            )

        if _contains_any(text, ["wave", "cfl", "courant", "dt", "dx"]):
            scenario = "cfl_violation" if _contains_any(added_text, ["dt = 0.0142", "larger dt"]) else "stable_cfl"
            return CheckPlan(
                domain=Domain.WAVE,
                invariant_name="cfl_stability",
                reason="diff touches an explicit wave solver where the CFL condition bounds stable time steps",
                scenario=scenario,
            )

        return CheckPlan(
            domain=Domain.UNKNOWN,
            invariant_name="none",
            reason="no supported scientific invariant was confidently selected",
            scenario="unsupported",
        )


def _contains_any(text: str, needles: list[str]) -> bool:
    return any(needle in text for needle in needles)


def _added_lines(diff: str) -> str:
    lines = []
    for line in diff.splitlines():
        if line.startswith("+++") or not line.startswith("+"):
            continue
        lines.append(line[1:].strip().lower())
    return "\n".join(lines)
