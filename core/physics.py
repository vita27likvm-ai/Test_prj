from __future__ import annotations

import math
from typing import Optional

from core.models import Ball, GameConfig, Paddle, PlayerId


def _clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


def _dot(ax: float, ay: float, bx: float, by: float) -> float:
    return ax * bx + ay * by


def collide_side_walls(ball: Ball, config: GameConfig) -> None:
    """Reflect the ball from left/right walls only."""
    if ball.x - ball.r < 0:
        ball.x = ball.r
        ball.vx = -ball.vx * config.restitution_side

    if ball.x + ball.r > config.width:
        ball.x = config.width - ball.r
        ball.vx = -ball.vx * config.restitution_side


def collide_top_wall(ball: Ball, config: GameConfig) -> None:
    """Reflect the ball from the top wall only."""
    if ball.y - ball.r < 0:
        ball.y = ball.r
        ball.vy = -ball.vy * config.restitution_top


def check_goal(ball: Ball, config: GameConfig) -> Optional[PlayerId]:
    """Return point winner when ball crosses the bottom goal line."""
    if ball.y + ball.r >= config.height:
        return "P2"
    return None


def collide_ball_paddle(ball: Ball, paddle: Paddle, config: GameConfig) -> bool:
    """Resolve circle-vs-AABB collision and reflect ball from a paddle."""
    half_w = paddle.width / 2
    half_h = paddle.height / 2
    left = paddle.x - half_w
    right = paddle.x + half_w
    top = paddle.y - half_h
    bottom = paddle.y + half_h

    closest_x = _clamp(ball.x, left, right)
    closest_y = _clamp(ball.y, top, bottom)
    dx = ball.x - closest_x
    dy = ball.y - closest_y
    dist_sq = dx * dx + dy * dy
    r_sq = ball.r * ball.r
    if dist_sq > r_sq:
        return False

    if dist_sq > 0.0:
        dist = math.sqrt(dist_sq)
        nx = dx / dist
        ny = dy / dist
        penetration = ball.r - dist
    else:
        # Ball center is inside/on rect corner: pick axis with minimal penetration.
        overlap_left = ball.x - left
        overlap_right = right - ball.x
        overlap_top = ball.y - top
        overlap_bottom = bottom - ball.y
        min_overlap = min(overlap_left, overlap_right, overlap_top, overlap_bottom)
        if min_overlap == overlap_left:
            nx, ny = -1.0, 0.0
            penetration = ball.r + overlap_left
        elif min_overlap == overlap_right:
            nx, ny = 1.0, 0.0
            penetration = ball.r + overlap_right
        elif min_overlap == overlap_top:
            nx, ny = 0.0, -1.0
            penetration = ball.r + overlap_top
        else:
            nx, ny = 0.0, 1.0
            penetration = ball.r + overlap_bottom

    if penetration > 0.0:
        ball.x += nx * penetration
        ball.y += ny * penetration

    vdotn = _dot(ball.vx, ball.vy, nx, ny)
    vnx = nx * vdotn
    vny = ny * vdotn
    vtx = ball.vx - vnx
    vty = ball.vy - vny

    new_vx = (-vnx * config.restitution_paddle) + vtx
    new_vy = (-vny * config.restitution_paddle) + vty
    new_vx += config.k_paddle_impulse * paddle.vx

    # Ensure the ball leaves the paddle along the collision normal.
    out_dot = _dot(new_vx, new_vy, nx, ny)
    if out_dot < 0:
        new_vx -= 2 * out_dot * nx
        new_vy -= 2 * out_dot * ny

    ball.vx = new_vx
    ball.vy = new_vy
    return True
