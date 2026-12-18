"""Run this repo's headless GDScript tests the way they need to be run.

Each test is a SceneTree script under tests/. This wrapper adds what the tests
assume but the bare command line does not provide:
  * a per-test timeout, so a test that waits on rendering is reported, not hung;
  * a fresh sandboxed APPDATA inside --out for tests that load the main scene,
    so no live save or setting is ever touched;
  * PYTHONUTF8=1 for the Python validators.
Usage:
  python tools/run_headless_tests.py --godot <exe> [--timeout 120] tests/test_x.gd ...
  python tools/run_headless_tests.py --godot <exe> --advanced   (the plan's new tests)
Exit status is non-zero if any test fails or times out.
"""
import argparse
import os
import pathlib
import re
import subprocess
import sys
import tempfile

ADVANCED = ["tests/advanced/test_advanced_foundation.gd", "tests/advanced/test_material_names.gd",
            "tests/advanced/test_coastal_landscape.gd", "tests/advanced/test_voxel_wing.gd",
            "tests/advanced/test_dig_wing.gd", "tests/advanced/test_southern_keys.gd", "tests/advanced/test_cast_animation.gd", "tests/advanced/test_player_motion.gd",
            "tests/advanced/test_combat.gd", "tests/advanced/test_cast_combat.gd", "tests/test_arena.gd"]
SANDBOXED = re.compile(r"--out")


def run(godot, test, timeout, out_root):
    cmd = [godot, "--headless", "--path", ".", "--script", test]
    env = dict(os.environ, PYTHONUTF8="1")
    source = pathlib.Path(test).read_text(encoding="utf-8", errors="replace")
    if SANDBOXED.search(source):
        out = pathlib.Path(tempfile.mkdtemp(prefix=pathlib.Path(test).stem + "_", dir=out_root))
        (out / "user").mkdir()
        env["APPDATA"] = str(out / "user")
        cmd += ["--", "--out", str(out)]
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, env=env,
                              encoding="utf-8", errors="replace")
    except subprocess.TimeoutExpired:
        return "TIMEOUT", 0, ""
    text = proc.stdout + proc.stderr
    fails = len(re.findall(r"^(FAIL|\s*FAILED)\b", text, re.M))
    errors = len(re.findall(r"SCRIPT ERROR|Parse Error", text))
    status = "PASS" if proc.returncode == 0 and fails == 0 and errors == 0 else "FAIL"
    return status, fails, text


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("tests", nargs="*")
    ap.add_argument("--godot", default=os.environ.get("GODOT_EXE", "godot"))
    ap.add_argument("--timeout", type=int, default=120)
    ap.add_argument("--advanced", action="store_true", help="run the advanced-plan tests")
    ap.add_argument("--verbose", action="store_true")
    args = ap.parse_args()
    tests = args.tests + (ADVANCED if args.advanced else [])
    if not tests:
        ap.error("name tests or pass --advanced")
    bad = 0
    with tempfile.TemporaryDirectory(prefix="avalon_tests_") as out_root:
        for t in tests:
            status, fails, text = run(args.godot, t, args.timeout, out_root)
            bad += status != "PASS"
            print(f"{status:8} {t}" + (f"  ({fails} FAIL lines)" if fails else ""))
            if args.verbose or status == "FAIL":
                print("\n".join(text.splitlines()[-15:]))
    print(f"{len(tests) - bad}/{len(tests)} passed")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
