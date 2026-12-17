"""Avalon-style Horizon Observatory: Working Telescopes, Research Stations, Mountain Cable Cars & Mysterious Space Signals (Blender 5.3).

Matched to WorldBuilder's SnowMountain & ScienceMuseum landmarks: craggy stepped alpine slopes with
snow drifts, timber snow fences, solar panel farm, geodesic dome & Great Equatorial Refractor,
orrery model, packed waveform & spectroscopy labs, lattice cable cars w/ riders & space signal anomaly.

Exports:
  HorizonObservatory_Summit_Station.blend
  HorizonObservatory_Summit_Station.glb
Renders:
  observatory_overview.png
  observatory_cablecar_and_telescopes.png
  observatory_interiors_cutaway.png
  observatory_lab_eyelevel.png
"""

import math
import sys
from math import atan2, cos, pi, radians, sin, tau
from pathlib import Path

import bpy

HERE_DIR = Path(__file__).resolve().parent
BLENDER_ROOT = HERE_DIR.parent
for d in (BLENDER_ROOT, HERE_DIR):
    if str(d) not in sys.path:
        sys.path.insert(0, str(d))

import avalon_world_kit as wk
from avalon_world_kit import (
    AMBER, BEACH, BLACK, BRICK, CANVAS, CHROME, CLAY, CLEAR_GLASS, COAL, COAT,
    COPPER, CREAM, FIRE_GLOW, GLASS, GLOW, GOLD, HAIR, HEDGE, INK, IRIS,
    IRONGREEN, JUMPSUIT, LAMPGLOW, LAWN, LEAF, MARIGOLD, MOSS, NAVY, OCHRE,
    OLIVE, ORANGE, PALE, PANTS, PLUM, RED, ROOFGREEN, RUST, RUST_RED,
    SAFELIGHT, SAGE, SAIL, SAND, SEAL, SKIN, SLATE, SNOW, STEEL, STONE, STRAW,
    TEAK, TEAL, TIRE, TRIM, WATER_DEEP, WATER_SURFACE, Builder, Piece,
    add_avalon_lamp, add_bunting_strand, add_flower_box, add_gable_roof,
    add_pine_tree, add_slatted_counter, add_wainscot_and_tile_floor,
    avalon_paint, build_cornice, build_ocean_sheet, build_quoins,
    build_signboard_3d, clean_export_glb, family, fresh, furn_desk_and_chair,
    wall_pierced,
)
from avalon_interior_kit import (
    add_bordered_rug, add_packed_bookcase, add_pendant_saucer_lamp,
    add_potted_plant, add_sofa_with_pillows, add_wall_painting,
    place_cast_crowd_figures,
)
from build_observatory_cast import CYAN_GLOW

HERE = wk.kit.HERE = HERE_DIR
PLASMA_PURPLE = "b84dff"


def cable_z(y):
    """Linear haul-cable elevation between Valley (-22.5 -> z=4.2) and Summit (+14.5 -> z=16.2)."""
    return 4.2 + (y + 22.5) * (12.0 / 37.0)


