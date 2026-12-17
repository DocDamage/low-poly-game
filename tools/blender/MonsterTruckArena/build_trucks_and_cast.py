"""Avalon-style Monster Trucks, Customization Rack, Derby Cars & Arena Cast (Blender 5.3).

Exports:
  MonsterTruckArena_Trucks_And_Cast.blend
  MonsterTruckArena_Trucks_And_Cast.glb
Renders:
  trucks_custom_lineup.png
  arena_cast.png
"""

import math
import sys
from math import cos, pi, radians, sin, tau
from pathlib import Path

import bpy
from mathutils import Vector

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


def add_monster_wheel(name, coll, parent, at, r=0.80, w=0.66, rim_col=GOLD,
                      tread="lug", spikes=False):
    """Build a giant 66-inch mud/stunt monster tire with chevron lugs, beadlock & planetary hub."""
    m = Builder()
    hw = w * 0.5
    # Ballooned balloon-carcass tire cross section (+X = outside when placed on axle along X)
    prof = [
        (-hw * 0.72, r * 0.50),
        (-hw * 0.96, r * 0.68),
        (-hw * 1.00, r * 0.88),
        (-hw * 0.86, r * 0.96),
        ( hw * 0.86, r * 0.96),
        ( hw * 1.00, r * 0.88),
        ( hw * 0.96, r * 0.68),
        ( hw * 0.72, r * 0.50),
    ]
    m.surface([[(x, rr * cos(t * tau / 20), rr * sin(t * tau / 20)) for t in range(20)]
               for x, rr in prof], TIRE)

    # Chunky directional chevron lugs or paddle scoops around circumference
    n_lugs = 14 if tread == "paddle" else 16
    for k in range(n_lugs):
        a = k * tau / n_lugs
        ca, sa = cos(a), sin(a)
        if tread == "paddle":
            # Deep mud-bogger scoop paddles
            m.box(0.0, (r - 0.01) * ca, (r - 0.01) * sa, w * 0.86, 0.14, 0.09, TIRE, tilt_x=a)
        else:
            # Staggered V-chevron deep-lug tread cleats
            for s, sh in ((-1, 0.0), (1, tau / (2 * n_lugs))):
                aa = a + sh
                m.box(s * hw * 0.42, (r - 0.01) * cos(aa), (r - 0.01) * sin(aa),
                      w * 0.42, 0.15, 0.08, TIRE, tilt_x=aa)

    # Outer & inner beadlock rings + recessed deep-dish wheel barrel
    m.surface([[(x, rr * cos(t * tau / 16), rr * sin(t * tau / 16)) for t in range(16)]
               for x, rr in ((-hw * 0.65, r * 0.51), (hw * 0.65, r * 0.51))], STEEL)
    for sx in (-1, 1):
        xo = sx * (hw * 0.74)
        m.disc(xo, 0.0, 0.0, r * 0.52, 0.07, rim_col, "x", 16)
        m.disc(xo + sx * 0.03, 0.0, 0.0, r * 0.36, 0.06, INK, "x", 14)
        m.disc(xo + sx * 0.06, 0.0, 0.0, r * 0.19, 0.11, CHROME, "x", 12)
        for b in range(8):
            ang = b * tau / 8
            m.ball(xo + sx * 0.05, r * 0.44 * cos(ang), r * 0.44 * sin(ang), 0.032, CHROME, 6, 4)
        if spikes and sx > 0:
            # Horizontal lug-spike cone extending outward along +X wheel axis
            m.surface([[(xo + 0.08, 0.11 * cos(t * tau / 8), 0.11 * sin(t * tau / 8)) for t in range(8)],
                       [(xo + 0.30, 0.015 * cos(t * tau / 8), 0.015 * sin(t * tau / 8)) for t in range(8)]], CHROME)

    w_ob = m.build_mesh(name, coll)
    w_ob.parent = parent
    w_ob.location = at
    return w_ob


