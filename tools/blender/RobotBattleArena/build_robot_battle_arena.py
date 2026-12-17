"""Avalon-style Robot Battle Arena: Lexan BattleBox, Hazards, Builder Pits & Judges Booth (Blender 5.3).

Exports:
  RobotBattleArena_BattleBox_And_Pits.blend
  RobotBattleArena_BattleBox_And_Pits.glb
Renders:
  battlebox_overview.png
  battlebox_closeup.png
  battlebox_pits_and_control.png
"""

import math
import random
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
    AMBER, BLACK, BRICK, CANVAS, CHROME, CLAY, CLEAR_GLASS, COAL, COAT, COPPER,
    CREAM, FIRE_GLOW, GLASS, GLOW, GOLD, HAIR, INK, IRIS, IRONGREEN, JUMPSUIT,
    LAMPGLOW, LEAF, MARIGOLD, MOSS, NAVY, OCHRE, OLIVE, ORANGE, PANTS, PLUM, RED,
    RUST, RUST_RED, SAFELIGHT, SAGE, SAIL, SAND, SEAL, SKIN, SLATE, SNOW, STEEL,
    STONE, STRAW, TEAK, TEAL, TIRE, TRIM, Builder, Piece, avalon_paint,
    build_cornice, build_goosenecks, build_quoins, build_signboard_3d,
    clean_export_glb, family, fresh, furn_barrel, furn_desk_and_chair,
    wall_pierced,
)
from build_bots_and_cast import (
    CYAN_GLOW, build_bot_customization_rack, build_combat_bot,
    build_wreckage_debris,
)

HERE = wk.kit.HERE = HERE_DIR


def add_spectator(m: Builder, x, y, z, yaw, shirt_col, cap_col):
    cr, sr = cos(yaw), sin(yaw)
    m.box(x, y, z + 0.24, 0.34, 0.22, 0.44, NAVY, tilt_z=yaw)
    m.box(x, y, z + 0.60, 0.36, 0.22, 0.40, shirt_col, tilt_z=yaw)
    for sx in (-0.23, 0.23):
        m.rod((x + sx * cr, y + sx * sr, z + 0.74), (x + sx * cr, y + sx * sr + 0.12 * sr, z + 1.02), 0.055, shirt_col, 6)
    m.ball(x, y, z + 0.94, 0.15, "e7a777", 8, 6)
    m.oval(x, y, z + 1.03, 0.15, 0.16, 0.10, cap_col, n=8, m=4)


