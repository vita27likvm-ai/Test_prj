from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class InputFrame:
    p1_dir: int = 0
    p2_dir: int = 0