def build_monster_truck(name, coll, origin, yaw=0.0, body_col=RED, stripe_col=CREAM,
                        frame_col=ORANGE, rim_col=GOLD, blower_col=CHROME,
                        style="classic", tread="lug", glow_col=LAMPGLOW):
    """Build a full-detail lifted Avalon Monster Truck with frame, suspension, V8, cab & 4 66-inch wheels."""
    p = Piece(name, coll)
    m = p.m
    z_ax = 0.80           # Planetary axle centerline height (sits cleanly on ground with 0.80m wheel radius!)
    z_ch = 1.48           # Main spaceframe ladder rail bottom height

    # 1. Straight Planetary Front/Rear Axles, Diffs, Driveshafts & 4-Link Suspension Bars
    for ay in (-1.58, 1.58):
        m.rod((-1.26, ay, z_ax), (1.26, ay, z_ax), 0.085, INK, 8)
        m.ball(0.0, ay, z_ax, 0.19, STEEL, 10, 6)
        m.rod((0.0, ay, z_ax + 0.04), (0.0, ay * 0.22, z_ch + 0.08), 0.055, CHROME, 6)
        for sx in (-1, 1):
            # Upper & lower 4-link radius bars
            m.rod((sx * 0.62, ay, z_ax + 0.04), (sx * 0.44, ay * 0.12, z_ch), 0.045, frame_col, 6)
            m.rod((sx * 0.48, ay, z_ax - 0.10), (sx * 0.36, ay * 0.14, z_ch - 0.18), 0.04, frame_col, 6)
            # Coilover Shock Tower + Anodized Tube + Helical Coil Spring
            bx, by, bz = sx * 0.78, ay, z_ax + 0.12
            tx, ty, tz = sx * 0.62, ay * 0.76, z_ch + 0.42
            m.rod((bx, by, bz), (tx, ty, tz), 0.055, CHROME, 7)
            coil = []
            for s_i in range(17):
                t = s_i / 16.0
                ang = t * tau * 4.5
                cx = bx + (tx - bx) * (0.20 + 0.65 * t) + 0.085 * cos(ang)
                cy = by + (ty - by) * (0.20 + 0.65 * t) + 0.085 * sin(ang)
                cz = bz + (tz - bz) * (0.20 + 0.65 * t)
                coil.append((cx, cy, cz, 0.022))
            m.strand(coil, frame_col, 5)

    # Central transfer case & skidpan + twin spaceframe rails
    m.cbox(0.0, 0.0, z_ch, 0.92, 3.85, 0.24, INK, 0.04)
    m.box(0.0, 0.0, z_ch - 0.12, 0.66, 1.35, 0.12, STEEL)
    for sx in (-0.42, 0.42):
        m.rod((sx, -1.95, z_ch + 0.08), (sx, 1.95, z_ch + 0.08), 0.065, frame_col, 6)
        m.rod((sx, -0.80, z_ch - 0.26), (sx, 0.80, z_ch - 0.26), 0.045, frame_col, 5)
        m.box(sx * 1.15, 0.0, z_ch - 0.20, 0.08, 1.25, 0.05, glow_col)

    # 2. Body Shell (Sculpted low-poly hood, flared wheel wells, clear glass cab, bed & tailgate)
    zc = z_ch + 0.24
    # Lower flared rockers & bed sill
    m.cbox(0.0, 0.05, zc + 0.28, 1.88, 3.85, 0.56, body_col, 0.08)
    m.box(0.0, 0.05, zc + 0.52, 1.92, 3.72, 0.08, stripe_col)
    # Hood front nose (+Y is front!)
    m.cbox(0.0, 1.28, zc + 0.60, 1.76, 1.42, 0.44, body_col, 0.09)
    m.box(0.0, 1.28, zc + 0.83, 0.72, 1.32, 0.04, stripe_col)
    # Chrome Grille + Twin Glowing Headlights
    m.cbox(0.0, 1.99, zc + 0.50, 1.52, 0.12, 0.42, CHROME, 0.04)
    for sx in (-0.56, 0.56):
        m.box(sx, 2.04, zc + 0.54, 0.28, 0.06, 0.18, LAMPGLOW)
        m.box(sx * 1.12, -1.91, zc + 0.46, 0.24, 0.06, 0.16, RED)

    # Hollow Cab w/ CLEAR_GLASS windows + Interior Roll Cage, Bucket Seat & Steering Wheel
    cab_y0, cab_y1 = -0.38, 0.64
    cab_z0, cab_z1 = zc + 0.76, zc + 1.54
    # Interior cockpit visible through clear glazing
    m.box(0.0, 0.02, cab_z0 + 0.22, 0.54, 0.52, 0.44, INK)
    m.box(0.0, -0.18, cab_z0 + 0.46, 0.52, 0.12, 0.52, body_col)
    m.rod((0.0, 0.45, cab_z0 + 0.28), (0.0, 0.24, cab_z0 + 0.48), 0.03, CHROME, 5)
    m.band(cab_z0 + 0.48, 0.16, 0.16, 0.03, INK, 0.24, 0.0, 10)
    # Clear windshield & side glass + crisp A/B pillars + roof cap
    m.box(0.0, 0.61, (cab_z0 + cab_z1) * 0.5, 1.54, 0.06, cab_z1 - cab_z0 - 0.10, CLEAR_GLASS)
    for sx in (-0.79, 0.79):
        m.box(sx, (cab_y0 + cab_y1) * 0.5, (cab_z0 + cab_z1) * 0.5, 0.06, 0.92, cab_z1 - cab_z0 - 0.10, CLEAR_GLASS)
        m.rod((sx, 0.61, cab_z0), (sx, 0.52, cab_z1), 0.06, body_col, 6)
        m.rod((sx, -0.36, cab_z0), (sx, -0.36, cab_z1), 0.08, body_col, 6)
    m.cbox(0.0, 0.10, cab_z1 + 0.06, 1.72, 1.12, 0.14, body_col, 0.05)

    # Exposed V8 Block + Supercharger Blower Scoop + Zoomie Header Stacks!
    m.box(0.0, 1.24, zc + 0.88, 0.52, 0.72, 0.36, STEEL)
    m.cbox(0.0, 1.26, zc + 1.14, 0.40, 0.56, 0.26, blower_col, 0.05)
    m.cbox(0.0, 1.32, zc + 1.34, 0.44, 0.38, 0.16, RED, 0.04)
    for bx in (-0.12, 0.0, 0.12):
        m.disc(bx, 1.52, zc + 1.34, 0.055, 0.04, CHROME, "y", 8)
    for sx in (-1, 1):
        for k in range(3):
            ey = 1.05 + k * 0.18
            m.strand([(sx * 0.32, ey, zc + 0.82, 0.04),
                      (sx * 0.86, ey - 0.06, zc + 0.90, 0.04),
                      (sx * 1.02, ey - 0.14, zc + 1.18, 0.04)], COPPER if style == "retro" else CHROME, 6)

    # Roll-Bar / Light-Bar Hoop in Truck Bed
    for sx in (-0.70, 0.70):
        m.rod((sx, -0.45, zc + 0.55), (sx, -0.45, cab_z1 + 0.16), 0.055, frame_col, 6)
        m.rod((sx, -0.45, cab_z1 + 0.14), (sx, -1.55, zc + 0.56), 0.048, frame_col, 6)
    m.rod((-0.70, -0.45, cab_z1 + 0.16), (0.70, -0.45, cab_z1 + 0.16), 0.055, frame_col, 6)
    for lx in (-0.42, -0.14, 0.14, 0.42):
        m.disc(lx, -0.42, cab_z1 + 0.28, 0.10, 0.08, LAMPGLOW, "y", 10)

    # Persona Customizations
    if style == "shark":
        # Dorsal shark fin + snorkel pipe + shark-teeth bumper
        m.surface([[(0.0, -0.25, cab_z1 + 0.08), (0.0, 0.45, cab_z1 + 0.08), (0.0, -0.35, cab_z1 + 0.82)],
                   [(0.08, -0.25, cab_z1 + 0.08), (0.08, 0.45, cab_z1 + 0.08), (0.04, -0.35, cab_z1 + 0.82)]], body_col)
        m.strand([(0.82, 0.78, zc + 0.65, 0.05), (0.88, 0.64, cab_z1 + 0.15, 0.05), (0.88, 0.50, cab_z1 + 0.34, 0.07)], INK, 6)
        for tx in (-0.54, -0.27, 0.0, 0.27, 0.54):
            m.cone(tx, 2.08, zc + 0.24, 0.08, 0.01, 0.16, SAIL, n=5)
    elif style == "dozer":
        # Armored steel V-dozer demolition plow + twin upright stacks
        m.cbox(0.0, 2.24, zc + 0.18, 2.15, 0.24, 0.72, AMBER, 0.05)
        m.box(0.0, 2.36, zc + 0.02, 2.20, 0.14, 0.18, INK)
        for sx in (-0.65, 0.65):
            m.rod((sx, -0.78, zc + 0.56), (sx, -0.78, cab_z1 + 0.65), 0.065, STEEL, 8)
    elif style == "stunt":
        # Huge rear freestyle downforce wing + aero side plates
        for sx in (-0.62, 0.62):
            m.box(sx, -1.65, zc + 0.92, 0.06, 0.36, 0.72, INK)
        m.box(0.0, -1.72, zc + 1.28, 1.98, 0.54, 0.09, body_col, tilt_x=radians(-14))
        for sx in (-0.98, 0.98):
            m.box(sx, -1.72, zc + 1.28, 0.05, 0.62, 0.32, CYAN_GLOW)
    elif style == "retro":
        # Classic timber bed rails & twin-intake brass cowl
        for sx in (-0.82, 0.82):
            m.box(sx, -1.15, zc + 0.76, 0.07, 1.35, 0.18, TEAK)
        m.box(0.0, -1.84, zc + 0.76, 1.66, 0.07, 0.22, TEAK)
    else:
        # Heavy chrome tubular push-bumper + bullbar
        m.rod((-0.82, 2.12, zc + 0.22), (0.82, 2.12, zc + 0.22), 0.06, CHROME, 6)
        m.rod((-0.55, 2.14, zc + 0.55), (0.55, 2.14, zc + 0.55), 0.045, CHROME, 6)

    # Bold hood & door number plaque text
    p.t.text(name.replace("Truck_", "").upper(), 0.0, 2.04, zc + 0.22, 0.18, INK, "+y", fit=1.35)

    body = p.done()
    body.location = origin
    body.rotation_euler.z = yaw

    # Attach 4 independently parented 66" Monster Wheels
    for wtag, sx, sy in (("FL", -1, 1), ("FR", 1, 1), ("RL", -1, -1), ("RR", 1, -1)):
        w_ob = add_monster_wheel(
            f"{name}_Wheel_{wtag}", coll, body,
            at=(sx * 1.28, sy * 1.58, z_ax),
            r=0.80, w=0.66, rim_col=rim_col, tread=tread, spikes=(style == "dozer"),
        )
        if sx < 0:
            w_ob.rotation_euler.z = pi

    avalon_paint(family(body), tag=name, emissive_hexes=wk.kit.EMISSIVE + (CYAN_GLOW, glow_col))
    return body