def build_battlebox_and_stands(coll):
    """Main Lexan-armored combat BattleBox w/ hazards + 3-sided tiered bleachers & Jumbotron."""
    p = Piece("Arena_BattleBox", coll)
    m = p.m
    zc = 0.46  # Combat floor deck height

    # Outer Championship Floor Concourse
    m.box(0.0, -2.5, -0.25, 56.0, 52.0, 0.50, SEAL)

    # 1. Steel BattleBox Combat Deck (20m x 18m armored checkered steel square)
    m.box(0.0, 2.0, 0.22, 21.4, 19.4, 0.44, COAL)
    for gx in range(-4, 5):
        for gy in range(-4, 5):
            if (gx + gy) % 2 == 0:
                m.box(gx * 2.1, 2.0 + gy * 1.9, zc - 0.02, 2.05, 1.85, 0.04, SLATE)

    # Red Square & Blue Square Starting Zones in opposite corners
    m.box(-7.2, -4.4, zc + 0.01, 2.8, 2.8, 0.03, RED)
    m.box( 7.2,  8.4, zc + 0.01, 2.8, 2.8, 0.03, NAVY)
    m.box( 0.0,  2.0, zc + 0.01, 3.6, 3.6, 0.02, AMBER)
    m.box( 0.0,  2.0, zc + 0.02, 2.9, 2.9, 0.02, COAL)
    p.t.text("RED", -7.2, -4.4, zc + 0.05, 0.48, CREAM, "+z")
    p.t.text("BLUE", 7.2,  8.4, zc + 0.05, 0.48, CREAM, "+z")

    # 2. BattleBox Arena Hazards:
    # (A) Pop-Up Pneumatic Floor Flippers (2 flush, 2 actively angled up!)
    for fx, fy, up in ((-3.2, 4.6, True), (3.2, -0.6, False), (-3.2, -0.6, False), (3.2, 4.6, True)):
        m.box(fx, fy, zc + 0.02, 1.65, 1.65, 0.04, INK)
        m.box(fx, fy, zc + (0.28 if up else 0.04), 1.48, 1.48, 0.08, AMBER,
              tilt_x=radians(-24) if up else 0.0)
        if up:
            m.rod((fx, fy - 0.3, zc), (fx, fy + 0.1, zc + 0.36), 0.07, CHROME, 6)

    # (B) Spinning Deck Killsaw Slots & Blades
    for kx, ky in ((-1.8, 2.0), (1.8, 2.0)):
        m.box(kx, ky, zc + 0.015, 0.28, 1.85, 0.04, INK)
        m.disc(kx, ky, zc + 0.14, 0.56, 0.04, STEEL, "x", 16)
        m.disc(kx, ky, zc + 0.14, 0.26, 0.06, RED, "x", 10)

    # (C) Corner Pneumatic Pulverizer Smash Hammers
    for hx, hy, col_h, rz in ((-8.2, 9.2, RED, -0.6), (8.2, -5.2, CYAN_GLOW, 2.5)):
        m.box(hx, hy, zc + 1.8, 0.36, 0.36, 3.6, STEEL)
        m.rod((hx, hy, zc + 3.2), (hx + cos(rz) * 1.6, hy + sin(rz) * 1.6, zc + 2.4), 0.09, GOLD, 8)
        m.cbox(hx + cos(rz) * 1.6, hy + sin(rz) * 1.6, zc + 1.85, 0.65, 0.95, 0.65, col_h, 0.05)

    # (D) East & West Wall Screw Augers
    for sx in (-10.0, 10.0):
        m.box(sx, 2.0, zc + 0.32, 0.58, 11.5, 0.58, INK)
        m.rod((sx * 0.97, -3.4, zc + 0.42), (sx * 0.97, 7.4, zc + 0.42), 0.22, COPPER, 10)

    # (E) SE Corner "Pit of Doom" Trapdoor Hazard
    m.box(7.0, -4.2, zc + 0.01, 2.6, 2.6, 0.04, RED)
    m.box(7.0, -4.2, zc + 0.02, 2.1, 2.1, 0.04, INK)

    # 3. Reinforced I-Beam Columns & Clear Polycarbonate Lexan Safety Walls (4m tall)
    x0, x1, y0, y1 = -10.5, 10.5, -7.5, 11.5
    cols_pos = [
        (-10.5, -7.5), (-3.5, -7.5), (3.5, -7.5), (10.5, -7.5),
        (-10.5, 11.5), (-3.5, 11.5), (3.5, 11.5), (10.5, 11.5),
        (-10.5, -1.2), (-10.5, 5.2), (10.5, -1.2), (10.5, 5.2),
    ]
    for cx_p, cy_p in cols_pos:
        m.box(cx_p, cy_p, 2.3, 0.34, 0.34, 4.4, STEEL)
    # Lexan glass walls between steel stanchions (solid lower kickplate + tall clear upper glass!)
    for sy, yw in (("N", y1), ("S", y0)):
        m.box(0.0, yw, 0.52, 21.0, 0.24, 0.95, INK)
        m.box(0.0, yw, 2.65, 20.6, 0.08, 3.2, CLEAR_GLASS)
        m.box(0.0, yw, 4.42, 21.4, 0.36, 0.32, STEEL)
    for sx_w in (x0, x1):
        m.box(sx_w, 2.0, 0.52, 0.24, 19.0, 0.95, INK)
        m.box(sx_w, 2.0, 2.65, 0.08, 18.6, 3.2, CLEAR_GLASS)
        m.box(sx_w, 2.0, 4.42, 0.36, 19.4, 0.32, STEEL)

    # Overhead Open Box-Truss Arena Light Rig (keeps top center open to view inside from camera!)
    for sx_l in (-10.2, 10.2):
        m.rod((sx_l, -7.5, 4.65), (sx_l, 11.5, 4.65), 0.14, STEEL, 6)
        for ly in (-4.0, 2.0, 8.0):
            m.box(sx_l * 0.95, ly, 4.70, 0.38, 0.95, 0.28, INK)
            m.box(sx_l * 0.91, ly, 4.66, 0.10, 0.80, 0.18, LAMPGLOW)

    # 4. North, West & East Stepped Spectator Grandstands + Spectators
    rng = random.Random(422)
    shirts = (RED, TEAL, GOLD, PLUM, ORANGE, CREAM, IRONGREEN)
    # North Main Grandstand (y = 13.5..18.5, x = -12..12)
    for sx in (-10, -4, 4, 10):
        m.box(sx, 16.0, 1.5, 0.32, 0.32, 3.0, STEEL)
    for tier in range(4):
        ty = 13.5 + tier * 1.15
        tz = 0.85 + tier * 0.60
        m.box(0.0, ty, tz, 24.0, 1.15, 0.26, SLATE if tier % 2 else STONE)
        m.box(0.0, ty - 0.30, tz + 0.24, 24.0, 0.40, 0.14, RED)
        if tier >= 1:
            for fx in range(-10, 11, 3):
                if rng.random() < 0.78:
                    add_spectator(m, fx + rng.uniform(-0.3, 0.3), ty - 0.22, tz + 0.26, pi,
                                  rng.choice(shirts), rng.choice((RED, GOLD, INK)))
    # West & East Wing Bleachers (clear of South Paddock Pit & Judges buildings!)
    for side in (-1, 1):
        bx = side * 14.5
        yaw_f = pi * 0.5 if side < 0 else -pi * 0.5
        for sy_p in (-4, 2, 8):
            m.box(bx + side * 1.5, sy_p, 1.2, 0.30, 0.30, 2.4, STEEL)
        for tier in range(3):
            tx = bx + side * (tier * 1.15)
            tz = 0.80 + tier * 0.58
            m.box(tx, 2.0, tz, 1.15, 18.0, 0.26, SLATE if tier % 2 else STONE)
            m.box(tx - side * 0.30, 2.0, tz + 0.24, 0.40, 18.0, 0.14, NAVY)
            for fy in range(-6, 11, 3):
                if rng.random() < 0.72:
                    add_spectator(m, tx - side * 0.22, fy, tz + 0.26, yaw_f, rng.choice(shirts), GOLD)

    # 5. Championship Jumbotron Scoreboard Arch behind North Grandstands
    for sx in (-4.8, 4.8):
        m.box(sx, 19.6, 4.4, 0.52, 0.52, 8.8, STEEL)
    m.cbox(0.0, 19.6, 7.6, 12.2, 0.90, 3.2, INK, 0.05)
    m.box(0.0, 19.12, 7.3, 10.8, 0.06, 2.0, COAL)
    m.box(-3.0, 19.08, 7.1, 3.8, 0.05, 0.95, CYAN_GLOW)
    m.box( 3.0, 19.08, 7.1, 3.8, 0.05, 0.95, FIRE_GLOW)
    p.t.text("ROBOT BATTLE LEAGUE", 0.0, 19.06, 8.45, 0.58, GOLD, "-y", fit=10.2)
    p.t.text("KO: 02:14  |  HEAVYWEIGHT", 0.0, 19.06, 6.15, 0.30, CREAM, "-y", fit=9.2)

    ob = p.done()
    avalon_paint(family(ob), tag="BattleBox", emissive_hexes=wk.kit.EMISSIVE + (CYAN_GLOW, FIRE_GLOW))
    return ob


