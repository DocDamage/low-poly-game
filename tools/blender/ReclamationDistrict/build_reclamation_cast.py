"""Avalon-style The Reclamation District Cast: Sorters, Crane Operators, Scrapyard Salvagers & Techs (Blender 5.3).

Exports:
  ReclamationDistrict_Crew_Cast.blend
  ReclamationDistrict_Crew_Cast.glb
Renders:
  reclamation_cast.png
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


def build_reclamation_cast(coll, origin=(0.0, 0.0, 0.0)):
    """Build 10 distinct waste management workers, crane operators, hazmat techs & salvage specialists."""
    cast_defs = [
        ("Cast_Rec_ConveyorSorter",  (-6.4,  2.0), pi, dict(outfit="hivis",    coat=ORANGE,    pants=COAL,  trim=LEAF,      skin="d88e61", hair="1c1a1c", hat="hardhat_g", prop="grabber")),
        ("Cast_Rec_CraneOperator",   (-3.2,  2.0), pi, dict(outfit="hivis",    coat=MARIGOLD,  pants=NAVY,  trim=STEEL,     skin="f2b98f", hair="4c3527", hat="hardhat",   prop="radio")),
        ("Cast_Rec_ScrapSalvager",   ( 0.0,  2.0), pi, dict(outfit="apron",    coat=TEAK,      pants=COAL,  trim=RUST_RED,  skin="bf7651", hair="221d24", glasses="goggles",  prop="wrench")),
        ("Cast_Rec_GarbageDriver",   ( 3.2,  2.0), pi, dict(outfit="hivis",    coat=LEAF,      pants=IRONGREEN,trim=MARIGOLD,skin="e7a777", hair="b8b4ad", hat="cap",      prop="clipboard")),
        ("Cast_Rec_HazmatTech",      ( 6.4,  2.0), pi, dict(outfit="blazer",   coat=MARIGOLD,  pants=MARIGOLD,trim=COAL,   skin=SNOW,      hair=COAL,     hat="hood_hz",   prop="geiger")),
        ("Cast_Rec_AutoMechanic",    (-5.6, -2.0), pi, dict(outfit="apron",    coat=NAVY,      pants=INK,   trim=GOLD,      skin="935940", hair="1b1a1d", hat="cap",       prop="tireiron")),
        ("Cast_Rec_PlantEngineer",   (-2.2, -2.0), pi, dict(outfit="blazer",   coat=STEEL,     pants=COAL,  trim=CYAN_GLOW, skin="ffc99c", hair="5c3c28", hat="hardhat",   prop="tablet")),
        ("Cast_Rec_BulldozerOp",     ( 1.2, -2.0), pi, dict(outfit="hivis",    coat=ORANGE,    pants=TEAK,  trim=GOLD,      skin="ad6849", hair="2c201b", hat="hardhat",   prop="oilcan")),
        ("Cast_Rec_DepotDispatcher", ( 4.4, -2.0), pi, dict(outfit="cardigan", coat=SLATE,     pants=NAVY,  trim=CREAM,     skin="edb18c", hair="1c1a1c", glasses="round",   prop="ledger")),
        ("Cast_Rec_DrainageDiver",   ( 7.6, -2.0), pi, dict(outfit="hivis",    coat=TEAL,      pants=NAVY,  trim=ORANGE,    skin="d88e61", hair="3d2d22", glasses="goggles", prop="torch")),
    ]
    made = []
    for cid, (lx, ly), rot, spec in cast_defs:
        cfg = {
            "id": cid, "outfit": spec["outfit"], "hair_style": "short",
            "beard": "none",
            "hat": spec.get("hat", "none") if spec.get("hat") in ("cap", "beanie", "fedora", "none") else "none",
            "glasses": spec.get("glasses", "none"),
            "bag": "none", "prop": "none", "eyebrows": True, "blush": spec["skin"] != SNOW,
        }
        parts = npcs.build_npc(coll, cfg)
        hips = npcs.assemble_character(cid, parts, (origin[0] + lx, origin[1] + ly), rot, coll, pose_fn=npcs.p_hold)
        hips.location.z += origin[2]

        h_mode = spec.get("hat")
        if h_mode in ("hardhat", "hardhat_g"):
            acc = Builder()
            hcol = LEAF if h_mode == "hardhat_g" else MARIGOLD
            acc.lathe([(0.24, 0.23, 0.23, 0.0, 0.0), (0.36, 0.20, 0.20, 0.0, 0.0), (0.45, 0.08, 0.08, 0.0, 0.0)], hcol, 12)
            acc.box(0.0, -0.17, 0.36, 0.08, 0.05, 0.06, LAMPGLOW)
            aob = acc.build_mesh(f"{cid}_HardHat", coll)
            aob.parent = parts["Head"]
        elif h_mode == "hood_hz":
            acc = Builder()
            acc.cbox(0.0, -0.18, 0.08, 0.28, 0.08, 0.16, CYAN_GLOW, 0.02)
            acc.cone(0.0, 0.0, 0.25, 0.27, 0.09, 0.28, MARIGOLD, n=8)
            aob = acc.build_mesh(f"{cid}_HazHood", coll)
            aob.parent = parts["Head"]

        pr = spec["prop"]
        pm = Builder()
        if pr in ("grabber", "tireiron"):
            pm.rod((0.0, 0.0, -0.06), (0.0, 0.0, 0.44), 0.022, STEEL, 6)
            pm.cbox(0.0, 0.0, 0.46, 0.12, 0.05, 0.08, ORANGE if pr == "grabber" else CHROME, 0.01)
        elif pr in ("radio", "geiger"):
            pm.cbox(0.0, 0.0, 0.08, 0.13, 0.08, 0.18, COAL, 0.015)
            pm.rod((0.04, 0.0, 0.16), (0.04, 0.0, 0.38), 0.014, RED if pr == "geiger" else CHROME, 5)
        elif pr == "wrench":
            pm.box(0.0, 0.0, 0.14, 0.04, 0.06, 0.38, STEEL)
            pm.cbox(0.0, 0.0, 0.33, 0.04, 0.14, 0.09, CHROME, 0.01)
        elif pr in ("clipboard", "ledger", "tablet"):
            pm.cbox(0.0, 0.0, 0.06, 0.22, 0.28, 0.04, COAL if pr == "tablet" else TEAK, 0.01)
            pm.box(0.0, 0.0, 0.085, 0.16, 0.22, 0.015, CYAN_GLOW if pr == "tablet" else CREAM)
        elif pr == "oilcan":
            pm.lathe([(-0.02, 0.09, 0.09, 0.0, 0.0), (0.14, 0.06, 0.06, 0.0, 0.0)], RED, 8)
            pm.rod((0.0, -0.05, 0.12), (0.0, -0.20, 0.20), 0.012, GOLD, 5)
        elif pr == "torch":
            pm.rod((0.0, 0.0, -0.02), (0.0, -0.22, 0.06), 0.032, COAL, 8)
            pm.disc(0.0, -0.23, 0.06, 0.045, 0.02, LAMPGLOW, "y", 8)
        pob = pm.build_mesh(f"{cid}_Prop", coll)
        pob.parent = parts["Hand_R"]
        pob.location = (0.0, 0.06, -0.02)

        pal = {
            SKIN: spec["skin"], HAIR: spec["hair"], COAT: spec["coat"],
            PANTS: spec["pants"], TRIM: spec["trim"], KNIT: spec["coat"],
            IRIS: "2a4a6e", BLACK: INK, GOLD: GOLD, wk.WHISKERS: spec["hair"], npcs.SILVER: CHROME,
        }
        avalon_paint(family(hips), palette=pal, tag=cid, emissive_hexes=wk.kit.EMISSIVE + (CYAN_GLOW,))
        made.append(hips)
    return made


def main():
    coll = fresh("ReclamationDistrict_Crew_Cast")
    build_reclamation_cast(coll)
    clean_export_glb(HERE / "ReclamationDistrict_Crew_Cast.glb")
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "ReclamationDistrict_Crew_Cast.blend"), compress=True)
    print(f"Exported {HERE / 'ReclamationDistrict_Crew_Cast.blend'} and .glb")

    if "--no-renders" not in sys.argv:
        from avalon1928_kit import stage, shoot
        stage(sun=(40, 20, 140), strength=3.0, sky="a9c8d8", sky_strength=0.80)
        shoot("reclamation_cast.png", (0.6, -19.5, 4.4), (0.6, 0.0, 1.05), 26, (1600, 780))


if __name__ == "__main__":
    main()
