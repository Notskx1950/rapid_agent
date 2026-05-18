from __future__ import annotations

from collections.abc import Sequence

from invariantguard.models import CheckResult, InvariantStatus


def total_mass(values: Sequence[float]) -> float:
    return float(sum(values))


def relative_drift(initial_mass: float, final_mass: float) -> float:
    scale = max(abs(initial_mass), 1e-12)
    return abs(final_mass - initial_mass) / scale


def check_mass_conservation(
    initial_state: Sequence[float],
    final_state: Sequence[float],
    tolerance: float = 1e-3,
) -> CheckResult:
    initial_mass = total_mass(initial_state)
    final_mass = total_mass(final_state)
    drift = relative_drift(initial_mass, final_mass)
    status = InvariantStatus.PASSED if drift <= tolerance else InvariantStatus.FAILED
    return CheckResult(
        name="mass_conservation",
        status=status,
        observed_value=drift,
        threshold=tolerance,
        unit="relative_drift",
        details={
            "initial_mass": initial_mass,
            "final_mass": final_mass,
            "relative_drift_percent": drift * 100.0,
        },
    )