def build_builder_pits_shop(coll):
    """Hollow walkable Bot Customization Pits w/ team benches, CNC, crane & removable *_Roof."""
    p = Piece("Arena_Builder_Pits", coll)
    rp = Piece("Arena_Builder_Pits_Roof", coll)
    m, mr = p.m, rp.m

    cx, cy = -10.5, -18.5
    L, Wd, H = 15.0, 8.8, 4.2
    hl, hw = L * 0.5, Wd * 0.5

    m.box(cx, cy, 0.08, L + 1.0, Wd + 1.2, 0.16, STONE)
    m.box(cx, cy, 0.17, L - 0.5, Wd - 0.5, 0.04, COAL)

    # North Wall (+Y facing BattleBox!) -> Wide Open Load-In Pit Bay + Entry Door + Viewing Windows
    wall_pierced(m, (cx + hl, cy + hw), (cx - hl, cy + hw), 0.16, H - 0.16, 0.24, SLATE,
                 [{"kind": "door", "s": -3.2, "w": 3.4, "z0": 0.0, "z1": 3.10, "hinge_open": 0},
                  {"kind": "door", "s":  0.5, "w": 1.35, "z0": 0.0, "z1": 2.30, "hinge_open": 75.0, "door_col": ORANGE},
                  {"kind": "window", "s": 4.2, "w": 3.0, "z0": 0.95, "z1": 2.65}],
                 trim_col=GOLD, mul_col=INK, glass_col=CLEAR_GLASS)
    # South, West & East Hollow Walls
    wall_pierced(m, (cx - hl, cy - hw), (cx + hl, cy - hw), 0.16, H - 0.16, 0.24, SLATE,
                 [{"kind": "window", "s": -3.8, "w": 2.4, "z0": 1.0, "z1": 2.65},
                  {"kind": "window", "s":  0.0, "w": 2.4, "z0": 1.0, "z1": 2.65},
                  {"kind": "window", "s":  3.8, "w": 2.4, "z0": 1.0, "z1": 2.65}],
                 trim_col=GOLD, mul_col=INK, glass_col=CLEAR_GLASS)
    wall_pierced(m, (cx - hl, cy + hw), (cx - hl, cy - hw), 0.16, H - 0.16, 0.24, SLATE,
                 [{"kind": "door", "s": 0.0, "w": 1.35, "z0": 0.0, "z1": 2.30, "hinge_open": 75.0, "door_col": ORANGE}],
                 trim_col=GOLD, mul_col=INK, glass_col=CLEAR_GLASS)
    wall_pierced(m, (cx + hl, cy - hw), (cx + hl, cy + hw), 0.16, H - 0.16, 0.24, SLATE,
                 [{"kind": "window", "s": 0.0, "w": 2.6, "z0": 1.0, "z1": 2.65}],
                 trim_col=GOLD, mul_col=INK, glass_col=CLEAR_GLASS)

    build_quoins(m, cx, cy, L, Wd, 0.16, H - 0.2, col1=AMBER, col2=INK)
    build_signboard_3d(p, "ROBOT BUILDER PITS & CUSTOM LAB", cx, cy + hw + 0.12, 3.85, 10.2, h=0.68, bg=NAVY, trim=GOLD, ink=CREAM, facing="+y")
    build_goosenecks(m, (-4.0, 0.0, 4.0), cx, cy + hw + 0.14, 3.55, dir_y=1.0)

    # Interior Team Build Stations: Hydraulic Service Lift Table + Overhead Gantry Hoist + Tool Cabinets + CNC Mill
    # Service Lift Table for Bot_DrumWrecker (left bay)
    m.box(cx - 3.6, cy - 0.4, 0.56, 2.4, 2.0, 0.72, ORANGE)
    m.box(cx - 3.6, cy - 0.4, 0.94, 2.6, 2.2, 0.08, STEEL)
    # Yellow overhead pit crane beam
    for sx in (-5.6, -1.6):
        m.box(cx + sx, cy - 0.4, 1.9, 0.22, 0.22, 3.4, GOLD)
    m.box(cx - 3.6, cy - 0.4, 3.55, 4.4, 0.22, 0.22, GOLD)
    # 3 Team Workbenches & Red Rolling Tool Chests along Back Wall
    for wx, tc in ((-4.2, TEAL), (0.0, RED), (4.2, AMBER)):
        m.box(cx + wx, cy - hw + 0.72, 0.52, 2.8, 0.78, 0.72, tc)
        m.box(cx + wx, cy - hw + 0.72, 0.92, 2.9, 0.84, 0.08, TEAK)
        m.box(cx + wx - 0.7, cy - hw + 0.72, 1.18, 0.55, 0.06, 0.36, INK)
        m.box(cx + wx - 0.7, cy - hw + 0.76, 1.18, 0.46, 0.02, 0.28, CYAN_GLOW)
    # CNC Machining Cabinet + Safety Gas Barrels
    m.cbox(cx + 5.6, cy + 1.2, 1.15, 1.4, 1.6, 1.9, STEEL, 0.04)
    m.box(cx + 4.88, cy + 1.2, 1.35, 0.06, 0.85, 0.72, CLEAR_GLASS)
    furn_barrel(m, cx + 6.0, cy - 1.8, 0.18, r=0.26, h=0.78, col=RED)

    # Removable Roof (*_Roof)
    build_cornice(mr, cx, cy, H + 0.08, L + 0.2, Wd + 0.2, col=AMBER, cap_col=INK)
    mr.box(cx, cy, H + 0.32, L + 0.4, Wd + 0.4, 0.22, COAL)
    for rx in (-3.6, 0.0, 3.6):
        mr.box(cx + rx, cy, H + 0.48, 1.8, 3.4, 0.14, CLEAR_GLASS)

    ob = p.done(); ro = rp.done(); ro.parent = ob
    avalon_paint(family(ob), tag="PitsShop", emissive_hexes=wk.kit.EMISSIVE + (CYAN_GLOW,))
    return ob


