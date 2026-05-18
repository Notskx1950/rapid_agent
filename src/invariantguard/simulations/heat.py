from __future__ import annotations

import math
from collections.abc import Sequence


def default_heat_initial_state(size: int = 64) -> list[float]:
    if size < 4:
        raise ValueError("size must be at least 4")

    values: list[float] = []
    midpoint = (size - 1) / 2.0
    for i in range(size):
        x = i / (size - 1)
        smooth_background = 1.0 + 0.15 * math.sin(2.0 * math.pi * x)
        bump = 0.45 * math.exp(-((i - midpoint) / (0.22 * size)) ** 2)
        values.append(smooth_background + bump)
    return values


def heat_step(values: Sequence[float], alpha: float, boundary_mode: str) -> list[float]:
    if not 0.0 < alpha <= 0.5:
        raise ValueError("alpha must be in (0, 0.5] for explicit heat stepping")
    if len(values) < 4:
        raise ValueError("heat state must have at least 4 cells")

    next_values = list(values)
    for i in range(1, len(values) - 1):
        next_values[i] = values[i] + alpha * (values[i - 1] - 2.0 * values[i] + values[i + 1])

    if boundary_mode == "noflux":
        next_values[0] = values[0] + alpha * (values[1] - values[0])
        next_values[-1] = values[-1] + alpha * (values[-2] - values[-1])
    elif boundary_mode == "absorbing":
        next_values[0] = 0.0
        next_values[-1] = 0.0
    else:
        raise ValueError(f"unknown boundary mode: {boundary_mode}")

    return next_values


def run_heat_simulation(
    initial_state: Sequence[float] | None = None,
    *,
    alpha: float = 0.24,
    steps: int = 240,
    boundary_mode: str = "noflux",
) -> list[float]:
    state = list(initial_state if initial_state is not None else default_heat_initial_state())
    for _ in range(steps):
        state = heat_step(state, alpha=alpha, boundary_mode=boundary_mode)
    return state
