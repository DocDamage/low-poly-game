"""Run the self-contained New Avalon tests with Godot, without editor autoloads."""
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TESTS = ("avalon_cases", "avalon_opening", "story_activities", "street_encounters", "snow_roads",
         "paradise", "aviation", "vertical", "parkour", "swimming", "caves", "secrets", "expedition", "watersports", "arcade_a", "arcade_b")
WORLD = ("resident.gd", "wardrobe.gdshader", "street_encounters.gd", "street_scene.gd",
         "season.gdshader", "snow_tracks.gd", "citizen_life.gd", "parkour.gd", "parkour_space.gd",
         "road_height_index.gd", "swim.gd", "swim_effect.gdshader", "water_map.gd", "terrain_map.gd")


def run():
    godot = os.environ.get("GODOT_EXE") or shutil.which("godot") or shutil.which("godot4")
    if not godot:
        raise SystemExit("Set GODOT_EXE to the Godot 4.7.2 console executable.")
    with tempfile.TemporaryDirectory(prefix="avalon-check-") as temp:
        folder = Path(temp)
        (folder / "project.godot").write_text('config_version=5\n[application]\nconfig/name="New Avalon tests"\n')
        files = [ROOT / "scripts/ui/ui_theme.gd", ROOT / "data/story/opening/bwv847.ogg"]
        files.append(ROOT / "build/Examples/NewAvalon.world.json")
        files.append(ROOT / "scripts/core/wb_util.gd")
        files.append(ROOT / "scripts/quad/sites.gd")
        files.append(ROOT / "scripts/quad/wildlife/animal.gd")
        files.append(ROOT / "data/locations/Wildlife.json")
        files.extend(ROOT / "data/locations" / name for name in ("Dizzy.json", "Kickturn.json", "Billa.json"))
        files.extend(ROOT / "data/locations" / name for name in ("AvalonLocations.glb","FilmSets.glb","Survey.glb"))
        files.append(ROOT / "data/cast/HarborCast.glb")
        files.extend((ROOT / "assets/expedition").glob("*.glb"))
        files.extend(ROOT / "tests" / f"test_{name}.gd" for name in TESTS)
        files.extend(ROOT / "scripts/world" / name for name in WORLD)
        track = ROOT / "data/story/opening/start_over.ogg"
        if track.exists():
            files.append(track)
        files.extend(path for folder_name in ("story", "leisure", "arcade", "expedition")
                     for path in (ROOT / "scripts" / folder_name).glob("*.gd*")
                     if path.suffix in (".gd", ".gdshader") and path.name not in ("avalon_story.gd", "story_apps.gd"))
        for file in files:
            target = folder / file.relative_to(ROOT)
            target.parent.mkdir(exist_ok=True, parents=True)
            shutil.copyfile(file, target)
        for case in ("import", *TESTS):
            args = ["--import"] if case == "import" else ["--script", f"tests/test_{case}.gd"]
            result = subprocess.run([godot, "--headless", "--path", str(folder), *args],
                                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=90)
            output = result.stdout.decode("utf-8", "replace")
            if result.returncode or "ERROR:" in output or "FAIL " in output:
                raise SystemExit(f"{case} failed\n{output}")
            if case != "import":
                print(output.strip())


if __name__ == "__main__":
    run()