def build_judges_and_drivers_booth(coll):
    """Hollow walkable Drivers Operator Control Booth & Judges Scoring Suite w/ removable *_Roof."""
    p = Piece("Arena_Judges_And_Drivers", coll)
    rp = Piece("Arena_Judges_And_Drivers_Roof", coll)
    m, mr = p.m, rp.m

    cx, cy = 11.0, -18.0
    L, Wd, H = 13.0, 7.6, 4.0
    hl, hw = L * 0.5, Wd * 0.5

    m.box(cx, cy, 0.10, L + 1.0, Wd + 1.0, 0.20, STONE)
    # Panoramic CLEAR_GLASS North Wall (+Y overlooking BattleBox!) + Open Entry Door on West & South
    wall_pierced(m, (cx + hl, cy + hw), (cx - hl, cy + hw), 0.18, H - 0.18, 0.22, NAVY,
                 [{"kind": "window", "s": -3.2, "w": 4.2, "z0": 0.90, "z1": 2.95},
                  {"kind": "window", "s":  3.0, "w": 4.2, "z0": 0.90, "z1": 2.95}],
                 trim_col=GOLD, mul_col=INK, glass_col=CLEAR_GLASS)
    wall_pierced(m, (cx - hl, cy - hw), (cx + hl, cy - hw), 0.18, H - 0.18, 0.22, NAVY,
                 [{"kind": "door", "s": -2.8, "w": 1.45, "z0": 0.0, "z1": 2.30, "hinge_open": 75.0, "door_col": RED},
                  {"kind": "window", "s": 2.2, "w": 3.4, "z0": 0.95, "z1": 2.65}],
                 trim_col=GOLD, mul_col=INK, glass_col=CLEAR_GLASS)
    wall_pierced(m, (cx - hl, cy + hw), (cx - hl, cy - hw), 0.18, H - 0.18, 0.22, NAVY,
                 [{"kind": "door", "s": 0.0, "w": 1.35, "z0": 0.0, "z1": 2.30, "hinge_open": 75.0, "door_col": RED}],
                 trim_col=GOLD, mul_col=INK, glass_col=CLEAR_GLASS)
    wall_pierced(m, (cx + hl, cy - hw), (cx + hl, cy + hw), 0.18, H - 0.18, 0.22, NAVY,
                 [{"kind": "window", "s": 0.0, "w": 2.4, "z0": 0.95, "z1": 2.65}],
                 trim_col=GOLD, mul_col=INK, glass_col=CLEAR_GLASS)

    build_signboard_3d(p, "DRIVERS PODS & JUDGES BOOTH", cx, cy + hw + 0.12, 3.62, 9.6, h=0.64, bg=RED, trim=GOLD, ink=CREAM, facing="+y")

    # Interior 1 (Left Half): Red & Blue Driver Operating Pods + Telemetry Desks + READY/E-STOP Buttons!
    for dx_o, pad_col in ((-4.2, RED), (-1.4, TEAL)):
        m.box(cx + dx_o, cy + 1.4, 0.26, 2.2, 1.8, 0.16, pad_col)
        m.box(cx + dx_o, cy + 2.1, 0.72, 1.9, 0.55, 0.85, INK)
        m.ball(cx + dx_o - 0.55, cy + 2.1, 1.22, 0.12, LEAF, 8, 6)
        m.ball(cx + dx_o + 0.55, cy + 2.1, 1.22, 0.12, RED, 8, 6)
        m.box(cx + dx_o, cy + 2.1, 1.26, 0.65, 0.06, 0.36, CYAN_GLOW)

    # Interior 2 (Right Half): Three-Judge Scoring Desk + Championship Giant-Nut Display Case
    furn_desk_and_chair(m, cx + 2.2, cy + 1.4, 0.20, col_desk=TEAK, has_monitor=True, rot_z=0.0)
    furn_desk_and_chair(m, cx + 4.4, cy + 1.4, 0.20, col_desk=TEAK, has_monitor=True, rot_z=0.0)
    # Trophy & Bracket Wall Pedestal
    m.box(cx + 3.2, cy - 2.4, 0.75, 2.4, 0.65, 1.15, TEAK)
    m.lathe([(1.36, 0.24, 0.24, cy - 2.4, cx + 3.2), (1.72, 0.24, 0.24, cy - 2.4, cx + 3.2)], GOLD, 6)

    # Removable Roof (*_Roof)
    build_cornice(mr, cx, cy, H + 0.08, L + 0.2, Wd + 0.2, col=CREAM, cap_col=INK)
    mr.box(cx, cy, H + 0.30, L + 0.4, Wd + 0.4, 0.22, INK)

    ob = p.done(); ro = rp.done(); ro.parent = ob
    avalon_paint(family(ob), tag="JudgesDrivers", emissive_hexes=wk.kit.EMISSIVE + (CYAN_GLOW,))
    return ob


