"""Avalon-style Maximum-Security Island Prison with full walkable interiors (Blender 5.3).

Outputs:
  IslandPrison_Compound.blend
  IslandPrison_Compound.glb

Collections:
  - Prison_IslandAndPerimeter
  - Prison_Cellblock_Cutaway
  - Prison_Visitation_And_Intake
"""

import math
import random
import sys
from math import cos, pi, radians, sin, tau
from pathlib import Path

import bpy

BLENDER_ROOT = Path(__file__).resolve().parents[1]
if str(BLENDER_ROOT) not in sys.path:
    sys.path.insert(0, str(BLENDER_ROOT))

import avalon_world_kit as wk
from avalon_world_kit import (
    AMBER, BLACK, BRICK, CANVAS, CHROME, CLAY, CLEAR_GLASS, COAL, CREAM,
    GLASS, GLOW, GOLD, ICE, INK, JUMPSUIT, LAMPGLOW, MARIGOLD, NAVY, ORANGE,
    RED, SAFELIGHT, SAIL, SAND, SEAL, SLATE, STEEL, STONE, TEAK, TEAL, TIRE,
    WATER_DEEP, WATER_FOAM, WATER_MID, WATER_SURFACE, Builder, Piece, avalon_paint, build_cornice,
    build_goosenecks, build_ocean_sheet, build_quoins, build_signboard_3d, clean_export_glb, family, fresh,
    furn_bed, furn_desk_and_chair, furn_staircase, furn_table_and_stools,
    wall_pierced,
)

HERE = wk.kit.HERE = Path(__file__).resolve().parent
CYAN_GLOW = "4ef0ff"


def add_guard_tower(p: Piece, cx, cy, z0, height=5.6):
    """Elevated Avalon watchtower with exterior stairs and hollow glass watchbooth."""
    m = p.m
    legs = [(-0.92, -0.92), (0.92, -0.92), (0.92, 0.92), (-0.92, 0.92)]
    ts = 0.75
    for lx, ly in legs:
        m.rod((cx + lx, cy + ly, z0), (cx + lx * ts, cy + ly * ts, z0 + height), 0.09, STEEL, 6)
    for tz in (z0 + 1.8, z0 + 3.6):
        t = (tz - z0) / height
        s = 1 * (1 - t) + ts * t
        for i in range(4):
            a, b = legs[i], legs[(i + 1) % 4]
            m.rod((cx + a[0] * s, cy + a[1] * s, tz), (cx + b[0] * s, cy + b[1] * s, tz), 0.055, INK, 5)
    # Exterior stairs up to booth platform
    furn_staircase(m, (cx - 1.35, cy - 0.9), (cx - 1.35, cy + 0.9), z0, z0 + height, width=0.58, col_step=STEEL, col_rail=INK)
    wz = z0 + height
    m.box(cx, cy, wz + 0.06, 2.4, 2.4, 0.14, STONE)
    # Hollow Watchbooth (clear panoramic windows + rear access opening + interior console)
    wall_pierced(m, (cx - 0.95, cy - 0.95), (cx + 0.95, cy - 0.95), wz + 0.12, 1.55, 0.16, STONE,
                 [{"kind": "window", "s": 0.0, "w": 1.25, "z0": 0.55, "z1": 1.35}], trim_col=INK, mul_col=INK, glass_col=CLEAR_GLASS)
    wall_pierced(m, (cx + 0.95, cy - 0.95), (cx + 0.95, cy + 0.95), wz + 0.12, 1.55, 0.16, STONE,
                 [{"kind": "window", "s": 0.0, "w": 1.25, "z0": 0.55, "z1": 1.35}], trim_col=INK, mul_col=INK, glass_col=CLEAR_GLASS)
    wall_pierced(m, (cx + 0.95, cy + 0.95), (cx - 0.95, cy + 0.95), wz + 0.12, 1.55, 0.16, STONE,
                 [{"kind": "window", "s": 0.0, "w": 1.25, "z0": 0.55, "z1": 1.35}], trim_col=INK, mul_col=INK, glass_col=CLEAR_GLASS)
    wall_pierced(m, (cx - 0.95, cy + 0.95), (cx - 0.95, cy - 0.95), wz + 0.12, 1.55, 0.16, STONE,
                 [{"kind": "door", "s": 0.0, "w": 0.85, "z0": 0.0, "z1": 1.38, "hinge_open": 0.0}], trim_col=INK, mul_col=INK, glass_col=CLEAR_GLASS)
    m.cbox(cx, cy, wz + 1.76, 2.4, 2.4, 0.18, INK, 0.05)
    m.rod((cx, cy, wz + 1.85), (cx, cy, wz + 2.20), 0.08, STEEL, 7)
    m.ball(cx, cy, wz + 2.26, 0.16, LAMPGLOW, 8, 5)