def build_mountain_and_tarn(coll):
    """Craggy layered alpine ridge w/ jagged rock buttresses, snow fences, solar array, weather mast & glacier tarn."""
    p = Piece("Obs_Mountain_Terrain", coll)
    m = p.m

    # Valley LAWN Meadow + Gravel Plaza + Pine Woods
    m.box(2.0, -4.0, -1.2, 86.0, 82.0, 2.4, LAWN)
    m.box(2.0, -24.5, -0.05, 58.0, 16.0, 0.22, PALE)

    # Tier 1 -> Mid-Slope Plateau (`Z = 0 -> 5.2`) w/ craggy projecting rock buttresses!
    m.surface([
        [(-32.0, -19.5, 0.0), (36.0, -19.5, 0.0), (36.0, 24.0, 0.0), (-32.0, 24.0, 0.0)],
        [(-27.0, -14.0, 5.2), (31.0, -14.0, 5.2), (31.0, 23.0, 5.2), (-27.0, 23.0, 5.2)],
    ], STONE, closed=True)
    m.box(2.0, -5.0, 5.16, 56.0, 17.5, 0.18, SNOW)
    m.box(10.0, -5.5, 5.24, 18.0, 11.5, 0.08, PALE)

    # Tier 2 -> Summit Observatory Mesa (`Z = 5.2 -> 12.0`)
    m.surface([
        [(-27.0, -0.5, 5.2), (31.0, -0.5, 5.2), (31.0, 25.0, 5.2), (-27.0, 25.0, 5.2)],
        [(-24.0,  3.2, 12.0), (28.0, 3.2, 12.0), (28.0, 24.0, 12.0), (-24.0, 24.0, 12.0)],
    ], SLATE, closed=True)
    m.box(2.0, 13.5, 11.96, 51.0, 20.5, 0.18, SNOW)
    m.box(4.5, 11.5, 12.04, 42.0, 14.0, 0.08, PALE)

    # Clustered Multi-Facet Craggy Ridge Outcrops & Jagged Rock Talus along cliffs & North Backdrop (`y=27..30`)
    for rx, ry, rz, rw, rd, rh, rcol in (
        (-21.0, -14.5, 2.2, 5.8, 3.2, 4.4, STONE), (-7.0, -14.2, 2.4, 4.8, 3.0, 4.8, SLATE),
        (17.5, -14.5, 2.3, 6.4, 3.4, 4.5, STONE), (25.0, -14.0, 2.1, 4.6, 2.8, 4.2, SLATE),
        (-20.0,  1.5, 8.2, 5.2, 3.0, 6.4, SLATE), ( 7.5,  1.6, 8.4, 4.8, 2.8, 6.2, STONE),
        (22.5,   1.8, 8.5, 6.2, 3.2, 6.6, SLATE),
    ):
        m.cbox(rx, ry, rz, rw, rd, rh, rcol, 0.35)
        m.cbox(rx + 1.2, ry - 0.6, rz - 1.2, rw * 0.55, rd * 0.65, rh * 0.6, STONE, 0.25)

    # Irregular Layered Alpine Ridges Rising North of Summit (`y=26.5..30.5`, clear behind all domes!)
    for px, py, w_p, h_p, col_r in (
        (-22.0, 27.5, 7.8, 8.5, SLATE), (-14.5, 28.5, 6.5, 10.2, STONE), (-5.5, 29.0, 9.2, 12.6, SLATE),
        ( 4.0,  28.2, 7.2, 9.4, STONE), (13.5, 29.0, 8.6, 11.4, SLATE), (24.0, 27.5, 7.5, 9.0, STONE),
    ):
        m.cone(px, py, 11.8, w_p, 1.1, h_p, col_r, n=6)
        m.cone(px, py, 11.8 + h_p * 0.52, w_p * 0.52, 0.45, h_p * 0.50, SNOW, n=6)

    # Timber Alpine Safety Snow Fences along Mid-Slope & Summit Cliff Rims
    for fx_row, fy_row, fz_row, count_f in ((-1.5, -13.6, 5.25, 14), (-1.5, 3.5, 12.05, 16)):
        for k in range(count_f):
            fx = fx_row - count_f + k * 2.2
            if abs(fx - 2.0) < 2.4 or abs(fx + 14.0) < 3.5:
                continue
            m.box(fx, fy_row, fz_row + 0.45, 0.14, 0.14, 0.90, TEAK)
            m.box(fx + 1.1, fy_row, fz_row + 0.65, 2.2, 0.08, 0.14, TEAK)

    # Mid-Plateau Solar Panel Array (`x=-4.5, y=-6.0, Z=5.2`) + Auxiliary Geodesic Astrograph (`x=-5.5, y=-1.5`)
    for spx in (-6.5, -3.5, -0.5):
        for spy in (-8.5, -5.8):
            m.rod((spx, spy, 5.2), (spx, spy, 6.0), 0.07, STEEL, 6)
            m.box(spx, spy, 6.1, 2.2, 1.4, 0.10, NAVY, tilt_x=radians(28))
            m.box(spx, spy, 6.16, 2.0, 1.2, 0.03, CLEAR_GLASS, tilt_x=radians(28))
    # Secondary Mini Geodesic Dome + Weather Station Anemometer Mast (Mid-Slope East x=22.0, y=-5.5)
    m.lathe([(5.2, 2.4, 2.4, -5.5, 22.0), (6.6, 2.3, 2.3, -5.5, 22.0)], PALE, 10)
    m.cone(22.0, -5.5, 6.6, 2.4, 0.5, 1.8, ROOFGREEN, n=10)
    m.rod((25.8, -4.5, 5.2), (25.8, -4.5, 10.2), 0.08, CHROME, 6)
    m.ball(25.8, -4.5, 10.3, 0.18, LAMPGLOW, 6, 4)

    for ptx, pty, ptz, sc in (
        (-25.0, -24.0, 0.0, 1.35), (-22.0, -18.5, 0.0, 1.15), (25.0, -22.0, 0.0, 1.40),
        (28.0, -17.0, 0.0, 1.25), (3.0, -27.5, 0.0, 1.15), (-6.5, -26.5, 0.0, 1.20),
        (-23.5, -9.5, 5.2, 1.10), (22.5, -10.5, 5.2, 1.15), (25.5, -2.0, 5.2, 1.0),
        (-21.5,  6.5, 12.0, 0.95), (26.5, 5.0, 12.0, 0.90),
    ):
        add_pine_tree(m, ptx, pty, ptz, scale=sc)

    for x_s, y0, z0, y1, z1, n_st in ((1.5, -19.5, 0.0, -13.8, 5.26, 14), (2.5, -0.5, 5.2, 3.4, 12.06, 16)):
        dy = (y1 - y0) / n_st
        dz = (z1 - z0) / n_st
        for st in range(n_st):
            sy = y0 + (st + 0.5) * dy
            sz_top = z0 + (st + 1) * dz
            m.box(x_s, sy, sz_top * 0.5, 2.5, abs(dy) + 0.12, sz_top, STONE)
            m.box(x_s, sy, sz_top + 0.02, 2.5, abs(dy) + 0.10, 0.08, PALE)
        for rx in (x_s - 1.25, x_s + 1.25):
            m.rod((rx, y0, z0 + 0.9), (rx, y1, z1 + 0.9), 0.055, GOLD, 6)
            m.rod((rx, y0, z0), (rx, y0, z0 + 0.9), 0.06, INK, 6)
            m.rod((rx, y1, z1), (rx, y1, z1 + 0.9), 0.06, INK, 6)

    for lx_l in (-7.8, 5.0, 17.5):
        add_avalon_lamp(m, lx_l, 7.2, 12.08, h=3.4, post_col=INK)
    for bx_f, fcol in ((-6.2, MARIGOLD), (5.8, TEAL), (17.2, RED)):
        m.rod((bx_f, 5.6, 12.08), (bx_f, 5.6, 15.2), 0.045, INK, 6)
        m.box(bx_f + 0.35, 5.6, 14.3, 0.65, 0.04, 1.4, fcol)

    tx, ty = 14.0, -23.0
    m.lathe([(-0.8, 4.6, 4.6, ty, tx), (-0.45, 4.6, 4.6, ty, tx)], WATER_DEEP, 14)
    for k in range(14):
        a = k * tau / 14
        m.cbox(tx + 4.7 * cos(a), ty + 4.4 * sin(a), 0.18, 1.85, 1.35, 0.62, STONE, 0.18)
    for bx, by in ((tx - 1.5, ty + 0.8), (tx + 1.8, ty - 1.2)):
        m.cbox(bx, by, -0.25, 1.2, 0.9, 0.55, STONE, 0.15)

    ob = p.done()
    avalon_paint(family(ob), tag="ObsMountain", emissive_hexes=wk.kit.EMISSIVE + (CYAN_GLOW, PLASMA_PURPLE, FIRE_GLOW))

    tw = build_ocean_sheet("Obs_AlpineTarnWater", coll, 9.2, 8.8, z_water=0.12, nx=16, ny=16, amp=0.022, tag="TW")
    for v in tw.data.vertices:
        r = math.hypot(v.co.x, v.co.y)
        if r > 4.45:
            s = 4.45 / r
            v.co.x *= s
            v.co.y *= s
    tw.data.update()
    tw.location = (tx, ty, 0.0)
    return ob


