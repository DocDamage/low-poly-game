"""Avalon-style Monster Truck Arena: Stadium, Custom Shop, Derby Ring, Stunt Ramps & Mud Bog (Blender 5.3).

Exports:
  MonsterTruckArena_Stadium_And_Course.blend
  MonsterTruckArena_Stadium_And_Course.glb
Renders:
  arena_overview.png
  arena_interiors.png
  arena_stunt_and_mud.png
"""

import math
import random
import sys
from math import cos, pi, radians, sin, tau
from pathlib import Path

import bpy
from mathutils import Vector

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
    STONE, STRAW, TEAK, TEAL, TIRE, TRIM, WATER_DEEP, WATER_MUD, Builder, Piece,
    add_avalon_wheel, avalon_paint, build_awning_strip, build_cornice,
    build_goosenecks, build_quoins, build_signboard_3d, clean_export_glb,
    family, fresh, furn_bar_counter, furn_barrel, furn_desk_and_chair,
    furn_staircase, npcs, wall_pierced,
)
from build_trucks_and_cast import (
    CYAN_GLOW, add_monster_wheel, build_customization_parts_rack,
    build_derby_car, build_monster_truck,
)

HERE = wk.kit.HERE = HERE_DIR


def build_mud_sheet(name, coll, cx, cy, w, d, z_top=-0.02, nx=14, ny=26, amp=0.032, tag="MUD"):
    """Build a translucent rippling mud surface over recessed muddy racing ruts."""
    m = Builder()
    rows = []
    for j in range(ny + 1):
        y = cy - d * 0.5 + d * (j / ny)
        row = []
        for i in range(nx + 1):
            x = cx - w * 0.5 + w * (i / nx)
            z = z_top + amp * (sin((x - cx) * 1.4) + 0.6 * cos(y * 0.75 + x * 0.4))
            row.append((x, y, z))
        rows.append(row)
    m.surface(rows, WATER_MUD, closed=False, caps=False)
    ob = m.build_mesh(name, coll)
    for poly in ob.data.polygons:
        poly.use_smooth = True
    avalon_paint([ob], tag=tag)
    return ob


def add_spectator(m: Builder, x, y, z, yaw, shirt_col, cap_col):
    """Low-poly cheering spectator figurine for arena grandstands."""
    cr, sr = cos(yaw), sin(yaw)
    m.box(x, y, z + 0.24, 0.34, 0.22, 0.44, NAVY, tilt_z=yaw)
    m.box(x, y, z + 0.60, 0.36, 0.22, 0.40, shirt_col, tilt_z=yaw)
    for sx in (-0.23, 0.23):
        ax, ay = x + sx * cr, y + sx * sr
        m.rod((ax, ay, z + 0.74), (ax, ay + sr * 0.12, z + 1.02), 0.055, shirt_col, 6)
    m.ball(x, y, z + 0.94, 0.15, "e7a777", 8, 6)
    m.oval(x, y, z + 1.03, 0.15, 0.16, 0.10, cap_col, n=8, m=4)


def add_crush_bus(m: Builder, cx, cy, z0):
    """Crushed Avalon Transit bus serving as a signature monster-truck freestyle obstacle."""
    m.cbox(cx, cy, z0 + 0.62, 2.25, 7.6, 1.24, AMBER, 0.08)
    m.cbox(cx, cy, z0 + 1.48, 2.10, 7.1, 0.64, CREAM, 0.06)
    m.box(cx, cy, z0 + 1.18, 2.28, 7.45, 0.10, INK)
    for wy in (-2.4, -1.2, 0.0, 1.2, 2.4):
        for sx in (-1.06, 1.06):
            m.box(cx + sx, cy + wy, z0 + 1.45, 0.06, 0.78, 0.42, CLEAR_GLASS)
    for wy in (-2.3, 2.1):
        for sx in (-1.12, 1.12):
            m.disc(cx + sx, cy + wy, z0 + 0.36, 0.36, 0.16, TIRE, "x", 10)


