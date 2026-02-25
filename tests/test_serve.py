import random

from core.models import Ball, GameConfig
from core.serve import apply_serve, choose_starting_server, server_after_point


def test_choose_starting_server_is_reproducible_with_seed():
    rng_a = random.Random(123)
    rng_b = random.Random(123)

    assert choose_starting_server(rng_a) == choose_starting_server(rng_b)


def test_server_after_point_is_point_winner():
    assert server_after_point("P1") == "P1"
    assert server_after_point("P2") == "P2"


def test_apply_serve_is_reproducible_with_fixed_seed():
    config = GameConfig(width=120.0, height=80.0, serve_speed=12.0)
    ball_a = Ball(x=0.0, y=0.0, vx=0.0, vy=0.0, r=2.0)
    ball_b = Ball(x=0.0, y=0.0, vx=0.0, vy=0.0, r=2.0)

    rng_a = random.Random(7)
    rng_b = random.Random(7)

    apply_serve(ball_a, "P1", config, rng_a)
    apply_serve(ball_b, "P1", config, rng_b)

    assert (ball_a.x, ball_a.y, ball_a.vx, ball_a.vy) == (
        ball_b.x,
        ball_b.y,
        ball_b.vx,
        ball_b.vy,
    )


def test_apply_serve_uses_point_winner_as_server():
    config = GameConfig(width=120.0, height=80.0, serve_speed=12.0)
    ball = Ball(x=0.0, y=0.0, vx=0.0, vy=0.0, r=2.0)
    rng = random.Random(1)

    apply_serve(ball, server_after_point("P2"), config, rng)

    assert ball.y == 20.0
    assert ball.vy == 12.0
