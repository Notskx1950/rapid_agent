from __future__ import annotations

import math

MU_EARTH_M3_S2 = 3.986004418e14
LOW_EARTH_ORBIT_RADIUS_M = 7_000_000.0


Vector2 = tuple[float, float]


def _add(a: Vector2, b: Vector2) -> Vector2:
    return (a[0] + b[0], a[1] + b[1])


def _scale(a: Vector2, s: float) -> Vector2:
    return (a[0] * s, a[1] * s)


def _norm(a: Vector2) -> float:
    return math.hypot(a[0], a[1])


def acceleration(position: Vector2, mu: float = MU_EARTH_M3_S2) -> Vector2:
    radius = max(_norm(position), 1e-12)
    factor = -mu / (radius**3)
    return (factor * position[0], factor * position[1])


def specific_energy(position: Vector2, velocity: Vector2, mu: float = MU_EARTH_M3_S2) -> float:
    radius = max(_norm(position), 1e-12)
    speed_sq = velocity[0] ** 2 + velocity[1] ** 2
    return 0.5 * speed_sq - mu / radius


def run_orbit_energy_trace(
    *,
    unit_bug: bool = False,
    steps: int = 480,
    dt: float = 10.0,
    mu: float = MU_EARTH_M3_S2,
) -> list[float]:
    radius = 7_000.0 if unit_bug else LOW_EARTH_ORBIT_RADIUS_M
    reference_radius = LOW_EARTH_ORBIT_RADIUS_M
    circular_speed = math.sqrt(mu / reference_radius)
    position: Vector2 = (radius, 0.0)
    velocity: Vector2 = (0.0, circular_speed)
    energies = [specific_energy(position, velocity, mu)]

    for _ in range(steps):
        a0 = acceleration(position, mu)
        position_next = _add(_add(position, _scale(velocity, dt)), _scale(a0, 0.5 * dt * dt))
        a1 = acceleration(position_next, mu)
        velocity_next = _add(velocity, _scale(_add(a0, a1), 0.5 * dt))
        position, velocity = position_next, velocity_next
        energies.append(specific_energy(position, velocity, mu))

        if not math.isfinite(energies[-1]) or _norm(position) > 1e12:
            break

    return energies