def build_stadium_and_stands(coll):
    """Oval stadium concrete apron, clay dirt track, perimeter Jersey barriers, bleachers & floodlights."""
    p = Piece("Arena_StadiumAndStands", coll)
    m = p.m
    # Outer stadium concourse apron + thick clay arena floor (leaving clean Mud Bog trench slots on East)
    m.box(0.0, 0.0, -0.35, 86.0, 62.0, 0.62, SEAL)
    # Main clay competition bowl (x = -34..13, plus East paddock strip around Mud Bog lanes!)
    m.box(-9.0, 0.0, -0.06, 48.0, 39.0, 0.14, CLAY)
    m.box(16.0, 0.0, -0.06, 6.0, 39.0, 0.14, OCHRE)
    m.box(29.5, 0.0, -0.06, 7.0, 39.0, 0.14, CLAY)
    for k_y in (-16.5, 16.5):
        m.box(22.5, k_y, -0.06, 14.0, 6.0, 0.14, CLAY)
    # Painted dirt oval track borders & checkered start/finish stripe across paddock entry
    for i in range(18):
        x0 = -16.0 + i * 1.4
        for c_i in range(2):
            m.box(x0, -14.0 + c_i * 0.45, 0.015, 0.70, 0.45, 0.02, SNOW if (i + c_i) % 2 == 0 else INK)

    # Jersey concrete retaining wall segments around oval track (open West Custom Pit & SE entry!)
    # North straight barrier
    for k in range(26):
        bx = -31.0 + k * 2.5
        m.cbox(bx, 18.8, 0.55, 2.42, 0.56, 1.10, RED if k % 2 == 0 else CREAM, 0.04)
    # South straight barrier (gap between x=-29..-16 for Custom Garage drive-in!)
    for k in range(26):
        bx = -31.0 + k * 2.5
        if -29.5 < bx < -17.5 or -8.5 < bx < -3.5:
            continue
        m.cbox(bx, -18.8, 0.55, 2.42, 0.56, 1.10, RED if k % 2 == 0 else CREAM, 0.04)
    # East & West curve barriers
    for sx in (-32.4, 32.8):
        for k in range(15):
            by = -17.5 + k * 2.5
            m.cbox(sx, by, 0.55, 0.56, 2.42, 1.10, CREAM if k % 2 == 0 else RED, 0.04)

    # Multi-tier North & South Bleacher Grandstands cleanly clear of VIP Tower (NW) and Custom Paddock (SW)
    rng = random.Random(901)
    shirt_cols = (RED, TEAL, GOLD, PLUM, ORANGE, CREAM, IRONGREEN)
    stand_specs = [
        # (side, x_start, x_end)
        ( 1, -15.0, 26.0),   # North main grandstand (east of VIP Control Tower stairs)
        ( -1, -2.0, 28.0),   # South grandstand (east of Custom Garage, Parts Rack & RTI Flex)
    ]
    for side, xs0, xs1 in stand_specs:
        base_y = side * 20.8
        yaw_fan = pi if side > 0 else 0.0
        span = xs1 - xs0
        cx_s = (xs0 + xs1) * 0.5
        # Steel under-stand support columns + rear concourse deck
        for sx in range(int(xs0) + 2, int(xs1), 8):
            for dy in (1.2, 5.2):
                m.box(sx, base_y + side * dy, 1.8, 0.34, 0.34, 3.6, STEEL)
        for tier in range(5):
            ty = base_y + side * (tier * 1.15 + 0.65)
            tz = 0.95 + tier * 0.62
            m.box(cx_s, ty, tz, span, 1.15, 0.28, SLATE if tier % 2 else STONE)
            m.box(cx_s, ty - side * 0.32, tz + 0.26, span, 0.42, 0.14, RED if side < 0 else NAVY)
            if tier >= 1:
                for fx in range(int(xs0) + 2, int(xs1) - 1, 3):
                    if rng.random() < 0.72:
                        add_spectator(
                            m, fx + rng.uniform(-0.35, 0.35), ty - side * 0.25, tz + 0.28,
                            yaw_fan, rng.choice(shirt_cols), rng.choice((RED, GOLD, INK, SAIL)),
                        )
        # Safety front & back handrails
        m.rod((xs0, base_y - side * 0.1, 1.85), (xs1, base_y - side * 0.1, 1.85), 0.04, GOLD, 6)
        m.rod((xs0, base_y + side * 5.8, 4.35), (xs1, base_y + side * 5.8, 4.35), 0.05, INK, 6)

    # Monumental Jumbotron Scoreboard & Pyro Truss Arch (North Center Grandstand)
    jx, jy = 4.0, 26.8
    for sx in (-5.2, 5.2):
        m.box(jx + sx, jy, 4.5, 0.55, 0.55, 9.0, STEEL)
    m.cbox(jx, jy, 8.2, 12.8, 0.95, 3.6, INK, 0.06)
    m.box(jx, jy - 0.50, 8.0, 11.4, 0.08, 2.3, COAL)
    m.box(jx - 3.2, jy - 0.53, 7.6, 4.0, 0.06, 1.1, CYAN_GLOW)
    m.box(jx + 3.2, jy - 0.53, 7.6, 4.0, 0.06, 1.1, FIRE_GLOW)
    p.t.text("MONSTER TRUCK ARENA", jx, jy - 0.55, 9.15, 0.65, GOLD, "-y", fit=10.8)
    p.t.text("DERBY  |  STUNT  |  MUD BOG", jx, jy - 0.55, 6.65, 0.34, CREAM, "-y", fit=9.8)
    # Twin Pyro Flame Stacks atop Scoreboard
    for sx in (-5.2, 5.2):
        m.lathe([(10.0, 0.30, 0.30, jy, jx + sx), (10.7, 0.36, 0.36, jy, jx + sx)], STEEL, 10)
        m.cone(jx + sx, jy, 11.2, 0.42, 0.04, 1.35, FIRE_GLOW, n=8)
        m.cone(jx + sx, jy, 11.1, 0.24, 0.02, 0.85, LAMPGLOW, n=7)

    # Four Corner Stadium Floodlight Masts
    for lx, ly in ((-34.5, -21.0), (34.5, -21.0), (-34.5, 21.0), (34.5, 21.0)):
        ang = math.atan2(-ly, -lx)
        m.rod((lx, ly, 0.0), (lx, ly, 12.2), 0.24, STEEL, 8)
        m.box(lx, ly, 12.4, 0.45, 3.8, 1.45, INK, tilt_z=ang)
        cr, sr = cos(ang), sin(ang)
        for row in (-0.35, 0.35):
            for col in (-1.25, -0.42, 0.42, 1.25):
                fx = lx + 0.26 * cr - col * sr
                fy = ly + 0.26 * sr + col * cr
                m.ball(fx, fy, 12.4 + row, 0.19, LAMPGLOW, 7, 4)

    ob = p.done()
    avalon_paint(family(ob), tag="Stadium", emissive_hexes=wk.kit.EMISSIVE + (CYAN_GLOW, FIRE_GLOW))
    return ob


