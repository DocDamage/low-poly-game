"""Avalon-style Emberfall Island (Rebuilt to Match WorldBuilder Game Craft + Reference Screenshots):
  - Organic radial heightfield `surface()` sculpted Volcanic Island rising naturally from `Emberfall_OceanWater`
    (NO rectangular terrain boxes or smooth cones! Rugged ridged slopes `#7`, dark jagged basalt lava delta fan
    reaching the sea `#8`, emerald gullied flank, black sand beach cove `#8`, open fiery summit magma crater,
    lava fissure channels & cumulus eruption ash plume)
  - `#4` / `#7` Basalt Ridge Telemetry Pipe A-Frame Rack + Slanted Summit Shelter
  - `#15` Research Campus combining `SnowMountain/mountain.png` Curved Ribbed Glass Conservatory BioDome,
    `Avalon1928` + `SnowMountain` Half-Timbered Multi-Unit Volcanology HQ (`add_avalon_window`, `add_avalon_corner_quoins`,
    `add_avalon_dentil_cornice`, `add_timber_truss_frieze`, skyway cylinder tubes), White X-Braced Elevated Helipad
    w/ spinning Blue/White Research Helicopter, Tall Alpine Pines & Coastal Boulders
  - True Curved Sculpted Rock-Arch Lava Tube Cavern (`#11`/`#14`) bathed in molten `FIRE_GLOW`/`ORANGE` magma flow,
    amber stalactites & observation catwalk + Geothermal Plant, `Emberfall_HotSpringWater`, Timber Ferry Pier,
    Moored Research Ship, & Authentic Avalon1928 Harbor Dive Post (`1928_buildings_2.png`)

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
    TEAK, TEAL, TIRE, TRIM, Builder, Piece, add_avalon_awning_valance,
    add_avalon_corner_quoins, add_avalon_dentil_cornice, add_avalon_window,
    add_flower_box, add_gable_roof, add_pine_tree, add_slatted_counter,
    add_timber_truss_frieze, add_wainscot_and_tile_floor, avalon_paint,
    build_goosenecks, build_ocean_sheet, build_signboard_3d, clean_export_glb,
    family, fresh, furn_staircase, wall_pierced,
)
from avalon_interior_kit import (
    add_dining_setting, add_packed_bookcase, add_pendant_saucer_lamp,
    add_plank_floor, add_potted_plant, place_cast_crowd_figures,
)

HERE = wk.kit.HERE = HERE_DIR
CYAN_GLOW = "4ef0ff"


def build_sculpted_volcano_and_sea(coll):
    """Organic Multi-Ring Radial `surface()` Volcanic Island Terrain (#7/#8) + Rock Boulders & Telemetry (#4)."""
    p = Piece("Emberfall_Volcano_Island", coll)
    m = p.m

    # 1. ORGANIC VOLCANIC COASTAL MASSIF (`surface()` polar radial terrain, Z=-0.6 below sea -> +2.2 coastal shelves!)
    # Sculpt asymmetric coastline + lush green flank + jagged basalt lava-flow delta fan (#8) + South black-sand cove!
    c_rows = []
    n_rings, n_ang = 10, 28
    for ri in range(n_rings + 1):
        t = ri / n_rings
        row = []
        for ai in range(n_ang):
            a = ai * tau / n_ang
            # Coastline irregularity (lobe NE geothermal, lobe SW research plateau, inlet S cove)
            coast_r = 25.0 + 3.2 * sin(a * 2.0 + 0.6) + 2.4 * cos(a * 3.0 - 0.8) + 1.5 * sin(a * 5.0)
            rad = coast_r * (1.0 - t * 0.92)
            px = -1.0 + cos(a) * rad
            py =  3.5 + sin(a) * rad * 0.84
            # Height rises gently toward Research Bench (-X,-Y) & Geothermal Bench (+X), plunges into South Beach Cove!
            in_cove = (sin(a) < -0.55 and abs(cos(a)) < 0.55)
            bench_sw = max(0.0, (-px * 0.04) * (-py * 0.03))
            gullies = 0.25 * sin(a * 9.0 + t * 2.0) * (1.0 - t)
            pz = (-0.55 if ri == 0 else (0.14 if in_cove else (0.35 + t * 1.9 + min(1.1, bench_sw) + gullies)))
            row.append((px, py, pz))
        c_rows.append(row)
    m.surface(c_rows, OLIVE, closed=True, caps=True)

    # Dark Jagged Basalt Lava Delta Tongue + Black Sand Beach Apron (#8 left/center shore!)
    m.cbox(-9.0, -14.5, 0.22, 14.0, 6.2, 0.42, COAL, 0.20)
    m.cbox( 4.0, -15.2, 0.16, 20.0, 5.2, 0.36, COAL, 0.18)

    # 2. SCULPTED FLUTED STRATOVOLCANO CONE (`X=-4.5, Y=+14.5, base R=14 -> Crater Z=17.5`) (#7/#8/#15!)
    # Multi-ring fluted ridges & radial eroded gullies + upper dark cinder collar + glowing caldera pit!
    vx, vy = -4.5, 14.5
    v_rows = []
    vr_n, va_n = 9, 24
    for ri in range(vr_n + 1):
        t = ri / vr_n
        base_r = 13.8 * (1.0 - t * 0.78)
        zz = 1.4 + t * 16.0
        row = []
        for ai in range(va_n):
            a = ai * tau / va_n
            flute = 1.0 + 0.11 * sin(a * 8.0 + t * 1.5) + 0.06 * cos(a * 5.0 - t * 2.0)
            row.append((vx + cos(a) * base_r * flute, vy + sin(a) * base_r * flute, zz))
        v_rows.append(row)
    m.surface(v_rows, MOSS, closed=True, caps=False)
    # Upper Cinder Ash Crown Collar + Fiery Molten Caldera + Flowing Lava Ribbons (`#15`!)
    m.cone(vx, vy, 12.2, 5.6, 3.0, 5.4, COAL, n=14)
    m.disc(vx, vy, 17.4, 2.5, 0.28, FIRE_GLOW, "z", 14)
    m.rod((vx - 1.2, vy - 2.4, 16.8), (vx - 5.2, vy - 9.8, 3.2), 0.26, FIRE_GLOW, 6)
    m.rod((vx + 1.0, vy - 2.5, 16.6), (vx + 3.6, vy - 8.6, 4.2), 0.20, ORANGE, 6)
    for px_s, py_s, pz_s, pr_s, col_s in (
        (vx, vy, 18.8, 1.55, SNOW), (vx + 1.1, vy + 0.5, 20.3, 2.05, SNOW),
        (vx + 2.4, vy + 1.2, 22.0, 2.45, SLATE), (vx + 3.8, vy + 1.8, 23.2, 2.0, STONE),
    ):
        m.ball(px_s, py_s, pz_s, pr_s, col_s, 9, 6)

    # 3. RIDGE A-FRAME PIPE TELEMETRY RACK (#4!) + COASTAL RUGGED BOULDERS & TALL ALPINE PINES (#15!)
    # Sculpted basalt ridge outcrop (`X=+9.5, Y=+8.5`)
    m.cone(9.5, 8.5, 1.2, 3.8, 2.0, 3.8, SLATE, n=7)
    for leg_x in (8.6, 10.4):
        m.rod((leg_x, 7.8, 5.0), (leg_x, 8.5, 7.2), 0.055, STEEL, 5)
        m.rod((leg_x, 9.2, 5.0), (leg_x, 8.5, 7.2), 0.055, STEEL, 5)
    m.rod((8.4, 8.5, 6.4), (10.6, 8.5, 6.4), 0.05, STEEL, 5)
    m.cbox(9.0, 8.5, 6.2, 0.72, 0.25, 1.15, SNOW, 0.02)  # twin vertical telemetry panel pods (#4!)
    m.cbox(10.0, 8.5, 6.2, 0.72, 0.25, 1.15, SNOW, 0.02)
    m.rod((9.5, 8.5, 7.2), (9.5, 8.5, 8.8), 0.04, CHROME, 5)
    m.ball(9.5, 8.5, 8.9, 0.16, CYAN_GLOW, 6, 4)

    # Hexagonal Basalt Cliff Clusters (#11) + Rugged Forefront Crags & Tall Slender Pines (#15!)
    for idx_b in range(12):
        bx_c = 19.8 + (idx_b % 4) * 0.85
        by_c = -8.5 + (idx_b // 4) * 1.05
        m.cone(bx_c, by_c, 0.8, 0.50, 0.46, 2.2 + (idx_b % 4) * 1.05, COAL if idx_b % 2 == 0 else SLATE, n=6)
    for rkx, rky, rkr in ((-20.5, -13.0, 2.2), (-18.0, -14.8, 1.8), (6.5, -11.5, 1.6), (-20.0, -3.5, 2.1)):
        m.cone(rkx, rky, 0.4, rkr, rkr * 0.35, rkr * 0.9, SLATE, n=7)
    for tx, ty, tz, sc in (
        (-20.0, -10.5, 1.4, 1.7), (-21.0, 1.0, 1.6, 1.8), (-12.5, 6.5, 1.8, 1.9),
        (5.5, -6.5, 1.5, 1.6), (11.0, -5.5, 1.4, 1.7), (-16.0, 11.5, 1.8, 1.8),
    ):
        add_pine_tree(m, tx, ty, tz, scale=sc, trunk_col=TEAK, needle_col=HEDGE)

    ob_i = p.done()
    avalon_paint(family(ob_i), tag="VolcanoIsland", emissive_hexes=wk.kit.EMISSIVE + (CYAN_GLOW,))

    sea = build_ocean_sheet("Emberfall_OceanWater", coll, 68.0, 56.0, z_water=-0.05, nx=34, ny=26, amp=0.055, tag="EmberSea")
    sea.location = (0.0, 2.0, 0.0)
    return [ob_i, sea]


def build_campus_helipad_and_biodome(coll):
    """#15 + SnowMountain + Avalon1928 Research Campus: White X-Truss Helipad, Arched Conservatory, HQ & Chopper."""
    made = []

    # 1. VOLCANOLOGY OBSERVATORY HQ (Avalon1928 Brick/Cream + SnowMountain Half-Timber Frieze + Tubular Skyways!)
    ph = Piece("Emberfall_HQ_Building", coll)
    rph = Piece("Emberfall_HQ_Building_Roof", coll)
    m, mr = ph.m, rph.m
    hx, hy, hl, hw, hh = -5.5, -5.2, 9.6, 7.8, 4.2
    hhl, hhw = hl * 0.5, hw * 0.5
    m.box(hx, hy, 2.0, hl + 0.4, hw + 0.4, 0.35, STONE)
    add_wainscot_and_tile_floor(m, hx, hy, 2.18, hl, hw, c1=SNOW, c2=SLATE, wainscot=NAVY, rail=CYAN_GLOW)
    wall_pierced(m, (hx - hhl, hy - hhw), (hx + hhl, hy - hhw), 2.18, hh - 0.14, 0.24, PALE,
                 [{"kind": "door", "s": -2.0, "w": 1.6, "z0": 0.0, "z1": 2.45, "hinge_open": 78.0, "door_col": NAVY},
                  {"kind": "window", "s": 1.8, "w": 2.8, "z0": 0.85, "z1": 2.65}],
                 trim_col=CREAM, mul_col=TEAK, glass_col=GLASS)
    wall_pierced(m, (hx + hhl, hy + hhw), (hx - hhl, hy + hhw), 2.18, hh - 0.14, 0.24, PALE, [], trim_col=CREAM)
    wall_pierced(m, (hx - hhl, hy + hhw), (hx - hhl, hy - hhw), 2.18, hh - 0.14, 0.24, PALE,
                 [{"kind": "door", "s": 0.0, "w": 1.5, "z0": 0.0, "z1": 2.4, "hinge_open": 75.0, "door_col": MARIGOLD}],
                 trim_col=CREAM, mul_col=TEAK)
    wall_pierced(m, (hx + hhl, hy - hhw), (hx + hhl, hy + hhw), 2.18, hh - 0.14, 0.24, PALE,
                 [{"kind": "window", "s": 0.0, "w": 2.4, "z0": 0.9, "z1": 2.6}], trim_col=CREAM, mul_col=TEAK, glass_col=GLASS)
    add_avalon_corner_quoins(m, hx, hy, hl, hw, 2.18, 2.18 + hh - 0.2, CREAM, TEAK)
    add_timber_truss_frieze(m, hx, hy - hhw, 2.18 + hh - 0.82, hl, hw, facing="-y", timber=CLAY)  # lodge_front.png frieze!
    add_avalon_dentil_cornice(mr, hx, hy, hl, hw, 2.18 + hh + 0.08, CREAM, INK)
    build_goosenecks(m, [-3.0, 0.0, 3.0], hx, hy - hhw, 5.4, dir_y=-1.0)
    add_slatted_counter(m, hx + 1.5, hy + 1.6, 2.20, length=3.4, col_body=NAVY, col_slat=STEEL, col_top=CYAN_GLOW)
    add_packed_bookcase(m, hx + 3.2, hy - 2.6, 2.20, w=2.0, h=2.1, rot_z=pi)
    add_pendant_saucer_lamp(mr, hx, hy, 2.18 + hh - 0.08, drop=0.9, r=0.52)
    add_gable_roof(mr, mr, hx, hy, 2.18 + hh + 0.20, hl, hw, pitch_h=1.45, roof_col=ROOFGREEN, gable_col=PALE, trim_col=CREAM, ridge_axis="x")
    build_signboard_3d(ph, "VOLCANO OBSERVATORY HQ", hx, hy - hhw - 0.22, 5.55, 6.8, h=0.52,
                       bg=NAVY, trim=GOLD, ink=SNOW, facing="-y")

    # Cylindrical Tubular Airlock Corridor + Blue Supply Containers (#15!)
    m.lathe([(3.4, 0.92, 0.92, hy + hhw + 0.8, hx - 2.0), (3.4, 0.92, 0.92, hy + hhw + 3.4, hx - 2.0)], SNOW, 10)
    for cx_c in (-1.5, 1.2):
        m.cbox(cx_c, -1.2, 2.75, 2.1, 4.0, 1.75, NAVY if cx_c < 0 else TEAL, 0.04)

    # 2. WHITE DIAGONAL X-BRACED PIPE TRUSS OCTAGONAL HELIPAD (#15 Foreground Center!)
    px_h, py_h, pz_h = -15.5, -8.5, 3.85
    p_pts = [(-2.6, -2.6), (2.6, -2.6), (-2.6, 2.6), (2.6, 2.6)]
    for ax_p, ay_p in p_pts:
        m.rod((px_h + ax_p, py_h + ay_p, 1.4), (px_h + ax_p, py_h + ay_p, pz_h), 0.14, SNOW, 6)
    # Cross-braced X pipe truss struts between legs (#15!)
    for (x0, y0), (x1, y1) in ((p_pts[0], p_pts[1]), (p_pts[2], p_pts[3]), (p_pts[0], p_pts[2]), (p_pts[1], p_pts[3])):
        m.rod((px_h + x0, py_h + y0, 1.6), (px_h + x1, py_h + y1, pz_h - 0.2), 0.06, STEEL, 5)
        m.rod((px_h + x1, py_h + y1, 1.6), (px_h + x0, py_h + y0, pz_h - 0.2), 0.06, STEEL, 5)
    m.disc(px_h, py_h, pz_h, 4.3, 0.30, COAL, "z", 8)
    m.disc(px_h, py_h, pz_h + 0.16, 3.2, 0.03, SLATE, "z", 8)
    # Side perimeter safety netting aprons (#15!)
    for sa in range(8):
        ang = sa * tau / 8
        m.box(px_h + cos(ang) * 4.5, py_h + sin(ang) * 4.5, pz_h, 3.2, 0.72, 0.06, STEEL, tilt_z=ang + pi * 0.5)
    m.box(px_h - 0.85, py_h, pz_h + 0.18, 0.28, 2.2, 0.03, SNOW)
    m.box(px_h + 0.85, py_h, pz_h + 0.18, 0.28, 2.2, 0.03, SNOW)
    m.box(px_h,        py_h, pz_h + 0.18, 1.7,  0.28, 0.03, SNOW)
    for k_b in range(8):
        ba = k_b * tau / 8
        m.ball(px_h + cos(ba) * 3.85, py_h + sin(ba) * 3.85, pz_h + 0.22, 0.11, LAMPGLOW, 6, 4)
    furn_staircase(m, (px_h + 3.8, py_h + 1.5), (hx - hhl - 0.2, hy - 1.5), pz_h, 2.18, width=1.4, col_step=STEEL, col_rail=INK)

    ob_h = ph.done(); ro_h = rph.done(); ro_h.parent = ob_h
    avalon_paint(family(ob_h), tag="CampusHQ", emissive_hexes=wk.kit.EMISSIVE + (CYAN_GLOW,))
    made.append(ob_h)

    # 3. SNOWMOUNTAIN ARCHED RIBBED CONSERVATORY BIODOME (#15 Center + mountain.png Glazed Ribs!)
    pd = Piece("Emberfall_BioDome_Lab", coll)
    rpd = Piece("Emberfall_BioDome_Lab_Roof", coll)
    md, mdr = pd.m, rpd.m
    dx, dy, dz = -16.5, 2.2, 2.10
    md.disc(dx, dy, dz, 4.4, 0.30, STONE, "z", 12)
    wall_pierced(md, (dx - 3.6, dy - 2.2), (dx + 3.6, dy - 2.2), dz + 0.14, 2.4, 0.24, PALE,
                 [{"kind": "door", "s": 0.0, "w": 1.5, "z0": 0.0, "z1": 2.1, "hinge_open": 75.0, "door_col": CYAN_GLOW}],
                 trim_col=CREAM, mul_col=TEAK, glass_col=GLASS)
    md.cbox(dx, dy + 1.4, dz + 0.65, 3.6, 1.2, 1.0, TEAK, 0.03)
    md.box(dx, dy + 1.4, dz + 1.18, 3.2, 0.9, 0.14, LEAF)
    add_potted_plant(md, dx - 2.2, dy + 0.2, dz + 0.14, scale=0.95)
    # Multi-ribbed SnowMountain glazed conservatory barrel/dome roof (`*_Roof`)!
    mdr.cone(dx, dy, dz + 2.3, 4.2, 2.6, 1.5, CLEAR_GLASS, n=12)
    mdr.cone(dx, dy, dz + 3.8, 2.6, 0.5, 1.2, CLEAR_GLASS, n=12)
    mdr.band(dz + 2.32, 4.25, 4.25, 0.14, INK, dy, dx, 12)
    mdr.band(dz + 3.80, 2.64, 2.64, 0.12, INK, dy, dx, 12)
    ob_d = pd.done(); ro_d = rpd.done(); ro_d.parent = ob_d
    avalon_paint(family(ob_d), tag="BioDome", emissive_hexes=wk.kit.EMISSIVE + (CYAN_GLOW,))
    made.append(ob_d)

    # 4. ANIMATED RESEARCH HELICOPTER (`#7` Blue & White Livery + Spinning Rotors!)
    hc = Builder()
    hc.cbox(0.0, 0.0, 0.95, 1.65, 3.4, 1.25, SNOW, 0.10)
    hc.cbox(0.0, -0.35, 0.55, 1.55, 2.2, 0.45, NAVY, 0.04)
    hc.box(0.0, -1.45, 1.10, 1.42, 0.95, 0.72, GLASS)
    hc.rod((0.0, 1.4, 1.05), (0.0, 4.2, 1.35), 0.16, SNOW, 8)
    hc.box(0.0, 4.2, 1.65, 0.12, 0.55, 0.95, NAVY)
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


def build_lavatube_harbor_and_village(coll):
    """True Arched Rock Lava Tube (#11/#14), Geothermal Plant, Hot Spring & Avalon1928 Dive Post."""
    made = []

    # 1. TRUE SCULPTED ROCK ARCH LAVA TUBE CAVERN (`X=+11..+23, Y=+8..+21`) + GEOTHERMAL HOT SPRING
    pl = Piece("Emberfall_LavaTube_Geothermal", coll)
    rpl = Piece("Emberfall_LavaTube_Geothermal_Roof", coll)
    ml, mlr = pl.m, rpl.m
    ml.box(17.0, 14.5, 1.15, 11.5, 13.5, 0.30, COAL)
    ml.box(17.0, 14.5, 1.36, 5.2, 12.8, 0.16, FIRE_GLOW)     # glowing fiery magma floor channel (#14!)
    ml.box(14.5, 14.5, 1.75, 1.8, 12.2, 0.16, STEEL)         # observation steel catwalk above lava
    # Continuous Sculpted Basalt Lava Tube Rock Embankments & Seamless Vault Arch Crown (`*_Roof`, #11/#14!)
    ml.surface([
        [(11.4, y_l, 1.0), (13.2, y_l, 1.15), (13.4, y_l, 3.8), (11.2, y_l, 3.4)]
        for y_l in (8.0, 14.5, 21.0)
    ], COAL, closed=True, caps=True)
    ml.surface([
        [(20.8, y_l, 1.15), (22.8, y_l, 1.0), (22.8, y_l, 3.4), (20.6, y_l, 3.8)]
        for y_l in (8.0, 14.5, 21.0)
    ], COAL, closed=True, caps=True)
    # Seamless Arched Vault Shell (`Emberfall_LavaTube_Geothermal_Roof`) cleanly bridging rock shoulders!
    for y0_a, y1_a in ((8.0, 14.5), (14.5, 21.0)):
        arch_row0 = [(17.0 + cos(a) * 5.6, y0_a, 1.6 + sin(a) * 4.4) for a in [radians(k) for k in range(15, 166, 25)]]
        arch_row1 = [(17.0 + cos(a) * 5.6, y1_a, 1.6 + sin(a) * 4.4) for a in [radians(k) for k in range(15, 166, 25)]]
        mlr.surface([arch_row0, arch_row1], SLATE, closed=False, caps=False)
        outer_row0 = [(17.0 + cos(a) * 6.2, y0_a, 1.8 + sin(a) * 4.8) for a in [radians(k) for k in range(15, 166, 25)]]
        outer_row1 = [(17.0 + cos(a) * 6.2, y1_a, 1.8 + sin(a) * 4.8) for a in [radians(k) for k in range(15, 166, 25)]]
        mlr.surface([outer_row0, outer_row1], COAL, closed=False, caps=False)
    for sx_t, sy_t in ((16.5, 12.0), (17.5, 17.5)):
        mlr.cone(sx_t, sy_t, 4.4, 0.08, 0.42, 1.4, ORANGE, n=6)
    # Geothermal Brine Tanks & Stack (`X=+14.5, Y=+2.5`) + Hot Spring Basin
    ml.cbox(14.5, 2.5, 1.95, 4.8, 3.2, 2.4, TEAL, 0.05)
    ml.cbox(18.8, 3.2, 1.18, 6.4, 5.0, 0.30, STONE, 0.08)
    ml.box( 18.8, 3.2, 1.08, 5.8, 4.4, 0.12, NAVY)
    ml.lathe([(1.4, 0.55, 0.55, 2.5, 12.0), (4.8, 0.45, 0.45, 2.5, 12.0)], STEEL, 10)
    build_signboard_3d(pl, "GEOTHERMAL PLANT & LAVA TUBE", 14.5, 0.85, 3.05, 5.2, h=0.48,
                       bg=INK, trim=FIRE_GLOW, ink=GOLD, facing="-y")
    ob_l = pl.done(); ro_l = rpl.done(); ro_l.parent = ob_l
    avalon_paint(family(ob_l), tag="LavaTubeGeo")
    made.append(ob_l)

    hs = build_ocean_sheet("Emberfall_HotSpringWater", coll, 5.8, 4.4, z_water=1.32, nx=14, ny=12, amp=0.030, tag="HotSpring")
    hs.location = (18.8, 3.2, 0.0)
    made.append(hs)

    # 2. HARBOR FERRY PIER, RESEARCH SHIP & AUTHENTIC AVALON1928 HARBOR DIVE POST (`X=+15.5, Y=-12.5`)
    pv = Piece("Emberfall_Harbor_And_Village", coll)
    rpv = Piece("Emberfall_Harbor_And_Village_Roof", coll)
    mv, mvr = pv.m, rpv.m
    mv.box(5.0, -19.5, 0.65, 3.2, 11.5, 0.18, TEAK)
    for px_p in (3.6, 6.4):
        for py_p in (-24.5, -21.0, -17.5, -14.5):
            mv.rod((px_p, py_p, -0.4), (px_p, py_p, 1.05), 0.12, CLAY, 6)
    mv.cbox(0.5, -22.5, 0.55, 8.8, 2.8, 1.35, NAVY, 0.12)
    mv.box(0.5, -22.5, 1.25, 8.4, 2.5, 0.12, TEAK)
    mv.cbox(2.2, -22.5, 2.05, 2.8, 2.1, 1.55, SNOW, 0.05)
    mv.box(2.2, -22.5, 2.25, 2.9, 1.85, 0.55, GLASS)
    mv.rod((-2.8, -22.5, 1.3), (-2.8, -22.5, 3.2), 0.10, ORANGE, 6)

    # Avalon1928 Coastal Dive & Expedition Tavern (`1928_buildings_2.png`!)
    vx, vy, vl, vw, vh = 15.5, -12.5, 9.0, 7.6, 4.2
    vhl, vhw = vl * 0.5, vw * 0.5
    mv.box(vx, vy, 1.15, vl + 0.18, vw + 0.18, 0.34, STONE)
    add_wainscot_and_tile_floor(mv, vx, vy, 1.30, vl, vw, c1=BEACH, c2=CLAY, wainscot=TEAL, rail=TEAK, include_floor=False)
    add_plank_floor(mv, vx, vy, 1.30, vl, vw, c1=TEAK, c2=CLAY)
    wall_pierced(mv, (vx - vhl, vy - vhw), (vx + vhl, vy - vhw), 1.30, vh - 0.16, 0.24, BRICK,
                 [{"kind": "door", "s": -1.6, "w": 1.5, "z0": 0.0, "z1": 2.4, "hinge_open": 76.0, "door_col": TEAL},
                  {"kind": "window", "s": 1.6, "w": 2.4, "z0": 0.85, "z1": 2.45}],
                 trim_col=CREAM, mul_col=TEAK, glass_col=GLASS)
    wall_pierced(mv, (vx + vhl, vy + vhw), (vx - vhl, vy + vhw), 1.30, vh - 0.16, 0.24, BRICK,
                 [{"kind": "window", "s": 0.0, "w": 2.4, "z0": 0.9, "z1": 2.5}], trim_col=CREAM, mul_col=TEAK, glass_col=GLASS)
    wall_pierced(mv, (vx - vhl, vy + vhw), (vx - vhl, vy - vhw), 1.30, vh - 0.16, 0.24, BRICK, [], trim_col=CREAM)
    wall_pierced(mv, (vx + vhl, vy - vhw), (vx + vhl, vy + vhw), 1.30, vh - 0.16, 0.24, BRICK, [], trim_col=CREAM)
    add_avalon_corner_quoins(mv, vx, vy, vl, vw, 1.30, 1.30 + vh - 0.1, CREAM, TEAK)
    add_avalon_dentil_cornice(mvr, vx, vy, vl, vw, 1.30 + vh + 0.08, CREAM, INK)
    add_avalon_awning_valance(mv, vx, vy - vhw - 0.14, 3.85, 5.4, facing="-y", c1=TEAL, c2=CREAM, out=1.10)
    build_goosenecks(mv, [-2.5, 2.5], vx, vy - vhw, 4.9, dir_y=-1.0)
    add_flower_box(mv, vx + 1.6, vy - vhw, 2.05, w=1.8, facing="-y")
    add_slatted_counter(mv, vx + 1.4, vy + 1.6, 1.32, length=3.2, col_body=TEAL, col_slat=TEAK, col_top=CREAM)
    add_dining_setting(mv, vx - 1.8, vy - 1.4, 1.32, w=1.8, d=1.0, cloth=CREAM)
    add_packed_bookcase(mv, vx + 3.6, vy - 1.2, 1.32, w=2.0, h=2.0, rot_z=pi * 0.5)
    add_pendant_saucer_lamp(mvr, vx, vy, 1.30 + vh - 0.08, drop=0.9, r=0.52)
    build_signboard_3d(pv, "EMBERFALL HARBOR & DIVE POST", vx, vy - vhw - 0.22, 4.65, 6.4, h=0.52,
                       bg=NAVY, trim=GOLD, ink=CREAM, facing="-y")
    add_gable_roof(mvr, mvr, vx, vy, 1.30 + vh + 0.20, vl, vw, pitch_h=1.45, roof_col=ROOFGREEN, gable_col=BRICK, trim_col=CREAM, ridge_axis="x")

    ob_v = pv.done(); ro_v = rpv.done(); ro_v.parent = ob_v
    avalon_paint(family(ob_v), tag="HarborVillage")
    made.append(ob_v)

    place_cast_crowd_figures(coll, [
        (-13.5, -6.5, 4.00, -0.5, False),
        ( -5.5, -6.0, 2.20,  0.0, False),
        (-16.5,  0.8, 2.25,  pi,  False),
        ( 14.5, 13.5, 1.83, -pi * 0.5, False),
        (  5.0, -18.0, 0.75, pi,  False),
        ( 15.5, -11.8, 1.32, 0.0, False),
    ], tag="Emberfall_Expedition_Figures")
    return made


def main():
    coll = fresh("EmberfallIsland_Volcano_Campus")
    c_vol = bpy.data.collections.new("Emberfall_Volcano_And_Sea")
    c_cmp = bpy.data.collections.new("Emberfall_Research_Campus")
    c_geo = bpy.data.collections.new("Emberfall_LavaTube_Harbor_Village")
    for c in (c_vol, c_cmp, c_geo):
        bpy.context.scene.collection.children.link(c)

    build_sculpted_volcano_and_sea(c_vol)
    build_campus_helipad_and_biodome(c_cmp)
    build_lavatube_harbor_and_village(c_geo)

    clean_export_glb(HERE / "EmberfallIsland_Volcano_Campus.glb")
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "EmberfallIsland_Volcano_Campus.blend"), compress=True)
    print(f"Exported {HERE / 'EmberfallIsland_Volcano_Campus.blend'} and .glb")

    if "--no-renders" not in sys.argv:
        from avalon1928_kit import stage, shoot
        stage(sun=(48, 8, 145), strength=3.1, sky="a9c8d8", sky_strength=0.82)
        shoot("emberfall_overview.png", (0.0, -56.0, 34.0), (0.0, 2.0, 4.5), 26, (1600, 860))
        shoot("emberfall_harbor_village.png", (28.0, -34.0, 14.5), (6.0, -13.0, 2.0), 28, (1600, 860))
        for ob in bpy.data.objects:
            if ob.name.endswith("_Roof"):
                ob.hide_render = True
        shoot("emberfall_campus_helipad.png", (-27.0, -25.0, 15.5), (-9.0, -2.5, 3.0), 28, (1600, 860))
        shoot("emberfall_lavatube_geothermal.png", (30.0, -6.0, 14.0), (15.5, 11.5, 1.8), 26, (1600, 860))


if __name__ == "__main__":
    main()