def build_derby_car(name, coll, origin, yaw=0.0, body_col=BRICK, trim_col=CREAM, number="88"):
    """Build a battered, roll-caged Avalon Destruction Derby battle sedan."""
    p = Piece(name, coll)
    m = p.m
    # Sculpted sedan cabin with angled CLEAR_GLASS windshield + armored side bars
    m.cbox(0.0, 0.0, 0.56, 1.72, 4.15, 0.52, body_col, 0.07)
    m.box(0.0, 0.0, 0.82, 1.74, 4.02, 0.06, trim_col)
    m.box(0.0, 1.18, 0.84, 1.44, 1.15, 0.08, STEEL, tilt_x=radians(4))
    m.cbox(0.0, -0.18, 1.14, 1.44, 1.62, 0.48, body_col, 0.06)
    m.box(0.0, 0.62, 1.14, 1.28, 0.06, 0.38, CLEAR_GLASS)
    m.box(0.0, -0.98, 1.14, 1.24, 0.06, 0.36, CLEAR_GLASS)
    for sx in (-0.88, 0.88):
        m.box(sx, 0.05, 0.58, 0.06, 1.45, 0.40, STEEL)
        m.box(sx * 0.82, -0.18, 1.14, 0.05, 1.32, 0.36, CLEAR_GLASS)
        for bx in (-0.28, 0.0, 0.28):
            m.rod((sx * 0.84, -0.15 + bx, 0.90), (sx * 0.84, -0.15 + bx, 1.38), 0.025, AMBER, 5)
    # Front/rear heavy I-beam ram bumpers + exposed hood radiator pipes + front grille
    m.box(0.0, 2.08, 0.54, 1.38, 0.06, 0.26, INK)
    for lx in (-0.52, 0.52):
        m.disc(lx, 2.09, 0.56, 0.09, 0.05, LAMPGLOW, "y", 8)
    # Front/rear heavy I-beam ram bumpers + exposed hood radiator pipes
    for sy in (-2.14, 2.14):
        m.cbox(0.0, sy, 0.48, 1.88, 0.18, 0.24, INK, 0.03)
    for sx in (-0.24, 0.24):
        m.rod((sx, 1.25, 0.80), (sx, 1.15, 1.42), 0.045, RUST, 6)
    # Roof fin plate + door numbers
    m.box(0.0, -0.15, 1.62, 0.08, 1.10, 0.36, AMBER)
    p.t.text(number, -0.92, 0.05, 0.62, 0.34, INK, "-x")
    p.t.text(number,  0.92, 0.05, 0.62, 0.34, INK, "+x")
    p.t.text(number,  0.0, -0.15, 1.64, 0.28, INK, "+x")

    ob = p.done()
    ob.location = origin
    ob.rotation_euler.z = yaw
    for wtag, sx, sy in (("FL", -1, 1), ("FR", 1, 1), ("RL", -1, -1), ("RR", 1, -1)):
        w = add_avalon_wheel(f"{name}_Wheel_{wtag}", coll, ob, (sx * 0.82, sy * 1.32, 0.36), r=0.36, w=0.22, spokes=6, rim_col=RUST)
        if sx < 0:
            w.rotation_euler.z = pi
    avalon_paint(family(ob), tag=name)
    return ob


