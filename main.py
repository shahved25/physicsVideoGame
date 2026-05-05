"""Simple projectile physics game for class demo."""

from __future__ import annotations

import math
import sys
from dataclasses import dataclass
from typing import List, Optional

import pygame

import config
from entities import Projectile, Target
from physics import (
    apply_drag,
    integrate_velocity,
    kinetic_energy,
    launch_velocity,
    potential_energy,
)


@dataclass
class GameState:
    launch_angle_deg: float = config.DEFAULT_LAUNCH_ANGLE_DEG
    launch_speed: float = config.DEFAULT_LAUNCH_SPEED
    shots_taken: int = 0
    score: int = 0
    win: bool = False
    projectile: Optional[Projectile] = None
    last_dt: float = config.TIME_STEP


def build_targets() -> List[Target]:
    return [Target(x=xy[0], y=xy[1], radius=config.TARGET_RADIUS) for xy in config.TARGET_POSITIONS]


def reset_game(state: GameState, targets: List[Target]) -> None:
    state.launch_angle_deg = config.DEFAULT_LAUNCH_ANGLE_DEG
    state.launch_speed = config.DEFAULT_LAUNCH_SPEED
    state.shots_taken = 0
    state.score = 0
    state.win = False
    state.projectile = None
    for target in targets:
        target.hit = False


def launch_projectile(state: GameState) -> None:
    if state.projectile is not None and state.projectile.active:
        return
    vx, vy = launch_velocity(state.launch_speed, state.launch_angle_deg)
    state.projectile = Projectile(
        x=config.LAUNCH_ORIGIN[0],
        y=config.LAUNCH_ORIGIN[1],
        vx=vx,
        vy=vy,
        radius=config.PROJECTILE_RADIUS,
        mass=config.PROJECTILE_MASS,
    )
    state.shots_taken += 1


def resolve_world_collisions(projectile: Projectile) -> None:
    hit_horizontal = False
    hit_vertical = False

    if projectile.x - projectile.radius <= 0:
        projectile.x = projectile.radius
        hit_horizontal = True
    elif projectile.x + projectile.radius >= config.SCREEN_WIDTH:
        projectile.x = config.SCREEN_WIDTH - projectile.radius
        hit_horizontal = True

    if projectile.y - projectile.radius <= 0:
        projectile.y = projectile.radius
        hit_vertical = True
    elif projectile.y + projectile.radius >= config.GROUND_Y:
        projectile.y = config.GROUND_Y - projectile.radius
        hit_vertical = True

    if hit_horizontal:
        projectile.vx = -projectile.vx * config.RESTITUTION
        projectile.vy *= config.SURFACE_FRICTION
        projectile.bounce_count += 1

    if hit_vertical:
        projectile.vy = -projectile.vy * config.RESTITUTION
        projectile.vx *= config.SURFACE_FRICTION
        projectile.bounce_count += 1


def update_projectile(state: GameState, targets: List[Target], dt: float) -> None:
    state.last_dt = dt
    projectile = state.projectile
    if projectile is None or not projectile.active:
        return

    projectile.vx, projectile.vy = integrate_velocity(projectile.vx, projectile.vy, config.GRAVITY, dt)
    projectile.vx, projectile.vy = apply_drag(projectile.vx, projectile.vy, config.DRAG_COEFFICIENT, dt)
    projectile.update_position(dt)
    resolve_world_collisions(projectile)

    for target in targets:
        if target.intersects(projectile):
            target.hit = True
            state.score += 100
            projectile.vx *= 0.8
            projectile.vy *= 0.8

    projectile.settle_if_slow()
    state.win = all(target.hit for target in targets)


