from __future__ import annotations

from invariantguard.models import CheckResult, InvariantStatus


def check_cfl(wave_speed: float, dt: float, dx: float, max_cfl: float = 1.0) -> CheckResult:
    if dx <= 0.0:
        return CheckResult(
            name="cfl_stability",
            status=InvariantStatus.FAILED,
            observed_value=float("inf"),
            threshold=max_cfl,
            unit="cfl_number",
            details={"reason": "dx must be positive", "wave_speed": wave_speed, "dt": dt, "dx": dx},
        )

    cfl_number = abs(wave_speed) * dt / dx
    status = InvariantStatus.PASSED if cfl_number <= max_cfl else InvariantStatus.FAILED
    return CheckResult(
        name="cfl_stability",
        status=status,
        observed_value=cfl_number,
        threshold=max_cfl,
        unit="cfl_number",
        details={
            "wave_speed": wave_speed,
            "dt": dt,
            "dx": dx,
            "max_stable_dt": max_cfl * dx / max(abs(wave_speed), 1e-12),
        },
    )
