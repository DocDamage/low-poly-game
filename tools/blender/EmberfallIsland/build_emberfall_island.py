"""Avalon-style Emberfall Island: Active Volcano, Helipad & Geodesic Research Campus, Lava Tubes,
Geothermal Valley, Harbor Research Vessel & Black-Sand Coastal Village (Blender 5.3).

Built with WorldBuilder's Avalon & Story craft:
  - Volcanic island landmass rising out of translucent undulating `WATER_SURFACE` ocean (`Emberfall_OceanWater`),
    black-sand beaches, lush green volcanic slopes w/ dark lava fans, hexagonal basalt columns, open magma
    crater & billowing ash plume, plus ridge seismic solar telemetry rig
  - Research Campus (`Emberfall_HQ_Building` & geodesic `Emberfall_BioDome_Lab` w/ removable `*_Roof` cutaways,
    slatted counters, seismic consoles, bunk beds & blue cargo containers)
  - Octagonal elevated Helipad (`H`) w/ stairs + animated spinning-rotor `Emberfall_Research_Chopper`
  - Geothermal Power Plant, `Emberfall_HotSpringWater` mineral pool & glowing `Emberfall_LavaTube_Passage`
    (`*_Roof` cavern arch revealing fiery `FIRE_GLOW` magma channel & steel catwalk!)
  - Wooden Ferry Pier w/ moored `Emberfall_Research_Ship` & closed-gable Coastal Village Dive/Tavern shop

Exports:
  EmberfallIsland_Volcano_Campus.blend
  EmberfallIsland_Volcano_Campus.glb
Renders:
  emberfall_overview.png
  emberfall_campus_helipad.png
  emberfall_lavatube_geothermal.png
  emberfall_harbor_village.png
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
    TEAK, TEAL, TIRE, TRIM, Builder, Piece, add_flower_box, add_gable_roof,
    add_pine_tree, add_slatted_counter, add_wainscot_and_tile_floor,
    avalon_paint, build_awning_strip, build_ocean_sheet, build_quoins,
    build_signboard_3d, clean_export_glb, family, fresh, furn_barrel, furn_bed,
    furn_desk_and_chair, furn_staircase, wall_pierced,
)
from avalon_interior_kit import (
    add_bordered_rug, add_dining_setting, add_packed_bookcase,
    add_pendant_saucer_lamp, add_plank_floor, add_potted_plant,
    add_sofa_with_pillows, place_cast_crowd_figures,
)

HERE = wk.kit.HERE = HERE_DIR
CYAN_GLOW = "4ef0ff"


def build_volcano_terrain_and_sea(coll):
    """Volcanic Island Massif, Black Sand Beach, Hexagonal Basalt Cliffs, Ridge Telemetry & Ocean Sheet."""
    p = Piece("Emberfall_Volcano_Island", coll)
    m = p.m

    # Main Volcanic Island Apron (`Z=0.45`, framed by Black Sand Coast `Z=0.12` on South Cove!)
    m.cbox(0.0, 4.0, 0.45, 48.0, 38.0, 1.1, OLIVE, 0.65)
    m.cbox(4.0, -14.5, 0.14, 34.0, 7.5, 0.36, COAL, 0.25)   # black-sand beach cove (`#8`)
    m.cbox(-10.0, -3.5, 1.55, 22.0, 18.0, 1.4, STONE, 0.35) # elevated Research Campus plateau (`Z=2.25`)

    # Towering Stratovolcano Cone (`X=-4.5, Y=+15.5, Z=0.5 -> +17.5`) Clear of Lava Tube & Campus!
    vx, vy = -4.5, 15.5
    m.cone(vx, vy, 0.8, 13.2, 5.2, 10.5, MOSS, n=14)
    m.cone(vx, vy, 11.2, 5.4, 2.9, 5.8, COAL, n=12)
    m.cone(vx, vy, 16.8, 3.1, 2.1, 0.8, SLATE, n=12)
    m.disc(vx, vy, 17.3, 2.0, 0.25, FIRE_GLOW, "z", 12)     # molten summit magma crater lake!
    # Glowing lava fissure ribbons tumbling down South/West slope (`#15`) + dark hardened basalt fan (`#8`)
    m.rod((vx - 1.2, vy - 2.4, 16.8), (vx - 5.2, vy - 9.8, 3.2), 0.28, FIRE_GLOW, 6)
    m.rod((vx + 1.0, vy - 2.5, 16.6), (vx + 3.8, vy - 8.8, 4.2), 0.22, ORANGE, 6)
    m.cone(vx - 6.5, vy - 8.2, 0.4, 4.4, 1.0, 3.8, COAL, n=8)
    # Cumulus Volcanic Steam & Ash Plume (`#7`/`#15`)
    for px_s, py_s, pz_s, pr_s, col_s in (
        (vx, vy, 18.6, 1.55, SNOW), (vx + 1.1, vy + 0.5, 20.1, 2.05, SNOW),
        (vx + 2.4, vy + 1.2, 21.8, 2.45, SLATE), (vx + 3.8, vy + 1.8, 23.0, 2.0, STONE),
    ):
        m.ball(px_s, py_s, pz_s, pr_s, col_s, 9, 6)

    # Hexagonal Basalt Columns Cliff Formation (`X=+20..+24, Y=-8..-1`) + Lush Tropical Pines!
    for idx_b in range(10):
        bx_c = 19.5 + (idx_b % 3) * 0.95
        by_c = -8.5 + (idx_b // 3) * 1.05
        bh_c = 2.4 + (idx_b % 4) * 1.15
        m.cone(bx_c, by_c, 0.4, 0.54, 0.50, bh_c, COAL if idx_b % 2 == 0 else SLATE, n=6)
    for tx, ty, tz, sc in (
        (-18.5, -14.0, 0.95, 1.2), (-21.0, -4.0, 0.95, 1.4), (5.0, -8.5, 0.95, 1.1),
        (16.0, -10.5, 0.95, 1.3), (-16.0, 12.0, 0.95, 1.5), (10.5, -3.5, 0.95, 1.2),
    ):
        add_pine_tree(m, tx, ty, tz, scale=sc, trunk_col=TEAK, needle_col=HEDGE)

    # High Ridge Basalt Outcrop & Solar Seismic Telemetry Mast (`#4`, `X=+9.5, Y=+8.5`)!
    m.cone(9.5, 8.5, 0.4, 4.2, 2.2, 4.4, SLATE, n=6)
    m.cbox(9.5, 8.5, 4.8, 3.0, 2.2, 1.0, COAL, 0.15)
    m.rod((9.5, 8.5, 5.2), (9.5, 8.5, 8.4), 0.08, STEEL, 6)
    m.box(8.5, 8.5, 6.5, 1.35, 0.08, 0.95, NAVY, tilt_x=radians(25))
    m.ball(9.5, 8.5, 8.5, 0.18, CYAN_GLOW, 6, 4)

    ob_i = p.done()
    avalon_paint(family(ob_i), tag="VolcanoIsland", emissive_hexes=wk.kit.EMISSIVE + (CYAN_GLOW,))

    # Deep Tropical Ocean Sheet (`WATER_SURFACE`) surrounding the island
    sea = build_ocean_sheet("Emberfall_OceanWater", coll, 68.0, 56.0, z_water=-0.05, nx=34, ny=26, amp=0.055, tag="EmberSea")
    sea.location = (0.0, 2.0, 0.0)
    return [ob_i, sea]


def build_campus_helipad_and_chopper(coll):
    """Research Campus (`#15`): Elevated Octagonal Helipad, Spinning Chopper, BioDome & Volcanology HQ."""
    made = []

    # 1. ELEVATED OCTAGONAL HELIPAD + WALKABLE MODULAR HQ + PRESSURIZED TUBE (`X=-16..-2, Y=-11..+3, Z=2.25`)
    ph = Piece("Emberfall_HQ_Building", coll)
    rph = Piece("Emberfall_HQ_Building_Roof", coll)
    m, mr = ph.m, rph.m
    hx, hy, hl, hw, hh = -5.5, -5.5, 9.6, 8.2, 3.8
    hhl, hhw = hl * 0.5, hw * 0.5
    m.box(hx, hy, 2.30, hl + 0.4, hw + 0.4, 0.16, STONE)
    add_wainscot_and_tile_floor(m, hx, hy, 2.38, hl, hw, c1=SNOW, c2=SLATE, wainscot=NAVY, rail=CYAN_GLOW)
    wall_pierced(m, (hx - hhl, hy - hhw), (hx + hhl, hy - hhw), 2.38, hh - 0.14, 0.24, SNOW,
                 [{"kind": "door", "s": -2.0, "w": 1.6, "z0": 0.0, "z1": 2.45, "hinge_open": 78.0, "door_col": NAVY},
                  {"kind": "window", "s": 1.8, "w": 2.8, "z0": 0.85, "z1": 2.65}],
                 trim_col=NAVY, glass_col=CLEAR_GLASS)
    wall_pierced(m, (hx + hhl, hy + hhw), (hx - hhl, hy + hhw), 2.38, hh - 0.14, 0.24, SNOW, [], trim_col=NAVY)
    wall_pierced(m, (hx - hhl, hy + hhw), (hx - hhl, hy - hhw), 2.38, hh - 0.14, 0.24, SNOW,
                 [{"kind": "door", "s": 0.0, "w": 1.5, "z0": 0.0, "z1": 2.4, "hinge_open": 75.0, "door_col": MARIGOLD}],
                 trim_col=NAVY)
    wall_pierced(m, (hx + hhl, hy - hhw), (hx + hhl, hy + hhw), 2.38, hh - 0.14, 0.24, SNOW,
                 [{"kind": "window", "s": 0.0, "w": 2.4, "z0": 0.9, "z1": 2.6}], trim_col=NAVY, glass_col=CLEAR_GLASS)
    add_slatted_counter(m, hx + 1.5, hy + 1.6, 2.40, length=3.4, col_body=NAVY, col_slat=STEEL, col_top=CYAN_GLOW)
    furn_desk_and_chair(m, hx - 2.2, hy + 1.8, 2.40, col_desk=TEAK, has_monitor=True, rot_z=0.0)
    add_packed_bookcase(m, hx + 3.2, hy - 2.8, 2.40, w=2.0, h=2.1, rot_z=pi)
    add_pendant_saucer_lamp(mr, hx, hy, 2.38 + hh - 0.08, drop=0.9, r=0.52)
    mr.cbox(hx, hy, 2.38 + hh + 0.12, hl + 0.3, hw + 0.3, 0.24, NAVY, 0.04)
    build_signboard_3d(ph, "VOLCANO OBSERVATORY HQ", hx, hy - hhw - 0.18, 5.55, 6.8, h=0.52,
                       bg=NAVY, trim=GOLD, ink=SNOW, facing="-y")
    # Blue Expedition Cargo Containers (`#15`) + Pressurized White Airlock Tunnel + Helipad (`X=-15.5, Y=-8.0, Z=3.8`)
    for cx_c in (-1.5, 1.2):
        m.cbox(cx_c, -1.5, 3.05, 2.1, 4.0, 1.75, NAVY if cx_c < 0 else TEAL, 0.04)
    # Octagonal Elevated Helipad (`#15`!)
    px_h, py_h, pz_h = -15.5, -8.5, 3.65
    for ax_p, ay_p in ((-2.4, -2.4), (2.4, -2.4), (-2.4, 2.4), (2.4, 2.4)):
        m.rod((px_h + ax_p, py_h + ay_p, 1.8), (px_h + ax_p, py_h + ay_p, pz_h), 0.14, SNOW, 6)
    m.disc(px_h, py_h, pz_h, 4.2, 0.28, SLATE, "z", 8)
    m.disc(px_h, py_h, pz_h + 0.15, 3.1, 0.03, COAL, "z", 8)
    # Crisp Painted `H` & Landing Perimeter Strobe Lights!
    m.box(px_h - 0.85, py_h, pz_h + 0.17, 0.28, 2.2, 0.03, SNOW)
    m.box(px_h + 0.85, py_h, pz_h + 0.17, 0.28, 2.2, 0.03, SNOW)
    m.box(px_h,        py_h, pz_h + 0.17, 1.7,  0.28, 0.03, SNOW)
    for k_b in range(8):
        ba = k_b * tau / 8
        m.ball(px_h + cos(ba) * 3.85, py_h + sin(ba) * 3.85, pz_h + 0.22, 0.11, LAMPGLOW, 6, 4)
    furn_staircase(m, (px_h + 3.8, py_h + 1.5), (hx - hhl - 0.2, hy - 1.5), pz_h, 2.38, width=1.4, col_step=STEEL, col_rail=MARIGOLD)

    ob_h = ph.done(); ro_h = rph.done(); ro_h.parent = ob_h
    avalon_paint(family(ob_h), tag="CampusHQ", emissive_hexes=wk.kit.EMISSIVE + (CYAN_GLOW,))
    made.append(ob_h)

    # 2. GEODESIC GLASS BIODOME LAB (`Emberfall_BioDome_Lab`, `X=-16.5, Y=+2.0, Z=2.30`)
    pd = Piece("Emberfall_BioDome_Lab", coll)
    rpd = Piece("Emberfall_BioDome_Lab_Roof", coll)
    md, mdr = pd.m, rpd.m
    dx, dy, dz = -16.5, 2.0, 2.30
    md.disc(dx, dy, dz, 4.4, 0.24, STONE, "z", 12)
    wall_pierced(md, (dx - 3.6, dy - 2.2), (dx + 3.6, dy - 2.2), dz + 0.12, 2.4, 0.22, STEEL,
                 [{"kind": "door", "s": 0.0, "w": 1.5, "z0": 0.0, "z1": 2.1, "hinge_open": 75.0, "door_col": CYAN_GLOW}],
                 trim_col=NAVY, glass_col=CLEAR_GLASS)
    md.cbox(dx, dy + 1.4, dz + 0.65, 3.6, 1.2, 1.0, TEAK, 0.03)
    md.box(dx, dy + 1.4, dz + 1.18, 3.2, 0.9, 0.14, LEAF)
    add_potted_plant(md, dx - 2.2, dy + 0.2, dz + 0.12, scale=0.95)
    # Curved Tiered Geodesic Glass Dome Roof (`*_Roof`) (`#15`!)
    mdr.cone(dx, dy, dz + 2.3, 4.2, 2.5, 1.4, CLEAR_GLASS, n=12)
    mdr.cone(dx, dy, dz + 3.7, 2.5, 0.6, 1.1, CLEAR_GLASS, n=12)
    mdr.band(dz + 2.32, 4.25, 4.25, 0.14, INK, dy, dx, 12)
    mdr.band(dz + 3.70, 2.55, 2.55, 0.12, INK, dy, dx, 12)
    ob_d = pd.done(); ro_d = rpd.done(); ro_d.parent = ob_d
    avalon_paint(family(ob_d), tag="BioDome", emissive_hexes=wk.kit.EMISSIVE + (CYAN_GLOW,))
    made.append(ob_d)

    # 3. ANIMATED RESEARCH HELICOPTER (`Emberfall_Research_Chopper`, blue/white `#7` + spinning rotor!)
    hc = Builder()
    hc.cbox(0.0, 0.0, 0.95, 1.65, 3.4, 1.25, SNOW, 0.10)      # fuselage
    hc.cbox(0.0, -0.35, 0.55, 1.55, 2.2, 0.45, NAVY, 0.04)     # blue belly stripe
    hc.box(0.0, -1.45, 1.10, 1.42, 0.95, 0.72, CLEAR_GLASS)    # cockpit canopy
    hc.rod((0.0, 1.4, 1.05), (0.0, 4.2, 1.35), 0.16, SNOW, 8)  # tail boom
    hc.box(0.0, 4.2, 1.65, 0.12, 0.55, 0.95, NAVY)             # tail fin
    for sx_s in (-0.82, 0.82):
        hc.rod((sx_s, -1.3, 0.12), (sx_s, 1.3, 0.12), 0.045, STEEL, 6)
        hc.rod((sx_s * 0.72, -0.6, 0.55), (sx_s, -0.6, 0.12), 0.035, STEEL, 6)
        hc.rod((sx_s * 0.72,  0.6, 0.55), (sx_s,  0.6, 0.12), 0.035, STEEL, 6)
    chopper = hc.build_mesh("Emberfall_Research_Chopper", coll)
    chopper.location = (px_h, py_h, pz_h + 0.18)
    avalon_paint([chopper], tag="HeliBody")

    rb = Builder()
    rb.rod((0.0, 0.0, 0.0), (0.0, 0.0, 0.35), 0.08, STEEL, 8)
    rb.box(0.0, 0.0, 0.34, 5.8, 0.22, 0.04, COAL)
    rb.box(0.0, 0.0, 0.34, 0.22, 5.8, 0.04, COAL)
    rotor = rb.build_mesh("Emberfall_Chopper_MainRotor", coll)
    rotor.parent = chopper
    rotor.location = (0.0, 0.2, 1.58)
    avalon_paint([rotor], tag="HeliRotor")
    for fr, rz in ((1, 0.0), (80, tau * 2), (160, tau * 4)):
        rotor.rotation_euler = (0.0, 0.0, rz)
        rotor.keyframe_insert(data_path="rotation_euler", frame=fr)
    made.extend([chopper, rotor])
    return made


def build_geothermal_lavatube_and_harbor(coll):
    """East Geothermal + Glowing Lava Tube Cavern + South Harbor Ferry Pier, Ship & Coastal Village."""
    made = []

    # 1. GEOTHERMAL VALLEY & GLOWING LAVA TUBE CAVERN (`X=+8..+24, Y=+2..+22`)
    pl = Piece("Emberfall_LavaTube_Geothermal", coll)
    rpl = Piece("Emberfall_LavaTube_Geothermal_Roof", coll)
    ml, mlr = pl.m, rpl.m
    # Lava Tube Cavern Vault (`X=+11..+23, Y=+8..+21`) Raised Above Island Plateau (`Z=1.00+`) w/ Glowing Magma River & Catwalk!
    ml.box(17.0, 14.5, 1.05, 11.5, 13.5, 0.25, COAL)
    ml.box(17.0, 14.5, 1.22, 5.2, 12.8, 0.16, FIRE_GLOW)     # glowing molten magma channel visibly above ground!
    ml.box(14.5, 14.5, 1.62, 1.8, 12.2, 0.16, STEEL)         # observation steel catwalk above magma!
    for rx, ry, h_r in ((12.0, 10.0, 4.8), (12.0, 18.5, 5.2), (22.0, 10.5, 5.0), (22.0, 18.5, 4.8)):
        ml.cone(rx, ry, 1.0, 2.2, 0.4, h_r, SLATE, n=7)
    mlr.cbox(17.0, 14.5, 6.15, 12.5, 13.5, 0.65, COAL, 0.25) # cutaway lava-tube arch ceiling!
    for sx_t, sy_t in ((16.5, 12.0), (17.5, 17.5)):
        mlr.cone(sx_t, sy_t, 4.1, 0.08, 0.48, 1.8, ORANGE, n=6)  # warm amber-lit ceiling stalactites
    # Geothermal Brine Tanks & Steam Cooling Stack (`X=+14.5, Y=+2.5`) + Hot Spring Basin Rim
    ml.cbox(14.5, 2.5, 1.65, 4.8, 3.2, 2.4, TEAL, 0.05)
    ml.cbox(18.8, 3.2, 1.06, 6.4, 5.0, 0.28, STONE, 0.08)    # hot spring basalt rim
    ml.box( 18.8, 3.2, 0.96, 5.8, 4.4, 0.12, NAVY)
    ml.lathe([(1.2, 0.55, 0.55, 2.5, 12.0), (4.6, 0.45, 0.45, 2.5, 12.0)], STEEL, 10)
    build_signboard_3d(pl, "GEOTHERMAL PLANT & LAVA TUBE", 14.5, 0.85, 2.75, 5.2, h=0.48,
                       bg=INK, trim=FIRE_GLOW, ink=GOLD, facing="-y")

    ob_l = pl.done(); ro_l = rpl.done(); ro_l.parent = ob_l
    avalon_paint(family(ob_l), tag="LavaTubeGeo")
    made.append(ob_l)

    # Mineral Hot Spring Pool (`WATER_SURFACE`) visibly nestled in Stone Basin above Island Deck!
    hs = build_ocean_sheet("Emberfall_HotSpringWater", coll, 5.8, 4.4, z_water=1.18, nx=14, ny=12, amp=0.030, tag="HotSpring")
    hs.location = (18.8, 3.2, 0.0)
    made.append(hs)

    # 2. EMBERFALL HARBOR FERRY PIER, RESEARCH SHIP & COASTAL VILLAGE DIVE/TAVERN SHOP (`X=+8..+24, Y=-18..-6`)
    pv = Piece("Emberfall_Harbor_And_Village", coll)
    rpv = Piece("Emberfall_Harbor_And_Village_Roof", coll)
    mv, mvr = pv.m, rpv.m
    # Wooden Ferry Jetty jutting out over `Emberfall_OceanWater` (`X=+5, Y=-24..-14`)
    mv.box(5.0, -19.5, 0.65, 3.2, 11.5, 0.18, TEAK)
    for px_p in (3.6, 6.4):
        for py_p in (-24.5, -21.0, -17.5, -14.5):
            mv.rod((px_p, py_p, -0.4), (px_p, py_p, 1.05), 0.12, CLAY, 6)
    # Moored Research Vessel (`X=+1.0, Y=-22.5`) on Ocean Sheet!
    mv.cbox(0.5, -22.5, 0.55, 8.8, 2.8, 1.35, NAVY, 0.12)
    mv.box(0.5, -22.5, 1.25, 8.4, 2.5, 0.12, TEAK)
    mv.cbox(2.2, -22.5, 2.05, 2.8, 2.1, 1.55, SNOW, 0.05)
    mv.box(2.2, -22.5, 2.25, 2.9, 1.85, 0.55, CLEAR_GLASS)
    mv.rod((-2.8, -22.5, 1.3), (-2.8, -22.5, 3.2), 0.10, ORANGE, 6)  # rear research A-frame winch crane!

    # Closed-Gable Walkable Coastal Village Dive & Expedition Supply Shop (`X=+15.5, Y=-13.5`, Avalon craft!)
    vx, vy, vl, vw, vh = 15.5, -13.5, 8.8, 7.6, 3.8
    vhl, vhw = vl * 0.5, vw * 0.5
    mv.box(vx, vy, 0.92, vl + 0.4, vw + 0.4, 0.18, STONE)
    add_wainscot_and_tile_floor(mv, vx, vy, 1.02, vl, vw, c1=BEACH, c2=CLAY, wainscot=TEAL, rail=TEAK, include_floor=False)
    add_plank_floor(mv, vx, vy, 1.02, vl, vw, c1=TEAK, c2=CLAY)
    wall_pierced(mv, (vx - vhl, vy - vhw), (vx + vhl, vy - vhw), 1.02, vh - 0.14, 0.22, CREAM,
                 [{"kind": "door", "s": -1.6, "w": 1.5, "z0": 0.0, "z1": 2.4, "hinge_open": 76.0, "door_col": TEAL},
                  {"kind": "window", "s": 1.6, "w": 2.4, "z0": 0.85, "z1": 2.45}],
                 trim_col=TEAK, glass_col=CLEAR_GLASS)
    wall_pierced(mv, (vx + vhl, vy + vhw), (vx - vhl, vy + vhw), 1.02, vh - 0.14, 0.22, CREAM,
                 [{"kind": "window", "s": 0.0, "w": 2.4, "z0": 0.9, "z1": 2.5}], trim_col=TEAK, glass_col=CLEAR_GLASS)
    wall_pierced(mv, (vx - vhl, vy + vhw), (vx - vhl, vy - vhw), 1.02, vh - 0.14, 0.22, CREAM, [], trim_col=TEAK)
    wall_pierced(mv, (vx + vhl, vy - vhw), (vx + vhl, vy + vhw), 1.02, vh - 0.14, 0.22, CREAM, [], trim_col=TEAK)
    add_flower_box(mv, vx + 1.6, vy - vhw, 1.85, w=1.8, facing="-y")
    build_awning_strip(mv, vx, vy - vhw - 0.05, 3.65, 5.2, 0.0, out=0.95, drop=0.30, c1=TEAL, c2=CREAM, rot_z=0.0)
    add_slatted_counter(mv, vx + 1.4, vy + 1.6, 1.04, length=3.2, col_body=TEAL, col_slat=TEAK, col_top=CREAM)
    add_dining_setting(mv, vx - 1.8, vy - 1.4, 1.04, w=1.8, d=1.0, cloth=CREAM)
    add_packed_bookcase(mv, vx + 3.6, vy - 1.2, 1.04, w=2.0, h=2.0, rot_z=pi * 0.5)
    add_pendant_saucer_lamp(mvr, vx, vy, 1.02 + vh - 0.08, drop=0.9, r=0.52)
    build_signboard_3d(pv, "EMBERFALL HARBOR & DIVE POST", vx, vy - vhw - 0.18, 4.35, 6.4, h=0.52,
                       bg=TEAL, trim=GOLD, ink=CREAM, facing="-y")
    add_gable_roof(mvr, mvr, vx, vy, 1.02 + vh, vl, vw, pitch_h=1.45, roof_col=ROOFGREEN, gable_col=CREAM, ridge_axis="x")

    ob_v = pv.done(); ro_v = rpv.done(); ro_v.parent = ob_v
    avalon_paint(family(ob_v), tag="HarborVillage")
    made.append(ob_v)

    # Populate Volcanologists, Chopper Pilot, Diver, Climbers & Villagers across Island Zones!
    place_cast_crowd_figures(coll, [
        (-13.5, -6.5, 3.80, -0.5, False),  # Pilot walking on Helipad
        ( -5.5, -6.2, 2.40,  0.0, False),  # Volcanologist inside HQ control room
        (-16.5,  0.8, 2.42,  pi,  False),  # Botanist inside Geodesic BioDome
        ( 14.5, 13.5, 1.70, -pi * 0.5, False), # Lava-Tube explorer on raised magma catwalk
        (  5.0, -18.0, 0.75, pi,  False),  # Ferry captain on Harbor Pier
        ( 15.5, -12.8, 1.04, 0.0, False),  # Dive shop keeper inside Coastal Post
    ], tag="Emberfall_Expedition_Figures")
    return made


def main():
    coll = fresh("EmberfallIsland_Volcano_Campus")
    c_vol = bpy.data.collections.new("Emberfall_Volcano_And_Sea")
    c_cmp = bpy.data.collections.new("Emberfall_Research_Campus")
    c_geo = bpy.data.collections.new("Emberfall_LavaTube_Harbor_Village")
    for c in (c_vol, c_cmp, c_geo):
        bpy.context.scene.collection.children.link(c)

    build_volcano_terrain_and_sea(c_vol)
    build_campus_helipad_and_chopper(c_cmp)
    build_geothermal_lavatube_and_harbor(c_geo)

    clean_export_glb(HERE / "EmberfallIsland_Volcano_Campus.glb")
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "EmberfallIsland_Volcano_Campus.blend"), compress=True)
    print(f"Exported {HERE / 'EmberfallIsland_Volcano_Campus.blend'} and .glb")

    if "--no-renders" not in sys.argv:
        from avalon1928_kit import stage, shoot
        stage(sun=(48, 8, 145), strength=3.1, sky="a9c8d8", sky_strength=0.82)
        shoot("emberfall_overview.png", (0.0, -56.0, 34.0), (0.0, 2.0, 4.5), 26, (1600, 860))
        shoot("emberfall_harbor_village.png", (28.0, -34.0, 14.5), (6.0, -14.0, 1.8), 28, (1600, 860))
        for ob in bpy.data.objects:
            if ob.name.endswith("_Roof"):
                ob.hide_render = True
        shoot("emberfall_campus_helipad.png", (-27.0, -25.0, 15.5), (-9.0, -2.5, 3.0), 28, (1600, 860))
        shoot("emberfall_lavatube_geothermal.png", (30.0, -6.0, 14.0), (15.5, 11.5, 1.5), 26, (1600, 860))


if __name__ == "__main__":
    main()
