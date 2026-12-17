"""Avalon-style The Lost Mall (Rebuilt to Reference Screenshots):
Massive 3-Tier Subterranean Enclosed Atrium Mall w/ Vaulted X-Braced Skylight, Scenic Glass Cylinder
Elevator (`B1-L3`), Crisscrossing Glass Escalators, Corrugated Roll-Down Security Shutters, Flooded
Atrium Canoe & Lotus Basin, Walkable Abandoned Stores (`Arcade`, `Fashion`, `Food Court`, `Cinema`),
Paranormal Investigation Camp & Sculpted City Cave Tunnel (Blender 5.3).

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
    TEAK, TEAL, TIRE, TRIM, Builder, Piece, add_avalon_awning_valance,
    add_avalon_corner_quoins, add_avalon_dentil_cornice, add_avalon_window,
    add_bunting_strand, add_gable_roof, add_pine_tree, add_slatted_counter,
    add_wainscot_and_tile_floor, avalon_paint, build_awning_strip,
    build_goosenecks, build_ocean_sheet, build_signboard_3d, clean_export_glb,
    family, fresh, furn_staircase, wall_pierced,
)
from avalon_interior_kit import (
    add_bordered_rug, add_dining_setting, add_packed_bookcase,
    add_pendant_saucer_lamp, add_plank_floor, add_potted_plant,
    add_sofa_with_pillows, add_wall_painting, place_cast_crowd_figures,
)

HERE = wk.kit.HERE = HERE_DIR
CYAN_GLOW = "4ef0ff"
ECTO_GREEN = "68ffb8"
VIOLET_GLOW = "b56eff"
GLASS_TEAL = "5a9fa8"


def _add_roll_shutter(m: Builder, x, y, z_bot, width, height, facing="x", open_ratio=0.45):
    """Corrugated metal storefront roll-down security shutter (#9 bottom-left)."""
    # Side guide tracks
    if facing == "x":
        for dy in (-width * 0.5, width * 0.5):
            m.box(x, y + dy, z_bot + height * 0.5, 0.14, 0.12, height, STEEL)
        # Rolled canister hood at top
        m.cbox(x, y, z_bot + height - 0.18, 0.34, width + 0.1, 0.36, COAL, 0.03)
        shut_h = height * (1.0 - open_ratio)
        zc = z_bot + height - 0.36 - shut_h * 0.5
        n_slats = max(3, int(shut_h / 0.18))
        for k in range(n_slats):
            sz = zc - shut_h * 0.5 + (k + 0.5) * (shut_h / n_slats)
            m.box(x, y, sz, 0.08, width - 0.08, 0.14, SLATE if k % 2 == 0 else STEEL)
    else:
        for dx in (-width * 0.5, width * 0.5):
            m.box(x + dx, y, z_bot + height * 0.5, 0.12, 0.14, height, STEEL)
        m.cbox(x, y, z_bot + height - 0.18, width + 0.1, 0.34, 0.36, COAL, 0.03)
        shut_h = height * (1.0 - open_ratio)
        zc = z_bot + height - 0.36 - shut_h * 0.5
        n_slats = max(3, int(shut_h / 0.18))
        for k in range(n_slats):
            sz = zc - shut_h * 0.5 + (k + 0.5) * (shut_h / n_slats)
            m.box(x, y, sz, width - 0.08, 0.08, 0.14, SLATE if k % 2 == 0 else STEEL)


def _add_escalator_flight(m: Builder, p0, p1, z0, z1, width=1.45):
    """Glass-balustrade mall escalator truss (#1, #2, #6)."""
    v0x, v0y = p0; v1x, v1y = p1
    dx, dy, dz = v1x - v0x, v1y - v0y, z1 - z0
    L_xy = math.hypot(dx, dy)
    L_3d = math.hypot(L_xy, dz)
    yaw = math.atan2(dy, dx)
    pitch = -math.atan2(dz, L_xy)
    mx, my, mz = (v0x + v1x) * 0.5, (v0y + v1y) * 0.5, (z0 + z1) * 0.5
    # Heavy brushed steel box truss belly + black rubber handrails + teal glass balustrade (#1/#2)
    m.box(mx, my, mz - 0.25, L_3d + 0.4, width, 0.48, COAL, tilt_y=pitch, tilt_z=yaw)
    n_st = max(8, int(L_3d / 0.42))
    for k in range(n_st):
        t = (k + 0.5) / n_st
        m.box(v0x + dx * t, v0y + dy * t, z0 + dz * t + 0.04, 0.36, width - 0.24, 0.12, STEEL, tilt_z=yaw)
    for side in (-width * 0.48, width * 0.48):
        ox, oy = -sin(yaw) * side, cos(yaw) * side
        m.box(mx + ox, my + oy, mz + 0.45, L_3d + 0.2, 0.06, 0.85, GLASS_TEAL, tilt_y=pitch, tilt_z=yaw)
        m.box(mx + ox, my + oy, mz + 0.90, L_3d + 0.3, 0.11, 0.08, INK, tilt_y=pitch, tilt_z=yaw)


def _add_arcade_cabinet(m: Builder, x, y, z0, body_col, screen_col, rot_z=0.0):
    cr, sr = cos(rot_z), sin(rot_z)
    def W(lx, ly, lz):
        return (x + lx * cr - ly * sr, y + lx * sr + ly * cr, z0 + lz)
    m.cbox(*W(0.0, 0.0, 0.90), 0.76, 0.78, 1.80, body_col, 0.03)
    m.box(*W(0.0, -0.36, 0.92), 0.66, 0.18, 0.12, COAL, tilt_z=rot_z)
    m.box(*W(0.0, -0.39, 1.32), 0.56, 0.04, 0.44, screen_col, tilt_z=rot_z)
    m.box(*W(0.0, -0.40, 1.66), 0.68, 0.05, 0.22, GOLD, tilt_z=rot_z)


def _add_mannequin(m: Builder, x, y, z0, coat_col, tilt=0.16):
    m.disc(x, y, z0 + 0.04, 0.30, 0.05, GOLD, "z", 8)
    m.rod((x, y, z0 + 0.05), (x, y, z0 + 0.82), 0.04, CHROME, 6)
    m.cbox(x, y, z0 + 1.15, 0.40, 0.22, 0.56, coat_col, 0.04)
    m.ball(x + 0.02, y, z0 + 1.60, 0.14, SNOW, 7, 5)
    m.box(x, y - 0.12, z0 + 1.42, 0.14, 0.08, 0.08, PLUM, tilt_y=tilt)


def build_three_tier_atrium(coll):
    """Enormous 3-Story Enclosed Mall Atrium (`Z=0`, `3.8`, `7.6`) matching Screenshots #1-#9."""
    p = Piece("LostMall_3Tier_Atrium", coll)
    rp = Piece("LostMall_Skylight_Vault_Roof", coll)
    m, mr = p.m, rp.m

    # Ground Concourse Floor (`X=-24..+24, Y=-18..+20, Z=0`) w/ Terrazzo Checkers & Ruby Border Strips (#4!)
    m.box(0.0, 1.0, -0.15, 49.0, 39.0, 0.30, STONE)
    nx_t, ny_t = 22, 18
    tw, td = 46.0 / nx_t, 36.0 / ny_t
    for i in range(nx_t):
        for j in range(ny_t):
            tx = -23.0 + (i + 0.5) * tw
            ty = -17.0 + (j + 0.5) * td
            if abs(tx) < 4.8 and -5.8 < ty < 2.2:
                continue
            is_border = (abs(abs(tx) - 6.8) < 1.1) or (abs(ty + 8.0) < 1.1)
            c = BRICK if is_border else (PALE if (i + j) % 2 == 0 else SLATE)
            m.box(tx, ty, 0.015, tw - 0.02, td - 0.02, 0.03, c)

    # Sunken Flooded Atrium Pit (`X=0, Y=-1.8`) w/ Murky Moss Planters, Lily Pads & Rowboat Canoe (#2/#3!)
    m.box(0.0, -1.8, -0.48, 9.8, 8.2, 0.24, IRONGREEN)
    for rx, ry, rw, rd in ((0.0, -5.8, 10.0, 0.48), (0.0, 2.2, 10.0, 0.48), (-4.9, -1.8, 0.48, 8.2), (4.9, -1.8, 0.48, 8.2)):
        m.cbox(rx, ry, 0.14, rw, rd, 0.55, BEACH, 0.04)
    # Floating Canoe + Lily Pads + Wild Moss/Rubble Heap (`#2`/`#4`)
    m.cbox(-2.2, -1.2, 0.02, 2.5, 0.86, 0.34, SNOW, 0.08)
    m.cbox(-2.2, -1.2, 0.12, 2.1, 0.64, 0.20, ORANGE, 0.04)
    for lpx, lpy, lr in ((2.4, -3.5, 0.55), (1.4, -4.0, 0.42), (3.0, -2.2, 0.48), (1.8, 0.2, 0.52)):
        m.disc(lpx, lpy, -0.02, lr, 0.04, LEAF, "z", 8)
    m.ball(2.4, -3.5, 0.05, 0.12, RED, 6, 4)
    m.ball(3.0, -2.2, 0.05, 0.12, RED, 6, 4)
    # Brick Planter Boxes (#5) & Fallen White Ceiling Plaster Rubble Pile (#4)
    for pbx, pby in ((-6.8, -8.5), (6.8, -8.5), (-6.8, 5.5), (6.8, 5.5)):
        m.cbox(pbx, pby, 0.35, 2.6, 1.6, 0.68, BRICK, 0.03)
        add_pine_tree(m, pbx, pby, 0.65, scale=0.65, trunk_col=TEAK, needle_col=MOSS)
    for rbx, rby, rbs in ((-2.4, -8.8, 0.45), (-1.5, -8.2, 0.38), (-1.8, -9.2, 0.32), (1.2, -6.4, 0.35)):
        m.cbox(rbx, rby, 0.18, rbs * 2.2, rbs * 1.6, rbs * 0.7, SNOW, 0.05)

    # Outer Perimeter Full 3-Story Enclosing Mall Walls (`H=11.6m`!) West, East & North (`Y=+19.0`)
    wall_pierced(m, (-23.8, -18.0), (-23.8, 19.0), 0.0, 11.6, 0.45, COAL, [], trim_col=STEEL)
    wall_pierced(m, ( 23.8,  19.0), ( 23.8, -18.0), 0.0, 11.6, 0.45, COAL, [], trim_col=STEEL)
    wall_pierced(m, (-23.8,  19.0), ( 23.8,  19.0), 0.0, 11.6, 0.45, SLATE,
                 [{"kind": "door", "s": -12.0, "w": 2.4, "z0": 0.0, "z1": 3.2, "hinge_open": 78.0, "door_col": RUST_RED}],
                 trim_col=STEEL)

    # 3-STORY BALCONY GALLERIES (`L2 Z=3.8`, `L3 Z=7.6`) Flanking Left (`X=-23.5..-8.5`), Right (`X=+8.5..+23.5`), & Back (`Y=+8.5..+18.8`)!
    for z_fl, fascia_col in ((3.8, STONE), (7.6, SLATE)):
        # West & East deep store decks (`L2` & `L3`)
        m.box(-16.0, 0.5, z_fl, 15.0, 36.0, 0.28, fascia_col)
        m.box( 16.0, 0.5, z_fl, 15.0, 36.0, 0.28, fascia_col)
        # Back North Connecting Bridge (`Y=+8.5..+18.8, X=-8.5..+8.5`)
        m.box(0.0, 13.6, z_fl, 17.2, 10.2, 0.28, fascia_col)
        # Iconic Teal-Blue Glass & Steel Atrium Balcony Railing (#1, #2, #6, #7!)
        for bx_r, by_r, bw_r, bd_r in (
            (-8.55, -4.5, 0.12, 26.2), (8.55, -4.5, 0.12, 26.2), (0.0, 8.55, 17.1, 0.12),
        ):
            m.box(bx_r, by_r, z_fl + 0.56, bw_r, bd_r, 0.96, GLASS_TEAL)
            m.box(bx_r, by_r, z_fl + 1.08, bw_r + 0.08, bd_r + 0.08, 0.10, STEEL)
        # Curved Glowing Neon Gallery Fasciae (#3: Amber/Cyan bands!) + Suspended SALE Banners (#8!)
        for rx_s, c_neon, words, f_dir in (
            (-8.45, AMBER,     "BOSYCO FASHION", "+x"),
            ( 8.45, CYAN_GLOW, "STEAK ESCAPE",   "-x"),
        ):
            m.cbox(rx_s, -2.5, z_fl - 0.35, 0.36, 12.0, 0.42, COAL, 0.04)
            m.box(rx_s + (0.18 if f_dir == "+x" else -0.18), -2.5, z_fl - 0.35, 0.04, 11.4, 0.12, c_neon)
            p.t.text(words, rx_s + (0.24 if f_dir == "+x" else -0.24), -2.5, z_fl - 0.35, 0.28, c_neon, f_dir, fit=8.5)
        for ban_x in (-7.2, 7.2):
            m.box(ban_x, -4.0, z_fl - 1.05, 0.08, 0.95, 1.45, RED)
            p.t.text("SALE", ban_x + (0.06 if ban_x < 0 else -0.06), -4.0, z_fl - 1.05, 0.24, SNOW, "+x" if ban_x < 0 else "-x", fit=0.8)

    # Full-Height Octagonal Concrete Atrium Columns + Alternating Avalon1928 Storefront Quoins, Windows & Striped Awnings!
    for cx_c in (-8.8, 8.8):
        for cy_c in (-12.5, -5.0, 2.5, 8.6):
            m.lathe([(0.0, 0.46, 0.46, cy_c, cx_c), (11.6, 0.42, 0.42, cy_c, cx_c)], PALE, 8)
            m.cbox(cx_c, cy_c, 0.24, 1.1, 1.1, 0.48, BRICK, 0.04)
    # Avalon1928 Keystone Windows & Valanced Fabric Awnings on L2/L3 Atrium Storefront Walls (`#1`/`1928_buildings_1.png`)!
    for wy_m in (-13.0, -7.0, -1.0, 5.0):
        add_avalon_window(m, -23.52, wy_m, 5.8, w=1.7, h=2.0, facing="+x", glass=GLASS, bars=1)
        add_avalon_window(m, -23.52, wy_m, 9.6, w=1.7, h=2.0, facing="+x", glass=GLOW if int(wy_m) == -7 else GLASS, bars=1)
        add_avalon_window(m,  23.52, wy_m, 5.8, w=1.7, h=2.0, facing="-x", glass=GLASS, bars=1)
        add_avalon_window(m,  23.52, wy_m, 9.6, w=1.7, h=2.0, facing="-x", glass=GLASS, bars=1)
    add_avalon_awning_valance(m, -8.85,  0.5, 3.35, 5.8, facing="+x", c1=PLUM, c2=CREAM, out=1.05)
    add_avalon_awning_valance(m,  8.85, -11.0, 3.35, 5.4, facing="-x", c1=RED,  c2=CREAM, out=1.05)
    add_avalon_awning_valance(m,  8.85,  1.5, 3.35, 5.8, facing="-x", c1=TEAL, c2=CREAM, out=1.05)
    add_avalon_dentil_cornice(mr, 0.0, 0.5, 47.6, 37.0, 11.6, CREAM, INK)

    # 3-LEVEL CRISSCROSSING GLASS ESCALATOR FLIGHTS (#1, #2, #6, #7!)
    _add_escalator_flight(m, (-5.4, -1.5), (-5.4, 8.5), 0.0, 3.85, width=1.4)
    _add_escalator_flight(m, ( 5.4,  8.5), ( 5.4,-1.5), 3.85, 7.65, width=1.4)
    _add_escalator_flight(m, (-5.4,  8.5), (-5.4,-1.5), 3.85, 7.65, width=1.4)
    _add_escalator_flight(m, ( 5.4, -1.5), ( 5.4, 8.5), 0.0, 3.85, width=1.4)

    # STOREFRONT BAYS WITH CORRUGATED ROLL-DOWN SECURITY SHUTTERS (#9!) & RICH VISIBLE INTERIORS:
    # 1. West Ground L1: PIXEL PALACE ARCADE (Crimson/Cyan Glow Neon Wing #1 bottom-right!)
    m.box(-12.5, -10.5, 1.9, 7.2, 8.2, 3.6, COAL)
    _add_arcade_cabinet(m, -10.2, -13.2, 0.02, RED, CYAN_GLOW, rot_z=0.0)
    _add_arcade_cabinet(m, -10.2, -11.4, 0.02, NAVY, GOLD, rot_z=0.0)
    _add_arcade_cabinet(m, -10.2,  -9.6, 0.02, PLUM, ECTO_GREEN, rot_z=0.0)
    m.box(-8.6, -11.4, 3.35, 0.14, 7.2, 0.55, RED)
    p.t.text("PIXEL PALACE ARCADE", -8.48, -11.4, 3.35, 0.30, CYAN_GLOW, "+x", fit=6.4)
    _add_roll_shutter(m, -8.85, -11.4, 0.0, 6.2, 3.0, facing="x", open_ratio=0.72)

    # 2. West L1 North & L2: VELVET MODE BOUTIQUE (Mannequins, Sofas, Planks & Half-Lowered Roll Shutter!)
    add_plank_floor(m, -12.8, 0.5, 0.02, 7.5, 8.5, c1=TEAK, c2=CLAY)
    _add_mannequin(m, -10.5, -1.5, 0.03, RED, tilt=0.22)
    _add_mannequin(m, -10.5,  1.2, 0.03, TEAL, tilt=-0.18)
    _add_mannequin(m, -12.6,  0.0, 0.03, GOLD, tilt=0.14)
    add_sofa_with_pillows(m, -14.2, -1.8, 0.03, wd=1.8, col=PLUM, pillow=GOLD, rot_z=pi * 0.5)
    add_slatted_counter(m, -13.5, 2.2, 0.03, length=3.0, col_body=NAVY, col_slat=GOLD, col_top=CREAM, rot_z=pi * 0.5)
    _add_roll_shutter(m, -8.85, 0.5, 0.0, 6.2, 3.0, facing="x", open_ratio=0.45)

    # 3. East Ground L1: STARDUST FOOD COURT & CINEMA BOOTH (#4 & #9!)
    add_slatted_counter(m, 11.8, -11.0, 0.03, length=5.2, col_body=RUST_RED, col_slat=TEAK, col_top=CREAM, rot_z=pi * 0.5)
    add_dining_setting(m, 10.2, -6.5, 0.03, w=1.8, d=1.0, cloth=CREAM)
    _add_roll_shutter(m, 8.85, -11.0, 0.0, 5.8, 3.0, facing="x", open_ratio=0.55)
    # East L1 North: Books & Toys Emporium + Carousel Kiosk (#8!)
    add_packed_bookcase(m, 12.2, 3.8, 0.03, w=2.4, h=2.4, rot_z=pi * 0.5)
    add_packed_bookcase(m, 12.2, 0.5, 0.03, w=2.4, h=2.4, rot_z=pi * 0.5)
    _add_roll_shutter(m, 8.85, 1.5, 0.0, 6.2, 3.0, facing="x", open_ratio=0.62)
    # Merry-Go-Round Kid Carousel on L2 Plaza Deck (#8 left side!)
    m.disc(-11.5, -13.5, 4.0, 1.55, 0.16, RED, "z", 12)
    m.rod((-11.5, -13.5, 4.1), (-11.5, -13.5, 6.2), 0.12, GOLD, 8)
    m.cone(-11.5, -13.5, 6.2, 1.68, 0.06, 0.95, NAVY, n=12)

    # 4. East L2: Twin 35mm Cinema Projector Booth & Red Velvet Theater Seats (#9 bottom-right!)
    for prx in (11.2, 12.8):
        m.cbox(prx, -11.5, 4.45, 0.52, 0.85, 1.15, STEEL, 0.03)
        m.disc(prx + 0.28, -11.5, 5.25, 0.28, 0.08, COAL, "x", 10)
        m.disc(prx + 0.28, -10.9, 4.95, 0.24, 0.08, GOLD, "x", 10)
    m.box(15.2, -11.5, 5.45, 0.14, 4.6, 2.2, SNOW)
    # Back L2 & L3 North Balconies: Security CCTV Bank + Hanging Geometric Wireframe Globes (#8!)
    m.cbox(-12.5, 11.8, 4.42, 2.8, 1.0, 1.0, COAL, 0.03)
    for cmx in (-13.3, -12.5, -11.7):
        m.box(cmx, 11.28, 5.25, 0.58, 0.04, 0.38, ECTO_GREEN)
    # Vertical Suspended Brass Cluster Ornaments (#7 left & right sides!)
    for clx in (-6.8, 6.8):
        m.rod((clx, -1.0, 11.5), (clx, -1.0, 2.5), 0.025, GOLD, 5)
        for kz, kc in ((4.0, AMBER), (6.0, GOLD), (8.0, CYAN_GLOW), (10.0, GOLD)):
            m.ball(clx, -1.0, kz, 0.36, kc, 8, 6)

    # Central Scenic Glass Cylinder Elevator Shaft Rising Through All 3 Atrium Tiers (#2!)
    ex, ey = 0.0, 5.8
    for ax in (-1.45, 1.45):
        m.cbox(ex + ax, ey, 5.5, 0.55, 2.8, 12.2, PALE, 0.04)  # white masonry twin shaft piers (#2 center!)
        m.box(ex + ax, ey - 1.42, 5.5, 0.16, 0.06, 12.2, RUST_RED)
    for lz_f in (1.4, 5.2, 9.0):
        m.box(ex, ey - 1.25, lz_f, 2.2, 0.10, 2.4, CLEAR_GLASS)
    m.cbox(ex, ey, 11.8, 3.6, 3.2, 0.45, COAL, 0.04)

    # Paranormal Investigation Base Camp in Foreground Concourse (`Y=-9..-13`): Salt Circle, Candles, FLIR & Laser Beams!
    for i in range(14):
        a = i * tau / 14
        m.box(cos(a) * 1.55, -8.5 + sin(a) * 1.35, 0.045, 0.52, 0.20, 0.04, SNOW, tilt_z=a + pi * 0.5)
    for ca in (0.4, 1.6, 2.8, 4.0, 5.2):
        m.rod((cos(ca) * 1.1, -8.5 + sin(ca) * 0.9, 0.02), (cos(ca) * 1.1, -8.5 + sin(ca) * 0.9, 0.22), 0.045, CREAM, 6)
        m.ball(cos(ca) * 1.1, -8.5 + sin(ca) * 0.9, 0.26, 0.045, FIRE_GLOW, 6, 4)
    for tx_g, ty_g in ((-2.0, -12.0), (2.0, -12.0)):
        m.box(tx_g, ty_g, 0.74, 2.4, 1.0, 0.08, STEEL)
        for lx_t in (-1.0, 1.0):
            for ly_t in (-0.4, 0.4):
                m.rod((tx_g + lx_t, ty_g + ly_t, 0.02), (tx_g + lx_t, ty_g + ly_t, 0.72), 0.035, INK, 6)
    for mx_g in (-2.6, -1.4):
        m.cbox(mx_g, -12.0, 1.05, 0.65, 0.35, 0.50, COAL, 0.02)
        m.box(mx_g, -11.82, 1.06, 0.50, 0.03, 0.36, CYAN_GLOW)
    for ltx, lty, tgt_x, tgt_y, bcol in ((-4.2, -9.0, 4.2, 1.5, CYAN_GLOW), (4.2, -9.0, -4.2, 1.5, ECTO_GREEN)):
        for a_leg in (0.0, 2.1, 4.2):
            m.rod((ltx + cos(a_leg) * 0.42, lty + sin(a_leg) * 0.42, 0.02), (ltx, lty, 1.35), 0.026, INK, 5)
        m.cbox(ltx, lty, 1.44, 0.28, 0.36, 0.22, COAL, 0.02)
        m.rod((ltx, lty, 1.44), (tgt_x, tgt_y, 2.0), 0.014, bcol, 5)

    # VAULTED X-BRACED CENTRAL SKYLIGHT ROOF & CEILING COFFERS W/ MISSING TILES (`LostMall_Skylight_Vault_Roof`)!
    mr.box(-16.0, 0.5, 11.75, 15.6, 37.0, 0.24, SLATE)
    mr.box( 16.0, 0.5, 11.75, 15.6, 37.0, 0.24, SLATE)
    # Pitched translucent skylight ridge canopy (`/^\`, X=-8.2..+8.2, Z=11.8 -> 14.5)
    mr.surface([
        [(-8.2, y_s, 11.8 + d), (0.0, y_s, 14.5 + d), (8.2, y_s, 11.8 + d)]
        for y_s in (-18.0, 19.0)
    ], CLEAR_GLASS, closed=False, caps=False) if False else None
    for y0_p, y1_p in ((-18.0, 19.0),):
        mr.surface([[(-8.2, y0_p, 11.8), (0.0, y0_p, 14.5), (0.0, y1_p, 14.5), (-8.2, y1_p, 11.8)],
                    [(-8.2, y0_p, 11.9), (0.0, y0_p, 14.6), (0.0, y1_p, 14.6), (-8.2, y1_p, 11.9)]], CLEAR_GLASS)
        mr.surface([[( 8.2, y0_p, 11.8), (0.0, y0_p, 14.5), (0.0, y1_p, 14.5), ( 8.2, y1_p, 11.8)],
                    [( 8.2, y0_p, 11.9), (0.0, y0_p, 14.6), (0.0, y1_p, 14.6), ( 8.2, y1_p, 11.9)]], CLEAR_GLASS)
    for ry_tr in (-14.0, -8.0, -2.0, 4.0, 10.0, 16.0):
        mr.rod((-8.2, ry_tr, 11.8), (0.0, ry_tr, 14.4), 0.10, STEEL, 6)
        mr.rod(( 8.2, ry_tr, 11.8), (0.0, ry_tr, 14.4), 0.10, STEEL, 6)
        mr.rod((-8.2, ry_tr, 11.8), (8.2, ry_tr, 11.8), 0.10, STEEL, 6)
    for sy_x in (-11.0, -5.0, 1.0, 7.0, 13.0):
        mr.rod((-6.5, sy_x - 2.8, 12.2), (6.5, sy_x + 2.8, 12.2), 0.055, COAL, 5)
        mr.rod(( 6.5, sy_x - 2.8, 12.2), (-6.5, sy_x + 2.8, 12.2), 0.055, COAL, 5)

    ob = p.done(); ro = rp.done(); ro.parent = ob
    avalon_paint(family(ob), tag="Atrium3Tier", emissive_hexes=wk.kit.EMISSIVE + (CYAN_GLOW, ECTO_GREEN, VIOLET_GLOW))

    # Flooded Stagnant Atrium Basin (`WATER_SURFACE`)
    water = build_ocean_sheet("Mall_AtriumPoolWater", coll, 9.2, 7.6, z_water=-0.04, nx=18, ny=14, amp=0.025, tag="MallPool")
    water.location = (0.0, -1.8, 0.0)

    # Animated Scenic Glass Elevator Cab (`Maint_Elevator_Car`, cycling Cave B1 <-> L1 <-> L2 <-> L3!)
    ec = Builder()
    ec.cbox(0.0, 0.0, 0.08, 2.35, 2.35, 0.16, STEEL, 0.02)
    ec.cbox(0.0, 0.0, 2.55, 2.35, 2.35, 0.16, STEEL, 0.02)
    ec.ball(0.0, 0.0, 2.42, 0.16, LAMPGLOW, 8, 5)
    for cx_c in (-1.08, 1.08):
        for cy_c in (-1.08, 1.08):
            ec.box(cx_c, cy_c, 1.32, 0.10, 0.10, 2.42, GOLD)
    ec.box(0.0, -1.08, 1.25, 2.15, 0.06, 2.20, CLEAR_GLASS)
    ec.cbox(-0.55, 0.45, 0.42, 0.72, 0.42, 0.48, RED, 0.02)
    car_ob = ec.build_mesh("Maint_Elevator_Car", coll)
    car_ob.location = (ex, ey, 0.15)
    avalon_paint([car_ob], tag="ElevCar")
    for fr, ez_f in ((1, 0.15), (40, 3.90), (80, 7.70), (120, -3.40), (160, 0.15)):
        car_ob.location = (ex, ey, ez_f)
        car_ob.keyframe_insert(data_path="location", frame=fr)

    # Animated Hovering Spectral Entity (`Mall_Spectral_Entity`)
    sp = Builder()
    sp.cone(0.0, 0.0, -0.55, 0.52, 0.22, 1.35, ECTO_GREEN, n=10)
    sp.ball(0.0, 0.0, 0.38, 0.26, CYAN_GLOW, 10, 8)
    sp.cone(0.0, 0.0, 0.38, 0.32, 0.06, 0.48, TEAL, n=8)
    for wa in (0.0, 1.57, 3.14, 4.71):
        sp.ball(cos(wa) * 0.85, sin(wa) * 0.85, -0.05, 0.10, VIOLET_GLOW, 7, 5)
    specter = sp.build_mesh("Mall_Spectral_Entity", coll)
    specter.location = (0.0, -1.8, 2.25)
    avalon_paint([specter], tag="MallSpecter", emissive_hexes=wk.kit.EMISSIVE + (CYAN_GLOW, ECTO_GREEN, VIOLET_GLOW))
    for fr, pz, rz in ((1, 2.1, -0.2), (80, 2.7, 0.25), (160, 2.1, -0.2)):
        specter.location = (0.0, -1.8, pz)
        specter.rotation_euler = (0.0, 0.0, rz)
        specter.keyframe_insert(data_path="location", frame=fr)
        specter.keyframe_insert(data_path="rotation_euler", frame=fr)
    return [ob, water, car_ob, specter]


def build_city_cave_connector(coll):
    """Sculpted Arched City Cave Vault (`Y=+19..+33, Z=-3.5`) behind North Mall Passage."""
    pc = Piece("LostMall_CityCave_Passage", coll)
    rc = Piece("LostMall_CityCave_Arch_Roof", coll)
    mc, mcr = pc.m, rc.m

    # Switchback Stairs descending North wall door (`-12.0, 19.2, Z=0 -> -3.4`) into Arched Limestone Cave!
    furn_staircase(mc, (-12.0, 19.4), (-12.0, 25.4), 0.0, -3.45, width=2.4, col_step=TEAK, col_rail=MARIGOLD)
    mc.box(-2.0, 27.5, -3.65, 34.0, 13.0, 0.30, SEAL)
    # Continuous Horseshoe Faceted Cavern Vault Ribs (bottom anchors solid; top arch inside `*_Roof`!)
    for rx_c in range(-18, 16, 3):
        for seg in range(10):
            ang = seg * (pi / 9.0)
            rr = 6.2
            tgt = mc if seg in (0, 1, 8, 9) else mcr
            tgt.box(rx_c, 27.2 + cos(ang) * rr, -1.0 + sin(ang) * rr, 2.95, 1.4, 0.85,
                    SLATE if (rx_c + seg) % 2 == 0 else COAL, tilt_x=ang - pi * 0.5)
    # Stalactites (`*_Roof`), Stalagmites, Glowing Crystals & Wooden Cave Duckboard Bridge
    for sx_s, sy_s, h_s in ((-14.0, 24.5, 2.4), (-5.0, 28.5, 3.1), (4.5, 26.5, 2.8)):
        mc.cone(sx_s, sy_s, -3.5, 0.72, 0.12, h_s, BEACH, n=7)
    for lx_t, ly_t, h_t in ((-10.0, 27.2, 2.2), (0.0, 27.2, 2.6)):
        mcr.cone(lx_t, ly_t, 5.2 - h_t, 0.08, 0.58, h_t, STONE, n=6)
    for kx, ky in ((-14.5, 29.5), (-3.0, 30.2), (6.5, 29.0)):
        for ki in range(4):
            mc.cone(kx + cos(ki * 1.4) * 0.25, ky + sin(ki * 1.4) * 0.25, -3.5, 0.22, 0.04, 1.0, CYAN_GLOW, n=6)
    mc.box(-5.0, 27.2, -3.20, 14.0, 1.9, 0.16, TEAK)
    for lx_l in (-16.0, -9.0, -2.0, 5.0):
        mc.rod((lx_l, 25.0, -3.5), (lx_l, 25.0, -2.2), 0.04, ORANGE, 6)
        mc.ball(lx_l, 25.0, -2.1, 0.14, FIRE_GLOW, 6, 4)

    ob_c = pc.done(); ro_c = rc.done(); ro_c.parent = ob_c
    avalon_paint(family(ob_c), tag="CavePassage", emissive_hexes=wk.kit.EMISSIVE + (CYAN_GLOW,))

    cw = build_ocean_sheet("Mall_CaveStreamWater", coll, 32.0, 4.6, z_water=-3.48, nx=24, ny=10, amp=0.032, tag="CaveStream")
    cw.location = (-2.0, 27.2, 0.0)

    place_cast_crowd_figures(coll, [
        (-2.0, -13.2, 0.02, 0.0, False),
        ( 1.8, -13.2, 0.02, 0.0, False),
        (-3.6,  -7.5, 0.02, -0.5, False),
        ( 4.0,  -6.5, 0.02,  2.3, False),
        ( 3.0,   8.2, 3.96, pi, False),
        (-5.5,  27.2, -3.10, -pi * 0.5, False),
    ], tag="LostMall_Crew_Figures")
    return [ob_c, cw]


def main():
    coll = fresh("LostMall_Complex")
    c_atr = bpy.data.collections.new("LostMall_3Tier_Atrium")
    c_cav = bpy.data.collections.new("LostMall_CityCave")
    for c in (c_atr, c_cav):
        bpy.context.scene.collection.children.link(c)

    build_three_tier_atrium(c_atr)
    build_city_cave_connector(c_cav)

    clean_export_glb(HERE / "LostMall_Complex.glb")
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "LostMall_Complex.blend"), compress=True)
    print(f"Exported {HERE / 'LostMall_Complex.blend'} and .glb")

    if "--no-renders" not in sys.argv:
        from avalon1928_kit import stage, shoot
        stage(sun=(42, 12, 145), strength=3.0, sky="9ab6cc", sky_strength=0.78)
        shoot("lost_mall_overview.png", (0.0, -48.0, 26.0), (0.0, 2.0, 4.0), 26, (1600, 860))
        shoot("lost_mall_eyelevel.png", (0.0, -18.5, 3.4), (0.0, 5.5, 4.2), 24, (1600, 860))
        for ob in bpy.data.objects:
            if ob.name.endswith("_Roof"):
                ob.hide_render = True
        shoot("lost_mall_stores_cutaway.png", (-5.0, -28.0, 18.0), (1.0, 1.0, 2.8), 26, (1600, 860))
        shoot("lost_mall_elevator_cave.png", (-22.0, 36.0, 10.5), (-3.0, 22.0, -1.0), 26, (1600, 860))


if __name__ == "__main__":
    main()
