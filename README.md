# Test_prj

This repository now contains:

- `core/` - deterministic game logic for Squash Arcade task cards (`C2`, `D1`, `D3`) with no `pygame` imports.
- `tests/` - `pytest` tests for wall collisions, goal detection, and serve rules.

## Run tests

```bash
python -m pytest -q
```

## Run game demo

```bash
python -m pygame_app.main --seed 0
```

