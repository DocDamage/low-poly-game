"""Build the New Avalon football league: 22 mascots, 23 jerseys and 23 helmets.

Team 23 is the league All-Star kit and has no mascot.
Run: blender --background --factory-startup --python-exit-code 1 --python tools/blender/FootballLeague/build_league.py [-- mascots uniforms]
"""
import json
import sys
from pathlib import Path
from math import degrees
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import league_mascots
from league_mascots import *
league_mascots.degrees = degrees


def write_teams():
    out = [{"id": f"FL_{t[0]}", "place": t[1], "nickname": t[2], "mascot": t[3], "primary": t[4][0], "secondary": t[4][1], "accent": t[4][2], "jersey": t[5], "sleeve": t[6],
            "helmet": dict(zip(("shell", "pattern", "stripe", "facemask", "cage"), t[7])), "emblem": t[8], "sample_number": t[9], "number_colour": t[10]} for t in TEAMS]
    (HERE / "League_Teams.json").write_text(json.dumps(out, indent=1))


def bake(name, obs, step, depth):
    """Export on a grid, then return the pieces to the origin and colour them for Blender."""
    report(obs)
    for i, o in enumerate(obs):
        o.location.x, o.location.y = (3.5 - i % 8) * step, -(i // 8) * depth
    export(name)
    paint([k for o in obs for k in family(o)], tag="FL")
    for mat in bpy.data.materials:                           # eyes and lamps glow softly
        if mat.node_tree and mat.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value > 1:
            mat.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = .45
    for o in obs:
        o.location.x = o.location.y = 0
    stage(sun=(-48, 0, 25))
    kit.floor("6fa27c")


def main():
    which = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["mascots", "uniforms"]
    write_teams()
    if "mascots" in which:
        coll = fresh("League_Mascots")
        obs = [mascot(coll, t, i) for i, t in enumerate(TEAMS[:22])]
        bake("League_Mascots", obs, 1.8, 2.4)
        gallery("mascots", [obs[0:6], obs[6:12], obs[12:17], obs[17:22]], gap=.3, eye=(3, 46, 5), z=1.1, lens=70, spacing=20, size=(1800, 900))
        shoot("mascots_back.png", (2.5, -49.5, 2.6), (0, -40, 1.1), 50, (1600, 800))
        save("League_Mascots")
    if "uniforms" in which:
        coll = fresh("League_Uniforms")
        obs = [uniform(coll, t) for t in TEAMS]
        bake("League_Uniforms", obs, 1.2, 1.6)
        for o in obs:
            o.rotation_euler.z = radians(-28)
        gallery("uniforms", [obs[0:6], obs[6:12], obs[12:18], obs[18:23]], gap=.22, eye=(0, 46, 4), z=.66, lens=70, spacing=20, size=(1800, 800))
        for o in obs:
            o.location.x, o.location.y, o.rotation_euler.z = 0, 0, radians(-82)
        gallery("helmets_side", [obs[0:8], obs[8:16], obs[16:23]], gap=.12, eye=(0, 46, 2), z=.95, lens=70, spacing=20, size=(1800, 520))
        for o in obs:
            o.rotation_euler.z = 0
        save("League_Uniforms")


if __name__ == "__main__":
    main()
