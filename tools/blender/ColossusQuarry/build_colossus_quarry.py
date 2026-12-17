"""Avalon-style Colossus Quarry: Open-Pit Terraces, Excavators, Underground Mining, Crushers & Conveyors (Blender 5.3).

Matched to WorldBuilder's Avalon craft & industrial benchmarks: banded limestone/ochre quarry benches,
pine-fringed rim meadow, scree talus boulders, rotary blast-hole drill rig, wheel loader, weighbridge
truck scale & boom gate, spare tire/cable yard, diesel depot, checkered wainscoting service bay & control booth,
cutaway Underground Drift & Hoist Shaft, animated Crusher Drums, Overland Conveyors & live crew.

Exports:
  ColossusQuarry_Pit_Crushers_Mines.blend
  ColossusQuarry_Pit_Crushers_Mines.glb
Renders:
  quarry_overview.png
  quarry_crusher_and_conveyors.png
  quarry_underground_and_pit.png
  quarry_pit_eyelevel.png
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
    add_ashlar_relief, add_avalon_lamp, add_pine_tree, add_slatted_counter,
    add_wainscot_and_tile_floor, avalon_paint, build_cornice,
    build_ocean_sheet, build_signboard_3d, clean_export_glb, family, fresh,
    furn_barrel, furn_desk_and_chair, furn_staircase, wall_pierced,
)
from avalon_interior_kit import (
    add_bordered_rug, add_packed_bookcase, add_pendant_saucer_lamp,
    add_potted_plant, add_sofa_with_pillows, add_wall_painting,
    place_cast_crowd_figures,
)
from build_quarry_machinery_cast import (
    CYAN_GLOW, build_bucket_wheel_excavator, build_haul_truck,
    build_hydraulic_excavator,
)

HERE = wk.kit.HERE = HERE_DIR


def build_open_pit_terraces(coll):
    """Stratified 4-tier open-pit mine + solid haul ramps + Weighbridge + Fuel/Tire/Explosives Yards + Sump Water."""
    p = Piece("Quarry_OpenPit_Terraces", coll)
    m = p.m

    # Outer Rim Decks (`Z = 10.5`) split cleanly around North Underground Drift (`x=-18.2..+0.2`)
    m.box(29.5,   2.0, 5.25, 23.0, 72.0, 10.5, CANVAS)
    m.box(-8.0,  32.0, 5.25, 56.0, 12.0, 10.5, PALE)
    m.box(-27.0, 23.0, 5.25, 17.6,  6.0, 10.5, STONE)
    m.box(  9.2, 23.0, 5.25, 18.0,  6.0, 10.5, CANVAS)
    m.box(-31.0, -2.0, 5.25, 10.0, 64.0, 10.5, SAND)
    m.box(-6.0, -27.0, 5.25, 60.0, 14.0, 10.5, CANVAS)

    m.box(-33.5, -2.0, 10.55, 5.5, 64.0, 0.14, LAWN)
    m.box( -6.0, -30.5, 10.55, 68.0, 6.8, 0.14, LAWN)
    m.box(-27.0, 34.0, 10.55, 16.0, 7.5, 0.14, LAWN)
    m.box( 28.0, 32.0, 10.55, 22.0, 10.0, 0.14, LAWN)
    for ptx, pty, sc in ((-33.5, -22.0, 1.25), (-33.5, -8.0, 1.1), (-33.0, 10.0, 1.3), (-33.0, 24.0, 1.15),
                         (-22.0, -31.5, 1.2), (-6.0, -31.5, 1.05), (10.0, -31.0, 1.3), (36.0, 28.0, 1.2)):
        add_pine_tree(m, ptx, pty, 10.6, scale=sc)

    for bx_r in range(-22, 16, 4):
        m.box(bx_r, -20.2, 10.85, 0.35, 0.35, 0.72, MARIGOLD if (bx_r // 4) % 2 == 0 else INK)
    for by_r in range(-18, 18, 4):
        m.box(-25.8, by_r, 10.85, 0.35, 0.35, 0.72, MARIGOLD if (by_r // 4) % 2 == 0 else INK)

    # South Rim Quarry Operations: Twin Fuel Tanks + Giant Tire Stack + Cable Spools + Weighbridge Truck Scale!
    for fy_t in (-24.2, -26.8):
        m.lathe([(10.6, 1.05, 1.05, fy_t, -22.0), (13.2, 1.05, 1.05, fy_t, -22.0)], RUST_RED, 12)
        m.box(-22.0, fy_t, 13.3, 1.4, 1.4, 0.18, MARIGOLD)
    # Spare Giant Quarry Tire Yard & Cable Reels (`x=-11..-5, y=-24.5, Z=10.5`)
    for tx_s, tz_s in ((-11.5, 10.95), (-9.2, 10.95), (-10.4, 11.75)):
        m.lathe([(tz_s - 0.35, 0.95, 0.95, -24.5, tx_s), (tz_s + 0.35, 0.95, 0.95, -24.5, tx_s)], TIRE, 12)
        m.disc(tx_s, -24.5, tz_s, 0.45, 0.74, MARIGOLD, "z", 8)
    for crx in (-5.5, -3.5):
        m.disc(crx, -24.5, 11.35, 0.85, 0.95, TEAK, "x", 10)
        m.disc(crx, -24.5, 11.35, 0.58, 0.70, CHROME, "x", 10)

    # Weighbridge Truck Scale Platform + Scalehouse Gate & Boom Barrier (`x=+6.5, y=-24.0, Z=10.5`)
    m.box(6.5, -24.0, 10.62, 8.2, 3.8, 0.24, STEEL)
    m.box(6.5, -24.0, 10.76, 7.6, 3.2, 0.06, COAL)
    m.box(6.5, -26.8, 12.0, 3.6, 2.6, 2.9, PALE)
    m.box(6.5, -26.8, 13.55, 4.0, 3.0, 0.24, ROOFGREEN)
    m.box(6.5, -25.48, 12.2, 2.2, 0.06, 0.95, CLEAR_GLASS)
    m.cbox(2.2, -23.8, 11.3, 0.45, 0.45, 1.5, MARIGOLD, 0.02)
    m.box(4.2, -23.8, 11.85, 4.0, 0.10, 0.12, RED)  # boom barrier arm
    build_signboard_3d(p, "WEIGHBRIDGE 248 T", 6.5, -25.45, 13.2, 4.4, h=0.48, bg=NAVY, trim=MARIGOLD, ink=CYAN_GLOW, facing="-y")

    # Blasted Bench Equipment: Rotary Blast-Hole Drill Rig on Tier 1 West Bench (`-23.5, 4.0, 7.0`)!
    dx_b, dy_b, dz_b = -23.5, 4.0, 7.0
    m.cbox(dx_b, dy_b, dz_b + 0.45, 0.75, 3.4, 0.75, COAL, 0.12)
    m.cbox(dx_b - 1.5, dy_b, dz_b + 0.45, 0.75, 3.4, 0.75, COAL, 0.12)
    m.cbox(dx_b - 0.75, dy_b, dz_b + 1.35, 2.2, 3.2, 1.2, MARIGOLD, 0.05)
    m.box(dx_b - 0.75, dy_b + 1.4, dz_b + 4.8, 0.85, 0.65, 6.4, STEEL)
    m.rod((dx_b - 0.75, dy_b + 1.8, dz_b + 0.1), (dx_b - 0.75, dy_b + 1.8, dz_b + 8.0), 0.11, CHROME, 8)
    m.ball(dx_b - 0.75, dy_b + 1.8, dz_b + 8.1, 0.18, FIRE_GLOW, 6, 4)

    for flx, fly in ((-25.0, -19.5), (17.5, -19.5), (17.5, 19.5)):
        m.rod((flx, fly, 10.5), (flx, fly, 17.5), 0.14, STEEL, 8)
        m.box(flx, fly, 17.6, 1.2, 0.45, 0.55, LAMPGLOW)

    # Stratified Quarry Benches + Ashlar Rock Faces
    m.box(15.5,  0.0, 3.5, 5.0, 40.0, 7.0, OCHRE)
    m.box(-23.5, 0.0, 3.5, 5.0, 40.0, 7.0, OCHRE)
    m.box(-4.0, -18.0, 3.5, 38.0, 4.5, 7.0, OCHRE)
    m.box(-22.2, 18.0, 3.5, 8.0,  4.5, 7.0, OCHRE)
    m.box(  9.1, 18.0, 3.5, 17.8, 4.5, 7.0, OCHRE)
    add_ashlar_relief(m, -18.0, -15.8, 12.0, -15.8, 3.8, 6.6, "+y", CANVAS)
    add_ashlar_relief(m,  13.2, -14.0, 13.2,  14.0, 3.8, 6.6, "-x", CANVAS)

    m.box(11.0,  0.0, 1.75, 4.5, 32.0, 3.5, BEACH)
    m.box(-19.0, 0.0, 1.75, 4.5, 32.0, 3.5, BEACH)
    m.box(-4.0, -14.0, 1.75, 30.0, 4.0, 3.5, BEACH)
    m.box(-19.8, 14.0, 1.75, 3.2,  4.0, 3.5, BEACH)
    m.box(  6.8, 14.0, 1.75, 13.2, 4.0, 3.5, BEACH)

    m.box(-4.0, 0.0, -0.35, 30.0, 26.0, 0.70, SEAL)
    sx, sy = 4.0, -7.5
    m.box(sx, sy, -0.25, 8.6, 7.4, 0.15, WATER_DEEP)
    for ox, oy, oz in ((sx - 2.2, sy + 1.4, -0.05), (sx + 1.8, sy - 1.2, -0.02)):
        m.cbox(ox, oy, oz, 1.4, 1.1, 0.55, STONE, 0.15)
    m.cbox(sx - 3.6, sy, 0.55, 1.5, 1.3, 0.9, RUST_RED, 0.04)
    m.rod((sx - 3.6, sy, 0.85), (sx - 2.0, sy, -0.10), 0.12, STEEL, 8)

    def add_haul_ramp(rx, y0, z0, y1, z1, rw, col_r):
        steps = 12
        dy = (y1 - y0) / steps
        dz = (z1 - z0) / steps
        for k in range(steps):
            yc = y0 + (k + 0.5) * dy
            zt = z0 + (k + 1) * dz
            m.box(rx, yc, zt * 0.5, rw, abs(dy) + 0.15, zt, col_r)

    add_haul_ramp(-16.5, -10.5, 0.0,  8.0,  3.5, 3.8, BEACH)
    add_haul_ramp(-21.5,   8.0, 3.5, -12.0, 7.0, 3.8, OCHRE)
    add_haul_ramp(-27.0, -14.0, 7.0,  14.0, 10.5, 4.0, CANVAS)

    # Front-End Articulated Quarry Wheel Loader working near Drift Portal (`x=-5.2, y=6.5, Z=0.0`)
    wx_l, wy_l = -5.2, 6.2
    m.cbox(wx_l, wy_l, 0.95, 1.85, 3.2, 0.95, MARIGOLD, 0.05)
    m.box(wx_l, wy_l - 0.5, 1.95, 1.35, 1.45, 1.25, COAL)
    m.box(wx_l, wy_l + 0.24, 2.0, 1.15, 0.06, 0.85, CLEAR_GLASS)
    m.cbox(wx_l, wy_l + 2.25, 0.55, 2.25, 1.05, 0.85, COAL, 0.06)
    for tx_w in (-1.05, 1.05):
        for ty_w in (-1.05, 1.05):
            m.disc(wx_l + tx_w, wy_l + ty_w, 0.62, 0.62, 0.42, TIRE, "x", 10)

    # Scree Talus Boulders & Pit Floor Rock Piles
    for ox, oy, sz in ((-9.5, -4.5, 1.1), (-7.0, 3.5, 0.9), (-11.0, 5.2, 1.25), (1.5, -1.5, 0.85), (9.5, -11.5, 1.4)):
        m.cbox(ox, oy, sz * 0.4, sz * 1.2, sz, sz * 0.8, STONE, 0.18)

    ob = p.done()
    avalon_paint(family(ob), tag="OpenPit", emissive_hexes=wk.kit.EMISSIVE + (CYAN_GLOW, FIRE_GLOW))

    sw = build_ocean_sheet("Quarry_SumpWater", coll, 8.2, 7.0, z_water=0.14, nx=16, ny=14, amp=0.018, tag="SW")
    sw.location = (sx, sy, 0.0)
    return ob


def build_underground_mine_and_hoist(coll):
    """Walkable cutaway Underground Mining Chamber inside North Pit Wall w/ Rail Minecarts & Vertical Hoist."""
    p = Piece("Quarry_Underground_Drift", coll)
    rp = Piece("Quarry_Underground_Drift_Roof", coll)
    m, mr = p.m, rp.m

    cx, cy0, cy1 = -9.0, 10.5, 25.5
    m.box(cx, (cy0 + cy1) * 0.5, 0.05, 19.0, 16.0, 0.12, COAL)
    m.box(-18.2, (cy0 + cy1) * 0.5, 2.2, 0.8, 16.0, 4.4, STONE)
    m.box(  0.2, (cy0 + cy1) * 0.5, 2.2, 0.8, 16.0, 4.4, STONE)
    m.box(cx, cy1 + 0.3, 2.2, 19.0, 0.8, 4.4, STONE)
    m.box(-13.8, cy0, 2.3, 4.6, 0.9, 4.6, COAL)
    m.box(-4.2,  cy0, 2.3, 4.6, 0.9, 4.6, COAL)
    m.box(cx, cy0, 4.1, 18.8, 1.1, 0.9, TEAK)
    build_signboard_3d(p, "SECTOR 4 DEEP DRIFT", cx, cy0 - 0.55, 4.1, 6.2, h=0.58,
                       bg=COAL, trim=MARIGOLD, ink=MARIGOLD, facing="-y")

    for ry in (12.5, 15.5, 18.5, 21.5, 24.0):
        m.box(-17.4, ry, 2.1, 0.35, 0.35, 4.2, TEAK)
        m.box( -0.6, ry, 2.1, 0.35, 0.35, 4.2, TEAK)
        m.box(cx, ry, 4.05, 17.2, 0.35, 0.35, TEAK)
        m.ball(-16.9, ry, 3.3, 0.14, LAMPGLOW, 6, 4)
        m.ball( -1.1, ry, 3.3, 0.14, LAMPGLOW, 6, 4)
    # Continuous ventilation air-duct conduit pipe suspended along East rib!
    m.rod((-1.1, cy0, 2.8), (-1.1, cy1, 2.8), 0.22, STEEL, 10)

    for ox, oy, oz, col_v in ((-17.6, 17.0, 1.8, AMBER), (-17.5, 20.5, 2.3, CYAN_GLOW),
                              (-12.5, 24.7, 2.1, AMBER), (-5.5,  24.7, 1.7, CYAN_GLOW)):
        m.cbox(ox, oy, oz, 0.45, 1.8, 1.1, col_v, 0.08)

    for rx in (-9.65, -8.35):
        m.box(rx, 13.5, 0.12, 0.08, 19.0, 0.08, CHROME)
    for ty in range(5, 24, 1):
        m.box(-9.0, ty, 0.08, 1.85, 0.16, 0.06, TEAK)
    for mcy, col_ore in ((7.2, AMBER), (14.5, STONE)):
        m.cbox(-9.0, mcy, 0.85, 1.35, 1.85, 0.95, RUST_RED, 0.04)
        m.cbox(-9.0, mcy, 1.38, 1.1, 1.5, 0.42, col_ore, 0.12)
        for wx in (-9.55, -8.45):
            for wy in (mcy - 0.55, mcy + 0.55):
                m.disc(wx, wy, 0.28, 0.22, 0.08, STEEL, "x", 8)

    m.cbox(-5.2, 22.2, 1.05, 1.8, 2.8, 1.1, MARIGOLD, 0.05)
    m.rod((-5.6, 23.4, 1.45), (-5.6, 25.0, 1.85), 0.09, CHROME, 8)
    m.rod((-4.8, 23.4, 1.45), (-4.8, 25.0, 1.35), 0.09, CHROME, 8)
    for by in (16.5, 17.6):
        m.cbox(-2.2, by, 0.48, 0.85, 0.85, 0.72, RED, 0.02)

    hx, hy = -14.8, 22.0
    m.cbox(hx, hy, 1.2, 2.6, 2.6, 2.1, STEEL, 0.03)
    for lx in (hx - 1.4, hx + 1.4):
        for ly in (hy - 1.4, hy + 1.4):
            m.box(lx, ly, 9.2, 0.28, 0.28, 18.4, STEEL)
    m.box(hx, hy, 18.4, 3.6, 3.6, 0.45, MARIGOLD)
    m.disc(hx, hy, 19.6, 1.45, 0.28, RED, "x", 14)

    mr.box(cx, (cy0 + cy1) * 0.5, 7.5, 19.4, 15.8, 6.0, STONE)

    ob = p.done(); ro = rp.done(); ro.parent = ob
    avalon_paint(family(ob), tag="UndergroundMine", emissive_hexes=wk.kit.EMISSIVE + (CYAN_GLOW, FIRE_GLOW))
    return ob


def build_crushers_conveyors_and_bay(coll):
    """Primary Gyratory Crusher, Dust Cyclone Silo, Conveyors, Stockpiles & Brimming Checkered Service Bay."""
    made = []

    cx, cy, cz = 22.5, -2.0, 10.5
    pc = Piece("Quarry_Crusher_Plant", coll)
    rpc = Piece("Quarry_Crusher_Plant_Roof", coll)
    m, mr = pc.m, rpc.m
    for lx in (cx - 3.6, cx + 3.6):
        for ly in (cy - 3.6, cy + 3.6):
            m.box(lx, ly, cz + 2.8, 0.55, 0.55, 5.6, STEEL)
    # Cross-bracing & Crusher Maintenance Stairway on North side
    m.rod((cx - 3.6, cy - 3.6, cz + 0.5), (cx + 3.6, cy - 3.6, cz + 5.0), 0.10, STEEL, 6)
    m.rod((cx + 3.6, cy - 3.6, cz + 0.5), (cx - 3.6, cy - 3.6, cz + 5.0), 0.10, STEEL, 6)
    furn_staircase(m, (28.5, -6.2), (28.5, -2.2), cz, cz + 2.85, width=1.15, col_step=STEEL, col_rail=MARIGOLD)
    m.box(cx - 2.6, cy, cz + 4.4, 0.55, 5.2, 2.8, MARIGOLD)
    m.box(cx + 2.6, cy, cz + 4.4, 0.55, 5.2, 2.8, MARIGOLD)
    m.box(cx, cy - 2.6, cz + 4.4, 5.2, 0.55, 2.8, MARIGOLD)
    m.box(cx, cy + 2.6, cz + 4.4, 5.2, 0.55, 2.8, MARIGOLD)
    m.box(cx, cy, cz + 2.4, 4.8, 4.8, 1.2, COAL)
    # Cylindrical Dust Cyclone Hopper Silo next to Screen House (`26.8, +6.5, cz`)
    m.lathe([(cz + 1.5, 0.25, 0.25, 6.5, 26.8), (cz + 4.0, 1.35, 1.35, 6.5, 26.8), (cz + 6.5, 1.35, 1.35, 6.5, 26.8)], STEEL, 12)
    m.cone(26.8, 6.5, cz + 6.5, 1.45, 0.15, 0.9, NAVY, n=12)
    build_signboard_3d(pc, "COLOSSUS CRUSHER #1", cx, cy - 3.4, cz + 5.8, 5.8, h=0.58,
                       bg=NAVY, trim=MARIGOLD, ink=CREAM, facing="-y")

    bx, by, bz = 28.5, -2.0, cz + 2.8
    m.box(bx, by, cz + 1.4, 4.4, 4.4, 2.8, STEEL)
    add_wainscot_and_tile_floor(m, bx, by, bz, 4.2, 4.2, c1=PALE, c2=SLATE, wainscot=NAVY, rail=MARIGOLD)
    wall_pierced(m, (bx - 2.2, by + 2.2), (bx - 2.2, by - 2.2), bz, 3.0, 0.18, PALE,
                 [{"kind": "window", "s": 0.0, "w": 2.8, "z0": 0.85, "z1": 2.35}], trim_col=COAL, glass_col=CLEAR_GLASS)
    wall_pierced(m, (bx - 2.2, by - 2.2), (bx + 2.2, by - 2.2), bz, 3.0, 0.18, PALE,
                 [{"kind": "door", "s": 0.0, "w": 1.25, "z0": 0.0, "z1": 2.25, "hinge_open": 75.0, "door_col": MARIGOLD}], trim_col=COAL)
    wall_pierced(m, (bx + 2.2, by - 2.2), (bx + 2.2, by + 2.2), bz, 3.0, 0.18, PALE, [], trim_col=COAL)
    wall_pierced(m, (bx + 2.2, by + 2.2), (bx - 2.2, by + 2.2), bz, 3.0, 0.18, PALE, [], trim_col=COAL)
    furn_desk_and_chair(m, bx - 0.6, by, bz + 0.05, col_desk=INK, has_monitor=True, rot_z=pi * 0.5)
    add_pendant_saucer_lamp(mr, bx, by, bz + 2.95, drop=0.65, r=0.38)
    mr.box(bx, by, bz + 3.1, 4.8, 4.8, 0.22, COAL)

    ob_c = pc.done(); ro_c = rpc.done(); ro_c.parent = ob_c
    avalon_paint(family(ob_c), tag="Crusher", emissive_hexes=wk.kit.EMISSIVE + (CYAN_GLOW,))
    made.append(ob_c)

    for idx, dy in enumerate((-0.75, 0.75)):
        rb = Builder()
        rb.disc(0.0, 0.0, 0.0, 0.62, 3.8, STEEL, "x", 12)
        for t in range(8):
            ang = t * tau / 8
            for sx in (-1.3, -0.45, 0.45, 1.3):
                rb.box(sx, 0.68 * cos(ang), 0.68 * sin(ang), 0.28, 0.22, 0.22, MARIGOLD, tilt_x=ang)
        rot = rb.build_mesh(f"Crusher_Rotor_{idx}", coll)
        rot.parent = ob_c
        rot.location = (cx, cy + dy, cz + 4.3)
        avalon_paint([rot], tag=f"Rotor{idx}")
        spin_dir = 1.0 if idx == 0 else -1.0
        for fr, rx in ((1, 0.0), (160, spin_dir * tau * 3.0)):
            rot.rotation_euler = (rx, 0.0, 0.0)
            rot.keyframe_insert(data_path="rotation_euler", frame=fr)
        made.append(rot)

    pv = Piece("Quarry_Conveyors", coll)
    mv = pv.m
    def add_conveyor(p0, p1, w=1.45, ore_col=STONE):
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        horiz = math.hypot(dx, dy)
        length = math.hypot(horiz, dz)
        yaw = atan2(dx, dy)
        pitch = atan2(dz, horiz)
        mx, my, mz = (p0[0] + p1[0]) * 0.5, (p0[1] + p1[1]) * 0.5, (p0[2] + p1[2]) * 0.5
        cb = Builder()
        cb.box(0.0, 0.0, -0.35, w + 0.35, length, 0.45, MARIGOLD)
        cb.box(0.0, 0.0,  0.02, w,        length, 0.14, COAL)
        cb.box(-w * 0.5, 0.0, 0.18, 0.10, length, 0.28, STEEL)
        cb.box( w * 0.5, 0.0, 0.18, 0.10, length, 0.28, STEEL)
        n_ore = max(4, int(length / 2.2))
        for k in range(n_ore):
            oy = -length * 0.44 + k * (length * 0.88 / max(1, n_ore - 1))
            cb.cbox(0.0, oy, 0.22, w * 0.65, 1.15, 0.35, ore_col, 0.10)
        cob = cb.build_mesh("ConvSeg_Tmp", coll)
        avalon_paint([cob], tag="ConvSeg")
        cob.parent = ob_v
        cob.location = (mx, my, mz)
        cob.rotation_euler = (pitch, 0.0, -yaw)
        for t in (0.15, 0.5, 0.85):
            bx_t = p0[0] + dx * t
            by_t = p0[1] + dy * t
            bz_t = p0[2] + dz * t
            gnd_z = 0.0 if bx_t < 15.0 else 10.5
            h_leg = max(0.5, bz_t - gnd_z)
            mv.box(bx_t, by_t, gnd_z + h_leg * 0.5, 0.35, 0.35, h_leg, STEEL)

    mv.cbox(6.5, 4.0, 1.6, 3.6, 3.6, 2.6, MARIGOLD, 0.05)
    mv.box(22.5, 14.0, cz + 3.6, 5.2, 5.2, 7.2, NAVY)
    mv.cbox(22.5, 14.0, cz + 7.6, 5.6, 5.6, 1.6, ROOFGREEN, 0.05)
    for sy_p, scol, lbl in ((-10.0, STONE, "GRANITE"), (2.0, RUST_RED, "IRON ORE"), (14.0, BEACH, "LIMESTONE")):
        mv.cone(34.5, sy_p, cz, 3.8, 0.35, 5.0, scol, n=12)
        pv.t.text(lbl, 34.5, sy_p - 4.35, cz + 0.55, 0.36, INK, "-y", fit=4.2)

    ob_v = pv.done()
    avalon_paint(family(ob_v), tag="Conveyors", emissive_hexes=wk.kit.EMISSIVE + (CYAN_GLOW,))
    add_conveyor((6.5, 4.0, 2.8),   (22.5, -2.0, cz + 5.8), ore_col=STONE)
    add_conveyor((22.5, 0.4, cz + 1.8), (22.5, 14.0, cz + 6.8), ore_col=CLAY)
    add_conveyor((24.8, 14.0, cz + 5.8), (34.5, 14.0, cz + 5.4), ore_col=BEACH)
    add_conveyor((24.8, 12.0, cz + 5.4), (34.5, 2.0,  cz + 5.4), ore_col=RUST_RED)
    made.append(ob_v)

    ps = Piece("Quarry_Service_Bay", coll)
    rps = Piece("Quarry_Service_Bay_Roof", coll)
    m, mr = ps.m, rps.m
    bx, by, bz, bl, bw, bh = -4.0, 30.0, 10.5, 12.0, 8.6, 5.0
    hl, hw = bl * 0.5, bw * 0.5
    m.box(bx, by, bz + 0.08, bl + 0.4, bw + 0.4, 0.16, SEAL)
    add_wainscot_and_tile_floor(m, bx, by, bz + 0.16, bl, bw, c1=PALE, c2=SLATE, wainscot=NAVY, rail=MARIGOLD)
    wall_pierced(m, (bx - hl, by - hw), (bx + hl, by - hw), bz + 0.16, bh - 0.16, 0.24, SLATE,
                 [{"kind": "door", "s": -3.2, "w": 3.4, "z0": 0.0, "z1": 3.8, "hinge_open": 0.0},
                  {"kind": "door", "s":  2.4, "w": 1.45, "z0": 0.0, "z1": 2.4, "hinge_open": 75.0, "door_col": MARIGOLD},
                  {"kind": "window", "s": 4.4, "w": 1.8, "z0": 1.0, "z1": 2.6}],
                 trim_col=MARIGOLD, mul_col=INK, glass_col=CLEAR_GLASS)
    wall_pierced(m, (bx + hl, by - hw), (bx + hl, by + hw), bz + 0.16, bh - 0.16, 0.24, SLATE,
                 [{"kind": "window", "s": 0.0, "w": 2.8, "z0": 1.0, "z1": 2.6}], trim_col=MARIGOLD, glass_col=CLEAR_GLASS)
    wall_pierced(m, (bx + hl, by + hw), (bx - hl, by + hw), bz + 0.16, bh - 0.16, 0.24, SLATE, [], trim_col=MARIGOLD)
    wall_pierced(m, (bx - hl, by + hw), (bx - hl, by - hw), bz + 0.16, bh - 0.16, 0.24, SLATE, [], trim_col=MARIGOLD)
    # Brimming Interior: Slatted Parts Counter, Safety Manual Bookcase, Welding Barrels, Tool Chest, Bench & Blueprints!
    add_slatted_counter(m, bx + 2.8, by - 1.2, bz + 0.19, length=2.8, col_body=NAVY, col_slat=TEAK, col_top=CREAM)
    add_packed_bookcase(m, bx + 0.2, by + hw - 0.55, bz + 0.19, w=2.0, h=2.1, rot_z=0.0)
    add_wall_painting(m, bx + 3.4, by + hw - 0.25, bz + 2.8, facing="-y", accent=MARIGOLD)
    m.cbox(bx - 1.8, by + 2.0, bz + 0.65, 1.8, 0.85, 0.95, RED, 0.03)  # mechanics snap-on tool chest
    mr.box(bx, by, bz + 4.2, bl - 0.8, 0.55, 0.45, MARIGOLD)
    add_pendant_saucer_lamp(mr, bx - 2.4, by, bz + bh - 0.1, drop=0.85, r=0.48)
    add_pendant_saucer_lamp(mr, bx + 2.4, by, bz + bh - 0.1, drop=0.85, r=0.48)
    furn_desk_and_chair(m, bx + 3.4, by + 2.0, bz + 0.19, col_desk=INK, has_monitor=True, rot_z=0.0)
    furn_barrel(m, bx - 4.2, by + 2.4, bz + 0.19, r=0.35, h=0.92, col=RED)
    furn_barrel(m, bx - 3.2, by + 2.4, bz + 0.19, r=0.35, h=0.92, col=TEAL)
    build_signboard_3d(ps, "COLOSSUS MAINTENANCE & DISPATCH", bx, by - hw - 0.14, bz + 4.45, 7.6, h=0.58,
                       bg=NAVY, trim=MARIGOLD, ink=CREAM, facing="-y")
    build_cornice(mr, bx, by, bz + bh + 0.06, bl + 0.2, bw + 0.2, col=MARIGOLD, cap_col=COAL)
    mr.box(bx, by, bz + bh + 0.26, bl + 0.3, bw + 0.3, 0.22, ROOFGREEN)
    ob_s = ps.done(); ro_s = rps.done(); ro_s.parent = ob_s
    avalon_paint(family(ob_s), tag="ServiceBay", emissive_hexes=wk.kit.EMISSIVE + (CYAN_GLOW,))
    made.append(ob_s)

    made.append(build_bucket_wheel_excavator(coll, "Pit_BucketWheel_Excavator", pos=(-12.5, -2.5, 0.0), rot_z=radians(-35)))
    made.append(build_hydraulic_excavator(coll, "Pit_Feeder_Excavator", pos=(0.5, 4.0, 0.0), rot_z=radians(-85)))
    made.append(build_haul_truck(coll, "Rim_Dump_HaulTruck", pos=(22.5, -10.5, 10.5), rot_z=radians(15)))

    # Populate Mine Crew at Crusher Booth, Underground Tunnel, Weighbridge & Service Bay!
    place_cast_crowd_figures(coll, [
        (28.5, -2.0, cz + 2.85, -pi * 0.5, False),  # Crusher operator inside glass booth
        (-4.5, 20.5, 0.08, 0.0, False),             # Underground driller beside jumbo
        (-7.6, 12.0, 0.08, pi, False),              # Underground miner at rail cart
        ( 6.5, -22.2, 10.78, pi, False),            # Weighbridge safety inspector
        (bx + 2.8, by - 0.5, bz + 0.19, 0.0, False),# Mechanics lead at parts counter
    ], tag="Quarry_Live_Crew")
    return made


def main():
    coll = fresh("ColossusQuarry_Pit_Crushers_Mines")
    bpy.context.scene.frame_start = 1
    bpy.context.scene.frame_end = 160
    bpy.context.scene.frame_set(1)

    c_pit = bpy.data.collections.new("Quarry_OpenPit_Terraces")
    c_ug  = bpy.data.collections.new("Quarry_Underground_Mining")
    c_plt = bpy.data.collections.new("Quarry_Crushers_Conveyors_Fleet")
    for c in (c_pit, c_ug, c_plt):
        bpy.context.scene.collection.children.link(c)

    build_open_pit_terraces(c_pit)
    build_underground_mine_and_hoist(c_ug)
    build_crushers_conveyors_and_bay(c_plt)

    clean_export_glb(HERE / "ColossusQuarry_Pit_Crushers_Mines.glb")
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "ColossusQuarry_Pit_Crushers_Mines.blend"), compress=True)
    print(f"Exported {HERE / 'ColossusQuarry_Pit_Crushers_Mines.blend'} and .glb")

    if "--no-renders" not in sys.argv:
        from avalon1928_kit import stage, shoot
        stage(sun=(48, 0, 145), strength=3.1, sky="b9d0de", sky_strength=0.80)
        shoot("quarry_overview.png", (8.0, -64.0, 52.0), (4.0, 4.0, 6.0), 26, (1600, 860))
        shoot("quarry_crusher_and_conveyors.png", (38.0, -32.0, 28.0), (20.0, 4.0, 10.5), 28, (1600, 860))
        shoot("quarry_pit_eyelevel.png", (2.0, -13.0, 4.2), (-6.0, 6.5, 2.2), 26, (1600, 860))
        for ob in bpy.data.objects:
            if ob.name.endswith("_Roof"):
                ob.hide_render = True
        shoot("quarry_underground_and_pit.png", (-7.5, -10.0, 32.0), (-7.5, 18.5, 3.0), 26, (1600, 860))


if __name__ == "__main__":
    main()