def build_cable_car_system(coll):
    """Cross-braced alpine lift pylons, boarding stations, haul cables & animated gondolas."""
    p = Piece("Obs_CableCar_Line", coll)
    m = p.m
    lx = -14.0

    m.box(lx, -21.5, 0.68, 7.6, 6.2, 1.36, STONE)
    for px in (lx - 3.2, lx + 3.2):
        m.box(px, -22.5, 2.9, 0.45, 0.45, 3.2, INK)
    m.box(lx, -22.5, 4.6, 7.6, 3.6, 0.28, ROOFGREEN)
    build_signboard_3d(p, "HORIZON VALLEY LIFT", lx, -24.3, 4.6, 5.8, h=0.56, bg=NAVY, trim=GOLD, ink=GOLD, facing="-y")
    for track_x in (lx - 1.3, lx + 1.3):
        m.disc(track_x, -22.5, 4.2, 0.95, 0.16, GOLD, "z", 12)

    m.box(lx, 14.5, 12.18, 7.6, 6.2, 0.36, STONE)
    for px in (lx - 3.2, lx + 3.2):
        m.box(px, 14.5, 14.5, 0.45, 0.45, 4.4, INK)
    m.box(lx, 14.5, 16.8, 7.6, 4.2, 0.28, ROOFGREEN)
    build_signboard_3d(p, "SUMMIT STATION 1200M", lx, 12.3, 16.8, 6.0, h=0.56, bg=RED, trim=GOLD, ink=CREAM, facing="-y")
    for track_x in (lx - 1.3, lx + 1.3):
        m.disc(track_x, 14.5, 16.2, 0.95, 0.16, GOLD, "z", 12)

    for py, z_gnd in ((-10.5, 5.2), (1.5, 5.2)):
        zc = cable_z(py)
        h_py = zc - z_gnd
        m.box(lx, py, z_gnd + 0.35, 2.8, 1.8, 0.70, STONE)  # concrete footing pad
        for sx in (-0.85, 0.85):
            m.box(lx + sx, py, z_gnd + h_py * 0.5, 0.32, 0.42, h_py, STEEL)
        m.rod((lx - 0.85, py, z_gnd + 0.6), (lx + 0.85, py, zc - 0.5), 0.08, STEEL, 6)
        m.rod((lx + 0.85, py, z_gnd + 0.6), (lx - 0.85, py, zc - 0.5), 0.08, STEEL, 6)
        m.box(lx, py, zc - 0.15, 3.6, 0.55, 0.35, MARIGOLD)
        for track_x in (lx - 1.3, lx + 1.3):
            m.disc(track_x, py, zc, 0.32, 0.16, CHROME, "x", 10)

    c_ang = atan2(12.0, 37.0)
    c_len = math.hypot(37.0, 12.0)
    for track_x in (lx - 1.3, lx + 1.3):
        m.box(track_x, -4.0, 10.2, 0.08, c_len, 0.08, COAL, tilt_x=c_ang)
        m.box(track_x, -4.0, 10.42, 0.05, c_len, 0.05, CHROME, tilt_x=c_ang)

    ob = p.done()
    avalon_paint(family(ob), tag="CableLine", emissive_hexes=wk.kit.EMISSIVE + (CYAN_GLOW,))

    gondolas = []
    for gname, track_x, trim_c, y_start, y_end in (
        ("CableCar_Cabin_Alpha", lx - 1.3, RED, -20.5, 12.5),
        ("CableCar_Cabin_Beta",  lx + 1.3, NAVY, 12.5, -20.5),
    ):
        gb = Builder()
        gb.cbox(0.0, 0.0, 0.12, 0.45, 0.95, 0.24, STEEL, 0.03)
        gb.rod((0.0, -0.30, 0.0), (0.0, -0.30, -1.35), 0.06, CHROME, 8)
        gb.rod((0.0,  0.30, 0.0), (0.0,  0.30, -1.35), 0.06, CHROME, 8)
        gb.cbox(0.0, 0.0, -1.42, 1.85, 2.25, 0.18, trim_c, 0.04)
        gb.cbox(0.0, 0.0, -3.22, 1.85, 2.25, 0.18, CREAM, 0.04)
        gb.box(0.0,  0.0, -2.75, 1.80, 2.20, 0.78, trim_c)
        gb.box(-0.55, 0.0, -2.70, 0.40, 1.8, 0.12, TEAK)  # cabin bench
        for cx_p in (-0.84, 0.84):
            for cy_p in (-1.04, 1.04):
                gb.box(cx_p, cy_p, -2.22, 0.12, 0.12, 1.55, COAL)
        gb.box(0.0, -1.04, -1.96, 1.55, 0.05, 0.84, CLEAR_GLASS)
        gb.box(0.0,  1.04, -1.96, 1.55, 0.05, 0.84, CLEAR_GLASS)
        gb.box(-0.84, 0.0, -1.96, 0.05, 1.90, 0.84, CLEAR_GLASS)
        gb.box( 0.84, 0.0, -1.96, 0.05, 1.90, 0.84, CLEAR_GLASS)
        gb.ball(0.0, 0.0, -1.55, 0.10, LAMPGLOW, 6, 4)
        gob = gb.build_mesh(gname, coll)
        avalon_paint([gob], tag=gname, emissive_hexes=wk.kit.EMISSIVE + (CYAN_GLOW,))
        for fr, yy in ((1, y_start), (80, y_end), (160, y_start)):
            gob.location = (track_x, yy, cable_z(yy))
            gob.keyframe_insert(data_path="location", frame=fr)
        gondolas.append(gob)
    return [ob] + gondolas


