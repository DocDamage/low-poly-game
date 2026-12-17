"""Avalon-style Underground Shopping District Performers, Shopkeepers, Tenants & Secret Agents (Blender 5.3).

Exports:
  UndergroundShoppingDistrict_Performers_Cast.blend
  UndergroundShoppingDistrict_Performers_Cast.glb
Renders:
  underground_cast.png
"""

import math
import sys
from math import cos, pi, radians, sin, tau
from pathlib import Path

import bpy

BLENDER_ROOT = Path(__file__).resolve().parents[1]
if str(BLENDER_ROOT) not in sys.path:
    sys.path.insert(0, str(BLENDER_ROOT))

import avalon_world_kit as wk
from avalon_world_kit import (
    AMBER, BLACK, BRICK, CANVAS, CHROME, CLAY, CLEAR_GLASS, COAL, COAT, COPPER,
    CREAM, FIRE_GLOW, GLASS, GLOW, GOLD, HAIR, INK, IRIS, IRONGREEN, JUMPSUIT,
    KNIT, LAMPGLOW, LEAF, MARIGOLD, MOSS, NAVY, OCHRE, OLIVE, ORANGE, PANTS,
    PLUM, RED, RUST, RUST_RED, SAFELIGHT, SAGE, SAIL, SAND, SEAL, SKIN, SLATE,
    SNOW, STEEL, STONE, STRAW, TEAK, TEAL, TIRE, TRIM, Builder, Piece,
    avalon_paint, clean_export_glb, family, fresh, npcs,
)

HERE = wk.kit.HERE = Path(__file__).resolve().parent
CYAN_GLOW = "4ef0ff"


