from __future__ import annotations

from collections.abc import Sequence

from invariantguard.models import CheckResult, InvariantStatus


def check_energy_drift(
    energy_trace: Sequence[float],
    tolerance: float = 1e-2,
) -> CheckResult:
    if len(energy_trace) < 2:
        return CheckResult(
            name="energy_drift",
            status=InvariantStatus.SKIPPED,
            observed_value=0.0,
            threshold=tolerance,
            unit="relative_drift",
            details={"reason": "energy trace has fewer than two samples"},
        )

    initial_energy = float(energy_trace[0])
    final_energy = float(energy_trace[-1])
    scale = max(abs(initial_energy), 1e-12)
    drift = abs(final_energy - initial_energy) / scale
    status = InvariantStatus.PASSED if drift <= tolerance else InvariantStatus.FAILED
    return CheckResult(
        name="energy_drift",
        status=status,
        observed_value=drift,
        threshold=tolerance,
        unit="relative_drift",
        details={
            "initial_energy": initial_energy,
            "final_energy": final_energy,
            "relative_drift_percent": drift * 100.0,
        },
    )
