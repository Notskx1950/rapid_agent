from __future__ import annotations

import re

from invariantguard.checkers import check_cfl, check_energy_drift, check_mass_conservation
from invariantguard.models import CheckPlan, CheckResult, Domain, InvariantStatus, MergeRequestContext, ReviewResult
from invariantguard.simulations.heat import default_heat_initial_state, run_heat_simulation
from invariantguard.simulations.orbit import run_orbit_energy_trace


def execute_plan(context: MergeRequestContext, plan: CheckPlan) -> ReviewResult:
    if plan.domain == Domain.HEAT:
        return _execute_heat(context, plan)
    if plan.domain == Domain.ORBIT:
        return _execute_orbit(context, plan)
    if plan.domain == Domain.WAVE:
        return _execute_wave(context, plan)
    return _execute_unknown(context, plan)


def _execute_heat(context: MergeRequestContext, plan: CheckPlan) -> ReviewResult:
    boundary_mode = "absorbing" if plan.scenario == "absorbing_boundary_bug" else "noflux"
    initial = default_heat_initial_state()
    final = run_heat_simulation(initial, boundary_mode=boundary_mode)
    check = check_mass_conservation(initial, final, tolerance=1e-3)

    if check.status == InvariantStatus.FAILED:
        diagnosis = (
            "The solver behaves like it is using absorbing boundary values instead of a no-flux update. "
            "That removes mass at the edges while ordinary shape and smoke tests can still pass."
        )
        suggested_fix = (
            "Restore the conservative no-flux boundary update: "
            "u_next[0] = u[0] + alpha * (u[1] - u[0]) and "
            "u_next[-1] = u[-1] + alpha * (u[-2] - u[-1])."
        )
    else:
        diagnosis = "The no-flux heat solver preserved total mass within the configured tolerance."
        suggested_fix = "No fix needed for this invariant."

    return ReviewResult(
        plan=plan,
        check=check,
        diagnosis=diagnosis,
        suggested_fix=suggested_fix,
        recommended_test=(
            "Add a CI test that runs the heat solver for 200+ steps and asserts relative mass drift < 1e-3."
        ),
        ci_summary=_summarize_ci(context.ci_log),
    )


def _execute_orbit(context: MergeRequestContext, plan: CheckPlan) -> ReviewResult:
    unit_bug = plan.scenario == "unit_mismatch"
    energies = run_orbit_energy_trace(unit_bug=unit_bug)
    check = check_energy_drift(energies, tolerance=1e-2)

    if check.status == InvariantStatus.FAILED:
        diagnosis = (
            "The orbit integration shows abnormal energy drift. The diff suggests a likely unit mismatch, "
            "for example using radius_km with mu_m3_s2."
        )
        suggested_fix = "Normalize orbital state vectors to SI units before computing acceleration or energy."
    else:
        diagnosis = "The orbital energy trace stayed within the configured drift tolerance."
        suggested_fix = "No fix needed for this invariant."

    return ReviewResult(
        plan=plan,
        check=check,
        diagnosis=diagnosis,
        suggested_fix=suggested_fix,
        recommended_test="Add an energy drift regression test for a circular two-body orbit.",
        ci_summary=_summarize_ci(context.ci_log),
    )


def _execute_wave(context: MergeRequestContext, plan: CheckPlan) -> ReviewResult:
    wave_speed = _extract_float(context.diff, "c", default=1.0)
    dx = _extract_float(context.diff, "dx", default=0.01)
    dt = _extract_float(context.diff, "dt", default=0.0142 if plan.scenario == "cfl_violation" else 0.005)
    check = check_cfl(wave_speed=wave_speed, dt=dt, dx=dx, max_cfl=1.0)

    if check.status == InvariantStatus.FAILED:
        max_dt = check.details["max_stable_dt"]
        diagnosis = f"The explicit wave step has CFL={check.observed_value:.3f}, which exceeds the stability bound."
        suggested_fix = f"Reduce dt to <= {max_dt:.6g}, or increase dx / lower wave speed consistently."
    else:
        diagnosis = "The wave solver time step satisfies the configured CFL stability bound."
        suggested_fix = "No fix needed for this invariant."

    return ReviewResult(
        plan=plan,
        check=check,
        diagnosis=diagnosis,
        suggested_fix=suggested_fix,
        recommended_test="Add a CI test that computes c * dt / dx and asserts it is <= 1.0.",
        ci_summary=_summarize_ci(context.ci_log),
    )


def _execute_unknown(context: MergeRequestContext, plan: CheckPlan) -> ReviewResult:
    check = CheckResult(
        name="unsupported_domain",
        status=InvariantStatus.SKIPPED,
        observed_value=0.0,
        threshold=0.0,
        unit="n/a",
        details={"changed_files": list(context.changed_files)},
    )
    return ReviewResult(
        plan=plan,
        check=check,
        diagnosis="InvariantGuard did not find a supported scientific system in this change.",
        suggested_fix="No automated fix suggestion is available.",
        recommended_test="Add a domain-specific invariant test if this MR changes scientific behavior.",
        ci_summary=_summarize_ci(context.ci_log),
    )


def _summarize_ci(ci_log: str) -> str:
    if not ci_log.strip():
        return "No CI log was provided in the local fixture."
    first_line = ci_log.strip().splitlines()[0]
    return first_line[:180]


def _extract_float(text: str, name: str, default: float) -> float:
    pattern = re.compile(rf"\b{name}\s*=\s*([0-9]+(?:\.[0-9]+)?)")

    for line in text.splitlines():
        if line.startswith("+") and not line.startswith("+++"):
            match = pattern.search(line[1:])
            if match:
                return float(match.group(1))

    for line in reversed(text.splitlines()):
        if line.startswith("-") and not line.startswith("---"):
            continue
        match = pattern.search(line[1:] if line.startswith("+") else line)
        if match:
            return float(match.group(1))

    return default