def build_great_observatory_dome(coll):
    """Packed Great Equatorial Observatory Rotunda w/ Star Bookcases, Console & Animating Dome + Telescope."""
    cx, cy, cz = -2.0, 13.5, 12.0
    p = Piece("Obs_Main_Observatory", coll)
    rp = Piece("Obs_Main_Observatory_Roof", coll)
    m, mr = p.m, rp.m

    n_seg = 8
    r_w = 4.6
    m.lathe([(cz, r_w + 0.35, r_w + 0.35, cy, cx), (cz + 0.18, r_w + 0.35, r_w + 0.35, cy, cx)], STONE, 16)
    for gx in range(-3, 4):
        for gy in range(-3, 4):
            if math.hypot(gx, gy) <= 3.1:
                m.box(cx + gx * 1.15, cy + gy * 1.15, cz + 0.19, 1.12, 1.12, 0.04, PALE if (gx + gy) % 2 == 0 else SLATE)
    for i in range(n_seg):
        a0 = -pi / 2 + (i - 0.5) * tau / n_seg
        a1 = -pi / 2 + (i + 0.5) * tau / n_seg
        p0 = (cx + r_w * cos(a0), cy + r_w * sin(a0))
        p1 = (cx + r_w * cos(a1), cy + r_w * sin(a1))
        ops = []
        if i == 0:
            ops = [{"kind": "door", "s": 0.0, "w": 1.6, "z0": 0.0, "z1": 2.65, "hinge_open": 75.0, "door_col": NAVY}]
        elif i in (1, 2, 6, 7):
            ops = [{"kind": "window", "s": 0.0, "w": 1.75, "z0": 1.15, "z1": 3.05}]
        wall_pierced(m, p0, p1, cz + 0.18, 4.2, 0.30, CREAM, ops,
                     trim_col=STONE, mul_col=TEAK, glass_col=CLEAR_GLASS)

    m.lathe([(cz + 0.18, 1.05, 1.05, cy, cx), (cz + 2.35, 0.72, 0.72, cy, cx)], STONE, 12)
    furn_desk_and_chair(m, cx - 2.4, cy - 1.4, cz + 0.21, col_desk=TEAK, has_monitor=True, rot_z=0.5)
    furn_desk_and_chair(m, cx + 2.4, cy - 1.4, cz + 0.21, col_desk=NAVY, has_monitor=True, rot_z=-0.5)
    add_packed_bookcase(m, cx - 1.6, cy + 3.4, cz + 0.21, w=1.7, h=2.0, rot_z=0.0)
    add_packed_bookcase(m, cx + 1.6, cy + 3.4, cz + 0.21, w=1.7, h=2.0, rot_z=0.0)
    add_potted_plant(m, cx - 3.0, cy + 1.4, cz + 0.21, scale=0.85)
    add_wall_painting(m, cx, cy + 4.1, cz + 3.0, facing="-y", accent=NAVY)
    build_signboard_3d(p, "HORIZON GREAT REFRACTOR", cx, cy - r_w - 0.1, cz + 3.85, 5.2, h=0.52,
                       bg=NAVY, trim=GOLD, ink=CREAM, facing="-y")

    mr.lathe([(cz + 4.38, r_w + 0.25, r_w + 0.25, cy, cx), (cz + 4.65, r_w + 0.25, r_w + 0.25, cy, cx)], STONE, 16)
    ob = p.done(); ro = rp.done(); ro.parent = ob
    avalon_paint(family(ob), tag="MainObs", emissive_hexes=wk.kit.EMISSIVE + (CYAN_GLOW,))

    db = Builder()
    n_sl = 12
    for j in range(1, n_sl):
        ang = -pi * 0.5 + j * tau / n_sl
        ang_n = -pi * 0.5 + (j + 0.92) * tau / n_sl
        for ring_i in range(5):
            phi0 = (ring_i / 5.0) * (pi * 0.44)
            phi1 = ((ring_i + 1) / 5.0) * (pi * 0.44)
            rr0, zz0 = 4.55 * cos(phi0), 4.05 * sin(phi0)
            rr1, zz1 = 4.55 * cos(phi1), 4.05 * sin(phi1)
            col_d = SNOW if ring_i % 2 == 0 else PALE
            db.surface([
                [(rr0 * cos(ang),   rr0 * sin(ang),   zz0),
                 (rr0 * cos(ang_n), rr0 * sin(ang_n), zz0),
                 (rr1 * cos(ang_n), rr1 * sin(ang_n), zz1),
                 (rr1 * cos(ang),   rr1 * sin(ang),   zz1)],
                [((rr0 - 0.14) * cos(ang),   (rr0 - 0.14) * sin(ang),   zz0),
                 ((rr0 - 0.14) * cos(ang_n), (rr0 - 0.14) * sin(ang_n), zz0),
                 ((rr1 - 0.14) * cos(ang_n), (rr1 - 0.14) * sin(ang_n), zz1),
                 ((rr1 - 0.14) * cos(ang),   (rr1 - 0.14) * sin(ang),   zz1)],
            ], col_d)
    db.cbox(-1.15, -3.55, 2.25, 0.25, 2.4, 2.2, COPPER, 0.03)
    db.cbox( 1.15, -3.55, 2.25, 0.25, 2.4, 2.2, COPPER, 0.03)
    dome_ob = db.build_mesh("Obs_Dome_Turret", coll)
    dome_ob.parent = ro
    dome_ob.location = (cx, cy, cz + 4.65)
    avalon_paint([dome_ob], tag="Dome", emissive_hexes=wk.kit.EMISSIVE + (CYAN_GLOW,))
    for fr, rz in ((1, radians(-18)), (80, radians(36)), (160, radians(-18))):
        dome_ob.rotation_euler = (0.0, 0.0, rz)
        dome_ob.keyframe_insert(data_path="rotation_euler", frame=fr)

    crb = Builder()
    crb.cbox(-0.75, 0.0, 0.75, 0.22, 0.35, 1.5, NAVY, 0.03)
    crb.cbox( 0.75, 0.0, 0.75, 0.22, 0.35, 1.5, NAVY, 0.03)
    crb.cbox( 0.0,  0.0, 0.12, 1.75, 0.55, 0.24, GOLD, 0.03)
    cradle = crb.build_mesh("Obs_Telescope_Cradle", coll)
    cradle.parent = ob
    cradle.location = (cx, cy, cz + 2.35)
    avalon_paint([cradle], tag="ScopeCradle", emissive_hexes=wk.kit.EMISSIVE + (CYAN_GLOW,))

    tb = Builder()
    tb.lathe([(-1.4, 0.42, 0.42, 0.0, 0.0), (2.8, 0.38, 0.38, 0.0, 0.0)], SAIL, 12)
    tb.lathe([( 2.8, 0.44, 0.44, 0.0, 0.0), (3.15, 0.44, 0.44, 0.0, 0.0)], GOLD, 12)
    tb.lathe([(-1.7, 0.16, 0.16, 0.0, 0.0), (-1.4, 0.28, 0.28, 0.0, 0.0)], CHROME, 10)
    tb.disc(0.0, 0.0, 3.12, 0.36, 0.04, CLEAR_GLASS, "z", 12)
    tb.rod((0.46, 0.0, 0.2), (0.46, 0.0, 1.8), 0.08, GOLD, 8)
    tb.rod((0.0, 0.0, 3.15), (0.0, 0.0, 11.5), 0.025, CYAN_GLOW, 6)
    tube = tb.build_mesh("Obs_Telescope_Tube", coll)
    tube.parent = cradle
    tube.location = (0.0, 0.0, 1.25)
    avalon_paint([tube], tag="ScopeTube", emissive_hexes=wk.kit.EMISSIVE + (CYAN_GLOW,))
    for fr, rx in ((1, radians(38)), (80, radians(56)), (160, radians(38))):
        tube.rotation_euler = (rx, 0.0, 0.0)
        tube.keyframe_insert(data_path="rotation_euler", frame=fr)
    return [ob, cradle, tube, dome_ob]


