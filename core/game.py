from __future__ import annotations

from core.input import InputFrame
from core.models import GameConfig, Paddle


def _clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


def update_paddle_x(paddle: Paddle, direction: int, config: GameConfig, dt: float) -> None:
    old_x = paddle.x
    paddle.x += direction * paddle.speed * dt
    half_width = paddle.width / 2
    paddle.x = _clamp(paddle.x, half_width, config.width - half_width)
    paddle.vx = (paddle.x - old_x) / dt if dt > 0 else 0.0


def step_paddles(p1: Paddle, p2: Paddle, input_frame: InputFrame, config: GameConfig, dt: float) -> None:
    update_paddle_x(p1, input_frame.p1_dir, config, dt)
    update_paddle_x(p2, input_frame.p2_dir, config, dt)