def populate_live_combat(coll):
    """Place active Combat Bots clashing inside the BattleBox + Bot under Customization in Pits."""
    zc = 0.46
    # Main Event Clash inside BattleBox: CobaltSpinner vs TwinFlipper!
    b1 = build_combat_bot("Arena_Bot_Cobalt", coll, (-1.8, 2.2, zc), yaw=radians(-65), variant="spinner",
                          body_col=TEAL, trim_col=CHROME, accent_col=ORANGE, glow_col=CYAN_GLOW)
    b1.rotation_euler.y = radians(8)
    b2 = build_combat_bot("Arena_Bot_Flipper", coll, (1.4, 2.4, zc), yaw=radians(105), variant="flipper",
                          body_col=PLUM, trim_col=SAIL, accent_col=CYAN_GLOW, glow_col=CYAN_GLOW)
    # Co-Main Clash: InfernoHammer launched airborne above sprung Floor Flipper vs SawJaw!
    b3 = build_combat_bot("Arena_Bot_Inferno", coll, (-3.2, 4.8, zc + 0.48), yaw=radians(-125), variant="hammer",
                          body_col=RED, trim_col=GOLD, accent_col=GOLD, glow_col=FIRE_GLOW)
    b3.rotation_euler.x = radians(-24)
    build_combat_bot("Arena_Bot_SawJaw", coll, (3.4, -1.2, zc), yaw=radians(38), variant="saw",
                     body_col=AMBER, trim_col=STEEL, accent_col=INK, glow_col=FIRE_GLOW)
    build_wreckage_debris(coll, (-5.2, -1.8, zc))

    # Bot on Hydraulic Service Lift Table inside Builder Pits Shop + Customization Rack nearby!
    build_combat_bot("Pit_Bot_DrumWrecker", coll, (-14.1, -18.9, 0.98), yaw=0.0, variant="drum",
                     body_col=IRONGREEN, trim_col=COPPER, accent_col=COPPER, glow_col=LAMPGLOW)
    build_bot_customization_rack(coll, (-7.8, -19.2, 0.18), yaw=0.0)