def build_custom_garage(coll):
    """Hollow walkable 2-bay Monster Truck Customization & Speed Shop w/ removable *_Roof."""
    p = Piece("Arena_Custom_Garage", coll)
    rp = Piece("Arena_Custom_Garage_Roof", coll)
    m, mr = p.m, rp.m

    cx, cy, z0 = -24.5, -23.5, 0.0
    L, Wd, H = 14.0, 9.6, 4.8
    hl, hw = L * 0.5, Wd * 0.5

    # Concrete shop pad + pit trench drain
    m.box(cx, cy, 0.08, L + 1.2, Wd + 1.6, 0.16, STONE)
    m.box(cx, cy, 0.17, L - 0.6, Wd - 0.6, 0.04, COAL)

    # Front North Wall (+Y, facing the arena track) -> TWO WIDE OPEN GARAGE BAYS (4.3m each!) + Walk-In Door
    #Note: wall runs +X->-X so outward normal points +Y!
    wall_pierced(m, (cx + hl, cy + hw), (cx - hl, cy + hw), 0.16, H - 0.16, 0.28, BRICK,
                 [{"kind": "door", "s": -3.8, "w": 4.2, "z0": 0.0, "z1": 3.55, "hinge_open": 0},
                  {"kind": "door", "s":  1.5, "w": 4.2, "z0": 0.0, "z1": 3.55, "hinge_open": 0},
                  {"kind": "door", "s":  5.4, "w": 1.35, "z0": 0.0, "z1": 2.35, "hinge_open": 75.0, "door_col": ORANGE}],
                 trim_col=CREAM, mul_col=INK, glass_col=CLEAR_GLASS)
    # Rolled-up garage door drums above both truck bays
    for bx_o in (-1.5, 3.8):
        m.rod((cx + bx_o - 2.0, cy + hw - 0.28, 3.62), (cx + bx_o + 2.0, cy + hw - 0.28, 3.62), 0.22, CREAM, 10)
    # Back South Wall (-Y) w/ panoramic shop windows
    wall_pierced(m, (cx - hl, cy - hw), (cx + hl, cy - hw), 0.16, H - 0.16, 0.28, BRICK,
                 [{"kind": "window", "s": -3.6, "w": 2.4, "z0": 1.15, "z1": 2.85},
                  {"kind": "window", "s":  0.0, "w": 2.4, "z0": 1.15, "z1": 2.85},
                  {"kind": "window", "s":  3.6, "w": 2.4, "z0": 1.15, "z1": 2.85}],
                 trim_col=CREAM, mul_col=INK, glass_col=CLEAR_GLASS)
    # West & East Side Walls w/ clear shop windows & side exit door
    wall_pierced(m, (cx - hl, cy + hw), (cx - hl, cy - hw), 0.16, H - 0.16, 0.28, BRICK,
                 [{"kind": "window", "s": -1.8, "w": 2.2, "z0": 1.15, "z1": 2.85},
                  {"kind": "window", "s":  1.8, "w": 2.2, "z0": 1.15, "z1": 2.85}],
                 trim_col=CREAM, mul_col=INK, glass_col=CLEAR_GLASS)
    wall_pierced(m, (cx + hl, cy - hw), (cx + hl, cy + hw), 0.16, H - 0.16, 0.28, BRICK,
                 [{"kind": "door", "s": 0.0, "w": 1.3, "z0": 0.0, "z1": 2.35, "hinge_open": 75.0, "door_col": ORANGE}],
                 trim_col=CREAM, mul_col=INK, glass_col=CLEAR_GLASS)

    build_quoins(m, cx, cy, L, Wd, 0.16, H - 0.2, col1=CREAM, col2=STONE)
    build_signboard_3d(p, "MONSTER CUSTOMS & SPEED SHOP", cx, cy + hw + 0.14, 4.35, 10.6, h=0.76, bg=NAVY, trim=GOLD, ink=AMBER, facing="+y")
    build_goosenecks(m, (-4.2, 0.0, 4.2), cx, cy + hw + 0.16, 4.05, dir_y=1.0)

    # Interior 1: Two-Post Yellow Hydraulic Lift in Left Bay (x = cx - 3.5, clear of 66-inch tires)
    hx, hy = cx - 3.5, cy - 0.6
    for sx in (-2.38, 2.38):
        m.box(hx + sx, hy, 1.95, 0.28, 0.36, 3.6, GOLD)
        m.box(hx + sx, hy, 0.24, 0.62, 0.62, 0.14, INK)
    m.box(hx, hy, 3.72, 5.05, 0.24, 0.22, GOLD)
    for ay in (-1.45, 1.45):
        m.box(hx, hy + ay, 1.62, 2.55, 0.24, 0.16, ORANGE)

    # Interior 2: Right Bay Dyno Rollers, Workbenches, Tool Chests, Paint Tank & Compressor
    dx, dy = cx + 1.8, cy - 0.4
    for ry in (-1.4, 1.4):
        m.rod((dx - 1.2, dy + ry, 0.22), (dx + 1.2, dy + ry, 0.22), 0.16, STEEL, 10)
    # Shop workbenches & red rolling Snap-Style tool cabinets along South wall
    m.box(cx - 3.2, cy - hw + 0.72, 0.62, 4.2, 0.78, 0.88, RED)
    m.box(cx - 3.2, cy - hw + 0.72, 1.08, 4.3, 0.84, 0.08, CHROME)
    m.box(cx + 2.8, cy - hw + 0.72, 0.56, 4.6, 0.78, 0.76, TEAK)
    for vx in (cx + 1.4, cx + 4.2):
        m.box(vx, cy - hw + 0.70, 1.12, 0.32, 0.28, 0.30, STEEL)
    # Air compressor tank & welding cart w/ oxygen/acetylene cylinders
    m.lathe([(0.20, 0.24, 0.24, cy - hw + 0.75, cx - 6.0), (1.15, 0.24, 0.24, cy - hw + 0.75, cx - 6.0)], CYAN_GLOW, 10)
    furn_barrel(m, cx + 6.0, cy - 2.8, 0.18, r=0.28, h=0.82, col=ORANGE)
    furn_barrel(m, cx + 6.0, cy - 1.9, 0.18, r=0.28, h=0.82, col=TEAL)

    # Removable Parented Roof (*_Roof)
    build_cornice(mr, cx, cy, H + 0.08, L + 0.2, Wd + 0.2, col=CREAM, cap_col=INK)
    mr.box(cx, cy, H + 0.34, L + 0.4, Wd + 0.4, 0.26, SLATE)
    for rx in (-3.2, 0.0, 3.2):
        mr.box(cx + rx, cy, H + 0.54, 1.8, 3.6, 0.16, CLEAR_GLASS)

    ob = p.done(); ro = rp.done(); ro.parent = ob
    avalon_paint(family(ob), tag="Garage", emissive_hexes=wk.kit.EMISSIVE + (CYAN_GLOW,))
    return ob


