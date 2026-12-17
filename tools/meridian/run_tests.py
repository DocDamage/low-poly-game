"""Run Meridian's real GDScript in a clean, headless Godot test project.

No missing project resources are replaced. This copies only the actual dependency
closure used by these isolated tests, so local art and audio are not needed.
Full-game checks remain a separate task using the complete Godot project.
"""
from pathlib import Path
import argparse
import shutil
import subprocess
import tempfile

FILES = [
    "scripts/meridian/nightlife.gd", "scripts/world/nightlife_layout.gd", "scripts/meridian/campaign.gd", "scripts/meridian/chapter_one.gd",
    "scripts/meridian/pilot.gd", "scripts/meridian/scenes.gd",
    "scripts/meridian/chapter_two.gd", "scripts/meridian/chapter_three.gd",
    "scripts/meridian/chapter_four.gd", "scripts/meridian/chapter_five.gd",
    "scripts/meridian/chapter_six.gd", "scripts/meridian/chapter_seven.gd",
    "scripts/meridian/chapter_eight.gd", "scripts/meridian/endings.gd",
    "scripts/meridian/later_progression.gd", "scripts/meridian/contacts.gd",
    "data/meridian/chapter_four.json", "data/meridian/chapter_five.json",
    "data/meridian/chapter_six.json", "data/meridian/chapter_seven.json",
    "data/meridian/chapter_eight.json",
    "scripts/meridian/progression.gd", "data/meridian/chapter_two.json",
    "data/meridian/chapter_three.json", "scripts/meridian/city_state.gd",
    "scripts/meridian/football.gd", "scripts/meridian/city_programs.gd",
    "scripts/meridian/career_paths.gd", "scripts/meridian/resident_social.gd",
    "scripts/meridian/factions.gd", "scripts/meridian/music_career.gd",
    "scripts/meridian/football_practice.gd", "scripts/meridian/market_signals.gd",
    "scripts/meridian/ending_episode.gd", "scripts/story/meridian_opening_cut.gd", "scripts/story/avalon_book.gd",
    "scripts/story/avalon_cases.gd", "scripts/story/cases_west.gd",
    "scripts/story/cases_east.gd", "scripts/quad/sites.gd",
    "scripts/quad/wildlife/animal.gd", "data/meridian/chapter_one.json",
    "data/meridian/residents.json", "data/meridian/harbor_kings.json",
    "tests/test_nightlife.gd", "tests/test_meridian.gd", "tests/test_meridian_adapter.gd", "tests/test_city_expansion.gd", "tests/test_city_production.gd",
]

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--godot", default="godot", help="Godot executable path")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[2]
    with tempfile.TemporaryDirectory(prefix="avalon_meridian_") as path:
        harness = Path(path)
        for file in FILES:
            target = harness / file
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(root / file, target)
        (harness / "project.godot").write_text(
            'config_version=5\n[application]\nconfig/name="Meridian Tests"\n'
            '[rendering]\nrenderer/rendering_method="gl_compatibility"\n',
            encoding="utf-8",
        )
        for script in ("test_meridian.gd", "test_meridian_adapter.gd", "test_city_expansion.gd", "test_city_production.gd", "test_nightlife.gd"):
            subprocess.run(
                [args.godot, "--headless", "--path", str(harness),
                 "--script", "res://tests/" + script],
                check=True,
            )

if __name__ == "__main__":
    main()
