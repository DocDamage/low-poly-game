"""Avalon-style The Forgotten Underground: Buried Stations, Flooded Flanged Tunnels, Secret Settlements,
Maintenance Work Trains, 1904 Phantom Mysteries & Secret City Cave Connectors (Blender 5.3).

Built directly to WorldBuilder's Avalon / Story art standard & reference specs:
  - Vaulted Heritage Grand Central Station (`BURIED HERITAGE STATION`, fluted columns w/ exposed rebar,
    brass ticket turnstiles, mosaic wall frieze, moss/vines & derailed 1928 Sprague Passenger Car)
  - Iconic Circular Bolted-Flange Flooded Subway Tunnels (`Tunnel_Ring_North/East` w/ removable `*_Roof`
    cutaway arches, `Subway_FloodWater` translucent `WATER_SURFACE`, submerged sleepers & 3rd rail, catwalk
    ladder & drainage bilge pump)
  - Secret Underground Settlement (`LANTERN MARKET`, timber boardwalks, campfire & barrel braziers, tents,
    converted blue passenger car homes w/ warm glowing windows, slatted market counter & hydro greens racks)
  - Industrial Maintenance Depot & Animated Work Train (`Maint_Work_Train`, frames 1..160) + Turntable
  - Historical Mystery Vault (`1904 PHANTOM LINE — SEALED`, Golden Ceremonial Car & spectral beacon)
  - Deepstone Cave Junction -> City Cave System (`CityCave_Connector` w/ stalactites, glowing crystals,
    wooden catwalk & subterranean flowing river `Subway_CaveRiverWater`)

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
    TEAK, TEAL, TIRE, TRIM, Builder, Piece, add_bunting_strand, add_pine_tree,
    add_slatted_counter, add_wainscot_and_tile_floor, avalon_paint,
    build_awning_strip, build_cornice, build_ocean_sheet, build_signboard_3d,
    clean_export_glb, family, fresh, furn_barrel, furn_bed, furn_desk_and_chair,
    furn_staircase, wall_pierced,
)
from avalon_interior_kit import (
    add_bordered_rug, add_chandelier, add_packed_bookcase, add_pendant_saucer_lamp,
    add_plank_floor, add_potted_plant, add_sofa_with_pillows, place_cast_crowd_figures,
)

HERE = wk.kit.HERE = HERE_DIR
CYAN_GLOW = "4ef0ff"
VIOLET_GLOW = "b56eff"


def _add_rail_bed(m: Builder, x0, x1, y_c, z_top, length_dir="x"):
    """Standard gauge dual steel rails + weathered wooden sleepers."""
    if length_dir == "x":
        L = abs(x1 - x0)
        n_ties = max(4, int(L / 0.85))
        for k in range(n_ties):
            tx = min(x0, x1) + (k + 0.5) * (L / n_ties)
            m.box(tx, y_c, z_top - 0.08, 0.24, 2.1, 0.14, TEAK)
        xm = (x0 + x1) * 0.5
        for dy in (-0.72, 0.72):
            m.box(xm, y_c + dy, z_top + 0.04, L, 0.09, 0.12, STEEL)
        m.box(xm, y_c - 1.05, z_top + 0.06, L, 0.08, 0.14, RUST_RED)  # 3rd power rail
    else:
        L = abs(x1 - x0)
        n_ties = max(4, int(L / 0.85))
        for k in range(n_ties):
            ty = min(x0, x1) + (k + 0.5) * (L / n_ties)
            m.box(y_c, ty, z_top - 0.08, 2.1, 0.24, 0.14, TEAK)
        ym = (x0 + x1) * 0.5
        for dx in (-0.72, 0.72):
            m.box(y_c + dx, ym, z_top + 0.04, 0.09, L, 0.12, STEEL)


def _add_subway_car(coll, name, pos, rot_z, body_col, stripe_col, roof_col=SLATE,
                    lit_windows=False, cutaway_roof=False, derelict_tilt=0.0):
    """Detailed hollow walkable subway passenger/converted dwelling car w/ seats, grab poles & lamps."""
    p = Piece(name, coll)
    rp = Piece(f"{name}_Roof", coll) if cutaway_roof else None
    m = p.m
    mr = rp.m if rp else m
    cr, sr = cos(rot_z), sin(rot_z)
    L, Wd, H = 9.2, 2.75, 2.65
    hl, hw = L * 0.5, Wd * 0.5

    # Underframe bogies & wheels
    m.cbox(0.0, 0.0, 0.52, L, Wd, 0.18, COAL, 0.03)
    for bx in (-2.9, 2.9):
        m.box(bx, 0.0, 0.28, 1.85, 2.1, 0.22, INK)
        for wx in (-0.62, 0.62):
            for wy in (-0.72, 0.72):
                m.disc(bx + wx, wy, 0.26, 0.26, 0.10, STEEL, "y", 10)
    # Hollow cabin walls w/ double sliding center door & picture windows + glowing interior bulbs
    wall_pierced(m, (-hl, -hw), (hl, -hw), 0.60, H, 0.14, body_col,
                 [{"kind": "door", "s": 0.0, "w": 1.45, "z0": 0.0, "z1": 2.05, "hinge_open": 0.0, "door_col": STEEL},
                  {"kind": "window", "s": -2.4, "w": 1.65, "z0": 0.85, "z1": 1.95},
                  {"kind": "window", "s":  2.4, "w": 1.65, "z0": 0.85, "z1": 1.95}],
                 trim_col=stripe_col, mul_col=INK, glass_col=CLEAR_GLASS)
    wall_pierced(m, (hl, hw), (-hl, hw), 0.60, H, 0.14, body_col,
                 [{"kind": "window", "s": -2.4, "w": 1.65, "z0": 0.85, "z1": 1.95},
                  {"kind": "window", "s":  0.0, "w": 1.65, "z0": 0.85, "z1": 1.95},
                  {"kind": "window", "s":  2.4, "w": 1.65, "z0": 0.85, "z1": 1.95}],
                 trim_col=stripe_col, mul_col=INK, glass_col=CLEAR_GLASS)
    wall_pierced(m, (-hl, hw), (-hl, -hw), 0.60, H, 0.14, body_col,
                 [{"kind": "window", "s": 0.0, "w": 1.1, "z0": 0.95, "z1": 1.95}], trim_col=stripe_col, glass_col=CLEAR_GLASS)
    wall_pierced(m, (hl, -hw), (hl, hw), 0.60, H, 0.14, body_col,
                 [{"kind": "door", "s": 0.0, "w": 0.95, "z0": 0.0, "z1": 2.05, "hinge_open": 75.0, "door_col": TEAK}],
                 trim_col=stripe_col, glass_col=CLEAR_GLASS)
    # Interior slatted wood/wicker longitudinal benches + brass grab stanchions!
    for sy_b in (-hw + 0.38, hw - 0.38):
        m.box(-2.4, sy_b, 0.92, 3.2, 0.52, 0.14, TEAK)
        m.box( 2.4, sy_b, 0.92, 3.2, 0.52, 0.14, TEAK)
    for gx in (-2.0, 0.0, 2.0):
        m.rod((gx, -0.45, 0.62), (gx, -0.45, 3.1), 0.025, GOLD, 6)
        m.rod((gx,  0.45, 0.62), (gx,  0.45, 3.1), 0.025, GOLD, 6)
    if lit_windows:
        for lx_b in (-2.4, 0.0, 2.4):
            mr.ball(lx_b, 0.0, 3.05, 0.18, LAMPGLOW, 8, 5)
    # Cambered Subway Roof (`*_Roof`) + Illuminated Front Headlight & Destination Roll-Sign
    mr.cbox(0.0, 0.0, 3.35, L + 0.18, Wd + 0.18, 0.32, roof_col, 0.08)
    mr.ball(-hl - 0.05, 0.0, 3.15, 0.18, LAMPGLOW if lit_windows else CREAM, 8, 5)
    mr.cbox(hl + 0.02, 0.0, 3.15, 0.14, 0.95, 0.24, COAL, 0.02)

    ob = p.done()
    if rp:
        ro = rp.done(); ro.parent = ob
    avalon_paint(family(ob), tag=name, emissive_hexes=wk.kit.EMISSIVE + (CYAN_GLOW,))
    ob.location = pos
    ob.rotation_euler = (derelict_tilt * 0.45, derelict_tilt, rot_z)
    return ob


def build_buried_station(coll):
    """Heritage Grand Central Station (`#12`/`#13`): Fluted Rebar Pillars, Turnstiles, Skylight Ruins & Sprague Car."""
    p = Piece("Subway_Heritage_Station", coll)
    rp = Piece("Subway_Heritage_Station_Roof", coll)
    m, mr = p.m, rp.m

    # Sunken Track Bed (`Z=-1.25`, `Y=-12.5..-3.5`) flanked by North & South Stone/Tile Platforms (`Z=0.0`)
    m.box(0.0, -8.0, -1.40, 48.0, 9.2, 0.30, COAL)
    _add_rail_bed(m, -23.5, 23.5, -10.0, -1.25, "x")
    _add_rail_bed(m, -23.5, 23.5, -6.0,  -1.25, "x")
    # South Platform (`Y=-18.5..-12.6, Z=0.0`) & North Platform (`Y=-3.4..+1.5, Z=0.0`) w/ Yellow Tactile Edges
    for py, pd in ((-15.6, 5.8), (-1.0, 4.8)):
        m.box(0.0, py, -0.62, 48.0, pd, 1.24, STONE)
        nx, ny = 20, 3
        tw, td = 46.0 / nx, (pd - 0.6) / ny
        for i in range(nx):
            for j in range(ny):
                col_f = PALE if (i + j) % 2 == 0 else SLATE
                m.box(-23.0 + (i + 0.5) * tw, py - (pd - 0.6) * 0.5 + (j + 0.5) * td, 0.015, tw - 0.02, td - 0.02, 0.03, col_f)
    m.box(0.0, -12.75, 0.025, 48.0, 0.28, 0.03, MARIGOLD)
    m.box(0.0,  -3.35, 0.025, 48.0, 0.28, 0.03, MARIGOLD)

    # Fluted Concrete Station Pillars w/ Exposed Cracked Rebar Steel Bars (`#13`!) & Vintage Globe Lamps
    for px_col in (-19.0, -12.0, -5.0, 2.0, 9.0, 16.0):
        for py_col in (-13.6, -2.4):
            m.cbox(px_col, py_col, 2.8, 0.85, 0.85, 5.6, STONE, 0.05)
            m.box(px_col, py_col, 5.3, 1.35, 1.35, 0.45, SLATE)
            if px_col in (-12.0, 2.0):
                for rb_z in (2.2, 3.0):
                    m.rod((px_col - 0.52, py_col, rb_z), (px_col + 0.52, py_col + 0.12, rb_z + 0.18), 0.024, RUST_RED, 5)
            m.ball(px_col, py_col + (0.65 if py_col < -8 else -0.65), 4.2, 0.22, LAMPGLOW, 7, 5)

    # Row of 6 Vintage Brass & Enamel Ticket Turnstile Gates (`#13`!) on South Platform Concourse (`Y=-16.5`)
    for tk in range(6):
        tx_g = -15.0 + tk * 1.45
        m.cbox(tx_g, -16.8, 0.52, 0.26, 1.25, 1.02, BEACH, 0.03)
        m.box(tx_g, -16.2, 0.88, 0.30, 0.22, 0.26, NAVY)
        m.rod((tx_g + 0.14, -16.8, 0.72), (tx_g + 0.65, -16.5, 0.52), 0.035, GOLD, 6)
        m.rod((tx_g + 0.14, -16.8, 0.72), (tx_g + 0.65, -17.1, 0.92), 0.035, GOLD, 6)
    # Station Mosaic Wall & Abandoned Newsstand Kiosk + Metropolitan Line Stairs toward The Lost Mall (`X=-21`)
    m.box(0.0, -18.4, 2.4, 48.0, 0.35, 4.8, BRICK)
    m.box(0.0, -18.18, 0.75, 46.0, 0.08, 1.4, NAVY)
    build_signboard_3d(p, "GRAND CENTRAL - METROPOLITAN & HERITAGE LINES", -5.0, -18.0, 3.85, 12.0, h=0.72,
                       bg=NAVY, trim=GOLD, ink=CREAM, facing="+y")
    add_slatted_counter(m, -2.5, -15.5, 0.02, length=3.2, col_body=IRONGREEN, col_slat=TEAK, col_top=CREAM, rot_z=pi)
    build_signboard_3d(p, "TO THE LOST MALL ->", -20.5, -13.5, 2.8, 4.6, h=0.52, bg=TEAL, trim=GOLD, ink=CREAM, facing="+y")
    furn_staircase(m, (-21.0, -15.0), (-21.0, -18.2), 0.02, 3.8, width=2.2, col_step=STONE, col_rail=INK)

    # Moss, Ferns & Cracked Rubble Slabs spilling onto Sunken Track (`#12`/`#13`)
    for mx, my, sc in ((-15.5, -9.8, 0.55), (-13.0, -10.4, 0.45), (5.0, -7.2, 0.50), (13.0, -9.2, 0.60)):
        add_pine_tree(m, mx, my, -1.25, scale=sc, trunk_col=TEAK, needle_col=MOSS)
    for rx, ry, rz in ((-14.0, -10.2, -1.1), (-11.0, -8.5, -1.05), (4.5, -6.2, -1.1)):
        m.box(rx, ry, rz, 1.4, 1.1, 0.22, STONE, tilt_x=0.18, tilt_y=-0.14)

    # Vaulted Arched Station Canopy w/ Broken Skylights (`Subway_Heritage_Station_Roof`, hidden during cutaway)
    for rx_a in (-18.0, -10.0, -2.0, 6.0, 14.0, 22.0):
        mr.box(rx_a, -8.0, 5.75, 0.55, 20.0, 0.55, STEEL)
    mr.box(-12.0, -8.0, 6.05, 22.0, 20.5, 0.20, SLATE)
    mr.box( 12.0, -8.0, 6.05, 22.0, 20.5, 0.20, SLATE)
    mr.box(0.0, -8.0, 6.05, 4.5, 20.5, 0.06, CLEAR_GLASS)

    ob = p.done(); ro = rp.done(); ro.parent = ob
    avalon_paint(family(ob), tag="HeritageStation")

    # Derailed Vintage 1928 Sprague Subway Car tilted in overgrowth (`X=-11.5, Y=-9.6`, `#12`!)
    car_1928 = _add_subway_car(coll, "Subway_Sprague_1928_Car", (-11.5, -9.6, -1.25), 0.14,
                               BRICK, GOLD, roof_col=SLATE, lit_windows=False, cutaway_roof=True, derelict_tilt=0.12)
    return [ob, car_1928]


def build_flooded_cast_iron_tunnels(coll):
    """Iconic Bolted Cast-Iron Circular Tunnel Rings (`#11`/`#14`), Floodwater `WATER_SURFACE` & Catwalk."""
    p = Piece("Subway_Flooded_Tunnels", coll)
    rp = Piece("Subway_Flooded_Tunnels_Roof", coll)
    m, mr = p.m, rp.m

    # Trench floor (`Z=-1.45, Y=+1.5..+12.5`) + Submerged Dual Tracks + Floating Crates & Barrels
    m.box(0.0, 7.0, -1.60, 48.0, 11.2, 0.30, COAL)
    _add_rail_bed(m, -23.5, 23.5, 4.6, -1.45, "x")
    _add_rail_bed(m, -23.5, 23.5, 9.4, -1.45, "x")

    # Continuous Cast-Iron Tunnel Side Walls + Protruding Bolted Flange Ribs (`#11`/`#14`)!
    for ty_wall in (2.25, 6.95, 11.75):
        m.box(0.0, ty_wall, -0.20, 48.0, 0.36, 2.50, COAL)
    for ty_tube in (4.6, 9.4):
        for rx_r in range(-22, 23, 2):
            # Lower U-channel flange ribs flush against continuous tunnel walls
            for dy_s, tilt_s in ((-2.02, -0.14), (2.02, 0.14)):
                m.box(rx_r, ty_tube + dy_s, -0.05, 0.24, 0.36, 2.35,
                      RUST_RED if (rx_r % 4 == 0) else SLATE, tilt_x=tilt_s)
            # Upper curved crown ribs (`*_Roof`, hidden in cutaway views)
            for seg in range(2, 8):
                am = (seg + 0.5) * (pi / 10.0)
                mr.box(rx_r, ty_tube + cos(am) * 2.35, 0.25 + sin(am) * 2.35, 0.34, 0.62, 0.26,
                       RUST_RED if (rx_r + seg) % 3 == 0 else SLATE, tilt_x=am - pi * 0.5)
            mr.box(rx_r, ty_tube, 2.68, 2.02, 4.75, 0.16, SLATE)
            if rx_r % 6 == 0:
                mr.cone(rx_r, ty_tube, 2.15, 0.04, 0.14, 0.55, BEACH, n=5)
                mr.ball(rx_r, ty_tube, 2.42, 0.14, FIRE_GLOW if (rx_r % 12 == 0) else CYAN_GLOW, 6, 4)

    # Elevated Steel Maintenance Catwalk Ladder (`#14` left foreground) + Bilge Drainage Pump + Floodgate Wheel!
    m.box(-14.0, 2.25, 0.25, 16.0, 1.05, 0.14, STEEL)
    for post_x in (-20.0, -16.0, -12.0, -8.0):
        m.rod((post_x, 1.85, -1.4), (post_x, 1.85, 1.25), 0.04, RUST_RED, 6)
    m.rod((-20.0, 1.85, 1.25), (-8.0, 1.85, 1.25), 0.035, GOLD, 6)
    # Bilge Drainage Pump Skid & Suction Hose into Flooded Tube (`X=-6.0, Y=2.25`)
    m.cbox(-6.0, 2.25, 0.72, 1.85, 0.95, 0.85, ORANGE, 0.04)
    m.rod((-6.0, 2.25, 0.72), (-6.0, 4.4, -0.95), 0.12, COAL, 8)
    m.disc(-21.5, 4.6, 1.0, 0.52, 0.10, RED, "x", 10)  # emergency floodgate handwheel
    m.cbox(-14.0, 1.75, 1.75, 6.2, 0.14, 0.56, COAL, 0.02)
    p.t.text("SECTOR 4 FLOODED BORE", -14.0, 1.66, 1.75, 0.32, AMBER, "-y", fit=5.6)
    p.t.text("SECTOR 4 FLOODED BORE", -14.0, 1.84, 1.75, 0.32, AMBER, "+y", fit=5.6)

    ob = p.done(); ro = rp.done(); ro.parent = ob
    avalon_paint(family(ob), tag="FloodedTunnels", emissive_hexes=wk.kit.EMISSIVE + (CYAN_GLOW,))

    # Murky Flooded Subway Water (`WATER_SURFACE`) submerging tracks, sleepers & floating pallets!
    fw = build_ocean_sheet("Subway_FloodWater", coll, 46.5, 10.6, z_water=-0.78, nx=32, ny=12, amp=0.025, tag="SubwayFlood")
    fw.location = (0.0, 7.0, 0.0)
    return [ob, fw]


def build_settlement_and_work_train(coll):
    """Lantern Market Underground Settlement (`#10`/`#15`) + Animated Maintenance Work Train (`X=-20..+16, Y=+16.5`)."""
    p = Piece("Subway_Settlement_And_Yard", coll)
    m = p.m

    # 1. SECRET UNDERGROUND SETTLEMENT (`LANTERN MARKET & THE LAST PLATFORM`, `X=+6..+24, Y=-18..-12 & +12..+18`)
    # Boardwalk Timber Plaza + Campfire Brazier + 2 Explorer Tents (`#10`!) + Slatted Trader Bar + Hydro Racks
    sx, sy = 14.5, -15.4
    add_plank_floor(m, sx, sy, 0.03, 14.5, 4.8, c1=TEAK, c2=CLAY)
    # Glowing Barrel Brazier & Campfire Stones
    m.disc(sx - 3.5, sy, 0.08, 0.65, 0.10, STONE, "z", 8)
    for log_a in (0.2, 1.4, 2.5):
        m.rod((sx - 3.5 - cos(log_a) * 0.4, sy - sin(log_a) * 0.4, 0.18),
              (sx - 3.5 + cos(log_a) * 0.4, sy + sin(log_a) * 0.4, 0.34), 0.06, TEAK, 6)
    m.cone(sx - 3.5, sy, 0.25, 0.34, 0.04, 0.68, FIRE_GLOW, n=7)
    # Explorer A-Frame Tents (`#10` bottom right!)
    for tx_t, ty_t, tcol in ((sx - 5.8, sy - 0.6, OLIVE), (sx - 0.6, sy - 0.6, ORANGE)):
        m.cbox(tx_t, ty_t, 0.72, 2.1, 1.8, 1.35, tcol, 0.05)
        m.ball(tx_t, ty_t, 0.75, 0.22, LAMPGLOW, 6, 4)
    # LANTERN MARKET Slatted Trader Counter + Hydroponic UV Greens Racks + Community Radio Desk
    add_slatted_counter(m, sx + 3.2, sy - 0.4, 0.05, length=3.8, col_body=NAVY, col_slat=TEAK, col_top=CREAM, rot_z=0.0)
    build_awning_strip(m, sx + 3.2, sy + 0.1, 2.45, 4.0, 0.0, out=0.85, drop=0.25, c1=RUST_RED, c2=GOLD, rot_z=pi)
    p.t.text("LANTERN MARKET BAZAAR", sx + 3.2, sy - 0.9, 2.85, 0.28, GOLD, "-y", fit=4.4)
    # Hydroponic UV Tray Racks (`CYAN_GLOW` + `LEAF`)
    for tier_z in (0.45, 1.15, 1.85):
        m.box(sx + 6.4, sy + 0.4, tier_z, 1.8, 0.85, 0.08, STEEL)
        m.box(sx + 6.4, sy + 0.4, tier_z + 0.08, 1.5, 0.65, 0.08, LEAF)
        m.box(sx + 6.4, sy + 0.4, tier_z + 0.36, 1.5, 0.12, 0.04, CYAN_GLOW)
    add_bunting_strand(m, (sx - 6.5, sy - 1.8, 2.65), (sx + 6.5, sy - 1.8, 2.65), sag=0.35, colors=(LAMPGLOW, ORANGE, GOLD, TEAL))

    # Converted Glowing Apartment Passenger Car at East Track (`X=10.5, Y=-6.0`, walkable lit community hub!)
    car_home = _add_subway_car(coll, "Settlement_Home_SubwayCar", (10.5, -6.0, -1.25), 0.0,
                               TEAL, GOLD, roof_col=STEEL, lit_windows=True, cutaway_roof=True, derelict_tilt=0.0)

    # 2. INDUSTRIAL MAINTENANCE RAIL YARD (`Y=+13.5..+19.5`, `Z=-1.25` Dry Track Bed + Platform Workshop!)
    m.box(0.0, 16.5, -1.40, 48.0, 6.2, 0.30, COAL)
    _add_rail_bed(m, -23.5, 23.5, 16.5, -1.25, "x")
    # Railway Overhead Gantry Crane & Turntable Ring (`X=+15.0, Y=+16.5`)
    m.disc(15.0, 16.5, -1.16, 4.4, 0.14, STEEL, "z", 18)
    m.box(15.0, 16.5, -1.04, 8.6, 2.4, 0.12, TEAK)
    for gx_p in (-10.0, -2.0):
        m.rod((gx_p, 19.3, -1.25), (gx_p, 19.3, 2.8), 0.12, STEEL, 6)
    build_signboard_3d(p, "INDUSTRIAL LINE - MAINT DEPOT", -6.0, 19.3, 2.8, 8.5, h=0.58,
                       bg=COAL, trim=MARIGOLD, ink=MARIGOLD, facing="-y")

    ob = p.done()
    avalon_paint(family(ob), tag="SettlementAndYard", emissive_hexes=wk.kit.EMISSIVE + (CYAN_GLOW,))

    # 3. ANIMATED MAINTENANCE WORK TRAIN (Diesel Locomotive + Hydraulic Crane Flatcar, sliding `X=-14..-2`)
    tr = Builder()
    # Locomotive (`x=0`, `l=5.8m`)
    tr.cbox(0.0, 0.0, 0.55, 5.8, 2.45, 0.22, COAL, 0.03)
    tr.cbox(-1.6, 0.0, 1.55, 2.1, 2.25, 1.75, MARIGOLD, 0.05)  # cab
    tr.box(-1.6, 0.0, 1.85, 2.16, 1.95, 0.65, CLEAR_GLASS)
    tr.ball(-1.6, 0.0, 2.60, 0.18, AMBER, 8, 5)               # rotary beacon
    tr.cbox(1.1, 0.0, 1.35, 3.1, 1.85, 1.35, GOLD, 0.04)      # diesel engine hood
    tr.ball(2.68, -0.55, 1.25, 0.16, LAMPGLOW, 7, 4)          # twin headlights
    tr.ball(2.68,  0.55, 1.25, 0.16, LAMPGLOW, 7, 4)
    # Coupled Flatcar Crane (`x=-5.2`, `l=4.2m`)
    tr.box(-2.9, 0.0, 0.55, 0.6, 0.25, 0.16, STEEL)
    tr.cbox(-5.2, 0.0, 0.55, 4.2, 2.40, 0.22, TEAK, 0.02)
    tr.cbox(-5.8, -0.6, 1.05, 1.1, 0.75, 0.68, RED, 0.03)     # tool chest
    tr.rod((-4.4, 0.0, 0.68), (-4.4, 0.0, 2.35), 0.18, ORANGE, 8)
    tr.rod((-4.4, 0.0, 2.25), (-2.6, 0.0, 3.10), 0.14, ORANGE, 8)  # jib arm!
    for wx in (-2.0, -0.4, 1.2, 2.2, -6.5, -3.9):
        for wy in (-0.82, 0.82):
            tr.disc(wx, wy, 0.30, 0.28, 0.10, STEEL, "y", 10)
    train_ob = tr.build_mesh("Subway_Maint_WorkTrain", coll)
    train_ob.location = (-8.0, 16.5, -1.25)
    avalon_paint([train_ob], tag="MaintTrain")
    for fr, tx_f in ((1, -13.0), (80, -3.0), (160, -13.0)):
        train_ob.location = (tx_f, 16.5, -1.25)
        train_ob.keyframe_insert(data_path="location", frame=fr)

    return [ob, car_home, train_ob]


def build_phantom_and_cave_junction(coll):
    """Historical Mystery 1904 Phantom Terminal (`X=-14, Y=+24`) & Deepstone City Cave System (`X=+12, Y=+25`)."""
    made = []

    # 1. SEALED 1904 CEREMONIAL PHANTOM LINE CHAMBER (`X=-14, Y=+25, Z=-1.2`)
    pp = Piece("Subway_1904_Phantom_Vault", coll)
    rpp = Piece("Subway_1904_Phantom_Vault_Roof", coll)
    m, mr = pp.m, rpp.m
    px, py, pl, pw, ph = -13.0, 25.0, 15.0, 8.6, 4.4
    hl, hw = pl * 0.5, pw * 0.5
    m.box(px, py, -1.35, pl + 0.4, pw + 0.4, 0.30, SEAL)
    add_wainscot_and_tile_floor(m, px, py, -1.20, pl, pw, c1=PALE, c2=SLATE, wainscot=NAVY, rail=GOLD)
    wall_pierced(m, (px - hl, py - hw), (px + hl, py - hw), -1.20, ph, 0.32, BRICK,
                 [{"kind": "door", "s": -3.2, "w": 2.4, "z0": 0.0, "z1": 3.0, "hinge_open": 75.0, "door_col": GOLD}],
                 trim_col=GOLD, mul_col=INK, glass_col=CLEAR_GLASS)
    wall_pierced(m, (px + hl, py + hw), (px - hl, py + hw), -1.20, ph, 0.32, BRICK, [], trim_col=GOLD)
    wall_pierced(m, (px - hl, py + hw), (px - hl, py - hw), -1.20, ph, 0.32, BRICK, [], trim_col=GOLD)
    wall_pierced(m, (px + hl, py - hw), (px + hl, py + hw), -1.20, ph, 0.32, BRICK, [], trim_col=GOLD)
    # Historical Blueprint Archive Table, Brass Survey Astrolabe & Glowing Phantom Orbit Ring!
    add_packed_bookcase(m, px + 5.2, py + hw - 0.55, -1.18, w=2.2, h=2.3, rot_z=0.0)
    furn_desk_and_chair(m, px + 5.0, py - 1.5, -1.18, col_desk=TEAK, has_monitor=False, rot_z=pi)
    m.ball(px + 5.0, py - 1.5, -0.15, 0.20, VIOLET_GLOW, 8, 6)
    add_chandelier(mr, px, py, -1.20 + ph - 0.1, drop=0.95, r=1.0)
    build_signboard_3d(pp, "1904 PHANTOM LINE - SEALED", px - 3.2, py - hw - 0.16, 2.4, 5.2, h=0.52,
                       bg=NAVY, trim=GOLD, ink=CYAN_GLOW, facing="-y")
    mr.box(px, py, -1.20 + ph + 0.15, pl + 0.4, pw + 0.4, 0.24, SLATE)
    ob_p = pp.done(); ro_p = rpp.done(); ro_p.parent = ob_p
    avalon_paint(family(ob_p), tag="PhantomVault", emissive_hexes=wk.kit.EMISSIVE + (CYAN_GLOW, VIOLET_GLOW))
    made.append(ob_p)

    # Golden Ceremonial 1904 Railcar resting inside Phantom Vault!
    car_1904 = _add_subway_car(coll, "Subway_1904_Ceremonial_Car", (px - 1.6, py + 0.4, -1.20), 0.0,
                               NAVY, GOLD, roof_col=GOLD, lit_windows=True, cutaway_roof=True, derelict_tilt=0.0)
    made.append(car_1904)

    # 2. DEEPSTONE JUNCTION -> SECRET CITY CAVE SYSTEM (`X=+1.0..+24.0, Y=+20.5..+31.5, Z=-1.6`)
    pc = Piece("Subway_CityCave_Connector", coll)
    rc = Piece("Subway_CityCave_Connector_Roof", coll)
    mc, mcr = pc.m, rc.m
    mc.box(12.5, 26.0, -1.75, 23.0, 11.5, 0.30, SEAL)
    mcr.cbox(12.5, 27.5, 4.85, 22.0, 8.6, 0.65, COAL, 0.20)
    # Reinforced Concrete Cave Bulkhead Wall (`Y=20.4, X=1.5..23.5`) w/ Pierced Flood Doorway into City Cave!
    wall_pierced(mc, (1.5, 20.4), (23.5, 20.4), -1.60, 4.8, 0.36, STONE,
                 [{"kind": "door", "s": -5.0, "w": 2.4, "z0": 0.0, "z1": 3.2, "hinge_open": 75.0, "door_col": MARIGOLD}],
                 trim_col=COAL)
    build_signboard_3d(pc, "DEEPSTONE CAVE JUNCTION ->", 7.5, 20.2, 2.55, 6.4, h=0.52,
                       bg=NAVY, trim=GOLD, ink=CYAN_GLOW, facing="-y")
    for rx, ry, rad, h_c, cr in (
        ( 2.0, 30.8, 3.4, 6.2, SLATE), ( 9.5, 31.2, 4.0, 6.4, COAL), (17.5, 30.8, 3.8, 6.2, STONE), (22.5, 26.5, 3.6, 6.0, SLATE),
        ( 5.5, 25.0, 0.72, 2.8, BEACH), (14.5, 28.2, 0.85, 3.4, STONE), (20.0, 24.5, 0.68, 2.5, SLATE),
    ):
        mc.cone(rx, ry, -1.60, rad, 0.14, h_c, cr, n=7)
    for sx_t, sy_t, h_s in ((6.0, 26.8, 2.2), (12.5, 27.2, 2.5), (18.0, 26.5, 2.0)):
        mcr.cone(sx_t, sy_t, 4.6 - h_s, 0.08, 0.58, h_s, STONE, n=6)
    # Glowing Cave Crystals + Timber Catwalk + Explorer Tripods & Flare Lanterns!
    for kx, ky in ((4.2, 28.8), (11.5, 29.0), (19.0, 27.5)):
        for k_i in range(4):
            a_k = k_i * 1.4
            mc.cone(kx + cos(a_k) * 0.24, ky + sin(a_k) * 0.24, -1.60, 0.20, 0.04, 0.9 + (k_i % 2) * 0.4, CYAN_GLOW, n=6)
    mc.box(11.0, 24.8, -1.15, 16.0, 1.8, 0.16, TEAK)
    for lx_c in (4.5, 10.5, 16.5):
        mc.rod((lx_c, 23.6, -1.60), (lx_c, 23.6, -0.35), 0.04, ORANGE, 6)
        mc.ball(lx_c, 23.6, -0.25, 0.14, FIRE_GLOW, 6, 4)

    ob_c = pc.done(); ro_c = rc.done(); ro_c.parent = ob_c
    avalon_paint(family(ob_c), tag="CaveConnector", emissive_hexes=wk.kit.EMISSIVE + (CYAN_GLOW,))
    made.append(ob_c)

    cw = build_ocean_sheet("Subway_CaveRiverWater", coll, 22.0, 4.2, z_water=-1.52, nx=24, ny=10, amp=0.032, tag="CaveRiver")
    cw.location = (12.5, 26.8, 0.0)
    made.append(cw)

    # Populate Tunnel Settlement Dwellers, Rail Engineers, Divers & Phantom Explorer!
    place_cast_crowd_figures(coll, [
        ( 9.5, -14.8, 0.02,  0.4, False),   # Dwellers warming by barrel campfire
        (11.8, -15.6, 0.02, -1.1, False),
        (17.8, -14.8, 0.02,  pi,  False),   # Lantern Market trader behind counter
        (-8.0,   2.25, 0.32, 0.0, False),   # Diver inspecting bilge drainage pump on catwalk
        ( 1.2,  16.5, -1.24, pi * 0.5, False),  # Rail engineer waiting by Industrial Depot track
        (-8.2,  23.4, -1.18, 0.0, False),   # Phantom Line historian inspecting 1904 car
        (11.0,  24.8, -1.06, -pi * 0.5, False), # Cave scout crossing cave timber bridge
    ], tag="Forgotten_Crowd_Figures")
    return made


def main():
    coll = fresh("ForgottenUnderground_Network")
    c_st = bpy.data.collections.new("Subway_Stations_And_Tunnels")
    c_tr = bpy.data.collections.new("Subway_Settlement_And_Trains")
    c_my = bpy.data.collections.new("Subway_Phantom_And_CityCave")
    for c in (c_st, c_tr, c_my):
        bpy.context.scene.collection.children.link(c)

    build_buried_station(c_st)
    build_flooded_cast_iron_tunnels(c_st)
    build_settlement_and_work_train(c_tr)
    build_phantom_and_cave_junction(c_my)

    clean_export_glb(HERE / "ForgottenUnderground_Network.glb")
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "ForgottenUnderground_Network.blend"), compress=True)
    print(f"Exported {HERE / 'ForgottenUnderground_Network.blend'} and .glb")

    if "--no-renders" not in sys.argv:
        from avalon1928_kit import stage, shoot
        stage(sun=(45, 10, 145), strength=3.0, sky="9ab6cc", sky_strength=0.78)
        shoot("underground_net_overview.png", (0.0, -45.0, 34.0), (0.0, 3.0, 0.5), 28, (1600, 860))
        shoot("underground_net_station_eyelevel.png", (-17.5, -14.8, 2.3), (15.0, -14.0, 0.9), 26, (1600, 860))
        for ob in bpy.data.objects:
            if ob.name.endswith("_Roof"):
                ob.hide_render = True
        shoot("underground_net_flooded_tunnel.png", (-21.5, 4.6, 3.2), (12.0, 6.8, -0.5), 26, (1600, 860))
        shoot("underground_net_settlement_cave.png", (26.0, 29.0, 11.5), (0.0, 19.0, -0.6), 28, (1600, 860))


if __name__ == "__main__":
    main()