def build_vip_control_tower(coll):
    """Hollow walkable 2-story Ticket/Merch Concourse + VIP Press & Announcer Booth (*_Roof)."""
    p = Piece("Arena_VIP_ControlTower", coll)
    rp = Piece("Arena_VIP_ControlTower_Roof", coll)
    m, mr = p.m, rp.m

    cx, cy = -24.0, 24.8
    L, Wd = 10.5, 6.2
    hl, hw = L * 0.5, Wd * 0.5
    H1, H2 = 3.6, 3.2

    # Level 1 Slab + Hollow Ticketing & Souvenir Lobby
    m.box(cx, cy, 0.10, L + 1.4, Wd + 1.4, 0.20, STONE)
    # South Front Wall (-Y facing stadium!) w/ wide open double-doors & clear display windows
    wall_pierced(m, (cx - hl, cy - hw), (cx + hl, cy - hw), 0.18, H1 - 0.18, 0.24, CREAM,
                 [{"kind": "door", "s": -2.4, "w": 1.65, "z0": 0.0, "z1": 2.35, "hinge_open": 75.0, "door_col": NAVY},
                  {"kind": "window", "s": 1.8, "w": 3.2, "z0": 0.95, "z1": 2.55}],
                 trim_col=NAVY, mul_col=INK, glass_col=CLEAR_GLASS)
    wall_pierced(m, (cx + hl, cy + hw), (cx - hl, cy + hw), 0.18, H1 - 0.18, 0.24, CREAM,
                 [{"kind": "door", "s": 0.0, "w": 1.55, "z0": 0.0, "z1": 2.35, "hinge_open": 72.0, "door_col": NAVY}],
                 trim_col=NAVY, mul_col=INK, glass_col=CLEAR_GLASS)
    wall_pierced(m, (cx - hl, cy + hw), (cx - hl, cy - hw), 0.18, H1 - 0.18, 0.24, CREAM,
                 [{"kind": "window", "s": 0.0, "w": 2.4, "z0": 1.0, "z1": 2.55}], trim_col=NAVY, mul_col=INK, glass_col=CLEAR_GLASS)
    wall_pierced(m, (cx + hl, cy - hw), (cx + hl, cy + hw), 0.18, H1 - 0.18, 0.24, CREAM,
                 [{"kind": "window", "s": 0.0, "w": 2.4, "z0": 1.0, "z1": 2.55}], trim_col=NAVY, mul_col=INK, glass_col=CLEAR_GLASS)

    build_awning_strip(m, cx + 1.8, cy - hw - 0.02, 2.75, 4.2, 0.0, out=1.1, drop=0.35, c1=RED, c2=CREAM)
    furn_bar_counter(m, cx + 1.8, cy - 0.6, 0.20, length=3.8, col_body=NAVY, col_top=TEAK)
    # Trophies & Merch Display Shelf on Level 1
    m.box(cx - 2.6, cy + 1.8, 0.95, 2.8, 0.55, 1.55, TEAK)
    for tx in (-3.4, -2.6, -1.8):
        m.lathe([(1.74, 0.10, 0.10, cy + 1.8, cx + tx), (2.06, 0.14, 0.14, cy + 1.8, cx + tx)], GOLD, 8)

    # Exterior Steel Staircase on East Flank climbing to Level 2 Press Skybox
    furn_staircase(m, (cx + hl + 0.95, cy + 2.2), (cx + hl + 0.95, cy - 2.2), 0.20, H1 + 0.18, width=1.15, col_step=STEEL, col_rail=GOLD)

    # Level 2 Deck + Panoramic Race Control & Announcer Skybox
    z2 = H1
    m.box(cx + 0.5, cy, z2 + 0.10, L + 2.2, Wd + 0.6, 0.20, STONE)
    wall_pierced(m, (cx - hl, cy - hw), (cx + hl, cy - hw), z2 + 0.18, H2 - 0.18, 0.22, NAVY,
                 [{"kind": "window", "s": -2.4, "w": 3.8, "z0": 0.85, "z1": 2.45},
                  {"kind": "window", "s":  2.4, "w": 3.8, "z0": 0.85, "z1": 2.45}],
                 trim_col=GOLD, mul_col=INK, glass_col=CLEAR_GLASS)
    wall_pierced(m, (cx + hl, cy + hw), (cx - hl, cy + hw), z2 + 0.18, H2 - 0.18, 0.22, NAVY,
                 [{"kind": "window", "s": 0.0, "w": 3.6, "z0": 0.85, "z1": 2.45}], trim_col=GOLD, mul_col=INK, glass_col=CLEAR_GLASS)
    wall_pierced(m, (cx - hl, cy + hw), (cx - hl, cy - hw), z2 + 0.18, H2 - 0.18, 0.22, NAVY,
                 [{"kind": "window", "s": 0.0, "w": 2.6, "z0": 0.85, "z1": 2.45}], trim_col=GOLD, mul_col=INK, glass_col=CLEAR_GLASS)
    wall_pierced(m, (cx + hl, cy - hw), (cx + hl, cy + hw), z2 + 0.18, H2 - 0.18, 0.22, NAVY,
                 [{"kind": "door", "s": 0.0, "w": 1.35, "z0": 0.0, "z1": 2.35, "hinge_open": 75.0, "door_col": ORANGE}],
                 trim_col=GOLD, mul_col=INK, glass_col=CLEAR_GLASS)

    # Interior Skybox Furniture: Dual Announcer Timing Console & Swivel Chairs facing -Y Stadium!
    furn_desk_and_chair(m, cx - 2.0, cy - 1.3, z2 + 0.20, col_desk=INK, has_monitor=True, rot_z=pi)
    furn_desk_and_chair(m, cx + 2.0, cy - 1.3, z2 + 0.20, col_desk=INK, has_monitor=True, rot_z=pi)
    build_signboard_3d(p, "VIP PRESS & RACE CONTROL", cx, cy - hw - 0.12, z2 + H2 - 0.32, 9.2, h=0.68, bg=RED, trim=GOLD, ink=CREAM, facing="-y")

    # Removable Upper Skybox Roof
    build_cornice(mr, cx, cy, z2 + H2 + 0.08, L + 0.3, Wd + 0.3, col=CREAM, cap_col=INK)
    mr.box(cx, cy, z2 + H2 + 0.30, L + 0.5, Wd + 0.5, 0.22, INK)
    mr.box(cx + 2.8, cy + 1.0, z2 + H2 + 0.65, 1.4, 1.4, 0.45, STEEL)
    mr.rod((cx - 3.6, cy + 1.6, z2 + H2 + 0.35), (cx - 3.6, cy + 1.6, z2 + H2 + 2.2), 0.04, CHROME, 6)

    ob = p.done(); ro = rp.done(); ro.parent = ob
    avalon_paint(family(ob), tag="VIPTower", emissive_hexes=wk.kit.EMISSIVE + (CYAN_GLOW,))
    return ob


