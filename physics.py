"""Physics helpers for projectile simulation."""

from __future__ import annotations

import math
from typing import Tuple


def launch_velocity(speed: float, angle_deg: float) -> Tuple[float, float]:
    """Convert launch speed and angle to x/y velocity components."""
    radians = math.radians(angle_deg)
    vx = speed * math.cos(radians)
    vy = -speed * math.sin(radians)  # negative y points upward on screen
    return vx, vy


def apply_drag(vx: float, vy: float, drag_coefficient: float, dt: float) -> Tuple[float, float]:
    """Apply simple quadratic drag, opposite to velocity direction."""
    speed = math.hypot(vx, vy)
    if speed <= 1e-6:
        return vx, vy

    drag_accel = drag_coefficient * speed * speed
    ax_drag = -drag_accel * (vx / speed)
    ay_drag = -drag_accel * (vy / speed)
    return vx + ax_drag * dt, vy + ay_drag * dt


def integrate_velocity(vx: float, vy: float, gravity: float, dt: float) -> Tuple[float, float]:
    """Advance velocity by one time step with gravity."""
    vy_next = vy + gravity * dt
    return vx, vy_next


def kinetic_energy(mass: float, vx: float, vy: float) -> float:
    """Return translational kinetic energy."""
    return 0.5 * mass * (vx * vx + vy * vy)


def potential_energy(mass: float, gravity: float, y: float, reference_y: float) -> float:
    """
    Return gravitational potential energy relative to reference_y.

    Screen y increases downward, so height is reference_y - y.
    """
    height = reference_y - y
    return mass * gravity * max(0.0, height)
