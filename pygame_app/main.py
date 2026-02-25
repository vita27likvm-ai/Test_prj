from __future__ import annotations

import argparse
import random
import sys
from dataclasses import dataclass

from core.game import step_paddles
from core.input import InputFrame
from core.models import Ball, GameConfig, Paddle
from core.physics import check_goal, collide_ball_paddle, collide_side_walls, collide_top_wall
from core.serve import apply_serve, choose_starting_server, server_after_point
from pygame_app.keyboard import build_input_frame


@dataclass
class RuntimeState:
    ball: Ball
    p1_paddle: Paddle
    p2_paddle: Paddle
    server: str
    score_p1: int = 0
    score_p2: int = 0
    ball_in_play: bool = False


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(prog="pygame_app.main")
    parser.add_argument("--seed", type=int, default=0, help="RNG seed for deterministic behavior")
    parser.add_argument("--width", type=int, default=800, help="Court width in pixels")
    parser.add_argument("--height", type=int, default=480, help="Court height in pixels")
    parser.add_argument("--dt", type=float, default=1.0 / 120.0, help="Fixed simulation step in seconds")
    return parser.parse_args(argv)


def build_config(args: argparse.Namespace) -> GameConfig:
    return GameConfig(
        width=float(args.width),
        height=float(args.height),
        restitution_side=0.95,
        serve_speed=380.0,
        serve_offset_x=0.0,
    )


def create_initial_state(config: GameConfig, rng: random.Random) -> RuntimeState:
    ball = Ball(x=config.width / 2, y=config.height / 2, vx=0.0, vy=0.0, r=8.0)
    paddle_y = config.height - config.paddle_margin_bottom
    p1_paddle = Paddle(
        x=config.width * 0.35,
        y=paddle_y,
        width=config.paddle_width,
        height=config.paddle_height,
        speed=config.paddle_speed,
    )
    p2_paddle = Paddle(
        x=config.width * 0.65,
        y=paddle_y,
        width=config.paddle_width,
        height=config.paddle_height,
        speed=config.paddle_speed,
    )
    server = choose_starting_server(rng)
    return RuntimeState(ball=ball, p1_paddle=p1_paddle, p2_paddle=p2_paddle, server=server)


def start_serve(state: RuntimeState, config: GameConfig, rng: random.Random) -> None:
    apply_serve(state.ball, state.server, config, rng)
    state.ball_in_play = True


def step_simulation(state: RuntimeState, config: GameConfig, dt: float, input_frame: InputFrame) -> None:
    step_paddles(state.p1_paddle, state.p2_paddle, input_frame, config, dt)

    if not state.ball_in_play:
        return

    state.ball.x += state.ball.vx * dt
    state.ball.y += state.ball.vy * dt

    collide_ball_paddle(state.ball, state.p1_paddle, config)
    collide_ball_paddle(state.ball, state.p2_paddle, config)
    collide_side_walls(state.ball, config)
    collide_top_wall(state.ball, config)
    point_winner = check_goal(state.ball, config)
    if point_winner is None:
        return

    if point_winner == "P1":
        state.score_p1 += 1
    else:
        state.score_p2 += 1

    state.server = server_after_point(point_winner)
    state.ball_in_play = False
    state.ball.vx = 0.0
    state.ball.vy = 0.0
    state.ball.x = config.width / 2
    state.ball.y = config.height / 2


def draw_frame(screen, font, state: RuntimeState, config: GameConfig) -> None:
    import pygame

    screen.fill((20, 24, 28))
    wall_color = (70, 190, 90)
    wall_thickness = 5
    pygame.draw.rect(screen, wall_color, pygame.Rect(0, 0, wall_thickness, int(config.height)))
    pygame.draw.rect(
        screen,
        wall_color,
        pygame.Rect(int(config.width) - wall_thickness, 0, wall_thickness, int(config.height)),
    )
    pygame.draw.rect(screen, wall_color, pygame.Rect(0, 0, int(config.width), wall_thickness))
    pygame.draw.circle(
        screen,
        (245, 245, 245),
        (int(state.ball.x), int(state.ball.y)),
        int(state.ball.r),
    )
    pygame.draw.rect(
        screen,
        (70, 170, 255),
        pygame.Rect(
            int(state.p1_paddle.x - state.p1_paddle.width / 2),
            int(state.p1_paddle.y - state.p1_paddle.height / 2),
            int(state.p1_paddle.width),
            int(state.p1_paddle.height),
        ),
    )
    pygame.draw.rect(
        screen,
        (255, 120, 90),
        pygame.Rect(
            int(state.p2_paddle.x - state.p2_paddle.width / 2),
            int(state.p2_paddle.y - state.p2_paddle.height / 2),
            int(state.p2_paddle.width),
            int(state.p2_paddle.height),
        ),
    )

    score_text = font.render(f"P1 {state.score_p1} : {state.score_p2} P2", True, (255, 255, 255))
    server_text = font.render(
        f"Server: {state.server} | SPACE serve/restart | ESC quit",
        True,
        (210, 210, 210),
    )
    status = "IN PLAY" if state.ball_in_play else "WAITING SERVE"
    status_text = font.render(status, True, (180, 220, 180) if state.ball_in_play else (220, 180, 120))

    screen.blit(score_text, (16, 12))
    screen.blit(server_text, (16, 40))
    screen.blit(status_text, (16, 68))

    pygame.display.flip()


def run(argv: list[str]) -> int:
    args = parse_args(argv)
    if args.dt <= 0:
        print("--dt must be > 0", file=sys.stderr)
        return 2

    try:
        import pygame
    except ModuleNotFoundError:
        print("pygame is not installed. Install it with: pip install pygame", file=sys.stderr)
        return 1

    rng = random.Random(args.seed)
    config = build_config(args)
    state = create_initial_state(config, rng)

    pygame.init()
    try:
        screen = pygame.display.set_mode((int(config.width), int(config.height)))
        pygame.display.set_caption("Squash Arcade (minimal)")
        clock = pygame.time.Clock()
        font = pygame.font.Font(None, 28)

        accumulator = 0.0
        running = True

        while running:
            frame_time = clock.tick(240) / 1000.0
            accumulator += frame_time
            latest_input = InputFrame()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False
                    elif event.key == pygame.K_SPACE and not state.ball_in_play:
                        start_serve(state, config, rng)

            latest_input = build_input_frame(pygame.key.get_pressed())

            while accumulator >= args.dt:
                step_simulation(state, config, args.dt, latest_input)
                accumulator -= args.dt

            draw_frame(screen, font, state, config)
    finally:
        pygame.quit()

    return 0


def main() -> None:
    raise SystemExit(run(sys.argv[1:]))


if __name__ == "__main__":
    main()
