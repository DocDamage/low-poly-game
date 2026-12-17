"""Avalon-style Emberfall Island Expedition Cast: Volcanologists, Helicopter Crew, Lava Climbers & Divers (Blender 5.3).

Exports:
  EmberfallIsland_Expedition_Cast.blend
  EmberfallIsland_Expedition_Cast.glb
Renders:
  emberfall_cast.png
"""

import sys
from math import pi
from pathlib import Path

import bpy

HERE_DIR = Path(__file__).resolve().parent
BLENDER_ROOT = HERE_DIR.parent
for d in (BLENDER_ROOT, HERE_DIR):
    if str(d) not in sys.path:
        sys.path.insert(0, str(d))

import avalon_world_kit as wk
from avalon_world_kit import (
    AMBER, BEACH, BLACK, BRICK, CHROME, CLAY, COAL, COAT, COPPER, CREAM,
    FIRE_GLOW, GOLD, HAIR, HEDGE, INK, IRIS, IRONGREEN, KNIT, LAMPGLOW, LEAF,
    MARIGOLD, MOSS, NAVY, OCHRE, OLIVE, ORANGE, PALE, PANTS, PLUM, RED,
    RUST_RED, SAIL, SAND, SEAL, SKIN, SLATE, SNOW, STEEL, STONE, TEAK, TEAL,
    TRIM, Builder, avalon_paint, clean_export_glb, family, fresh, npcs,
)

HERE = wk.kit.HERE = HERE_DIR
CYAN_GLOW = "4ef0ff"