def build_research_stations_and_signals(coll):
    """Packed Astrophysics Decoding Lab + Solar Transit Station + Deep-Space Dish + Space Signal Anomaly."""
    made = []

    pl = Piece("Obs_Astrophysics_Lab", coll)
    rpl = Piece("Obs_Astrophysics_Lab_Roof", coll)
    m, mr = pl.m, rpl.m
    lx, ly, lz, ll, lw, lh = 11.5, 14.0, 12.0, 9.4, 8.2, 3.9
    hl, hw = ll * 0.5, lw * 0.5
    m.box(lx, ly, lz + 0.08, ll + 0.4, lw + 0.4, 0.16, STONE)
    add_wainscot_and_tile_floor(m, lx, ly, lz + 0.16, ll, lw, c1=PALE, c2=SLATE, wainscot=NAVY, rail=TEAK)

    wall_pierced(m, (lx - hl, ly - hw), (lx + hl, ly - hw), lz + 0.16, lh - 0.16, 0.24, CREAM,
                 [{"kind": "door", "s": -1.8, "w": 1.45, "z0": 0.0, "z1": 2.45, "hinge_open": 75.0, "door_col": NAVY},
                  {"kind": "window", "s": 1.8, "w": 2.8, "z0": 0.9, "z1": 2.6}],
                 trim_col=STONE, mul_col=TEAK, glass_col=CLEAR_GLASS)
    wall_pierced(m, (lx + hl, ly - hw), (lx + hl, ly + hw), lz + 0.16, lh - 0.16, 0.24, CREAM,
                 [{"kind": "window", "s": 0.0, "w": 2.8, "z0": 0.9, "z1": 2.6}], trim_col=STONE, mul_col=TEAK, glass_col=CLEAR_GLASS)
    wall_pierced(m, (lx + hl, ly + hw), (lx - hl, ly + hw), lz + 0.16, lh - 0.16, 0.24, CREAM,
                 [{"kind": "window", "s": 0.0, "w": 2.8, "z0": 0.9, "z1": 2.6}], trim_col=STONE, mul_col=TEAK, glass_col=CLEAR_GLASS)
    wall_pierced(m, (lx - hl, ly + hw), (lx - hl, ly - hw), lz + 0.16, lh - 0.16, 0.24, CREAM,
                 [{"kind": "window", "s": 0.0, "w": 2.4, "z0": 0.9, "z1": 2.6}], trim_col=STONE, mul_col=TEAK, glass_col=CLEAR_GLASS)
    build_quoins(m, lx, ly, ll, lw, lz + 0.16, lh - 0.16, col1=TEAL, col2=INK)
    add_flower_box(m, lx + 1.8, ly - hw, lz + 0.85, w=2.0, facing="-y")

    # Packed Story Science Interior: Checkered Carpet, Brass Orrery Holo-Table, Spectrometer Rack, Bookcase, Sofa, Plants!
    add_bordered_rug(m, lx, ly, lz + 0.19, w=3.8, d=2.8, col=NAVY, trim=CYAN_GLOW)
    add_slatted_counter(m, lx - 2.2, ly - 1.4, lz + 0.19, length=2.6, col_body=NAVY, col_slat=TEAK, col_top=CREAM)
    m.cbox(lx, ly + 0.2, lz + 0.65, 2.2, 1.4, 0.88, COAL, 0.04)  # Holographic galaxy/orrery table
    m.box(lx, ly + 0.2, lz + 1.12, 1.8, 1.0, 0.04, CYAN_GLOW)
    m.ball(lx, ly + 0.2, lz + 1.45, 0.24, LAMPGLOW, 8, 5)
    m.lathe([(lz + 1.40, 0.68, 0.68, ly + 0.2, lx), (lz + 1.44, 0.68, 0.68, ly + 0.2, lx)], GOLD, 12)
    m.box(lx + 2.8, ly + 2.4, lz + 1.25, 2.4, 0.75, 2.2, COAL)  # spectrometer waveform bank
    m.box(lx + 2.8, ly + 2.01, lz + 1.55, 1.9, 0.04, 1.05, CYAN_GLOW)
    furn_desk_and_chair(m, lx - 2.4, ly + 2.2, lz + 0.19, col_desk=TEAK, has_monitor=True, rot_z=0.0)
    add_packed_bookcase(m, lx - 0.2, ly + hw - 0.55, lz + 0.19, w=1.8, h=2.1, rot_z=0.0)
    add_sofa_with_pillows(m, lx + 2.6, ly - 1.8, lz + 0.19, wd=1.7, col=NAVY, pillow=AMBER, rot_z=pi * 0.5)
    add_potted_plant(m, lx - 3.6, ly + 2.8, lz + 0.19, scale=0.88)
    add_wall_painting(m, lx + 2.2, ly + hw - 0.25, lz + 2.4, facing="-y", accent=PLASMA_PURPLE)
    for ry_r in (-3.2, -1.0, 1.2, 3.2):
        mr.box(lx, ly + ry_r, lz + lh - 0.06, ll - 0.3, 0.18, 0.22, TEAK)
    add_pendant_saucer_lamp(mr, lx - 1.8, ly, lz + lh - 0.1, drop=0.85, r=0.48)
    add_pendant_saucer_lamp(mr, lx + 1.8, ly, lz + lh - 0.1, drop=0.85, r=0.48)

    build_signboard_3d(pl, "SIGNAL DECODING LAB", lx, ly - hw - 0.14, lz + 3.4, 5.4, h=0.52,
                       bg=NAVY, trim=GOLD, ink=CREAM, facing="-y")
    build_cornice(mr, lx, ly, lz + lh + 0.06, ll + 0.2, lw + 0.2, col=STONE, cap_col=INK)
    add_gable_roof(mr, mr, lx, ly, lz + lh + 0.16, ll, lw, pitch_h=1.6, roof_col=ROOFGREEN, gable_col=PALE, ridge_axis="y")
    mr.disc(lx, ly - hw + 0.05, lz + lh + 0.95, 0.42, 0.10, GOLD, "y", 10)
    mr.rod((lx + 2.2, ly, lz + lh + 0.85), (lx + 2.2, ly, lz + lh + 2.9), 0.10, CHROME, 8)
    mr.ball(lx + 2.2, ly, lz + lh + 3.05, 0.22, CYAN_GLOW, 8, 5)

    ob_l = pl.done(); ro_l = rpl.done(); ro_l.parent = ob_l
    avalon_paint(family(ob_l), tag="AstroLab", emissive_hexes=wk.kit.EMISSIVE + (CYAN_GLOW, PLASMA_PURPLE, FIRE_GLOW))
    made.append(ob_l)

    pt = Piece("Obs_Transit_Station", coll)
    rpt = Piece("Obs_Transit_Station_Roof", coll)
    m, mr = pt.m, rpt.m
    tx, ty, tz, tl, tw, th = 10.0, -4.5, 5.2, 8.2, 7.2, 3.6
    thl, thw = tl * 0.5, tw * 0.5
    m.box(tx, ty, tz + 0.08, tl + 0.4, tw + 0.4, 0.16, STONE)
    add_wainscot_and_tile_floor(m, tx, ty, tz + 0.16, tl, tw, c1=PALE, c2=BEACH, wainscot=ROOFGREEN, rail=TEAK)

    wall_pierced(m, (tx - thl, ty - thw), (tx + thl, ty - thw), tz + 0.16, th - 0.16, 0.22, PALE,
                 [{"kind": "door", "s": -1.5, "w": 1.4, "z0": 0.0, "z1": 2.35, "hinge_open": 75.0, "door_col": ORANGE},
                  {"kind": "window", "s": 1.6, "w": 2.4, "z0": 0.9, "z1": 2.5}],
                 trim_col=TEAK, mul_col=TEAK, glass_col=CLEAR_GLASS)
    wall_pierced(m, (tx + thl, ty - thw), (tx + thl, ty + thw), tz + 0.16, th - 0.16, 0.22, PALE,
                 [{"kind": "window", "s": 0.0, "w": 2.4, "z0": 0.9, "z1": 2.5}], trim_col=TEAK, mul_col=TEAK, glass_col=CLEAR_GLASS)
    wall_pierced(m, (tx + thl, ty + thw), (tx - thl, ty + thw), tz + 0.16, th - 0.16, 0.22, PALE,
                 [{"kind": "window", "s": 0.0, "w": 2.4, "z0": 0.9, "z1": 2.5}], trim_col=TEAK, mul_col=TEAK, glass_col=CLEAR_GLASS)
    wall_pierced(m, (tx - thl, ty + thw), (tx - thl, ty - thw), tz + 0.16, th - 0.16, 0.22, PALE, [], trim_col=TEAK)
    build_quoins(m, tx, ty, tl, tw, tz + 0.16, th - 0.16, col1=TEAK, col2=INK)
    add_flower_box(m, tx + 1.6, ty - thw, tz + 0.85, w=1.8, facing="-y")

    add_bordered_rug(m, tx, ty, tz + 0.19, w=3.2, d=2.6, col=IRONGREEN, trim=GOLD)
    m.lathe([(tz + 0.19, 0.65, 0.65, ty, tx), (tz + 1.55, 0.45, 0.45, ty, tx)], STONE, 10)
    m.box(tx, ty, tz + 1.85, 0.35, 2.2, 0.35, GOLD, tilt_x=radians(42))
    furn_desk_and_chair(m, tx - 2.2, ty + 1.6, tz + 0.19, col_desk=TEAK, has_monitor=True, rot_z=0.0)
    add_packed_bookcase(m, tx + 2.4, ty + thw - 0.55, tz + 0.19, w=1.6, h=2.0, rot_z=0.0)
    add_potted_plant(m, tx - 3.0, ty - 2.2, tz + 0.19, scale=0.82)
    add_pendant_saucer_lamp(mr, tx, ty, tz + th - 0.1, drop=0.85, r=0.48)

    build_signboard_3d(pt, "SOLAR TRANSIT STATION", tx, ty - thw - 0.14, tz + 3.1, 5.2, h=0.48,
                       bg=NAVY, trim=GOLD, ink=CREAM, facing="-y")
    build_cornice(mr, tx, ty, tz + th + 0.06, tl + 0.2, tw + 0.2, col=TEAK, cap_col=INK)
    add_gable_roof(mr, mr, tx, ty, tz + th + 0.16, tl, tw, pitch_h=1.45, roof_col=RUST_RED, gable_col=PALE, ridge_axis="y")
    ob_t = pt.done(); ro_t = rpt.done(); ro_t.parent = ob_t
    avalon_paint(family(ob_t), tag="TransitStation", emissive_hexes=wk.kit.EMISSIVE + (CYAN_GLOW,))
    made.append(ob_t)

    rx, ry, rz = 23.0, 11.5, 12.0
    pb = Piece("Obs_RadioDish_Pedestal", coll)
    m = pb.m
    m.lathe([(rz, 2.6, 2.6, ry, rx), (rz + 3.6, 1.4, 1.4, ry, rx)], STONE, 12)
    m.cbox(rx, ry, rz + 4.1, 2.4, 1.8, 1.0, NAVY, 0.05)
    build_signboard_3d(pb, "DEEP SPACE RX-01", rx, ry - 2.22, rz + 1.5, 3.8, h=0.46,
                       bg=NAVY, trim=GOLD, ink=CYAN_GLOW, facing="-y")
    ob_ped = pb.done()
    avalon_paint(family(ob_ped), tag="RadioPed", emissive_hexes=wk.kit.EMISSIVE + (CYAN_GLOW,))
    made.append(ob_ped)

    db = Builder()
    db.lathe([
        (0.0, 0.9, 0.9, 0.0, 0.0), (0.45, 2.2, 2.2, 0.0, 0.0),
        (1.05, 3.4, 3.4, 0.0, 0.0), (1.65, 4.1, 4.1, 0.0, 0.0),
    ], PALE, 16)
    for k in range(3):
        a = k * tau / 3
        db.rod((2.6 * cos(a), 2.6 * sin(a), 1.0), (0.0, 0.0, 4.2), 0.08, STEEL, 6)
    db.ball(0.0, 0.0, 4.2, 0.36, CYAN_GLOW, 8, 6)
    dish = db.build_mesh("Obs_RadioDish_Reflector", coll)
    dish.parent = ob_ped
    dish.location = (rx, ry, rz + 4.75)
    avalon_paint([dish], tag="RadioDish", emissive_hexes=wk.kit.EMISSIVE + (CYAN_GLOW,))
    for fr, (px, rz_a) in ((1, (radians(-32), radians(25))), (80, (radians(-48), radians(-15))), (160, (radians(-32), radians(25)))):
        dish.rotation_euler = (px, 0.0, rz_a)
        dish.keyframe_insert(data_path="rotation_euler", frame=fr)
    made.append(dish)

    sb = Builder()
    sb.cone(0.0, 0.0, 0.0, 0.95, 0.02, 1.35, PLASMA_PURPLE, n=6)
    sb.cone(0.0, 0.0, 0.0, 0.95, 0.02, -1.35, CYAN_GLOW, n=6)
    for r_ring, ang_t, rcol in ((2.0, 20, CYAN_GLOW), (2.9, -35, PLASMA_PURPLE), (3.8, 58, LAMPGLOW)):
        for k in range(16):
            a0 = k * tau / 16
            a1 = (k + 1) * tau / 16
            x0, y0 = r_ring * cos(a0), r_ring * sin(a0)
            x1, y1 = r_ring * cos(a1), r_ring * sin(a1)
            z0 = sin(radians(ang_t)) * y0
            y0_r = cos(radians(ang_t)) * y0
            z1 = sin(radians(ang_t)) * y1
            y1_r = cos(radians(ang_t)) * y1
            sb.rod((x0, y0_r, z0), (x1, y1_r, z1), 0.075, rcol, 6)
    sb.rod((0.0, 0.0, -0.6), (3.2, 0.0, -5.8), 0.09, CYAN_GLOW, 6)
    sb.rod((0.0, 0.0, -0.6), (-5.8, 2.5, -7.8), 0.075, PLASMA_PURPLE, 6)
    sig = sb.build_mesh("Obs_Mysterious_Signal_Anomaly", coll)
    sig.visible_shadow = False
    avalon_paint([sig], tag="SpaceSignal", emissive_hexes=wk.kit.EMISSIVE + (CYAN_GLOW, PLASMA_PURPLE, FIRE_GLOW))
    for fr, (sz_h, rz_s) in ((1, (24.5, 0.0)), (80, (25.4, pi)), (160, (24.5, tau))):
        sig.location = (19.5, 11.5, sz_h)
        sig.rotation_euler = (0.0, 0.0, rz_s)
        sig.keyframe_insert(data_path="location", frame=fr)
        sig.keyframe_insert(data_path="rotation_euler", frame=fr)
    made.append(sig)

    # Populate Astronomers, Signal Analysts & Visitors across Summit Plaza & Inside Labs!
    place_cast_crowd_figures(coll, [
        (lx - 2.2, ly - 0.6, lz + 0.19, 0.0, False),  # Analyst standing inside Signal Lab
        (lx + 1.8, ly - 1.2, lz + 0.19, 1.8, False),  # Astrophysicist at spectrometer
        (-3.4, 13.5, 12.21, 0.4, False),              # Observer inside Great Refractor
        (-1.2, 7.6,  12.08, pi, False),               # Tourists looking at Summit Plaza
        ( 4.2, 8.2,  12.08, -2.5, False),
        ( 9.5, -6.5,  5.28, pi, False),               # Tech outside Solar Transit Station
    ], tag="Observatory_Crowd")
    return made