def add_perimeter_wall(m: Builder, p0, p1, z0):
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy)
    ang = math.atan2(dy, dx)
    mx, my = (p0[0] + p1[0]) * 0.5, (p0[1] + p1[1]) * 0.5
    m.box(mx, my, z0 + 1.20, L, 0.44, 2.4, STONE, tilt_z=ang)
    nx, ny = -dy / L, dx / L
    n_p = max(3, int(L / 2.4) + 1)
    tips_a, tips_b = [], []
    for k in range(n_p):
        t = k / (n_p - 1)
        px, py = p0[0] + dx * t, p0[1] + dy * t
        m.box(px, py, z0 + 1.25, 0.34, 0.68, 2.5, COAL, tilt_z=ang)
        m.rod((px, py, z0 + 2.4), (px, py, z0 + 3.2), 0.035, STEEL, 5)
        ta = (px + nx * 0.25, py + ny * 0.25, z0 + 3.45)
        tb = (px - nx * 0.25, py - ny * 0.25, z0 + 3.45)
        m.rod((px, py, z0 + 3.18), ta, 0.025, STEEL, 4)
        m.rod((px, py, z0 + 3.18), tb, 0.025, STEEL, 4)
        tips_a.append(ta); tips_b.append(tb)
    for k in range(len(tips_a) - 1):
        m.rod(tips_a[k], tips_a[k + 1], 0.018, CHROME, 4)
        m.rod(tips_b[k], tips_b[k + 1], 0.018, CHROME, 4)


