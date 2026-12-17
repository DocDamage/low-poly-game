"""Avalon-style Renaissance Castle Hotel: Banquet Hall, Secret Passages, Tournaments & Guest Suites (Blender 5.3).

Exports:
  RenaissanceCastleHotel_Keep_And_Lists.blend
  RenaissanceCastleHotel_Keep_And_Lists.glb
Renders:
  castle_overview.png
  castle_interiors_banquet_suites.png
  castle_secret_and_joust.png
"""

import math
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
    STONE, STRAW, TEAK, TEAL, TIRE, TRIM, WATER_DEEP, WATER_SURFACE, Builder,
    Piece, avalon_paint, build_awning_strip, build_cornice, build_ocean_sheet,
    build_signboard_3d, clean_export_glb, family, fresh, furn_bar_counter,
    furn_barrel, furn_bed, furn_desk_and_chair, furn_staircase,
    furn_table_and_stools, wall_pierced,
)
from build_castle_cast import build_warhorse_with_knight

HERE = wk.kit.HERE = HERE_DIR


def build_moat_and_gatehouse(coll):
    """Stone keep courtyard, continuous translucent moat over recessed bed, South drawbridge & East joust bridge."""
    p = Piece("Castle_Walls_Gatehouse", coll)
    m = p.m

    # Outer lawn & subterranean dark moat bed
    m.box(0.0, 0.0, -0.75, 86.0, 68.0, 0.40, WATER_DEEP)
    # West, North & South green castle lawns framing the moat island
    m.box(-31.0,  0.0, -0.08, 22.0, 66.0, 0.35, LEAF)
    m.box(  0.0, 26.5, -0.08, 44.0, 15.0, 0.35, LEAF)
    m.box(  0.0,-26.5, -0.08, 44.0, 15.0, 0.35, LEAF)
    # East Tournament Grounds Lawn (right of East moat!)
    m.box( 31.3,  0.0, -0.05, 24.0, 66.0, 0.40, LEAF)
    # Cobblestone Island Keep Courtyard surrounded by moat (-15..+15, -14..+14)
    m.box(0.0, 0.0, -0.25, 30.0, 28.0, 0.50, SEAL)
    # Submerged stone pilings visible beneath translucent WATER_SURFACE
    for px in (-15.8, 15.8):
        for py in range(-14, 15, 4):
            m.box(px, py, -0.42, 0.85, 0.85, 0.72, STONE)
    for py in (-14.8, 14.8):
        for px in range(-14, 15, 4):
            m.box(px, py, -0.42, 0.85, 0.85, 0.72, STONE)

    # Outer Crenellated Limestone Curtain Walls + 4 Corner Turrets (opening at South Gate & East Arch)
    def crenels(p_x0, p_y0, p_x1, p_y1, count, z0=4.2):
        for i in range(count):
            t = (i + 0.5) / count
            cx = p_x0 + (p_x1 - p_x0) * t
            cy = p_y0 + (p_y1 - p_y0) * t
            m.box(cx, cy, z0 + 0.42, 0.95, 0.95, 0.84, STONE)

    # North curtain wall
    wall_pierced(m, (13.6, 13.4), (-13.6, 13.4), 0.0, 4.2, 0.85, SAND, [], trim_col=STONE)
    crenels(-13.0, 13.4, 13.0, 13.4, 12)
    # West curtain wall
    wall_pierced(m, (-13.6, 13.4), (-13.6, -13.4), 0.0, 4.2, 0.85, SAND, [], trim_col=STONE)
    crenels(-13.6, -13.0, -13.6, 13.0, 12)
    # East curtain wall w/ arched gateway out to Jousting Lists
    wall_pierced(m, (13.6, -13.4), (13.6, 13.4), 0.0, 4.2, 0.85, SAND,
                 [{"kind": "door", "s": 0.0, "w": 3.4, "z0": 0.0, "z1": 3.3, "hinge_open": 80.0, "door_col": TEAK}],
                 trim_col=STONE)
    crenels(13.6, -13.0, 13.6, 13.0, 12)
    # South curtain wall w/ wide Drawbridge Gatehouse portal
    wall_pierced(m, (-13.6, -13.4), (-4.0, -13.4), 0.0, 4.2, 0.85, SAND, [], trim_col=STONE)
    wall_pierced(m, ( 4.0, -13.4), (13.6, -13.4), 0.0, 4.2, 0.85, SAND, [], trim_col=STONE)

    # Twin Portcullis Gatehouse Towers (x = +/-3.2, y = -13.6) + Royal Signboard
    for gx in (-3.2, 3.2):
        m.box(gx, -13.6, 3.4, 2.8, 2.8, 6.8, SAND)
        for ci in range(4):
            a = ci * tau / 4
            m.box(gx + 1.05 * cos(a), -13.6 + 1.05 * sin(a), 7.1, 0.65, 0.65, 0.65, STONE)
        m.cone(gx, -13.6, 7.2, 1.85, 0.05, 3.2, RUST_RED, n=8)
        m.ball(gx, -13.6, 10.55, 0.22, GOLD, 8, 5)
    m.box(0.0, -13.6, 4.8, 4.4, 2.2, 2.2, SAND)
    # Raised iron portcullis bars
    for px in (-1.4, -0.7, 0.0, 0.7, 1.4):
        m.rod((px, -14.1, 2.9), (px, -14.1, 4.3), 0.06, INK, 6)
    m.box(0.0, -14.1, 3.4, 3.4, 0.08, 0.10, INK)
    build_signboard_3d(p, "HOTEL ROYAL AVALON", 0.0, -14.75, 5.1, 6.0, h=0.72, bg=NAVY, trim=GOLD, ink=GOLD, facing="-y")

    # 4 Corner Battlement Turrets
    for tx, ty in ((-13.8, 13.6), (13.8, 13.6), (-13.8, -13.6), (13.8, -13.6)):
        m.lathe([(0.0, 2.1, 2.1, ty, tx), (7.0, 2.0, 2.0, ty, tx)], SAND, 10)
        m.lathe([(7.0, 2.3, 2.3, ty, tx), (7.7, 2.3, 2.3, ty, tx)], STONE, 10)
        m.cone(tx, ty, 7.7, 2.45, 0.05, 3.8, RUST_RED, n=10)
        m.ball(tx, ty, 11.65, 0.24, GOLD, 8, 5)

    # South Drawbridge spanning the South Moat (-14.2 -> -20.0) & Timber East Tournament Bridge (+14.2 -> +19.2)
    m.box(0.0, -17.2, 0.08, 4.2, 6.2, 0.22, TEAK)
    for rx in (-2.0, 2.0):
        m.rod((rx, -14.4, 3.8), (rx, -19.8, 0.2), 0.055, CHROME, 6)  # hoist chains
    m.box(0.0, -22.5, 0.0, 5.2, 5.2, 0.15, STONE)  # welcome carriage approach
    m.box(16.8, 0.0, 0.08, 5.6, 3.8, 0.22, TEAK)  # East jousting list footbridge
    for ry in (-1.85, 1.85):
        m.box(16.8, ry, 0.62, 5.6, 0.14, 0.12, GOLD)

    ob = p.done()
    avalon_paint(family(ob), tag="CastleWalls")

    # Translucent glossy Moat Water surrounding the central castle island!
    # Built as 4 joined moat channels at z_water = -0.18 so island & approach lawns sit cleanly above water.
    for wname, cx, cy, ww, wd in (
        ("Castle_MoatWater_South",  0.0, -17.2, 41.0,  6.2),
        ("Castle_MoatWater_North",  0.0,  17.2, 41.0,  6.2),
        ("Castle_MoatWater_West", -17.6,  0.0,  6.2, 34.4),
        ("Castle_MoatWater_East",  16.8,  0.0,  5.0, 34.4),
    ):
        mw = build_ocean_sheet(wname, coll, ww, wd, z_water=-0.18, nx=18, ny=12, amp=0.022, tag=wname)
        mw.location = (cx, cy, 0.0)
    return ob


