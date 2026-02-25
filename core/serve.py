from __future__ import annotations

import random

from core.models import Ball, GameConfig, PlayerId


def choose_starting_server(rng: random.Random) -> PlayerId:
    """Choose initial server using RNG (deterministic with a fixed seed)."""
    return rng.choice(["P1", "P2"])


def server_after_point(point_winner: PlayerId) -> PlayerId:
    """After a point, the point winner serves."""
    if point_winner not in {"P1", "P2"}:
        raise ValueError(f"Unknown player id: {point_winner}")
    return point_winner


def apply_serve(ball: Ball, server: PlayerId, config: GameConfig, rng: random.Random) -> None:
    """Set deterministic serve position/velocity using provided RNG."""
    if server not in {"P1", "P2"}:
        raise ValueError(f"Unknown player id: {server}")

    ball.x = config.width / 2 + config.serve_offset_x
    ball.y = config.height * (0.75 if server == "P1" else 0.25)

    horizontal_sign = rng.choice([-1.0, 1.0])
    ball.vx = horizontal_sign * config.serve_speed * 0.25
    ball.vy = -config.serve_speed if server == "P1" else config.serve_speed

