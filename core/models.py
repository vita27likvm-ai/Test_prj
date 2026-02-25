from __future__ import annotations

from dataclasses import dataclass


PlayerId = str


@dataclass
class Ball:
    x: float
    y: float
    vx: float
    vy: float
    r: float


@dataclass
class Paddle:
    x: float
    y: float
    width: float
    height: float
    speed: float
    vx: float = 0.0


@dataclass(frozen=True)
class GameConfig:
    width: float
    height: float
    restitution_side: float = 1.0
    restitution_top: float = 1.0
    serve_speed: float = 10.0
    serve_offset_x: float = 0.0
    paddle_width: float = 90.0
    paddle_height: float = 12.0
    paddle_speed: float = 420.0
    paddle_margin_bottom: float = 24.0
    restitution_paddle: float = 1.0
    k_paddle_impulse: float = 0.25
