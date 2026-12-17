"""Avalon-style The Lost Mall Paranormal Investigators, Explorers, Staff & Spectral Entities (Blender 5.3).

Exports:
  LostMall_Investigators_And_Entities.blend
  LostMall_Investigators_And_Entities.glb
Renders:
  lost_mall_cast.png
"""

import math
import sys
from math import cos, pi, radians, sin, tau
from pathlib import Path

import bpy

HERE_DIR = Path(__file__).resolve().parent
BLENDER_ROOT = HERE_DIR.parent
for d in (BLENDER_ROOT, HERE_DIR):
    if str(d) not in sys.path:
        sys.path.insert(0, str(d))

import avalon_world_kit as wk
from avalon_world_kit import (
    AMBER, BEACH, BLACK, BRICK, CANVAS, CHROME, CLAY, CLEAR_GLASS, COAL, COAT,
    COPPER, CREAM, FIRE_GLOW, GLASS, GLOW, GOLD, HAIR, HEDGE, INK, IRIS,
    IRONGREEN, JUMPSUIT, KNIT, LAMPGLOW, LAWN, LEAF, MARIGOLD, MOSS, NAVY,
    OCHRE, OLIVE, ORANGE, PALE, PANTS, PLUM, RED, RUST, RUST_RED, SAFELIGHT,
    SAGE, SAIL, SAND, SEAL, SKIN, SLATE, SNOW, STEEL, STONE, STRAW, TEAK, TEAL,
    TIRE, TRIM, Builder, Piece, avalon_paint, clean_export_glb, family, fresh,
    npcs,
)

HERE = wk.kit.HERE = HERE_DIR
CYAN_GLOW = "4ef0ff"
ECTO_GREEN = "68ffb8"