def main():
    coll = fresh("RobotBattleArena_BattleBox_And_Pits")
    c_box = bpy.data.collections.new("Arena_BattleBoxAndStands")
    c_bld = bpy.data.collections.new("Arena_PitsAndJudges")
    c_bot = bpy.data.collections.new("Arena_LiveBotsAndDecks")
    for c in (c_box, c_bld, c_bot):
        bpy.context.scene.collection.children.link(c)

    build_battlebox_and_stands(c_box)
    build_builder_pits_shop(c_bld)
    build_judges_and_drivers_booth(c_bld)
    populate_live_combat(c_bot)

    clean_export_glb(HERE / "RobotBattleArena_BattleBox_And_Pits.glb")
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "RobotBattleArena_BattleBox_And_Pits.blend"), compress=True)
    print(f"Exported {HERE / 'RobotBattleArena_BattleBox_And_Pits.blend'} and .glb")

    if "--no-renders" not in sys.argv:
        from avalon1928_kit import stage, shoot
        stage(sun=(48, 0, 145), strength=3.1, sky="a9c8d8", sky_strength=0.80)
        shoot("battlebox_overview.png", (0.0, -48.0, 34.0), (0.0, -1.5, 2.2), 32, (1600, 860))
        shoot("battlebox_closeup.png", (9.5, -13.5, 7.6), (0.0, 2.2, 1.4), 32, (1600, 860))
        for ob in bpy.data.objects:
            if ob.name.endswith("_Roof"):
                ob.hide_render = True
        shoot("battlebox_pits_and_control.png", (0.5, -34.0, 18.0), (0.0, -18.5, 1.4), 28, (1600, 860))


if __name__ == "__main__":
    main()
