"""Avalon-style Horizon Observatory Astronomers, Cable-Car Crew & Signal Researchers (Blender 5.3).

Exports:
  HorizonObservatory_Crew_Cast.blend
  HorizonObservatory_Crew_Cast.glb
Renders:
  observatory_cast.png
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


def build_observatory_cast(coll, origin=(0.0, 0.0, 0.0), showcase=True):
    """Build 12 distinct observatory astronomers, engineers, cable-car operators & signal analysts."""
    # Back row (y=+1.8): -7.5..-1.5..+7.5; Front row (y=-1.8): -4.8..+7.2 (perspective-staggered!)
    cast_defs = [
        # Row 1 (Back, y=+1.8): Observatory Staff & Dome Engineers
        ("Cast_Obs_ChiefAstronomer",    (-7.5,  1.8), pi, dict(outfit="blazer",   coat=NAVY,      pants=COAL,  trim=GOLD,      skin="f2b98f", hair="b8b4ad", beard="full", glasses="round", hat="none",   prop="spyglass")),
        ("Cast_Obs_DomeEngineer",       (-4.5,  1.8), pi, dict(outfit="hivis",    coat=MARIGOLD,  pants=NAVY,  trim=CHROME,    skin="bf7651", hair="1c1a1c", hat="hardhat", prop="wrench")),
        ("Cast_Obs_RadioAnalyst",       (-1.5,  1.8), pi, dict(outfit="cardigan", coat=TEAL,      pants=INK,   trim=CYAN_GLOW, skin="edb18c", hair="4c3527", glasses="round", hat="headset", prop="tablet")),
        ("Cast_Obs_SpectrumTech",       ( 1.5,  1.8), pi, dict(outfit="apron",    coat=SNOW,      pants=COAL,  trim=TEAL,      skin="ffc99c", hair="8a3f28", glasses="round", hat="none",   prop="prism")),
        ("Cast_Obs_NightObserver",      ( 4.5,  1.8), pi, dict(outfit="cardigan", coat=INK,       pants=NAVY,  trim=AMBER,     skin="d88e61", hair="221d24", hat="beanie",  prop="starchart")),
        ("Cast_Obs_CableOperator",      ( 7.5,  1.8), pi, dict(outfit="blazer",   coat=RUST_RED,  pants=COAL,  trim=GOLD,      skin="935940", hair="1b1a1d", hat="cap",     prop="lantern")),
        # Row 2 (Front, y=-1.8): Researchers & Space-Signal Investigators
        ("Cast_Obs_ExoLinguist",        (-4.8, -1.8), pi, dict(outfit="cardigan", coat=PLUM,      pants=SLATE, trim=CYAN_GLOW, skin="e7a777", hair="b64b2e", glasses="round", hat="none",   prop="glyph")),
        ("Cast_Obs_SatelliteSpecialist",(-2.4, -1.8), pi, dict(outfit="hivis",    coat=ORANGE,    pants=COAL,  trim=SAIL,      skin="ad6849", hair="2c201b", hat="cap",     prop="dish_hand")),
        ("Cast_Obs_MountainGuide",      ( 0.0, -1.8), pi, dict(outfit="cardigan", coat=IRONGREEN, pants=TEAK,  trim=OCHRE,     skin="f2b98f", hair="5c3c28", hat="beanie",  prop="iceaxe")),
        ("Cast_Obs_SignalInvestigator", ( 2.4, -1.8), pi, dict(outfit="blazer",   coat=COAL,      pants=INK,   trim=CYAN_GLOW, skin="bf7651", hair="1c1a1c", glasses="goggles", hat="fedora", prop="scanner")),
        ("Cast_Obs_StarGazerVIP",       ( 4.8, -1.8), pi, dict(outfit="blazer",   coat=SAIL,      pants=NAVY,  trim=PLUM,      skin="ffc99c", hair="221d24", hat="fedora",  prop="binos")),
        ("Cast_Obs_EMWaveScout",        ( 7.2, -1.8), pi, dict(outfit="hivis",    coat=AMBER,     pants=COAL,  trim=RED,       skin="d88e61", hair="4c3527", hat="hardhat", prop="beacon")),
    ]

    made = []
    for cid, (lx, ly), rot, spec in cast_defs:
        cfg = {
            "id": cid,
            "outfit": spec["outfit"],
            "hair_style": "short",
            "beard": spec.get("beard", "none"),
            "hat": spec["hat"] if spec["hat"] in ("cap", "beanie", "fedora", "none") else "none",
            "glasses": spec.get("glasses", "none"),
            "bag": "none",
            "prop": "none",
            "eyebrows": True,
            "blush": True,
        }
        parts = npcs.build_npc(coll, cfg)
        px, py = origin[0] + lx, origin[1] + ly
        hips = npcs.assemble_character(cid, parts, (px, py), rot, coll, pose_fn=npcs.p_hold)
        hips.location.z += origin[2]

        hat = spec.get("hat")
        if hat in ("hardhat", "headset"):
            hb = Builder()
            if hat == "hardhat":
                hb.disc(0.0, 0.0, 0.02, 0.32, 0.04, MARIGOLD, "z", 12)
                hb.lathe([(0.02, 0.25, 0.25, 0.0, 0.0), (0.16, 0.21, 0.21, 0.0, 0.0), (0.24, 0.11, 0.11, 0.0, 0.0)], MARIGOLD, 12)
                hb.cbox(0.0, 0.24, 0.12, 0.12, 0.05, 0.08, LAMPGLOW, 0.01)
                hz = 0.27
            else:  # comms headset over head + side ear cups
                hb.cbox(-0.26, 0.0, 0.02, 0.08, 0.14, 0.16, COAL, 0.02)
                hb.cbox( 0.26, 0.0, 0.02, 0.08, 0.14, 0.16, COAL, 0.02)
                hb.cbox(-0.28, 0.0, 0.02, 0.04, 0.08, 0.08, CYAN_GLOW, 0.01)
                hb.cbox( 0.28, 0.0, 0.02, 0.04, 0.08, 0.08, CYAN_GLOW, 0.01)
                hb.cbox(0.0, 0.0, 0.24, 0.48, 0.06, 0.05, COAL, 0.01)
                hz = 0.08
            h_obj = hb.build_mesh(f"{cid}_Hat", coll)
            h_obj.parent = parts["Head"]
            h_obj.location = (0.0, 0.0, hz)

        pr = spec.get("prop")
        if pr:
            pb = Builder()
            if pr == "spyglass":
                pb.lathe([(0.0, 0.03, 0.03, 0.0, 0.0), (0.28, 0.045, 0.045, 0.0, 0.0),
                          (0.46, 0.065, 0.065, 0.0, 0.0)], GOLD, 10)
            elif pr == "wrench":
                pb.cbox(0.0, 0.06, 0.14, 0.06, 0.04, 0.42, CHROME, 0.01)
                pb.cbox(0.0, 0.06, 0.36, 0.14, 0.05, 0.10, CHROME, 0.01)
            elif pr == "tablet":
                pb.cbox(0.0, 0.06, 0.06, 0.28, 0.04, 0.22, COAL, 0.02)
                pb.cbox(0.0, 0.08, 0.06, 0.22, 0.02, 0.16, CYAN_GLOW, 0.01)
            elif pr == "prism":
                pb.lathe([(0.0, 0.08, 0.08, 0.0, 0.0), (0.22, 0.02, 0.02, 0.0, 0.0)], CYAN_GLOW, 6)
            elif pr == "starchart":
                pb.cbox(0.0, 0.06, 0.06, 0.30, 0.03, 0.22, NAVY, 0.01)
                pb.ball(-0.06, 0.08, 0.08, 0.025, GOLD, 5, 4)
                pb.ball( 0.06, 0.08, 0.04, 0.025, CYAN_GLOW, 5, 4)
            elif pr == "lantern":
                pb.cbox(0.0, 0.06, -0.04, 0.14, 0.14, 0.20, LAMPGLOW, 0.02)
                pb.cbox(0.0, 0.06,  0.08, 0.16, 0.16, 0.05, INK, 0.01)
            elif pr == "glyph":
                pb.cbox(0.0, 0.06, 0.06, 0.24, 0.05, 0.26, COAL, 0.02)
                pb.cbox(0.0, 0.09, 0.06, 0.14, 0.02, 0.14, CYAN_GLOW, 0.01)
            elif pr == "dish_hand":
                pb.lathe([(0.0, 0.03, 0.03, 0.06, 0.0), (0.14, 0.18, 0.18, 0.06, 0.0)], SAIL, 10)
                pb.ball(0.0, 0.06, 0.18, 0.035, CYAN_GLOW, 6, 4)
            elif pr == "iceaxe":
                pb.cbox(0.0, 0.04, 0.18, 0.04, 0.04, 0.64, TEAK, 0.01)
                pb.cbox(0.0, 0.06, 0.50, 0.04, 0.24, 0.06, CHROME, 0.01)
            elif pr == "scanner":
                pb.cbox(0.0, 0.06, 0.04, 0.16, 0.10, 0.22, COAL, 0.02)
                pb.rod((0.05, 0.06, 0.14), (0.05, 0.06, 0.34), 0.015, CYAN_GLOW, 6)
            elif pr == "binos":
                pb.cbox(-0.06, 0.06, 0.05, 0.09, 0.18, 0.09, INK, 0.02)
                pb.cbox( 0.06, 0.06, 0.05, 0.09, 0.18, 0.09, INK, 0.02)
            elif pr == "beacon":
                pb.cbox(0.0, 0.06, 0.02, 0.12, 0.12, 0.22, ORANGE, 0.02)
                pb.ball(0.0, 0.06, 0.18, 0.065, FIRE_GLOW, 7, 5)
            p_obj = pb.build_mesh(f"{cid}_Prop", coll)
            p_obj.parent = parts["Hand_R"]
            p_obj.location = (0.0, 0.06, -0.02)

        pal = {
            SKIN: spec["skin"], HAIR: spec["hair"], COAT: spec["coat"],
            PANTS: spec["pants"], TRIM: spec["trim"], KNIT: spec["coat"],
            IRIS: "2a4a6e", BLACK: INK, GOLD: GOLD,
            wk.WHISKERS: spec["hair"], npcs.SILVER: CHROME,
        }
        avalon_paint(family(hips), palette=pal, tag=cid,
                     emissive_hexes=wk.kit.EMISSIVE + (CYAN_GLOW, FIRE_GLOW))
        made.append(hips)
    return made


def main():
    coll = fresh("HorizonObservatory_Crew_Cast")
    c_cs = bpy.data.collections.new("Observatory_Crew_And_Researchers")
    bpy.context.scene.collection.children.link(c_cs)

    build_observatory_cast(c_cs, origin=(0.0, 0.0, 0.0), showcase=True)

    clean_export_glb(HERE / "HorizonObservatory_Crew_Cast.glb")
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "HorizonObservatory_Crew_Cast.blend"), compress=True)
    print(f"Exported {HERE / 'HorizonObservatory_Crew_Cast.blend'} and .glb")

    if "--no-renders" not in sys.argv:
        from avalon1928_kit import stage, shoot
        stage(sun=(48, 0, 145), strength=3.1, sky="a9c8d8", sky_strength=0.82)
        shoot("observatory_cast.png", (0.0, -16.2, 4.4), (0.0, 0.0, 1.05), 32, (1600, 780))


if __name__ == "__main__":
    main()
