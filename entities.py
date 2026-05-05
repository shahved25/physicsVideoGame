"""Entity models for the projectile game."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Tuple
import math

from config import MAX_BOUNCES, STOP_SPEED_THRESHOLD


@dataclass
class Projectile:
    x: float
    y: float
    vx: float
    vy: float
    radius: float
    mass: float
    active: bool = True
    bounce_count: int = 0
    trail: List[Tuple[float, float]] = field(default_factory=list)

    def speed(self) -> float:
        return math.hypot(self.vx, self.vy)

    def update_position(self, dt: float) -> None:
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.trail.append((self.x, self.y))
        if len(self.trail) > 180:
            self.trail.pop(0)

    def settle_if_slow(self) -> None:
        if self.speed() < STOP_SPEED_THRESHOLD or self.bounce_count >= MAX_BOUNCES:
            self.vx = 0.0
            self.vy = 0.0
            self.active = False


@dataclass
class Target:
    x: float
    y: float
    radius: float
    hit: bool = False

    def intersects(self, projectile: Projectile) -> bool:
        if self.hit:
            return False
        dx = projectile.x - self.x
        dy = projectile.y - self.y
        return (dx * dx + dy * dy) <= (self.radius + projectile.radius) ** 2