def main():
    coll = fresh("HorizonObservatory_Summit_Station")
    bpy.context.scene.frame_start = 1
    bpy.context.scene.frame_end = 160
    bpy.context.scene.frame_set(45)

    c_mtn = bpy.data.collections.new("Observatory_Mountain_And_Tarn")
    c_cbl = bpy.data.collections.new("Observatory_CableCar")
    c_obs = bpy.data.collections.new("Observatory_Telescopes_And_Signals")
    for c in (c_mtn, c_cbl, c_obs):
        bpy.context.scene.collection.children.link(c)

    build_mountain_and_tarn(c_mtn)
    build_cable_car_system(c_cbl)
    build_great_observatory_dome(c_obs)
    build_research_stations_and_signals(c_obs)

    clean_export_glb(HERE / "HorizonObservatory_Summit_Station.glb")
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "HorizonObservatory_Summit_Station.blend"), compress=True)
    print(f"Exported {HERE / 'HorizonObservatory_Summit_Station.blend'} and .glb")

    if "--no-renders" not in sys.argv:
        from avalon1928_kit import stage, shoot
        stage(sun=(48, 0, 145), strength=3.1, sky="8aa8c8", sky_strength=0.80)
        shoot("observatory_overview.png", (4.0, -68.0, 38.0), (3.0, -1.0, 7.5), 26, (1600, 860))
        shoot("observatory_cablecar_and_telescopes.png", (-24.0, -36.0, 22.0), (-4.0, 6.0, 12.0), 28, (1600, 860))
        shoot("observatory_lab_eyelevel.png", (9.8, 6.5, 13.8), (11.5, 16.0, 13.6), 26, (1600, 860))
        for ob in bpy.data.objects:
            if ob.name.endswith("_Roof") or ob.name == "Obs_Dome_Turret":
                ob.hide_render = True
        shoot("observatory_interiors_cutaway.png", (6.0, -16.0, 32.0), (6.0, 12.5, 12.2), 28, (1600, 860))


if __name__ == "__main__":
    main()
