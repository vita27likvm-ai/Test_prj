from __future__ import annotations

from core.input import InputFrame


def _axis(negative_pressed: bool, positive_pressed: bool) -> int:
    if negative_pressed and not positive_pressed:
        return -1
    if positive_pressed and not negative_pressed:
        return 1
    return 0


def build_input_frame(keys_pressed) -> InputFrame:
    import pygame

    return InputFrame(
        p1_dir=_axis(bool(keys_pressed[pygame.K_a]), bool(keys_pressed[pygame.K_d])),
        p2_dir=_axis(bool(keys_pressed[pygame.K_j]), bool(keys_pressed[pygame.K_l])),
    )
