---
name: avalon-tests
description: Run New Avalon's real test suite (headless SceneTree scripts plus Python validators), not gdUnit4. Use for any test, QA gate or review step in this repo.
---

# New Avalon tests

This repo does not use gdUnit4. The engine table's Godot test command does not
apply here. Each test is a `SceneTree` script under `tests/` that prints
`PASS`/`FAIL` lines and quits with a status.

## Run

```
python tools/run_headless_tests.py --godot "$GODOT_EXE" tests/test_road_handling.gd tests/test_parkour.gd
python tools/run_headless_tests.py --godot "$GODOT_EXE" --advanced
python tools/asset_pipeline/test_optimize_static.py
PYTHONUTF8=1 python tools/narrative/validate.py
PYTHONUTF8=1 python tools/meridian/run_tests.py --godot "$GODOT_EXE"
python tools/avalon_layout.py
python tools/check_story.py
```

The wrapper gives any test that takes `--out` a fresh, sandboxed `APPDATA`,
which keeps live saves and settings untouched. Tests that wait on rendering
(`test_avalon_collapse`, `test_motors`) time out headless. Report them as
NOT ASSESSED, not as passing.

## Known baseline failures (before the advanced work)

See the receipts table in `docs/advanced/IMPLEMENTATION.md`. A failure listed
there is not a regression. Anything new is.