def build_lost_mall_cast(coll, origin=(0.0, 0.0, 0.0), showcase=False):
    """Build 10 themed characters: 4 ghost hunters, 2 cave explorers, 2 staff & 2 mall entities."""
    cast_defs = [
        # Row 1 (Back, y=+2.0) — perspective-staggered X gaps so zero overlap along camera rays!
        ("Cast_Para_LeadHunter",     (-6.4,  2.0), pi, dict(outfit="hivis",    coat=NAVY,      pants=COAL,  trim=CYAN_GLOW, skin="d88e61", hair="1c1a1c", hat="cap",    prop="emf")),
        ("Cast_Para_TechAnalyst",    (-3.2,  2.0), pi, dict(outfit="cardigan", coat=SLATE,     pants=INK,   trim=AMBER,     skin="f2b98f", hair="4c3527", glasses="goggles", prop="flir")),
        ("Cast_Para_AudioMedium",    ( 0.0,  2.0), pi, dict(outfit="blazer",   coat=PLUM,      pants=COAL,  trim=GOLD,      skin="ffc99c", hair="221d24", hat="beanie", prop="boommic")),
        ("Cast_Para_OccultArchivist",( 3.2,  2.0), pi, dict(outfit="blazer",   coat=BRICK,     pants=INK,   trim=CREAM,     skin="bf7651", hair="b8b4ad", beard="full", glasses="round", prop="ledger")),
        ("Cast_Urbex_Photographer",  ( 6.4,  2.0), pi, dict(outfit="cardigan", coat=TEAK,      pants=NAVY,  trim=MARIGOLD,  skin="e7a777", hair="b64b2e", hat="beanie", prop="camera")),
        # Row 2 (Front, y=-2.0) — offset +1.6 X relative to Row 1
        ("Cast_Cave_Mapper",         (-5.6, -2.0), pi, dict(outfit="hivis",    coat=ORANGE,    pants=COAL,  trim=GOLD,      skin="935940", hair="1b1a1d", hat="hardhat", prop="flare")),
        ("Cast_Mall_NightWatchman",  (-2.2, -2.0), pi, dict(outfit="blazer",   coat=NAVY,      pants=NAVY,  trim=GOLD,      skin="d88e61", hair="3d2d22", hat="cap",     prop="torch")),
        ("Cast_Elev_Tech",           ( 1.2, -2.0), pi, dict(outfit="hivis",    coat=MARIGOLD,  pants=COAL,  trim=STEEL,     skin="ad6849", hair="2c201b", hat="hardhat", prop="wrench")),
        ("Entity_DisplayMannequin",  ( 4.4, -2.0), pi, dict(outfit="blazer",   coat=CREAM,     pants=SAIL,  trim=GOLD,      skin=SNOW,     hair=PLUM,     hat="none",    prop="hanger")),
        ("Entity_ShadowSpecter",     ( 7.6, -2.0), pi, dict(outfit="blazer",   coat=ECTO_GREEN,pants=TEAL,  trim=CYAN_GLOW, skin=CYAN_GLOW,hair=NAVY,     hat="hood",    prop="orb")),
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
            "blush": spec["skin"] not in (SNOW, CYAN_GLOW),
        }
        parts = npcs.build_npc(coll, cfg)
        px, py = origin[0] + lx, origin[1] + ly
        pose = npcs.p_hold if spec.get("prop") else None
        hips = npcs.assemble_character(cid, parts, (px, py), rot, coll, pose_fn=pose)
        hips.location.z += origin[2]

        # Custom hats (hardhat / spectral hood)
        hat = spec.get("hat")
        if hat == "hardhat":
            acc = Builder()
            acc.lathe([(0.24, 0.23, 0.23, 0.0, 0.0), (0.36, 0.20, 0.20, 0.0, 0.0), (0.45, 0.08, 0.08, 0.0, 0.0)], MARIGOLD, 12)
            acc.box(0.0, 0.0, 0.44, 0.08, 0.24, 0.07, GOLD)
            acc.box(0.0, -0.17, 0.36, 0.08, 0.05, 0.06, LAMPGLOW)
            aob = acc.build_mesh(f"{cid}_HardHat", coll)
            aob.parent = parts["Head"]
        elif hat == "hood":
            acc = Builder()
            acc.cone(0.0, 0.0, 0.24, 0.28, 0.08, 0.36, TEAL, n=8)
            aob = acc.build_mesh(f"{cid}_Hood", coll)
            aob.parent = parts["Head"]

        pr = spec.get("prop")
        if pr:
            pm = Builder()
            if pr == "emf":
                pm.cbox(0.0, 0.0, 0.08, 0.14, 0.22, 0.08, COAL, 0.015)
                pm.box(0.0, -0.02, 0.13, 0.10, 0.08, 0.02, CYAN_GLOW)
                pm.rod((0.04, 0.06, 0.10), (0.04, 0.06, 0.34), 0.015, CHROME, 6)
            elif pr == "flir":
                pm.cbox(0.0, 0.0, 0.10, 0.16, 0.20, 0.16, COAL, 0.02)
                pm.lathe([(-0.14, 0.05, 0.05, 0.0, 0.0), (-0.06, 0.06, 0.06, 0.0, 0.0)], STEEL, 10)
                pm.box(0.0, 0.11, 0.10, 0.12, 0.02, 0.10, FIRE_GLOW)
            elif pr == "boommic":
                pm.rod((0.0, -0.20, 0.05), (0.0, 0.36, 0.18), 0.016, STEEL, 6)
                pm.cbox(0.0, 0.42, 0.20, 0.09, 0.18, 0.09, COAL, 0.02)
            elif pr == "ledger":
                pm.cbox(0.0, 0.0, 0.06, 0.24, 0.30, 0.06, RUST_RED, 0.01)
                pm.box(0.0, 0.0, 0.095, 0.18, 0.24, 0.02, CREAM)
            elif pr == "camera":
                pm.cbox(0.0, 0.0, 0.08, 0.18, 0.12, 0.12, COAL, 0.015)
                pm.rod((0.0, -0.06, 0.08), (0.0, -0.15, 0.08), 0.045, STEEL, 8)
                pm.box(0.0, 0.0, 0.18, 0.10, 0.06, 0.05, LAMPGLOW)
            elif pr == "flare":
                pm.rod((0.0, 0.0, -0.04), (0.0, 0.0, 0.24), 0.028, RED, 8)
                pm.ball(0.0, 0.0, 0.28, 0.075, FIRE_GLOW, 6, 4)
            elif pr == "torch":
                pm.rod((0.0, 0.0, -0.02), (0.0, -0.22, 0.06), 0.032, COAL, 8)
                pm.disc(0.0, -0.23, 0.06, 0.045, 0.02, LAMPGLOW, "y", 8)
            elif pr == "wrench":
                pm.box(0.0, 0.0, 0.14, 0.04, 0.06, 0.38, STEEL)
                pm.cbox(0.0, 0.0, 0.33, 0.04, 0.14, 0.09, CHROME, 0.01)
            elif pr == "hanger":
                pm.rod((-0.18, 0.0, 0.14), (0.18, 0.0, 0.14), 0.014, GOLD, 6)
                pm.box(0.0, 0.0, 0.02, 0.22, 0.05, 0.22, PLUM)
            elif pr == "orb":
                pm.ball(0.0, 0.0, 0.18, 0.11, CYAN_GLOW, 8, 6)
            pob = pm.build_mesh(f"{cid}_Prop", coll)
            pob.parent = parts["Hand_R"]

        pal = {
            SKIN: spec["skin"],
            HAIR: spec["hair"],
            COAT: spec["coat"],
            PANTS: spec["pants"],
            TRIM: spec["trim"],
            KNIT: spec["coat"],
            IRIS: CHROME if spec["skin"] in (SNOW, CYAN_GLOW) else "2a4a6e",
            BLACK: INK,
            GOLD: GOLD,
            wk.WHISKERS: spec["hair"],
            npcs.SILVER: CHROME,
        }
        avalon_paint(
            family(hips),
            palette=pal,
            tag=cid,
            emissive_hexes=wk.kit.EMISSIVE + (CYAN_GLOW, ECTO_GREEN),
        )
        made.append(hips)
    return made


def main():
    coll = fresh("LostMall_Investigators_And_Entities")
    build_lost_mall_cast(coll, showcase=True)
    clean_export_glb(HERE / "LostMall_Investigators_And_Entities.glb")
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "LostMall_Investigators_And_Entities.blend"), compress=True)
    print(f"Exported {HERE / 'LostMall_Investigators_And_Entities.blend'} and .glb")

    if "--no-renders" not in sys.argv:
        from avalon1928_kit import stage, shoot
        stage(sun=(40, 20, 140), strength=3.0, sky="a9c8d8", sky_strength=0.80)
        shoot("lost_mall_cast.png", (0.6, -18.5, 4.4), (0.6, 0.0, 1.05), 28, (1600, 860))


if __name__ == "__main__":
    main()
