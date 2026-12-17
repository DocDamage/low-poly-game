"""Avalon-style Underground Shopping District: Shops, Apartments, Street Performers & Secret Businesses (Blender 5.3).

Exports:
  UndergroundShoppingDistrict_Concourse.blend
  UndergroundShoppingDistrict_Concourse.glb
Renders:
  underground_overview.png
  underground_shops_secret.png
  underground_apartments_plaza.png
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
    SNOW, STEEL, STONE, STRAW, TEAK, TEAL, TIRE, TRIM, WATER_DEEP, WATER_SURFACE,
    BEACH, PALE, ROOFGREEN, LAWN, HEDGE, Builder, Piece, avalon_paint,
    build_awning_strip, build_cornice, build_goosenecks, build_ocean_sheet,
    build_quoins, build_signboard_3d, clean_export_glb, family, fresh,
    furn_bar_counter, furn_barrel, furn_bed, furn_desk_and_chair,
    furn_staircase, furn_table_and_stools, wall_pierced, add_avalon_lamp,
    add_avalon_tree, add_bunting_strand, add_flower_box, add_gable_roof,
    add_ashlar_relief, add_wainscot_and_tile_floor, add_slatted_counter,
)
from build_underground_cast import CYAN_GLOW

HERE = wk.kit.HERE = HERE_DIR


def build_concourse_and_entry(coll):
    """Subterranean cobbled arcade floor, cast-iron vault ribs, fountain, performer stage & surface kiosk stairs."""
    p = Piece("Underground_Concourse", coll)
    rp = Piece("Underground_VaultRoof", coll)
    m, mr = p.m, rp.m

    # Subterranean cobblestone concourse deck & checkered promenade tiles (Story/Bell-Street contrast)
    m.box(0.0, 0.0, -0.25, 62.0, 34.0, 0.50, SEAL)
    for gx in range(-12, 13):
        for gy in range(-7, 8):
            m.box(gx * 2.1, gy * 2.1, 0.01, 2.02, 2.02, 0.03, PALE if (gx + gy) % 2 == 0 else SLATE)
    # Promenade brick curbing & lush potted Avalon plaza trees!
    for tx_p, ty_p in ((-7.2, 4.0), (7.2, 4.0), (-7.2, -7.8), (7.2, -7.8)):
        m.lathe([(0.0, 0.95, 0.95, ty_p, tx_p), (0.65, 1.05, 1.05, ty_p, tx_p)], STONE, 10)
        add_avalon_tree(m, tx_p, ty_p, 0.58, scale=0.82)
    # Outer brick & sandstone subterranean retaining walls + ashlar relief blocks
    m.box(0.0, -16.8, 3.2, 62.0, 0.6, 6.4, BRICK)
    m.box(-30.6, 0.0, 3.2, 0.6, 34.0, 6.4, BRICK)
    m.box( 30.6, 0.0, 3.2, 0.6, 34.0, 6.4, BRICK)
    m.box(-18.6, 16.8, 3.2, 24.4, 0.6, 6.4, BRICK)
    m.box( 18.6, 16.8, 3.2, 24.4, 0.6, 6.4, BRICK)
    add_ashlar_relief(m, -29.0, 16.4, -7.0, 16.4, 0.2, 5.8, "-y", STONE)
    add_ashlar_relief(m,   7.0, 16.4, 29.0, 16.4, 0.2, 5.8, "-y", STONE)
    # Plaza benches & Bell-Street newsstand booth near Busker Stage
    for bx_p in (-7.2, 7.2):
        m.box(bx_p, -1.8, 0.42, 0.65, 1.95, 0.10, TEAK)
        m.box(bx_p - 0.28, -1.8, 0.72, 0.08, 1.95, 0.55, TEAK)
        m.box(bx_p, -2.65, 0.22, 0.55, 0.10, 0.44, INK)
        m.box(bx_p, -0.95, 0.22, 0.55, 0.10, 0.44, INK)

    # Grand Surface Entrance Plaza (Z = +5.6) + Wide Split Granite Staircases descending to Z = 0.0!
    m.box(0.0, 14.5, 5.45, 13.0, 6.2, 0.35, STONE)
    # Avalon wrought-iron surface arcade kiosk arch ("LOWER AVALON ARCADE")
    for sx in (-4.8, 4.8):
        m.box(sx, 12.2, 7.6, 0.45, 0.45, 4.0, INK)
        m.ball(sx, 12.2, 9.75, 0.22, LAMPGLOW, 8, 5)
    m.cbox(0.0, 12.2, 8.95, 10.6, 0.42, 1.15, NAVY, 0.06)
    p.t.text("LOWER AVALON ARCADE", 0.0, 11.96, 8.95, 0.56, GOLD, "-y", fit=9.2)
    # Twin side staircases & central glowing escalator track connecting surface (+5.45) to concourse (0.0)
    for sx in (-3.2, 3.2):
        for st in range(14):
            sy_s = 11.8 - st * 0.48
            sz_s = (5.45 - 0.18) * (1.0 - st / 14.0)
            m.box(sx, sy_s, sz_s * 0.5, 2.3, 0.50, sz_s + 0.18, STONE)
        for rx in (sx - 1.12, sx + 1.12):
            m.box(rx, 8.6, 3.65, 0.10, 7.6, 0.12, GOLD, tilt_x=radians(-38))
            m.box(rx, 11.9, 5.95, 0.10, 0.10, 1.05, GOLD)
            m.box(rx, 5.2, 0.55, 0.10, 0.10, 1.05, GOLD)
    m.box(0.0, 8.6, 2.75, 1.65, 7.4, 0.45, COAL, tilt_x=radians(-37))
    for sx in (-0.85, 0.85):
        m.box(sx, 8.6, 3.25, 0.16, 7.4, 0.55, CHROME, tilt_x=radians(-37))

    # Central Street Performer Busker Stage (x = -3.8, y = -1.5)
    m.lathe([(0.0, 3.2, 3.2, -1.5, -3.8), (0.34, 3.0, 3.0, -1.5, -3.8)], BRICK, 16)
    m.lathe([(0.34, 2.6, 2.6, -1.5, -3.8), (0.38, 2.6, 2.6, -1.5, -3.8)], TEAK, 16)
    m.box(-5.6, -1.5, 0.72, 0.65, 0.85, 0.72, INK)  # amp stack
    m.disc(-5.26, -1.5, 0.84, 0.22, 0.05, CHROME, "x", 10)
    m.cbox(-2.1, -2.5, 0.44, 0.62, 0.42, 0.12, CLAY, 0.02)  # open tip case
    m.box(-2.1, -2.5, 0.51, 0.48, 0.28, 0.03, GOLD)
    p.t.text("BUSKER PLAZA", -3.8, -4.55, 0.24, 0.24, GOLD, "-y")

    # Hollow Cobblestone Fountain Pool w/ Translucent Water Sheet (x = +4.2, y = -2.0)
    fx, fy = 4.2, -2.0
    m.lathe([(0.0, 2.55, 2.55, fy, fx), (0.10, 2.55, 2.55, fy, fx)], WATER_DEEP, 16)  # submerged dark blue bed
    for k in range(16):
        a = k * tau / 16
        m.box(fx + 2.62 * cos(a), fy + 2.62 * sin(a), 0.28, 1.12, 0.42, 0.56, STONE, tilt_z=a + pi * 0.5)
    for k in range(8):
        a = k * tau / 8
        m.ball(fx + 1.4 * cos(a), fy + 1.4 * sin(a), 0.16, 0.18, GOLD if k % 3 == 0 else STONE, 6, 4)
    m.lathe([(0.05, 0.45, 0.45, fy, fx), (1.35, 0.28, 0.28, fy, fx)], STONE, 12)
    m.lathe([(1.35, 0.95, 0.95, fy, fx), (1.52, 1.05, 1.05, fy, fx)], COPPER, 12)

    # Ornate 3-Globe Avalon Promenade Lamps, Overhead Bunting Strands & Cast-Iron Vault Ribs!
    for lx in (-8.5, 8.5):
        for ly in (-9.8, 2.6):
            add_avalon_lamp(m, lx, ly, 0.0, h=3.8, post_col=INK)
    for lx in (-8.5, -1.2, 8.5):
        mr.box(lx, 0.0, 6.6, 0.35, 32.0, 0.45, COAL)
    add_bunting_strand(m, (-9.8, 2.5, 3.7),  (9.8, 2.5, 3.7),  sag=0.55)
    add_bunting_strand(m, (-9.8, -5.8, 3.7), (9.8, -5.8, 3.7), sag=0.55)
    add_bunting_strand(m, (-9.8, -9.8, 3.7), (9.8, -9.8, 3.7), sag=0.55)
    mr.box(0.0, -10.5, 6.75, 58.0, 0.45, 0.35, COAL)
    mr.box(0.0,  2.5,  6.75, 58.0, 0.45, 0.35, COAL)

    ob = p.done(); ro = rp.done(); ro.parent = ob
    avalon_paint(family(ob), tag="Concourse", emissive_hexes=wk.kit.EMISSIVE + (CYAN_GLOW, FIRE_GLOW))
    fw = build_ocean_sheet("Underground_FountainWater", coll, 5.0, 5.0, z_water=0.38, nx=16, ny=16, amp=0.014, tag="FW")
    for v in fw.data.vertices:
        r = math.hypot(v.co.x, v.co.y)
        if r > 2.44:
            s = 2.44 / r
            v.co.x *= s
            v.co.y *= s
    fw.data.update()
    fw.location = (fx, fy, 0.0)
    return ob


def build_underground_shop(coll, name, cx, cy, wall_col, trim_col, awning_c1, awning_c2,
                           title, sign_bg, facing="-y", interior="curios", secret_east=False, secret_west=False):
    """Build a hollow walkable Avalon underground shop w/ pierced facade, hidden door support & removable *_Roof."""
    p = Piece(name, coll)
    rp = Piece(f"{name}_Roof", coll)
    m, mr = p.m, rp.m

    L, Wd, H = 9.0, 8.0, 3.8
    hl, hw = L * 0.5, Wd * 0.5
    m.box(cx, cy, 0.06, L + 0.4, Wd + 0.4, 0.12, STONE)

    # Promenade-facing wall (facing="+x" or "-x" toward center x=0 promenade!)
    front_x_dir = 1.0 if facing == "+x" else -1.0
    if facing == "+x":
        # East wall faces center concourse (+X): wall from (cx+hl, cy-hw)->(cx+hl, cy+hw)
        wall_pierced(m, (cx + hl, cy - hw), (cx + hl, cy + hw), 0.12, H - 0.12, 0.22, wall_col,
                     [{"kind": "door", "s": -1.8, "w": 1.45, "z0": 0.0, "z1": 2.35, "hinge_open": 75.0, "door_col": TEAK},
                      {"kind": "window", "s": 1.6, "w": 2.8, "z0": 0.85, "z1": 2.55}],
                     trim_col=trim_col, mul_col=INK, glass_col=CLEAR_GLASS)
        back_ops = [{"kind": "door", "s": 0.0, "w": 1.4, "z0": 0.0, "z1": 2.35, "hinge_open": 72.0, "door_col": TEAK}] if secret_west else []
        wall_pierced(m, (cx - hl, cy + hw), (cx - hl, cy - hw), 0.12, H - 0.12, 0.22, wall_col, back_ops,
                     trim_col=trim_col, mul_col=INK, glass_col=CLEAR_GLASS)
    else:
        # West wall faces center concourse (-X): wall from (cx-hl, cy+hw)->(cx-hl, cy-hw)
        wall_pierced(m, (cx - hl, cy + hw), (cx - hl, cy - hw), 0.12, H - 0.12, 0.22, wall_col,
                     [{"kind": "door", "s": -1.8, "w": 1.45, "z0": 0.0, "z1": 2.35, "hinge_open": 75.0, "door_col": TEAK},
                      {"kind": "window", "s": 1.6, "w": 2.8, "z0": 0.85, "z1": 2.55}],
                     trim_col=trim_col, mul_col=INK, glass_col=CLEAR_GLASS)
        back_ops = [{"kind": "door", "s": 0.0, "w": 1.4, "z0": 0.0, "z1": 2.35, "hinge_open": 72.0, "door_col": TEAK}] if secret_east else []
        wall_pierced(m, (cx + hl, cy - hw), (cx + hl, cy + hw), 0.12, H - 0.12, 0.22, wall_col, back_ops,
                     trim_col=trim_col, mul_col=INK, glass_col=CLEAR_GLASS)

    # North & South party walls (window on alley side!)
    wall_pierced(m, (cx - hl, cy - hw), (cx + hl, cy - hw), 0.12, H - 0.12, 0.22, wall_col,
                 [{"kind": "window", "s": 0.0, "w": 2.4, "z0": 0.95, "z1": 2.55}], trim_col=trim_col, mul_col=INK, glass_col=CLEAR_GLASS)
    wall_pierced(m, (cx + hl, cy + hw), (cx - hl, cy + hw), 0.12, H - 0.12, 0.22, wall_col,
                 [{"kind": "window", "s": 0.0, "w": 2.4, "z0": 0.95, "z1": 2.55}], trim_col=trim_col, mul_col=INK, glass_col=CLEAR_GLASS)

    build_quoins(m, cx, cy, L, Wd, 0.12, H - 0.15, col1=trim_col, col2=INK)
    # Checkered interior shop floor & Story wainscoting + window flower boxes
    add_wainscot_and_tile_floor(m, cx, cy, 0.12, L, Wd, c1=PALE, c2=BEACH, wainscot=sign_bg, rail=TEAK)
    add_flower_box(m, cx, cy - hw, 0.85, w=1.8, facing="-y")
    add_flower_box(m, cx, cy + hw, 0.85, w=1.8, facing="+y")
    sx_face = cx + front_x_dir * (hl + 0.18)
    m.cbox(sx_face, cy, 3.25, 0.24, 6.4, 0.68, sign_bg, 0.04)
    p.t.text(title, sx_face + front_x_dir * 0.14, cy, 3.25, 0.36, GOLD, facing, fit=5.6)

    # Awning facing promenade
    build_awning_strip(m, cx + front_x_dir * (hl + 0.05), cy, 2.75, 5.2, 0.0, out=0.95, drop=0.32,
                       c1=awning_c1, c2=awning_c2, rot_z=radians(-90 if facing == "+x" else 90))

    # Rich Stocked Story-Style Interior per Shop!
    if interior == "curios":
        add_slatted_counter(m, cx - 1.5, cy + 1.4, 0.15, length=3.0, col_body=NAVY, col_slat=TEAK, col_top=CREAM)
        m.box(cx - 2.6, cy - 2.4, 1.25, 0.9, 0.9, 2.2, TEAK)
        m.disc(cx - 2.12, cy - 2.4, 1.85, 0.32, 0.06, GOLD, "x", 12)
        furn_table_and_stools(m, cx + 1.2, cy - 1.8, 0.15, top_col=TEAK, stool_col=BRICK, n_stools=3)
    elif interior == "vinyl":
        add_slatted_counter(m, cx - 1.5, cy + 1.8, 0.15, length=3.2, col_body=PLUM, col_slat=TEAK, col_top=CYAN_GLOW)
        for bx in (-1.2, 0.8):
            m.box(cx + bx, cy - 1.8, 0.55, 1.4, 0.9, 0.85, TEAK)
            for c_v, dy in ((RED, -0.2), (GOLD, 0.0), (CYAN_GLOW, 0.2)):
                m.box(cx + bx, cy - 1.8 + dy, 1.06, 0.95, 0.05, 0.36, c_v)
    elif interior == "noodles":
        add_slatted_counter(m, cx + 1.4, cy + 0.5, 0.15, length=4.2, col_body=RUST_RED, col_slat=TEAK, col_top=CREAM, rot_z=pi * 0.5)
        for ly in (-1.6, 1.6):
            m.ball(cx - 1.2, cy + ly, 2.65, 0.34, LAMPGLOW, 8, 6)
        furn_table_and_stools(m, cx - 1.6, cy - 1.8, 0.15, top_col=RED, stool_col=GOLD, n_stools=4)
    elif interior == "books":
        for by in (-2.6, 2.6):
            m.box(cx, cy + by, 1.35, 4.6, 0.55, 2.4, TEAK)
            for bi in range(8):
                m.box(cx - 1.8 + bi * 0.5, cy + by - 0.12 * (1 if by > 0 else -1), 1.45, 0.38, 0.32, 0.32,
                      (RED, NAVY, GOLD, IRONGREEN)[bi % 4])
        m.cbox(cx - 1.2, cy, 0.17, 2.8, 2.2, 0.03, PLUM, 0.01)  # fringed reading rug
        furn_table_and_stools(m, cx - 1.2, cy, 0.18, top_col=TEAK, stool_col=IRONGREEN, n_stools=4)

    build_cornice(mr, cx, cy, H + 0.06, L + 0.2, Wd + 0.2, col=trim_col, cap_col=INK)
    add_gable_roof(mr, mr, cx, cy, H + 0.16, L, Wd, pitch_h=1.45, roof_col=ROOFGREEN if interior != "vinyl" else PLUM, gable_col=wall_col, ridge_axis="x" if facing in ("+x", "-x") else "y")

    ob = p.done(); ro = rp.done(); ro.parent = ob
    avalon_paint(family(ob), tag=name, emissive_hexes=wk.kit.EMISSIVE + (CYAN_GLOW, FIRE_GLOW))
    return ob


def build_apartments_and_secrets(coll):
    """2-story walkable Underground Loft Apartments + 3 hidden hollow Secret Underworld Businesses (*_Roof)."""
    made = []

    # 1. 2-Story Underground Loft Apartments (`Building_LoftApartments` at NW cx=-23.5, cy=+6.5)
    pa = Piece("Building_LoftApartments", coll)
    ra = Piece("Building_LoftApartments_Roof", coll)
    m, mr = pa.m, ra.m
    cx, cy = -24.0, 6.5
    L, Wd, H = 9.0, 8.8, 6.4
    hl, hw = L * 0.5, Wd * 0.5
    m.box(cx, cy, 0.08, L + 0.4, Wd + 0.4, 0.16, STONE)
    m.box(cx, cy, 3.20, L, Wd, 0.18, TEAK)  # Level 2 floor slab
    # Ground Lobby & South stairs to Level 2 Apt
    wall_pierced(m, (cx + hl, cy - hw), (cx + hl, cy + hw), 0.16, H - 0.16, 0.22, BRICK,
                 [{"kind": "window", "s": -1.8, "w": 2.4, "z0": 4.0, "z1": 5.5},
                  {"kind": "window", "s":  1.8, "w": 2.4, "z0": 4.0, "z1": 5.5}], trim_col=CREAM, mul_col=INK, glass_col=CLEAR_GLASS)
    wall_pierced(m, (cx - hl, cy - hw), (cx + hl, cy - hw), 0.16, H - 0.16, 0.22, BRICK,
                 [{"kind": "door", "s": -1.8, "w": 1.35, "z0": 0.0, "z1": 2.35, "hinge_open": 75.0, "door_col": NAVY},
                  {"kind": "door", "s": 1.8, "w": 1.35, "z0": 3.20, "z1": 5.5, "hinge_open": 75.0, "door_col": NAVY}],
                 trim_col=CREAM, mul_col=INK, glass_col=CLEAR_GLASS)
    wall_pierced(m, (cx + hl, cy + hw), (cx - hl, cy + hw), 0.16, H - 0.16, 0.22, BRICK,
                 [{"kind": "window", "s": 0.0, "w": 2.4, "z0": 4.0, "z1": 5.5}], trim_col=CREAM, mul_col=INK, glass_col=CLEAR_GLASS)
    wall_pierced(m, (cx - hl, cy + hw), (cx - hl, cy - hw), 0.16, H - 0.16, 0.22, BRICK, [], trim_col=CREAM, mul_col=INK, glass_col=CLEAR_GLASS)
    # Exterior Steel Fire Escape Staircase rising South along cy-hw up to Apt 2A Door!
    furn_staircase(m, (cx - 2.6, cy - hw - 1.1), (cx + 1.8, cy - hw - 1.1), 0.16, 3.28, width=1.1, col_step=STEEL, col_rail=INK)
    m.box(cx + 1.8, cy - hw - 1.1, 3.22, 2.2, 1.4, 0.12, STEEL)
    # Interior Ground Laundry/Mailbox + Level 2 Loft Bed, Artist Easel & Kitchen
    furn_barrel(m, cx - 2.2, cy + 2.2, 0.16, r=0.30, h=0.80, col=TEAL)
    furn_table_and_stools(m, cx + 1.2, cy - 1.4, 0.16, top_col=TEAK, stool_col=NAVY, n_stools=2)
    furn_bed(m, cx - 2.0, cy + 2.0, 3.29, col_frame=INK, col_blanket=PLUM)
    furn_desk_and_chair(m, cx + 2.0, cy + 2.0, 3.29, col_desk=TEAK, has_monitor=True, rot_z=pi)
    build_quoins(m, cx, cy, L, Wd, 0.16, H - 0.16, col1=CREAM, col2=INK)
    add_wainscot_and_tile_floor(m, cx, cy, 3.29, L, Wd, c1=BEACH, c2=TEAK, wainscot=NAVY, rail=CREAM)
    build_signboard_3d(pa, "AVALON UNDERGROUND LOFTS", cx, cy - hw - 0.12, 6.0, 6.6, h=0.58, bg=NAVY, trim=GOLD, ink=CREAM, facing="-y")
    build_cornice(mr, cx, cy, H + 0.06, L + 0.2, Wd + 0.2, col=CREAM, cap_col=INK)
    mr.box(cx, cy, H + 0.26, L + 0.3, Wd + 0.3, 0.20, SLATE)
    # Iconic Bell-Street rooftop timber water tower on Loft Apartments!
    for lx_t in (-0.65, 0.65):
        for ly_t in (-0.65, 0.65):
            mr.rod((cx + 2.2 + lx_t, cy + 1.8 + ly_t, H + 0.35), (cx + 2.2 + lx_t * 0.85, cy + 1.8 + ly_t * 0.85, H + 1.55), 0.06, INK, 6)
    mr.lathe([(H + 1.55, 1.05, 1.05, cy + 1.8, cx + 2.2), (H + 2.85, 1.05, 1.05, cy + 1.8, cx + 2.2)], TEAK, 10)
    mr.cone(cx + 2.2, cy + 1.8, H + 2.85, 1.18, 0.05, 0.72, COAL, n=10)
    ob = pa.done(); ro = ra.done(); ro.parent = ob
    avalon_paint(family(ob), tag="Lofts", emissive_hexes=wk.kit.EMISSIVE + (CYAN_GLOW,))
    made.append(ob)

    # 2. Three Walkable Secret Businesses Behind the Shops!
    secrets = [
        ("Secret_Smugglers_Speakeasy", 24.2, -5.5, RUST_RED, GOLD, "SPEAKEASY VELVET ROOM", "speakeasy", "-x"),
        ("Secret_BlackMarket_CyberVault", 24.2, 6.5, COAL, CYAN_GLOW, "SHADOW TECH VAULT", "cyber", "-x"),
        ("Secret_Forgery_Press", -24.2, -5.5, IRONGREEN, BRICK, "INK & BOND PRESS", "forger", "+x"),
    ]
    for sname, sx, sy, wcol, acol, title, kind, enter_dir in secrets:
        ps = Piece(sname, coll); prs = Piece(f"{sname}_Roof", coll)
        sm, smr = ps.m, prs.m
        sl, sw, sh = 8.4, 7.6, 3.8
        shl, shw = sl * 0.5, sw * 0.5
        sm.box(sx, sy, 0.06, sl + 0.4, sw + 0.4, 0.12, COAL)
        if enter_dir == "-x":
            # Connects directly via East bookcase / alley door of East shops (cx=14.5)
            wall_pierced(sm, (sx - shl, sy + shw), (sx - shl, sy - shw), 0.12, sh - 0.12, 0.22, wcol,
                         [{"kind": "door", "s": 0.0, "w": 1.4, "z0": 0.0, "z1": 2.35, "hinge_open": 75.0, "door_col": acol}],
                         trim_col=acol, mul_col=INK, glass_col=CLEAR_GLASS)
            wall_pierced(sm, (sx + shl, sy - shw), (sx + shl, sy + shw), 0.12, sh - 0.12, 0.22, wcol, [], trim_col=acol)
        else:
            wall_pierced(sm, (sx + shl, sy - shw), (sx + shl, sy + shw), 0.12, sh - 0.12, 0.22, wcol,
                         [{"kind": "door", "s": 0.0, "w": 1.4, "z0": 0.0, "z1": 2.35, "hinge_open": 75.0, "door_col": STEEL}],
                         trim_col=acol, mul_col=INK, glass_col=CLEAR_GLASS)
            wall_pierced(sm, (sx - shl, sy + shw), (sx - shl, sy - shw), 0.12, sh - 0.12, 0.22, wcol, [], trim_col=acol)
        wall_pierced(sm, (sx - shl, sy - shw), (sx + shl, sy - shw), 0.12, sh - 0.12, 0.22, wcol, [], trim_col=acol)
        wall_pierced(sm, (sx + shl, sy + shw), (sx - shl, sy + shw), 0.12, sh - 0.12, 0.22, wcol, [], trim_col=acol)
        add_wainscot_and_tile_floor(sm, sx, sy, 0.12, sl, sw, c1=PALE if kind != "cyber" else SLATE, c2=BEACH if kind != "cyber" else INK, wainscot=wcol, rail=GOLD)
        if kind == "speakeasy":
            add_slatted_counter(sm, sx + 1.4, sy + 1.6, 0.15, length=3.4, col_body=RUST_RED, col_slat=TEAK, col_top=GOLD)
            furn_table_and_stools(sm, sx - 1.2, sy - 1.5, 0.15, top_col=IRONGREEN, stool_col=GOLD, n_stools=4)
            furn_barrel(sm, sx + 2.8, sy - 2.2, 0.15, r=0.30, h=0.82, col=TEAK)
        elif kind == "cyber":
            furn_desk_and_chair(sm, sx + 1.4, sy + 1.4, 0.15, col_desk=INK, has_monitor=True, rot_z=pi)
            sm.cbox(sx - 1.2, sy - 1.6, 0.95, 1.4, 1.2, 1.6, STEEL, 0.05)  # bullion vault safe
            sm.disc(sx - 1.2, sy - 2.24, 0.95, 0.24, 0.08, GOLD, "y", 10)
            sm.box(sx + 2.6, sy - 1.6, 1.1, 0.7, 2.2, 1.9, COAL)
            sm.box(sx + 2.24, sy - 1.6, 1.3, 0.04, 1.6, 0.9, CYAN_GLOW)
        else:
            furn_desk_and_chair(sm, sx - 1.2, sy + 1.6, 0.15, col_desk=TEAK, has_monitor=False, rot_z=pi)
            sm.cbox(sx + 1.0, sy - 1.5, 0.85, 2.4, 1.2, 1.4, STEEL, 0.04)  # printing press
            sm.rod((sx + 0.1, sy - 1.5, 1.62), (sx + 1.9, sy - 1.5, 1.62), 0.24, CHROME, 10)
            sm.box(sx - 2.2, sy - 1.8, 0.48, 0.9, 0.9, 0.72, SAIL)  # bond paper stacks
        ps.t.text(title, sx, sy, 3.2, 0.28, GOLD, "-y", fit=6.0)
        build_cornice(smr, sx, sy, sh + 0.06, sl + 0.2, sw + 0.2, col=acol, cap_col=INK)
        smr.box(sx, sy, sh + 0.26, sl + 0.3, sw + 0.3, 0.20, COAL)
        ob = ps.done(); ro = prs.done(); ro.parent = ob
        avalon_paint(family(ob), tag=sname, emissive_hexes=wk.kit.EMISSIVE + (CYAN_GLOW,))
        made.append(ob)
    return made


def main():
    coll = fresh("UndergroundShoppingDistrict_Concourse")
    c_con = bpy.data.collections.new("Underground_Concourse")
    c_shp = bpy.data.collections.new("Underground_Shops")
    c_apt = bpy.data.collections.new("Underground_ApartmentsAndSecrets")
    for c in (c_con, c_shp, c_apt):
        bpy.context.scene.collection.children.link(c)

    build_concourse_and_entry(c_con)
    build_underground_shop(c_shp, "Shop_Clockwork_Curios", -14.5, 6.5, CREAM, TEAK, GOLD, NAVY,
                           "CLOCKWORK CURIOS", NAVY, facing="+x", interior="curios")
    build_underground_shop(c_shp, "Shop_Velvet_Vinyl", -14.5, -5.5, PLUM, CREAM, PLUM, GOLD,
                           "VELVET VINYL & COMICS", INK, facing="+x", interior="vinyl", secret_west=True)
    build_underground_shop(c_shp, "Shop_Lantern_Noodles", 14.5, 6.5, BRICK, CREAM, RED, CREAM,
                           "SUBTERRANEAN NOODLES", RED, facing="-x", interior="noodles", secret_east=True)
    build_underground_shop(c_shp, "Shop_NeonArcana_Books", 14.5, -5.5, IRONGREEN, GOLD, IRONGREEN, GOLD,
                           "ARCANA BOOKS", NAVY, facing="-x", interior="books", secret_east=True)
    build_apartments_and_secrets(c_apt)

    clean_export_glb(HERE / "UndergroundShoppingDistrict_Concourse.glb")
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "UndergroundShoppingDistrict_Concourse.blend"), compress=True)
    print(f"Exported {HERE / 'UndergroundShoppingDistrict_Concourse.blend'} and .glb")

    if "--no-renders" not in sys.argv:
        from avalon1928_kit import stage, shoot
        stage(sun=(48, 0, 145), strength=3.1, sky="a9c8d8", sky_strength=0.80)
        shoot("underground_overview.png", (0.0, -44.0, 34.0), (0.0, 2.0, 1.8), 30, (1600, 860))
        for ob in bpy.data.objects:
            if ob.name.endswith("_Roof") or ob.name == "Underground_VaultRoof":
                ob.hide_render = True
        shoot("underground_shops_secret.png", (16.5, -24.0, 18.0), (19.0, -0.5, 1.4), 30, (1600, 860))
        shoot("underground_apartments_plaza.png", (-8.0, -25.0, 17.0), (-11.0, 3.0, 1.8), 28, (1600, 860))


if __name__ == "__main__":
    main()