def draw_ui(screen: pygame.Surface, font: pygame.font.Font, state: GameState, targets: List[Target]) -> None:
    score_text = f"Score: {state.score}"
    shots_text = f"Shots: {state.shots_taken}"
    speed_text = f"Speed: {state.launch_speed:.0f}"
    angle_text = f"Angle: {state.launch_angle_deg:.0f} deg"

    lines = [score_text, shots_text, speed_text, angle_text]

    projectile = state.projectile
    if projectile is not None:
        dt_for_display = max(state.last_dt, 1e-6)
        vx_from_pos = projectile.vx
        vy_from_pos = projectile.vy
        if len(projectile.trail) >= 2:
            prev_x, prev_y = projectile.trail[-2]
            curr_x, curr_y = projectile.trail[-1]
            vx_from_pos = (curr_x - prev_x) / dt_for_display
            vy_from_pos = (curr_y - prev_y) / dt_for_display

        speed_sq = vx_from_pos * vx_from_pos + vy_from_pos * vy_from_pos
        ke = kinetic_energy(projectile.mass, vx_from_pos, vy_from_pos)
        pe = potential_energy(projectile.mass, config.GRAVITY, projectile.y, config.POTENTIAL_REFERENCE_Y)
        total = ke + pe
        height = max(0.0, config.POTENTIAL_REFERENCE_Y - projectile.y)
        lines.extend(
            [
                f"vx = (x2-x1)/dt = ({projectile.x:.1f}-{projectile.x - vx_from_pos * dt_for_display:.1f})/{dt_for_display:.3f} = {vx_from_pos:.1f}",
                f"vy = (y2-y1)/dt = ({projectile.y:.1f}-{projectile.y - vy_from_pos * dt_for_display:.1f})/{dt_for_display:.3f} = {vy_from_pos:.1f}",
                f"KE = 1/2*m*(vx^2+vy^2) = 0.5*{projectile.mass:.1f}*({vx_from_pos:.1f}^2+{vy_from_pos:.1f}^2) = {ke:,.1f}",
                f"PE = m*g*h, h=y_ref-y = {config.POTENTIAL_REFERENCE_Y:.1f}-{projectile.y:.1f} = {height:.1f}",
                f"PE = {projectile.mass:.1f}*{config.GRAVITY:.1f}*{height:.1f} = {pe:,.1f}",
                f"E(total) = KE + PE = {ke:,.1f} + {pe:,.1f} = {total:,.1f}",
            ]
        )

    for index, line in enumerate(lines):
        surface = font.render(line, True, config.TEXT_COLOR)
        screen.blit(surface, (20, 18 + index * 28))

    if state.win:
        msg = "All targets hit! Press R to play again."
        msg_surface = font.render(msg, True, config.TEXT_COLOR)
        screen.blit(msg_surface, (config.SCREEN_WIDTH // 2 - msg_surface.get_width() // 2, 24))
    elif state.projectile is None or not state.projectile.active:
        prompt = "Aim with arrow keys, launch with SPACE."
        prompt_surface = font.render(prompt, True, config.TEXT_COLOR)
        screen.blit(prompt_surface, (config.SCREEN_WIDTH // 2 - prompt_surface.get_width() // 2, 24))

    remaining = sum(1 for t in targets if not t.hit)
    remaining_surface = font.render(f"Targets Left: {remaining}", True, config.TEXT_COLOR)
    screen.blit(remaining_surface, (20, config.SCREEN_HEIGHT - 42))


def draw_scene(screen: pygame.Surface, state: GameState, targets: List[Target], font: pygame.font.Font) -> None:
    screen.fill(config.BACKGROUND_COLOR)

    pygame.draw.rect(
        screen,
        config.GROUND_COLOR,
        pygame.Rect(0, int(config.GROUND_Y), config.SCREEN_WIDTH, config.SCREEN_HEIGHT - int(config.GROUND_Y)),
    )

    # Launcher
    origin_x, origin_y = config.LAUNCH_ORIGIN
    pygame.draw.circle(screen, (194, 206, 221), (int(origin_x), int(origin_y)), 18)

    # Aim indicator
    angle_rad = math.radians(state.launch_angle_deg)
    aim_len = max(36, min(120, state.launch_speed * 0.15))
    tip_x = origin_x + math.cos(angle_rad) * aim_len
    tip_y = origin_y - math.sin(angle_rad) * aim_len
    pygame.draw.line(
        screen,
        config.AIM_LINE_COLOR,
        (int(origin_x), int(origin_y)),
        (int(tip_x), int(tip_y)),
        4,
    )

    for target in targets:
        color = config.TARGET_HIT_COLOR if target.hit else config.TARGET_COLOR
        pygame.draw.circle(screen, color, (int(target.x), int(target.y)), int(target.radius))

    projectile = state.projectile
    if projectile is not None:
        if len(projectile.trail) > 1:
            trail_points = [(int(px), int(py)) for px, py in projectile.trail]
            pygame.draw.lines(screen, config.PROJECTILE_TRAIL_COLOR, False, trail_points, 2)
        pygame.draw.circle(
            screen,
            config.PROJECTILE_COLOR,
            (int(projectile.x), int(projectile.y)),
            int(projectile.radius),
        )

    draw_ui(screen, font, state, targets)
    pygame.display.flip()


def handle_input(state: GameState) -> None:
    keys = pygame.key.get_pressed()
    if keys[pygame.K_UP]:
        state.launch_angle_deg = min(88.0, state.launch_angle_deg + 1.0)
    if keys[pygame.K_DOWN]:
        state.launch_angle_deg = max(5.0, state.launch_angle_deg - 1.0)
    if keys[pygame.K_RIGHT]:
        state.launch_speed = min(config.MAX_LAUNCH_SPEED, state.launch_speed + 5.0)
    if keys[pygame.K_LEFT]:
        state.launch_speed = max(config.MIN_LAUNCH_SPEED, state.launch_speed - 5.0)


def run() -> None:
    pygame.init()
    pygame.display.set_caption("Projectile Physics Game")
    screen = pygame.display.set_mode((config.SCREEN_WIDTH, config.SCREEN_HEIGHT))
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("arial", 24)

    state = GameState()
    targets = build_targets()

    while True:
        dt = clock.tick(config.FPS) / 1000.0
        if dt <= 0:
            dt = config.TIME_STEP

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit(0)
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit(0)
                if event.key == pygame.K_SPACE:
                    launch_projectile(state)
                if event.key == pygame.K_r:
                    reset_game(state, targets)

        handle_input(state)
        update_projectile(state, targets, dt)
        draw_scene(screen, state, targets, font)


if __name__ == "__main__":
    run()
