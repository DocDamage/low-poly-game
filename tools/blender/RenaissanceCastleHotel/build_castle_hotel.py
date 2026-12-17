"""Avalon-style Renaissance Castle Hotel: Banquet Hall, Secret Passages, Tournaments & Guest Suites (Blender 5.3).

Matches WorldBuilder's MedievalKingdom (castle.png, great_hall.png, kings_bedchamber.png, the_lists.png):
limestone masonry with ashlar relief, Roofgreen conical spires with flags, manicured courtyard w/ fountain
and festival bunting, colonnaded Banquet Hall w/ draped feast tables and diners, fireplace & clawfoot-tub
Royal Guest Suites, candlelit Secret Passage & Vault, and spectator-filled Jousting Lists.

Exports:
  RenaissanceCastleHotel_Keep_And_Lists.blend
  RenaissanceCastleHotel_Keep_And_Lists.glb
Renders:
  castle_overview.png
  castle_interiors_banquet_suites.png
  castle_secret_and_joust.png
  castle_great_hall_eyelevel.png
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
    AMBER, BEACH, BLACK, BRICK, CANVAS, CHROME, CLAY, CLEAR_GLASS, COAL, COAT,
    COPPER, CREAM, FIRE_GLOW, GLASS, GLOW, GOLD, HAIR, HEDGE, INK, IRIS,
    IRONGREEN, JUMPSUIT, LAMPGLOW, LAWN, LEAF, MARIGOLD, MOSS, NAVY, OCHRE,
    OLIVE, ORANGE, PALE, PANTS, PLUM, RED, ROOFGREEN, RUST, RUST_RED,
    SAFELIGHT, SAGE, SAIL, SAND, SEAL, SKIN, SLATE, SNOW, STEEL, STONE, STRAW,
    TEAK, TEAL, TIRE, TRIM, WATER_DEEP, WATER_SURFACE, Builder, Piece,
    add_ashlar_relief, add_avalon_lamp, add_avalon_tree, add_bunting_strand,
    add_flower_box, add_gable_roof, add_slatted_counter,
    add_wainscot_and_tile_floor, avalon_paint, build_awning_strip,
    build_cornice, build_ocean_sheet, build_signboard_3d, clean_export_glb,
    family, fresh, furn_barrel, furn_bed, furn_desk_and_chair,
    furn_staircase, wall_pierced,
)
from avalon_interior_kit import (
    add_bordered_rug, add_chandelier, add_dining_setting, add_fireplace_hearth,
    add_packed_bookcase, add_pendant_saucer_lamp, add_plank_floor,
    add_potted_plant, add_sofa_with_pillows, add_wall_painting,
    place_cast_crowd_figures,
)
from build_castle_cast import build_warhorse_with_knight

HERE = wk.kit.HERE = HERE_DIR


def build_moat_and_gatehouse(coll):
    """Limestone island keep, continuous translucent moat w/ lilypads, drawbridge, ashlar walls & spires."""
    p = Piece("Castle_Walls_Gatehouse", coll)
    m = p.m

    m.box(0.0, 0.0, -0.75, 92.0, 72.0, 0.40, WATER_DEEP)
    m.box(-32.0,  0.0, -0.08, 24.0, 68.0, 0.35, LAWN)
    m.box(  0.0, 27.0, -0.08, 44.0, 15.0, 0.35, LAWN)
    m.box(  0.0,-27.0, -0.08, 44.0, 15.0, 0.35, LAWN)
    m.box( 31.8,  0.0, -0.05, 25.0, 68.0, 0.40, LAWN)
    for tx, ty, sc in ((-24.5, -18.5, 1.15), (-24.5, 12.0, 1.0), (24.5, 22.0, 1.1),
                       (40.0, -14.0, 1.15), (40.0, 14.0, 1.05), (-18.0, 24.0, 1.1)):
        add_avalon_tree(m, tx, ty, 0.12, scale=sc)

    m.box(0.0, 0.0, -0.25, 30.0, 28.0, 0.50, PALE)
    for lx_q in (-7.2, 7.2):
        m.box(lx_q, -6.2, 0.02, 8.6, 5.2, 0.06, LAWN)
        m.box(lx_q, -6.2, 0.16, 8.2, 0.45, 0.24, HEDGE)  # trimmed topiary garden hedge borders
        add_avalon_tree(m, lx_q, -6.8, 0.05, scale=0.78)
    m.lathe([(0.0, 1.65, 1.65, -7.8, 0.0), (0.38, 1.65, 1.65, -7.8, 0.0)], STONE, 14)
    m.lathe([(0.20, 1.32, 1.32, -7.8, 0.0), (0.28, 1.32, 1.32, -7.8, 0.0)], WATER_SURFACE, 12)
    m.lathe([(0.05, 0.35, 0.35, -7.8, 0.0), (1.05, 0.20, 0.20, -7.8, 0.0)], STONE, 10)
    m.ball(0.0, -7.8, 1.18, 0.22, STONE, 8, 5)
    for lx_l in (-2.4, 2.4):
        add_avalon_lamp(m, lx_l, -8.5, 0.0, h=3.4, post_col=HEDGE)
    add_bunting_strand(m, (-11.5, -3.5, 3.6), (11.5, -3.5, 3.6), sag=0.55)
    add_bunting_strand(m, (-11.5, -9.5, 3.6), (11.5, -9.5, 3.6), sag=0.55)

    for px in (-15.8, 15.8):
        for py in range(-14, 15, 4):
            m.box(px, py, -0.42, 0.85, 0.85, 0.72, STONE)
    for py in (-14.8, 14.8):
        for px in range(-14, 15, 4):
            m.box(px, py, -0.42, 0.85, 0.85, 0.72, STONE)
    for lpx, lpy in ((-9.2, -16.8), (-6.8, -18.2), (8.4, -16.5), (11.2, -17.9), (-17.5, 4.2), (16.5, -6.4)):
        m.disc(lpx, lpy, -0.14, 0.48, 0.04, HEDGE, "z", 8)

    def crenels(p_x0, p_y0, p_x1, p_y1, count, z0=4.2):
        for i in range(count):
            t = (i + 0.5) / count
            m.box(p_x0 + (p_x1 - p_x0) * t, p_y0 + (p_y1 - p_y0) * t, z0 + 0.42, 0.95, 0.95, 0.84, CANVAS)

    wall_pierced(m, (13.6, 13.4), (-13.6, 13.4), 0.0, 4.2, 0.85, CANVAS, [], trim_col=STONE)
    crenels(-13.0, 13.4, 13.0, 13.4, 12)
    add_ashlar_relief(m, -12.5, 13.0, 12.5, 13.0, 0.2, 3.8, "-y", STONE)

    wall_pierced(m, (-13.6, 13.4), (-13.6, -13.4), 0.0, 4.2, 0.85, CANVAS, [], trim_col=STONE)
    crenels(-13.6, -13.0, -13.6, 13.0, 12)
    add_ashlar_relief(m, -14.0, -12.0, -14.0, 12.0, 0.2, 3.8, "-x", STONE)

    wall_pierced(m, (13.6, -13.4), (13.6, 13.4), 0.0, 4.2, 0.85, CANVAS,
                 [{"kind": "door", "s": 0.0, "w": 3.4, "z0": 0.0, "z1": 3.3, "hinge_open": 80.0, "door_col": TEAK}],
                 trim_col=STONE)
    crenels(13.6, -13.0, 13.6, 13.0, 12)
    add_ashlar_relief(m, 14.0, -12.0, 14.0, 12.0, 0.2, 3.8, "+x", STONE)

    wall_pierced(m, (-13.6, -13.4), (-4.0, -13.4), 0.0, 4.2, 0.85, CANVAS, [], trim_col=STONE)
    wall_pierced(m, ( 4.0, -13.4), (13.6, -13.4), 0.0, 4.2, 0.85, CANVAS, [], trim_col=STONE)
    add_ashlar_relief(m, -12.0, -13.8, -5.0, -13.8, 0.2, 3.8, "-y", STONE)
    add_ashlar_relief(m,   5.0, -13.8, 12.0, -13.8, 0.2, 3.8, "-y", STONE)

    for idx_g, gx in enumerate((-3.2, 3.2)):
        m.lathe([(0.0, 1.55, 1.55, -13.6, gx), (6.8, 1.50, 1.50, -13.6, gx)], CANVAS, 10)
        m.lathe([(6.8, 1.75, 1.75, -13.6, gx), (7.35, 1.75, 1.75, -13.6, gx)], STONE, 10)
        for ci in range(8):
            a = ci * tau / 8
            m.box(gx + 1.48 * cos(a), -13.6 + 1.48 * sin(a), 7.62, 0.42, 0.42, 0.52, STONE)
        m.cone(gx, -13.6, 7.90, 1.98, 0.04, 3.3, ROOFGREEN, n=10)
        m.rod((gx, -13.6, 11.20), (gx, -13.6, 11.95), 0.04, GOLD, 6)
        m.box(gx + 0.45, -13.6, 11.7, 0.85, 0.04, 0.42, RED if idx_g == 0 else TEAL)
        m.box(gx, -15.18, 4.4, 0.85, 0.06, 2.2, RED if idx_g == 0 else TEAL)
        m.box(gx, -15.22, 4.5, 0.45, 0.04, 0.45, GOLD)
    m.box(0.0, -13.6, 4.8, 4.4, 2.2, 2.2, CANVAS)
    for px in (-1.4, -0.7, 0.0, 0.7, 1.4):
        m.rod((px, -14.1, 2.9), (px, -14.1, 4.3), 0.06, INK, 6)
    m.box(0.0, -14.1, 3.4, 3.4, 0.08, 0.10, INK)
    build_signboard_3d(p, "HOTEL ROYAL AVALON", 0.0, -14.75, 5.1, 5.6, h=0.72, bg=RED, trim=GOLD, ink=CREAM, facing="-y")

    for tx, ty in ((-13.8, 13.6), (13.8, 13.6), (-13.8, -13.6), (13.8, -13.6)):
        m.lathe([(0.0, 2.1, 2.1, ty, tx), (7.0, 2.0, 2.0, ty, tx)], CANVAS, 12)
        m.lathe([(7.0, 2.35, 2.35, ty, tx), (7.75, 2.35, 2.35, ty, tx)], STONE, 12)
        for ci in range(8):
            a = ci * tau / 8
            m.box(tx + 2.05 * cos(a), ty + 2.05 * sin(a), 8.02, 0.52, 0.52, 0.56, STONE)
        m.cone(tx, ty, 8.32, 2.55, 0.05, 3.9, ROOFGREEN, n=12)
        m.rod((tx, ty, 12.22), (tx, ty, 13.1), 0.04, GOLD, 6)
        m.box(tx + 0.55, ty, 12.8, 1.0, 0.05, 0.45, MARIGOLD)

    m.box(0.0, -17.2, 0.08, 4.4, 6.4, 0.22, TEAK)
    for rx in (-2.1, 2.1):
        m.rod((rx, -14.4, 3.8), (rx, -19.8, 0.2), 0.055, INK, 6)
        m.box(rx, -17.2, 0.65, 0.12, 6.2, 0.12, TEAK)
    m.box(0.0, -23.0, 0.0, 5.4, 6.0, 0.15, PALE)
    m.box(16.8, 0.0, 0.08, 5.6, 3.8, 0.22, TEAK)
    for ry in (-1.85, 1.85):
        m.box(16.8, ry, 0.62, 5.6, 0.14, 0.12, TEAK)

    ob = p.done()
    avalon_paint(family(ob), tag="CastleWalls")

    for wname, cx, cy, ww, wd in (
        ("Castle_MoatWater_South",  0.0, -17.2, 42.0,  6.2),
        ("Castle_MoatWater_North",  0.0,  17.2, 42.0,  6.2),
        ("Castle_MoatWater_West", -17.6,  0.0,  6.2, 34.4),
        ("Castle_MoatWater_East",  16.8,  0.0,  5.0, 34.4),
    ):
        mw = build_ocean_sheet(wname, coll, ww, wd, z_water=-0.18, nx=18, ny=12, amp=0.022, tag=wname)
        mw.location = (cx, cy, 0.0)
    return ob


def build_banquet_hall_and_suites(coll):
    """Colonnaded Great Banquet Hall w/ Feast Diners + Hearth/Tub/Armchair Royal Guest Suites."""
    made = []

    # 1. GRAND BANQUET HALL (`great_hall.png` aesthetic!)
    pb = Piece("Castle_Banquet_Hall", coll)
    rpb = Piece("Castle_Banquet_Hall_Roof", coll)
    m, mr = pb.m, rpb.m
    bx, by, bl, bw, bh = -6.8, 3.8, 10.4, 12.6, 5.2
    hl, hw = bl * 0.5, bw * 0.5
    m.box(bx, by, 0.08, bl + 0.4, bw + 0.4, 0.16, STONE)
    add_wainscot_and_tile_floor(m, bx, by, 0.16, bl, bw, c1=PALE, c2=SLATE, wainscot=NAVY, rail=TEAK)
    m.box(bx, by - 0.5, 0.19, 2.2, bw - 2.6, 0.03, RED)  # center carpet runner

    wall_pierced(m, (bx + hl, by - hw), (bx + hl, by + hw), 0.16, bh - 0.16, 0.34, PALE,
                 [{"kind": "door", "s": -3.2, "w": 1.9, "z0": 0.0, "z1": 2.9, "hinge_open": 75.0, "door_col": TEAK},
                  {"kind": "window", "s": 0.8, "w": 2.2, "z0": 1.2, "z1": 3.8},
                  {"kind": "window", "s": 4.0, "w": 2.2, "z0": 1.2, "z1": 3.8}],
                 trim_col=STONE, mul_col=TEAK, glass_col=CLEAR_GLASS)
    wall_pierced(m, (bx - hl, by + hw), (bx - hl, by - hw), 0.16, bh - 0.16, 0.34, PALE,
                 [{"kind": "window", "s": -2.4, "w": 2.2, "z0": 1.2, "z1": 3.8},
                  {"kind": "window", "s":  2.4, "w": 2.2, "z0": 1.2, "z1": 3.8}],
                 trim_col=STONE, mul_col=TEAK, glass_col=CLEAR_GLASS)
    wall_pierced(m, (bx - hl, by - hw), (bx + hl, by - hw), 0.16, bh - 0.16, 0.34, PALE,
                 [{"kind": "window", "s": 0.0, "w": 2.6, "z0": 1.2, "z1": 3.8}],
                 trim_col=STONE, mul_col=TEAK, glass_col=CLEAR_GLASS)
    wall_pierced(m, (bx + hl, by + hw), (bx - hl, by + hw), 0.16, bh - 0.16, 0.34, PALE,
                 [{"kind": "door", "s": -2.8, "w": 1.45, "z0": 0.0, "z1": 2.45, "hinge_open": 78.0, "door_col": RUST_RED}],
                 trim_col=STONE, mul_col=TEAK, glass_col=CLEAR_GLASS)
    add_flower_box(m, bx, by - hw, 1.05, w=2.2, facing="-y")
    for ban_x, ban_c in ((bx - 3.6, PLUM), (bx + 3.6, RED)):
        m.box(ban_x, by - hw - 0.18, 2.8, 0.95, 0.06, 2.4, ban_c)
        m.box(ban_x, by - hw - 0.21, 2.9, 0.45, 0.04, 0.45, GOLD)

    # Interior White Tuscan Colonnade Pillars + Hanging Side Banners (`great_hall.png`!)
    for cx_col in (bx - 4.1, bx + 4.1):
        for cy_col in (by - 3.6, by, by + 3.6):
            m.lathe([(0.18, 0.24, 0.24, cy_col, cx_col), (bh - 0.2, 0.20, 0.20, cy_col, cx_col)], PALE, 10)
            m.box(cx_col, cy_col, bh - 0.15, 0.56, 0.56, 0.24, STONE)
    for gy_ban, col_ban in ((by - 1.8, TEAL), (by + 1.8, PLUM)):
        m.box(bx - hl + 0.22, gy_ban, 3.6, 0.04, 0.95, 1.9, col_ban)
        m.box(bx + hl - 0.22, gy_ban, 3.6, 0.04, 0.95, 1.9, col_ban)

    # Carved Hearth + High Dais + Velvet Backdrop + Twin Royal Thrones + Draped Banquet Feast Tables!
    add_fireplace_hearth(m, bx - 2.6, by + hw - 0.65, 0.18, rot_z=0.0)
    m.box(bx + 0.2, by + 3.9, 0.28, 4.6, 2.2, 0.24, TEAK)
    m.box(bx + 0.2, by + 4.65, 2.15, 2.6, 0.14, 3.5, PLUM)  # royal backdrop canopy drape
    m.ball(bx + 0.2, by + 4.55, 2.65, 0.34, GOLD, 8, 5)
    for tx_t in (-0.5, 0.9):
        m.cbox(bx + tx_t, by + 4.15, 0.95, 0.95, 0.70, 1.1, PLUM, 0.04)
        m.box(bx + tx_t, by + 4.44, 1.45, 0.85, 0.14, 0.75, GOLD)
    for tx_f in (bx - 2.6, bx + 2.4):
        add_dining_setting(m, tx_f, by - 1.2, 0.18, w=1.45, d=5.2, cloth=CREAM)
        m.box(tx_f - (1.05 if tx_f < bx else -1.05), by - 1.2, 0.44, 0.44, 4.9, 0.12, TEAK)  # feast benches!
        for ly_b in (-2.9, 0.5):
            m.box(tx_f - (1.05 if tx_f < bx else -1.05), by - 1.2 + ly_b, 0.24, 0.38, 0.14, 0.38, TEAK)

    # Exposed timber ceiling rafters + Twin 2-Tier Chandeliers inside *_Roof!
    for ry_r in (-4.8, -2.4, 0.0, 2.4, 4.8):
        mr.box(bx, by + ry_r, bh - 0.06, bl - 0.3, 0.18, 0.22, TEAK)
    add_chandelier(mr, bx, by - 2.0, bh - 0.1, drop=1.1, r=1.05)
    add_chandelier(mr, bx, by + 2.0, bh - 0.1, drop=1.1, r=1.05)

    build_signboard_3d(pb, "GRAND BANQUET HALL", bx, by - hw - 0.16, 4.4, 5.8, h=0.58,
                       bg=RUST_RED, trim=GOLD, ink=CREAM, facing="-y")
    add_gable_roof(mr, mr, bx, by, bh, bl, bw, pitch_h=2.0, roof_col=ROOFGREEN, gable_col=CANVAS, trim_col=CREAM, ridge_axis="y")
    mr.disc(bx, by - hw + 0.05, bh + 0.95, 0.55, 0.12, GOLD, "y", 12)

    ob_b = pb.done(); ro_b = rpb.done(); ro_b.parent = ob_b
    avalon_paint(family(ob_b), tag="Banquet")
    made.append(ob_b)

    # 2. HOTEL RECEPTION LOBBY & FUNCTIONAL ROYAL GUEST SUITES (`kings_bedchamber.png` aesthetic!)
    ps = Piece("Castle_Guest_Suites", coll)
    rps = Piece("Castle_Guest_Suites_Roof", coll)
    m, mr = ps.m, rps.m
    sx, sy, sl, sw, sh = 6.8, 3.2, 10.0, 12.8, 6.8
    shl, shw = sl * 0.5, sw * 0.5
    m.box(sx, sy, 0.08, sl + 0.4, sw + 0.4, 0.16, STONE)
    m.box(sx, sy + 2.2, 3.35, sl - 0.3, sw - 4.8, 0.20, TEAK)
    add_wainscot_and_tile_floor(m, sx, sy, 0.16, sl, sw, c1=PALE, c2=BEACH, wainscot=NAVY, rail=TEAK)
    add_plank_floor(m, sx, sy + 2.2, 3.45, sl - 0.3, sw - 4.8, c1=TEAK, c2=CLAY)
    add_wainscot_and_tile_floor(m, sx, sy + 2.2, 3.45, sl - 0.3, sw - 4.8, c1=TEAK, c2=CLAY, wainscot=NAVY, rail=CREAM, include_floor=False)

    wall_pierced(m, (sx - shl, sy + shw), (sx - shl, sy - shw), 0.16, sh - 0.16, 0.32, CREAM,
                 [{"kind": "door", "s": -3.2, "w": 1.75, "z0": 0.0, "z1": 2.65, "hinge_open": 75.0, "door_col": NAVY},
                  {"kind": "window", "s":  0.6, "w": 2.2, "z0": 1.0, "z1": 2.6},
                  {"kind": "window", "s":  3.6, "w": 2.2, "z0": 4.2, "z1": 5.8}],
                 trim_col=STONE, mul_col=TEAK, glass_col=CLEAR_GLASS)
    wall_pierced(m, (sx + shl, sy - shw), (sx + shl, sy + shw), 0.16, sh - 0.16, 0.32, CREAM,
                 [{"kind": "window", "s": -2.4, "w": 2.2, "z0": 1.0, "z1": 2.6},
                  {"kind": "window", "s":  2.4, "w": 2.2, "z0": 4.2, "z1": 5.8}],
                 trim_col=STONE, mul_col=TEAK, glass_col=CLEAR_GLASS)
    wall_pierced(m, (sx - shl, sy - shw), (sx + shl, sy - shw), 0.16, sh - 0.16, 0.32, CREAM,
                 [{"kind": "window", "s": -2.0, "w": 2.2, "z0": 1.0, "z1": 2.6},
                  {"kind": "window", "s":  2.0, "w": 2.2, "z0": 4.2, "z1": 5.8}],
                 trim_col=STONE, mul_col=TEAK, glass_col=CLEAR_GLASS)
    wall_pierced(m, (sx + shl, sy + shw), (sx - shl, sy + shw), 0.16, sh - 0.16, 0.32, CREAM,
                 [{"kind": "door", "s": -1.8, "w": 1.4, "z0": 0.0, "z1": 2.4, "hinge_open": 75.0, "door_col": TEAK}],
                 trim_col=STONE, mul_col=TEAK, glass_col=CLEAR_GLASS)
    add_flower_box(m, sx - 2.0, sy - shw, 0.92, w=1.8, facing="-y")

    wall_pierced(m, (sx - shl + 0.3, sy + 2.2), (sx + shl - 0.3, sy + 2.2), 3.45, 3.1, 0.20, CREAM,
                 [{"kind": "door", "s": -2.4, "w": 1.25, "z0": 0.0, "z1": 2.25, "hinge_open": 75.0, "door_col": TEAK},
                  {"kind": "door", "s":  2.4, "w": 1.25, "z0": 0.0, "z1": 2.25, "hinge_open": 75.0, "door_col": TEAK}],
                 trim_col=GOLD)

    # Rich Ground Hotel Lobby: Reception Counter, Key Rack, Lounge Sofas, Fringed Rug, Potted Plants & Trolley!
    add_slatted_counter(m, sx + 1.8, sy - 3.6, 0.18, length=3.8, col_body=NAVY, col_slat=TEAK, col_top=CREAM, rot_z=pi * 0.5)
    add_packed_bookcase(m, sx + 4.3, sy - 3.6, 0.18, w=2.2, h=2.1, rot_z=pi * 0.5)  # hotel key & ledger rack
    add_bordered_rug(m, sx - 0.8, sy - 3.6, 0.18, w=2.8, d=2.4, col=RED, trim=GOLD)
    add_sofa_with_pillows(m, sx - 1.6, sy - 5.2, 0.18, wd=1.8, col=NAVY, pillow=AMBER, rot_z=pi)
    add_potted_plant(m, sx + 3.8, sy - 5.4, 0.18, scale=0.95)
    m.cbox(sx - 3.4, sy - 4.4, 0.26, 1.35, 0.85, 0.14, GOLD, 0.02)
    m.cbox(sx - 3.4, sy - 4.4, 0.58, 0.85, 0.55, 0.48, TEAK, 0.03)  # leather suitcase on trolley
    m.rod((sx - 3.9, sy - 4.4, 0.28), (sx - 3.9, sy - 4.4, 1.65), 0.04, GOLD, 6)
    m.rod((sx - 2.9, sy - 4.4, 0.28), (sx - 2.9, sy - 4.4, 1.65), 0.04, GOLD, 6)
    m.rod((sx - 3.9, sy - 4.4, 1.65), (sx - 2.9, sy - 4.4, 1.65), 0.04, GOLD, 6)
    furn_staircase(m, (sx - 3.2, sy - 2.2), (sx - 3.2, sy + 0.2), 0.16, 3.45, width=1.6, col_step=TEAK, col_rail=GOLD)

    # Suite 101 Ground + 2nd Floor Functional Suites (`kings_bedchamber.png` hearth, tub, rugs, beds & paintings!)
    furn_bed(m, sx + 2.4, sy + 4.0, 0.18, col_frame=TEAK, col_blanket=NAVY)
    add_bordered_rug(m, sx + 0.4, sy + 4.0, 0.18, w=2.0, d=1.8, col=NAVY, trim=GOLD)
    furn_desk_and_chair(m, sx - 1.8, sy + 4.2, 0.18, col_desk=TEAK, has_monitor=False, rot_z=pi)

    # Level 2 Gallery Hallway (`y = sy + 0.2`) & Suite 201 / 202
    add_bordered_rug(m, sx - 2.4, sy + 3.0, 3.48, w=2.4, d=1.6, col=NAVY, trim=CREAM)
    add_bordered_rug(m, sx + 2.4, sy + 3.0, 3.48, w=2.4, d=1.6, col=IRONGREEN, trim=GOLD)
    furn_bed(m, sx - 2.4, sy + 4.8, 3.48, col_frame=GOLD, col_blanket=RED)
    furn_bed(m, sx + 2.4, sy + 4.8, 3.48, col_frame=TEAK, col_blanket=IRONGREEN)
    add_fireplace_hearth(m, sx - 0.2, sy + 5.7, 3.48, rot_z=0.0)
    add_sofa_with_pillows(m, sx - 3.8, sy + 3.4, 3.48, wd=1.1, col=RED, pillow=None, rot_z=-pi * 0.5)
    add_packed_bookcase(m, sx + 4.2, sy + 4.2, 3.48, w=1.6, h=2.0, rot_z=pi * 0.5)
    add_wall_painting(m, sx - 2.4, sy + shw - 0.25, 5.2, facing="-y", accent=PLUM)
    add_wall_painting(m, sx + 2.4, sy + shw - 0.25, 5.2, facing="-y", accent=GOLD)
    # Clawfoot royal bathtub & ducky in Suite 202 + writing desk on gallery landing!
    m.lathe([(3.52, 0.52, 0.35, sy + 0.2, sx - 0.2), (4.05, 0.62, 0.42, sy + 0.2, sx - 0.2)], SNOW, 10)
    m.ball(sx - 0.2, sy + 0.2, 4.02, 0.12, MARIGOLD, 6, 4)
    for px in (sx - 3.4, sx - 1.4):
        for py in (sy + 3.8, sy + 5.8):
            m.rod((px, py, 3.48), (px, py, 5.55), 0.06, GOLD, 6)
    m.box(sx - 2.4, sy + 4.8, 5.60, 2.2, 2.2, 0.14, RED)
    furn_desk_and_chair(m, sx + 2.4, sy + 0.2, 3.48, col_desk=TEAK, has_monitor=False, rot_z=0.0)
    add_pendant_saucer_lamp(mr, sx - 2.0, sy + 3.5, sh - 0.1, drop=0.95, r=0.48)
    add_pendant_saucer_lamp(mr, sx + 2.0, sy + 3.5, sh - 0.1, drop=0.95, r=0.48)

    build_signboard_3d(ps, "ROYAL GUEST SUITES", sx, sy - shw - 0.16, 6.2, 5.8, h=0.58,
                       bg=NAVY, trim=GOLD, ink=CREAM, facing="-y")
    add_gable_roof(mr, mr, sx, sy, sh, sl, sw, pitch_h=2.1, roof_col=SLATE, gable_col=CREAM, trim_col=CREAM, ridge_axis="y")
    mr.disc(sx, sy - shw + 0.05, sh + 1.0, 0.55, 0.12, GOLD, "y", 12)

    ob_s = ps.done(); ro_s = rps.done(); ro_s.parent = ob_s
    avalon_paint(family(ob_s), tag="Suites")
    made.append(ob_s)

    # Populate King, Duchess, Musicians, Chefs & Feast Guests right inside the Castle Keep!
    place_cast_crowd_figures(coll, [
        (bx - 0.5, by + 3.72, 0.42, pi, True),    # King on left Royal Throne
        (bx + 0.9, by + 3.72, 0.42, pi, True),    # Duchess on right Royal Throne
        (bx - 3.6, by - 2.2, 0.18, -pi * 0.5, True),  # Feast diners on West bench
        (bx - 3.6, by - 0.2, 0.18, -pi * 0.5, True),
        (bx + 3.4, by - 2.2, 0.18,  pi * 0.5, True),  # Feast diners on East bench
        (bx + 3.4, by - 0.2, 0.18,  pi * 0.5, True),
        (sx + 2.8, sy - 3.6, 0.18,  pi * 0.5, False), # Concierge behind lobby desk
        ( 0.0,     -9.6,     0.02,  pi, False),       # Guests admiring Courtyard Fountain
        ( 1.5,     -9.2,     0.02, -2.2, False),
    ], tag="Castle_Diners_Staff")
    return made


def build_secret_passage_and_joust(coll):
    """Candlelit Secret Stone Passage & Armory Vault + Spectator-Filled MedievalKingdom Jousting Lists."""
    made = []

    pp = Piece("Castle_Secret_Passages", coll)
    rpp = Piece("Castle_Secret_Passages_Roof", coll)
    m, mr = pp.m, rpp.m
    m.box(0.0, 11.4, 0.08, 18.6, 2.8, 0.16, SEAL)
    wall_pierced(m, (-9.0, 10.1), (9.0, 10.1), 0.16, 2.9, 0.24, STONE,
                 [{"kind": "door", "s": -4.0, "w": 1.45, "z0": 0.0, "z1": 2.4, "hinge_open": 75.0, "door_col": RUST_RED},
                  {"kind": "door", "s":  5.0, "w": 1.45, "z0": 0.0, "z1": 2.4, "hinge_open": 75.0, "door_col": TEAK}],
                 trim_col=COAL)
    wall_pierced(m, ( 9.0, 12.7), (-9.0, 12.7), 0.16, 2.9, 0.24, STONE, [], trim_col=COAL)
    for lx in (-7.2, -1.2, 2.2, 7.2):
        m.rod((lx, 12.45, 1.85), (lx, 12.25, 1.95), 0.04, INK, 6)
        m.ball(lx, 12.22, 2.08, 0.13, FIRE_GLOW, 6, 4)
    # Packed Treasure Vault: 2 open chests brimming with gold coins, barrels, knight armor stand & weapon racks!
    for cx_t in (-0.8, 1.0):
        m.cbox(cx_t, 11.8, 0.56, 1.35, 0.85, 0.72, TEAK, 0.04)
        m.cbox(cx_t, 11.8, 0.94, 1.15, 0.65, 0.16, GOLD, 0.02)
    furn_barrel(m, -2.5, 11.8, 0.16, r=0.34, h=0.88, col=TEAK)
    furn_barrel(m,  2.6, 11.8, 0.16, r=0.34, h=0.88, col=TEAK)
    m.box(-6.8, 12.1, 1.25, 1.8, 0.25, 1.8, TEAK)
    for swx in (-7.3, -6.8, -6.3):
        m.box(swx, 11.95, 1.35, 0.08, 0.06, 1.15, CHROME)
    add_packed_bookcase(m, 5.2, 12.2, 0.16, w=1.6, h=2.1, rot_z=0.0)
    pp.t.text("SECRET PASSAGE & TREASURE VAULT", 0.0, 11.4, 2.85, 0.30, GOLD, "-y", fit=11.0)
    mr.box(0.0, 11.4, 3.16, 18.8, 3.0, 0.20, STONE)

    ob_p = pp.done(); ro_p = rpp.done(); ro_p.parent = ob_p
    avalon_paint(family(ob_p), tag="SecretPassage")
    made.append(ob_p)

    pt = Piece("Castle_Tournament_Lists", coll)
    mt = pt.m
    jx, jy = 28.0, 0.0
    mt.cbox(jx, jy, 0.14, 9.2, 23.0, 0.14, BEACH, 0.04)
    for idx_r, ry_seg in enumerate(range(-8, 9, 2)):
        mt.box(jx, ry_seg, 0.68, 0.22, 1.9, 0.95, RED if idx_r % 2 == 0 else CREAM)
        mt.box(jx, ry_seg - 0.95, 0.68, 0.32, 0.28, 1.35, TEAK)
    mt.box(jx, jy, 1.22, 0.28, 18.5, 0.10, TEAK)
    for fx in (jx - 4.8, jx + 4.8):
        mt.box(fx, jy, 0.72, 0.16, 22.0, 0.95, TEAK)
    add_bunting_strand(mt, (jx - 4.8, -8.0, 3.8), (jx + 4.8, -8.0, 3.8), sag=0.45)
    add_bunting_strand(mt, (jx - 4.8,  8.0, 3.8), (jx + 4.8,  8.0, 3.8), sag=0.45)

    gx_b = jx + 6.8
    for tier in range(3):
        mt.box(gx_b + tier * 0.9, jy, 0.45 + tier * 0.45, 0.9, 14.0, 0.45, TEAK)
        mt.box(gx_b + tier * 0.9 - 0.1, jy, 0.72 + tier * 0.45, 0.6, 13.8, 0.10, RED if tier % 2 == 0 else CREAM)
    for sy_b in (-6.6, 0.0, 6.6):
        mt.rod((gx_b - 0.4, sy_b, 0.5), (gx_b - 0.4, sy_b, 3.4), 0.08, TEAK, 6)
        mt.rod((gx_b + 2.1, sy_b, 1.5), (gx_b + 2.1, sy_b, 3.9), 0.08, TEAK, 6)
    build_awning_strip(mt, gx_b + 0.85, jy, 3.9, 14.5, 0.0, out=2.8, drop=0.48, c1=RED, c2=CREAM, rot_z=pi * 0.5)

    mt.box(jx - 6.6, jy, 0.36, 3.4, 7.6, 0.56, STONE)
    for rx in (jx - 8.0, jx - 5.2):
        for ry in (-3.4, 3.4):
            mt.rod((rx, ry, 0.64), (rx, ry, 3.55), 0.08, GOLD, 6)
    mt.box(jx - 6.6, jy, 3.72, 3.8, 8.0, 0.25, RED)
    mt.box(jx - 6.6, jy, 3.92, 4.0, 8.2, 0.18, GOLD)
    for cy_s in (-2.0, 0.0, 2.0):
        mt.cbox(jx - 6.8, cy_s, 1.05, 0.9, 1.2, 0.85, PLUM, 0.04)

    for py_t, tcol, ttrim, lbl in ((14.2, RED, CREAM, "CRIMSON CHAMPION"),
                                   (-14.2, NAVY, CREAM, "AZURE CHALLENGER")):
        mt.lathe([(0.15, 2.4, 2.4, py_t, jx), (2.2, 2.4, 2.4, py_t, jx)], tcol, 10)
        mt.cone(jx, py_t, 2.2, 2.6, 0.05, 3.0, ttrim, n=10)
        mt.rod((jx, py_t, 5.15), (jx, py_t, 6.4), 0.05, GOLD, 6)
        mt.box(jx + 0.55, py_t, 5.95, 1.10, 0.06, 0.58, tcol)
        pt.t.text(lbl, jx, py_t - 2.55 if py_t < 0 else py_t + 2.55, 1.95, 0.28, GOLD,
                  "-y" if py_t < 0 else "+y", fit=4.4)

    for ay in (-11.0, -14.0):
        mt.disc(jx + 11.0, ay, 1.45, 0.72, 0.14, STRAW, "x", 12)
        mt.disc(jx + 10.92, ay, 1.45, 0.45, 0.04, RED, "x", 12)
        mt.disc(jx + 10.90, ay, 1.45, 0.18, 0.04, GOLD, "x", 12)

    mt.rod((jx - 3.0, -11.4, 0.15), (jx - 3.0, -11.4, 3.25), 0.12, TEAK, 6)
    mt.rod((jx + 3.0, -11.4, 0.15), (jx + 3.0, -11.4, 3.25), 0.12, TEAK, 6)
    build_signboard_3d(pt, "ROYAL JOUSTING LISTS", jx, -11.4, 3.1, 6.2, h=0.58, bg=RED, trim=GOLD, ink=CREAM, facing="-y")

    ob_t = pt.done()
    avalon_paint(family(ob_t), tag="Tournament")
    made.append(ob_t)

    made.append(build_warhorse_with_knight(
        coll, "Lists_Knight_Crimson", (jx - 1.65, -4.8, 0.21), 0.0, RED, GOLD, CHROME, MARIGOLD, horse_coat=SAIL))
    made.append(build_warhorse_with_knight(
        coll, "Lists_Knight_Azure", (jx + 1.65, 4.8, 0.21), pi, NAVY, CREAM, STEEL, TEAL, horse_coat=COAL))

    # Populate Cheering Tournament Spectators in Bleachers & Royal Box!
    spec_spots = [(jx - 6.6, cy_s, 0.65, -pi * 0.5, True) for cy_s in (-2.0, 0.0, 2.0)]
    for tier in range(3):
        for sy_sp in (-4.8, -2.4, 0.0, 2.4, 4.8):
            spec_spots.append((gx_b + tier * 0.9 - 0.1, sy_sp, 0.72 + tier * 0.45, pi * 0.5, True))
    place_cast_crowd_figures(coll, spec_spots, tag="Tournament_Crowd")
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
        shoot("castle_great_hall_eyelevel.png", (-6.8, -1.6, 2.1), (-6.8, 8.2, 2.0), 26, (1600, 860))
        for ob in bpy.data.objects:
            if ob.name.endswith("_Roof"):
                ob.hide_render = True
        shoot("castle_interiors_banquet_suites.png", (0.0, -24.0, 22.0), (0.0, 3.2, 2.0), 30, (1600, 860))
        shoot("castle_secret_and_joust.png", (14.0, -14.5, 31.0), (11.5, 6.0, 1.4), 25, (1600, 860))


if __name__ == "__main__":
    main()
