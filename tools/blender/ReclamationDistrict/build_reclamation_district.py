"""Avalon-style The Reclamation District (Rebuilt to Match Avalon1928 Craft & Facility Screenshots):
  - High-bay exposed I-beam & corrugated-truss MRF Sorting Hall (`#2`/`#3`/`#13`) w/ brick pilasters,
    alternating quoins, keystone clerestory windows (`add_avalon_window`), colorful trash-filled belts,
    orange/green trommel sorting towers, silver cyclone dust ducts & AC-cooled catwalk booth
  - Brick Garage & Weighbridge Gatehouse built w/ Avalon1928 `MOTOR ROW GARAGE` hinged doors, dentil
    cornice, corner quoins, gooseneck lamps & 2-post car lift
  - Vast Scrapyard (`#1`/`#5`/`#6`/`#12`) w/ multi-facet `surface()` jagged scrap piles, rows of wrecked
    sedans, rail spur roll-off dumpsters, towering animated `Scrap_Magnetic_Crane`, animated hydraulic
    `Scrap_Car_Crusher` & brick `1928` Salvage Shop (`add_avalon_awning_valance` & shopfront windows!)
  - Organic sculpted `surface()` Landfill Mountain (`#2`/`#9`/`#10`) w/ colorful waste clusters,
    bulldozer, excavator & seagulls + Brick Waste-to-Energy Plant & Retained SE Drainage Pit

Exports:
  ReclamationDistrict_Facility.blend
  ReclamationDistrict_Facility.glb
Renders:
  reclamation_overview.png
  reclamation_scrapyard_crusher.png
  reclamation_mrf_eyelevel.png
  reclamation_landfill_garage.png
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
    TEAK, TEAL, TIRE, TRIM, Builder, Piece, add_avalon_awning_valance,
    add_avalon_corner_quoins, add_avalon_dentil_cornice, add_avalon_window,
    add_gable_roof, add_pine_tree, add_slatted_counter,
    add_wainscot_and_tile_floor, avalon_paint, build_goosenecks,
    build_ocean_sheet, build_signboard_3d, clean_export_glb, family, fresh,
    furn_barrel, furn_staircase, wall_pierced,
)
from avalon_interior_kit import (
    add_packed_bookcase, add_pendant_saucer_lamp, add_plank_floor,
    place_cast_crowd_figures,
)

HERE = wk.kit.HERE = HERE_DIR
CYAN_GLOW = "4ef0ff"


def _add_organic_mound(m: Builder, cx, cy, z0, rx, ry, h, col, top_cols=None, seed=1.0):
    """True multi-facet sculpted surface() heap (scrap metal / landfill mountain) — never a traffic cone!"""
    rows = []
    rings = 6
    segs = 12
    for ri in range(rings + 1):
        t = ri / rings
        profile = (1.0 - t * 0.85) ** 0.72
        row = []
        for si in range(segs):
            a = si * tau / segs
            jag = 1.0 + 0.18 * sin(a * 3.0 + seed) * cos(t * 4.0 + seed)
            r_x = rx * profile * jag if ri < rings else 0.25
            r_y = ry * profile * jag if ri < rings else 0.25
            zz = z0 + h * (sin(t * pi * 0.5) ** 1.15) + (0.28 * sin(a * 5 + seed) * t * (1 - t) * h)
            row.append((cx + cos(a) * r_x, cy + sin(a) * r_y, zz))
        rows.append(row)
    m.surface(rows, col, closed=True, caps=True)
    if top_cols:
        for k, tc in enumerate(top_cols):
            ang = k * 1.37 + seed
            rr = 0.35 + (k % 3) * 0.24
            m.cbox(cx + cos(ang) * rx * rr, cy + sin(ang) * ry * rr, z0 + h * (1.0 - rr * 0.65),
                   0.85, 0.65, 0.42, tc, 0.06)


def _add_scrap_car(m: Builder, x, y, z0, col, rot_z=0.0, flat_crushed=False):
    sz = 0.22 if flat_crushed else 0.52
    m.box(x, y, z0 + sz * 0.5 + 0.14, 3.2, 1.52, sz, col, tilt_z=rot_z)
    if not flat_crushed:
        cr, sr = cos(rot_z), sin(rot_z)
        m.box(x - 0.15 * cr, y - 0.15 * sr, z0 + 0.88, 1.65, 1.36, 0.46, col, tilt_z=rot_z)
        m.box(x - 0.15 * cr, y - 0.15 * sr, z0 + 0.90, 1.72, 1.24, 0.28, GLASS, tilt_z=rot_z)
        for dy_h in (-0.48, 0.48):
            m.ball(x + 1.58 * cr - dy_h * sr, y + 1.58 * sr + dy_h * cr, z0 + 0.42, 0.10, LAMPGLOW, 6, 4)
    cr, sr = cos(rot_z), sin(rot_z)
    for wx in (-1.0, 1.0):
        for wy in (-0.74, 0.74):
            m.disc(x + wx * cr - wy * sr, y + wx * sr + wy * cr, z0 + 0.24, 0.24, 0.16, TIRE, "y", 8)


def _add_garbage_truck(m: Builder, x, y, z0, cab_col=SNOW, body_col=ORANGE, rot_z=0.0):
    cr, sr = cos(rot_z), sin(rot_z)
    def W(lx, ly, lz):
        return (x + lx * cr - ly * sr, y + lx * sr + ly * cr, z0 + lz)
    m.box(*W(0.0, 0.0, 0.62), 6.2, 2.25, 0.26, COAL, tilt_z=rot_z)
    m.box(*W(2.1, 0.0, 1.65), 1.75, 2.15, 1.85, cab_col, tilt_z=rot_z)
    m.box(*W(2.45, 0.0, 1.95), 1.15, 1.95, 0.65, GLASS, tilt_z=rot_z)
    m.ball(*W(2.1, 0.0, 2.70), 0.16, MARIGOLD, 7, 4)
    m.box(*W(-1.1, 0.0, 1.85), 4.2, 2.25, 2.15, body_col, tilt_z=rot_z)
    m.box(*W(-3.3, 0.0, 1.55), 0.85, 2.10, 1.45, MARIGOLD, tilt_z=rot_z)
    for wx in (-2.4, -0.8, 2.0):
        for wy in (-1.05, 1.05):
            m.disc(*W(wx, wy, 0.44), 0.44, 0.26, TIRE, "y", 10)


def build_yard_and_mrf_hall(coll):
    """Facility Apron, Freight Spur, Exposed I-Beam MRF Sorting Hall (#2/#3/#13) w/ Avalon1928 Brickwork!"""
    py = Piece("Rec_District_Yard", coll)
    my = py.m
    my.box(-13.0, 0.0, -0.15, 26.0, 48.0, 0.30, SLATE)
    my.box( 13.0, 5.0, -0.15, 26.0, 38.0, 0.30, SLATE)
    my.box(  3.5,-19.0,-0.15,  7.0, 10.0, 0.30, SLATE)
    my.box(0.0, 2.0, 0.02, 50.0, 4.2, 0.04, COAL)
    my.box(0.0, -1.0, 0.02, 4.2, 44.0, 0.04, COAL)
    # West Freight Siding (`X=-23.5`) w/ Red Ribbed Roll-Off Scrap Dumpsters (#1!)
    my.box(-23.5, 0.0, 0.04, 2.2, 45.0, 0.08, TEAK)
    for dx_r in (-0.65, 0.65):
        my.box(-23.5 + dx_r, 0.0, 0.12, 0.10, 45.0, 0.10, STEEL)
    for dy_c in (-16.5, -11.5, 14.5, 19.5):
        my.cbox(-23.5, dy_c, 0.95, 2.1, 4.2, 1.45, RUST_RED, 0.03)
        for rz_b in (-1.2, 0.0, 1.2):
            my.box(-22.4, dy_c + rz_b, 0.95, 0.12, 0.18, 1.35, MARIGOLD)
    # Weighbridge Truck Scale & Authentic 1928 Brick/Cream Gatehouse Booth!
    my.box(0.0, -18.5, 0.06, 4.4, 7.2, 0.12, STEEL)
    my.box(0.0, -18.5, 0.13, 3.8, 0.35, 0.04, MARIGOLD)
    my.box(3.4, -18.5, 1.35, 2.3, 2.5, 2.7, BRICK)
    add_avalon_corner_quoins(my, 3.4, -18.5, 2.3, 2.5, 0.0, 2.6, CREAM, TEAK)
    add_avalon_dentil_cornice(my, 3.4, -18.5, 2.3, 2.5, 2.75, CREAM, INK)
    add_avalon_window(my, 2.22, -18.5, 1.55, w=1.4, h=1.1, facing="-x", glass=GLASS, bars=1)
    build_signboard_3d(py, "WEIGHBRIDGE #1", 3.4, -19.8, 2.3, 2.8, h=0.44, bg=NAVY, trim=MARIGOLD, ink=GOLD, facing="-y")
    ob_y = py.done()
    avalon_paint(family(ob_y), tag="RecYard")

    # HIGH-BAY MATERIAL RECOVERY SORTING HALL (`Rec_MRF_Sorting_Hall`, Heritage Brick + Portal I-Beams #2/#3/#13!)
    pm = Piece("Rec_MRF_Sorting_Hall", coll)
    rpm = Piece("Rec_MRF_Sorting_Hall_Roof", coll)
    m, mr = pm.m, rpm.m
    mx, my_c, ml, mw, mh = -12.0, 14.0, 18.4, 16.0, 6.8
    hl, hw = ml * 0.5, mw * 0.5
    m.box(mx, my_c, 0.07, ml + 0.4, mw + 0.4, 0.14, STONE)
    m.box(mx, my_c, 0.18, ml + 0.16, mw + 0.16, 0.36, STONE)  # 1928 granite plinth
    wall_pierced(m, (mx - hl, my_c - hw), (mx + hl, my_c - hw), 0.14, mh - 0.14, 0.28, BRICK,
                 [{"kind": "door", "s": -4.2, "w": 3.2, "z0": 0.0, "z1": 3.6, "hinge_open": 80.0, "door_col": TEAL},
                  {"kind": "door", "s":  4.2, "w": 1.8, "z0": 0.0, "z1": 2.6, "hinge_open": 75.0, "door_col": NAVY},
                  {"kind": "window", "s": 0.0, "w": 3.2, "z0": 3.4, "z1": 5.4}],
                 trim_col=CREAM, mul_col=TEAK, glass_col=GLASS)
    wall_pierced(m, (mx + hl, my_c - hw), (mx + hl, my_c + hw), 0.14, mh - 0.14, 0.28, BRICK,
                 [{"kind": "window", "s": -3.2, "w": 2.4, "z0": 3.0, "z1": 5.2},
                  {"kind": "window", "s":  3.2, "w": 2.4, "z0": 3.0, "z1": 5.2}],
                 trim_col=CREAM, mul_col=TEAK, glass_col=GLASS)
    wall_pierced(m, (mx + hl, my_c + hw), (mx - hl, my_c + hw), 0.14, mh - 0.14, 0.28, BRICK, [], trim_col=CREAM)
    wall_pierced(m, (mx - hl, my_c + hw), (mx - hl, my_c - hw), 0.14, mh - 0.14, 0.28, BRICK,
                 [{"kind": "door", "s": 0.0, "w": 2.8, "z0": 0.0, "z1": 3.4, "hinge_open": 75.0, "door_col": STEEL}],
                 trim_col=CREAM, mul_col=TEAK, glass_col=GLASS)
    add_avalon_corner_quoins(m, mx, my_c, ml, mw, 0.14, mh - 0.2, CREAM, TEAK)
    add_avalon_dentil_cornice(mr, mx, my_c, ml, mw, mh + 0.1, CREAM, INK)
    build_goosenecks(m, [-6.5, -2.5, 2.5, 6.5], mx, my_c - hw, 4.6, dir_y=-1.0)
    build_signboard_3d(pm, "RECLAMATION MRF SORTING HALL", mx, my_c - hw - 0.24, 5.5, 11.2, h=0.68,
                       bg=NAVY, trim=GOLD, ink=CREAM, facing="-y")
    add_gable_roof(mr, mr, mx, my_c, mh + 0.22, ml, mw, pitch_h=2.0, roof_col=SLATE, gable_col=BRICK, trim_col=CREAM, ridge_axis="x")
    # Rooftop Truss Sign (`MRF` in rpm so lettering hides cleanly w/ Roof in cutaway!)
    for tr_x in (-3.0, 0.0, 3.0):
        mr.rod((mx + tr_x, my_c - hw + 0.6, mh + 0.3), (mx + tr_x, my_c - hw + 0.6, mh + 2.2), 0.05, INK, 5)
    mr.rod((mx - 3.6, my_c - hw + 0.6, mh + 2.1), (mx + 3.6, my_c - hw + 0.6, mh + 2.1), 0.05, INK, 5)
    rpm.t.text("SORTING PLANT", mx, my_c - hw + 0.56, mh + 1.5, 0.58, RED, "-y", fit=6.5)

    # Interior Green & Orange Multi-Tier MRF Sorting Plant, Overhead Silver Cyclone Ducts & Trash-Loaded Conveyors (#2/#3/#13!):
    for sx_t in (mx - 4.2, mx + 2.2):
        m.cbox(sx_t, my_c + 2.8, 2.25, 3.4, 3.0, 4.1, IRONGREEN, 0.05)
        m.cbox(sx_t, my_c + 2.8, 4.55, 3.0, 2.6, 1.35, ORANGE, 0.04)
        m.rod((sx_t, my_c + 4.2, 5.2), (sx_t, my_c + 5.8, 5.8), 0.28, CHROME, 8)  # silver pneumatic duct (#13!)
        m.disc(sx_t + 0.6, my_c + 4.8, 3.4, 0.85, 2.2, STEEL, "y", 10)
    m.box(mx - 1.0, my_c - 2.6, 1.35, 13.5, 1.25, 0.28, NAVY)
    for k_t in range(18):
        tx_t = mx - 6.8 + k_t * 0.68
        ty_t = my_c - 2.6 + (0.22 if k_t % 2 == 0 else -0.22)
        tcol = (SNOW, CYAN_GLOW, ORANGE, BRICK, LEAF, GOLD)[k_t % 6]
        m.cbox(tx_t, ty_t, 1.58, 0.42, 0.36, 0.26, tcol, 0.04)  # packed sorted waste parcels moving on belt!
    for kx_i in (mx - 4.2, mx + 2.2):
        m.box(kx_i, my_c - 0.1, 2.95, 1.25, 4.8, 0.28, ORANGE, tilt_x=radians(36))
    m.box(mx - 1.0, my_c - 0.9, 1.85, 12.8, 1.15, 0.12, MARIGOLD)  # yellow sorting catwalk (#3!)
    for rx_r in (-7.2, -4.0, -0.8, 2.4, 5.2):
        m.rod((mx + rx_r, my_c - 1.4, 1.9), (mx + rx_r, my_c - 1.4, 2.85), 0.035, GOLD, 5)
    m.rod((mx - 7.2, my_c - 1.4, 2.82), (mx + 5.2, my_c - 1.4, 2.82), 0.04, GOLD, 5)
    m.cbox(mx + 6.4, my_c - 3.6, 2.25, 3.0, 2.8, 2.4, CREAM, 0.03)
    m.box(mx + 6.4, my_c - 3.6, 2.45, 3.06, 2.2, 0.85, GLASS)
    m.box(mx + 6.4, my_c - 5.1, 2.05, 0.75, 0.35, 0.55, STEEL)

    ob_m = pm.done(); ro_m = rpm.done(); ro_m.parent = ob_m
    avalon_paint(family(ob_m), tag="MRFHall", emissive_hexes=wk.kit.EMISSIVE + (CYAN_GLOW,))
    return [ob_y, ob_m]


def build_scrapyard_and_salvage(coll):
    """Scrapyard Car Rows, Jagged `surface()` Scrap Heaps, Anim Magnetic Crane & Crusher + 1928 Salvage Shop!"""
    made = []
    ps = Piece("Rec_Scrapyard_And_Salvage", coll)
    rps = Piece("Rec_Scrapyard_Marketplace_Roof", coll)
    m, mr = ps.m, rps.m

    # Car Rows (#6) + 2 Jagged Multi-Facet Scrap Metal Heaps (#1/#12!) + Baled Steel Blocks
    for cx_s, cy_s, c_car, rot in (
        (-19.5, -3.5, RED, 0.05), (-19.5, -6.5, NAVY, -0.04), (-19.5, -9.5, GOLD, 0.08),
        (-15.5, -3.5, TEAL, -0.05), (-15.5, -6.5, CREAM, 0.04), (-15.5, -9.5, OLIVE, -0.06),
        (-11.5, -3.5, BRICK, 0.02), (-11.5, -6.5, SLATE, 0.0),
    ):
        _add_scrap_car(m, cx_s, cy_s, 0.02, c_car, rot)
    for bkx_i, bky_i, c_b in ((-7.5, -10.5, STEEL), (-7.5, -8.5, BRICK), (-7.5, -6.5, NAVY)):
        m.cbox(bkx_i, bky_i, 0.45, 1.9, 1.4, 0.65, c_b, 0.04)
    _add_organic_mound(m, -14.8, -12.6, 0.0, 3.2, 2.4, 2.5, STEEL, (BRICK, COAL, TEAL, GOLD), seed=1.7)
    _add_organic_mound(m, -18.8, -12.4, 0.0, 2.4, 2.0, 1.9, COAL, (STEEL, MARIGOLD, RED), seed=3.1)

    # Heavy Orange & Steel Braced Car Crusher (#5 top-right!)
    cx_cr, cy_cr = -9.5, -4.5
    m.cbox(cx_cr, cy_cr, 0.45, 4.4, 2.4, 0.85, STEEL, 0.04)
    _add_scrap_car(m, cx_cr, cy_cr, 0.78, SAIL, 0.0, flat_crushed=True)
    for gx_c in (-1.9, 1.9):
        for gy_c in (-1.0, 1.0):
            m.box(cx_cr + gx_c, cy_cr + gy_c, 1.85, 0.28, 0.28, 3.2, ORANGE)
    m.cbox(cx_cr, cy_cr, 3.55, 4.3, 2.3, 0.45, COAL, 0.03)
    m.rod((cx_cr, cy_cr, 3.55), (cx_cr, cy_cr, 4.55), 0.26, CHROME, 8)

    # Authentic Avalon 1928 SALVAGE & E-WASTE EMPORIUM (Brick, Alternating Quoins, Dentils, Valance Awning & Windows!)
    sx, sy, sl, sw, sh = -15.0, -18.0, 10.2, 7.6, 4.2
    shl, shw = sl * 0.5, sw * 0.5
    m.box(sx, sy, 0.16, sl + 0.18, sw + 0.18, 0.32, STONE)
    add_wainscot_and_tile_floor(m, sx, sy, 0.16, sl, sw, c1=PALE, c2=BEACH, wainscot=NAVY, rail=TEAK, include_floor=False)
    add_plank_floor(m, sx, sy, 0.16, sl, sw, c1=TEAK, c2=CLAY)
    wall_pierced(m, (sx - shl, sy + shw), (sx + shl, sy + shw), 0.16, sh - 0.16, 0.24, BRICK,
                 [{"kind": "door", "s": -1.8, "w": 1.65, "z0": 0.0, "z1": 2.5, "hinge_open": 78.0, "door_col": TEAK},
                  {"kind": "window", "s": 2.0, "w": 2.8, "z0": 0.85, "z1": 2.6}], trim_col=CREAM, mul_col=TEAK, glass_col=GLASS)
    wall_pierced(m, (sx + shl, sy - shw), (sx - shl, sy - shw), 0.16, sh - 0.16, 0.24, BRICK, [], trim_col=CREAM)
    wall_pierced(m, (sx - shl, sy - shw), (sx - shl, sy + shw), 0.16, sh - 0.16, 0.24, BRICK, [], trim_col=CREAM)
    wall_pierced(m, (sx + shl, sy + shw), (sx + shl, sy - shw), 0.16, sh - 0.16, 0.24, BRICK,
                 [{"kind": "window", "s": 0.0, "w": 2.4, "z0": 0.9, "z1": 2.6}], trim_col=CREAM, mul_col=TEAK, glass_col=GLASS)
    add_avalon_corner_quoins(m, sx, sy, sl, sw, 0.16, sh - 0.1, CREAM, TEAK)
    add_avalon_dentil_cornice(mr, sx, sy, sl, sw, sh + 0.1, CREAM, INK)
    add_avalon_awning_valance(m, sx + 1.4, sy + shw + 0.14, 2.95, 5.4, facing="+y", c1=RUST_RED, c2=CREAM, out=1.10)
    build_goosenecks(m, [-3.0, 0.0, 3.0], sx, sy + shw, 3.85, dir_y=1.0)
    add_slatted_counter(m, sx - 1.4, sy - 1.8, 0.18, length=3.4, col_body=NAVY, col_slat=TEAK, col_top=CREAM, rot_z=pi)
    add_packed_bookcase(m, sx + 2.4, sy - 2.6, 0.18, w=2.4, h=2.2, rot_z=pi)
    m.cbox(sx + 2.6, sy + 0.6, 0.92, 0.78, 0.78, 1.65, PLUM, 0.03)
    m.box(sx + 2.6, sy + 0.20, 1.25, 0.56, 0.04, 0.44, CYAN_GLOW)
    for tx_t in (-3.6, -2.6):
        m.disc(sx + tx_t, sy - 2.2, 0.55, 0.38, 0.22, TIRE, "y", 10)
    add_pendant_saucer_lamp(mr, sx, sy, sh - 0.06, drop=0.9, r=0.52)
    build_signboard_3d(ps, "SALVAGE & E-WASTE DEPOT", sx, sy + shw + 0.18, 3.55, 6.8, h=0.58,
                       bg=NAVY, trim=GOLD, ink=CREAM, facing="+y")
    add_gable_roof(mr, mr, sx, sy, sh + 0.22, sl, sw, pitch_h=1.45, roof_col=ROOFGREEN, gable_col=BRICK, trim_col=CREAM, ridge_axis="x")

    ob_s = ps.done(); ro_s = rps.done(); ro_s.parent = ob_s
    avalon_paint(family(ob_s), tag="ScrapSalvage", emissive_hexes=wk.kit.EMISSIVE + (CYAN_GLOW,))
    made.append(ob_s)

    # Animated Crusher Platen (`frames 1..160`)
    cp = Builder()
    cp.cbox(0.0, 0.0, 0.0, 3.8, 1.9, 0.42, ORANGE, 0.03)
    cp.rod((0.0, 0.0, 0.20), (0.0, 0.0, 1.35), 0.18, CHROME, 8)
    platen = cp.build_mesh("Scrap_Crusher_Platen", coll)
    platen.location = (cx_cr, cy_cr, 2.35)
    avalon_paint([platen], tag="CrusherPlaten")
    for fr, pz in ((1, 2.45), (50, 1.38), (90, 1.38), (140, 2.45), (160, 2.45)):
        platen.location = (cx_cr, cy_cr, pz)
        platen.keyframe_insert(data_path="location", frame=fr)
    made.append(platen)

    # Animated Magnetic Grapple Crane (#1!)
    cb = Builder()
    cb.cone(0.0, 0.0, 0.0, 1.35, 1.05, 1.25, COAL, n=10)
    cb.lathe([(1.25, 0.92, 0.92, 0.0, 0.0), (4.1, 0.78, 0.78, 0.0, 0.0)], MARIGOLD, 10)
    ped = cb.build_mesh("Scrap_Crane_Pedestal", coll)
    ped.location = (-13.5, -1.5, 0.0)
    avalon_paint([ped], tag="CranePed")

    ca = Builder()
    ca.cbox(0.0, 0.0, 0.95, 2.6, 2.1, 1.55, MARIGOLD, 0.05)
    ca.box(1.1, 0.65, 1.15, 0.95, 0.95, 1.25, GLASS)
    ca.rod((0.4, 0.0, 1.2), (3.8, 0.0, 4.6), 0.24, MARIGOLD, 8)
    ca.rod((3.8, 0.0, 4.6), (6.8, 0.0, 2.8), 0.18, MARIGOLD, 8)
    ca.rod((6.8, 0.0, 2.8), (6.8, 0.0, 1.15), 0.05, STEEL, 6)
    ca.disc(6.8, 0.0, 1.05, 0.95, 0.24, COAL, "z", 12)
    ca.box(6.8, 0.0, 0.72, 2.4, 1.25, 0.42, BRICK)
    arm = ca.build_mesh("Scrap_Magnetic_Crane", coll)
    arm.parent = ped
    arm.location = (0.0, 0.0, 4.1)
    avalon_paint([arm], tag="CraneArm")
    for fr, rz in ((1, radians(-35)), (80, radians(45)), (160, radians(-35))):
        arm.rotation_euler = (0.0, 0.0, rz)
        arm.keyframe_insert(data_path="rotation_euler", frame=fr)
    made.extend([ped, arm])
    return made


def build_landfill_garage_and_drain(coll):
    """Organic `surface()` Landfill Mountain (#2/#9/#10), Brick WTE Plant, 1928 Garage & Retained Drain Pit!"""
    made = []
    pl = Piece("Rec_Landfill_And_WTE", coll)
    ml = pl.m
    # Organic Sculpted Landfill Mound (`#2`/`#9`/`#10`) covered in multicolored waste heaps + Bulldozer + Seagulls!
    _add_organic_mound(ml, 16.5, 16.8, 0.0, 7.6, 5.8, 4.8, CLAY,
                       (TEAL, RED, MARIGOLD, NAVY, SNOW, ORANGE, GOLD, BRICK, LEAF), seed=2.4)
    ml.cbox(16.5, 16.8, 5.15, 2.2, 1.55, 1.15, MARIGOLD, 0.04)  # tracked bulldozer on ridge!
    ml.box(17.9, 16.8, 5.00, 0.45, 2.25, 0.85, COAL)
    ml.box(16.5, 15.95, 4.85, 2.1, 0.38, 0.52, INK)
    ml.box(16.5, 17.65, 4.85, 2.1, 0.38, 0.52, INK)
    for gx, gy, gz in ((14.5, 15.2, 7.6), (17.2, 17.8, 8.3), (19.0, 15.8, 7.9)):
        ml.box(gx - 0.18, gy, gz, 0.38, 0.10, 0.05, SNOW, tilt_y=0.35)
        ml.box(gx + 0.18, gy, gz, 0.38, 0.10, 0.05, SNOW, tilt_y=-0.35)

    # Brick & Stone Waste-to-Energy Plant w/ Avalon1928 Clerestory Windows, Quoins & Dentil Cornice!
    ml.box(5.8, 16.5, 2.7, 5.8, 7.2, 5.4, SLATE)
    add_avalon_corner_quoins(ml, 5.8, 16.5, 5.8, 7.2, 0.0, 5.2, CREAM, STEEL)
    add_avalon_dentil_cornice(ml, 5.8, 16.5, 5.8, 7.2, 5.4, CREAM, INK)
    add_avalon_window(ml, 4.4, 12.88, 3.2, w=1.4, h=1.8, facing="-y", glass=GLOW, bars=1)
    add_avalon_window(ml, 7.2, 12.88, 3.2, w=1.4, h=1.8, facing="-y", glass=GLOW, bars=1)
    ml.lathe([(5.4, 0.65, 0.65, 16.5, 5.8), (10.0, 0.45, 0.45, 16.5, 5.8)], BRICK, 12)
    ml.band(9.4, 0.48, 0.48, 0.35, MARIGOLD, 16.5, 5.8, 12)
    build_signboard_3d(pl, "WASTE-TO-ENERGY PLANT", 5.8, 12.6, 4.5, 5.4, h=0.48, bg=INK, trim=MARIGOLD, ink=LAMPGLOW, facing="-y")
    for dx_h in (4.5, 6.0, 7.5):
        for dy_h in (7.5, 9.2):
            furn_barrel(ml, dx_h, dy_h, 0.02, r=0.30, h=0.84, col=MARIGOLD if (int(dx_h + dy_h) % 2 == 0) else INK)
    ob_l = pl.done()
    avalon_paint(family(ob_l), tag="LandfillWTE")
    made.append(ob_l)

    # MOTOR ROW STYLE MUNICIPAL GARAGE & DISPATCH (`1928_buildings_2.png`!)
    pg = Piece("Rec_Collection_Depot_Garage", coll)
    rpg = Piece("Rec_Collection_Depot_Garage_Roof", coll)
    mg, mgr = pg.m, rpg.m
    gx, gy, gl, gw, gh = 13.0, -9.2, 14.0, 9.8, 4.8
    ghl, ghw = gl * 0.5, gw * 0.5
    mg.box(gx, gy, 0.0, gl + 0.18, gw + 0.18, 0.32, STONE)
    add_wainscot_and_tile_floor(mg, gx, gy, 0.16, gl, gw, c1=PALE, c2=SLATE, wainscot=NAVY, rail=MARIGOLD)
    wall_pierced(mg, (gx - ghl, gy + ghw), (gx + ghl, gy + ghw), 0.16, gh - 0.16, 0.26, PALE,
                 [{"kind": "door", "s": -3.2, "w": 3.4, "z0": 0.0, "z1": 3.6, "hinge_open": 82.0, "door_col": TEAL},
                  {"kind": "door", "s":  3.2, "w": 2.0, "z0": 0.0, "z1": 2.8, "hinge_open": 75.0, "door_col": NAVY}],
                 trim_col=CREAM, mul_col=TEAK, glass_col=GLASS)
    wall_pierced(mg, (gx + ghl, gy - ghw), (gx - ghl, gy - ghw), 0.16, gh - 0.16, 0.26, PALE,
                 [{"kind": "window", "s": -3.2, "w": 2.6, "z0": 1.0, "z1": 2.8},
                  {"kind": "window", "s":  3.2, "w": 2.6, "z0": 1.0, "z1": 2.8}],
                 trim_col=CREAM, mul_col=TEAK, glass_col=GLASS)
    wall_pierced(mg, (gx - ghl, gy - ghw), (gx - ghl, gy + ghw), 0.16, gh - 0.16, 0.26, PALE, [], trim_col=CREAM)
    wall_pierced(mg, (gx + ghl, gy + ghw), (gx + ghl, gy - ghw), 0.16, gh - 0.16, 0.26, PALE, [], trim_col=CREAM)
    add_avalon_corner_quoins(mg, gx, gy, gl, gw, 0.16, gh - 0.1, CREAM, TEAK)
    add_avalon_dentil_cornice(mgr, gx, gy, gl, gw, gh + 0.1, CREAM, INK)
    build_goosenecks(mg, [-4.5, -1.5, 1.5, 4.5], gx, gy + ghw, 4.4, dir_y=1.0)
    for lx_p in (gx - 4.8, gx - 2.2):
        mg.box(lx_p, gy - 0.6, 1.45, 0.28, 0.28, 2.7, RED)
    mg.box(gx - 3.5, gy - 0.6, 1.45, 2.8, 0.24, 0.14, COAL)
    _add_scrap_car(mg, gx - 3.5, gy - 0.6, 1.50, TEAL, 0.0)
    add_slatted_counter(mg, gx + 3.2, gy - 1.5, 0.18, length=3.4, col_body=NAVY, col_slat=MARIGOLD, col_top=CREAM)
    add_packed_bookcase(mg, gx + 4.8, gy - 3.8, 0.18, w=2.2, h=2.1, rot_z=pi)
    add_pendant_saucer_lamp(mgr, gx, gy, gh - 0.08, drop=0.95, r=0.52)
    build_signboard_3d(pg, "MUNICIPAL GARAGE & DISPATCH", gx, gy + ghw + 0.20, 4.2, 8.2, h=0.58,
                       bg=NAVY, trim=GOLD, ink=CREAM, facing="+y")
    add_gable_roof(mgr, mgr, gx, gy, gh + 0.22, gl, gw, pitch_h=1.5, roof_col=ROOFGREEN, gable_col=PALE, trim_col=CREAM, ridge_axis="x")
    _add_garbage_truck(mg, 9.0, -0.5, 0.02, cab_col=SNOW, body_col=ORANGE, rot_z=pi * 0.5)
    ob_g = pg.done(); ro_g = rpg.done(); ro_g.parent = ob_g
    avalon_paint(family(ob_g), tag="DepotGarage")
    made.append(ob_g)

    # Retained SE Underground Drainage Pit (`Z=-3.2`)
    pd = Piece("Rec_Underground_Drainage_Tunnel", coll)
    md = pd.m
    furn_staircase(md, (21.5, -14.2), (21.5, -19.5), 0.02, -3.2, width=1.9, col_step=STEEL, col_rail=MARIGOLD)
    md.box(15.5, -19.0, -3.35, 18.0, 10.0, 0.30, COAL)
    md.box(15.5, -14.2, -1.65, 18.0, 0.40, 3.4, SLATE)
    md.box( 6.8, -19.0, -1.65, 0.40, 10.0, 3.4, SLATE)
    md.box(24.3, -19.0, -1.65, 0.40, 10.0, 3.4, SLATE)
    md.box(15.5, -23.8, -1.65, 18.0, 0.40, 3.4, SLATE)
    for px_d in (9.5, 13.0, 16.5):
        md.rod((px_d, -23.3, -2.2), (px_d, -23.3, -0.6), 0.16, RUST_RED, 8)
        md.disc(px_d, -23.05, -1.4, 0.28, 0.06, MARIGOLD, "y", 10)
    md.box(14.5, -19.0, -3.05, 14.0, 1.4, 0.16, STEEL)
    ob_d = pd.done()
    avalon_paint(family(ob_d), tag="DrainTunnel")
    made.append(ob_d)

    dw = build_ocean_sheet("Reclamation_DrainWater", coll, 17.0, 8.8, z_water=-3.05, nx=18, ny=10, amp=0.028, tag="DrainWater")
    dw.location = (15.5, -19.0, 0.0)
    made.append(dw)

    place_cast_crowd_figures(coll, [
        (-13.0, 13.1, 1.92, pi, False),
        ( -9.5, 13.1, 1.92, pi, False),
        (-14.5, -19.0, 0.18, 0.0, False),
        ( 16.2, -11.0, 0.18, pi, False),
        (  6.5, -18.5, 0.02, -0.4, False),
        ( 12.5, -19.0, -2.95, pi, False),
    ], tag="Reclamation_Crowd_Figures")
    return made


def main():
    coll = fresh("ReclamationDistrict_Facility")
    c_mrf = bpy.data.collections.new("Reclamation_Yard_And_MRF")
    c_scr = bpy.data.collections.new("Reclamation_Scrapyard_Machinery")
    c_lnd = bpy.data.collections.new("Reclamation_Landfill_And_Depot")
    for c in (c_mrf, c_scr, c_lnd):
        bpy.context.scene.collection.children.link(c)

    build_yard_and_mrf_hall(c_mrf)
    build_scrapyard_and_salvage(c_scr)
    build_landfill_garage_and_drain(c_lnd)

    clean_export_glb(HERE / "ReclamationDistrict_Facility.glb")
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "ReclamationDistrict_Facility.blend"), compress=True)
    print(f"Exported {HERE / 'ReclamationDistrict_Facility.blend'} and .glb")

    if "--no-renders" not in sys.argv:
        from avalon1928_kit import stage, shoot
        stage(sun=(45, 10, 145), strength=3.0, sky="a9c8d8", sky_strength=0.80)
        shoot("reclamation_overview.png", (0.0, -52.0, 36.0), (0.0, 1.0, 1.0), 28, (1600, 860))
        shoot("reclamation_scrapyard_crusher.png", (-27.0, -24.0, 14.5), (-12.5, -6.0, 1.8), 28, (1600, 860))
        for ob in bpy.data.objects:
            if ob.name.endswith("_Roof") or "_Roof_" in ob.name:
                ob.hide_render = True
                for ch in ob.children:
                    ch.hide_render = True
        shoot("reclamation_mrf_eyelevel.png", (-20.0, 1.5, 9.5), (-10.5, 14.0, 2.2), 26, (1600, 860))
        shoot("reclamation_landfill_garage.png", (30.0, -30.0, 15.5), (13.0, -4.0, 0.5), 28, (1600, 860))


if __name__ == "__main__":
    main()