def build_customization_parts_rack(coll, origin, yaw=0.0):
    """Modular swappable tires, chrome/copper V8 blowers, bullbars & stunt wing on shop racks."""
    p = Piece("Custom_Parts_Rack", coll)
    m = p.m
    # Long steel A-frame parts bench
    m.box(0.0, 0.0, 0.06, 7.6, 1.9, 0.12, SLATE)
    for sx in (-3.5, 0.0, 3.5):
        m.rod((sx, -0.8, 0.1), (sx, 0.0, 1.75), 0.05, INK, 6)
        m.rod((sx,  0.8, 0.1), (sx, 0.0, 1.75), 0.05, INK, 6)
    m.rod((-3.6, 0.0, 1.75), (3.6, 0.0, 1.75), 0.05, AMBER, 6)
    # 2 V8 engine stands with supercharger blowers
    for ex, bc in ((-2.4, CHROME), (-1.1, COPPER)):
        m.box(ex, 0.35, 0.65, 0.55, 0.60, 0.90, RED)
        m.box(ex, 0.35, 1.24, 0.44, 0.50, 0.36, STEEL)
        m.cbox(ex, 0.35, 1.54, 0.36, 0.44, 0.24, bc, 0.04)
        m.box(ex, 0.35, 1.72, 0.40, 0.28, 0.12, RED)
    # Detachable dozer blade, bullbar & carbon stunt wing
    m.cbox(0.6, 0.35, 0.55, 1.85, 0.26, 0.62, ORANGE, 0.05)
    m.box(2.5, 0.35, 1.25, 1.80, 0.52, 0.10, INK, tilt_x=radians(-12))
    p.t.text("CUSTOM PARTS BAY", 0.0, -0.96, 0.16, 0.22, GOLD, "-y", fit=4.5)

    rack = p.done()
    rack.location = origin
    rack.rotation_euler.z = yaw
    # 3 distinct swappable 66" tire styles standing beside the rack
    for i, (rc, tr, sp) in enumerate(((GOLD, "lug", False), (TEAL, "paddle", False), (ORANGE, "lug", True))):
        w = add_monster_wheel(f"Custom_SpareTire_{i+1}", coll, rack, (-2.6 + i * 1.45, -1.35, 0.80),
                              r=0.78, w=0.62, rim_col=rc, tread=tr, spikes=sp)
        w.rotation_euler.z = radians(90)
    avalon_paint(family(rack), tag="PartsRack")
    return rack


