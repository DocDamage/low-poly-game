"""Avalon-style Horizon Observatory: Working Telescopes, Research Stations, Mountain Cable Cars & Mysterious Space Signals (Blender 5.3).

Exports:
  HorizonObservatory_Summit_Station.blend
  HorizonObservatory_Summit_Station.glb
Renders:
  observatory_overview.png
  observatory_cablecar_and_telescopes.png
  observatory_interiors_cutaway.png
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
    AMBER, BLACK, BRICK, CANVAS, CHROME, CLAY, CLEAR_GLASS, COAL, COAT, COPPER,
    CREAM, FIRE_GLOW, GLASS, GLOW, GOLD, HAIR, INK, IRIS, IRONGREEN, JUMPSUIT,
    LAMPGLOW, LEAF, MARIGOLD, MOSS, NAVY, OCHRE, OLIVE, ORANGE, PANTS, PLUM, RED,
    RUST, RUST_RED, SAFELIGHT, SAGE, SAIL, SAND, SEAL, SKIN, SLATE, SNOW, STEEL,
    STONE, STRAW, TEAK, TEAL, TIRE, TRIM, WATER_DEEP, WATER_SURFACE, Builder,
    Piece, avalon_paint, build_awning_strip, build_cornice, build_ocean_sheet,
    build_quoins, build_signboard_3d, clean_export_glb, family, fresh,
    furn_bar_counter, furn_desk_and_chair, furn_staircase,
    furn_table_and_stools, wall_pierced,
)
from build_observatory_cast import CYAN_GLOW

HERE = wk.kit.HERE = HERE_DIR
PLASMA_PURPLE = "b84dff"


def cable_z(y):
    """Linear haul-cable elevation between Valley (-22.5 -> z=4.2) and Summit (+14.5 -> z=16.2)."""
    return 4.2 + (y + 22.5) * (12.0 / 37.0)


def build_mountain_and_tarn(coll):
    """Three-tier sculpted alpine granite mountain, glacier tarn pond & winding access ramps."""
    p = Piece("Obs_Mountain_Terrain", coll)
    m = p.m

    # Tier 1: Valley Floor Plaza (Z = 0.0) & Alpine Foothills
    m.box(2.0, -4.0, -1.2, 74.0, 70.0, 2.4, LEAF)
    m.box(2.0, -23.0, -0.10, 58.0, 18.0, 0.20, SEAL)  # Valley apron & road
    # Tier 2: Mid-Slope Research Plateau (Z = 5.2, y = -14..+3)
    m.box(2.0, -5.5, 2.6, 56.0, 17.5, 5.2, STONE)
    m.box(2.0, -5.5, 5.18, 55.6, 17.0, 0.14, SNOW)
    # Tier 3: Summit Observatory Mesa (Z = 12.0, y = +3..+24)
    m.box(2.0, 13.5, 6.0, 56.0, 21.5, 12.0, STONE)
    m.box(2.0, 13.5, 11.98, 55.6, 21.0, 0.16, SNOW)
    # Granite cliff buttresses & snow drifts framing flanks
    for cx in (-25.5, 29.5):
        m.box(cx, 13.5, 5.5, 3.2, 19.0, 11.0, SEAL)
    for bx, by, bz in ((-6.0, -14.2, 2.4), (16.0, -14.0, 2.6), (22.0, 2.8, 8.6), (-8.0, 3.0, 8.5)):
        m.cbox(bx, by, bz, 5.2, 2.6, 4.8, STONE, 0.35)

    # Tier-to-Tier Pedestrian/Service Switchback Stairs & Ramps (Valley 0.0 -> Mid 5.2 -> Summit 12.0)
    furn_staircase(m, (1.5, -20.5), (1.5, -13.5), 0.0, 5.26, width=2.4, col_step=SEAL, col_rail=GOLD)
    furn_staircase(m, (2.5, -2.5),  (2.5,  3.8), 5.26, 12.06, width=2.4, col_step=SEAL, col_rail=GOLD)

    # Glacier Tarn Pond Basin (Valley East at +14.0, -22.5) w/ recessed deep bed & boulders
    tx, ty = 14.0, -22.5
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
    """Valley Station, Summit Station, support pylons, taut haul cables & 2 animated glTF gondolas."""
    p = Piece("Obs_CableCar_Line", coll)
    m = p.m
    lx = -14.0

    # Valley Lower Gondola Boarding Platform (y=-21.5, deck z=1.35) + Kiosk
    m.box(lx, -21.5, 0.68, 7.6, 6.2, 1.36, STONE)
    for px in (lx - 3.2, lx + 3.2):
        m.box(px, -22.5, 2.9, 0.45, 0.45, 3.2, INK)
    m.box(lx, -22.5, 4.6, 7.6, 3.6, 0.28, NAVY)
    build_signboard_3d(p, "HORIZON VALLEY LIFT", lx, -24.3, 4.6, 5.8, h=0.56, bg=NAVY, trim=GOLD, ink=GOLD, facing="-y")
    # Drive bullwheel sheaves at y=-22.5, z=4.2
    for track_x in (lx - 1.3, lx + 1.3):
        m.disc(track_x, -22.5, 4.2, 0.95, 0.16, GOLD, "z", 12)

    # Summit Upper Gondola Terminal Platform (y=+14.5, ground z=12.0, deck z=12.35)
    m.box(lx, 14.5, 12.18, 7.6, 6.2, 0.36, STONE)
    for px in (lx - 3.2, lx + 3.2):
        m.box(px, 14.5, 14.5, 0.45, 0.45, 4.4, INK)
    m.box(lx, 14.5, 16.8, 7.6, 4.2, 0.28, NAVY)
    build_signboard_3d(p, "SUMMIT STATION 1200M", lx, 12.3, 16.8, 6.0, h=0.56, bg=RUST_RED, trim=GOLD, ink=CREAM, facing="-y")
    for track_x in (lx - 1.3, lx + 1.3):
        m.disc(track_x, 14.5, 16.2, 0.95, 0.16, GOLD, "z", 12)

    # Two Intermediate Truss Support Pylons along the mountain slope!
    for py, z_gnd in ((-10.5, 5.2), (1.5, 5.2)):
        zc = cable_z(py)
        h_py = zc - z_gnd
        for sx in (-0.85, 0.85):
            m.box(lx + sx, py, z_gnd + h_py * 0.5, 0.32, 0.42, h_py, STEEL)
        m.box(lx, py, zc - 0.15, 3.6, 0.55, 0.35, MARIGOLD)
        for track_x in (lx - 1.3, lx + 1.3):
            m.disc(track_x, py, zc, 0.32, 0.16, CHROME, "x", 10)

    # Taut Twin Steel Haul & Track Cables spanning (-22.5 -> +14.5)
    c_ang = atan2(12.0, 37.0)
    c_len = math.hypot(37.0, 12.0)
    for track_x in (lx - 1.3, lx + 1.3):
        m.box(track_x, -4.0, 10.2, 0.08, c_len, 0.08, COAL, tilt_x=c_ang)
        m.box(track_x, -4.0, 10.42, 0.05, c_len, 0.05, CHROME, tilt_x=c_ang)

    ob = p.done()
    avalon_paint(family(ob), tag="CableLine", emissive_hexes=wk.kit.EMISSIVE + (CYAN_GLOW,))

    # Build 2 Detailed Animated Clear-Glass Gondola Cabins!
    # Cabin center at local (0, 0, 0) = grip bogie clamping onto the cable at (track_x, y, cable_z(y))!
    gondolas = []
    for gname, track_x, trim_c, y_start, y_end in (
        ("CableCar_Cabin_Alpha", lx - 1.3, RUST_RED, -20.5, 12.5),
        ("CableCar_Cabin_Beta",  lx + 1.3, NAVY,      12.5, -20.5),
    ):
        gb = Builder()
        # Overhead cable bogie truck + suspension stem
        gb.cbox(0.0, 0.0, 0.12, 0.45, 0.95, 0.24, STEEL, 0.03)
        gb.rod((0.0, -0.30, 0.0), (0.0, -0.30, -1.35), 0.06, CHROME, 8)
        gb.rod((0.0,  0.30, 0.0), (0.0,  0.30, -1.35), 0.06, CHROME, 8)
        # Cabin roof, colored lower shell, interior bench & CLEAR_GLASS panoramic windows!
        gb.cbox(0.0, 0.0, -1.42, 1.85, 2.25, 0.18, trim_c, 0.04)
        gb.cbox(0.0, 0.0, -3.22, 1.85, 2.25, 0.18, CREAM, 0.04)
        gb.box(0.0,  0.0, -2.75, 1.80, 2.20, 0.78, trim_c)
        # Corner frame pillars + Clear glass windows all around
        for cx_p in (-0.84, 0.84):
            for cy_p in (-1.04, 1.04):
                gb.box(cx_p, cy_p, -2.22, 0.12, 0.12, 1.55, COAL)
        gb.box(0.0, -1.04, -1.96, 1.55, 0.05, 0.84, CLEAR_GLASS)
        gb.box(0.0,  1.04, -1.96, 1.55, 0.05, 0.84, CLEAR_GLASS)
        gb.box(-0.84, 0.0, -1.96, 0.05, 1.90, 0.84, CLEAR_GLASS)
        gb.box( 0.84, 0.0, -1.96, 0.05, 1.90, 0.84, CLEAR_GLASS)
        gb.ball(0.0, 0.0, -1.55, 0.10, LAMPGLOW, 6, 4)  # interior cabin lamp
        gob = gb.build_mesh(gname, coll)
        avalon_paint([gob], tag=gname, emissive_hexes=wk.kit.EMISSIVE + (CYAN_GLOW,))

        # Keyframe travel Valley <-> Summit cleanly (mid-span at showcase frame 50!)
        for fr, yy in ((1, y_start), (80, y_end), (160, y_start)):
            gob.location = (track_x, yy, cable_z(yy))
            gob.keyframe_insert(data_path="location", frame=fr)
        gondolas.append(gob)
    return [ob] + gondolas


def build_great_observatory_dome(coll):
    """Walkable hollow Summit Rotunda + Revolving Animated Dome + Articulated Equatorial Telescope."""
    cx, cy, cz = -2.0, 13.5, 12.0
    p = Piece("Obs_Main_Observatory", coll)
    rp = Piece("Obs_Main_Observatory_Roof", coll)
    m, mr = p.m, rp.m

    # Hollow octagonal drum base (`r = 4.6m`, `H = 4.4m`) built from 8 pierced segments (South door + 4 windows!)
    n_seg = 8
    r_w = 4.6
    m.lathe([(cz, r_w + 0.35, r_w + 0.35, cy, cx), (cz + 0.18, r_w + 0.35, r_w + 0.35, cy, cx)], STONE, 16)
    for i in range(n_seg):
        a0 = -pi / 2 + (i - 0.5) * tau / n_seg
        a1 = -pi / 2 + (i + 0.5) * tau / n_seg
        p0 = (cx + r_w * cos(a0), cy + r_w * sin(a0))
        p1 = (cx + r_w * cos(a1), cy + r_w * sin(a1))
        ops = []
        if i == 0:  # South front doorway
            ops = [{"kind": "door", "s": 0.0, "w": 1.6, "z0": 0.0, "z1": 2.65, "hinge_open": 75.0, "door_col": NAVY}]
        elif i in (1, 2, 6, 7):  # tall side windows
            ops = [{"kind": "window", "s": 0.0, "w": 1.75, "z0": 1.15, "z1": 3.05}]
        wall_pierced(m, p0, p1, cz + 0.18, 4.2, 0.30, CREAM, ops,
                     trim_col=STONE, mul_col=INK, glass_col=CLEAR_GLASS)

    # Interior Central Concrete Telescope Pier, Control Console & Star Logbook Desks
    m.lathe([(cz + 0.18, 1.05, 1.05, cy, cx), (cz + 2.35, 0.72, 0.72, cy, cx)], STONE, 12)
    furn_desk_and_chair(m, cx - 2.3, cy - 1.4, cz + 0.18, col_desk=TEAK, has_monitor=True, rot_z=0.5)
    furn_desk_and_chair(m, cx + 2.3, cy - 1.4, cz + 0.18, col_desk=NAVY, has_monitor=True, rot_z=-0.5)
    build_signboard_3d(p, "HORIZON GREAT REFRACTOR", cx, cy - r_w - 0.1, cz + 3.85, 5.2, h=0.52,
                       bg=NAVY, trim=GOLD, ink=GOLD, facing="-y")

    # Removable Upper Ring Cornice in *_Roof
    mr.lathe([(cz + 4.38, r_w + 0.25, r_w + 0.25, cy, cx), (cz + 4.65, r_w + 0.25, r_w + 0.25, cy, cx)], STONE, 16)
    ob = p.done(); ro = rp.done(); ro.parent = ob
    avalon_paint(family(ob), tag="MainObs", emissive_hexes=wk.kit.EMISSIVE + (CYAN_GLOW,))

    # Working Revolving Dome Turret (animated yaw!) parented to Observatory at Z = cz + 4.65
    # Left split hemisphere dome ribs leaving a crisp open South observing slit!
    db = Builder()
    n_sl = 12
    for j in range(1, n_sl):  # skip j=0 (front observing slot) -> open sky slit!
        ang = -pi * 0.5 + j * tau / n_sl
        ang_n = -pi * 0.5 + (j + 0.92) * tau / n_sl
        # Rib wedge arching from ring (r=4.55, z=0) up to apex crown (r=0.45, z=3.9)
        for ring_i in range(5):
            phi0 = (ring_i / 5.0) * (pi * 0.44)
            phi1 = ((ring_i + 1) / 5.0) * (pi * 0.44)
            rr0, zz0 = 4.55 * cos(phi0), 4.05 * sin(phi0)
            rr1, zz1 = 4.55 * cos(phi1), 4.05 * sin(phi1)
            col_d = SNOW if ring_i % 2 == 0 else SAIL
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
    # Rolled-back copper dome shutter doors + brass ring rail
    db.cbox(-1.15, -3.55, 2.25, 0.25, 2.4, 2.2, COPPER, 0.03)
    db.cbox( 1.15, -3.55, 2.25, 0.25, 2.4, 2.2, COPPER, 0.03)
    dome_ob = db.build_mesh("Obs_Dome_Turret", coll)
    dome_ob.parent = ro  # cleanly toggles away with *_Roof in cutaway shots!
    dome_ob.location = (cx, cy, cz + 4.65)
    avalon_paint([dome_ob], tag="Dome", emissive_hexes=wk.kit.EMISSIVE + (CYAN_GLOW,))
    for fr, rz in ((1, radians(-18)), (80, radians(36)), (160, radians(-18))):
        dome_ob.rotation_euler = (0.0, 0.0, rz)
        dome_ob.keyframe_insert(data_path="rotation_euler", frame=fr)

    # Hierarchical Articulated Equatorial Telescope (stays inside rotunda when dome roof lifts!)
    crb = Builder()
    crb.cbox(-0.75, 0.0, 0.75, 0.22, 0.35, 1.5, NAVY, 0.03)
    crb.cbox( 0.75, 0.0, 0.75, 0.22, 0.35, 1.5, NAVY, 0.03)
    crb.cbox( 0.0,  0.0, 0.12, 1.75, 0.55, 0.24, GOLD, 0.03)
    cradle = crb.build_mesh("Obs_Telescope_Cradle", coll)
    cradle.parent = ob
    cradle.location = (cx, cy, cz + 2.35)
    avalon_paint([cradle], tag="ScopeCradle", emissive_hexes=wk.kit.EMISSIVE + (CYAN_GLOW,))

    tb = Builder()
    # Optical Tube aiming along -Y/UP before pitch rotation
    tb.lathe([(-1.4, 0.42, 0.42, 0.0, 0.0), (2.8, 0.38, 0.38, 0.0, 0.0)], SAIL, 12)
    tb.lathe([( 2.8, 0.44, 0.44, 0.0, 0.0), (3.15, 0.44, 0.44, 0.0, 0.0)], GOLD, 12)  # dew shield rim
    tb.lathe([(-1.7, 0.16, 0.16, 0.0, 0.0), (-1.4, 0.28, 0.28, 0.0, 0.0)], CHROME, 10)  # eyepiece
    tb.disc(0.0, 0.0, 3.12, 0.36, 0.04, CLEAR_GLASS, "z", 12)  # objective glass lens
    tb.rod((0.46, 0.0, 0.2), (0.46, 0.0, 1.8), 0.08, GOLD, 8)  # brass finder scope
    # Faint Cyan Alignment Laser shooting through shutter!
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
    """Hollow walkable Summit Astrophysics Lab + Mid-Slope Transit House + Working Radio Dish + Space Signals."""
    made = []

    # 1. SUMMIT ASTROPHYSICS & SIGNAL DECODING LAB (`Obs_Astrophysics_Lab` at cx=+11.5, cy=+14.0, Z=12.0)
    pl = Piece("Obs_Astrophysics_Lab", coll)
    rpl = Piece("Obs_Astrophysics_Lab_Roof", coll)
    m, mr = pl.m, rpl.m
    lx, ly, lz, ll, lw, lh = 11.5, 14.0, 12.0, 9.4, 8.2, 3.9
    hl, hw = ll * 0.5, lw * 0.5
    m.box(lx, ly, lz + 0.08, ll + 0.4, lw + 0.4, 0.16, STONE)
    wall_pierced(m, (lx - hl, ly - hw), (lx + hl, ly - hw), lz + 0.16, lh - 0.16, 0.24, CREAM,
                 [{"kind": "door", "s": -1.8, "w": 1.45, "z0": 0.0, "z1": 2.45, "hinge_open": 75.0, "door_col": TEAL},
                  {"kind": "window", "s": 1.8, "w": 2.8, "z0": 0.9, "z1": 2.6}],
                 trim_col=STONE, mul_col=INK, glass_col=CLEAR_GLASS)
    wall_pierced(m, (lx + hl, ly - hw), (lx + hl, ly + hw), lz + 0.16, lh - 0.16, 0.24, CREAM,
                 [{"kind": "window", "s": 0.0, "w": 2.8, "z0": 0.9, "z1": 2.6}],
                 trim_col=STONE, mul_col=INK, glass_col=CLEAR_GLASS)
    wall_pierced(m, (lx + hl, ly + hw), (lx - hl, ly + hw), lz + 0.16, lh - 0.16, 0.24, CREAM,
                 [{"kind": "window", "s": 0.0, "w": 2.8, "z0": 0.9, "z1": 2.6}],
                 trim_col=STONE, mul_col=INK, glass_col=CLEAR_GLASS)
    wall_pierced(m, (lx - hl, ly + hw), (lx - hl, ly - hw), lz + 0.16, lh - 0.16, 0.24, CREAM,
                 [{"kind": "window", "s": 0.0, "w": 2.4, "z0": 0.9, "z1": 2.6}],
                 trim_col=STONE, mul_col=INK, glass_col=CLEAR_GLASS)
    build_quoins(m, lx, ly, ll, lw, lz + 0.16, lh - 0.16, col1=TEAL, col2=INK)
    # Interior Signal Decoding Consoles, Cyan Oscilloscopes, Holo Star Table & Server Racks!
    m.cbox(lx, ly, lz + 0.65, 2.2, 1.4, 0.88, COAL, 0.04)  # illuminated galaxy holo table
    m.box(lx, ly, lz + 1.12, 1.8, 1.0, 0.04, CYAN_GLOW)
    m.ball(lx, ly, lz + 1.42, 0.22, LAMPGLOW, 8, 5)
    m.box(lx + 2.8, ly + 2.2, lz + 1.25, 2.2, 0.75, 2.2, COAL)  # spectrometer telemetry bank
    m.box(lx + 2.8, ly + 1.82, lz + 1.45, 1.75, 0.04, 0.9, CYAN_GLOW)
    furn_desk_and_chair(m, lx - 2.2, ly + 2.2, lz + 0.16, col_desk=TEAK, has_monitor=True, rot_z=0.0)
    build_signboard_3d(pl, "SIGNAL DECODING LAB", lx, ly - hw - 0.14, lz + 3.4, 5.4, h=0.52,
                       bg=TEAL, trim=CYAN_GLOW, ink=CREAM, facing="-y")
    build_cornice(mr, lx, ly, lz + lh + 0.06, ll + 0.2, lw + 0.2, col=STONE, cap_col=INK)
    mr.box(lx, ly, lz + lh + 0.26, ll + 0.3, lw + 0.3, 0.20, SLATE)
    # Roof Receiver Telemetry Mast catching beams from the Deep-Space Anomaly!
    mr.rod((lx + 2.2, ly, lz + lh + 0.35), (lx + 2.2, ly, lz + lh + 2.4), 0.10, CHROME, 8)
    mr.ball(lx + 2.2, ly, lz + lh + 2.55, 0.22, CYAN_GLOW, 8, 5)

    ob_l = pl.done(); ro_l = rpl.done(); ro_l.parent = ob_l
    avalon_paint(family(ob_l), tag="AstroLab", emissive_hexes=wk.kit.EMISSIVE + (CYAN_GLOW, PLASMA_PURPLE, FIRE_GLOW))
    made.append(ob_l)

    # 2. MID-SLOPE SOLAR & MERIDIAN TRANSIT STATION (`Obs_Transit_Station` at cx=+10.0, cy=-4.5, Z=5.2)
    pt = Piece("Obs_Transit_Station", coll)
    rpt = Piece("Obs_Transit_Station_Roof", coll)
    m, mr = pt.m, rpt.m
    tx, ty, tz, tl, tw, th = 10.0, -4.5, 5.2, 8.2, 7.2, 3.6
    thl, thw = tl * 0.5, tw * 0.5
    m.box(tx, ty, tz + 0.08, tl + 0.4, tw + 0.4, 0.16, STONE)
    wall_pierced(m, (tx - thl, ty - thw), (tx + thl, ty - thw), tz + 0.16, th - 0.16, 0.22, SAIL,
                 [{"kind": "door", "s": -1.5, "w": 1.4, "z0": 0.0, "z1": 2.35, "hinge_open": 75.0, "door_col": ORANGE},
                  {"kind": "window", "s": 1.6, "w": 2.4, "z0": 0.9, "z1": 2.5}],
                 trim_col=TEAK, mul_col=INK, glass_col=CLEAR_GLASS)
    wall_pierced(m, (tx + thl, ty - thw), (tx + thl, ty + thw), tz + 0.16, th - 0.16, 0.22, SAIL,
                 [{"kind": "window", "s": 0.0, "w": 2.4, "z0": 0.9, "z1": 2.5}], trim_col=TEAK, mul_col=INK, glass_col=CLEAR_GLASS)
    wall_pierced(m, (tx + thl, ty + thw), (tx - thl, ty + thw), tz + 0.16, th - 0.16, 0.22, SAIL,
                 [{"kind": "window", "s": 0.0, "w": 2.4, "z0": 0.9, "z1": 2.5}], trim_col=TEAK, mul_col=INK, glass_col=CLEAR_GLASS)
    wall_pierced(m, (tx - thl, ty + thw), (tx - thl, ty - thw), tz + 0.16, th - 0.16, 0.22, SAIL, [], trim_col=TEAK)
    # Motorized Transit Telescope Pier + Solar Spectrograph inside!
    m.lathe([(tz + 0.16, 0.65, 0.65, ty, tx), (tz + 1.55, 0.45, 0.45, ty, tx)], STONE, 10)
    m.box(tx, ty, tz + 1.85, 0.35, 2.2, 0.35, GOLD, tilt_x=radians(42))
    furn_desk_and_chair(m, tx - 2.0, ty + 1.6, tz + 0.16, col_desk=TEAK, has_monitor=True, rot_z=0.0)
    build_signboard_3d(pt, "SOLAR TRANSIT STATION", tx, ty - thw - 0.14, tz + 3.1, 5.2, h=0.48,
                       bg=NAVY, trim=GOLD, ink=GOLD, facing="-y")
    build_cornice(mr, tx, ty, tz + th + 0.06, tl + 0.2, tw + 0.2, col=TEAK, cap_col=INK)
    mr.box(tx, ty, tz + th + 0.26, tl + 0.3, tw + 0.3, 0.18, COPPER)
    ob_t = pt.done(); ro_t = rpt.done(); ro_t.parent = ob_t
    avalon_paint(family(ob_t), tag="TransitStation", emissive_hexes=wk.kit.EMISSIVE + (CYAN_GLOW,))
    made.append(ob_t)

    # 3. DEEP-SPACE RADIO TELESCOPE ARRAY (`Obs_RadioDish_Pedestal` + animated `Obs_RadioDish_Reflector`) at (+23.0, +11.5, 12.0)
    rx, ry, rz = 23.0, 11.5, 12.0
    pb = Piece("Obs_RadioDish_Pedestal", coll)
    m = pb.m
    m.lathe([(rz, 2.6, 2.6, ry, rx), (rz + 3.6, 1.4, 1.4, ry, rx)], STONE, 12)
    m.cbox(rx, ry, rz + 4.1, 2.4, 1.8, 1.0, NAVY, 0.05)
    build_signboard_3d(pb, "DEEP SPACE RX-01", rx, ry - 2.22, rz + 1.5, 3.8, h=0.46,
                       bg=COAL, trim=CYAN_GLOW, ink=CYAN_GLOW, facing="-y")
    ob_ped = pb.done()
    avalon_paint(family(ob_ped), tag="RadioPed", emissive_hexes=wk.kit.EMISSIVE + (CYAN_GLOW,))
    made.append(ob_ped)

    db = Builder()
    # Steerable 8.2m Parabolic Dish Reflector + tripod feedhorn + signal glow
    db.lathe([
        (0.0, 0.9, 0.9, 0.0, 0.0),
        (0.45, 2.2, 2.2, 0.0, 0.0),
        (1.05, 3.4, 3.4, 0.0, 0.0),
        (1.65, 4.1, 4.1, 0.0, 0.0),
    ], SAIL, 16)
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

    # 4. MYSTERIOUS SIGNALS FROM SPACE (`Obs_Mysterious_Signal_Anomaly`) hovering above Dish & Lab!
    sb = Builder()
    # Inner pulsing crystalline alien signal core + 3 orthogonal concentric harmonic wave rings!
    sb.cone(0.0, 0.0, 0.0, 0.95, 0.02, 1.35, PLASMA_PURPLE, n=6)
    sb.cone(0.0, 0.0, 0.0, 0.95, 0.02, -1.35, CYAN_GLOW, n=6)
    for r_ring, ang_t, rcol in ((2.1, 20, CYAN_GLOW), (3.1, -35, PLASMA_PURPLE), (4.0, 58, LAMPGLOW)):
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
    # Encoded Signal Beam streaming down into Dish Feedhorn (+3.5, 0, -5.8) and Decoding Lab Roof (-5.8, +2.5, -7.5)!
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
    made.extend([sig])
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
        for ob in bpy.data.objects:
            if ob.name.endswith("_Roof") or ob.name == "Obs_Dome_Turret":
                ob.hide_render = True
        shoot("observatory_interiors_cutaway.png", (6.0, -16.0, 32.0), (6.0, 12.5, 12.2), 28, (1600, 860))


if __name__ == "__main__":
    main()