def build_banquet_hall_and_suites(coll):
    """Hollow walkable West Grand Banquet Hall + East 2-Story Hotel Guest Suites w/ *_Roof cutaways."""
    made = []

    # 1. WEST WING: GRAND BANQUET HALL (`Castle_Banquet_Hall`, cx=-6.8, cy=3.8, L=10.4, Wd=12.6, H=5.2)
    pb = Piece("Castle_Banquet_Hall", coll)
    rpb = Piece("Castle_Banquet_Hall_Roof", coll)
    m, mr = pb.m, rpb.m
    bx, by, bl, bw, bh = -6.8, 3.8, 10.4, 12.6, 5.2
    hl, hw = bl * 0.5, bw * 0.5
    m.box(bx, by, 0.08, bl + 0.4, bw + 0.4, 0.16, STONE)
    m.box(bx, by, 0.17, bl - 0.6, bw - 0.6, 0.04, RUST_RED)  # crimson banquet hall carpet

    # East wall facing central courtyard (+X) w/ wide double banquet doors & Gothic stained glass
    wall_pierced(m, (bx + hl, by - hw), (bx + hl, by + hw), 0.16, bh - 0.16, 0.34, SAND,
                 [{"kind": "door", "s": -3.2, "w": 1.9, "z0": 0.0, "z1": 2.9, "hinge_open": 75.0, "door_col": TEAK},
                  {"kind": "window", "s": 0.8, "w": 2.2, "z0": 1.2, "z1": 3.8},
                  {"kind": "window", "s": 4.0, "w": 2.2, "z0": 1.2, "z1": 3.8}],
                 trim_col=STONE, mul_col=INK, glass_col=CLEAR_GLASS)
    # West & South walls w/ tall Gothic windows
    wall_pierced(m, (bx - hl, by + hw), (bx - hl, by - hw), 0.16, bh - 0.16, 0.34, SAND,
                 [{"kind": "window", "s": -2.4, "w": 2.2, "z0": 1.2, "z1": 3.8},
                  {"kind": "window", "s":  2.4, "w": 2.2, "z0": 1.2, "z1": 3.8}],
                 trim_col=STONE, mul_col=INK, glass_col=CLEAR_GLASS)
    wall_pierced(m, (bx - hl, by - hw), (bx + hl, by - hw), 0.16, bh - 0.16, 0.34, SAND,
                 [{"kind": "window", "s": 0.0, "w": 2.6, "z0": 1.2, "z1": 3.8}],
                 trim_col=STONE, mul_col=INK, glass_col=CLEAR_GLASS)
    # North wall houses the Grand Hearth Fireplace + HIDDEN SWUNG TAPESTRY SECRET DOOR!
    wall_pierced(m, (bx + hl, by + hw), (bx - hl, by + hw), 0.16, bh - 0.16, 0.34, SAND,
                 [{"kind": "door", "s": 2.8, "w": 1.45, "z0": 0.0, "z1": 2.45, "hinge_open": 78.0, "door_col": RUST_RED}],
                 trim_col=STONE, mul_col=INK, glass_col=CLEAR_GLASS)

    # Grand Stone Hearth & Glowing Fire (North Wall Center-West)
    m.cbox(bx - 1.2, by + hw - 0.55, 1.35, 3.2, 0.95, 2.4, STONE, 0.04)
    m.cbox(bx - 1.2, by + hw - 0.52, 2.65, 3.6, 1.10, 0.28, TEAK, 0.03)
    m.ball(bx - 1.2, by + hw - 0.65, 0.62, 0.42, FIRE_GLOW, 7, 5)
    # Raised Royal High-Table Dais + Long Oak Banquet Feast Tables & Benches
    m.box(bx - 0.2, by + 3.2, 0.28, 6.2, 2.0, 0.24, TEAK)
    furn_table_and_stools(m, bx - 0.2, by + 3.2, 0.40, top_col=CREAM, stool_col=GOLD, n_stools=4)
    for fy in (-2.4, 0.4):
        m.box(bx - 0.4, by + fy, 0.88, 5.2, 1.25, 0.14, TEAK)
        m.box(bx - 0.4, by + fy, 0.48, 4.4, 0.32, 0.68, TEAK)
        for dx in (-1.8, -0.6, 0.6, 1.8):
            m.lathe([(0.0, 0.08, 0.08, by + fy, bx - 0.4 + dx),
                     (0.22, 0.11, 0.11, by + fy, bx - 0.4 + dx)], GOLD, 8)  # golden goblets
        for side_y in (-1.05, 1.05):
            m.box(bx - 0.4, by + fy + side_y, 0.48, 5.0, 0.42, 0.12, TEAK)
    # Overhead Iron Candelabra Chandeliers (parented inside *_Roof so clear when cut away!)
    for cy_c in (by - 2.0, by + 2.2):
        mr.rod((bx, cy_c, bh - 0.1), (bx, cy_c, bh - 1.2), 0.06, INK, 6)
        mr.lathe([(bh - 1.3, 1.15, 1.15, cy_c, bx), (bh - 1.15, 1.15, 1.15, cy_c, bx)], GOLD, 12)
        for k in range(6):
            a = k * tau / 6
            mr.ball(bx + 1.05 * cos(a), cy_c + 1.05 * sin(a), bh - 1.05, 0.11, LAMPGLOW, 6, 4)

    build_signboard_3d(pb, "GRAND BANQUET HALL", bx, by - hw - 0.16, 4.4, 5.8, h=0.58,
                       bg=RUST_RED, trim=GOLD, ink=CREAM, facing="-y")
    # Pitched Peaked Slate Roof (tilt_y>0 dips +X down / lifts -X -> wait: -X slope needs +26 or -26?
    # Since previous -26 on -X and +26 on +X made a V-valley, flipping both (+26 on -X, -26 on +X) makes a peaked gable A-frame!)
    mr.box(bx - bl * 0.25, by, bh + 1.15, bl * 0.56, bw + 0.6, 0.28, SLATE, tilt_y=radians(26))
    mr.box(bx + bl * 0.25, by, bh + 1.15, bl * 0.56, bw + 0.6, 0.28, SLATE, tilt_y=radians(-26))
    mr.box(bx, by, bh + 0.05, bl + 0.3, bw + 0.3, 0.22, STONE)

    ob_b = pb.done(); ro_b = rpb.done(); ro_b.parent = ob_b
    avalon_paint(family(ob_b), tag="Banquet")
    made.append(ob_b)

    # 2. EAST WING: 2-STORY HOTEL RECEPTION & FUNCTIONAL GUEST SUITES (`Castle_Guest_Suites`, cx=+6.8, cy=3.2, L=10.0, Wd=12.8, H=6.8)
    ps = Piece("Castle_Guest_Suites", coll)
    rps = Piece("Castle_Guest_Suites_Roof", coll)
    m, mr = ps.m, rps.m
    sx, sy, sl, sw, sh = 6.8, 3.2, 10.0, 12.8, 6.8
    shl, shw = sl * 0.5, sw * 0.5
    m.box(sx, sy, 0.08, sl + 0.4, sw + 0.4, 0.16, STONE)
    # 2nd Floor Walkable Mezzanine Slab (North/East Suite Gallery, leaving South Lobby Atrium double-height!)
    m.box(sx, sy + 2.2, 3.35, sl - 0.3, sw - 4.8, 0.20, TEAK)

    # West facade facing courtyard (-X)
    wall_pierced(m, (sx - shl, sy + shw), (sx - shl, sy - shw), 0.16, sh - 0.16, 0.32, CREAM,
                 [{"kind": "door", "s": -3.2, "w": 1.75, "z0": 0.0, "z1": 2.65, "hinge_open": 75.0, "door_col": NAVY},
                  {"kind": "window", "s":  0.6, "w": 2.2, "z0": 1.0, "z1": 2.6},
                  {"kind": "window", "s":  3.6, "w": 2.2, "z0": 4.2, "z1": 5.8}],
                 trim_col=STONE, mul_col=INK, glass_col=CLEAR_GLASS)
    # East & South walls w/ staggered non-overlapping multi-story guest suite windows!
    wall_pierced(m, (sx + shl, sy - shw), (sx + shl, sy + shw), 0.16, sh - 0.16, 0.32, CREAM,
                 [{"kind": "window", "s": -2.4, "w": 2.2, "z0": 1.0, "z1": 2.6},
                  {"kind": "window", "s":  2.4, "w": 2.2, "z0": 4.2, "z1": 5.8}],
                 trim_col=STONE, mul_col=INK, glass_col=CLEAR_GLASS)
    wall_pierced(m, (sx - shl, sy - shw), (sx + shl, sy - shw), 0.16, sh - 0.16, 0.32, CREAM,
                 [{"kind": "window", "s": -2.0, "w": 2.2, "z0": 1.0, "z1": 2.6},
                  {"kind": "window", "s":  2.0, "w": 2.2, "z0": 4.2, "z1": 5.8}],
                 trim_col=STONE, mul_col=INK, glass_col=CLEAR_GLASS)
    # North wall houses the HIDDEN SLIDING WARDROBE DOOR connecting from the Secret Passage!
    wall_pierced(m, (sx + shl, sy + shw), (sx - shl, sy + shw), 0.16, sh - 0.16, 0.32, CREAM,
                 [{"kind": "door", "s": -1.8, "w": 1.4, "z0": 0.0, "z1": 2.4, "hinge_open": 75.0, "door_col": TEAK}],
                 trim_col=STONE, mul_col=INK, glass_col=CLEAR_GLASS)

    # Interior Suite Partition Wall (splits 2nd Floor into Suite 201 Rose & Suite 202 Emerald, & Ground Suite 101 Royal!)
    wall_pierced(m, (sx - shl + 0.3, sy + 2.2), (sx + shl - 0.3, sy + 2.2), 3.45, 3.1, 0.20, CREAM,
                 [{"kind": "door", "s": -2.4, "w": 1.25, "z0": 0.0, "z1": 2.25, "hinge_open": 75.0, "door_col": TEAK},
                  {"kind": "door", "s":  2.4, "w": 1.25, "z0": 0.0, "z1": 2.25, "hinge_open": 75.0, "door_col": TEAK}],
                 trim_col=GOLD)

    # Ground Lobby Marble Reception Desk, Brass Luggage Cart & Grand Staircase up to Level 2 Suites!
    furn_bar_counter(m, sx + 1.8, sy - 3.6, 0.16, length=3.8, col_body=NAVY, col_top=CREAM, rot_z=pi * 0.5)
    m.cbox(sx - 2.2, sy - 4.4, 0.24, 1.35, 0.85, 0.14, GOLD, 0.02)  # luggage trolley base
    m.rod((sx - 2.7, sy - 4.4, 0.25), (sx - 2.7, sy - 4.4, 1.65), 0.04, GOLD, 6)
    m.rod((sx - 1.7, sy - 4.4, 0.25), (sx - 1.7, sy - 4.4, 1.65), 0.04, GOLD, 6)
    m.rod((sx - 2.7, sy - 4.4, 1.65), (sx - 1.7, sy - 4.4, 1.65), 0.04, GOLD, 6)
    furn_staircase(m, (sx - 3.2, sy - 2.2), (sx - 3.2, sy + 0.2), 0.16, 3.45, width=1.6, col_step=STONE, col_rail=GOLD)

    # Ground Guest Suite 101 (North Ground Bay) + 2nd Floor Canopy Four-Poster Royal Suites!
    furn_bed(m, sx + 2.4, sy + 4.0, 0.16, col_frame=TEAK, col_blanket=NAVY)
    furn_desk_and_chair(m, sx - 1.8, sy + 4.2, 0.16, col_desk=TEAK, has_monitor=False, rot_z=pi)
    furn_bed(m, sx - 2.4, sy + 4.2, 3.45, col_frame=GOLD, col_blanket=RUST_RED)
    furn_bed(m, sx + 2.4, sy + 4.2, 3.45, col_frame=TEAK, col_blanket=IRONGREEN)
    # Four-poster canopy posts & royal velvet drapes on Suite 201!
    for px in (sx - 3.4, sx - 1.4):
        for py in (sy + 3.2, sy + 5.2):
            m.rod((px, py, 3.45), (px, py, 5.55), 0.06, GOLD, 6)
    m.box(sx - 2.4, sy + 4.2, 5.60, 2.2, 2.2, 0.14, RUST_RED)
    furn_desk_and_chair(m, sx + 2.4, sy + 0.2, 3.45, col_desk=TEAK, has_monitor=False, rot_z=0.0)

    build_signboard_3d(ps, "ROYAL GUEST SUITES", sx, sy - shw - 0.16, 6.2, 5.8, h=0.58,
                       bg=NAVY, trim=GOLD, ink=CREAM, facing="-y")
    mr.box(sx - sl * 0.25, sy, sh + 1.10, sl * 0.56, sw + 0.6, 0.28, IRONGREEN, tilt_y=radians(24))
    mr.box(sx + sl * 0.25, sy, sh + 1.10, sl * 0.56, sw + 0.6, 0.28, IRONGREEN, tilt_y=radians(-24))
    mr.box(sx, sy, sh + 0.05, sl + 0.3, sw + 0.3, 0.22, STONE)

    ob_s = ps.done(); ro_s = rps.done(); ro_s.parent = ob_s
    avalon_paint(family(ob_s), tag="Suites")
    made.append(ob_s)
    return made


