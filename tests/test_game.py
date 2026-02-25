from core.game import step_paddles
from core.input import InputFrame
from core.models import GameConfig, Paddle


def _paddle(x: float, y: float = 50.0) -> Paddle:
    return Paddle(x=x, y=y, width=20.0, height=4.0, speed=100.0)


def test_paddles_move_by_input():
    config = GameConfig(width=100.0, height=60.0)
    p1 = _paddle(50.0)
    p2 = _paddle(40.0)

    step_paddles(p1, p2, InputFrame(p1_dir=-1, p2_dir=1), config, dt=0.1)

    assert p1.x == 40.0
    assert p2.x == 50.0


def test_paddles_clamped_inside_court():
    config = GameConfig(width=100.0, height=60.0)
    p1 = _paddle(12.0)
    p2 = _paddle(88.0)

    step_paddles(p1, p2, InputFrame(p1_dir=-1, p2_dir=1), config, dt=1.0)

    assert p1.x == 10.0
    assert p2.x == 90.0
