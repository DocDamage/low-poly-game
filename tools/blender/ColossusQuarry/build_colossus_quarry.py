"""Avalon-style Colossus Quarry: Open-Pit Terraces, Excavators, Underground Mining, Crushers & Conveyors (Blender 5.3).

Exports:
  ColossusQuarry_Pit_Crushers_Mines.blend
  ColossusQuarry_Pit_Crushers_Mines.glb
Renders:
  quarry_overview.png
  quarry_crusher_and_conveyors.png
  quarry_underground_and_pit.png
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
    Piece, avalon_paint, build_cornice, build_ocean_sheet, build_signboard_3d,
    clean_export_glb, family, fresh, furn_bar_counter, furn_barrel,
    furn_desk_and_chair, furn_staircase, wall_pierced,
)
from build_quarry_machinery_cast import (
    CYAN_GLOW, build_bucket_wheel_excavator, build_haul_truck,
    build_hydraulic_excavator,
)

HERE = wk.kit.HERE = HERE_DIR


def build_open_pit_terraces(coll):
    """Concentric 4-tier open-pit mine plunging Z=+10.5 down to Pit Floor Z=0.0 + haul ramp + Sump Water."""
    p = Piece("Quarry_OpenPit_Terraces", coll)
    m = p.m

    # Pit centered around (cx=-4.0, cy=0.0); rim plant & hoist sits on East & North Rim (+10.5m)!
    # Outer East & West & South Rim Decks at Z = 10.5 + Split North Rim (y=25.5..38 behind cave, plus E/W flanks of cave!)
    m.box(29.5,   2.0, 5.25, 23.0, 72.0, 10.5, CLAY)   # East Rim Industrial Platform (x=18..41)
    m.box(-8.0,  32.0, 5.25, 56.0, 12.0, 10.5, STONE)  # Far North Rim Deck (y=26..38, clear behind Underground Drift!)
    m.box(-27.0, 23.0, 5.25, 17.6,  6.0, 10.5, STONE)  # NW Rim beside Underground Drift (x=-35.8..-18.2, y=20..26)
    m.box(  9.2, 23.0, 5.25, 18.0,  6.0, 10.5, STONE)  # NE Rim beside Underground Drift (x=+0.2..+18.2, y=20..26)
    m.box(-31.0, -2.0, 5.25, 10.0, 64.0, 10.5, CLAY)   # West Rim Escarpment (x=-36..-26)
    m.box(-6.0, -27.0, 5.25, 60.0, 14.0, 10.5, CLAY)   # South Rim Wall (y=-34..-20)

    # Tier 1 Bench (Z = 7.0) — North Bench split around Underground Drift bay (-18.2..+0.2)!
    m.box(15.5,  0.0, 3.5, 5.0, 40.0, 7.0, OCHRE)
    m.box(-23.5, 0.0, 3.5, 5.0, 40.0, 7.0, OCHRE)
    m.box(-4.0, -18.0, 3.5, 38.0, 4.5, 7.0, OCHRE)
    m.box(-22.2, 18.0, 3.5, 8.0,  4.5, 7.0, OCHRE)
    m.box(  9.1, 18.0, 3.5, 17.8, 4.5, 7.0, OCHRE)

    # Tier 2 Bench (Z = 3.5) — North Bench split around Underground Drift portal (-18.2..+0.2)!
    m.box(11.0,  0.0, 1.75, 4.5, 32.0, 3.5, SAND)
    m.box(-19.0, 0.0, 1.75, 4.5, 32.0, 3.5, SAND)
    m.box(-4.0, -14.0, 1.75, 30.0, 4.0, 3.5, SAND)
    m.box(-19.8, 14.0, 1.75, 3.2,  4.0, 3.5, SAND)
    m.box(  6.8, 14.0, 1.75, 13.2, 4.0, 3.5, SAND)

    # Deep Pit Floor (Z = 0.0) spanning (-17..+9, -12..+12) + Sump Bed (`WATER_DEEP`)
    m.box(-4.0, 0.0, -0.35, 30.0, 26.0, 0.70, SEAL)
    # Recessed Pit Sump Basin in SE Floor (+4.0, -7.5)
    sx, sy = 4.0, -7.5
    m.box(sx, sy, -0.25, 8.6, 7.4, 0.15, WATER_DEEP)
    for ox, oy, oz in ((sx - 2.2, sy + 1.4, -0.05), (sx + 1.8, sy - 1.2, -0.02)):
        m.cbox(ox, oy, oz, 1.4, 1.1, 0.55, STONE, 0.15)
    m.cbox(sx - 3.6, sy, 0.55, 1.5, 1.3, 0.9, RUST_RED, 0.04)  # dewatering sump pump unit
    m.rod((sx - 3.6, sy, 0.85), (sx - 2.0, sy, -0.10), 0.12, STEEL, 8)

    # Winding Switchback Haul Road Ramps (West Bench descent + South Rim ramp)
    furn_staircase(m, (-16.5, -10.5), (-16.5, 8.0), 0.0, 3.5, width=3.8, col_step=SAND, col_rail=AMBER)
    furn_staircase(m, (-21.5,   8.0), (-21.5, -12.0), 3.5, 7.0, width=3.8, col_step=SAND, col_rail=AMBER)
    furn_staircase(m, (-27.0, -14.0), (-27.0, 14.0), 7.0, 10.5, width=4.0, col_step=CLAY, col_rail=MARIGOLD)

    # Scattered Raw Ore Boulders on Pit Floor
    for ox, oy, sz in ((-9.5, -4.5, 1.1), (-7.0, 3.5, 0.9), (-11.0, 5.2, 1.25), (1.5, -1.5, 0.85)):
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

    # Cavern spans inside North wall from Pit Entrance (y=+10.5) back to y=+25.5, x=-18..+0, Floor Z=0.0
    cx, cy0, cy1 = -9.0, 10.5, 25.5
    m.box(cx, (cy0 + cy1) * 0.5, 0.05, 19.0, 16.0, 0.12, COAL)
    # Rock-cut interior sidewalls & deep back face (height 4.4m)
    m.box(-18.2, (cy0 + cy1) * 0.5, 2.2, 0.8, 16.0, 4.4, STONE)
    m.box(  0.2, (cy0 + cy1) * 0.5, 2.2, 0.8, 16.0, 4.4, STONE)
    m.box(cx, cy1 + 0.3, 2.2, 19.0, 0.8, 4.4, STONE)
    # Timber & Steel Portal Adit Frame opening onto Pit Floor at y=+10.5!
    m.box(-13.8, cy0, 2.3, 4.6, 0.9, 4.6, COAL)
    m.box(-4.2,  cy0, 2.3, 4.6, 0.9, 4.6, COAL)
    m.box(cx, cy0, 4.1, 18.8, 1.1, 0.9, TEAK)
    build_signboard_3d(p, "SECTOR 4 DEEP DRIFT", cx, cy0 - 0.55, 4.1, 6.2, h=0.58,
                       bg=COAL, trim=MARIGOLD, ink=MARIGOLD, facing="-y")

    # Timber Rib Sets & Glowing Tunnel Work Lamps inside Underground Drift
    for ry in (12.5, 15.5, 18.5, 21.5, 24.0):
        m.box(-17.4, ry, 2.1, 0.35, 0.35, 4.2, TEAK)
        m.box( -0.6, ry, 2.1, 0.35, 0.35, 4.2, TEAK)
        m.box(cx, ry, 4.05, 17.2, 0.35, 0.35, TEAK)
        m.ball(-16.9, ry, 3.3, 0.14, LAMPGLOW, 6, 4)
        m.ball( -1.1, ry, 3.3, 0.14, LAMPGLOW, 6, 4)

    # Shimmering Gold & Crystal Ore Seams Exposed Along West & North Heading Walls!
    for ox, oy, oz, col_v in ((-17.6, 17.0, 1.8, AMBER), (-17.5, 20.5, 2.3, CYAN_GLOW),
                              (-12.5, 24.7, 2.1, AMBER), (-5.5,  24.7, 1.7, CYAN_GLOW)):
        m.cbox(ox, oy, oz, 0.45, 1.8, 1.1, col_v, 0.08)

    # Narrow-Gauge Steel Track + 2 Loaded Ore Minecarts emerging onto the Pit Floor (y=+4..+23)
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

    # Jumbo Face Drill Rig + Explosive Crate Magazine inside Drift
    m.cbox(-5.2, 22.2, 1.05, 1.8, 2.8, 1.1, MARIGOLD, 0.05)
    m.rod((-5.6, 23.4, 1.45), (-5.6, 25.0, 1.85), 0.09, CHROME, 8)
    m.rod((-4.8, 23.4, 1.45), (-4.8, 25.0, 1.35), 0.09, CHROME, 8)
    for by in (16.5, 17.6):
        m.cbox(-2.2, by, 0.48, 0.85, 0.85, 0.72, RED, 0.02)

    # Vertical Mine Hoist Shaft & Elevated Rim Headframe Rising from Underground (z=0) -> Rim (z=18.0)!
    hx, hy = -14.8, 22.0
    m.cbox(hx, hy, 1.2, 2.6, 2.6, 2.1, STEEL, 0.03)  # lift cage inside underground station
    for lx in (hx - 1.4, hx + 1.4):
        for ly in (hy - 1.4, hy + 1.4):
            m.box(lx, ly, 9.2, 0.28, 0.28, 18.4, STEEL)
    m.box(hx, hy, 18.4, 3.6, 3.6, 0.45, MARIGOLD)
    m.disc(hx, hy, 19.6, 1.45, 0.28, RED, "x", 14)  # winding headframe sheave wheel!

    # Removable Overburden Rock Roof (`*_Roof`) sealing Bench 1/Rim over Underground Cavern (hides in cutaway!)
    mr.box(cx, (cy0 + cy1) * 0.5, 7.5, 19.4, 15.8, 6.0, STONE)

    ob = p.done(); ro = rp.done(); ro.parent = ob
    avalon_paint(family(ob), tag="UndergroundMine", emissive_hexes=wk.kit.EMISSIVE + (CYAN_GLOW, FIRE_GLOW))
    return ob


def build_crushers_conveyors_and_bay(coll):
    """Primary Gyratory Rock Crusher w/ Animated Drums, Screening Conveyors, Ore Stockpiles & Rim Service Bay."""
    made = []

    # 1. CRUSHER PLANT (`Quarry_Crusher_Plant` at East Rim cx=22.5, cy=-2.0, Z=10.5)
    pc = Piece("Quarry_Crusher_Plant", coll)
    rpc = Piece("Quarry_Crusher_Plant_Roof", coll)
    m, mr = pc.m, rpc.m
    cx, cy, cz = 22.5, -2.0, 10.5
    # Heavy Steel Support Legs + Dump Truck Receiving Pocket
    for lx in (cx - 3.6, cx + 3.6):
        for ly in (cy - 3.6, cy + 3.6):
            m.box(lx, ly, cz + 2.8, 0.55, 0.55, 5.6, STEEL)
    # Flared Steel Crusher Hopper Throat (open hollow top + rim collar!)
    m.box(cx - 2.6, cy, cz + 4.4, 0.55, 5.2, 2.8, MARIGOLD)
    m.box(cx + 2.6, cy, cz + 4.4, 0.55, 5.2, 2.8, MARIGOLD)
    m.box(cx, cy - 2.6, cz + 4.4, 5.2, 0.55, 2.8, MARIGOLD)
    m.box(cx, cy + 2.6, cz + 4.4, 5.2, 0.55, 2.8, MARIGOLD)
    m.box(cx, cy, cz + 2.4, 4.8, 4.8, 1.2, COAL)  # discharge hopper funnel
    build_signboard_3d(pc, "COLOSSUS CRUSHER #1", cx, cy - 3.4, cz + 5.8, 5.8, h=0.58,
                       bg=COAL, trim=MARIGOLD, ink=MARIGOLD, facing="-y")

    # Hollow Walkable Crusher Control Booth beside Hopper (cx=28.5, cy=-2.0, Z=13.5 elevated deck!)
    bx, by, bz = 28.5, -2.0, cz + 2.8
    m.box(bx, by, cz + 1.4, 4.4, 4.4, 2.8, STEEL)
    wall_pierced(m, (bx - 2.2, by + 2.2), (bx - 2.2, by - 2.2), bz, 3.0, 0.18, MARIGOLD,
                 [{"kind": "window", "s": 0.0, "w": 2.8, "z0": 0.85, "z1": 2.35}], trim_col=COAL, glass_col=CLEAR_GLASS)
    wall_pierced(m, (bx - 2.2, by - 2.2), (bx + 2.2, by - 2.2), bz, 3.0, 0.18, MARIGOLD,
                 [{"kind": "door", "s": 0.0, "w": 1.25, "z0": 0.0, "z1": 2.25, "hinge_open": 75.0, "door_col": COAL}], trim_col=COAL)
    wall_pierced(m, (bx + 2.2, by - 2.2), (bx + 2.2, by + 2.2), bz, 3.0, 0.18, MARIGOLD, [], trim_col=COAL)
    wall_pierced(m, (bx + 2.2, by + 2.2), (bx - 2.2, by + 2.2), bz, 3.0, 0.18, MARIGOLD, [], trim_col=COAL)
    furn_desk_and_chair(m, bx - 0.6, by, bz + 0.05, col_desk=INK, has_monitor=True, rot_z=pi * 0.5)
    mr.box(bx, by, bz + 3.1, 4.8, 4.8, 0.22, COAL)

    ob_c = pc.done(); ro_c = rpc.done(); ro_c.parent = ob_c
    avalon_paint(family(ob_c), tag="Crusher", emissive_hexes=wk.kit.EMISSIVE + (CYAN_GLOW,))
    made.append(ob_c)

    # Twin Animated Spinning Toothed Crusher Drums inside Throat!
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

    # 2. ELEVATED CONVEYOR BELT NETWORK & STOCKPILE SILOS (`Quarry_Conveyors`)
    pv = Piece("Quarry_Conveyors", coll)
    mv = pv.m
    # Helper to draw a sloped steel-truss belt conveyor with idlers & crushed ore mounds!
    def add_conveyor(p0, p1, w=1.45, ore_col=STONE):
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        horiz = math.hypot(dx, dy)
        length = math.hypot(horiz, dz)
        yaw = atan2(dx, dy)       # heading around +Z (0 = +Y)
        pitch = atan2(dz, horiz)  # upward pitch
        mx, my, mz = (p0[0] + p1[0]) * 0.5, (p0[1] + p1[1]) * 0.5, (p0[2] + p1[2]) * 0.5
        # Steel truss girder & dark rubber belt
        cr_z, sr_z = cos(-yaw), sin(-yaw)
        # Note Builder.box applies tilt_x then tilt_z cleanly in sequence! Or place parent object rotated!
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
        # Vertical support trestle bents along endpoints/midpoint
        for t in (0.15, 0.5, 0.85):
            bx_t = p0[0] + dx * t
            by_t = p0[1] + dy * t
            bz_t = p0[2] + dz * t
            gnd_z = 0.0 if bx_t < 15.0 else 10.5
            h_leg = max(0.5, bz_t - gnd_z)
            mv.box(bx_t, by_t, gnd_z + h_leg * 0.5, 0.35, 0.35, h_leg, STEEL)

    # Feeder Hopper on Pit Floor (x=6.5, y=4.0, Z=0.0) + Screening Tower (22.5, +14.0, 10.5) + 3 Stockpile Cones!
    mv.cbox(6.5, 4.0, 1.6, 3.6, 3.6, 2.6, MARIGOLD, 0.05)  # Pit floor feeder pocket
    mv.box(22.5, 14.0, cz + 3.6, 5.2, 5.2, 7.2, STEEL)    # Secondary Screen House Tower
    mv.cbox(22.5, 14.0, cz + 7.6, 5.6, 5.6, 1.6, NAVY, 0.05)
    # 3 Stockpile Aggregate Cones (`Granite`, `Iron Ore`, `Limestone`) at East x=34.5!
    for sy_p, scol, lbl in ((-10.0, STONE, "GRANITE"), (2.0, RUST_RED, "IRON ORE"), (14.0, SAND, "LIMESTONE")):
        mv.cone(34.5, sy_p, cz, 4.0, 0.35, 5.0, scol, n=12)
        pv.t.text(lbl, 34.5, sy_p - 4.55, cz + 0.65, 0.36, CREAM, "-y", fit=4.4)

    ob_v = pv.done()
    avalon_paint(family(ob_v), tag="Conveyors", emissive_hexes=wk.kit.EMISSIVE + (CYAN_GLOW,))
    add_conveyor((6.5, 4.0, 2.8),   (22.5, -2.0, cz + 5.8), ore_col=STONE)      # Pit Floor -> Primary Crusher!
    add_conveyor((22.5, 0.4, cz + 1.8), (22.5, 14.0, cz + 6.8), ore_col=CLAY)    # Primary Crusher -> Screen House!
    add_conveyor((24.8, 14.0, cz + 5.8), (34.5, 14.0, cz + 5.4), ore_col=SAND)   # Screen House -> Limestone Cone!
    add_conveyor((24.8, 12.0, cz + 5.4), (34.5, 2.0,  cz + 5.4), ore_col=RUST_RED)  # Screen -> Iron Ore Cone!
    made.append(ob_v)

    # 3. WALKABLE RIM DISPATCH OFFICE & HEAVY MAINTENANCE BAY (`Quarry_Service_Bay` + `*_Roof` at x=-5.5, y=+31.0, Z=10.5)
    ps = Piece("Quarry_Service_Bay", coll)
    rps = Piece("Quarry_Service_Bay_Roof", coll)
    m, mr = ps.m, rps.m
    bx, by, bz, bl, bw, bh = -4.0, 30.0, 10.5, 12.0, 8.6, 5.0
    hl, hw = bl * 0.5, bw * 0.5
    m.box(bx, by, bz + 0.08, bl + 0.4, bw + 0.4, 0.16, SEAL)
    wall_pierced(m, (bx - hl, by - hw), (bx + hl, by - hw), bz + 0.16, bh - 0.16, 0.24, STEEL,
                 [{"kind": "door", "s": -3.2, "w": 3.4, "z0": 0.0, "z1": 3.8, "hinge_open": 0.0},
                  {"kind": "door", "s":  2.4, "w": 1.45, "z0": 0.0, "z1": 2.4, "hinge_open": 75.0, "door_col": MARIGOLD},
                  {"kind": "window", "s": 4.4, "w": 1.8, "z0": 1.0, "z1": 2.6}],
                 trim_col=MARIGOLD, mul_col=INK, glass_col=CLEAR_GLASS)
    wall_pierced(m, (bx + hl, by - hw), (bx + hl, by + hw), bz + 0.16, bh - 0.16, 0.24, STEEL,
                 [{"kind": "window", "s": 0.0, "w": 2.8, "z0": 1.0, "z1": 2.6}], trim_col=MARIGOLD, glass_col=CLEAR_GLASS)
    wall_pierced(m, (bx + hl, by + hw), (bx - hl, by + hw), bz + 0.16, bh - 0.16, 0.24, STEEL, [], trim_col=MARIGOLD)
    wall_pierced(m, (bx - hl, by + hw), (bx - hl, by - hw), bz + 0.16, bh - 0.16, 0.24, STEEL, [], trim_col=MARIGOLD)
    # Interior Yellow Overhead Gantry Bridge, Dispatch Desk & Welding Barrels
    mr.box(bx, by, bz + 4.2, bl - 0.8, 0.55, 0.45, MARIGOLD)
    furn_desk_and_chair(m, bx + 3.4, by + 1.8, bz + 0.16, col_desk=INK, has_monitor=True, rot_z=0.0)
    furn_barrel(m, bx - 4.2, by + 2.4, bz + 0.16, r=0.35, h=0.92, col=RED)
    furn_barrel(m, bx - 3.2, by + 2.4, bz + 0.16, r=0.35, h=0.92, col=TEAL)
    build_signboard_3d(ps, "COLOSSUS MAINTENANCE & DISPATCH", bx, by - hw - 0.14, bz + 4.45, 7.6, h=0.58,
                       bg=NAVY, trim=MARIGOLD, ink=MARIGOLD, facing="-y")
    build_cornice(mr, bx, by, bz + bh + 0.06, bl + 0.2, bw + 0.2, col=MARIGOLD, cap_col=COAL)
    mr.box(bx, by, bz + bh + 0.26, bl + 0.3, bw + 0.3, 0.22, COAL)
    ob_s = ps.done(); ro_s = rps.done(); ro_s.parent = ob_s
    avalon_paint(family(ob_s), tag="ServiceBay", emissive_hexes=wk.kit.EMISSIVE + (CYAN_GLOW,))
    made.append(ob_s)

    # 4. LIVE HEAVY MACHINERY FLEET DEPLOYED INSIDE THE QUARRY!
    made.append(build_bucket_wheel_excavator(coll, "Pit_BucketWheel_Excavator", pos=(-12.5, -2.5, 0.0), rot_z=radians(-35)))
    made.append(build_hydraulic_excavator(coll, "Pit_Feeder_Excavator", pos=(0.5, 4.0, 0.0), rot_z=radians(-85)))
    made.append(build_haul_truck(coll, "Rim_Dump_HaulTruck", pos=(12.0, -7.5, 10.5), rot_z=radians(-65)))
    # Check x=12 vs East Rim Edge (`x=18..41`): put Rim_Dump_HaulTruck squarely ON East Rim next to Crusher at (22.5, -9.5, 10.5)!
    made[-1].location = (22.5, -10.5, 10.5)
    made[-1].rotation_euler = (0.0, 0.0, radians(15))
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
        for ob in bpy.data.objects:
            if ob.name.endswith("_Roof"):
                ob.hide_render = True
        shoot("quarry_underground_and_pit.png", (-7.5, -10.0, 32.0), (-7.5, 18.5, 3.0), 26, (1600, 860))


if __name__ == "__main__":
    main()