def build_secret_passage_and_joust(coll):
    """Candlelit Secret Stone Passage & Armory Vault connecting Banquet Hall & Suites + East Jousting Lists."""
    made = []

    # 1. NORTH SECRET PASSAGE & HIDDEN TREASURE/ARMORY VAULT (`Castle_Secret_Passages`, y=+11.4, x=-9..+9)
    pp = Piece("Castle_Secret_Passages", coll)
    rpp = Piece("Castle_Secret_Passages_Roof", coll)
    m, mr = pp.m, rpp.m
    m.box(0.0, 11.4, 0.08, 18.6, 2.8, 0.16, SEAL)
    # Stone passage enclosing walls w/ doorway exits to Banquet Hall (-4.0) & Guest Suites (+5.0)
    wall_pierced(m, (-9.0, 10.1), (9.0, 10.1), 0.16, 2.9, 0.24, STONE,
                 [{"kind": "door", "s": -4.0, "w": 1.45, "z0": 0.0, "z1": 2.4, "hinge_open": 75.0, "door_col": RUST_RED},
                  {"kind": "door", "s":  5.0, "w": 1.45, "z0": 0.0, "z1": 2.4, "hinge_open": 75.0, "door_col": TEAK}],
                 trim_col=COAL)
    wall_pierced(m, ( 9.0, 12.7), (-9.0, 12.7), 0.16, 2.9, 0.24, STONE, [], trim_col=COAL)
    # Glowing wall sconces + Secret Knight Armory Rack + Gold Bullion Chests & Wine Barrels!
    for lx in (-7.2, -1.2, 2.2, 7.2):
        m.rod((lx, 12.45, 1.85), (lx, 12.25, 1.95), 0.04, INK, 6)
        m.ball(lx, 12.22, 2.08, 0.13, FIRE_GLOW, 6, 4)
    m.cbox(0.0, 11.8, 0.56, 1.5, 0.9, 0.78, TEAK, 0.04)  # treasure chest
    m.cbox(0.0, 11.8, 0.96, 1.35, 0.75, 0.14, GOLD, 0.02)
    furn_barrel(m, -1.6, 11.8, 0.16, r=0.34, h=0.88, col=TEAK)
    furn_barrel(m,  1.6, 11.8, 0.16, r=0.34, h=0.88, col=TEAK)
    # Hidden Armory Shield & Sword Rack inside Secret Passage
    m.box(-6.8, 12.1, 1.25, 1.8, 0.25, 1.8, TEAK)
    for swx in (-7.3, -6.8, -6.3):
        m.box(swx, 11.95, 1.35, 0.08, 0.06, 1.15, CHROME)
    pp.t.text("SECRET PASSAGE & TREASURE VAULT", 0.0, 11.4, 2.85, 0.30, GOLD, "-y", fit=11.0)
    mr.box(0.0, 11.4, 3.16, 18.8, 3.0, 0.20, STONE)

    ob_p = pp.done(); ro_p = rpp.done(); ro_p.parent = ob_p
    avalon_paint(family(ob_p), tag="SecretPassage")
    made.append(ob_p)

    # 2. EAST TOURNAMENT JOUSTING LISTS (`Castle_Tournament_Lists`, cx=+28.0, cy=0.0)
    pt = Piece("Castle_Tournament_Lists", coll)
    mt = pt.m
    jx, jy = 28.0, 0.0
    # Sandy Jousting Tilt Track (-11..+11 along Y -> 22m run, 9m wide)
    mt.cbox(jx, jy, 0.14, 9.2, 23.0, 0.14, SAND, 0.04)
    # Painted Center Tilt Barrier Rail dividing the two Knight lanes!
    mt.box(jx, jy, 0.72, 0.24, 18.5, 1.10, CREAM)
    mt.box(jx, jy, 1.30, 0.30, 18.6, 0.12, GOLD)
    for py in range(-9, 10, 3):
        mt.box(jx, py, 0.65, 0.34, 0.34, 1.35, TEAK)
    # Outer spectator list fences along West & East edges
    for fx in (jx - 4.8, jx + 4.8):
        mt.box(fx, jy, 0.72, 0.16, 22.0, 0.95, TEAK)

    # Royal Tournament Viewing Box Canopy (West side of lists, facing East!)
    mt.box(jx - 6.6, jy, 0.36, 3.4, 7.6, 0.56, STONE)
    for rx in (jx - 8.0, jx - 5.2):
        for ry in (-3.4, 3.4):
            mt.rod((rx, ry, 0.64), (rx, ry, 3.55), 0.08, GOLD, 6)
    mt.box(jx - 6.6, jy, 3.72, 3.8, 8.0, 0.25, RUST_RED)
    mt.box(jx - 6.6, jy, 3.92, 4.0, 8.2, 0.18, GOLD)
    for cy_s in (-2.0, 0.0, 2.0):
        mt.cbox(jx - 6.8, cy_s, 1.05, 0.9, 1.2, 0.85, PLUM, 0.04)  # velvet royal thrones

    # North & South Striped Jouster Pavilions (`Pavilion_Crimson` North + `Pavilion_Azure` South)
    for py_t, tcol, ttrim, lbl in ((14.2, RUST_RED, GOLD, "CRIMSON CHAMPION"),
                                   (-14.2, NAVY, CREAM, "AZURE CHALLENGER")):
        mt.lathe([(0.15, 2.4, 2.4, py_t, jx), (2.2, 2.4, 2.4, py_t, jx)], tcol, 10)
        mt.cone(jx, py_t, 2.2, 2.6, 0.05, 3.0, ttrim, n=10)
        mt.rod((jx, py_t, 5.15), (jx, py_t, 6.4), 0.05, GOLD, 6)
        mt.box(jx + 0.55, py_t, 5.95, 1.10, 0.06, 0.58, tcol)
        pt.t.text(lbl, jx, py_t - 2.55 if py_t < 0 else py_t + 2.55, 1.95, 0.28, GOLD,
                  "-y" if py_t < 0 else "+y", fit=4.4)

    # Archery Targets & Spinning Wooden Joust Quintain (SE corner of lists)
    mt.rod((jx + 7.2, -7.0, 0.15), (jx + 7.2, -7.0, 2.4), 0.08, TEAK, 6)
    mt.box(jx + 7.2, -7.0, 2.05, 1.6, 0.14, 0.14, TEAK)
    mt.cbox(jx + 6.5, -7.0, 2.05, 0.52, 0.52, 0.64, RED, 0.03)  # shield target
    for ay in (-1.5, 1.5):
        mt.disc(jx + 7.8, ay, 1.45, 0.72, 0.14, STRAW, "x", 12)
        mt.disc(jx + 7.72, ay, 1.45, 0.45, 0.04, RED, "x", 12)
        mt.disc(jx + 7.70, ay, 1.45, 0.18, 0.04, GOLD, "x", 12)

    mt.rod((jx - 3.0, -11.4, 0.15), (jx - 3.0, -11.4, 3.25), 0.12, TEAK, 6)
    mt.rod((jx + 3.0, -11.4, 0.15), (jx + 3.0, -11.4, 3.25), 0.12, TEAK, 6)
    build_signboard_3d(pt, "ROYAL JOUSTING LISTS", jx, -11.4, 3.1, 6.2, h=0.58, bg=RUST_RED, trim=GOLD, ink=GOLD, facing="-y")
    ob_t = pt.done()
    avalon_paint(family(ob_t), tag="Tournament")
    made.append(ob_t)

    # Place 2 live Mounted Jousting Knights charging each other down opposite sides of the Tilt Rail!
    made.append(build_warhorse_with_knight(
        coll, "Lists_Knight_Crimson", (jx - 1.65, -4.8, 0.21), 0.0, RUST_RED, GOLD, CHROME, MARIGOLD, horse_coat=SAIL))
    made.append(build_warhorse_with_knight(
        coll, "Lists_Knight_Azure", (jx + 1.65, 4.8, 0.21), pi, NAVY, CREAM, STEEL, TEAL, horse_coat=COAL))
    return made


