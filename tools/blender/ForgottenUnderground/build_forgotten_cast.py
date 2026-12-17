"""Avalon-style The Forgotten Underground Dwellers, Rail Crews, Explorers & Phantom Entities (Blender 5.3).

Exports:
  ForgottenUnderground_Dwellers_Cast.blend
  ForgottenUnderground_Dwellers_Cast.glb
Renders:
  forgotten_underground_cast.png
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


def build_forgotten_cast(coll, origin=(0.0, 0.0, 0.0)):
    """Build 10 distinct subway dwellers, rail engineers, divers, hydro-farmers & Phantom Conductor."""
    cast_defs = [
        # Row 1 (Back, y=+2.0)
        ("Cast_Sub_TunnelGuide",     (-6.4,  2.0), pi, dict(outfit="hivis",    coat=ORANGE,    pants=COAL,  trim=GOLD,      skin="d88e61", hair="1c1a1c", hat="hardhat", prop="lantern")),
        ("Cast_Sub_RailEngineer",    (-3.2,  2.0), pi, dict(outfit="apron",    coat=NAVY,      pants=INK,   trim=MARIGOLD,  skin="f2b98f", hair="4c3527", hat="cap",     prop="wrench")),
        ("Cast_Sub_HydroFarmer",     ( 0.0,  2.0), pi, dict(outfit="cardigan", coat=IRONGREEN, pants=COAL,  trim=LEAF,      skin="bf7651", hair="221d24", hat="beanie",  prop="crate")),
        ("Cast_Sub_MarketTrader",    ( 3.2,  2.0), pi, dict(outfit="blazer",   coat=BRICK,     pants=TEAK,  trim=CREAM,     skin="e7a777", hair="b8b4ad", beard="full", hat="fedora", prop="ledger")),
        ("Cast_Sub_DiverSalvager",   ( 6.4,  2.0), pi, dict(outfit="hivis",    coat=TEAL,      pants=NAVY,  trim=CYAN_GLOW, skin="ad6849", hair="1b1a1d", glasses="goggles", prop="flare")),
        # Row 2 (Front, y=-2.0)
        ("Cast_Sub_GuardWatch",      (-5.6, -2.0), pi, dict(outfit="blazer",   coat=COAL,      pants=INK,   trim=STEEL,     skin="935940", hair="3d2d22", hat="cap",     prop="torch")),
        ("Cast_Sub_PhantomScholar",  (-2.2, -2.0), pi, dict(outfit="blazer",   coat=PLUM,      pants=COAL,  trim=GOLD,      skin="ffc99c", hair="5c3c28", glasses="round", prop="astrolabe")),
        ("Cast_Sub_Medic",           ( 1.2, -2.0), pi, dict(outfit="apron",    coat=SNOW,      pants=NAVY,  trim=RED,       skin="edb18c", hair="1c1a1c", hat="none",    prop="medkit")),
        ("Cast_Sub_SignalTech",      ( 4.4, -2.0), pi, dict(outfit="hivis",    coat=MARIGOLD,  pants=COAL,  trim=CYAN_GLOW, skin="d88e61", hair="2c201b", hat="hardhat", prop="radio")),
        ("Entity_PhantomConductor",  ( 7.6, -2.0), pi, dict(outfit="blazer",   coat=CYAN_GLOW, pants=NAVY,  trim=GOLD,      skin=CYAN_GLOW,hair=SNOW,     hat="cap",     prop="bell")),
    ]
    made = []
    for cid, (lx, ly), rot, spec in cast_defs:
        cfg = {
            "id": cid,
            "outfit": spec["outfit"],
            "hair_style": "short",
            "beard": spec.get("beard", "none"),
            "hat": spec["hat"] if spec.get("hat") in ("cap", "beanie", "fedora", "none") else "none",
            "glasses": spec.get("glasses", "none"),
            "bag": "none",
            "prop": "none",
            "eyebrows": True,
            "blush": spec["skin"] != CYAN_GLOW,
        }
        parts = npcs.build_npc(coll, cfg)
        px, py = origin[0] + lx, origin[1] + ly
        hips = npcs.assemble_character(cid, parts, (px, py), rot, coll, pose_fn=npcs.p_hold)
        hips.location.z += origin[2]

        if spec.get("hat") == "hardhat":
            acc = Builder()
            acc.lathe([(0.24, 0.23, 0.23, 0.0, 0.0), (0.36, 0.20, 0.20, 0.0, 0.0), (0.45, 0.08, 0.08, 0.0, 0.0)], MARIGOLD, 12)
            acc.box(0.0, -0.17, 0.36, 0.08, 0.05, 0.06, LAMPGLOW)
            aob = acc.build_mesh(f"{cid}_HardHat", coll)
            aob.parent = parts["Head"]

        pr = spec.get("prop")
        pm = Builder()
        if pr == "lantern":
            pm.rod((0.0, 0.0, -0.02), (0.0, 0.0, 0.22), 0.02, GOLD, 6)
            pm.cbox(0.0, 0.0, 0.08, 0.14, 0.14, 0.20, LAMPGLOW, 0.02)
        elif pr == "wrench":
            pm.box(0.0, 0.0, 0.14, 0.04, 0.06, 0.38, STEEL)
            pm.cbox(0.0, 0.0, 0.33, 0.04, 0.14, 0.09, CHROME, 0.01)
        elif pr == "crate":
            pm.cbox(0.0, 0.04, 0.06, 0.24, 0.20, 0.18, TEAK, 0.02)
            pm.ball(-0.04, 0.04, 0.17, 0.06, LEAF, 6, 4)
            pm.ball( 0.05, 0.04, 0.17, 0.05, CYAN_GLOW, 6, 4)
        elif pr == "ledger":
            pm.cbox(0.0, 0.0, 0.06, 0.24, 0.30, 0.06, BRICK, 0.01)
            pm.box(0.0, 0.0, 0.095, 0.18, 0.24, 0.02, CREAM)
        elif pr == "flare":
            pm.rod((0.0, 0.0, -0.04), (0.0, 0.0, 0.24), 0.028, RED, 8)
            pm.ball(0.0, 0.0, 0.28, 0.075, FIRE_GLOW, 6, 4)
        elif pr == "torch":
            pm.rod((0.0, 0.0, -0.02), (0.0, -0.22, 0.06), 0.032, COAL, 8)
            pm.disc(0.0, -0.23, 0.06, 0.045, 0.02, LAMPGLOW, "y", 8)
        elif pr == "astrolabe":
            pm.disc(0.0, 0.0, 0.10, 0.14, 0.03, GOLD, "y", 10)
            pm.ball(0.0, 0.0, 0.10, 0.045, CYAN_GLOW, 6, 4)
        elif pr == "medkit":
            pm.cbox(0.0, 0.0, 0.06, 0.22, 0.14, 0.18, SNOW, 0.02)
            pm.box(0.0, -0.08, 0.06, 0.10, 0.02, 0.04, RED)
            pm.box(0.0, -0.08, 0.06, 0.04, 0.02, 0.10, RED)
        elif pr == "radio":
            pm.cbox(0.0, 0.0, 0.08, 0.12, 0.08, 0.18, COAL, 0.015)
            pm.rod((0.04, 0.0, 0.16), (0.04, 0.0, 0.36), 0.012, CHROME, 5)
        elif pr == "bell":
            pm.cone(0.0, 0.0, 0.06, 0.11, 0.03, 0.16, GOLD, n=10)
            pm.ball(0.0, 0.0, 0.22, 0.045, CYAN_GLOW, 6, 4)
        pob = pm.build_mesh(f"{cid}_Prop", coll)
        pob.parent = parts["Hand_R"]
        pob.location = (0.0, 0.06, -0.02)

        pal = {
            SKIN: spec["skin"],
            HAIR: spec["hair"],
            COAT: spec["coat"],
            PANTS: spec["pants"],
            TRIM: spec["trim"],
            KNIT: spec["coat"],
            IRIS: CHROME if spec["skin"] == CYAN_GLOW else "2a4a6e",
            BLACK: INK,
            GOLD: GOLD,
            wk.WHISKERS: spec["hair"],
            npcs.SILVER: CHROME,
        }
        avalon_paint(family(hips), palette=pal, tag=cid, emissive_hexes=wk.kit.EMISSIVE + (CYAN_GLOW, FIRE_GLOW))
        made.append(hips)
    return made


def main():
    coll = fresh("ForgottenUnderground_Dwellers_Cast")
    build_forgotten_cast(coll)
    clean_export_glb(HERE / "ForgottenUnderground_Dwellers_Cast.glb")
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "ForgottenUnderground_Dwellers_Cast.blend"), compress=True)
    print(f"Exported {HERE / 'ForgottenUnderground_Dwellers_Cast.blend'} and .glb")

    if "--no-renders" not in sys.argv:
        from avalon1928_kit import stage, shoot
        stage(sun=(40, 20, 140), strength=3.0, sky="a9c8d8", sky_strength=0.80)
        shoot("forgotten_underground_cast.png", (0.6, -19.5, 4.4), (0.6, 0.0, 1.05), 26, (1600, 780))


if __name__ == "__main__":
    main()
