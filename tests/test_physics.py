from core.models import Ball, GameConfig, Paddle
from core.physics import check_goal, collide_ball_paddle, collide_side_walls, collide_top_wall


def test_collide_side_walls_left_wall_reflects():
    ball = Ball(x=2.0, y=30.0, vx=-5.0, vy=0.0, r=4.0)
    config = GameConfig(width=100.0, height=60.0, restitution_side=0.8)

    collide_side_walls(ball, config)

    assert ball.x == 4.0
    assert ball.vx == 4.0


def test_collide_side_walls_right_wall_reflects():
    ball = Ball(x=98.0, y=30.0, vx=6.0, vy=0.0, r=5.0)
    config = GameConfig(width=100.0, height=60.0, restitution_side=0.5)

    collide_side_walls(ball, config)

    assert ball.x == 95.0
    assert ball.vx == -3.0


def test_check_goal_top_is_not_goal():
    ball = Ball(x=50.0, y=3.0, vx=0.0, vy=-1.0, r=3.0)
    config = GameConfig(width=100.0, height=60.0)

    assert check_goal(ball, config) is None


def test_check_goal_bottom_scores_p2():
    ball = Ball(x=50.0, y=57.0, vx=0.0, vy=1.0, r=3.0)
    config = GameConfig(width=100.0, height=60.0)

    assert check_goal(ball, config) == "P2"


def test_collide_top_wall_reflects():
    ball = Ball(x=50.0, y=2.0, vx=0.0, vy=-6.0, r=4.0)
    config = GameConfig(width=100.0, height=60.0, restitution_top=0.5)

    collide_top_wall(ball, config)

    assert ball.y == 4.0
    assert ball.vy == 3.0


def test_collide_ball_paddle_changes_ball_direction_on_contact():
    config = GameConfig(width=100.0, height=60.0, restitution_paddle=1.0)
    paddle = Paddle(x=50.0, y=50.0, width=30.0, height=8.0, speed=100.0)
    ball = Ball(x=50.0, y=44.5, vx=0.0, vy=5.0, r=3.0)

    collided = collide_ball_paddle(ball, paddle, config)

    assert collided is True
    assert ball.vy < 0.0


def test_collide_ball_paddle_resolves_penetration_no_sticking():
    config = GameConfig(width=100.0, height=60.0, restitution_paddle=1.0)
    paddle = Paddle(x=50.0, y=50.0, width=30.0, height=8.0, speed=100.0)
    ball = Ball(x=50.0, y=50.0, vx=0.0, vy=0.0, r=3.0)

    collided = collide_ball_paddle(ball, paddle, config)

    top = paddle.y - paddle.height / 2
    bottom = paddle.y + paddle.height / 2
    left = paddle.x - paddle.width / 2
    right = paddle.x + paddle.width / 2
    inside_rect = left <= ball.x <= right and top <= ball.y <= bottom

    assert collided is True
    assert inside_rect is False


def test_collide_ball_paddle_applies_paddle_x_impulse():
    config = GameConfig(width=100.0, height=60.0, restitution_paddle=1.0, k_paddle_impulse=0.5)
    paddle = Paddle(x=50.0, y=50.0, width=30.0, height=8.0, speed=100.0, vx=8.0)
    ball = Ball(x=50.0, y=44.5, vx=0.0, vy=5.0, r=3.0)

    collided = collide_ball_paddle(ball, paddle, config)

    assert collided is True
    assert ball.vx > 0.0