def build_competition_zones(coll):
    """Destruction Derby Octagon, Crush-Car Stack, Freestyle Mega-Ramps + Pyro Ring, Dual Mud Bog Lanes, and RTI Flex Pad."""
    p = Piece("Arena_Competition_Zones", coll)
    m = p.m

    # ---- ZONE A: Destruction Derby Pit (West Quadrant cx = -18.5, cy = 2.0) ----
    dx, dy = -18.5, 2.0
    for k in range(20):
        a = k * tau / 20
        px, py = dx + 8.8 * cos(a), dy + 7.2 * sin(a)
        m.lathe([(0.0, 0.52, 0.52, py, px), (0.68, 0.52, 0.52, py, px)], RED if k % 2 == 0 else CREAM, 10)
        m.rod((px, py, 0.0), (px, py, 1.15), 0.08, INK, 6)
    m.cbox(dx, dy + 7.9, 1.85, 6.2, 0.24, 0.72, INK, 0.04)
    p.t.text("DERBY RING", dx, dy + 7.75, 1.85, 0.42, AMBER, "-y", fit=5.2)

    # Crush-Car Row beside Derby Ring (X = -6.5..-1.5, Y = -6.5) -> 4 battered Avalon hulls ready to crush!
    for idx, (cx_c, bc) in enumerate(((-8.2, BRICK), (-6.3, SAGE), (-4.4, OCHRE), (-2.5, PLUM))):
        m.cbox(cx_c, -7.2, 0.48, 1.52, 3.6, 0.50, bc, 0.06)
        m.cbox(cx_c, -7.2, 0.94, 1.32, 1.55, 0.44, bc, 0.05)
        m.box(cx_c, -6.52, 0.94, 1.16, 0.06, 0.34, CLEAR_GLASS)
        for wy in (-8.2, -6.2):
            for sx in (-0.78, 0.78):
                m.disc(cx_c + sx, wy, 0.32, 0.32, 0.14, TIRE, "x", 8)

    # ---- ZONE B: Freestyle Stunt Mega-Ramps, Crush School Buses & Pyro Ring of Fire ----
    # Centerline running West -> East at Y = +4.0
    # Sculpted Earthen/Steel Launch Ramp (x = -5.5 -> -0.5, z = 0..2.85)
    m.surface([
        [(-5.8, 1.4, 0.0), (-5.8, 6.6, 0.0), (-5.8, 6.6, 0.12), (-5.8, 1.4, 0.12)],
        [(-1.2, 1.4, 0.0), (-1.2, 6.6, 0.0), (-1.2, 6.6, 2.75), (-1.2, 1.4, 2.75)],
    ], OCHRE)
    m.box(-2.4, 4.0, 1.65, 3.2, 4.8, 0.14, RED, tilt_y=radians(-31))
    # Two Crushed Transit School Buses side-by-side in the gap (x = 2.0 & 4.6)
    add_crush_bus(m, 2.0, 4.0, 0.0)
    add_crush_bus(m, 4.6, 4.0, 0.0)
    # Landing Dirt Deck (x = 7.4 -> 12.6)
    m.surface([
        [(7.6, 1.4, 0.0), (7.6, 6.6, 0.0), (7.6, 6.6, 2.35), (7.6, 1.4, 2.35)],
        [(12.6, 1.4, 0.0), (12.6, 6.6, 0.0), (12.6, 6.6, 0.10), (12.6, 1.4, 0.10)],
    ], OCHRE)
    for ci in range(8):
        m.box(8.1 + ci * 0.56, 4.0, 2.15 - ci * 0.25, 0.42, 4.4, 0.06, SNOW if ci % 2 == 0 else INK, tilt_y=radians(24))

    # Giant Flaming Ring-of-Fire Pyro Arch straddling the Bus Jump (x = 3.3, y = 4.0, center z = 6.2)
    rx, ry, rz = 3.3, 4.0, 5.8
    ring_pts = [(rx, ry + 3.45 * cos(k * tau / 24), rz + 3.45 * sin(k * tau / 24), 0.18) for k in range(25)]
    m.strand(ring_pts, STEEL, 8)
    for sy in (-3.45, 3.45):
        m.box(rx, ry + sy, rz * 0.5, 0.45, 0.45, rz, INK)
    # Pyro Nozzle Jets flaring inward & upward around upper Ring of Fire!
    for k in range(12):
        a = k * tau / 12
        if sin(a) > -0.25:
            py_j = ry + 3.25 * cos(a)
            pz_j = rz + 3.25 * sin(a)
            m.cone(rx, py_j, pz_j + 0.18, 0.28, 0.04, 0.92, FIRE_GLOW, n=7)
            m.ball(rx, py_j, pz_j + 0.05, 0.18, LAMPGLOW, 6, 4)

    # Secondary Pyramid Tabletop Jump Mound (center-south x = 3.5, y = -9.5)
    m.surface([
        [(0.0, -12.2, 0.0), (7.0, -12.2, 0.0), (7.0, -6.8, 0.0), (0.0, -6.8, 0.0)],
        [(1.8, -11.0, 1.55), (5.2, -11.0, 1.55), (5.2, -8.0, 1.55), (1.8, -8.0, 1.55)],
    ], CLAY)

    # ---- ZONE C: Dual Deep Mud-Bog Racing Lanes (East Side x = 19.6 & 25.4, y = -13..+13) ----
    for lane_x, num in ((19.6, "LANE 1"), (25.4, "LANE 2")):
        # Deep sculpted earthen mud pit floor (`Z = -0.68`) + berm curbs + submerged boulders & logs
        m.box(lane_x, 0.0, -0.78, 4.6, 26.8, 0.28, WATER_DEEP)
        m.box(lane_x, 0.0, -0.58, 4.2, 26.0, 0.14, CLAY)
        for sx in (-2.25, 2.25):
            m.cbox(lane_x + sx, 0.0, 0.16, 0.42, 26.8, 0.42, AMBER, 0.03)
        # Submerged churned mud ruts, logs & rocks clearly visible under translucent WATER_MUD!
        for ly in (-9.5, -4.5, 0.5, 5.5, 10.2):
            m.oval(lane_x - 0.8 + (ly % 1.7), ly, -0.32, 0.85, 0.65, 0.34, STONE, n=7, m=4)
            m.rod((lane_x - 1.5, ly + 1.8, -0.30), (lane_x + 1.4, ly + 2.2, -0.22), 0.18, TEAK, 7)
        for bx_o in (-0.85, 0.85):
            m.box(lane_x + bx_o, 0.0, -0.45, 0.45, 25.0, 0.12, SLATE)

    # Start & Finish Mud-Bog Truss Arches
    for ay, label, col_a in ((-13.8, "MUD BOG START", GOLD), (13.8, "MUD FINISH", FIRE_GLOW)):
        for sx in (16.6, 22.5, 28.4):
            m.box(sx, ay, 2.4, 0.34, 0.34, 4.8, STEEL)
        m.cbox(22.5, ay, 4.5, 12.6, 0.48, 1.05, INK, 0.04)
        p.t.text(label, 22.5, ay - 0.28, 4.5, 0.52, col_a, "-y", fit=10.5)
    # Buoy markers between Mud Bog lanes
    for by in range(-10, 12, 5):
        m.cone(22.5, by, 0.55, 0.32, 0.16, 0.85, ORANGE, n=8)
        m.ball(22.5, by, 1.05, 0.14, SNOW, 6, 4)

    # ---- ZONE D: Outdoor RTI Suspension Flex Ramp & Washdown Bay (South Paddock x = -6.0, y = -18.5) ----
    # 25-degree steel articulation ramp
    m.box(-7.5, -18.8, 0.06, 8.2, 5.2, 0.12, STONE)
    m.surface([
        [(-9.8, -19.2, 0.10), (-9.8, -17.6, 0.10), (-9.8, -17.6, 0.16), (-9.8, -19.2, 0.16)],
        [(-5.4, -19.2, 0.10), (-5.4, -17.6, 0.10), (-5.4, -17.6, 1.85), (-5.4, -19.2, 1.85)],
    ], ORANGE)
    m.box(-5.2, -18.4, 0.92, 0.35, 1.65, 1.80, INK)
    p.t.text("RTI FLEX", -5.0, -18.4, 1.15, 0.26, GOLD, "+x")

    ob = p.done()
    avalon_paint(family(ob), tag="CompZones", emissive_hexes=wk.kit.EMISSIVE + (CYAN_GLOW, FIRE_GLOW))

    # Build Translucent Rippling Mud Sheets over both Mud Bog Racing Lanes
    build_mud_sheet("MudLane_1_Liquid", coll, 19.6, 0.0, 4.1, 25.8, z_top=-0.02, tag="MUD1")
    build_mud_sheet("MudLane_2_Liquid", coll, 25.4, 0.0, 4.1, 25.8, z_top=-0.02, tag="MUD2")
    return ob