def build_island_and_perimeter(coll):
    p = Piece("Prison_IslandAndPerimeter", coll); m = p.m
    # Modeled ocean floor & submerged coastal shelf beneath translucent water
    m.box(0.0, 0.0, -1.75, 54.0, 48.0, 0.40, WATER_DEEP)
    m.box(0.0, 0.0, -1.35, 42.0, 36.0, 0.36, SAND)

    rng = random.Random(305)
    rows = []
    for rx, ry, z in ((21.0, 18.0, -1.20), (19.2, 16.2, -0.2), (17.4, 14.4, 0.85), (15.8, 12.8, 1.56)):
        ring = []
        for k in range(18):
            a = k * tau / 18
            j = rng.uniform(0.94, 1.06) if z < 1.5 else 1.0
            ring.append((cos(a) * rx * j, sin(a) * ry * j, z))
        rows.append(ring)
    m.surface([rows[0], rows[1]], STONE)
    m.surface([rows[1], rows[2]], COAL)
    m.surface([rows[2], rows[3]], SLATE)
    m.box(0.0, 0.0, 1.56, 26.5, 21.5, 0.06, SEAL)
    for k in range(14):
        a = k * tau / 14
        m.oval(cos(a) * 18.2, sin(a) * 15.2, 0.35, 1.05, 0.85, 0.62, COAL, n=7, m=4)
        m.oval(cos(a + 0.14) * 19.6, sin(a + 0.14) * 16.5, -0.35, 1.15, 0.90, 0.45, STONE, n=6, m=4)
        m.oval(cos(a + 0.05) * 18.9, sin(a + 0.05) * 15.9, -0.01, 0.85, 0.55, 0.08, WATER_FOAM, n=6, m=3)

    z0 = 1.58
    add_perimeter_wall(m, (-12.5, -10.0), (12.5, -10.0), z0)
    add_perimeter_wall(m, (-12.5,  10.0), (-2.2, 10.0), z0)
    add_perimeter_wall(m, (  2.2,  10.0), (12.5, 10.0), z0)
    add_perimeter_wall(m, (-12.5, -10.0), (-12.5, 10.0), z0)
    add_perimeter_wall(m, ( 12.5, -10.0), ( 12.5, 10.0), z0)

    for tx, ty in ((-12.2, -9.8), (12.2, -9.8), (-12.2, 9.8), (12.2, 9.8)):
        add_guard_tower(p, tx, ty, z0, 5.6)

    # Avalon PierSeven-style Timber Ferry Dock + Prison Ferry Launch ("FERRY-07") w/ hollow walk-in cabin!
    m.box(0.0, 14.5, 0.72, 4.2, 8.2, 0.24, TEAK)
    for py in (11.2, 14.0, 16.8):
        for px in (-1.75, 1.75):
            m.rod((px, py, -0.4), (px, py, 1.35), 0.12, CLAY, 8)
    # Ferry Boat moored at (-5.8, 17.5)
    fx, fy = -5.8, 17.5
    st = [(-3.4, 0.85, 0.05), (-1.6, 1.38, 0.0), (0.8, 1.35, 0.0), (2.6, 0.85, 0.14), (3.6, 0.08, 0.28)]
    for z_lo, z_hi, col in ((-0.45, 0.15, BRICK), (0.15, 0.65, CREAM)):
        m.surface([[(fx + x, fy - w * 0.85, z_lo + rk), (fx + x, fy + w * 0.85, z_lo + rk),
                    (fx + x, fy + w, z_hi + rk), (fx + x, fy - w, z_hi + rk)]
                   for x, w, rk in st], col)
    m.box(fx, fy, 0.64, 5.4, 2.2, 0.08, TEAK)
    # Hollow ferry passenger cabin (open aft doorway + clear side windows + interior bench seats)
    wall_pierced(m, (fx - 2.0, fy - 0.85), (fx + 1.4, fy - 0.85), 0.68, 1.35, 0.12, NAVY,
                 [{"kind": "window", "s": -0.7, "w": 0.9, "z0": 0.45, "z1": 1.15},
                  {"kind": "window", "s":  0.7, "w": 0.9, "z0": 0.45, "z1": 1.15}],
                 trim_col=CREAM, mul_col=INK, glass_col=CLEAR_GLASS)
    wall_pierced(m, (fx + 1.4, fy + 0.85), (fx - 2.0, fy + 0.85), 0.68, 1.35, 0.12, NAVY,
                 [{"kind": "window", "s": -0.7, "w": 0.9, "z0": 0.45, "z1": 1.15},
                  {"kind": "window", "s":  0.7, "w": 0.9, "z0": 0.45, "z1": 1.15}],
                 trim_col=CREAM, mul_col=INK, glass_col=CLEAR_GLASS)
    m.box(fx - 0.3, fy, 2.08, 3.6, 1.9, 0.12, CREAM)
    p.t.text("FERRY-07", fx - 0.3, fy - 1.36, 0.44, 0.24, NAVY, "-y", fit=2.2)

    # Exercise Yard Basketball Court, Hoops, Bleachers & Weight Rack
    m.box(0.0, -5.5, z0 + 0.03, 7.6, 4.6, 0.04, COAL)
    m.box(0.0, -5.5, z0 + 0.055, 7.2, 4.2, 0.02, CREAM)
    m.box(0.0, -5.5, z0 + 0.070, 6.9, 3.9, 0.02, COAL)
    m.box(0.0, -5.5, z0 + 0.082, 0.12, 3.9, 0.02, CREAM)
    for bx_s, dx in ((-3.55, 1.0), (3.55, -1.0)):
        m.rod((bx_s, -5.5, z0), (bx_s, -5.5, z0 + 2.65), 0.07, INK, 6)
        m.box(bx_s + dx * 0.22, -5.5, z0 + 2.68, 0.08, 1.15, 0.80, CREAM)
        ring = [(bx_s + dx * 0.44 + 0.18 * cos(t * tau / 10), -5.5 + 0.18 * sin(t * tau / 10), z0 + 2.45, 0.025) for t in range(11)]
        m.strand(ring, ORANGE, 4)
    for bi in range(3):
        m.box(-2.2 + bi * 0.48, -8.3, z0 + 0.28 + bi * 0.32, 0.42, 3.2, 0.12, STEEL)
    m.box(2.5, -8.4, z0 + 0.35, 1.25, 0.50, 0.35, INK)
    m.rod((2.5, -9.0, z0 + 0.72), (2.5, -7.8, z0 + 0.72), 0.03, CHROME, 6)
    for wy in (-8.88, -7.92):
        m.disc(2.5, wy, z0 + 0.72, 0.18, 0.08, TIRE, "y", 10)

    ob = p.done(); avalon_paint(family(ob), tag="PrisonPerim")
    build_ocean_sheet("Prison_WaterSheet", coll, 54.0, 48.0, z_water=-0.02, nx=32, ny=28, amp=0.030, tag="WS")
    return ob