def build_arena_cast(coll, origin=(0.0, 0.0, 0.0)):
    """Build 10 expressive Monster Truck Arena characters in Avalon NPC style."""
    cast_defs = [
        # Row 1 (back, slightly staggered): Five Monster Truck & Stunt Drivers
        ("Cast_Driver_Vega",   (-4.8, 0.4),  pi, dict(outfit="blazer",  coat=RED,      pants=INK,    trim=CREAM,    skin="e7a777", hair="2c201b", hat="helmet", prop="trophy")),
        ("Cast_Driver_Muddog", (-2.4, 0.4),  pi, dict(outfit="hivis",   coat=TEAL,     pants=OLIVE,  trim=SAIL,     skin="d88e61", hair="5c3c28", hat="beanie", glasses="goggles")),
        ("Cast_Driver_Rico",   ( 0.0, 0.4),  pi, dict(outfit="blazer",  coat=AMBER,    pants=COAL,   trim=INK,      skin="bf7651", hair="1c1a1c", hat="helmet", glasses="goggles", prop="wrench")),
        ("Cast_Stunt_Maya",    ( 2.4, 0.4),  pi, dict(outfit="cardigan",coat=PLUM,     pants=NAVY,   trim=CYAN_GLOW,skin="ffc99c", hair="b64b2e", hat="helmet", prop="trophy")),
        ("Cast_Driver_Goliath",( 4.8, 0.4),  pi, dict(outfit="apron",   coat=IRONGREEN,pants=TEAK,   trim=COPPER,   skin="ad6849", hair="66605c", hat="cap",    beard="full")),
        # Row 2 (staggered cleanly in gaps): Pit Crew, Pyro Tech, Flag Marshal, Referee & Superfan
        ("Cast_Chief_Mechanic",(-3.6, -2.4), pi, dict(outfit="apron",   coat=NAVY,     pants=INK,    trim=ORANGE,   skin="edb18c", hair="3d2d25", hat="cap",    prop="wrench")),
        ("Cast_Pyro_Tech",     (-1.2, -2.4), pi, dict(outfit="hivis",   coat=ORANGE,   pants=COAL,   trim=GOLD,     skin="935940", hair="1b1a1d", hat="hardhat",prop="radio")),
        ("Cast_Flag_Marshal",  ( 1.2, -2.4), pi, dict(outfit="hivis",   coat=GOLD,     pants=INK,    trim=RED,      skin="f2b98f", hair="4c3527", hat="cap",    prop="flag")),
        ("Cast_Track_Referee", ( 3.6, -2.4), pi, dict(outfit="blazer",  coat=SNOW,     pants=INK,    trim=INK,      skin="73432f", hair="1c1c1e", hat="cap",    prop="clipboard")),
        ("Cast_Superfan_Sam",  ( 6.0, -2.4), pi, dict(outfit="cardigan",coat=RED,      pants=NAVY,   trim=AMBER,    skin="ffc99c", hair="8d5d36", hat="cap",    prop="foam")),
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
        pose = npcs.p_hold if spec.get("prop") in ("wrench", "trophy", "flag", "foam", "radio", "clipboard") else None
        hips = npcs.assemble_character(cid, parts, (px, py), rot, coll, pose_fn=pose)
        hips.location.z += origin[2]

        # Add signature Monster Truck helmet / hardhat / arena props
        acc = Builder()
        has_acc = False
        if spec["hat"] == "helmet":
            # Open-face racing helmet crown perched clearly above eyes & brows
            acc.oval(0.0, -0.02, 0.34, 0.22, 0.22, 0.16, spec["coat"], n=12, m=6)
            acc.box(0.0, 0.16, 0.28, 0.28, 0.09, 0.07, CLEAR_GLASS)
            aob = acc.build_mesh(f"{cid}_Helmet", coll)
            aob.parent = parts["Head"]
            has_acc = True
        elif spec["hat"] == "hardhat":
            acc.oval(0.0, 0.0, 0.36, 0.21, 0.22, 0.14, GOLD, n=12, m=6)
            acc.box(0.0, 0.17, 0.31, 0.28, 0.14, 0.04, GOLD)
            aob = acc.build_mesh(f"{cid}_Hardhat", coll)
            aob.parent = parts["Head"]
            has_acc = True

        pr = spec.get("prop")
        if pr in ("wrench", "trophy", "flag", "foam", "radio", "clipboard"):
            pm = Builder()
            if pr == "wrench":
                pm.rod((0.0, 0.0, -0.18), (0.0, 0.0, 0.32), 0.026, CHROME, 6)
                pm.cbox(0.0, 0.0, 0.35, 0.11, 0.04, 0.09, STEEL, 0.02)
            elif pr == "trophy":
                pm.lathe([(0.0, 0.09, 0.09, 0.0, 0.0), (0.14, 0.03, 0.03, 0.0, 0.0), (0.28, 0.11, 0.11, 0.0, 0.0)], GOLD, 10)
            elif pr == "flag":
                pm.rod((0.0, 0.0, -0.25), (0.0, 0.0, 0.95), 0.02, TEAK, 6)
                for fx in range(4):
                    for fz in range(3):
                        pm.box(0.10 + fx * 0.12, 0.0, 0.62 + fz * 0.11, 0.12, 0.02, 0.11, SNOW if (fx + fz) % 2 == 0 else INK)
            elif pr == "foam":
                pm.cbox(0.0, 0.02, 0.20, 0.26, 0.08, 0.38, RED, 0.03)
                pm.box(-0.04, 0.02, 0.44, 0.07, 0.06, 0.18, GOLD)
            elif pr == "radio":
                pm.box(0.0, 0.0, 0.06, 0.16, 0.09, 0.20, COAL)
                pm.box(0.0, 0.05, 0.11, 0.06, 0.02, 0.06, FIRE_GLOW)
                pm.rod((0.06, 0.0, 0.16), (0.06, 0.0, 0.36), 0.012, STEEL, 4)
            elif pr == "clipboard":
                pm.box(0.0, 0.04, 0.04, 0.24, 0.03, 0.32, TEAK)
                pm.box(0.0, 0.06, 0.04, 0.20, 0.02, 0.26, SAIL)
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
            IRIS: "2a4a6e",
            BLACK: INK,
            GOLD: GOLD,
            wk.WHISKERS: spec["hair"],
            npcs.SILVER: CHROME,
        }
        avalon_paint(family(hips), palette=pal, tag=cid, emissive_hexes=wk.kit.EMISSIVE + (CYAN_GLOW, FIRE_GLOW))
        made.append(hips)
    return made