def populate_live_arena(coll):
    """Place Monster Trucks, Battle Derby Cars, Custom Parts Rack & Crew into active arena events."""
    # 1. Monster Custom Garage WIP Truck lifted cleanly onto the hydraulic arms inside Left Bay
    wip = build_monster_truck("Arena_Truck_GarageWIP", coll, (-28.0, -24.1, 0.25), yaw=0.0,
                              body_col=RED, stripe_col=GOLD, frame_col=GOLD, rim_col=GOLD, style="classic")
    build_customization_parts_rack(coll, (-13.0, -22.5, 0.0), yaw=radians(180))

    # 2. Stunt Jump Hero: Titan Crusher soaring MID-AIR through the Pyro Ring of Fire over Crush Buses!
    stunt = build_monster_truck("Arena_Truck_TitanStunt", coll, (2.2, 4.0, 4.25), yaw=radians(-90),
                                body_col=RED, stripe_col=CREAM, frame_col=GOLD, rim_col=GOLD, style="classic")
    stunt.rotation_euler.x = radians(-22)  # Nose pitched high in freestyle launch!

    # 3. Destruction Derby Crush-Row Climber: Nitro Bulldozer crushing Sedan #1
    crusher = build_monster_truck("Arena_Truck_Bulldozer", coll, (-8.2, -9.8, 0.65), yaw=0.0,
                                  body_col=AMBER, stripe_col=INK, frame_col=ORANGE, rim_col=ORANGE, style="dozer")
    crusher.rotation_euler.x = radians(-18)

    # 4. Mud Bog Racing Rigs thundering through Lane 1 & Lane 2
    mud1 = build_monster_truck("Arena_Truck_MudShark", coll, (19.6, -4.2, -0.35), yaw=0.0,
                               body_col=TEAL, stripe_col=NAVY, frame_col=SAIL, rim_col=CHROME, style="shark", tread="paddle")
    mud1.rotation_euler.x = radians(-6)
    mud2 = build_monster_truck("Arena_Truck_IronGoliath", coll, (25.4, 2.5, -0.32), yaw=0.0,
                               body_col=IRONGREEN, stripe_col=COPPER, frame_col=COPPER, rim_col=COPPER, style="retro", tread="paddle")

    # 5. Outdoor RTI Flex Test Rig: Neon Raptor flexing one front tire onto the steel RTI ramp!
    flex = build_monster_truck("Arena_Truck_NeonFlex", coll, (-10.8, -18.4, 0.15), yaw=radians(-90),
                               body_col=PLUM, stripe_col=CYAN_GLOW, frame_col=INK, rim_col=CYAN_GLOW, style="stunt", glow_col=CYAN_GLOW)
    flex.rotation_euler.x = radians(-12)
    flex.rotation_euler.y = radians(10)

    # 6. Three Battle Derby Sedans squared off inside the Octagonal Derby Ring
    build_derby_car("Arena_Derby_88", coll, (-21.8, 0.5, 0.0), yaw=radians(-52), body_col=BRICK, trim_col=CREAM, number="88")
    build_derby_car("Arena_Derby_09", coll, (-15.2, 4.2, 0.0), yaw=radians(125), body_col=OCHRE, trim_col=RUST, number="09")
    build_derby_car("Arena_Derby_44", coll, (-17.5, -1.8, 0.0), yaw=radians(18),  body_col=TEAL,  trim_col=GOLD, number="44")