def build_cellblock(coll):
    """West Wing Cellblock D: Hollow walkable 2-tier building w/ Avalon pilasters, cornice, clear windows, open doors & child *_Roof."""
    p = Piece("Prison_Cellblock_D", coll)
    rp = Piece("Prison_Cellblock_D_Roof", coll)
    m, mr = p.m, rp.m
    z0 = 1.58
    bx0, by0 = -7.2, 2.2
    L, Wd, H = 6.2, 10.6, 5.6
    hl, hw = L * 0.5, Wd * 0.5

    m.box(bx0, by0, z0 + 0.10, L, Wd, 0.20, STONE)
    # 4 Hollow Pierced Walls (East wall has two wide yard entry doors + wide clear glazing overlooking mess & cells!)
    wall_pierced(m, (bx0 - hl, by0 - hw), (bx0 + hl, by0 - hw), z0 + 0.18, H - 0.18, 0.24, STONE,
                 [{"kind": "door", "s": -1.2, "w": 1.25, "z0": 0.0, "z1": 2.25, "hinge_open": 75.0, "door_col": STEEL},
                  {"kind": "window", "s": 1.4, "w": 1.25, "z0": 2.6, "z1": 4.2}],
                 trim_col=INK, mul_col=INK, glass_col=CLEAR_GLASS)
    wall_pierced(m, (bx0 + hl, by0 - hw), (bx0 + hl, by0 + hw), z0 + 0.18, H - 0.18, 0.24, STONE,
                 [{"kind": "door", "s": -2.4, "w": 1.45, "z0": 0.0, "z1": 2.25, "hinge_open": 75.0, "door_col": STEEL},
                  {"kind": "window", "s": 0.0, "w": 2.40, "z0": 0.70, "z1": 4.65},
                  {"kind": "door", "s":  2.8, "w": 1.45, "z0": 0.0, "z1": 2.25, "hinge_open": 75.0, "door_col": STEEL}],
                 trim_col=INK, mul_col=INK, glass_col=CLEAR_GLASS)
    wall_pierced(m, (bx0 + hl, by0 + hw), (bx0 - hl, by0 + hw), z0 + 0.18, H - 0.18, 0.24, STONE,
                 [{"kind": "window", "s": 0.0, "w": 1.60, "z0": 2.8, "z1": 4.4}], trim_col=INK, mul_col=INK, glass_col=CLEAR_GLASS)
    wall_pierced(m, (bx0 - hl, by0 + hw), (bx0 - hl, by0 - hw), z0 + 0.18, H - 0.18, 0.24, STONE,
                 [{"kind": "window", "s": -2.6, "w": 1.35, "z0": 3.2, "z1": 4.4},
                  {"kind": "window", "s":  2.6, "w": 1.35, "z0": 3.2, "z1": 4.4}],
                 trim_col=INK, mul_col=INK, glass_col=CLEAR_GLASS)
    build_quoins(m, bx0, by0, L + 0.04, Wd + 0.04, z0 + 0.18, H - 0.18, SLATE, COAL)

    # Interior Two-Tier Cells + Bunks + Toilets + Sinks + Catwalk + Interior Staircase + Mess Hall!
    for tier in (0, 1):
        cz = z0 + 0.20 + tier * 2.65
        if tier == 1:
            m.box(bx0 - 1.0, by0, cz - 0.08, 3.8, 10.2, 0.16, STONE)
            for py_i in range(11):
                py = by0 - 4.8 + py_i * 0.96
                m.rod((bx0 + 0.85, py, cz), (bx0 + 0.85, py, cz + 0.92), 0.03, STEEL, 5)
            m.rod((bx0 + 0.85, by0 - 4.85, cz + 0.92), (bx0 + 0.85, by0 + 4.85, cz + 0.92), 0.04, STEEL, 6)
        for ci in range(4):
            cy_c = by0 - 3.6 + ci * 2.4
            m.box(bx0 - 1.5, cy_c - 1.2, cz + 1.25, 2.7, 0.14, 2.45, STONE)
            # Barred cell grille leaving center walk-in door gap clear!
            for bi in (-4, -3, -2, 2, 3, 4):
                m.rod((bx0 - 0.20, cy_c + bi * 0.22, cz), (bx0 - 0.20, cy_c + bi * 0.22, cz + 2.45), 0.025, INK, 5)
            m.box(bx0 - 0.20, cy_c, cz + 2.45, 0.12, 2.25, 0.10, INK)
            furn_bed(m, bx0 - 1.65, cy_c - 0.65, cz, STEEL, NAVY)
            m.lathe([(cz, 0.18, 0.18, cy_c + 0.72, bx0 - 2.45), (cz + 0.42, 0.20, 0.20, cy_c + 0.72, bx0 - 2.45)], CREAM, 8)
            m.box(bx0 - 2.55, cy_c + 0.22, cz + 0.78, 0.30, 0.40, 0.14, CHROME)

    furn_staircase(m, (bx0 + 1.6, by0 - 4.2), (bx0 + 1.6, by0 - 0.8), z0 + 0.20, z0 + 2.85, 0.85, STEEL, INK)
    for my_t in (by0 - 0.2, by0 + 2.8):
        furn_table_and_stools(m, bx0 + 1.85, my_t, z0 + 0.20, STEEL, ORANGE, n_stools=4)

    # Separate Roof Piece w/ Avalon Cornice & Exposed Pitched Steel Trusses
    rz = z0 + H
    build_cornice(mr, bx0, by0, rz + 0.10, L, Wd, SLATE, INK)
    for ty_o in (-4.8, -2.4, 0.0, 2.4, 4.8):
        mr.rod((bx0 - hl, by0 + ty_o, rz + 0.20), (bx0, by0 + ty_o, rz + 1.25), 0.08, INK, 5)
        mr.rod((bx0 + hl, by0 + ty_o, rz + 0.20), (bx0, by0 + ty_o, rz + 1.25), 0.08, INK, 5)
    mr.surface([[(bx0 - hl - 0.25, by0 + sy, rz + 0.18), (bx0 + hl + 0.25, by0 + sy, rz + 0.18),
                 (bx0, by0 + sy, rz + 1.28)] for sy in (-hw - 0.25, hw + 0.25)], SLATE)
    build_signboard_3d(p, "CELLBLOCK D", bx0, by0 - hw, z0 + H - 0.15, 4.4, 0.58, NAVY, ORANGE, CREAM, facing="-y", rot_z=0.0)

    ob = p.done(); ro = rp.done(); ro.parent = ob
    avalon_paint(family(ob), tag="Cellblock")
    return ob


