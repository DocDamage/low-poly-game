"""Avalon-style The Forgotten Underground (Rebuilt to Reference Screenshots #10-#15):
  - Buried Vaulted Heritage Station (`#12`/`#13`): fluted columns w/ exposed rebar, sagging catenary cables,
    ticket barrier rows along platforms, broken overhead skylight & tilted moss-draped 1928 Sprague Car
  - Iconic Circular Bolted-Flange Cast-Iron Flooded Tunnel Bore (`#11`/`#14`): 14-segment arched flanged
    tunnel ribs (`Subway_FloodWater` submerging dual rails & wooden sleepers) w/ rusty ladder & catwalk
  - Underground Tunnel Settlement (`#10`/`#15`): wooden timber plank walkway flanked by illuminated Blue Metro
    Passenger Cars, glowing A-frame canvas tents, barrel campfire, leaning loft ladder & hydro racks
  - Animated Maintenance Work Train, Sealed 1904 Ceremonial Vault & Arched Deepstone City Cave Connector

Exports:
  ForgottenUnderground_Network.blend
  ForgottenUnderground_Network.glb
Renders:
  underground_net_overview.png
  underground_net_station_eyelevel.png
  underground_net_flooded_tunnel.png
  underground_net_settlement_cave.png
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
    add_bunting_strand, add_pediment_portico, add_pine_tree,
    add_slatted_counter, add_wainscot_and_tile_floor, avalon_paint,
    build_awning_strip, build_goosenecks, build_ocean_sheet,
    build_signboard_3d, clean_export_glb, family, fresh, furn_staircase,
    wall_pierced,
)
from avalon_interior_kit import (
    add_packed_bookcase, add_chandelier, add_plank_floor, place_cast_crowd_figures,
)

HERE = wk.kit.HERE = HERE_DIR
CYAN_GLOW = "4ef0ff"
VIOLET_GLOW = "b56eff"


def _add_rail_bed(m: Builder, x0, x1, y_c, z_top):
    L = abs(x1 - x0)
    n_ties = max(6, int(L / 0.85))
    for k in range(n_ties):
        tx = min(x0, x1) + (k + 0.5) * (L / n_ties)
        m.box(tx, y_c, z_top - 0.08, 0.24, 2.1, 0.14, TEAK)
    xm = (x0 + x1) * 0.5
    for dy in (-0.72, 0.72):
        m.box(xm, y_c + dy, z_top + 0.04, L, 0.09, 0.12, STEEL)
    m.box(xm, y_c - 1.05, z_top + 0.06, L, 0.08, 0.14, RUST_RED)


def _add_sprague_car(coll, name, pos, rot_z, body_col, roof_col, trim_col, lit=False, cutaway=True, tilt=0.0):
    """Curved-roof classic metro passenger car (#12 / #15) w/ rounded brow, interior seats & grab poles."""
    p = Piece(name, coll)
    rp = Piece(f"{name}_Roof", coll) if cutaway else None
    m = p.m
    mr = rp.m if rp else m
    L, Wd, H = 9.4, 2.72, 2.55
    hl, hw = L * 0.5, Wd * 0.5

    m.cbox(0.0, 0.0, 0.52, L, Wd, 0.18, COAL, 0.03)
    for bx in (-2.9, 2.9):
        for wx in (-0.6, 0.6):
            for wy in (-0.72, 0.72):
                m.disc(bx + wx, wy, 0.26, 0.26, 0.10, STEEL, "y", 10)
    wall_pierced(m, (-hl, -hw), (hl, -hw), 0.60, H, 0.14, body_col,
                 [{"kind": "door", "s": 0.0, "w": 1.45, "z0": 0.0, "z1": 2.0, "hinge_open": 0.0, "door_col": STEEL},
                  {"kind": "window", "s": -2.5, "w": 1.7, "z0": 0.85, "z1": 1.9},
                  {"kind": "window", "s":  2.5, "w": 1.7, "z0": 0.85, "z1": 1.9}],
                 trim_col=trim_col, glass_col=CLEAR_GLASS)
    wall_pierced(m, (hl, hw), (-hl, hw), 0.60, H, 0.14, body_col,
                 [{"kind": "window", "s": -2.5, "w": 1.7, "z0": 0.85, "z1": 1.9},
                  {"kind": "window", "s":  0.0, "w": 1.7, "z0": 0.85, "z1": 1.9},
                  {"kind": "window", "s":  2.5, "w": 1.7, "z0": 0.85, "z1": 1.9}],
                 trim_col=trim_col, glass_col=CLEAR_GLASS)
    wall_pierced(m, (-hl, hw), (-hl, -hw), 0.60, H, 0.14, body_col,
                 [{"kind": "window", "s": -0.58, "w": 0.82, "z0": 0.95, "z1": 1.95},
                  {"kind": "window", "s":  0.58, "w": 0.82, "z0": 0.95, "z1": 1.95}],
                 trim_col=trim_col, glass_col=CLEAR_GLASS)
    wall_pierced(m, (hl, -hw), (hl, hw), 0.60, H, 0.14, body_col,
                 [{"kind": "door", "s": 0.0, "w": 0.95, "z0": 0.0, "z1": 2.0, "hinge_open": 75.0, "door_col": TEAK}],
                 trim_col=trim_col, glass_col=CLEAR_GLASS)
    # Teal lower skirt & rounded cambered brow (#12!) + warm lit seats/poles!
    m.box(0.0, -hw - 0.08, 0.92, L, 0.04, 0.62, TEAL if body_col == BRICK else trim_col)
    m.box(0.0,  hw + 0.08, 0.92, L, 0.04, 0.62, TEAL if body_col == BRICK else trim_col)
    for sy_b in (-hw + 0.36, hw - 0.36):
        m.box(-2.4, sy_b, 0.92, 3.2, 0.48, 0.14, TEAK)
        m.box( 2.4, sy_b, 0.92, 3.2, 0.48, 0.14, TEAK)
    for gx in (-2.0, 0.0, 2.0):
        m.rod((gx, -0.45, 0.62), (gx, -0.45, 3.0), 0.025, GOLD, 6)
    if lit:
        for lx_b in (-2.4, 0.0, 2.4):
            mr.ball(lx_b, 0.0, 2.95, 0.18, LAMPGLOW, 8, 5)
    # Multi-facet cambered barrel subway roof (#12!)
    for seg, dy_o, dz_o, tilt_s in ((-1.05, -0.95, 3.22, -0.35), (0.0, 0.0, 3.38, 0.0), (1.05, 0.95, 3.22, 0.35)):
        mr.box(0.0, dy_o, dz_o, L + 0.2, 1.05, 0.18, roof_col, tilt_x=tilt_s)
    m.ball(-hl - 0.08, 0.0, 2.95, 0.20, LAMPGLOW if lit else SNOW, 8, 5)

    ob = p.done()
    if rp:
        ro = rp.done(); ro.parent = ob
    avalon_paint(family(ob), tag=name, emissive_hexes=wk.kit.EMISSIVE + (CYAN_GLOW,))
    ob.location = pos
    ob.rotation_euler = (tilt * 0.4, tilt, rot_z)
    return ob


def build_buried_station_and_settlement(coll):
    """Vaulted Buried Station (`#12`/`#13`) + East Tunnel Camp Settlement & Wood Walkway (`#10`/`#15`)."""
    p = Piece("Subway_Buried_Station", coll)
    rp = Piece("Subway_Buried_Station_Roof", coll)
    m, mr = p.m, rp.m

    # Sunken Track Bed (`Z=-1.4`, `Y=-12.5..-3.5`) flanked by South & North Concourse Platforms (`Z=0.0`)
    m.box(0.0, -8.0, -1.55, 48.0, 9.2, 0.30, COAL)
    _add_rail_bed(m, -23.5, 23.5, -10.0, -1.40)
    _add_rail_bed(m, -23.5, 23.5, -6.0,  -1.40)
    for py, pd in ((-15.6, 5.8), (-1.2, 4.4)):
        m.box(0.0, py, -0.70, 48.0, pd, 1.40, STONE)
        nx, ny = 20, 3
        tw, td = 46.0 / nx, (pd - 0.5) / ny
        for i in range(nx):
            for j in range(ny):
                m.box(-23.0 + (i + 0.5) * tw, py - (pd - 0.5) * 0.5 + (j + 0.5) * td, 0.015,
                      tw - 0.02, td - 0.02, 0.03, PALE if (i + j) % 2 == 0 else SLATE)
    m.box(0.0, -12.8, 0.025, 48.0, 0.28, 0.03, MARIGOLD)
    m.box(0.0,  -3.3, 0.025, 48.0, 0.28, 0.03, MARIGOLD)

    # Fluted Columns w/ Protruding Torn Rebar (#13!) + Ticket Turnstile Barrier Rows Flanking BOTH Platforms (#13!)
    for px_c in (-19.0, -11.5, -4.0, 3.5, 11.0, 18.5):
        for py_c in (-13.4, -2.5):
            m.cbox(px_c, py_c, 2.75, 0.88, 0.88, 5.5, SLATE, 0.05)
            m.box(px_c, py_c, 5.35, 1.35, 1.35, 0.45, COAL)
            for rb_z in (2.2, 2.8, 3.4):
                m.rod((px_c - 0.58, py_c, rb_z), (px_c + 0.58, py_c + 0.14, rb_z + 0.16), 0.024, RUST_RED, 5)
            m.ball(px_c, py_c + (0.65 if py_c < -8 else -0.65), 4.1, 0.22, LAMPGLOW, 7, 5)
    # Continuous Row of Brass/Enamel Ticket Turnstiles along South & North Track Aprons (#13!)
    for kx in range(10):
        tx_b = -18.5 + kx * 1.45
        m.cbox(tx_b, -14.2, 0.50, 0.30, 1.15, 0.98, BEACH, 0.03)
        m.box(tx_b, -13.7, 0.88, 0.34, 0.22, 0.24, NAVY)
        m.rod((tx_b + 0.16, -14.2, 0.68), (tx_b + 0.62, -13.9, 0.48), 0.032, GOLD, 5)
    # Sagging Overhead Power Cables spanning across Sunken Track Pit (#13 center!)
    m.strand([(-9.0, -12.8, 0.65, 0.03), (-7.5, -8.0, 0.15, 0.03), (-6.0, -3.3, 0.65, 0.03)], COAL, 5)
    m.strand([(-2.0, -12.8, 1.15, 0.03), (-0.5, -8.0, 0.55, 0.03), ( 1.0, -3.3, 1.15, 0.03)], COAL, 5)
    # Concrete Rubble Slabs + Moss & Lush Ferns (#12/#13!) + Transfer Stairs -> The Lost Mall!
    for rx, ry, rz in ((-16.0, -10.5, -1.2), (-14.5, -8.5, -1.15), (-5.5, -9.0, -1.2), (-2.0, -7.2, -1.15)):
        m.box(rx, ry, rz, 1.6, 1.2, 0.24, STONE, tilt_x=0.22, tilt_y=-0.16)
    for mx, my, sc in ((-17.5, -9.8, 0.62), (-13.0, -11.2, 0.50), (-11.0, -7.0, 0.55), (1.0, -10.5, 0.60)):
        add_pine_tree(m, mx, my, -1.35, scale=sc, trunk_col=TEAK, needle_col=MOSS)
    m.box(0.0, -18.4, 2.75, 48.0, 0.35, 5.5, BRICK)
    m.box(0.0, -18.18, 0.75, 46.0, 0.08, 1.4, NAVY)
    for wx_s in (-15.0, -9.0, -3.0, 3.0):
        add_avalon_window(m, wx_s, -18.16, 2.7, w=1.75, h=2.1, facing="+y", glass=GLOW if int(wx_s) == -9 else GLASS, bars=1)
    add_avalon_dentil_cornice(mr, 0.0, -18.4, 48.0, 0.6, 5.55, CREAM, INK)
    build_goosenecks(m, [-15.0, -9.0, -3.0, 3.0], 0.0, -18.1, 4.3, dir_y=1.0)
    build_signboard_3d(p, "GRAND CENTRAL - HERITAGE & METROPOLITAN", -9.0, -18.0, 4.3, 12.5, h=0.68,
                       bg=NAVY, trim=GOLD, ink=CREAM, facing="+y")
    furn_staircase(m, (-21.0, -15.0), (-21.0, -18.2), 0.02, 3.8, width=2.2, col_step=STONE, col_rail=INK)
    build_signboard_3d(p, "TO THE LOST MALL ->", -20.5, -13.5, 2.8, 4.6, h=0.52, bg=TEAL, trim=GOLD, ink=CREAM, facing="+y")

    # EAST TUNNEL SETTLEMENT (`#10` bottom right & `#15`! X=+6..+22, Y=-18..-6):
    # Timber plank central runway across track bed (#15!) + Glowing Tents (#10) + Barrel Campfire + Leaning Ladder + Hydroponics!
    add_plank_floor(m, 14.5, -10.0, -0.82, 13.5, 3.2, c1=TEAK, c2=CLAY)  # wooden plank settlement bridge (#15 center!)
    add_plank_floor(m, 14.5, -15.4, 0.03, 14.0, 4.6, c1=TEAK, c2=CLAY)
    m.disc(11.0, -15.4, 0.08, 0.65, 0.10, STONE, "z", 8)
    m.cone(11.0, -15.4, 0.25, 0.34, 0.04, 0.72, FIRE_GLOW, n=7)         # settlement campfire (#10!)
    for tx_t, col_t in ((8.4, OLIVE), (13.6, ORANGE)):                   # A-frame glowing explorer tents (#10!)
        m.cbox(tx_t, -15.8, 0.72, 2.1, 1.8, 1.35, col_t, 0.05)
        m.ball(tx_t, -15.8, 0.72, 0.24, LAMPGLOW, 6, 4)
    add_slatted_counter(m, 17.8, -15.6, 0.05, length=3.4, col_body=NAVY, col_slat=TEAK, col_top=CREAM)
    build_awning_strip(m, 17.8, -15.1, 2.45, 3.6, 0.0, out=0.85, drop=0.25, c1=RUST_RED, c2=GOLD, rot_z=pi)
    p.t.text("LANTERN MARKET BAZAAR", 17.8, -16.1, 2.85, 0.26, GOLD, "-y", fit=4.2)
    furn_staircase(m, (19.8, -12.5), (19.8, -14.8), 0.02, 2.9, width=0.95, col_step=TEAK, col_rail=TEAK)  # leaning timber loft ladder (#15!)
    # Vaulted Broken Skylight Station Ceiling (`*_Roof`) letting beams into overgrown central track pit (#12/#13!)
    for rx_a in (-18.0, -10.0, -2.0, 6.0, 14.0, 22.0):
        mr.box(rx_a, -8.0, 5.75, 0.55, 20.0, 0.55, STEEL)
    mr.box(-12.5, -8.0, 6.05, 22.0, 20.5, 0.20, SLATE)
    mr.box( 12.5, -8.0, 6.05, 22.0, 20.5, 0.20, SLATE)
    mr.box(0.0, -8.0, 6.05, 5.0, 20.5, 0.05, CLEAR_GLASS)

    ob = p.done(); ro = rp.done(); ro.parent = ob
    avalon_paint(family(ob), tag="StationSettlement")

    # Derailed Vintage 1928 Sprague Car (Red & Teal #12!) + Lit Settlement Blue Metro Cars (#15!)
    car_1928 = _add_sprague_car(coll, "Subway_Sprague_1928_Car", (-11.5, -9.6, -1.35), 0.14,
                                BRICK, SLATE, GOLD, lit=False, cutaway=True, tilt=0.14)
    car_home_n = _add_sprague_car(coll, "Settlement_Home_Car_N", (12.0, -6.0, -1.35), 0.0,
                                  NAVY, STEEL, GOLD, lit=True, cutaway=True, tilt=0.0)
    car_home_s = _add_sprague_car(coll, "Settlement_Home_Car_S", (12.0, -10.2, -1.35), 0.0,
                                  NAVY, STEEL, GOLD, lit=True, cutaway=True, tilt=0.0)
    return [ob, car_1928, car_home_n, car_home_s]


def build_circular_flooded_tunnels(coll):
    """Iconic 16-Segment Circular Bolted-Flange Cast-Iron Flooded Tunnel Tube (`#11` / `#14`!)."""
    p = Piece("Subway_Circular_Flooded_Tunnels", coll)
    rp = Piece("Subway_Circular_Flooded_Tunnels_Roof", coll)
    m, mr = p.m, rp.m

    # Flooded Tunnel Trench Invert (`Z=-1.55`, `Y=+1.5..+12.5`) + Submerged Dual Tracks & Ties (#11/#14!)
    m.box(0.0, 7.0, -1.70, 48.0, 11.2, 0.30, COAL)
    _add_rail_bed(m, -23.5, 23.5, 5.2, -1.55)
    _add_rail_bed(m, -23.5, 23.5, 10.6, -1.55)

    # TRUE 14-SEGMENT CIRCULAR BOLTED-FLANGE IRON RINGS (`R=2.95`, `Y_center=5.2` & `10.6`)!
    # Lower invert + mid-sides form full solid U-curved barrel walls; crown segments (`ang 40..140°`) sit in `*_Roof`!
    for ty_t in (5.2, 10.6):
        r_ring = 2.68
        for seg in range(14):
            a0 = radians(-15) + seg * (radians(210) / 14.0)
            a1 = radians(-15) + (seg + 1) * (radians(210) / 14.0)
            am = (a0 + a1) * 0.5
            seg_len = r_ring * (a1 - a0) + 0.04
            # Continuous outer iron shell panels along X (`-23.5..+23.5`)
            is_crown = 3 <= seg <= 10
            tgt = mr if is_crown else m
            tgt.box(0.0, ty_t + cos(am) * r_ring, 0.05 + sin(am) * r_ring, 47.0, 0.14, seg_len,
                    COAL if seg % 2 == 0 else SLATE, tilt_x=am - pi * 0.5)
            # Protruding Bolted Cast-Iron Circular Flange Ribs (`rx` every `1.8m` -> #11 & #14!)
            for rx_rib in range(-22, 23, 2):
                tgt.box(rx_rib, ty_t + cos(am) * (r_ring - 0.12), 0.05 + sin(am) * (r_ring - 0.12), 0.24, 0.34, seg_len,
                        RUST_RED if (rx_rib % 4 == 0) else SLATE, tilt_x=am - pi * 0.5)
        # Longitudinal horizontal bolt stringer ribs along curved walls (#11!)
        for ang_s in (radians(8), radians(32)):
            for side in (-1, 1):
                m.box(0.0, ty_t + side * cos(ang_s) * (r_ring - 0.16), 0.05 + sin(ang_s) * (r_ring - 0.16),
                      47.0, 0.16, 0.16, STEEL)

    # Left-Side Elevated Rusty Maintenance Catwalk & Wall Ladder (`#14`!) + Bilge Pump!
    m.box(-14.0, 2.85, 0.15, 16.0, 0.85, 0.14, STEEL)
    for post_x in (-20.0, -16.0, -12.0, -8.0):
        m.rod((post_x, 2.50, -1.5), (post_x, 2.50, 1.10), 0.04, RUST_RED, 6)
    m.rod((-20.0, 2.50, 1.10), (-8.0, 2.50, 1.10), 0.035, GOLD, 6)
    m.cbox(-6.0, 2.85, 0.62, 1.85, 0.90, 0.85, ORANGE, 0.04)  # drainage pump
    m.rod((-6.0, 2.85, 0.62), (-6.0, 4.8, -0.95), 0.12, COAL, 8)
    m.disc(-21.5, 2.75, 1.0, 0.42, 0.10, RED, "y", 10)  # emergency floodgate handwheel cleanly on left wall!

    ob = p.done(); ro = rp.done(); ro.parent = ob
    avalon_paint(family(ob), tag="CircularTunnels", emissive_hexes=wk.kit.EMISSIVE + (CYAN_GLOW,))

    fw = build_ocean_sheet("Subway_FloodWater", coll, 46.5, 11.0, z_water=-0.82, nx=32, ny=12, amp=0.025, tag="SubwayFlood")
    fw.location = (0.0, 7.6, 0.0)
    return [ob, fw]


def build_trains_phantom_and_cave(coll):
    """Animated Industrial Work Train (`Y=+16.5`), 1904 Phantom Vault (`X=-13`) & Sculpted Arched City Cave."""
    made = []
    py = Piece("Subway_IndustrialYard", coll)
    my = py.m
    my.box(0.0, 16.5, -1.55, 48.0, 5.8, 0.30, COAL)
    _add_rail_bed(my, -23.5, 23.5, 16.5, -1.40)
    my.disc(15.0, 16.5, -1.30, 4.2, 0.14, STEEL, "z", 16)
    my.box(15.0, 16.5, -1.18, 8.2, 2.2, 0.12, TEAK)
    ob_y = py.done()
    avalon_paint(family(ob_y), tag="IndYard")
    made.append(ob_y)

    # Animated Maintenance Locomotive + Crane Flatcar (`frames 1..160`)
    tr = Builder()
    tr.cbox(0.0, 0.0, 0.55, 5.8, 2.45, 0.22, COAL, 0.03)
    tr.cbox(-1.6, 0.0, 1.55, 2.1, 2.25, 1.75, MARIGOLD, 0.05)
    tr.box(-1.6, 0.0, 1.85, 2.16, 1.95, 0.65, CLEAR_GLASS)
    tr.ball(-1.6, 0.0, 2.60, 0.18, AMBER, 8, 5)
    tr.cbox(1.1, 0.0, 1.35, 3.1, 1.85, 1.35, GOLD, 0.04)
    tr.ball(2.68, -0.55, 1.25, 0.16, LAMPGLOW, 7, 4)
    tr.ball(2.68,  0.55, 1.25, 0.16, LAMPGLOW, 7, 4)
    tr.cbox(-5.2, 0.0, 0.55, 4.2, 2.40, 0.22, TEAK, 0.02)
    tr.rod((-4.4, 0.0, 0.68), (-4.4, 0.0, 2.35), 0.18, ORANGE, 8)
    tr.rod((-4.4, 0.0, 2.25), (-2.6, 0.0, 3.10), 0.14, ORANGE, 8)
    train_ob = tr.build_mesh("Subway_Maint_WorkTrain", coll)
    train_ob.location = (-8.0, 16.5, -1.40)
    avalon_paint([train_ob], tag="MaintTrain")
    for fr, tx_f in ((1, -13.0), (80, -3.0), (160, -13.0)):
        train_ob.location = (tx_f, 16.5, -1.40)
        train_ob.keyframe_insert(data_path="location", frame=fr)
    made.append(train_ob)

    # 1904 Phantom Vault (`X=-13, Y=+25`)
    pp = Piece("Subway_1904_Phantom_Vault", coll)
    rpp = Piece("Subway_1904_Phantom_Vault_Roof", coll)
    m, mr = pp.m, rpp.m
    px, py_v, pl, pw, ph = -13.0, 25.0, 15.0, 8.6, 4.4
    hl, hw = pl * 0.5, pw * 0.5
    m.box(px, py_v, -1.50, pl + 0.4, pw + 0.4, 0.30, SEAL)
    add_wainscot_and_tile_floor(m, px, py_v, -1.35, pl, pw, c1=PALE, c2=SLATE, wainscot=NAVY, rail=GOLD)
    wall_pierced(m, (px - hl, py_v - hw), (px + hl, py_v - hw), -1.35, ph, 0.32, BRICK,
                 [{"kind": "door", "s": -3.2, "w": 2.4, "z0": 0.0, "z1": 3.0, "hinge_open": 75.0, "door_col": GOLD}],
                 trim_col=GOLD, glass_col=CLEAR_GLASS)
    wall_pierced(m, (px + hl, py_v + hw), (px - hl, py_v + hw), -1.35, ph, 0.32, BRICK, [], trim_col=GOLD)
    wall_pierced(m, (px - hl, py_v + hw), (px - hl, py_v - hw), -1.35, ph, 0.32, BRICK, [], trim_col=GOLD)
    wall_pierced(m, (px + hl, py_v - hw), (px + hl, py_v + hw), -1.35, ph, 0.32, BRICK, [], trim_col=GOLD)
    add_avalon_corner_quoins(m, px, py_v, pl, pw, -1.35, 2.9, CREAM, TEAK)
    add_avalon_dentil_cornice(mr, px, py_v, pl, pw, -1.35 + ph, CREAM, INK)
    add_packed_bookcase(m, px + 5.2, py_v + hw - 0.55, -1.32, w=2.2, h=2.3, rot_z=0.0)
    add_chandelier(mr, px, py_v, -1.35 + ph - 0.1, drop=0.95, r=1.0)
    build_signboard_3d(pp, "1904 PHANTOM LINE - SEALED", px - 3.2, py_v - hw - 0.16, 2.3, 5.2, h=0.52,
                       bg=NAVY, trim=GOLD, ink=CYAN_GLOW, facing="-y")
    mr.box(px, py_v, -1.35 + ph + 0.15, pl + 0.4, pw + 0.4, 0.24, SLATE)
    ob_p = pp.done(); ro_p = rpp.done(); ro_p.parent = ob_p
    avalon_paint(family(ob_p), tag="PhantomVault", emissive_hexes=wk.kit.EMISSIVE + (CYAN_GLOW, VIOLET_GLOW))
    made.append(ob_p)

    car_1904 = _add_sprague_car(coll, "Subway_1904_Ceremonial_Car", (px - 1.6, py_v + 0.4, -1.35), 0.0,
                                NAVY, GOLD, GOLD, lit=True, cutaway=True, tilt=0.0)
    made.append(car_1904)

    # Arched Horseshoe Sculpted Deepstone City Cave System (`X=+1..+24, Y=+20.5..+31.5`)
    pc = Piece("Subway_CityCave_Connector", coll)
    rc = Piece("Subway_CityCave_Connector_Roof", coll)
    mc, mcr = pc.m, rc.m
    mc.box(12.5, 26.0, -1.75, 23.0, 11.5, 0.30, SEAL)
    wall_pierced(mc, (1.5, 20.4), (23.5, 20.4), -1.60, 4.8, 0.36, STONE,
                 [{"kind": "door", "s": -5.0, "w": 2.4, "z0": 0.0, "z1": 3.2, "hinge_open": 75.0, "door_col": MARIGOLD}],
                 trim_col=COAL)
    build_signboard_3d(pc, "DEEPSTONE CAVE JUNCTION ->", 7.5, 20.2, 2.55, 6.4, h=0.52,
                       bg=NAVY, trim=GOLD, ink=CYAN_GLOW, facing="-y")
    for rx_c in range(3, 22, 3):
        for seg in range(9):
            ang = seg * (pi / 8.0)
            rr = 5.4
            tgt = mc if seg in (0, 1, 7, 8) else mcr
            tgt.box(rx_c, 26.5 + cos(ang) * rr, -1.2 + sin(ang) * rr, 2.9, 1.3, 0.78,
                    SLATE if (rx_c + seg) % 2 == 0 else COAL, tilt_x=ang - pi * 0.5)
    for kx, ky in ((5.0, 29.0), (13.0, 29.5), (19.5, 28.0)):
        for ki in range(4):
            mc.cone(kx + cos(ki * 1.4) * 0.24, ky + sin(ki * 1.4) * 0.24, -1.60, 0.20, 0.04, 0.9, CYAN_GLOW, n=6)
    mc.box(11.0, 25.0, -1.15, 16.0, 1.8, 0.16, TEAK)
    for lx_c in (4.5, 10.5, 16.5):
        mc.rod((lx_c, 23.8, -1.60), (lx_c, 23.8, -0.35), 0.04, ORANGE, 6)
        mc.ball(lx_c, 23.8, -0.25, 0.14, FIRE_GLOW, 6, 4)
    ob_c = pc.done(); ro_c = rc.done(); ro_c.parent = ob_c
    avalon_paint(family(ob_c), tag="CaveConn", emissive_hexes=wk.kit.EMISSIVE + (CYAN_GLOW,))
    made.append(ob_c)

    cw = build_ocean_sheet("Subway_CaveRiverWater", coll, 22.0, 4.4, z_water=-1.50, nx=24, ny=10, amp=0.032, tag="CaveRiver")
    cw.location = (12.5, 26.8, 0.0)
    made.append(cw)

    place_cast_crowd_figures(coll, [
        ( 9.5, -14.8, 0.02,  0.4, False),
        (11.8, -15.6, 0.02, -1.1, False),
        (17.8, -14.8, 0.02,  pi,  False),
        (-8.0,   2.85, 0.22, 0.0, False),
        ( 1.2,  16.5, -1.35, pi * 0.5, False),
        (-8.2,  23.4, -1.32, 0.0, False),
        (11.0,  25.0, -1.06, -pi * 0.5, False),
    ], tag="Forgotten_Crowd_Figures")
    return made


def main():
    coll = fresh("ForgottenUnderground_Network")
    c_st = bpy.data.collections.new("Subway_Station_Settlement_Tunnels")
    c_my = bpy.data.collections.new("Subway_Trains_Phantom_Cave")
    for c in (c_st, c_my):
        bpy.context.scene.collection.children.link(c)

    build_buried_station_and_settlement(c_st)
    build_circular_flooded_tunnels(c_st)
    build_trains_phantom_and_cave(c_my)

    clean_export_glb(HERE / "ForgottenUnderground_Network.glb")
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "ForgottenUnderground_Network.blend"), compress=True)
    print(f"Exported {HERE / 'ForgottenUnderground_Network.blend'} and .glb")

    if "--no-renders" not in sys.argv:
        from avalon1928_kit import stage, shoot
        stage(sun=(45, 10, 145), strength=3.0, sky="9ab6cc", sky_strength=0.78)
        shoot("underground_net_overview.png", (0.0, -45.0, 32.0), (0.0, 4.0, 0.5), 28, (1600, 860))
        shoot("underground_net_station_eyelevel.png", (-17.5, -14.8, 2.3), (15.0, -13.5, 0.8), 26, (1600, 860))
        shoot("underground_net_flooded_tunnel.png", (-22.8, 5.2, 1.4), (10.0, 5.2, -0.2), 26, (1600, 860))
        for ob in bpy.data.objects:
            if ob.name.endswith("_Roof"):
                ob.hide_render = True
        shoot("underground_net_settlement_cave.png", (27.0, -28.0, 16.0), (7.0, 4.0, 0.0), 26, (1600, 860))


if __name__ == "__main__":
    main()
