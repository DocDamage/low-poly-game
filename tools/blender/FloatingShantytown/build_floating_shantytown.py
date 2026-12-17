"""Avalon-style Floating Shantytown district with full explorable interiors (Blender 5.3).

Outputs:
  FloatingShantytown_District.blend
  FloatingShantytown_District.glb

Collections:
  - Shantytown_WaterAndWalkways
  - Shantytown_ConnectedHouseboats
  - Shantytown_FloatingShops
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
    AMBER, BLACK, BRICK, CANVAS, CHROME, CLAY, CLEAR_GLASS, COAL, COPPER, CREAM,
    GLASS, GLOW, GOLD, ICE, INK, IRONGREEN, JUMPSUIT, LAMPGLOW, LEAF, MARIGOLD,
    MOSS, NAVY, OCHRE, OLIVE, ORANGE, PLUM, RED, RUST, RUST_RED, SAFELIGHT, SAGE, SAIL, SAND,
    SEAL, SLATE, STEEL, STONE, TEAK, TEAL, TIRE, WATER_DEEP, WATER_FOAM, WATER_MID, WATER_SURFACE,
    Builder, Piece, add_avalon_wheel, avalon_paint, build_awning_strip,
    build_cornice, build_goosenecks, build_ocean_sheet, build_quoins, build_signboard_3d,
    clean_export_glb, family, fresh, furn_bar_counter, furn_barrel, furn_bed, furn_desk_and_chair,
    furn_staircase, furn_table_and_stools, report, wall_pierced,
)

HERE = wk.kit.HERE = Path(__file__).resolve().parent


def hull_shell(m: Builder, cx, cy, z_water, length, beam, freeboard, lower_col, upper_col, deck_col, rot_z=0.0, pointed=True):
    """Avalon-grade bi-color lofted boat hull (lower brick/dark, upper cream/teal sheer, planked deck & tire fenders)."""
    cr, sr = cos(rot_z), sin(rot_z)
    def W(lx, ly, z):
        return (cx + lx * cr - ly * sr, cy + lx * sr + ly * cr, z_water + z)

    hl, hb = length * 0.5, beam * 0.5
    if pointed:
        st = [
            (-hl, 0.72, 0.05), (-hl * 0.55, 0.98, 0.0), (0.0, 1.0, 0.0),
            (hl * 0.52, 0.88, 0.06), (hl * 0.82, 0.48, 0.16), (hl, 0.05, 0.28),
        ]
    else:
        st = [
            (-hl, 0.88, 0.08), (-hl * 0.68, 0.99, 0.0), (0.0, 1.0, 0.0),
            (hl * 0.68, 0.99, 0.0), (hl, 0.86, 0.10),
        ]

    for z_lo, z_hi, col in ((-0.52, 0.12, lower_col), (0.12, freeboard, upper_col)):
        rows = []
        for sx, bf, rake in st:
            w = hb * bf
            k = 0.62 if z_lo < 0 else 1.0
            rows.append([
                W(sx, -w * (0.72 if z_lo < 0 else 1.0), z_lo + rake),
                W(sx,  w * (0.72 if z_lo < 0 else 1.0), z_lo + rake),
                W(sx,  w * (0.96 if z_lo < 0 else 1.02), z_hi + rake),
                W(sx, -w * (0.96 if z_lo < 0 else 1.02), z_hi + rake),
            ])
        m.surface(rows, col)

    # Thick teak sheer cap & continuous interior planked deck
    deck_z = freeboard - 0.03
    m.surface([[W(sx, -hb * bf * 1.04, deck_z - 0.04), W(sx, hb * bf * 1.04, deck_z - 0.04),
                W(sx, hb * bf * 1.04, deck_z + 0.04), W(sx, -hb * bf * 1.04, deck_z + 0.04)]
               for sx, bf, rake in st], deck_col)

    # Tire fenders & corner bollards
    for fx in (-hl * 0.45, 0.0, hl * 0.42):
        for s in (-1, 1):
            tx, ty, tz = W(fx, s * (hb + 0.08), freeboard * 0.56)
            ring = [(tx + 0.04 * s, ty + 0.18 * cos(t * tau / 10), tz + 0.18 * sin(t * tau / 10), 0.07) for t in range(11)]
            m.strand(ring, TIRE, 5)
    for bx in (-hl * 0.72, hl * 0.65):
        for s in (-0.75, 0.75):
            px, py, pz = W(bx, s * hb, deck_z + 0.04)
            m.lathe([(pz, 0.08, 0.08, py, px), (pz + 0.28, 0.08, 0.08, py, px), (pz + 0.34, 0.12, 0.12, py, px)], INK, 8)
    return deck_z


def build_hollow_cabin(p: Piece, r_p: Piece, cx, cy, z0, L, Wd, H, wall_col, roof_col, trim_col=CREAM,
                       rot_z=0.0, doors_on=("south",), peak_h=0.95, axis='X', gable=True, title=None):
    """True hollow walkable cabin with CCW pierced walls, multi-pane translucent windows, open door, and separate Roof piece."""
    m = p.m
    mr = r_p.m
    cr, sr = cos(rot_z), sin(rot_z)
    def W(lx, ly, lz=0.0):
        return (cx + lx * cr - ly * sr, cy + lx * sr + ly * cr, z0 + lz)

    hl, hw = L * 0.5, Wd * 0.5
    thick = 0.20

    # Floorboard base
    m.box(cx, cy, z0 + 0.03, L, Wd, 0.06, TEAK, tilt_z=rot_z)

    # 4 CCW walls: South (-Y), East (+X), North (+Y), West (-X)
    sides = [
        ("south", (-hl, -hw), ( hl, -hw), L),
        ("east",  ( hl, -hw), ( hl,  hw), Wd),
        ("north", ( hl,  hw), (-hl,  hw), L),
        ("west",  (-hl,  hw), (-hl, -hw), Wd),
    ]
    for sname, pa, pb, span in sides:
        ops = []
        has_door = sname in doors_on
        if has_door and span >= 3.2:
            ops.append({"kind": "door", "s": -span * 0.20, "w": 1.15, "z0": 0.0, "z1": min(H - 0.32, 2.08), "hinge_open": 75.0, "door_col": CLAY})
            ops.append({"kind": "window", "s": span * 0.22, "w": 1.20, "z0": 0.72, "z1": min(H - 0.34, 1.98)})
        elif has_door:
            ops.append({"kind": "door", "s": 0.0, "w": 1.15, "z0": 0.0, "z1": min(H - 0.32, 2.08), "hinge_open": 75.0, "door_col": CLAY})
        elif span >= 3.4:
            ops.append({"kind": "window", "s": -span * 0.24, "w": 1.10, "z0": 0.72, "z1": min(H - 0.34, 1.98)})
            ops.append({"kind": "window", "s":  span * 0.24, "w": 1.10, "z0": 0.72, "z1": min(H - 0.34, 1.98)})
        elif span >= 2.1:
            ops.append({"kind": "window", "s": 0.0, "w": 1.05, "z0": 0.72, "z1": min(H - 0.34, 1.98)})

        wa = W(pa[0], pa[1])
        wb = W(pb[0], pb[1])
        wall_pierced(m, wa, wb, z0, H, thick, wall_col, ops, trim_col=trim_col, mul_col=TEAK, glass_col=CLEAR_GLASS)

    build_quoins(m, cx, cy, L + 0.04, Wd + 0.04, z0, H, CREAM, TEAK, rot_z=rot_z)

    # Roof piece (separate child so hiding *_Roof shows whole furnished floorplan!)
    rz = z0 + H
    build_cornice(mr, cx, cy, rz + 0.12, L, Wd, CREAM, INK, rot_z=rot_z)
    if gable:
        hl_o, hw_o = hl + 0.32, hw + 0.32
        def R(lx, ly, lz):
            return (cx + lx * cr - ly * sr, cy + lx * sr + ly * cr, rz + 0.22 + lz)
        if axis == 'X':
            mr.surface([[R(sx, -hw_o, 0), R(sx, hw_o, 0), R(sx, 0, peak_h)] for sx in (-hl_o, hl_o)], roof_col)
            # Exposed rafters & ridge beam
            mr.rod(R(-hl_o, 0, peak_h), R(hl_o, 0, peak_h), 0.07, TEAK, 6)
        else:
            mr.surface([[R(-hl_o, sy, 0), R(hl_o, sy, 0), R(0, sy, peak_h)] for sy in (-hw_o, hw_o)], roof_col)
            mr.rod(R(0, -hw_o, peak_h), R(0, hw_o, peak_h), 0.07, TEAK, 6)

    if title:
        build_signboard_3d(p, title, cx, cy, z0 + H - 0.15, min(L - 0.4, 4.4), 0.58, NAVY, AMBER, GOLD, facing="-y", rot_z=rot_z)


def furnish_shantytown_interior(m: Builder, cx, cy, z0, L, Wd, kind="house", rot_z=0.0):
    """Populate hollow interior rooms with walkable furniture and warm lamps."""
    cr, sr = cos(rot_z), sin(rot_z)
    def W(lx, ly):
        return (cx + lx * cr - ly * sr, cy + lx * sr + ly * cr)

    if kind == "house":
        bx, by = W(-L * 0.26, Wd * 0.18)
        furn_bed(m, bx, by, z0, INK, NAVY, rot_z=rot_z)
        tx, ty = W(L * 0.20, -Wd * 0.12)
        furn_table_and_stools(m, tx, ty, z0, TEAK, RED, n_stools=3)
        kx, ky = W(L * 0.26, Wd * 0.28)
        m.box(kx, ky, z0 + 0.48, 1.0, 0.48, 0.90, CLAY, tilt_z=rot_z)
        m.box(kx, ky, z0 + 0.96, 1.08, 0.52, 0.07, CREAM, tilt_z=rot_z)
        m.lathe([(z0 + 1.0, 0.14, 0.14, ky, kx), (z0 + 1.18, 0.18, 0.18, ky, kx)], COPPER, 8)
    elif kind == "noodle":
        fx, fy = W(0.0, -Wd * 0.18)
        furn_bar_counter(m, fx, fy, z0, length=min(L - 0.9, 3.0), col_body=TEAK, col_top=CREAM, rot_z=rot_z)
        kx, ky = W(0.0, Wd * 0.24)
        m.box(kx, ky, z0 + 0.46, 2.2, 0.55, 0.88, INK, tilt_z=rot_z)
        for ox in (-0.55, 0.15):
            px, py = W(ox, Wd * 0.24)
            m.lathe([(z0 + 0.92, 0.18, 0.18, py, px), (z0 + 1.14, 0.22, 0.22, py, px)], COPPER, 10)
    elif kind == "workshop":
        dx, dy = W(-L * 0.24, Wd * 0.22)
        furn_desk_and_chair(m, dx, dy, z0, TEAK, has_monitor=False, rot_z=rot_z)
        bx, by = W(L * 0.24, Wd * 0.20)
        furn_barrel(m, bx, by, z0, 0.25, 0.72, BRICK)
        tx, ty = W(0.2, -Wd * 0.18)
        furn_table_and_stools(m, tx, ty, z0, STEEL, MARIGOLD, n_stools=2)
    elif kind == "apothecary":
        cx_d, cy_d = W(0.0, Wd * 0.24)
        m.box(cx_d, cy_d, z0 + 0.95, min(L - 0.8, 2.8), 0.36, 1.80, TEAK, tilt_z=rot_z)
        for k in range(5):
            bx, by = W(-0.9 + k * 0.45, Wd * 0.22)
            col = (RED, GOLD, TEAL, CREAM, GLOW)[k % 5]
            m.lathe([(z0 + 1.15, 0.08, 0.08, by, bx), (z0 + 1.38, 0.10, 0.10, by, bx), (z0 + 1.48, 0.04, 0.04, by, bx)], col, 8)
        tx, ty = W(0.0, -Wd * 0.15)
        furn_table_and_stools(m, tx, ty, z0, TEAK, TEAL, n_stools=2)


# ---------------------------------------------------------------------------
# Build Scenes
# ---------------------------------------------------------------------------

def build_water_and_walkways(coll):
    p = Piece("Shantytown_WaterAndWalkways", coll)
    m = p.m
    # Modeled ocean floor & organic oval sandy lagoon shoal visible through translucent water
    m.box(0.0, 0.0, -1.45, 52.0, 42.0, 0.40, WATER_DEEP)
    shoal_lo = [(cos(k * tau / 24) * 18.5, sin(k * tau / 24) * 14.5, -1.25) for k in range(24)]
    shoal_hi = [(cos(k * tau / 24) * (14.2 + 0.9 * sin(k * 1.3)), sin(k * tau / 24) * (11.2 + 0.8 * cos(k * 1.1)), -0.88) for k in range(24)]
    m.surface([shoal_lo, shoal_hi], SAND)
    for rx, ry, rs in ((-10.5, -6.5, 1.4), (7.5, -7.2, 1.2), (-12.0, 7.8, 1.3), (10.5, 6.8, 1.5), (0.5, -9.8, 1.1)):
        m.oval(rx, ry, -0.78, rs, rs * 0.85, 0.42, STONE, n=7, m=4)
        for kx, ky in ((-0.4, 0.3), (0.3, -0.2)):
            m.rod((rx + kx, ry + ky, -0.70), (rx + kx * 1.4, ry + ky * 1.2, -0.18), 0.07, MOSS, 5)

    # Avalon PierSeven-style Planked Pontoon Walkways + drum floats + railing gates
    walks = [
        ((-11.0, -1.6), (10.0, -1.6), 2.2),
        (( -7.0, -0.4), (-7.0,  5.6), 1.8),
        ((  2.8, -0.4), ( 2.8,  5.8), 1.8),
        (( -2.2, -2.8), (-2.2, -8.2), 1.8),
    ]
    for (ax, ay), (bx, by), width in walks:
        dx, dy = bx - ax, by - ay
        L = math.hypot(dx, dy)
        ang = math.atan2(dy, dx)
        mx, my = (ax + bx) * 0.5, (ay + by) * 0.5
        nx, ny = -dy / L, dx / L
        # Longitudinal stringers + blue/orange barrel drums underneath
        for s in (-width * 0.38, width * 0.38):
            m.box(mx + nx * s, my + ny * s, 0.18, L, 0.14, 0.14, CLAY, tilt_z=ang)
        n_drums = max(2, int(L / 2.2))
        for k in range(n_drums):
            t = (k + 0.5) / n_drums
            px, py = ax + dx * t, ay + dy * t
            col = TEAL if k % 2 == 0 else ORANGE
            for s in (-width * 0.36, width * 0.36):
                m.lathe([(0.02, 0.22, 0.22, py + ny * s, px + nx * s), (0.20, 0.22, 0.22, py + ny * s, px + nx * s)], col, 10)
        # Spaced Avalon TEAK deck planks
        n_planks = int(L / 0.32)
        for k in range(n_planks):
            t = (k + 0.5) / n_planks
            px, py = ax + dx * t, ay + dy * t
            m.box(px, py, 0.28, 0.24, width, 0.06, TEAK if k % 2 == 0 else SAND, tilt_z=ang)
        # Pilings & globe dock lamps at ends
        for t in (0.04, 0.96):
            px = ax + dx * t + nx * (width * 0.48)
            py = ay + dy * t + ny * (width * 0.48)
            m.rod((px, py, -1.15), (px, py, 1.05), 0.10, TEAK, 8)
            m.rod((px, py, 1.05), (px, py, 2.55), 0.04, INK, 6)
            m.ball(px, py, 2.66, 0.14, LAMPGLOW, 8, 5)

    # Central Pier Arch Gate ("FLOATING PLAZA") styled after A28_PierSeven
    for s in (-1.05, 1.05):
        m.box(s, -8.0, 1.65, 0.22, 0.22, 3.0, NAVY)
        m.ball(s, -8.0, 3.22, 0.16, LAMPGLOW, 8, 5)
    m.box(0.0, -8.0, 2.85, 2.55, 0.18, 0.62, NAVY)
    p.t.text("CANAL PLAZA", 0.0, -8.12, 2.85, 0.32, CREAM, "-y", fit=2.1)

    # Arched pedestrian bridge linking NW boardwalk to West Houseboat
    for i in range(11):
        t = (i + 0.5) / 11
        bx = -11.2 + t * 3.5
        bz = 0.32 + 0.48 * 4 * t * (1 - t)
        m.box(bx, 4.5, bz, 0.26, 1.35, 0.06, TEAK)
    for sy in (3.85, 5.15):
        pts = [(-11.2 + (i / 6) * 3.5, sy, 1.15 + 0.36 * 4 * (i / 6) * (1 - i / 6), 0.03) for i in range(7)]
        m.strand(pts, CANVAS, 5)
        for ex in (-11.2, -7.7):
            m.rod((ex, sy, 0.28), (ex, sy, 1.25), 0.06, INK, 6)

    ob = p.done()
    avalon_paint(family(ob), tag="WT")
    build_ocean_sheet("Shantytown_WaterSheet", coll, 52.0, 42.0, z_water=-0.02, nx=32, ny=26, amp=0.026, tag="WS")
    return ob


def build_houseboats(coll):
    made = []

    # 1. Two-Story Tug-Houseboat "THE RUSTY PELIKAN" (-14.5, 4.6)
    p1 = Piece("Houseboat_RustyPelikan", coll)
    r1 = Piece("Houseboat_RustyPelikan_Roof", coll)
    bx, by, br = -14.5, 4.6, 0.08
    dz = hull_shell(p1.m, bx, by, 0.0, 8.6, 3.9, 0.56, BRICK, TEAL, TEAK, rot_z=br, pointed=True)
    # Level 1 hollow cabin (open doorway + windows) & interior bed + stove + stairs!
    build_hollow_cabin(p1, r1, bx - 0.5, by, dz + 0.02, 4.8, 2.9, 2.35, CREAM, BRICK, TEAK, rot_z=br, doors_on=("south", "east"), gable=False, title="PELIKAN")
    furnish_shantytown_interior(p1.m, bx - 0.5, by, dz + 0.05, 4.6, 2.7, "house", rot_z=br)
    furn_staircase(p1.m, (bx + 1.1, by - 0.8), (bx + 0.2, by - 0.8), dz + 0.05, dz + 2.40, 0.72, TEAK, INK)
    # Level 2 upper sunroom + separate gable roof + smokestack
    p1_up = Piece("Houseboat_RustyPelikan_Upper", coll)
    build_hollow_cabin(p1_up, r1, bx - 0.8, by, dz + 2.38, 2.8, 2.2, 1.85, SAGE, TEAL, CREAM, rot_z=br, doors_on=("east",), peak_h=0.62, gable=True)
    furn_table_and_stools(p1_up.m, bx - 0.8, by, dz + 2.42, TEAK, MARIGOLD, n_stools=2)
    r1.m.lathe([(dz + 4.3, 0.14, 0.14, by + 0.5, bx - 1.5), (dz + 5.2, 0.12, 0.12, by + 0.5, bx - 1.5)], INK, 10)
    b1 = p1.done(); u1 = p1_up.done(); ro1 = r1.done()
    u1.parent = b1; ro1.parent = b1
    made.append(b1)

    # 2. Catamaran Greenhouse "DRIFTWOOD GARDEN" (-7.0, 9.0)
    p2 = Piece("Houseboat_DriftwoodGarden", coll)
    r2 = Piece("Houseboat_DriftwoodGarden_Roof", coll)
    bx, by, br = -7.0, 9.0, -0.14
    for sy in (-1.35, 1.35):
        hull_shell(p2.m, bx + (-sy * sin(br)), by + (sy * cos(br)), 0.0, 7.6, 1.25, 0.50, CLAY, OCHRE, TEAK, rot_z=br, pointed=True)
    p2.m.box(bx, by, 0.50, 6.2, 3.8, 0.10, TEAK, tilt_z=br)
    build_hollow_cabin(p2, r2, bx - 0.3, by, 0.54, 4.4, 2.8, 2.30, CANVAS, IRONGREEN, TEAK, rot_z=br, doors_on=("south",), peak_h=1.05, gable=True, title="GARDEN BARGE")
    furnish_shantytown_interior(p2.m, bx - 0.3, by, 0.57, 4.2, 2.6, "house", rot_z=br)
    # Garden planter crates & wind turbine mast
    for ox in (2.1, 2.8):
        p2.m.box(bx + ox, by - 0.9, 0.72, 0.65, 0.55, 0.32, TEAK, tilt_z=br)
        p2.m.ball(bx + ox, by - 0.9, 0.98, 0.24, LEAF, 8, 5)
    p2.m.rod((bx - 3.0, by - 1.2, 0.54), (bx - 3.0, by - 1.2, 4.1), 0.06, STEEL, 8)
    for k in range(3):
        a = k * tau / 3 + 0.3
        p2.m.rod((bx - 3.0, by - 1.2, 4.05), (bx - 3.0, by - 1.2 + 0.85 * cos(a), 4.05 + 0.85 * sin(a)), 0.05, CREAM, 5)
    b2 = p2.done(); ro2 = r2.done(); ro2.parent = b2
    made.append(b2)

    # 3. Salvage Workshop Barge (Customs-style Gable Boathouse) (10.5, 4.2)
    p3 = Piece("Houseboat_SalvageBoathouse", coll)
    r3 = Piece("Houseboat_SalvageBoathouse_Roof", coll)
    bx, by, br = 10.5, 4.2, -1.50
    dz = hull_shell(p3.m, bx, by, 0.0, 8.6, 4.1, 0.55, NAVY, STONE, TEAK, rot_z=br, pointed=False)
    build_hollow_cabin(p3, r3, bx, by, dz + 0.02, 4.8, 3.1, 2.50, SLATE, BRICK, CREAM, rot_z=br, doors_on=("south", "east"), peak_h=0.95, gable=True)
    furnish_shantytown_interior(p3.m, bx, by, dz + 0.05, 4.6, 2.9, "workshop", rot_z=br)
    # Bow hoist crane
    p3.m.rod((bx - 1.2, by - 3.2, dz), (bx, by - 4.4, dz + 3.2), 0.09, AMBER, 6)
    p3.m.rod((bx + 1.2, by - 3.2, dz), (bx, by - 4.4, dz + 3.2), 0.09, AMBER, 6)
    p3.m.rod((bx, by - 4.4, dz + 3.2), (bx, by - 4.4, dz + 1.7), 0.025, INK, 5)
    p3.m.box(bx, by - 4.4, dz + 1.45, 0.72, 0.65, 0.55, TEAK)
    b3 = p3.done(); ro3 = r3.done(); ro3.parent = b3
    made.append(b3)

    # 4. Lantern Tea Pavilion Barge (-11.2, -8.0) (UnionStation/Bandstand-inspired hipped pavilion!)
    p4 = Piece("Houseboat_LanternTeaBarge", coll)
    r4 = Piece("Houseboat_LanternTeaBarge_Roof", coll)
    bx, by, br = -11.2, -8.0, 0.35
    dz = hull_shell(p4.m, bx, by, 0.0, 8.2, 4.0, 0.54, TEAK, BRICK, CREAM, rot_z=br, pointed=True)
    build_hollow_cabin(p4, r4, bx - 0.2, by, dz + 0.02, 4.6, 2.8, 2.40, RED, INK, CREAM, rot_z=br, doors_on=("south", "north"), peak_h=0.85, gable=True, title="TEA HOUSE")
    furnish_shantytown_interior(p4.m, bx - 0.2, by, dz + 0.05, 4.4, 2.6, "noodle", rot_z=br)
    for lx in (-2.0, 2.0):
        for ly in (-1.45, 1.45):
            r4.m.ball(bx - 0.2 + lx, by + ly, dz + 2.15, 0.14, LAMPGLOW, 8, 5)
    b4 = p4.done(); ro4 = r4.done(); ro4.parent = b4
    made.append(b4)

    # 5. Beacon Lighthouse Barge (10.6, -6.4)
    p5 = Piece("Houseboat_BeaconLighthouse", coll)
    r5 = Piece("Houseboat_BeaconLighthouse_Roof", coll)
    bx, by, br = 10.6, -6.4, -2.6
    dz = hull_shell(p5.m, bx, by, 0.0, 7.6, 3.8, 0.54, BRICK, CREAM, TEAK, rot_z=br, pointed=False)
    build_hollow_cabin(p5, r5, bx - 0.4, by, dz + 0.02, 3.8, 2.6, 2.25, NAVY, SLATE, CREAM, rot_z=br, doors_on=("south",), peak_h=0.65, gable=True)
    furnish_shantytown_interior(p5.m, bx - 0.4, by, dz + 0.05, 3.6, 2.4, "house", rot_z=br)
    # Tapered lathe lighthouse tower atop stern
    r5.m.lathe([(dz + 2.5, 0.72, 0.72, by, bx + 1.2), (dz + 4.8, 0.50, 0.50, by, bx + 1.2)], CREAM, 12)
    r5.m.band(dz + 3.5, 0.64, 0.64, 0.28, RED, by, bx + 1.2, 12)
    r5.m.lathe([(dz + 4.8, 0.58, 0.58, by, bx + 1.2), (dz + 4.92, 0.58, 0.58, by, bx + 1.2)], INK, 12)
    r5.m.ball(bx + 1.2, by, dz + 5.22, 0.28, LAMPGLOW, 10, 6)
    r5.m.cone(bx + 1.2, by, dz + 5.45, 0.56, 0.04, 0.55, RED, n=12)
    b5 = p5.done(); ro5 = r5.done(); ro5.parent = b5
    made.append(b5)

    for ob in made:
        avalon_paint(family(ob), tag=ob.name)
    return made


def build_floating_shops(coll):
    made = []

    # Shop 1: "WOK & TIDE" Noodle Kitchen Barge (-4.2, -9.2) (modeled on A28_PierKitchen)
    p1 = Piece("Shop_WokAndTide_Noodles", coll)
    r1 = Piece("Shop_WokAndTide_Noodles_Roof", coll)
    bx, by = -4.2, -9.2
    dz = hull_shell(p1.m, bx, by, 0.0, 6.8, 3.5, 0.52, BRICK, CREAM, TEAK, pointed=False)
    build_hollow_cabin(p1, r1, bx - 0.2, by, dz + 0.02, 4.4, 2.5, 2.35, CANVAS, BRICK, CREAM, doors_on=("south", "east"), peak_h=0.80, gable=True, title="WOK & TIDE")
    furnish_shantytown_interior(p1.m, bx - 0.2, by, dz + 0.05, 4.2, 2.3, "noodle")
    build_awning_strip(p1.m, bx - 0.2, by - 1.26, dz + 2.15, 3.2, 0.0, out=1.05, drop=0.34, c1=RED, c2=CREAM)
    build_goosenecks(p1.m, (-1.2, 1.2), bx - 0.2, by - 1.32, dz + 2.65, dir_y=-1.0)
    b1 = p1.done(); ro1 = r1.done(); ro1.parent = b1
    made.append(b1)

    # Shop 2: "FLOTSAM MARINE MART" (4.4, -7.8)
    p2 = Piece("Shop_Flotsam_MarineMart", coll)
    r2 = Piece("Shop_Flotsam_MarineMart_Roof", coll)
    bx, by, br = 4.4, -7.8, -0.15
    dz = hull_shell(p2.m, bx, by, 0.0, 7.2, 3.6, 0.52, NAVY, OCHRE, TEAK, rot_z=br, pointed=False)
    build_hollow_cabin(p2, r2, bx - 0.2, by, dz + 0.02, 4.6, 2.6, 2.35, TEAL, SLATE, CREAM, rot_z=br, doors_on=("south",), peak_h=0.82, gable=True, title="MARINE MART")
    furnish_shantytown_interior(p2.m, bx - 0.2, by, dz + 0.05, 4.4, 2.4, "workshop", rot_z=br)
    build_awning_strip(p2.m, bx - 0.2, by - 1.32, dz + 2.15, 3.4, 0.0, out=1.0, drop=0.32, c1=IRONGREEN, c2=CREAM, rot_z=br)
    furn_barrel(p2.m, bx + 2.3, by - 0.8, dz, 0.24, 0.68, CLAY)
    b2 = p2.done(); ro2 = r2.done(); ro2.parent = b2
    made.append(b2)

    # Shop 3: "SALTY DOG BAIT & FISH" (2.5, 9.2)
    p3 = Piece("Shop_SaltyDog_Fishmonger", coll)
    r3 = Piece("Shop_SaltyDog_Fishmonger_Roof", coll)
    bx, by, br = 2.5, 9.2, 0.16
    dz = hull_shell(p3.m, bx, by, 0.0, 7.0, 3.4, 0.50, NAVY, CREAM, TEAK, rot_z=br, pointed=True)
    build_hollow_cabin(p3, r3, bx - 0.5, by, dz + 0.02, 3.8, 2.4, 2.25, SAND, NAVY, CREAM, rot_z=br, doors_on=("south",), peak_h=0.72, gable=True, title="SALTY DOG")
    furnish_shantytown_interior(p3.m, bx - 0.5, by, dz + 0.05, 3.6, 2.2, "noodle", rot_z=br)
    b3 = p3.done(); ro3 = r3.done(); ro3.parent = b3
    made.append(b3)

    # Shop 4: "TIDEPOOL TONICS & RADIO" (-1.6, 9.5)
    p4 = Piece("Shop_Tidepool_Apothecary", coll)
    r4 = Piece("Shop_Tidepool_Apothecary_Roof", coll)
    bx, by, br = -1.6, 9.5, 0.08
    dz = hull_shell(p4.m, bx, by, 0.0, 6.8, 3.4, 0.50, IRONGREEN, CREAM, TEAK, rot_z=br, pointed=True)
    build_hollow_cabin(p4, r4, bx - 0.3, by, dz + 0.02, 4.0, 2.5, 2.30, PLUM, IRONGREEN, CREAM, rot_z=br, doors_on=("south",), peak_h=0.75, gable=True, title="TONICS & RADIO")
    furnish_shantytown_interior(p4.m, bx - 0.3, by, dz + 0.05, 3.8, 2.3, "apothecary", rot_z=br)
    r4.m.rod((bx - 0.8, by, dz + 3.0), (bx - 0.8, by, dz + 4.8), 0.04, STEEL, 6)
    r4.m.cone(bx - 0.8, by, dz + 3.9, 0.08, 0.42, 0.28, CREAM, tilt_y=0.5, n=10)
    b4 = p4.done(); ro4 = r4.done(); ro4.parent = b4
    made.append(b4)

    for ob in made:
        avalon_paint(family(ob), tag=ob.name)
    return made


def main():
    coll = fresh("FloatingShantytown_District")
    c_water = bpy.data.collections.new("Shantytown_WaterAndWalkways")
    c_boats = bpy.data.collections.new("Shantytown_ConnectedHouseboats")
    c_shops = bpy.data.collections.new("Shantytown_FloatingShops")
    for c in (c_water, c_boats, c_shops):
        bpy.context.scene.collection.children.link(c)

    build_water_and_walkways(c_water)
    build_houseboats(c_boats)
    build_floating_shops(c_shops)

    clean_export_glb(HERE / "FloatingShantytown_District.glb")
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "FloatingShantytown_District.blend"), compress=True)
    print(f"Exported {HERE / 'FloatingShantytown_District.blend'} and .glb")


if __name__ == "__main__":
    main()