def build_visitation_and_intake(coll):
    """East Visitation & Security Control Wing: Hollow walkable interior, booths, Warden CCTV & child *_Roof."""
    p = Piece("Prison_Visitation_And_Intake", coll)
    rp = Piece("Prison_Visitation_And_Intake_Roof", coll)
    m, mr = p.m, rp.m
    z0 = 1.58
    vx0, vy0 = 6.8, 2.2
    L, Wd, H = 6.2, 9.6, 4.2
    hl, hw = L * 0.5, Wd * 0.5

    m.box(vx0, vy0, z0 + 0.10, L, Wd, 0.20, STONE)
    wall_pierced(m, (vx0 - hl, vy0 - hw), (vx0 + hl, vy0 - hw), z0 + 0.18, H - 0.18, 0.24, STONE,
                 [{"kind": "door", "s": 1.1, "w": 1.25, "z0": 0.0, "z1": 2.25, "hinge_open": 75.0, "door_col": STEEL},
                  {"kind": "window", "s": -1.2, "w": 1.35, "z0": 1.2, "z1": 2.8}],
                 trim_col=INK, mul_col=INK, glass_col=CLEAR_GLASS)
    wall_pierced(m, (vx0 + hl, vy0 - hw), (vx0 + hl, vy0 + hw), z0 + 0.18, H - 0.18, 0.24, STONE,
                 [{"kind": "window", "s": -2.2, "w": 1.35, "z0": 1.2, "z1": 2.8},
                  {"kind": "window", "s":  2.2, "w": 1.35, "z0": 1.2, "z1": 2.8}],
                 trim_col=INK, mul_col=INK, glass_col=CLEAR_GLASS)
    wall_pierced(m, (vx0 + hl, vy0 + hw), (vx0 - hl, vy0 + hw), z0 + 0.18, H - 0.18, 0.24, STONE,
                 [{"kind": "door", "s": 0.0, "w": 1.35, "z0": 0.0, "z1": 2.25, "hinge_open": 75.0, "door_col": STEEL}],
                 trim_col=INK, mul_col=INK, glass_col=CLEAR_GLASS)
    wall_pierced(m, (vx0 - hl, vy0 + hw), (vx0 - hl, vy0 - hw), z0 + 0.18, H - 0.18, 0.24, STONE,
                 [{"kind": "door", "s": -2.4, "w": 1.35, "z0": 0.0, "z1": 2.25, "hinge_open": 75.0, "door_col": STEEL},
                  {"kind": "window", "s": 0.0, "w": 2.40, "z0": 0.70, "z1": 3.45},
                  {"kind": "door", "s":  2.4, "w": 1.35, "z0": 0.0, "z1": 2.25, "hinge_open": 75.0, "door_col": STEEL}],
                 trim_col=INK, mul_col=INK, glass_col=CLEAR_GLASS)
    build_quoins(m, vx0, vy0, L + 0.04, Wd + 0.04, z0 + 0.18, H - 0.18, SLATE, COAL)

    # Interior Visitation Booths + Intercoms + Warden Desk w/ CCTV Monitors
    iz = z0 + 0.20
    m.box(vx0, vy0 - 1.5, iz + 0.50, 0.78, 4.8, 1.00, CREAM)
    m.box(vx0, vy0 - 1.5, iz + 1.48, 0.06, 4.7, 0.96, CLEAR_GLASS)
    for cy_v in (-3.0, -1.5, 0.0):
        m.box(vx0, vy0 + cy_v + 0.74, iz + 1.05, 1.4, 0.09, 1.65, STEEL)
        for s_x in (-0.95, 0.95):
            m.rod((vx0 + s_x, vy0 + cy_v, iz), (vx0 + s_x, vy0 + cy_v, iz + 0.56), 0.045, INK, 6)
            m.disc(vx0 + s_x, vy0 + cy_v, iz + 0.58, 0.20, 0.06, JUMPSUIT if s_x < 0 else NAVY, "z", 10)
            m.box(vx0 + (0.08 if s_x > 0 else -0.08), vy0 + cy_v - 0.18, iz + 1.35, 0.07, 0.09, 0.24, INK)
    furn_desk_and_chair(m, vx0 + 0.7, vy0 + 2.8, iz, TEAK, has_monitor=True)
    m.box(vx0 + 2.2, vy0 + 2.8, iz + 0.92, 0.72, 1.75, 1.80, STEEL)

    # Separate Roof Piece
    rz = z0 + H
    build_cornice(mr, vx0, vy0, rz + 0.10, L, Wd, SLATE, INK)
    mr.cbox(vx0, vy0, rz + 0.22, L + 0.2, Wd + 0.2, 0.22, COAL, 0.04)
    mr.box(vx0 + 1.2, vy0 + 2.2, rz + 0.65, 1.4, 1.6, 0.68, STEEL)
    build_signboard_3d(p, "VISITATION", vx0, vy0 - hw, z0 + H - 0.15, 4.4, 0.58, NAVY, GOLD, CREAM, facing="-y")

    ob = p.done(); ro = rp.done(); ro.parent = ob
    avalon_paint(family(ob), tag="Visitation", emissive_hexes=wk.kit.EMISSIVE + (CYAN_GLOW,))
    return ob


def main():
    coll = fresh("IslandPrison_Compound")
    c_perim = bpy.data.collections.new("Prison_IslandAndPerimeter")
    c_cell  = bpy.data.collections.new("Prison_Cellblock_Cutaway")
    c_visit = bpy.data.collections.new("Prison_Visitation_And_Intake")
    for c in (c_perim, c_cell, c_visit):
        bpy.context.scene.collection.children.link(c)

    build_island_and_perimeter(c_perim)
    build_cellblock(c_cell)
    build_visitation_and_intake(c_visit)

    clean_export_glb(HERE / "IslandPrison_Compound.glb")
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "IslandPrison_Compound.blend"), compress=True)
    print(f"Exported {HERE / 'IslandPrison_Compound.blend'} and .glb")


if __name__ == "__main__":
    main()