def main():
    coll = fresh("RenaissanceCastleHotel_Keep_And_Lists")
    c_wall = bpy.data.collections.new("Castle_Walls_And_Moat")
    c_int = bpy.data.collections.new("Castle_Banquet_And_Suites")
    c_sec = bpy.data.collections.new("Castle_Secrets_And_Lists")
    for c in (c_wall, c_int, c_sec):
        bpy.context.scene.collection.children.link(c)

    build_moat_and_gatehouse(c_wall)
    build_banquet_hall_and_suites(c_int)
    build_secret_passage_and_joust(c_sec)

    clean_export_glb(HERE / "RenaissanceCastleHotel_Keep_And_Lists.glb")
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "RenaissanceCastleHotel_Keep_And_Lists.blend"), compress=True)
    print(f"Exported {HERE / 'RenaissanceCastleHotel_Keep_And_Lists.blend'} and .glb")

    if "--no-renders" not in sys.argv:
        from avalon1928_kit import stage, shoot
        stage(sun=(48, 0, 145), strength=3.1, sky="b9d2e4", sky_strength=0.82)
        shoot("castle_overview.png", (6.0, -48.0, 32.0), (5.0, 0.0, 2.2), 28, (1600, 860))
        for ob in bpy.data.objects:
            if ob.name.endswith("_Roof"):
                ob.hide_render = True
        shoot("castle_interiors_banquet_suites.png", (0.0, -24.0, 22.0), (0.0, 3.2, 2.0), 30, (1600, 860))
        shoot("castle_secret_and_joust.png", (14.0, -14.5, 31.0), (11.5, 6.0, 1.4), 25, (1600, 860))


if __name__ == "__main__":
    main()
