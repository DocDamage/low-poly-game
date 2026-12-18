"""Avalon-style Renaissance Castle Hotel Knights, Horses, Staff & VIP Guests (Blender 5.3).

Exports:
  RenaissanceCastleHotel_Knights_Guests_Cast.blend
  RenaissanceCastleHotel_Knights_Guests_Cast.glb
Renders:
  castle_knights_cast.png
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

# extra turn for the knight armour about the vertical axis (drawn facing +Y, as the face is)
KNIGHT_TURN = 0.0
SWORD_TIP = 0.6  # radians the hanging sword leans from straight down

HERE = wk.kit.HERE = Path(__file__).resolve().parent


def build_warhorse_with_knight(coll, name, pos, rot_z, caparison_col, herald_trim, armor_col,
                               feather_col, horse_coat=SAND, lance_dir=1.0):
    """Build a caparisoned tournament warhorse carrying a seated visored jousting knight."""
    root = bpy.data.objects.new(name, None)
    coll.objects.link(root)
    root.location = pos
    root.rotation_euler = (0.0, 0.0, rot_z)

    b = Builder()
    # Barrel torso & chest
    b.cbox(0.0, 0.0, 1.32, 0.72, 1.75, 0.68, horse_coat, 0.08)
    b.cbox(0.0, 0.88, 1.62, 0.44, 0.52, 0.62, horse_coat, 0.06)
    # Neck crest & armored chanfron head
    b.box(0.0, 1.10, 1.98, 0.28, 0.34, 0.56, horse_coat, tilt_x=radians(-28))
    b.box(0.0, 1.36, 2.26, 0.26, 0.46, 0.28, armor_col, tilt_x=radians(32))
    b.cbox(0.0, 1.48, 2.24, 0.30, 0.30, 0.22, caparison_col, 0.03)
    # Plumed crest on horse head
    b.cbox(0.0, 1.24, 2.52, 0.08, 0.26, 0.22, feather_col, 0.02)
    b.cbox(0.0, 1.22, 2.40, 0.12, 0.12, 0.12, GOLD, 0.02)
    # Four galloping legs + iron hooves
    legs = [
        (-0.24,  0.66,  18),
        ( 0.24,  0.66, -14),
        (-0.24, -0.66, -16),
        ( 0.24, -0.66,  18),
    ]
    for lx, ly, tilt in legs:
        b.box(lx, ly, 0.62, 0.15, 0.16, 0.92, horse_coat, tilt_x=radians(tilt))
        b.cbox(lx, ly + sin(radians(tilt)) * 0.42, 0.10, 0.18, 0.20, 0.16, COAL, 0.02)
    # Flowing tail
    b.box(0.0, -1.04, 1.30, 0.16, 0.20, 0.68, COAL, tilt_x=radians(26))
    # Caparison cloth barding skirts & heraldic bands
    b.cbox(0.0,  0.00, 1.18, 0.86, 1.92, 0.56, caparison_col, 0.04)
    b.cbox(0.0,  0.00, 0.90, 0.88, 1.94, 0.08, herald_trim, 0.01)
    b.cbox(-0.45, 0.0, 1.20, 0.04, 0.48, 0.34, herald_trim, 0.01)
    b.cbox( 0.45, 0.0, 1.20, 0.04, 0.48, 0.34, herald_trim, 0.01)
    # War saddle & cantle
    b.cbox(0.0, -0.04, 1.72, 0.56, 0.56, 0.16, TEAK, 0.03)
    b.cbox(0.0,  0.22, 1.84, 0.48, 0.12, 0.24, GOLD, 0.02)
    b.cbox(0.0, -0.28, 1.86, 0.50, 0.12, 0.26, GOLD, 0.02)
    # Seated armored knight torso, pauldrons & greaves
    b.cbox(0.0, -0.02, 2.16, 0.48, 0.34, 0.56, armor_col, 0.05)
    b.cbox(0.0, -0.02, 2.18, 0.52, 0.36, 0.14, caparison_col, 0.02)
    b.cbox(-0.30, 0.0, 2.38, 0.20, 0.24, 0.20, armor_col, 0.04)
    b.cbox( 0.30, 0.0, 2.38, 0.20, 0.24, 0.20, armor_col, 0.04)
    for sx in (-0.34, 0.34):
        b.box(sx, 0.14, 1.66, 0.16, 0.38, 0.18, armor_col, tilt_x=radians(30))
        b.cbox(sx, 0.24, 1.32, 0.14, 0.16, 0.42, armor_col, 0.03)
    # Great helm + slotted visor + plume
    b.cbox(0.0, 0.0, 2.66, 0.30, 0.32, 0.34, armor_col, 0.05)
    b.cbox(0.0, 0.17, 2.66, 0.22, 0.05, 0.06, COAL, 0.01)
    b.cbox(0.0, 0.08, 2.86, 0.10, 0.32, 0.20, feather_col, 0.03)
    # Heraldic Heater Shield on left arm
    b.box(-0.46, 0.28, 2.14, 0.06, 0.46, 0.56, caparison_col, tilt_z=radians(14))
    b.box(-0.49, 0.28, 2.14, 0.03, 0.12, 0.42, herald_trim, tilt_z=radians(14))
    # Right gauntlet holding lance rest
    b.cbox(0.42, 0.24, 2.16, 0.18, 0.34, 0.18, armor_col, 0.03)
    horse_obj = b.build_mesh(f"{name}_Mount", coll)
    horse_obj.parent = root

    lb = Builder()
    lb.lathe([(0.0, 0.05, 0.05, 0.0, 0.0), (0.45, 0.06, 0.06, 0.0, 0.0),
              (0.58, 0.16, 0.16, 0.0, 0.0), (0.72, 0.055, 0.055, 0.0, 0.0),
              (1.60, 0.045, 0.045, 0.0, 0.0), (2.80, 0.03, 0.03, 0.0, 0.0),
              (3.30, 0.012, 0.012, 0.0, 0.0)],
             herald_trim, 10)
    lb.lathe([(0.75, 0.058, 0.058, 0.0, 0.0), (1.45, 0.050, 0.050, 0.0, 0.0)], caparison_col, 10)
    lb.lathe([(2.00, 0.042, 0.042, 0.0, 0.0), (2.60, 0.035, 0.035, 0.0, 0.0)], caparison_col, 10)
    lb.lathe([(3.30, 0.022, 0.022, 0.0, 0.0), (3.55, 0.002, 0.002, 0.0, 0.0)], STEEL, 8)
    lance_obj = lb.build_mesh(f"{name}_Lance", coll)
    lance_obj.parent = root
    lance_obj.location = (0.46, -0.35, 2.12)
    lance_obj.rotation_euler = (radians(-90 * lance_dir), 0.0, 0.0)

    avalon_paint(family(root), tag=name)
    return root


def build_castle_cast(coll, origin=(0.0, 0.0, 0.0), showcase=False):
    """Build 2 mounted tournament knights + 10 castle hotel staff, nobles & entertainers."""
    made = []
    if showcase:
        made.append(build_warhorse_with_knight(
            coll, "Knight_Mounted_Crimson", (origin[0] - 4.8, origin[1] + 4.0, origin[2]),
            radians(150), RUST_RED, GOLD, CHROME, MARIGOLD, horse_coat=SAIL))
        made.append(build_warhorse_with_knight(
            coll, "Knight_Mounted_Azure", (origin[0] + 4.8, origin[1] + 4.0, origin[2]),
            radians(210), NAVY, CREAM, STEEL, TEAL, horse_coat=COAL))

    # 10 foot characters cleanly staggered across two rows so zero bodies overlap along camera rays!
    cast_defs = [
        # Row 1 (y=+0.8): Castle Staff & Foot Knights
        ("Cast_Hotel_Concierge",   (-6.0,  0.8), pi, dict(outfit="blazer",   coat=NAVY,      pants=INK,      trim=GOLD,     skin="f2b98f", hair="b8b4ad", hat="tophat", prop="key")),
        ("Cast_Hotel_Bellhop",     (-3.0,  0.8), pi, dict(outfit="blazer",   coat=RUST_RED,  pants=INK,      trim=GOLD,     skin="bf7651", hair="1c1a1c", hat="pillbox", prop="parcel")),
        ("Cast_Royal_Chef",        ( 0.0,  0.8), pi, dict(outfit="apron",    coat=SNOW,      pants=COAL,     trim=RED,      skin="edb18c", hair="4c3527", hat="toque",   prop="platter")),
        ("Cast_Knight_Silver",     ( 3.0,  0.8), pi, dict(outfit="hivis",    coat=CHROME,    pants=STEEL,    trim=GOLD,     skin="ffc99c", hair="221d24", hat="helm_s",  prop="sword")),
        ("Cast_Knight_Black",      ( 6.0,  0.8), pi, dict(outfit="hivis",    coat=COAL,      pants=STEEL,    trim=RUST_RED, skin="935940", hair="1b1a1d", hat="helm_b",  prop="halberd")),
        # Row 2 (y=-2.4): Perspective-staggered columns between Row 1!
        ("Cast_VIP_Duchess",       (-3.8, -2.4), pi, dict(outfit="cardigan", coat=PLUM,      pants=GOLD,     trim=CREAM,    skin="ffc99c", hair="8a3f28", hat="crown",   prop="fan")),
        ("Cast_VIP_Lord",          (-1.3, -2.4), pi, dict(outfit="blazer",   coat=IRONGREEN, pants=SAND,     trim=GOLD,     skin="e7a777", hair="2c201b", beard="full", hat="feather", prop="goblet")),
        ("Cast_Court_Jester",      ( 1.3, -2.4), pi, dict(outfit="hivis",    coat=MARIGOLD,  pants=RUST_RED, trim=TEAL,     skin="f2b98f", hair="1c1a1c", hat="jester",  prop="bauble")),
        ("Cast_Tournament_Herald", ( 3.8, -2.4), pi, dict(outfit="blazer",   coat=RED,       pants=NAVY,     trim=GOLD,     skin="d88e61", hair="5c3c28", hat="cap",     prop="trumpet")),
        ("Cast_Banquet_Minstrel",  ( 6.6, -2.4), pi, dict(outfit="cardigan", coat=TEAL,      pants=OCHRE,    trim=GOLD,     skin="ad6849", hair="221d24", hat="feather", prop="lute")),
    ]

    for cid, (lx, ly), rot, spec in cast_defs:
        cfg = {
            "id": cid,
            "outfit": spec["outfit"],
            "hair_style": "short",
            "beard": spec.get("beard", "none"),
            "hat": spec["hat"] if spec.get("hat") in ("cap", "beanie", "fedora", "none") else "none",
            "glasses": "none",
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
        if hat in ("tophat", "pillbox", "toque", "crown", "feather", "jester", "helm_s", "helm_b"):
            hb = Builder()
            if hat == "tophat":
                hb.disc(0.0, 0.0, 0.02, 0.36, 0.04, INK, "z", 12)
                hb.lathe([(0.02, 0.24, 0.24, 0.0, 0.0), (0.10, 0.25, 0.25, 0.0, 0.0)], GOLD, 12)
                hb.lathe([(0.10, 0.24, 0.24, 0.0, 0.0), (0.34, 0.25, 0.25, 0.0, 0.0)], INK, 12)
                hz = 0.29
            elif hat == "pillbox":
                hb.lathe([(0.0, 0.22, 0.22, 0.0, 0.0), (0.18, 0.20, 0.20, 0.0, 0.0)], RUST_RED, 12)
                hb.lathe([(0.0, 0.23, 0.23, 0.0, 0.0), (0.05, 0.23, 0.23, 0.0, 0.0)], GOLD, 12)
                hz = 0.30
            elif hat == "toque":
                hb.lathe([(0.0, 0.24, 0.24, 0.0, 0.0), (0.14, 0.26, 0.26, 0.0, 0.0),
                          (0.36, 0.32, 0.32, 0.0, 0.0), (0.48, 0.24, 0.24, 0.0, 0.0)], SNOW, 14)
                hz = 0.28
            elif hat == "crown":
                hb.lathe([(0.0, 0.24, 0.24, 0.0, 0.0), (0.10, 0.26, 0.26, 0.0, 0.0)], GOLD, 12)
                for a in range(6):
                    ang = a * tau / 6
                    hb.cbox(cos(ang) * 0.22, sin(ang) * 0.22, 0.14, 0.06, 0.06, 0.14, GOLD, 0.01)
                hb.cbox(0.0, 0.24, 0.07, 0.06, 0.05, 0.06, RED, 0.01)
                hz = 0.29
            elif hat == "feather":
                hb.disc(0.0, 0.0, 0.02, 0.35, 0.04, INK, "z", 12)
                hb.lathe([(0.02, 0.24, 0.24, 0.0, 0.0), (0.20, 0.21, 0.21, 0.0, 0.0)], spec["coat"], 12)
                hb.box(0.24, -0.04, 0.26, 0.05, 0.07, 0.32, GOLD, tilt_y=radians(32))
                hz = 0.29
            elif hat == "jester":
                hb.lathe([(0.0, 0.26, 0.26, 0.0, 0.0), (0.14, 0.24, 0.24, 0.0, 0.0)], RUST_RED, 12)
                hb.box(-0.24, 0.0, 0.26, 0.12, 0.12, 0.36, MARIGOLD, tilt_y=radians(-38))
                hb.box( 0.24, 0.0, 0.26, 0.12, 0.12, 0.36, RUST_RED, tilt_y=radians(38))
                hb.cbox(-0.36, 0.0, 0.42, 0.11, 0.11, 0.11, GOLD, 0.03)
                hb.cbox( 0.36, 0.0, 0.42, 0.11, 0.11, 0.11, GOLD, 0.03)
                hz = 0.27
            else:
                # flat-topped great helm fitted over the head (front is +Y), visor
                # slit and breaths at eye height, a gold cross and a plume on top
                hcol = CHROME if hat == "helm_s" else COAL
                pcol = GOLD if hat == "helm_s" else RUST_RED
                hb.lathe([(-0.03, 0.318, 0.300), (0.08, 0.322, 0.304), (0.40, 0.322, 0.304),
                          (0.50, 0.300, 0.285), (0.555, 0.24, 0.23), (0.565, 0.0, 0.0)], hcol, 16)
                hb.lathe([(-0.04, 0.33, 0.312), (0.03, 0.33, 0.312)], spec["trim"], 16)
                hb.box(0.0, 0.302, 0.235, 0.40, 0.03, 0.05, INK)
                hb.box(0.0, 0.31, 0.13, 0.05, 0.03, 0.17, spec["trim"])
                hb.box(0.0, 0.31, 0.235, 0.05, 0.035, 0.36, spec["trim"])
                for k in range(3):
                    hb.box(0.10, 0.30, 0.09 + k * 0.035, 0.05, 0.03, 0.014, INK)
                hb.oval(0.0, -0.02, 0.62, 0.05, 0.16, 0.09, pcol, n=10, m=5)
                hz = 0.0
            h_obj = hb.build_mesh(f"{cid}_Hat", coll)
            h_obj.parent = parts["Head"]
            h_obj.location = (0.0, 0.0, hz)
            if hat in ("helm_s", "helm_b"):
                h_obj.rotation_euler.z = KNIGHT_TURN
            if hat in ("helm_s", "helm_b"):
                # plate over the coat: breastplate, tabard with a cross, belt, gorget
                plate = CHROME if hat == "helm_s" else COAL
                tab = NAVY if hat == "helm_s" else RUST_RED
                ab = Builder()
                ab.cbox(0.0, 0.0, 0.34, 0.47, 0.37, 0.42, plate, 0.07)
                ab.lathe([(0.53, 0.17, 0.15), (0.60, 0.15, 0.13)], plate, 12)
                for sy in (1, -1):
                    ab.box(0.0, sy * 0.19, 0.20, 0.34, 0.02, 0.50, tab)
                    ab.box(0.0, sy * 0.202, 0.24, 0.06, 0.012, 0.30, spec["trim"])
                    ab.box(0.0, sy * 0.202, 0.28, 0.22, 0.012, 0.06, spec["trim"])
                ab.cbox(0.0, 0.0, 0.02, 0.49, 0.39, 0.07, TEAK, 0.02)
                ab.cbox(0.0, 0.2, 0.02, 0.08, 0.02, 0.06, GOLD, 0.01)
                a_obj = ab.build_mesh(f"{cid}_Armor", coll)
                a_obj.parent = parts["Chest"]
                a_obj.rotation_euler.z = KNIGHT_TURN
                for side in ("Arm_L", "Arm_R"):
                    pb2 = Builder()
                    pb2.oval(0.0, 0.0, -0.01, 0.125, 0.125, 0.10, plate, n=12, m=6)
                    pb2.lathe([(-0.08, 0.125, 0.125), (-0.06, 0.13, 0.13)], spec["trim"], 12)
                    p_obj = pb2.build_mesh(f"{cid}_Pauldron_{side[-1]}", coll)
                    p_obj.parent = parts[side]

        prop = spec.get("prop")
        if prop:
            pb = Builder()
            if prop == "key":
                pb.cbox(0.0, 0.10, 0.04, 0.06, 0.26, 0.05, GOLD, 0.01)
                pb.cbox(0.0, -0.02, 0.04, 0.12, 0.10, 0.05, GOLD, 0.02)
            elif prop == "parcel":
                pb.cbox(0.0, 0.08, 0.06, 0.28, 0.24, 0.18, TEAK, 0.02)
                pb.cbox(0.0, 0.08, 0.16, 0.14, 0.06, 0.04, GOLD, 0.01)
            elif prop == "platter":
                pb.disc(0.0, 0.08, 0.06, 0.20, 0.03, CHROME, "z", 12)
                pb.lathe([(0.06, 0.17, 0.17, 0.08, 0.0), (0.18, 0.06, 0.06, 0.08, 0.0)], CHROME, 12)
            elif prop == "sword":
                pb.cbox(0.0, 0.02, 0.0, 0.06, 0.06, 0.22, GOLD, 0.01)
                pb.cbox(0.0, 0.02, 0.12, 0.24, 0.06, 0.05, GOLD, 0.01)
                pb.cbox(0.0, 0.02, 0.56, 0.07, 0.03, 0.84, CHROME, 0.01)
            elif prop == "halberd":
                pb.cbox(0.0, 0.02, 0.42, 0.05, 0.05, 1.55, TEAK, 0.01)
                pb.cbox(0.0, 0.08, 1.15, 0.04, 0.24, 0.34, STEEL, 0.02)
                pb.cbox(0.0, 0.02, 1.32, 0.04, 0.08, 0.24, CHROME, 0.01)
            elif prop == "fan":
                pb.box(0.0, 0.04, 0.08, 0.22, 0.04, 0.22, GOLD, tilt_y=radians(18))
                pb.box(0.0, 0.04, 0.12, 0.26, 0.03, 0.16, PLUM, tilt_y=radians(18))
            elif prop == "goblet":
                pb.lathe([(0.0, 0.08, 0.08, 0.0, 0.0), (0.08, 0.03, 0.03, 0.0, 0.0),
                          (0.20, 0.11, 0.11, 0.0, 0.0)], GOLD, 10)
            elif prop == "bauble":
                pb.cbox(0.0, 0.02, 0.18, 0.05, 0.05, 0.56, TEAK, 0.01)
                pb.cbox(0.0, 0.02, 0.52, 0.16, 0.16, 0.16, GOLD, 0.04)
            elif prop == "trumpet":
                pb.lathe([(0.0, 0.03, 0.03, 0.0, 0.0), (0.36, 0.03, 0.03, 0.0, 0.0),
                          (0.52, 0.12, 0.12, 0.0, 0.0)], GOLD, 10)
                pb.box(0.0, 0.06, 0.20, 0.04, 0.14, 0.22, RUST_RED, tilt_x=radians(12))
            elif prop == "lute":
                pb.cbox(0.0, 0.08, 0.08, 0.26, 0.12, 0.34, TEAK, 0.06)
                pb.cbox(0.0, 0.06, 0.42, 0.06, 0.04, 0.42, CREAM, 0.01)
            p_obj = pb.build_mesh(f"{cid}_Prop", coll)
            p_obj.parent = parts["Hand_R"]
            p_obj.location = (0.0, 0.06, -0.02)
            if prop == "sword":
                # the Hand part is the forearm, its origin the elbow: grip the sword in
                # the fist and let it hang point-down, tipped a little forward
                p_obj.location = (0.0, 0.0, -0.31)
                p_obj.rotation_euler.x = pi + SWORD_TIP

        pal = {
            SKIN: spec["skin"], HAIR: spec["hair"], COAT: spec["coat"],
            PANTS: spec["pants"], TRIM: spec["trim"], KNIT: spec["coat"],
            IRIS: "2a4a6e", BLACK: INK, GOLD: GOLD,
            wk.WHISKERS: spec["hair"], npcs.SILVER: CHROME,
        }
        avalon_paint(family(hips), palette=pal, tag=cid)
        made.append(hips)
    return made


def main():
    coll = fresh("RenaissanceCastleHotel_Knights_Guests_Cast")
    c_cs = bpy.data.collections.new("Castle_Knights_And_Guests")
    bpy.context.scene.collection.children.link(c_cs)

    build_castle_cast(c_cs, origin=(0.0, 0.0, 0.0), showcase=True)

    clean_export_glb(HERE / "RenaissanceCastleHotel_Knights_Guests_Cast.glb")
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "RenaissanceCastleHotel_Knights_Guests_Cast.blend"), compress=True)
    print(f"Exported {HERE / 'RenaissanceCastleHotel_Knights_Guests_Cast.blend'} and .glb")

    if "--no-renders" not in sys.argv:
        from avalon1928_kit import stage, shoot
        stage(sun=(48, 0, 145), strength=3.1, sky="b9d2e4", sky_strength=0.82)
        shoot("castle_knights_cast.png", (0.2, -17.5, 4.8), (0.2, 0.6, 1.3), 32, (1600, 820))


if __name__ == "__main__":
    main()
