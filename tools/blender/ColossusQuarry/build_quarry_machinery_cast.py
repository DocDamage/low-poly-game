"""Avalon-style Colossus Quarry Heavy Machinery & Mining Crew (Blender 5.3).

Exports:
  ColossusQuarry_Machinery_And_Crew.blend
  ColossusQuarry_Machinery_And_Crew.glb
Renders:
  quarry_machinery_cast.png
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
    add_avalon_wheel, avalon_paint, clean_export_glb, family, fresh, npcs,
)

HERE = wk.kit.HERE = Path(__file__).resolve().parent
CYAN_GLOW = "4ef0ff"


def build_haul_truck(coll, name="Mach_HaulTruck_Colossus", pos=(0.0, 0.0, 0.0), rot_z=0.0):
    """240-Ton Ultra-Class Mining Dump Truck w/ Clear Cab Interior, Dual Tires & Articulated Ore Bed."""
    root = bpy.data.objects.new(name, None)
    coll.objects.link(root)
    root.location = pos
    root.rotation_euler = (0.0, 0.0, rot_z)

    cb = Builder()
    # Heavy chassis, armored grille & radiator deck
    cb.cbox(0.0, 0.0, 1.35, 3.6, 7.6, 0.85, COAL, 0.06)
    cb.cbox(0.0, 3.45, 2.15, 3.8, 1.65, 1.25, MARIGOLD, 0.06)
    cb.cbox(0.0, 4.30, 2.05, 2.8, 0.12, 0.95, STEEL, 0.02)
    # Chassis deck, armored grille & radiator (wheels parented below as separate articulated objects!)
    # Access stairs + upper catwalk handrails
    for st in range(5):
        cb.box(-1.6, 3.8 - st * 0.25, 1.0 + st * 0.36, 0.85, 0.28, 0.10, STEEL)
    cb.box(0.0, 3.1, 2.82, 4.0, 2.1, 0.12, STEEL)
    # Offset Left Glazed Cab (`CLEAR_GLASS` windows + seat/console inside!)
    cb.box(-1.15, 3.05, 3.65, 1.45, 1.75, 1.55, MARIGOLD)
    cb.box(-1.15, 3.92, 3.72, 1.20, 0.06, 0.95, CLEAR_GLASS)
    cb.box(-1.88, 3.05, 3.72, 0.06, 1.35, 0.95, CLEAR_GLASS)
    cb.cbox(-1.15, 3.05, 3.25, 0.55, 0.55, 0.65, INK, 0.03)
    cb.ball(0.0, 3.25, 4.55, 0.14, AMBER, 7, 5)  # roof warning strobe
    chassis = cb.build_mesh(f"{name}_Chassis", coll)
    chassis.parent = root
    for idx, (wx, wy, ww) in enumerate((
        (-1.85,  2.35, 0.82), (1.85,  2.35, 0.82),
        (-1.95, -2.25, 1.05), (1.95, -2.25, 1.05),
    )):
        wob = add_avalon_wheel(f"{name}_Wheel_{idx}", coll, chassis, (wx, wy, 1.05), r=1.05, w=ww, spokes=8, rim_col=MARIGOLD)
        avalon_paint([wob], tag=f"{name}_W{idx}")

    # Hinged Flared Dump Bed loaded with crushed granite boulders
    bb = Builder()
    bb.cbox(0.0, 2.45, 1.25, 4.2, 5.4, 1.85, MARIGOLD, 0.06)
    bb.cbox(0.0, 5.2,  2.25, 4.2, 1.6, 0.22, MARIGOLD, 0.04)  # cab canopy guard visor!
    for ox, oy, oz, sz in ((-0.9, 1.4, 2.35, 1.1), (0.8, 2.1, 2.45, 1.25), (0.0, 3.4, 2.35, 1.3), (-0.5, 2.8, 2.65, 0.9)):
        bb.cbox(ox, oy, oz, sz, sz * 0.9, sz * 0.75, STONE, 0.15)
    bed = bb.build_mesh(f"{name}_Bed", coll)
    bed.parent = root
    bed.location = (0.0, -3.15, 2.05)

    avalon_paint(family(root), tag=name)
    return root


def build_hydraulic_excavator(coll, name="Mach_Hydraulic_Excavator", pos=(0.0, 0.0, 0.0), rot_z=0.0):
    """Articulated Crawler Excavator w/ Glazed House, Stepped Boom, Stick & Toothed Bucket."""
    root = bpy.data.objects.new(name, None)
    coll.objects.link(root)
    root.location = pos
    root.rotation_euler = (0.0, 0.0, rot_z)

    b = Builder()
    # Heavy Crawler Track Frames + Drive Sprockets
    for tx in (-1.35, 1.35):
        b.cbox(tx, 0.0, 0.48, 0.85, 4.8, 0.88, COAL, 0.18)
        for wy in (-1.9, -0.95, 0.0, 0.95, 1.9):
            b.disc(tx, wy, 0.48, 0.36, 0.88, STEEL, "x", 10)
    b.cbox(0.0, 0.0, 0.62, 2.0, 2.4, 0.55, COAL, 0.04)
    # Slewing House + Rear Engine Counterweight (`CAT`-style Marigold & Charcoal)
    b.cbox(0.25, -0.45, 1.85, 2.95, 4.2, 1.45, MARIGOLD, 0.08)
    b.cbox(0.25, -2.35, 1.85, 2.90, 0.75, 1.38, COAL, 0.06)
    b.cbox(0.25, -2.74, 1.85, 2.45, 0.08, 0.32, FIRE_GLOW, 0.01)
    # Offset Left Glazed Operator Cab
    b.box(-0.92, 0.65, 2.25, 1.15, 1.75, 1.65, COAL)
    b.box(-0.92, 1.54, 2.35, 0.95, 0.06, 1.15, CLEAR_GLASS)
    b.box(-1.50, 0.65, 2.35, 0.06, 1.35, 1.15, CLEAR_GLASS)
    b.ball(-0.92, 0.65, 3.18, 0.12, AMBER, 6, 4)

    # Articulated Twin-Box Digging Boom + Hydraulic Cylinders + Stick + Toothed Quarry Bucket!
    b.box(0.45, 2.35, 3.15, 0.55, 0.65, 3.4, MARIGOLD, tilt_x=radians(42))
    b.rod((0.45, 1.45, 1.95), (0.45, 2.65, 3.55), 0.11, CHROME, 8)
    b.box(0.45, 4.25, 2.65, 0.44, 0.48, 2.9, MARIGOLD, tilt_x=radians(-28))
    b.cbox(0.45, 4.55, 1.05, 1.35, 1.15, 1.05, COAL, 0.08)
    for dt in range(4):
        b.cbox(-0.05 + dt * 0.33, 5.18, 0.65, 0.14, 0.32, 0.16, CHROME, 0.01)

    ob = b.build_mesh(f"{name}_Body", coll)
    ob.parent = root
    avalon_paint(family(root), tag=name)
    return root


def build_bucket_wheel_excavator(coll, name="Mach_BucketWheel_Giant", pos=(0.0, 0.0, 0.0), rot_z=0.0):
    """Giant Quarry Bucket-Wheel Excavator w/ Rotating 10-Bucket Cutter Wheel (animated!)."""
    root = bpy.data.objects.new(name, None)
    coll.objects.link(root)
    root.location = pos
    root.rotation_euler = (0.0, 0.0, rot_z)

    b = Builder()
    # Quad Crawler Pads + Slewing House + A-Frame Tower + Counterweight Boom
    for tx in (-2.0, 2.0):
        for ty in (-2.2, 2.2):
            b.cbox(tx, ty, 0.55, 1.15, 2.8, 0.95, COAL, 0.16)
    b.cbox(0.0, 0.0, 1.25, 4.6, 5.2, 0.75, STEEL, 0.05)
    b.cbox(0.0, -0.4, 2.65, 4.2, 5.4, 2.2, MARIGOLD, 0.08)
    b.box(-1.6, 1.8, 3.6, 1.3, 1.6, 1.5, CLEAR_GLASS)
    # Tall Central Suspension Gantry Tower
    b.box(-0.9, 0.2, 5.8, 0.42, 0.48, 5.2, STEEL, tilt_x=radians(-10))
    b.box( 0.9, 0.2, 5.8, 0.42, 0.48, 5.2, STEEL, tilt_x=radians(-10))
    b.box( 0.0, 0.6, 8.2, 2.4, 0.6, 0.5, STEEL)
    # Rear Counterweight Lattice Boom + Tension Rods
    b.box(0.0, -5.2, 3.6, 1.6, 5.8, 0.85, STEEL, tilt_x=radians(-14))
    b.cbox(0.0, -7.8, 4.0, 2.6, 1.8, 1.65, COAL, 0.05)
    b.rod((0.0, 0.5, 8.2), (0.0, -7.4, 4.8), 0.08, CHROME, 6)
    # Long Front Digging Boom & Suspension Cables to (0, 8.5, 4.2)
    b.box(0.0, 5.0, 3.4, 1.4, 7.6, 0.95, STEEL, tilt_x=radians(12))
    b.rod((0.0, 0.5, 8.2), (0.0, 8.4, 4.3), 0.09, CHROME, 6)
    body = b.build_mesh(f"{name}_Frame", coll)
    body.parent = root

    # Spinning 10-Bucket Cutter Wheel (`_Drum`, keyframed spin!)
    wb = Builder()
    wb.disc(0.0, 0.0, 0.0, 2.45, 0.55, COAL, "x", 16)
    wb.disc(0.0, 0.0, 0.0, 1.35, 0.85, MARIGOLD, "x", 12)
    for k in range(10):
        ang = k * tau / 10
        by, bz = 2.45 * cos(ang), 2.45 * sin(ang)
        wb.box(0.0, by, bz, 0.95, 0.72, 0.68, ORANGE, tilt_x=ang)
        wb.box(0.0, 2.78 * cos(ang + 0.14), 2.78 * sin(ang + 0.14), 0.85, 0.14, 0.28, CHROME, tilt_x=ang)
    wheel = wb.build_mesh(f"{name}_Wheel", coll)
    wheel.parent = root
    wheel.location = (0.0, 8.6, 4.2)
    for fr, rx in ((1, 0.0), (160, tau)):
        wheel.rotation_euler = (rx, 0.0, 0.0)
        wheel.keyframe_insert(data_path="rotation_euler", frame=fr)

    avalon_paint(family(root), tag=name)
    return root


def build_quarry_crew(coll, origin=(0.0, 0.0, 0.0)):
    """Build 10 distinct Quarry & Underground Mining Crew characters."""
    cast_defs = [
        # Row 1 (y=+1.2): Surface Quarry Ops & Equipment Operators
        ("Cast_Quarry_Foreman",      (-6.0,  1.2), pi, dict(outfit="hivis",    coat=MARIGOLD,  pants=NAVY,  trim=WHITE if False else CREAM, skin="f2b98f", hair="b8b4ad", beard="full", hat="hardhat_w", prop="radio")),
        ("Cast_Quarry_Blaster",      (-3.0,  1.2), pi, dict(outfit="hivis",    coat=ORANGE,    pants=COAL,  trim=RED,       skin="bf7651", hair="1c1a1c", hat="hardhat_r", prop="detonator")),
        ("Cast_Quarry_ExcavatorOp",  ( 0.0,  1.2), pi, dict(outfit="cardigan", coat=COAL,      pants=NAVY,  trim=MARIGOLD,  skin="edb18c", hair="4c3527", hat="cap",       prop="lever")),
        ("Cast_Quarry_HaulDriver",   ( 3.0,  1.2), pi, dict(outfit="blazer",   coat=NAVY,      pants=COAL,  trim=AMBER,     skin="d88e61", hair="221d24", hat="hardhat_y", prop="clipboard")),
        ("Cast_Quarry_Geologist",    ( 6.0,  1.2), pi, dict(outfit="cardigan", coat=TEAK,      pants=SLATE, trim=OCHRE,     skin="ffc99c", hair="8a3f28", glasses="round", hat="fedora", prop="rockpick")),
        # Row 2 (y=-2.0): Perspective-staggered Underground Miners, Crusher Techs & Mechanics
        ("Cast_Miner_CapLamp",       (-3.8, -2.0), pi, dict(outfit="hivis",    coat=NAVY,      pants=INK,   trim=LAMPGLOW,  skin="935940", hair="1b1a1d", hat="lamp_helm", prop="pickaxe")),
        ("Cast_Miner_TunnelDriller", (-1.3, -2.0), pi, dict(outfit="hivis",    coat=JUMPSUIT,  pants=COAL,  trim=CHROME,    skin="e7a777", hair="2c201b", hat="lamp_helm", prop="jackhammer")),
        ("Cast_Crusher_Engineer",    ( 1.3, -2.0), pi, dict(outfit="apron",    coat=STEEL,     pants=COAL,  trim=AMBER,     skin="ad6849", hair="5c3c28", glasses="goggles", hat="hardhat_y", prop="wrench")),
        ("Cast_Quarry_SafetyLead",   ( 3.8, -2.0), pi, dict(outfit="hivis",    coat=SAIL,      pants=NAVY,  trim=RED,       skin="f2b98f", hair="1c1a1c", hat="hardhat_w", prop="beacon")),
        ("Cast_Quarry_Welder",       ( 6.6, -2.0), pi, dict(outfit="apron",    coat=IRONGREEN, pants=COAL,  trim=ORANGE,    skin="bf7651", hair="221d24", hat="weld_mask", prop="torch")),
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
            "blush": True,
        }
        parts = npcs.build_npc(coll, cfg)
        px, py = origin[0] + lx, origin[1] + ly
        hips = npcs.assemble_character(cid, parts, (px, py), rot, coll, pose_fn=npcs.p_hold)
        hips.location.z += origin[2]

        hat = spec.get("hat")
        if hat in ("hardhat_w", "hardhat_y", "hardhat_r", "lamp_helm", "weld_mask"):
            hb = Builder()
            if hat == "weld_mask":
                hb.cbox(0.0, 0.04, 0.06, 0.54, 0.52, 0.52, COAL, 0.06)
                hb.cbox(0.0, 0.30, 0.08, 0.34, 0.04, 0.14, CYAN_GLOW, 0.01)
                hz = 0.06
            else:
                hcol = SNOW if hat == "hardhat_w" else (RED if hat == "hardhat_r" else MARIGOLD)
                hb.disc(0.0, 0.0, 0.02, 0.32, 0.04, hcol, "z", 12)
                hb.lathe([(0.02, 0.25, 0.25, 0.0, 0.0), (0.16, 0.21, 0.21, 0.0, 0.0), (0.24, 0.11, 0.11, 0.0, 0.0)], hcol, 12)
                if hat == "lamp_helm":
                    hb.cbox(0.0, 0.25, 0.12, 0.12, 0.06, 0.10, LAMPGLOW, 0.02)
                hz = 0.27
            h_obj = hb.build_mesh(f"{cid}_Hat", coll)
            h_obj.parent = parts["Head"]
            h_obj.location = (0.0, 0.0, hz)

        pr = spec.get("prop")
        if pr:
            pb = Builder()
            if pr == "radio":
                pb.cbox(0.0, 0.06, 0.04, 0.10, 0.08, 0.22, INK, 0.02)
                pb.rod((0.03, 0.06, 0.15), (0.03, 0.06, 0.38), 0.012, COAL, 6)
            elif pr == "detonator":
                pb.cbox(0.0, 0.08, 0.02, 0.22, 0.18, 0.20, RED, 0.02)
                pb.cbox(0.0, 0.08, 0.20, 0.14, 0.04, 0.14, CHROME, 0.01)
            elif pr == "lever":
                pb.rod((0.0, 0.06, -0.10), (0.0, 0.10, 0.30), 0.024, CHROME, 8)
                pb.ball(0.0, 0.10, 0.32, 0.05, MARIGOLD, 6, 4)
            elif pr == "clipboard":
                pb.cbox(0.0, 0.06, 0.06, 0.26, 0.03, 0.32, TEAK, 0.01)
                pb.cbox(0.0, 0.08, 0.06, 0.20, 0.02, 0.24, CREAM, 0.01)
            elif pr in ("rockpick", "pickaxe"):
                pb.cbox(0.0, 0.04, 0.16, 0.05, 0.05, 0.68, TEAK, 0.01)
                pb.cbox(0.0, 0.06, 0.50, 0.38, 0.06, 0.07, STEEL, 0.01)
            elif pr == "jackhammer":
                pb.cbox(0.0, 0.08, 0.12, 0.22, 0.14, 0.38, MARIGOLD, 0.02)
                pb.rod((0.0, 0.08, -0.45), (0.0, 0.08, 0.02), 0.03, CHROME, 8)
            elif pr == "wrench":
                pb.cbox(0.0, 0.06, 0.14, 0.06, 0.04, 0.44, CHROME, 0.01)
                pb.cbox(0.0, 0.06, 0.36, 0.15, 0.05, 0.10, CHROME, 0.01)
            elif pr == "beacon":
                pb.cbox(0.0, 0.06, 0.04, 0.14, 0.14, 0.24, ORANGE, 0.02)
                pb.ball(0.0, 0.06, 0.18, 0.065, FIRE_GLOW, 6, 4)
            elif pr == "torch":
                pb.rod((0.0, 0.06, -0.04), (0.0, 0.12, 0.34), 0.024, COPPER, 6)
                pb.ball(0.0, 0.12, 0.38, 0.055, CYAN_GLOW, 6, 4)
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
    coll = fresh("ColossusQuarry_Machinery_And_Crew")
    bpy.context.scene.frame_start = 1
    bpy.context.scene.frame_end = 160
    bpy.context.scene.frame_set(1)

    c_mc = bpy.data.collections.new("Quarry_Heavy_Machinery")
    c_cr = bpy.data.collections.new("Quarry_Mining_Crew")
    for c in (c_mc, c_cr):
        bpy.context.scene.collection.children.link(c)

    build_bucket_wheel_excavator(c_mc, "Mach_BucketWheel_Giant", pos=(-7.5, 6.2, 0.0), rot_z=radians(-145))
    build_haul_truck(c_mc, "Mach_HaulTruck_Colossus", pos=(0.5, 6.4, 0.0), rot_z=radians(160))
    build_hydraulic_excavator(c_mc, "Mach_Hydraulic_Excavator", pos=(8.2, 6.0, 0.0), rot_z=radians(145))
    build_quarry_crew(c_cr, origin=(0.0, -2.5, 0.0))

    clean_export_glb(HERE / "ColossusQuarry_Machinery_And_Crew.glb")
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "ColossusQuarry_Machinery_And_Crew.blend"), compress=True)
    print(f"Exported {HERE / 'ColossusQuarry_Machinery_And_Crew.blend'} and .glb")

    if "--no-renders" not in sys.argv:
        from avalon1928_kit import stage, shoot
        stage(sun=(48, 0, 145), strength=3.1, sky="b9d0de", sky_strength=0.82)
        shoot("quarry_machinery_cast.png", (0.5, -21.0, 6.2), (0.5, 1.5, 2.2), 30, (1600, 840))


if __name__ == "__main__":
    main()