def main():
    coll = fresh("MonsterTruckArena_Stadium_And_Course")
    c_stad = bpy.data.collections.new("Arena_StadiumAndStands")
    c_bldg = bpy.data.collections.new("Arena_Buildings")
    c_zone = bpy.data.collections.new("Arena_CompetitionZones")
    c_live = bpy.data.collections.new("Arena_LiveVehiclesAndEvents")
    for c in (c_stad, c_bldg, c_zone, c_live):
        bpy.context.scene.collection.children.link(c)

    build_stadium_and_stands(c_stad)
    build_custom_garage(c_bldg)
    build_vip_control_tower(c_bldg)
    build_competition_zones(c_zone)
    populate_live_arena(c_live)

    clean_export_glb(HERE / "MonsterTruckArena_Stadium_And_Course.glb")
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "MonsterTruckArena_Stadium_And_Course.blend"), compress=True)
    print(f"Exported {HERE / 'MonsterTruckArena_Stadium_And_Course.blend'} and .glb")

    if "--no-renders" not in sys.argv:
        from avalon1928_kit import stage, shoot
        stage(sun=(48, 0, 145), strength=3.1, sky="a9c8d8", sky_strength=0.80)
        shoot("arena_overview.png", (4.0, -58.0, 44.0), (0.0, 2.0, 2.5), 32, (1600, 860))
        shoot("arena_stunt_and_mud.png", (10.0, -24.0, 11.5), (12.0, 2.5, 2.4), 32, (1600, 860))
        for ob in bpy.data.objects:
            if ob.name.endswith("_Roof"):
                ob.hide_render = True
        shoot("arena_interiors.png", (-21.0, -9.5, 13.5), (-22.5, -23.5, 1.6), 34, (1600, 860))
        shoot("arena_vip_derby.png", (-18.5, 6.5, 14.5), (-23.0, 22.5, 4.2), 34, (1600, 860))


if __name__ == "__main__":
    main()