def build_underground_cast(coll, origin=(0.0, 0.0, 0.0), showcase=False):
    """Build 12 distinct performers, shopkeepers, apartment tenants & secret business operatives."""
    # When showcase=True, line everyone cleanly in two staggered rows facing -Y camera
    cast_defs = [
        # Row 1 (Back, y=+1.8): 6 Performers & Curators
        ("Cast_Perf_FireJuggler",    (-7.5,  1.8), pi, dict(outfit="cardigan", coat=ORANGE,    pants=INK,   trim=GOLD,      skin="d88e61", hair="1c1a1c", hat="beanie", prop="torch")),
        ("Cast_Perf_ChromeStatue",   (-4.5,  1.8), pi, dict(outfit="blazer",   coat=CHROME,    pants=STEEL, trim=CHROME,    skin=CHROME,   hair=STEEL,    hat="tophat", prop="cane")),
        ("Cast_Perf_SaxBusker",      (-1.5,  1.8), pi, dict(outfit="blazer",   coat=NAVY,      pants=COAL,  trim=GOLD,      skin="935940", hair="221d24", hat="fedora", prop="sax")),
        ("Cast_Perf_BoomboxDancer",  ( 1.5,  1.8), pi, dict(outfit="hivis",    coat=TEAL,      pants=NAVY,  trim=SAIL,      skin="bf7651", hair="1b1a1d", hat="cap",    prop="boombox")),
        ("Cast_Perf_StreetMagician", ( 4.5,  1.8), pi, dict(outfit="blazer",   coat=PLUM,      pants=INK,   trim=GOLD,      skin="ffc99c", hair="4c3527", hat="tophat", prop="wand")),
        ("Cast_Shop_Clockmaker",     ( 7.5,  1.8), pi, dict(outfit="apron",    coat=TEAK,      pants=COAL,  trim=GOLD,      skin="f2b98f", hair="b8b4ad", beard="full", glasses="round", prop="clock")),
        # Row 2 (Front, y=-1.8): perspective-staggered so zero bodies overlap along camera rays!
        ("Cast_Shop_NoodleChef",     (-4.8, -1.8), pi, dict(outfit="apron",    coat=SNOW,      pants=INK,   trim=RED,       skin="edb18c", hair="1c1a1c", hat="cap",    prop="bowl")),
        ("Cast_Tenant_Artist",       (-2.4, -1.8), pi, dict(outfit="cardigan", coat=SAIL,      pants=BRICK, trim=OCHRE,     skin="e7a777", hair="b64b2e", hat="beanie", prop="palette")),
        ("Cast_Tenant_Courier",      ( 0.0, -1.8), pi, dict(outfit="hivis",    coat=MARIGOLD,  pants=NAVY,  trim=CYAN_GLOW, skin="ad6849", hair="2c201b", hat="cap",    prop="parcel")),
        ("Cast_Secret_SpeakeasyBoss",( 2.4, -1.8), pi, dict(outfit="blazer",   coat=RUST_RED,  pants=INK,   trim=GOLD,      skin="d88e61", hair="221d24", hat="fedora", prop="goblet")),
        ("Cast_Secret_CyberFixer",   ( 4.8, -1.8), pi, dict(outfit="hivis",    coat=COAL,      pants=INK,   trim=CYAN_GLOW, skin="bf7651", hair="1c1c1e", glasses="goggles", prop="chip")),
        ("Cast_Secret_MasterForger", ( 7.2, -1.8), pi, dict(outfit="apron",    coat=IRONGREEN, pants=COAL,  trim=BRICK,     skin="ffc99c", hair="5c3c28", glasses="round", prop="scroll")),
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
            "blush": spec["skin"] != CHROME,
        }
        parts = npcs.build_npc(coll, cfg)
        px, py = origin[0] + lx, origin[1] + ly
        pose = npcs.p_hold if spec.get("prop") else None
        hips = npcs.assemble_character(cid, parts, (px, py), rot, coll, pose_fn=pose)
        hips.location.z += origin[2]

        if spec.get("hat") == "tophat":
            acc = Builder()
            col_h = STEEL if spec["coat"] == CHROME else INK
            band_h = CHROME if spec["coat"] == CHROME else PLUM
            acc.disc(0.0, 0.0, 0.30, 0.28, 0.04, col_h, "z", 12)
            acc.lathe([(0.32, 0.18, 0.18, 0.0, 0.0), (0.38, 0.185, 0.185, 0.0, 0.0)], band_h, 12)
            acc.lathe([(0.38, 0.18, 0.18, 0.0, 0.0), (0.58, 0.19, 0.19, 0.0, 0.0)], col_h, 12)
            aob = acc.build_mesh(f"{cid}_Tophat", coll)
            aob.parent = parts["Head"]

        pr = spec.get("prop")
        if pr:
            pm = Builder()
            if pr == "torch":
                pm.rod((0.0, 0.0, -0.05), (0.0, 0.0, 0.38), 0.024, TEAK, 6)
                pm.cone(0.0, 0.0, 0.44, 0.08, 0.015, 0.22, FIRE_GLOW, n=7)
                pm.ball(0.0, 0.0, 0.40, 0.055, LAMPGLOW, 6, 4)
            elif pr == "cane":
                pm.rod((0.0, 0.0, -0.70), (0.0, 0.0, 0.14), 0.02, CHROME, 6)
                pm.ball(0.0, 0.0, 0.16, 0.045, CHROME, 7, 5)
            elif pr == "sax":
                pm.strand([(0.0, 0.0, 0.24, 0.022), (0.0, 0.08, 0.04, 0.032), (0.0, 0.16, 0.08, 0.075)], GOLD, 8)
            elif pr == "boombox":
                pm.cbox(0.0, 0.04, 0.06, 0.38, 0.14, 0.22, STEEL, 0.02)
                for sx in (-0.11, 0.11):
                    pm.disc(sx, 0.11, 0.06, 0.07, 0.02, INK, "y", 10)
            elif pr == "wand":
                pm.rod((0.0, 0.0, 0.0), (0.0, 0.12, 0.38), 0.014, INK, 6)
                pm.ball(0.0, 0.12, 0.40, 0.03, LAMPGLOW, 6, 4)
            elif pr == "clock":
                pm.disc(0.0, 0.05, 0.06, 0.16, 0.05, GOLD, "y", 12)
                pm.disc(0.0, 0.08, 0.06, 0.12, 0.02, CREAM, "y", 10)
            elif pr == "bowl":
                pm.lathe([(0.0, 0.06, 0.06, 0.06, 0.0), (0.10, 0.14, 0.14, 0.06, 0.0)], RED, 10)
                pm.ball(0.0, 0.06, 0.11, 0.09, CREAM, 7, 5)
            elif pr == "palette":
                pm.disc(0.0, 0.04, 0.06, 0.18, 0.02, TEAK, "y", 10)
                for i, pc in enumerate((RED, GOLD, CYAN_GLOW, LEAF)):
                    pm.ball(-0.08 + i * 0.05, 0.06, 0.06 + (i % 2) * 0.05, 0.025, pc, 5, 4)
            elif pr == "parcel":
                pm.cbox(0.0, 0.04, 0.06, 0.24, 0.20, 0.18, CLAY, 0.02)
            elif pr == "goblet":
                pm.lathe([(-0.02, 0.05, 0.05, 0.05, 0.0), (0.06, 0.018, 0.018, 0.05, 0.0), (0.14, 0.07, 0.07, 0.05, 0.0)], GOLD, 8)
            elif pr == "chip":
                pm.box(0.0, 0.05, 0.08, 0.18, 0.03, 0.14, CYAN_GLOW)
            elif pr == "scroll":
                pm.rod((0.0, 0.04, -0.08), (0.0, 0.08, 0.22), 0.038, SAIL, 8)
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
            IRIS: CHROME if spec["skin"] == CHROME else "2a4a6e",
            BLACK: INK,
            GOLD: GOLD,
            wk.WHISKERS: spec["hair"],
            npcs.SILVER: CHROME,
        }
        avalon_paint(family(hips), palette=pal, tag=cid, emissive_hexes=wk.kit.EMISSIVE + (CYAN_GLOW, FIRE_GLOW))
        made.append(hips)
    return made


def main():
    coll = fresh("UndergroundShoppingDistrict_Performers_Cast")
    c_cs = bpy.data.collections.new("Underground_Performers_And_Denizens")
    bpy.context.scene.collection.children.link(c_cs)

    build_underground_cast(c_cs, origin=(0.0, 0.0, 0.0), showcase=True)

    clean_export_glb(HERE / "UndergroundShoppingDistrict_Performers_Cast.glb")
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "UndergroundShoppingDistrict_Performers_Cast.blend"), compress=True)
    print(f"Exported {HERE / 'UndergroundShoppingDistrict_Performers_Cast.blend'} and .glb")

    if "--no-renders" not in sys.argv:
        from avalon1928_kit import stage, shoot
        stage(sun=(48, 0, 145), strength=3.1, sky="a9c8d8", sky_strength=0.82)
        shoot("underground_cast.png", (0.0, -16.0, 4.4), (0.0, 0.0, 1.05), 32, (1600, 780))


if __name__ == "__main__":
    main()