def build_emberfall_cast(coll, origin=(0.0, 0.0, 0.0)):
    """Build 10 volcanic expedition cast members: heat-suit volcanologist, chopper pilot, diver, climbers & crew."""
    cast_defs = [
        ("Cast_Emb_HeatVolcanologist", (-6.4,  2.0), pi, dict(outfit="hivis",    coat=CHROME,    pants=STEEL, trim=GOLD,      skin=SNOW,     hair=COAL,     hat="hood_heat", prop="pyrometer")),
        ("Cast_Emb_HeliPilot",         (-3.2,  2.0), pi, dict(outfit="blazer",   coat=NAVY,      pants=NAVY,  trim=CYAN_GLOW, skin="f2b98f", hair="4c3527", hat="cap",       prop="flightpad")),
        ("Cast_Emb_LavaClimber",       ( 0.0,  2.0), pi, dict(outfit="hivis",    coat=ORANGE,    pants=COAL,  trim=MARIGOLD,  skin="bf7651", hair="221d24", hat="hardhat",   prop="iceaxe")),
        ("Cast_Emb_GeothermalEng",     ( 3.2,  2.0), pi, dict(outfit="hivis",    coat=MARIGOLD,  pants=TEAK,  trim=STEEL,     skin="d88e61", hair="1c1a1c", hat="hardhat",   prop="wrench")),
        ("Cast_Emb_CaveDiver",         ( 6.4,  2.0), pi, dict(outfit="hivis",    coat=TEAL,      pants=INK,   trim=CYAN_GLOW, skin="e7a777", hair="b8b4ad", glasses="goggles",  prop="sonar")),
        ("Cast_Emb_Seismologist",      (-5.6, -2.0), pi, dict(outfit="cardigan", coat=SLATE,     pants=NAVY,  trim=CREAM,     skin="935940", hair="1b1a1d", glasses="round",    prop="seismopad")),
        ("Cast_Emb_DroneOperator",     (-2.2, -2.0), pi, dict(outfit="hivis",    coat=BRICK,     pants=COAL,  trim=CYAN_GLOW, skin="ffc99c", hair="5c3c28", hat="cap",       prop="drone")),
        ("Cast_Emb_FerryCaptain",      ( 1.2, -2.0), pi, dict(outfit="blazer",   coat=NAVY,      pants=SNOW,  trim=GOLD,      skin="ad6849", hair="b8b4ad", beard="full", hat="cap",  prop="flare")),
        ("Cast_Emb_BaseMedic",         ( 4.4, -2.0), pi, dict(outfit="apron",    coat=SNOW,      pants=NAVY,  trim=RED,       skin="edb18c", hair="1c1a1c", hat="none",      prop="medkit")),
        ("Cast_Emb_SummitRanger",      ( 7.6, -2.0), pi, dict(outfit="cardigan", coat=IRONGREEN, pants=TEAK,  trim=GOLD,      skin="d88e61", hair="3d2d22", hat="beanie",    prop="coretube")),
    ]
    made = []
    for cid, (lx, ly), rot, spec in cast_defs:
        cfg = {
            "id": cid, "outfit": spec["outfit"], "hair_style": "short",
            "beard": spec.get("beard", "none"),
            "hat": spec.get("hat", "none") if spec.get("hat") in ("cap", "beanie", "fedora", "none") else "none",
            "glasses": spec.get("glasses", "none"),
            "bag": "none", "prop": "none", "eyebrows": True, "blush": spec["skin"] != SNOW,
        }
        parts = npcs.build_npc(coll, cfg)
        hips = npcs.assemble_character(cid, parts, (origin[0] + lx, origin[1] + ly), rot, coll, pose_fn=npcs.p_hold)
        hips.location.z += origin[2]

        h_mode = spec.get("hat")
        if h_mode == "hardhat":
            acc = Builder()
            acc.lathe([(0.24, 0.23, 0.23, 0.0, 0.0), (0.36, 0.20, 0.20, 0.0, 0.0), (0.45, 0.08, 0.08, 0.0, 0.0)], MARIGOLD, 12)
            acc.box(0.0, -0.17, 0.36, 0.08, 0.05, 0.06, LAMPGLOW)
            aob = acc.build_mesh(f"{cid}_HardHat", coll)
            aob.parent = parts["Head"]
        elif h_mode == "hood_heat":
            acc = Builder()
            acc.cbox(0.0, -0.18, 0.08, 0.28, 0.08, 0.16, GOLD, 0.02)
            acc.cone(0.0, 0.0, 0.25, 0.27, 0.09, 0.28, CHROME, n=8)
            aob = acc.build_mesh(f"{cid}_HeatHood", coll)
            aob.parent = parts["Head"]

        pr = spec["prop"]
        pm = Builder()
        if pr in ("pyrometer", "sonar"):
            pm.cbox(0.0, 0.0, 0.08, 0.14, 0.18, 0.12, COAL, 0.015)
            pm.rod((0.0, -0.10, 0.08), (0.0, -0.26, 0.08), 0.022, CHROME, 6)
            pm.ball(0.0, -0.27, 0.08, 0.038, FIRE_GLOW if pr == "pyrometer" else CYAN_GLOW, 6, 4)
        elif pr in ("flightpad", "seismopad"):
            pm.cbox(0.0, 0.0, 0.06, 0.24, 0.28, 0.04, COAL, 0.01)
            pm.box(0.0, 0.0, 0.085, 0.18, 0.22, 0.015, CYAN_GLOW if pr == "flightpad" else FIRE_GLOW)
        elif pr == "iceaxe":
            pm.rod((0.0, 0.0, -0.05), (0.0, 0.0, 0.44), 0.020, ORANGE, 6)
            pm.box(0.0, -0.05, 0.42, 0.05, 0.24, 0.05, CHROME)
        elif pr == "wrench":
            pm.box(0.0, 0.0, 0.14, 0.04, 0.06, 0.38, STEEL)
            pm.cbox(0.0, 0.0, 0.33, 0.04, 0.14, 0.09, CHROME, 0.01)
        elif pr == "drone":
            pm.cbox(0.0, 0.0, 0.10, 0.16, 0.16, 0.07, COAL, 0.015)
            for dx in (-0.11, 0.11):
                for dy in (-0.11, 0.11):
                    pm.disc(dx, dy, 0.14, 0.06, 0.015, CYAN_GLOW, "z", 8)
        elif pr == "flare":
            pm.rod((0.0, 0.0, -0.04), (0.0, 0.0, 0.24), 0.028, RED, 8)
            pm.ball(0.0, 0.0, 0.28, 0.075, FIRE_GLOW, 6, 4)
        elif pr == "medkit":
            pm.cbox(0.0, 0.0, 0.06, 0.22, 0.14, 0.18, SNOW, 0.02)
            pm.box(0.0, -0.08, 0.06, 0.10, 0.02, 0.04, RED)
            pm.box(0.0, -0.08, 0.06, 0.04, 0.02, 0.10, RED)
        elif pr == "coretube":
            pm.rod((0.0, 0.0, -0.04), (0.0, 0.0, 0.36), 0.045, GOLD, 8)
            pm.band(0.16, 0.048, 0.048, 0.06, FIRE_GLOW, 0.0, 0.0, 8)
        pob = pm.build_mesh(f"{cid}_Prop", coll)
        pob.parent = parts["Hand_R"]
        pob.location = (0.0, 0.06, -0.02)

        pal = {
            SKIN: spec["skin"], HAIR: spec["hair"], COAT: spec["coat"],
            PANTS: spec["pants"], TRIM: spec["trim"], KNIT: spec["coat"],
            IRIS: "2a4a6e", BLACK: INK, GOLD: GOLD, wk.WHISKERS: spec["hair"], npcs.SILVER: CHROME,
        }
        avalon_paint(family(hips), palette=pal, tag=cid, emissive_hexes=wk.kit.EMISSIVE + (CYAN_GLOW, FIRE_GLOW))
        made.append(hips)
    return made


def main():
    coll = fresh("EmberfallIsland_Expedition_Cast")
    build_emberfall_cast(coll)
    clean_export_glb(HERE / "EmberfallIsland_Expedition_Cast.glb")
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "EmberfallIsland_Expedition_Cast.blend"), compress=True)
    print(f"Exported {HERE / 'EmberfallIsland_Expedition_Cast.blend'} and .glb")

    if "--no-renders" not in sys.argv:
        from avalon1928_kit import stage, shoot
        stage(sun=(40, 20, 140), strength=3.0, sky="a9c8d8", sky_strength=0.80)
        shoot("emberfall_cast.png", (0.6, -19.5, 4.4), (0.6, 0.0, 1.05), 26, (1600, 780))


if __name__ == "__main__":
    main()
