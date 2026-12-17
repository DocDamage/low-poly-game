"""Avalon-style The Lost Mall: Deserted Underground Shopping Complex, Working Maintenance Elevators,
Paranormal Investigation & Secret City Cave System Passages (Blender 5.3).

Built with WorldBuilder's Avalon & Story art craft:
  - Checkered terrazzo & hardwood plank floors (`include_floor=False` on wainscot where planks exist)
  - Closed-gable peaked storefronts, quoins, brick pilasters, slatted counters, packed bookcases
  - 4 densely furnished walkable abandoned stores (Pixel Palace Arcade, Velvet Mannequin Fashion,
    Stardust Food Court, Moonlight Books & Toys) w/ removable `*_Roof` cutaways
  - Animated multi-level Maintenance Freight Elevator (`Z=-3.4` Cave <-> `0.15` Concourse <-> `4.75` Mezzanine)
  - Paranormal Investigation Base Camp (EMF/EVP desk, FLIR tripod, laser grid, salt circle, candles,
    floating animated translucent Apparition `Mall_Spectral_Entity`)
  - Disguised Maintenance Locker Hatch & stairs descending into the City Cave System w/ stalactites,
    stalagmites, bioluminescent crystals, survey tripod & translucent `WATER_SURFACE` subterranean stream

Exports:
  LostMall_Complex.blend
  LostMall_Complex.glb
Renders:
  lost_mall_overview.png
  lost_mall_eyelevel.png
  lost_mall_stores_cutaway.png
  lost_mall_elevator_cave.png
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
    TEAK, TEAL, TIRE, TRIM, Builder, Piece, add_ashlar_relief, add_bunting_strand,
    add_flower_box, add_gable_roof, add_pine_tree, add_slatted_counter,
    add_wainscot_and_tile_floor, avalon_paint, build_awning_strip, build_cornice,
    build_ocean_sheet, build_quoins, build_signboard_3d, clean_export_glb,
    family, fresh, furn_barrel, furn_bed, furn_desk_and_chair, furn_staircase,
    furn_table_and_stools, wall_pierced,
)
from avalon_interior_kit import (
    add_bordered_rug, add_chandelier, add_dining_setting, add_fireplace_hearth,
    add_half_timber_frame, add_packed_bookcase, add_pendant_saucer_lamp,
    add_plank_floor, add_potted_plant, add_sofa_with_pillows, add_wall_painting,
    place_cast_crowd_figures,
)

HERE = wk.kit.HERE = HERE_DIR
CYAN_GLOW = "4ef0ff"
ECTO_GREEN = "68ffb8"
VIOLET_GLOW = "b56eff"
RUST_ORANGE = "b85b2c"


def _add_arcade_cabinet(m: Builder, x, y, z0, body_col, screen_col, rot_z=0.0):
    cr, sr = cos(rot_z), sin(rot_z)
    def W(lx, ly, lz):
        return (x + lx * cr - ly * sr, y + lx * sr + ly * cr, z0 + lz)
    m.cbox(*W(0.0, 0.0, 0.90), 0.76, 0.78, 1.80, body_col, 0.03)
    m.box(*W(0.0, -0.36, 0.92), 0.66, 0.18, 0.12, COAL, tilt_z=rot_z)  # control deck
    for jx, jcol in ((-0.16, RED), (0.14, CYAN_GLOW)):
        m.rod(W(jx, -0.40, 0.98), W(jx, -0.40, 1.09), 0.016, CHROME, 6)
        m.ball(*W(jx, -0.40, 1.11), 0.035, jcol, 6, 4)
    m.box(*W(0.0, -0.39, 1.32), 0.56, 0.04, 0.44, screen_col, tilt_z=rot_z)  # glowing CRT screen
    m.box(*W(0.0, -0.40, 1.66), 0.68, 0.05, 0.22, GOLD, tilt_z=rot_z)        # marquee header


def _add_mannequin(m: Builder, x, y, z0, coat_col, head_tilt=0.18):
    m.disc(x, y, z0 + 0.04, 0.34, 0.06, GOLD, "z", 10)
    m.rod((x, y, z0 + 0.06), (x, y, z0 + 0.85), 0.045, CHROME, 6)
    m.cbox(x, y, z0 + 1.16, 0.42, 0.24, 0.58, coat_col, 0.05)
    m.cbox(x, y, z0 + 0.80, 0.34, 0.20, 0.26, SAIL, 0.03)
    m.rod((x - 0.26, y, z0 + 1.36), (x - 0.32, y - 0.14, z0 + 0.95), 0.045, SNOW, 6)
    m.rod((x + 0.26, y, z0 + 1.36), (x + 0.34, y - 0.18, z0 + 1.05), 0.045, SNOW, 6)
    m.ball(x + 0.02, y, z0 + 1.62, 0.15, SNOW, 8, 6)
    m.box(x, y - 0.14, z0 + 1.44, 0.14, 0.08, 0.08, PLUM, tilt_y=head_tilt)


def build_concourse_mezzanine_and_atrium(coll):
    """Subterranean Concourse, Retaining Walls, Mezzanine Gallery, Stopped Escalators & Atrium Camp."""
    p = Piece("Mall_Concourse_Structure", coll)
    rp = Piece("Mall_Vault_Roof", coll)
    m, mr = p.m, rp.m

    # Checkered terrazzo concourse slab (`X=-24..+24, Y=-20..+18, Z=0.0`)
    m.box(0.0, -1.0, -0.15, 49.0, 39.0, 0.30, STONE)
    nx_t, ny_t = 22, 16
    tw, td = 46.0 / nx_t, 34.0 / ny_t
    for i in range(nx_t):
        for j in range(ny_t):
            tx = -23.0 + (i + 0.5) * tw
            ty = -18.0 + (j + 0.5) * td
            # Leave recessed opening around Central Atrium Pool (`|x|<4.4, -6.2<y<1.2`)
            if abs(tx) < 4.5 and -6.2 < ty < 1.2:
                continue
            c = PALE if (i + j) % 2 == 0 else SLATE
            m.box(tx, ty, 0.015, tw - 0.03, td - 0.03, 0.03, c)

    # Recessed Subterranean Atrium Pool (`X=0, Y=-2.5`) w/ Tiered Tarnished Fountain, Lily Pads & Rowboat (`#2`/`#3`)
    m.box(0.0, -2.5, -0.46, 9.2, 7.6, 0.24, NAVY)
    for sx_r, sy_r, sw_r, sd_r in (
        ( 0.0, -6.25, 9.4, 0.45), ( 0.0,  1.25, 9.4, 0.45),
        (-4.65, -2.5, 0.45, 7.8), ( 4.65, -2.5, 0.45, 7.8),
    ):
        m.cbox(sx_r, sy_r, 0.16, sw_r, sd_r, 0.58, CREAM, 0.04)
    m.lathe([(-0.4, 1.35, 1.35, -2.5, 0.0), (0.35, 0.85, 0.85, -2.5, 0.0),
             (0.95, 1.15, 1.15, -2.5, 0.0), (1.10, 0.35, 0.35, -2.5, 0.0),
             (2.05, 0.55, 0.55, -2.5, 0.0), (2.35, 0.12, 0.12, -2.5, 0.0)], COPPER, 12)
    m.cbox(0.85, -0.6, 0.28, 1.4, 0.9, 0.42, STONE, 0.05)  # fallen fountain coping block
    # Lily pads + Pink lotus blooms + Abandoned Fiber Canoe/Rowboat floating in flooded fountain (`#2`!)
    for lpx, lpy, lr in ((-2.4, -4.2, 0.48), (-1.6, -4.6, 0.36), (2.6, -4.0, 0.44), (2.2, -0.8, 0.40)):
        m.disc(lpx, lpy, -0.05, lr, 0.03, LEAF, "z", 8)
    m.ball(-2.4, -4.2, 0.01, 0.11, RED, 6, 4)
    m.cbox(-2.2, -1.6, -0.02, 2.35, 0.82, 0.34, SNOW, 0.08)   # abandoned canoe hull
    m.cbox(-2.2, -1.6,  0.10, 2.05, 0.62, 0.22, ORANGE, 0.04)
    # Overgrown wild mall ferns, broken stone planters, shopping carts & knocked benches around atrium
    for fx, fy, sc in ((-5.8, -6.6, 1.0), (5.8, -6.6, 0.95), (-6.2, 1.8, 1.05), (6.2, 1.8, 0.9), (-2.6, 2.5, 0.8)):
        m.cbox(fx, fy, 0.35, 1.25, 1.25, 0.65, STONE, 0.04)
        add_pine_tree(m, fx, fy, 0.62, scale=sc * 0.55, trunk_col=TEAK, needle_col=MOSS)
    # 3 Abandoned Mall Shopping Carts (`#8`) + Fallen Acoustic Debris + Newspapers
    for scx, scy, scr in ((-7.2, -5.2, 0.4), (7.0, -3.5, -0.9), (-6.5, 5.8, 2.1)):
        m.box(scx, scy, 0.55, 0.72, 0.48, 0.38, CHROME, tilt_z=scr)
        m.box(scx, scy, 0.18, 0.65, 0.42, 0.06, STEEL, tilt_z=scr)
        m.rod((scx - 0.36 * cos(scr), scy - 0.36 * sin(scr), 0.55),
              (scx - 0.46 * cos(scr), scy - 0.46 * sin(scr), 0.88), 0.03, RED, 5)
    # Forecourt Underground Parking Bays w/ 2 Abandoned 1980s Vehicles (`Y=-15.8`)!
    for vcx, vcol in ((-16.0, BRICK), (16.0, OLIVE)):
        m.cbox(vcx, -15.6, 0.56, 3.8, 1.72, 0.62, vcol, 0.05)
        m.cbox(vcx - 0.25, -15.6, 1.05, 1.95, 1.56, 0.52, vcol, 0.05)
        m.box(vcx - 0.25, -15.6, 1.06, 2.02, 1.44, 0.34, CLEAR_GLASS)
        for wx_v in (-1.2, 1.2):
            for wy_v in (-0.82, 0.82):
                m.disc(vcx + wx_v, -15.6 + wy_v, 0.32, 0.32, 0.22, TIRE, "y", 10)
        m.ball(vcx + 1.92, -16.1, 0.55, 0.10, GOLD, 6, 4)
        m.ball(vcx + 1.92, -15.1, 0.55, 0.10, GOLD, 6, 4)
    for bx, by, rz in ((-6.8, -2.5, pi * 0.5), (6.8, -2.5, -pi * 0.5), (-3.8, -9.2, 0.12)):
        m.box(bx, by, 0.28, 2.2, 0.72, 0.14, TEAK, tilt_z=rz)
        m.box(bx, by, 0.62, 2.2, 0.12, 0.45, TEAK, tilt_z=rz)

    # Subterranean Retaining Walls w/ Brick Pilasters (`West` stopped at y=10.0 to frame Elevator wing, `East`, `North`)
    wall_pierced(m, (-23.8, -19.0), (-23.8, 10.0), 0.0, 9.2, 0.45, BRICK, [], trim_col=STONE)
    wall_pierced(m, ( 23.8,  17.5), ( 23.8, -19.0), 0.0, 9.2, 0.45, BRICK, [], trim_col=STONE)
    # North Maintenance Service Partition at `Y=+16.5`: Archway into Service Hall + Door to Elevator Vestibule!
    wall_pierced(m, (-23.8, 16.5), (23.8, 16.5), 0.0, 9.2, 0.42, BRICK,
                 [{"kind": "door", "s": -11.5, "w": 2.4, "z0": 0.0, "z1": 3.4, "hinge_open": 75.0, "door_col": STEEL},
                  {"kind": "door", "s":   0.0, "w": 2.6, "z0": 0.0, "z1": 3.2, "hinge_open": 82.0, "door_col": RUST_RED},
                  {"kind": "window", "s": 11.5, "w": 3.4, "z0": 5.4, "z1": 7.4}],
                 trim_col=STONE, mul_col=INK, glass_col=CLEAR_GLASS)
    for px_pil in (-21.0, -14.0, -7.0, 0.0, 7.0, 14.0, 21.0):
        m.box(px_pil, 16.22, 4.6, 0.65, 0.35, 9.2, STONE)
    for py_pil in (-14.0, -7.0, 0.0, 7.0, 13.0):
        m.box(-23.5, py_pil, 4.6, 0.35, 0.65, 9.2, STONE)
        m.box( 23.5, py_pil, 4.6, 0.35, 0.65, 9.2, STONE)

    # Upper Mezzanine Balcony (`Z=4.6`, `Y=+10.0..+16.3`, `X=-19.0..+23.4`) — open on West (`X<-19.0`) for Elevator!
    m.box(2.2, 13.2, 4.62, 42.4, 6.2, 0.28, STONE)
    m.box(2.2, 10.15, 5.20, 42.4, 0.14, 1.05, CLEAR_GLASS)
    m.box(2.2, 10.15, 5.75, 42.6, 0.22, 0.12, GOLD)
    for post_x in range(-18, 24, 3):
        m.rod((post_x, 10.15, 4.75), (post_x, 10.15, 5.75), 0.055, INK, 6)
    # Abandoned Mezzanine Wings: Security HQ & Mechanical Plant (West), 2-Lane Bowling & Cinema Booth (Center/East)!
    # 1. Security HQ CCTV Bank & Backup Generator (`X=-11.5.. -5.5, Y=13.4, Z=4.76`)
    m.cbox(-11.5, 13.8, 5.26, 2.6, 0.95, 0.95, COAL, 0.03)
    for cx_m in (-12.3, -11.5, -10.7):
        m.box(cx_m, 13.4, 6.05, 0.68, 0.36, 0.48, INK)
        m.box(cx_m, 13.21, 6.05, 0.54, 0.02, 0.36, ECTO_GREEN)
    m.cbox(-7.5, 14.0, 5.42, 2.2, 1.15, 1.25, MARIGOLD, 0.04)  # Emergency Diesel Generator + Cooling Fan
    m.disc(-6.35, 14.0, 5.42, 0.44, 0.08, STEEL, "x", 10)
    # 2. Mini Bowling Lanes (`X=-2.5..+2.5, Y=13.4, Z=4.76`)
    for blx in (-1.2, 0.6):
        m.box(blx, 13.4, 4.82, 1.25, 4.8, 0.10, BEACH)
        m.box(blx, 15.3, 5.35, 1.35, 1.1, 0.95, NAVY)  # pinsetter shroud
        for pk in (-0.24, 0.0, 0.24):
            m.cone(blx + pk, 14.5, 4.88, 0.06, 0.03, 0.30, SNOW, n=6)
    # 3. Pretzel Kiosk Cart + Twin 35mm Cinema Projectors & Red Theater Seats (`X=+15.5, Y=13.4, Z=4.76`)
    add_slatted_counter(m, 6.5, 13.2, 4.76, length=3.0, col_body=RUST_RED, col_slat=TEAK, col_top=CREAM)
    build_awning_strip(m, 6.5, 12.8, 7.0, 3.2, 0.0, out=0.85, drop=0.28, c1=RED, c2=CREAM, rot_z=0.0)
    p.t.text("PRETZEL GALAXY - CLOSED", 6.5, 12.4, 7.4, 0.22, GOLD, "-y", fit=3.0)
    for prx in (14.0, 15.6):
        m.cbox(prx, 14.2, 5.35, 0.52, 0.85, 1.15, STEEL, 0.03)
        m.disc(prx + 0.28, 14.2, 6.12, 0.28, 0.08, COAL, "x", 10)  # twin 35mm film reels (`#9`)
        m.disc(prx + 0.28, 14.7, 5.85, 0.24, 0.08, GOLD, "x", 10)
    m.box(19.2, 13.6, 6.35, 0.14, 4.2, 2.4, SNOW)               # cinema screen
    for cy_s in (12.2, 13.6, 15.0):
        m.cbox(17.5, cy_s, 5.15, 0.65, 0.95, 0.65, RED, 0.03)
    # Rolled-down Security Gate across Central Mezzanine Corridor (`X=0.0, Y=14.6, Z=4.76`) + Hanging Sale Spheres (`#8`)
    m.box(0.0, 16.05, 6.45, 2.6, 0.12, 1.95, STEEL)
    for sx_o, col_o in ((-8.0, CYAN_GLOW), (8.0, GOLD)):
        m.rod((sx_o, 2.0, 9.2), (sx_o, 2.0, 6.6), 0.03, INK, 5)
        m.ball(sx_o, 2.0, 6.4, 0.65, col_o, 10, 6)
    add_potted_plant(m, 11.2, 13.0, 4.76, scale=1.0)
    add_potted_plant(m, -14.8, 13.0, 4.76, scale=1.0)
    # Condemned Mall Banners & Neon Atrium Arch Sign
    build_signboard_3d(p, "LOST HORIZON GALLERIA - CONDEMNED 1994", 0.0, 9.8, 6.8, 12.5, h=0.82,
                       bg=NAVY, trim=GOLD, ink=CYAN_GLOW, facing="-y")
    add_bunting_strand(m, (-10.0, 4.0, 6.2), (10.0, 4.0, 6.2), sag=0.55, colors=(TEAL, GOLD, PLUM, CREAM))

    # Twin Stopped Mall Escalators (`X=-4.5` & `X=+4.5`, rising `Y=3.2, Z=0.0` -> `Y=10.1, Z=4.65`)
    for ex in (-4.5, 4.5):
        n_tr = 16
        for k in range(n_tr):
            t = (k + 0.5) / n_tr
            ey = 3.2 + t * 6.9
            ez = t * 4.65
            m.box(ex, ey, ez, 1.55, 0.52, 0.14, STEEL if k % 2 == 0 else COAL)
        for sx_e in (-0.85, 0.85):
            m.rod((ex + sx_e, 3.2, 0.65), (ex + sx_e, 10.1, 5.30), 0.09, INK, 6)
            m.rod((ex + sx_e, 3.2, 0.32), (ex + sx_e, 10.1, 4.95), 0.18, CLEAR_GLASS, 4)

    # Central Paranormal Investigation Camp (`X=0, Y=-10.8`) + Salt Circle (`Y=-7.2`) + Laser Grid Beams!
    # Protective Salt Ring + Candles + Frosty Cold-Spot Patch
    for i in range(16):
        a = i * tau / 16
        m.box(cos(a) * 1.65, -7.2 + sin(a) * 1.45, 0.045, 0.55, 0.22, 0.04, SNOW, tilt_z=a + pi * 0.5)
    for c_ang in (0.3, 1.5, 2.7, 3.9, 5.1):
        cx_c, cy_c = cos(c_ang) * 1.25, -7.2 + sin(c_ang) * 1.05
        m.rod((cx_c, cy_c, 0.02), (cx_c, cy_c, 0.22), 0.045, CREAM, 6)
        m.ball(cx_c, cy_c, 0.26, 0.045, FIRE_GLOW, 6, 4)
    # Investigation Gear Command Tables & Tripods
    for tx_g, ty_g in ((-1.8, -10.8), (1.8, -10.8)):
        m.box(tx_g, ty_g, 0.74, 2.4, 1.0, 0.08, STEEL)
        for lx_t in (-1.0, 1.0):
            for ly_t in (-0.4, 0.4):
                m.rod((tx_g + lx_t, ty_g + ly_t, 0.02), (tx_g + lx_t, ty_g + ly_t, 0.72), 0.035, INK, 6)
    # Dual Glowing EMF / Spectrum Scopes + Reel-to-Reel EVP Tape Deck
    for mx_g in (-2.4, -1.2):
        m.cbox(mx_g, -10.8, 1.05, 0.68, 0.35, 0.52, COAL, 0.02)
        m.box(mx_g, -10.62, 1.06, 0.54, 0.03, 0.38, CYAN_GLOW)
    m.cbox(1.5, -10.8, 0.94, 0.95, 0.65, 0.28, STEEL, 0.02)
    for rx_r in (1.25, 1.75):
        m.disc(rx_r, -10.8, 1.10, 0.19, 0.04, CHROME, "z", 10)
    # Tripod FLIR Thermal Camera + Dual Cyan Laser Grid Emitter Tripods casting across Atrium Fountain!
    for ltx, lty, tgt_x, tgt_y, bcol in (
        (-3.6, -8.5, 3.6, 0.2, CYAN_GLOW),
        ( 3.6, -8.5, -3.6, 0.2, ECTO_GREEN),
        ( 0.0, -9.2, 0.0, -2.5, FIRE_GLOW),
    ):
        for a_leg in (0.0, 2.1, 4.2):
            m.rod((ltx + cos(a_leg) * 0.42, lty + sin(a_leg) * 0.42, 0.02), (ltx, lty, 1.35), 0.026, INK, 5)
        m.cbox(ltx, lty, 1.44, 0.28, 0.36, 0.22, COAL, 0.02)
        m.rod((ltx, lty, 1.44), (tgt_x, tgt_y, 1.85), 0.014, bcol, 5)

    # Vaulted Subterranean Steel Truss & X-Braced Broken Skylight Roof (`Mall_Vault_Roof`, hidden for cutaway)
    for ry_v in (-14.0, -7.0, 0.0, 7.0, 14.0):
        mr.box(0.0, ry_v, 9.45, 48.0, 0.38, 0.45, COAL)
    for rx_v in (-16.0, -8.0, 0.0, 8.0, 16.0):
        mr.box(rx_v, -1.0, 9.65, 0.35, 36.0, 0.35, STEEL)
    for sy_x in (-10.5, -3.5, 3.5, 10.5):
        mr.rod((-4.2, sy_x - 3.3, 9.75), (4.2, sy_x + 3.3, 9.75), 0.065, STEEL, 6)
        mr.rod(( 4.2, sy_x - 3.3, 9.75), (-4.2, sy_x + 3.3, 9.75), 0.065, STEEL, 6)
    mr.box(-14.0, -1.0, 9.85, 19.0, 35.0, 0.14, SLATE)
    mr.box( 14.0, -1.0, 9.85, 19.0, 35.0, 0.14, SLATE)
    mr.box(0.0, -1.0, 9.85, 8.5, 35.0, 0.04, CLEAR_GLASS)

    ob = p.done(); ro = rp.done(); ro.parent = ob
    avalon_paint(family(ob), tag="MallConcourse", emissive_hexes=wk.kit.EMISSIVE + (CYAN_GLOW, ECTO_GREEN, VIOLET_GLOW))

    # Stagnant Murky Atrium Pool Water (raised slightly for clear turquoise speculars!)
    water = build_ocean_sheet("Mall_AtriumPoolWater", coll, 8.8, 7.2, z_water=-0.06, nx=18, ny=14, amp=0.028, tag="MallPool")
    water.location = (0.0, -2.5, 0.0)

    # Animated Floating Translucent Spectral Entity Hovering over Atrium Pool!
    sp = Builder()
    sp.cone(0.0, 0.0, -0.55, 0.52, 0.24, 1.35, ECTO_GREEN, n=10)
    sp.ball(0.0, 0.0, 0.38, 0.26, CYAN_GLOW, 10, 8)
    sp.cone(0.0, 0.0, 0.38, 0.32, 0.06, 0.48, TEAL, n=8)
    sp.ball(-0.09, -0.22, 0.40, 0.045, LAMPGLOW, 6, 4)
    sp.ball( 0.09, -0.22, 0.40, 0.045, LAMPGLOW, 6, 4)
    for w_i in range(4):
        wa = w_i * tau / 4
        sp.ball(cos(wa) * 0.85, sin(wa) * 0.85, -0.05 + 0.18 * (w_i % 2), 0.11, VIOLET_GLOW, 7, 5)
    specter = sp.build_mesh("Mall_Spectral_Entity", coll)
    specter.location = (0.0, -2.5, 2.35)
    avalon_paint([specter], tag="MallSpecter", emissive_hexes=wk.kit.EMISSIVE + (CYAN_GLOW, ECTO_GREEN, VIOLET_GLOW))
    for fr, pz, rz in ((1, 2.15, radians(-12)), (80, 2.75, radians(14)), (160, 2.15, radians(-12))):
        specter.location = (0.0, -2.5, pz)
        specter.rotation_euler = (0.0, 0.0, rz)
        specter.keyframe_insert(data_path="location", frame=fr)
        specter.keyframe_insert(data_path="rotation_euler", frame=fr)

    return [ob, water, specter]


def build_abandoned_stores(coll):
    """Build 4 distinct, densely furnished, hollow walkable Abandoned Mall Stores w/ cutaways."""
    stores = [
        ("Store_PixelPalace_Arcade",    -15.5, -7.2, NAVY,      CYAN_GLOW, "PIXEL PALACE ARCADE",   NAVY,      RED,      "+x", "arcade", False),
        ("Store_VelvetMannequin_Fashion",-15.5,  4.2, CREAM,     PLUM,      "VELVET MODE BOUTIQUE",  PLUM,      GOLD,     "+x", "fashion", True),
        ("Store_Stardust_FoodCourt",     15.5, -7.2, BRICK,     CREAM,     "STARDUST DINER",        RUST_RED,  CREAM,    "-x", "diner",   False),
        ("Store_Moonlight_BooksAndToys", 15.5,  4.2, IRONGREEN, GOLD,      "MOONLIGHT BOOKS & TOYS",IRONGREEN, BEACH,    "-x", "books",   False),
    ]
    made = []
    for sname, cx, cy, wcol, tcol, title, sbg, awn_c1, facing, kind, back_door in stores:
        p = Piece(sname, coll); rp = Piece(f"{sname}_Roof", coll)
        m, mr = p.m, rp.m
        L, Wd, H = 9.4, 8.6, 4.1
        hl, hw = L * 0.5, Wd * 0.5
        m.box(cx, cy, 0.07, L + 0.4, Wd + 0.4, 0.14, STONE)

        fdir = 1.0 if facing == "+x" else -1.0
        if facing == "+x":
            wall_pierced(m, (cx + hl, cy - hw), (cx + hl, cy + hw), 0.14, H - 0.14, 0.22, wcol,
                         [{"kind": "door", "s": -1.8, "w": 1.6, "z0": 0.0, "z1": 2.45, "hinge_open": 78.0, "door_col": INK},
                          {"kind": "window", "s": 1.8, "w": 3.0, "z0": 0.85, "z1": 2.75}],
                         trim_col=tcol, mul_col=INK, glass_col=CLEAR_GLASS)
            b_ops = [{"kind": "door", "s": 0.0, "w": 1.5, "z0": 0.0, "z1": 2.45, "hinge_open": 76.0, "door_col": STEEL}] if back_door else []
            wall_pierced(m, (cx - hl, cy + hw), (cx - hl, cy - hw), 0.14, H - 0.14, 0.22, wcol, b_ops,
                         trim_col=tcol, mul_col=INK, glass_col=CLEAR_GLASS)
        else:
            wall_pierced(m, (cx - hl, cy + hw), (cx - hl, cy - hw), 0.14, H - 0.14, 0.22, wcol,
                         [{"kind": "door", "s": -1.8, "w": 1.6, "z0": 0.0, "z1": 2.45, "hinge_open": 78.0, "door_col": INK},
                          {"kind": "window", "s": 1.8, "w": 3.0, "z0": 0.85, "z1": 2.75}],
                         trim_col=tcol, mul_col=INK, glass_col=CLEAR_GLASS)
            wall_pierced(m, (cx + hl, cy - hw), (cx + hl, cy + hw), 0.14, H - 0.14, 0.22, wcol, [],
                         trim_col=tcol, mul_col=INK, glass_col=CLEAR_GLASS)
        wall_pierced(m, (cx - hl, cy - hw), (cx + hl, cy - hw), 0.14, H - 0.14, 0.22, wcol,
                     [{"kind": "window", "s": 0.0, "w": 2.6, "z0": 0.95, "z1": 2.65}], trim_col=tcol, mul_col=INK, glass_col=CLEAR_GLASS)
        wall_pierced(m, (cx + hl, cy + hw), (cx - hl, cy + hw), 0.14, H - 0.14, 0.22, wcol,
                     [{"kind": "window", "s": 0.0, "w": 2.6, "z0": 0.95, "z1": 2.65}], trim_col=tcol, mul_col=INK, glass_col=CLEAR_GLASS)
        build_quoins(m, cx, cy, L, Wd, 0.14, H - 0.14, col1=tcol, col2=INK)
        use_planks = kind in ("fashion", "books")
        add_wainscot_and_tile_floor(m, cx, cy, 0.14, L, Wd,
                                    c1=COAL if kind == "arcade" else PALE,
                                    c2=NAVY if kind == "arcade" else BEACH,
                                    wainscot=sbg, rail=TEAK, include_floor=not use_planks)
        sx_face = cx + fdir * (hl + 0.18)
        m.cbox(sx_face, cy, 3.55, 0.24, 6.8, 0.68, sbg, 0.04)
        p.t.text(title, sx_face + fdir * 0.14, cy, 3.55, 0.34, GOLD, facing, fit=6.0)
        build_awning_strip(m, cx + fdir * (hl + 0.06), cy, 2.95, 5.4, 0.0, out=0.95, drop=0.32,
                           c1=awn_c1, c2=CREAM, rot_z=radians(-90 if facing == "+x" else 90))

        if kind == "arcade":
            add_bordered_rug(m, cx, cy, 0.17, w=3.6, d=2.6, col=PLUM, trim=CYAN_GLOW)
            for ay, acol, scol in ((-2.4, RED, CYAN_GLOW), (-0.8, NAVY, GOLD), (0.8, PLUM, ECTO_GREEN), (2.4, TEAL, MARIGOLD)):
                _add_arcade_cabinet(m, cx - 3.2, cy + ay, 0.16, acol, scol, rot_z=-pi * 0.5)
            # Pinball Table + Slatted Prize Redemption Counter + Knocked Stool & Ceiling Debris
            m.cbox(cx + 0.4, cy - 2.1, 0.92, 1.55, 0.88, 0.32, PLUM, 0.03)
            m.box(cx + 0.4, cy - 2.1, 1.10, 1.38, 0.72, 0.04, CYAN_GLOW)
            m.cbox(cx - 0.3, cy - 2.1, 1.45, 0.25, 0.88, 0.72, RED, 0.02)
            for lx_p in (-0.6, 0.6):
                for ly_p in (-0.35, 0.35):
                    m.rod((cx + 0.4 + lx_p, cy - 2.1 + ly_p, 0.16), (cx + 0.4 + lx_p, cy - 2.1 + ly_p, 0.78), 0.04, STEEL, 6)
            add_slatted_counter(m, cx - 0.6, cy + 2.4, 0.16, length=3.4, col_body=COAL, col_slat=STEEL, col_top=CYAN_GLOW)
            m.box(cx + 1.4, cy + 1.4, 0.24, 1.1, 0.9, 0.08, SNOW, tilt_y=0.14)  # fallen acoustic ceiling panel
            add_pendant_saucer_lamp(mr, cx, cy, H - 0.08, drop=0.95, r=0.52)
        elif kind == "fashion":
            add_plank_floor(m, cx, cy, 0.14, L, Wd, c1=TEAK, c2=CLAY)
            add_bordered_rug(m, cx + 0.4, cy, 0.17, w=3.4, d=2.6, col=PLUM, trim=GOLD)
            add_sofa_with_pillows(m, cx - 2.4, cy - 2.2, 0.17, wd=1.8, col=PLUM, pillow=GOLD, rot_z=0.35)
            add_slatted_counter(m, cx - 1.2, cy + 2.4, 0.17, length=3.2, col_body=NAVY, col_slat=GOLD, col_top=CREAM)
            # 3 Boutique Mannequins + Circular Clothing Rack w/ Coats
            _add_mannequin(m, cx + 2.2, cy + 2.0, 0.17, RED, head_tilt=0.22)
            _add_mannequin(m, cx + 2.2, cy - 0.6, 0.17, TEAL, head_tilt=-0.18)
            _add_mannequin(m, cx - 2.6, cy + 1.2, 0.17, GOLD, head_tilt=0.15)
            m.rod((cx + 0.2, cy - 2.2, 0.17), (cx + 0.2, cy - 2.2, 1.55), 0.04, GOLD, 6)
            m.band(1.52, 0.68, 0.68, 0.05, GOLD, cy - 2.2, cx + 0.2, 10)
            for ra, hc in ((0.0, BRICK), (1.5, NAVY), (3.1, TEAK), (4.7, CREAM)):
                m.box(cx + 0.2 + cos(ra) * 0.55, cy - 2.2 + sin(ra) * 0.55, 1.05, 0.22, 0.14, 0.72, hc, tilt_z=ra)
            add_wall_painting(m, cx + 1.2, cy + hw - 0.28, 2.2, facing="-y", accent=PLUM)
            add_pendant_saucer_lamp(mr, cx, cy, H - 0.08, drop=0.95, r=0.52)
        elif kind == "diner":
            add_bordered_rug(m, cx - 0.8, cy, 0.17, w=2.8, d=4.2, col=RED, trim=GOLD)
            add_slatted_counter(m, cx + 1.8, cy + 0.4, 0.17, length=5.0, col_body=RUST_RED, col_slat=TEAK, col_top=CREAM, rot_z=pi * 0.5)
            for dy_s, sc in ((-1.2, TEAL), (0.4, RED), (1.8, CHROME)):
                m.cbox(cx + 2.2, cy + dy_s, 1.48, 0.48, 0.55, 0.62, sc, 0.03)  # slush / espresso towers
            add_dining_setting(m, cx - 1.5, cy - 1.9, 0.17, w=1.8, d=1.0, cloth=CREAM)
            add_dining_setting(m, cx - 1.5, cy + 1.6, 0.17, w=1.8, d=1.0, cloth=CREAM)
            add_potted_plant(m, cx - 3.6, cy + 3.2, 0.17, scale=0.85)
            add_pendant_saucer_lamp(mr, cx, cy, H - 0.08, drop=0.95, r=0.52)
        else:
            add_plank_floor(m, cx, cy, 0.14, L, Wd, c1=TEAK, c2=CLAY)
            add_bordered_rug(m, cx - 0.2, cy, 0.17, w=3.8, d=2.8, col=IRONGREEN, trim=GOLD)
            add_packed_bookcase(m, cx - 1.8, cy + hw - 0.58, 0.17, w=2.2, h=2.4, rot_z=0.0)
            add_packed_bookcase(m, cx + 1.4, cy + hw - 0.58, 0.17, w=2.2, h=2.4, rot_z=0.0)
            add_packed_bookcase(m, cx + 1.8, cy - hw + 0.58, 0.17, w=2.2, h=2.4, rot_z=pi)
            add_sofa_with_pillows(m, cx - 2.2, cy - 2.2, 0.17, wd=1.7, col=NAVY, pillow=AMBER, rot_z=0.35)
            # Abandoned Toy Train Table + Scattered Books!
            m.cbox(cx, cy, 0.68, 1.8, 1.1, 0.10, TEAK, 0.02)
            for lx_t in (-0.75, 0.75):
                for ly_t in (-0.42, 0.42):
                    m.rod((cx + lx_t, cy + ly_t, 0.17), (cx + lx_t, cy + ly_t, 0.65), 0.04, TEAK, 6)
            m.cbox(cx - 0.2, cy, 0.85, 0.55, 0.22, 0.22, RED, 0.02)   # toy locomotive
            m.cbox(cx + 0.35, cy, 0.82, 0.38, 0.20, 0.18, GOLD, 0.02)
            for bkx, bky, bkc in ((-1.0, 1.2, RED), (-0.7, 1.4, NAVY), (0.9, -1.3, GOLD)):
                m.box(cx + bkx, cy + bky, 0.20, 0.32, 0.24, 0.06, bkc, tilt_z=bkx)
            add_pendant_saucer_lamp(mr, cx, cy, H - 0.08, drop=0.95, r=0.52)

        build_cornice(mr, cx, cy, H + 0.06, L + 0.2, Wd + 0.2, col=tcol, cap_col=INK)
        add_gable_roof(mr, mr, cx, cy, H + 0.16, L, Wd, pitch_h=1.45,
                       roof_col=ROOFGREEN if kind != "arcade" else PLUM, gable_col=wcol, ridge_axis="x")
        ob = p.done(); ro = rp.done(); ro.parent = ob
        avalon_paint(family(ob), tag=sname, emissive_hexes=wk.kit.EMISSIVE + (CYAN_GLOW, ECTO_GREEN))
        made.append(ob)
    return made


def build_elevator_service_and_cave(coll):
    """Functioning Multi-Floor Maintenance Elevator, Rear Service Corridor & Secret City Cave Passage."""
    made = []

    # 1. OPEN-TRUSS MAINTENANCE ELEVATOR SHAFT (`X=-21.0, Y=+13.5`, serving Cave `Z=-3.4`, Concourse `0.15`, Mezzanine `4.75`)
    pe = Piece("Mall_Elevator_System", coll)
    me = pe.m
    ex, ey = -21.0, 13.5
    # Four corner structural H-columns + Diagonal steel cross-bracing (`Z=-3.8 .. +8.4`)
    for cx_e in (ex - 1.75, ex + 1.75):
        for cy_e in (ey - 1.75, ey + 1.75):
            me.box(cx_e, cy_e, 2.3, 0.24, 0.24, 12.2, MARIGOLD)
    for zb_e in (-3.2, -0.4, 2.4, 5.2):
        for cy_e in (ey - 1.75, ey + 1.75):
            me.rod((ex - 1.75, cy_e, zb_e), (ex + 1.75, cy_e, zb_e + 2.6), 0.04, STEEL, 5)
            me.rod((ex + 1.75, cy_e, zb_e), (ex - 1.75, cy_e, zb_e + 2.6), 0.04, STEEL, 5)
        me.rod((ex - 1.75, ey - 1.75, zb_e), (ex - 1.75, ey + 1.75, zb_e + 2.6), 0.04, STEEL, 5)
        me.rod((ex - 1.75, ey + 1.75, zb_e), (ex - 1.75, ey - 1.75, zb_e + 2.6), 0.04, STEEL, 5)
    # Overhead motor room beam, counterweight rail & interactive call-button panels at all 3 levels!
    me.cbox(ex, ey, 8.55, 3.8, 3.8, 0.45, COAL, 0.04)
    me.disc(ex - 0.5, ey, 8.95, 0.52, 0.16, STEEL, "y", 10)  # hoist sheave wheel
    me.disc(ex + 0.5, ey, 8.95, 0.52, 0.16, STEEL, "y", 10)
    me.cbox(ex - 1.35, ey + 1.45, 2.4, 0.45, 0.28, 11.4, STEEL, 0.02)
    me.rod((ex - 0.5, ey, -3.4), (ex - 0.5, ey, 8.95), 0.028, CHROME, 6)
    me.rod((ex + 0.5, ey, -3.4), (ex + 0.5, ey, 8.95), 0.028, CHROME, 6)
    for lz_lbl, lz in (("LVL B1 CAVE", -3.4), ("LVL 1 CONCOURSE", 0.0), ("LVL 2 MEZZANINE", 4.62)):
        me.box(ex + 2.05, ey - 1.85, lz + 1.15, 0.28, 0.20, 0.48, COAL)
        me.ball(ex + 2.18, ey - 1.85, lz + 1.25, 0.045, ECTO_GREEN, 6, 4)
        me.ball(ex + 2.18, ey - 1.85, lz + 1.05, 0.045, AMBER, 6, 4)
        me.box(ex + 2.2, ey, lz - 0.08, 1.2, 3.6, 0.16, STONE)
    build_signboard_3d(pe, "SERVICE LIFT B1-L2", ex, ey - 1.95, 8.2, 3.8, h=0.48, bg=MARIGOLD, trim=INK, ink=INK, facing="-y")
    ob_e = pe.done()
    avalon_paint(family(ob_e), tag="ElevShaft", emissive_hexes=wk.kit.EMISSIVE + (ECTO_GREEN,))
    made.append(ob_e)

    # 2. ANIMATED WALKABLE ELEVATOR CAGE CAR (`Maint_Elevator_Car`) w/ Handtruck & Toolbox!
    ec = Builder()
    ec.cbox(0.0, 0.0, 0.08, 2.95, 2.95, 0.16, STEEL, 0.02)
    ec.cbox(0.0, 0.0, 2.65, 2.95, 2.95, 0.16, STEEL, 0.02)
    ec.ball(0.0, 0.0, 2.52, 0.16, LAMPGLOW, 8, 5)
    for cx_c in (-1.38, 1.38):
        for cy_c in (-1.38, 1.38):
            ec.box(cx_c, cy_c, 1.36, 0.12, 0.12, 2.52, MARIGOLD)
    ec.box(-1.38, 0.0, 1.25, 0.06, 2.65, 2.25, CLEAR_GLASS)
    ec.box( 0.0,  1.38, 1.25, 2.65, 0.06, 2.25, CLEAR_GLASS)
    ec.box( 0.0, -1.38, 0.55, 2.65, 0.08, 0.95, MARIGOLD)  # rear waist barrier
    ec.cbox(-0.75, 0.65, 0.42, 0.85, 0.45, 0.52, RED, 0.03)  # mechanic toolbox inside cage
    ec.box(0.65, 0.65, 0.72, 0.42, 0.36, 1.15, STEEL)       # handtruck inside cage
    car_ob = ec.build_mesh("Maint_Elevator_Car", coll)
    car_ob.location = (ex, ey, 0.15)
    avalon_paint([car_ob], tag="ElevCar")
    for fr, ez_f in ((1, 0.15), (45, 4.75), (75, 4.75), (115, -3.40), (140, -3.40), (160, 0.15)):
        car_ob.location = (ex, ey, ez_f)
        car_ob.keyframe_insert(data_path="location", frame=fr)
    made.append(car_ob)

    # 3. NORTH SERVICE CORRIDOR (`Y=+16.5..+20.5`) & CITY CAVE TRANSITION CAVERN (`Z=-3.6`, `Y=+19.5..+32.0`)
    pc = Piece("Mall_Service_And_CityCave", coll)
    mc = pc.m
    # Upper Service Corridor Deck (`Y=16.5..20.5, Z=0.0`) + Electrical Lockers + Dumpster + Janitor Cart
    mc.box(-2.0, 18.5, -0.10, 42.0, 4.0, 0.20, STONE)
    mc.box(17.5, 20.4, 2.4, 2.8, 0.35, 4.8, COAL)
    for bx_p in (-6.5, -5.0, -3.5):
        mc.cbox(bx_p, 20.1, 1.45, 0.95, 0.42, 1.4, STEEL, 0.02)
        mc.box(bx_p, 19.86, 1.6, 0.28, 0.05, 0.32, RED)
    mc.cbox(4.5, 19.4, 0.72, 2.2, 1.25, 1.25, IRONGREEN, 0.04)   # industrial dumpster
    mc.cbox(-1.5, 18.2, 0.48, 0.95, 0.62, 0.52, MARIGOLD, 0.02)   # janitor mop bucket cart
    # Disguised Secret Maintenance Hatch (`X=-11.5, Y=20.4`) Swinging Open Into Cave Descent!
    mc.box(-12.6, 21.1, 1.65, 0.14, 1.65, 3.1, STEEL, tilt_z=radians(58))
    mc.cbox(-11.5, 20.1, 3.25, 4.4, 0.16, 0.56, COAL, 0.02)
    pc.t.text("SECRET CAVE PASSAGE", -11.5, 20.0, 3.25, 0.30, ECTO_GREEN, "-y", fit=4.0)
    pc.t.text("SECRET CAVE PASSAGE", -11.5, 20.20, 3.25, 0.30, ECTO_GREEN, "+y", fit=4.0)

    # Stepped Concrete & Plank Switchback Stairway from Service Hall (`X=-11.5, Y=20.5, Z=0.0`) down to City Cave (`Z=-3.4`)
    furn_staircase(mc, (-11.5, 20.8), (-11.5, 27.5), 0.0, -3.45, width=2.2, col_step=TEAK, col_rail=MARIGOLD)

    # Carved City Cave Cavern Floor & Limestone Formations (`X=-24..+12, Y=21..33, Z=-3.6`) + Cutaway Roof!
    mc.box(-6.0, 27.0, -3.72, 36.0, 12.0, 0.25, SEAL)
    pr_cav = Piece("Mall_Cave_Ceiling_Roof", coll)
    mcr = pr_cav.m
    mcr.cbox(-6.0, 28.5, 5.45, 35.0, 8.8, 0.65, COAL, 0.20)
    # Left/North/Right rugged cave rock crags (h <= 8.6 so below Z=5.45), Stalactites & Stalagmites!
    for rx, ry, rz, rad, h_c, c_r, inv in (
        (-22.5, 25.0, -3.6, 3.6, 8.4, SLATE, False), (-17.0, 31.5, -3.6, 4.2, 8.5, COAL, False),
        ( -8.0, 32.0, -3.6, 4.6, 8.6, STONE, False), (  1.5, 31.5, -3.6, 4.2, 8.4, SLATE, False),
        ( 10.0, 29.0, -3.6, 3.8, 8.2, STONE, False), ( 11.0, 23.0, -3.6, 3.4, 7.8, COAL, False),
        # Floor stalagmites
        (-15.5, 24.5, -3.6, 0.65, 2.8, STONE, False), ( -5.5, 28.5, -3.6, 0.85, 3.6, BEACH, False),
        (  3.5, 26.5, -3.6, 0.72, 3.1, STONE, False), (  6.5, 29.0, -3.6, 0.90, 4.0, SLATE, False),
    ):
        mc.cone(rx, ry, rz, rad, 0.14, h_c, c_r, n=7)
    for rx, ry, rz, rad, h_c, c_r in (
        (-15.0, 27.5, 5.2, 0.62, 2.6, STONE), (-4.0, 27.0, 5.2, 0.78, 3.2, SLATE), (2.5, 28.0, 5.2, 0.68, 2.8, STONE),
    ):
        mcr.cone(rx, ry, rz - h_c, 0.08, rad, h_c, c_r, n=7)
    # Glowing Bioluminescent Crystal Clusters & Underground Mushroom Caps!
    for kx, ky in ((-14.5, 29.2), (-2.5, 30.2), (4.8, 24.5), (-19.0, 28.0)):
        for k_i in range(4):
            a_k = k_i * 1.4
            mc.cone(kx + cos(a_k) * 0.25, ky + sin(a_k) * 0.25, -3.6, 0.22, 0.04, 0.95 + (k_i % 2) * 0.45, CYAN_GLOW, n=6)
    # Wooden Cave Duckboard Bridge spanning Subterranean Cave Stream + Survey Tripod & Lanterns!
    mc.box(-5.5, 26.8, -3.32, 11.0, 1.85, 0.16, TEAK)
    for ry_b in (25.95, 27.65):
        mc.rod((-10.8, ry_b, -2.55), (-0.2, ry_b, -2.55), 0.045, TEAK, 6)
    for lx_c in (-18.5, -11.5, -5.5, 0.5):
        mc.rod((lx_c, 24.5, -3.6), (lx_c, 24.5, -2.4), 0.04, ORANGE, 6)
        mc.ball(lx_c, 24.5, -2.3, 0.14, FIRE_GLOW, 6, 4)
    pc.t.text("TO CITY CAVE NETWORK ->", 3.5, 26.8, -2.1, 0.34, CYAN_GLOW, "-y", fit=5.2)

    ob_c = pc.done(); rcav = pr_cav.done(); rcav.parent = ob_c
    avalon_paint(family(ob_c), tag="ServiceAndCave", emissive_hexes=wk.kit.EMISSIVE + (CYAN_GLOW, ECTO_GREEN))
    made.append(ob_c)

    # Subterranean Flowing Cave Stream (`WATER_SURFACE`) beneath duckboard bridge!
    cave_w = build_ocean_sheet("Mall_CaveStreamWater", coll, 32.0, 4.2, z_water=-3.62, nx=28, ny=10, amp=0.032, tag="CaveStream")
    cave_w.location = (-6.0, 26.8, 0.0)
    made.append(cave_w)

    # Populate Investigators, Explorers, Night Watchman & Cave Mapper throughout the scene!
    place_cast_crowd_figures(coll, [
        ( -1.8, -12.0, 0.02, 0.0, False),       # EMF Lead Hunter at command table
        (  1.6, -12.0, 0.02, 0.0, False),       # EVP Audio Medium
        ( -3.4,  -6.2, 0.02, -0.6, False),      # FLIR camera operator by salt ring
        (  3.8,  -5.5, 0.02,  2.4, False),      # Archivist photographing spectral apparition
        (-18.5,  12.0, 0.02,  0.8, False),      # Elevator technician outside service lift
        (  4.5,  12.6, 4.76, pi, False),        # Mezzanine Urbex explorer overlooking atrium
        ( -7.5,  26.8, -3.24, -pi * 0.5, False),# Cave Mapper crossing cave stream bridge
    ], tag="LostMall_Crew_Figures")

    return made


def main():
    coll = fresh("LostMall_Complex")
    c_main = bpy.data.collections.new("LostMall_Concourse_And_Atrium")
    c_shp = bpy.data.collections.new("LostMall_Abandoned_Stores")
    c_cav = bpy.data.collections.new("LostMall_Elevator_And_CityCave")
    for c in (c_main, c_shp, c_cav):
        bpy.context.scene.collection.children.link(c)

    build_concourse_mezzanine_and_atrium(c_main)
    build_abandoned_stores(c_shp)
    build_elevator_service_and_cave(c_cav)

    clean_export_glb(HERE / "LostMall_Complex.glb")
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "LostMall_Complex.blend"), compress=True)
    print(f"Exported {HERE / 'LostMall_Complex.blend'} and .glb")

    if "--no-renders" not in sys.argv:
        from avalon1928_kit import stage, shoot
        stage(sun=(45, 10, 145), strength=3.0, sky="9ab6cc", sky_strength=0.78)
        shoot("lost_mall_overview.png", (0.0, -45.0, 34.0), (0.0, 3.0, 1.5), 28, (1600, 860))
        shoot("lost_mall_eyelevel.png", (0.0, -16.8, 3.0), (0.0, 4.5, 2.2), 26, (1600, 860))
        for ob in bpy.data.objects:
            if ob.name.endswith("_Roof") or ob.name == "Mall_Vault_Roof":
                ob.hide_render = True
        shoot("lost_mall_stores_cutaway.png", (0.0, -29.0, 22.0), (0.0, 0.5, 1.2), 28, (1600, 860))
        shoot("lost_mall_elevator_cave.png", (-33.0, 22.0, 14.5), (-8.0, 20.0, -0.5), 26, (1600, 860))


if __name__ == "__main__":
    main()