def main():
    coll = fresh("MonsterTruckArena_Trucks_And_Cast")
    c_tr = bpy.data.collections.new("MonsterTrucks_HeroFleet")
    c_db = bpy.data.collections.new("DerbyCars_And_CustomParts")
    c_cs = bpy.data.collections.new("Arena_Cast")
    for c in (c_tr, c_db, c_cs):
        bpy.context.scene.collection.children.link(c)

    yaw_show = radians(155)
    build_monster_truck("Truck_TitanCrusher", c_tr, (-10.0, 2.0, 0.0), yaw=yaw_show, body_col=RED, stripe_col=CREAM,
                        frame_col=GOLD, rim_col=GOLD, blower_col=CHROME, style="classic", tread="lug")
    build_monster_truck("Truck_MudShark", c_tr, (-5.0, 2.0, 0.0), yaw=yaw_show, body_col=TEAL, stripe_col=NAVY,
                        frame_col=SAIL, rim_col=CHROME, blower_col=STEEL, style="shark", tread="paddle")
    build_monster_truck("Truck_NitroBulldozer", c_tr, (0.0, 2.0, 0.0), yaw=yaw_show, body_col=AMBER, stripe_col=INK,
                        frame_col=ORANGE, rim_col=ORANGE, blower_col=STEEL, style="dozer", tread="lug")
    build_monster_truck("Truck_NeonRaptor", c_tr, (5.0, 2.0, 0.0), yaw=yaw_show, body_col=PLUM, stripe_col=CYAN_GLOW,
                        frame_col=INK, rim_col=CYAN_GLOW, blower_col=CHROME, style="stunt", tread="lug", glow_col=CYAN_GLOW)
    build_monster_truck("Truck_IronGoliath", c_tr, (10.0, 2.0, 0.0), yaw=yaw_show, body_col=IRONGREEN, stripe_col=COPPER,
                        frame_col=COPPER, rim_col=COPPER, blower_col=COPPER, style="retro", tread="paddle")

    build_derby_car("DerbyCar_Bruiser_88", c_db, (-7.2, -5.0, 0.0), yaw=radians(150), body_col=BRICK, trim_col=CREAM, number="88")
    build_derby_car("DerbyCar_Wrecker_09", c_db, (-2.8, -5.0, 0.0), yaw=radians(150), body_col=OCHRE, trim_col=RUST, number="09")
    build_customization_parts_rack(c_db, (4.8, -5.0, 0.0))

    build_arena_cast(c_cs, origin=(0.0, -10.5, 0.0))

    clean_export_glb(HERE / "MonsterTruckArena_Trucks_And_Cast.glb")
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "MonsterTruckArena_Trucks_And_Cast.blend"), compress=True)
    print(f"Exported {HERE / 'MonsterTruckArena_Trucks_And_Cast.blend'} and .glb")

    if "--no-renders" not in sys.argv:
        from avalon1928_kit import stage, shoot
        stage(sun=(48, 0, 145), strength=3.1, sky="a9c8d8", sky_strength=0.82)
        shoot("trucks_custom_lineup.png", (0.2, -21.0, 8.4), (0.0, -1.2, 1.4), 28, (1600, 820))
        shoot("arena_cast.png", (0.8, -24.5, 3.8), (0.8, -11.5, 1.1), 31, (1600, 760))


if __name__ == "__main__":
    main()
