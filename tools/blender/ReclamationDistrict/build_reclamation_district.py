"""Avalon-style The Reclamation District: Operational Waste Management, Recycling MRF, Scrapyard,
Hydraulic Car Crusher, Magnetic Crane, Terraced Landfill, Garage & Drainage Tunnel (Blender 5.3).

Built with WorldBuilder's Avalon & Story craft:
  - North-West MRF Recycling Hall (`RECLAMATION MRF CENTER` w/ removable `*_Roof` steel trusses,
    orange/green sorting towers, multi-tier sorting conveyors, safety-yellow catwalks & control booth)
  - South-West Automobile Scrapyard (`SCRAPYARD`, rows of wrecked sedans, rail spur gondolas,
    animated `Scrap_Magnetic_Crane`, animated `Scrap_Car_Crusher`, & walkable `Salvage_Marketplace`)
  - North-East Terraced Landfill Mound (bulldozer, excavator, garbage truck, circling gulls),
    `WASTE-TO-ENERGY PLANT` smokestack + turbine boiler, & `HAZMAT` drum containment yard
  - South-East `DEPOT & GARAGE` (weighbridge truck scale, garbage compactor truck, repair lift w/ cab,
    dispatch office w/ slatted counter & stairs down to flooded `Drainage_Tunnel` `WATER_SURFACE`)

Exports:
  ReclamationDistrict_Facility.blend
  ReclamationDistrict_Facility.glb
Renders:
  reclamation_overview.png
  reclamation_mrf_eyelevel.png
  reclamation_scrapyard_crusher.png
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
    TEAK, TEAL, TIRE, TRIM, Builder, Piece, add_avalon_wheel, add_gable_roof,
    add_slatted_counter, add_wainscot_and_tile_floor, avalon_paint,
    build_awning_strip, build_cornice, build_ocean_sheet, build_quoins,
    build_signboard_3d, clean_export_glb, family, fresh, furn_barrel,
    furn_desk_and_chair, furn_staircase, wall_pierced,
)
from avalon_interior_kit import (
    add_bordered_rug, add_packed_bookcase, add_pendant_saucer_lamp,
    add_plank_floor, add_potted_plant, place_cast_crowd_figures,
)

HERE = wk.kit.HERE = HERE_DIR
CYAN_GLOW = "4ef0ff"


def _add_scrap_car(m: Builder, x, y, z0, col, rot_z=0.0, flat_crushed=False):
    sz = 0.24 if flat_crushed else 0.54
    m.box(x, y, z0 + sz * 0.5 + 0.14, 3.2, 1.55, sz, col, tilt_z=rot_z)
    if not flat_crushed:
        m.box(x - 0.15 * cos(rot_z), y - 0.15 * sin(rot_z), z0 + 0.92, 1.65, 1.38, 0.48, col, tilt_z=rot_z)
        m.box(x - 0.15 * cos(rot_z), y - 0.15 * sin(rot_z), z0 + 0.94, 1.72, 1.24, 0.30, CLEAR_GLASS, tilt_z=rot_z)
    cr, sr = cos(rot_z), sin(rot_z)
    for wx in (-1.0, 1.0):
        for wy in (-0.75, 0.75):
            px, py = x + wx * cr - wy * sr, y + wx * sr + wy * cr
            m.disc(px, py, z0 + 0.24, 0.24, 0.16, TIRE, "y", 8)


def _add_garbage_truck(m: Builder, x, y, z0, cab_col=SNOW, body_col=IRONGREEN, rot_z=0.0):
    cr, sr = cos(rot_z), sin(rot_z)
    def W(lx, ly, lz):
        return (x + lx * cr - ly * sr, y + lx * sr + ly * cr, z0 + lz)
    m.box(*W(0.0, 0.0, 0.62), 6.2, 2.25, 0.26, COAL, tilt_z=rot_z)
    m.box(*W(2.1, 0.0, 1.65), 1.75, 2.15, 1.85, cab_col, tilt_z=rot_z)
    m.box(*W(2.45, 0.0, 1.95), 1.15, 1.95, 0.65, CLEAR_GLASS, tilt_z=rot_z)
    m.ball(*W(2.1, 0.0, 2.70), 0.16, MARIGOLD, 7, 4)
    m.box(*W(-1.1, 0.0, 1.85), 4.2, 2.25, 2.15, body_col, tilt_z=rot_z)
    m.box(*W(-3.3, 0.0, 1.55), 0.85, 2.10, 1.45, MARIGOLD, tilt_z=rot_z)
    for wx in (-2.4, -0.8, 2.0):
        for wy in (-1.05, 1.05):
            m.disc(*W(wx, wy, 0.44), 0.44, 0.26, TIRE, "y", 10)


def build_base_and_mrf_center(coll):
    """District Base Yard, Freight Spur, Hazmat Containment & NW Multi-Tier Recycling Hall (`#2`/`#3`/`#13`)."""
    p_yard = Piece("Rec_District_Yard", coll)
    my = p_yard.m
    # 3 Split Yard Aprons so SE Underground Drainage Pit (`X=+6..+23, Y=-24..-15`) opens cleanly down to Z=-3.2!
    my.box(-13.0, 0.0, -0.15, 26.0, 48.0, 0.30, SLATE)
    my.box( 13.0, 5.0, -0.15, 26.0, 38.0, 0.30, SLATE)
    my.box(  3.5,-19.0, -0.15,  7.0, 10.0, 0.30, SLATE)
    # Cross haul roads + Rail Freight Spur (`X=-24.5`) w/ Red Roll-Off Scrap Containers (`#1`)
    my.box(0.0, 2.0, 0.02, 50.0, 4.2, 0.04, COAL)
    my.box(0.0, -1.0, 0.02, 4.2, 44.0, 0.04, COAL)
    my.box(-23.0, 0.0, 0.04, 2.2, 45.0, 0.08, TEAK)
    for dx_r in (-0.65, 0.65):
        my.box(-23.0 + dx_r, 0.0, 0.12, 0.10, 45.0, 0.10, STEEL)
    for dy_c in (-16.5, -11.5, 14.5, 19.5):
        my.cbox(-23.0, dy_c, 0.95, 2.1, 4.2, 1.45, RUST_RED, 0.03)
    # Weighbridge Truck Scale Deck (`X=0.0, Y=-18.5`) & Guard Gatehouse
    my.box(0.0, -18.5, 0.06, 4.4, 7.2, 0.12, STEEL)
    my.box(0.0, -18.5, 0.13, 3.8, 0.35, 0.04, MARIGOLD)
    my.cbox(3.4, -18.5, 1.25, 2.1, 2.4, 2.5, CREAM, 0.03)
    my.box(3.4, -18.5, 1.65, 2.2, 2.0, 0.75, CLEAR_GLASS)
    build_signboard_3d(p_yard, "WEIGHBRIDGE #1", 3.4, -19.72, 2.75, 3.0, h=0.45,
                       bg=NAVY, trim=MARIGOLD, ink=MARIGOLD, facing="-y")

    ob_y = p_yard.done()
    avalon_paint(family(ob_y), tag="RecYard")

    # 2. NW MATERIAL RECOVERY FACILITY (`Rec_MRF_Hall` w/ `*_Roof` Steel Trusses!)
    pm = Piece("Rec_MRF_Sorting_Hall", coll)
    rpm = Piece("Rec_MRF_Sorting_Hall_Roof", coll)
    m, mr = pm.m, rpm.m
    mx, my_c, ml, mw, mh = -12.0, 14.0, 18.0, 16.0, 6.4
    hl, hw = ml * 0.5, mw * 0.5
    m.box(mx, my_c, 0.07, ml + 0.4, mw + 0.4, 0.14, STONE)
    wall_pierced(m, (mx - hl, my_c - hw), (mx + hl, my_c - hw), 0.14, mh - 0.14, 0.28, PALE,
                 [{"kind": "door", "s": -4.0, "w": 3.2, "z0": 0.0, "z1": 3.6, "hinge_open": 80.0, "door_col": MARIGOLD},
                  {"kind": "door", "s":  4.0, "w": 2.0, "z0": 0.0, "z1": 2.6, "hinge_open": 75.0, "door_col": IRONGREEN},
                  {"kind": "window", "s": 0.0, "w": 3.6, "z0": 3.4, "z1": 5.2}],
                 trim_col=IRONGREEN, mul_col=INK, glass_col=CLEAR_GLASS)
    wall_pierced(m, (mx + hl, my_c - hw), (mx + hl, my_c + hw), 0.14, mh - 0.14, 0.28, PALE,
                 [{"kind": "window", "s": 0.0, "w": 4.2, "z0": 2.8, "z1": 5.0}], trim_col=IRONGREEN, glass_col=CLEAR_GLASS)
    wall_pierced(m, (mx + hl, my_c + hw), (mx - hl, my_c + hw), 0.14, mh - 0.14, 0.28, PALE, [], trim_col=IRONGREEN)
    wall_pierced(m, (mx - hl, my_c + hw), (mx - hl, my_c - hw), 0.14, mh - 0.14, 0.28, PALE,
                 [{"kind": "door", "s": 0.0, "w": 2.8, "z0": 0.0, "z1": 3.4, "hinge_open": 75.0, "door_col": STEEL}],
                 trim_col=IRONGREEN, glass_col=CLEAR_GLASS)
    build_signboard_3d(pm, "RECLAMATION MRF SORTING HALL", mx, my_c - hw - 0.18, 5.4, 11.5, h=0.68,
                       bg=IRONGREEN, trim=MARIGOLD, ink=CREAM, facing="-y")

    # Iconic Green & Orange Sorting Towers + Inclined Multi-Tier Sorting Conveyors (`#2`/`#3`/`#13`)!
    for sx_t in (mx - 4.2, mx + 2.0):
        m.cbox(sx_t, my_c + 2.8, 2.25, 3.6, 3.2, 4.1, IRONGREEN, 0.05)
        m.cbox(sx_t, my_c + 2.8, 4.55, 3.2, 2.8, 1.35, ORANGE, 0.04)  # top orange hopper module!
        m.rod((sx_t, my_c + 4.2, 5.2), (sx_t, my_c + 5.8, 5.8), 0.28, STEEL, 8)  # cyclone vent duct
        m.disc(sx_t + 0.6, my_c + 4.8, 3.4, 0.85, 2.2, COAL, "y", 10)  # rotary trommel drum
    # Long Inclined Feed Conveyor (`z=0.6 -> 4.6`) & Horizontal Manual Picking Belt (`z=1.35`) w/ Sorted Piles!
    m.box(mx - 1.0, my_c - 2.6, 1.35, 13.5, 1.25, 0.28, NAVY)
    for px_s, bcol in ((-5.5, SNOW), (-3.0, CYAN_GLOW), (-0.5, MARIGOLD), (2.0, BRICK), (4.5, LEAF)):
        m.cbox(mx - 1.0 + px_s, my_c - 2.6, 1.64, 0.95, 0.72, 0.34, bcol, 0.04)  # waste bales/parcels on belt
    for kx_i in (mx - 4.2, mx + 2.0):
        m.box(kx_i, my_c - 0.1, 2.95, 1.25, 4.8, 0.28, ORANGE, tilt_x=radians(36))
    # Safety-Yellow Elevated Catwalk & Guardrails (`#3`) + Elevated Air-Conditioned Control Cabin!
    m.box(mx - 1.0, my_c - 0.9, 1.85, 12.8, 1.15, 0.12, MARIGOLD)
    m.rod((mx - 7.2, my_c - 1.4, 2.75), (mx + 5.2, my_c - 1.4, 2.75), 0.035, GOLD, 5)
    m.cbox(mx + 6.4, my_c - 3.6, 2.25, 3.0, 2.8, 2.4, CREAM, 0.03)
    m.box(mx + 6.4, my_c - 3.6, 2.45, 3.06, 2.2, 0.85, CLEAR_GLASS)
    m.box(mx + 6.4, my_c - 5.1, 2.05, 0.75, 0.35, 0.55, STEEL)  # wall AC condenser unit!
    add_slatted_counter(m, mx + 6.4, my_c - 3.4, 1.15, length=1.8, col_body=NAVY, col_slat=STEEL, col_top=CYAN_GLOW)
    # Industrial Gable Roof (`*_Roof`) w/ I-beam Trusses!
    add_gable_roof(mr, mr, mx, my_c, mh, ml, mw, pitch_h=2.0, roof_col=SLATE, gable_col=PALE, ridge_axis="x")
    for trx in (mx - 5.5, mx, mx + 5.5):
        mr.box(trx, my_c, mh - 0.1, 0.25, mw - 0.4, 0.35, RUST_RED)

    ob_m = pm.done(); ro_m = rpm.done(); ro_m.parent = ob_m
    avalon_paint(family(ob_m), tag="MRF", emissive_hexes=wk.kit.EMISSIVE + (CYAN_GLOW,))
    return [ob_y, ob_m]


def build_scrapyard_and_crusher(coll):
    """SW Scrapyard Grid, Animated Yellow Magnetic Crane, Animated Car Crusher & Salvage Market (`#1`/`#5`/`#6`)."""
    made = []

    # 1. SCRAPYARD LOT + SALVAGE & E-WASTE MARKETPLACE
    ps = Piece("Rec_Scrapyard_And_Salvage", coll)
    rps = Piece("Rec_Scrapyard_Marketplace_Roof", coll)
    m, mr = ps.m, rps.m

    # Grid of Derelict Multi-Color Cars (`#6`) + Shredded Metal Cone Piles + Crushed Car Bales Stack
    for cx_s, cy_s, c_car, rot in (
        (-19.5, -3.5, RED, 0.05), (-19.5, -6.5, NAVY, -0.04), (-19.5, -9.5, GOLD, 0.08),
        (-15.5, -3.5, TEAL, -0.05), (-15.5, -6.5, CREAM, 0.04), (-15.5, -9.5, OLIVE, -0.06),
        (-11.5, -3.5, BRICK, 0.02), (-11.5, -6.5, SLATE, 0.0),
    ):
        _add_scrap_car(m, cx_s, cy_s, 0.02, c_car, rot)
    for bkx_i, bky_i, c_b in ((-7.5, -10.5, STEEL), (-7.5, -8.5, BRICK), (-7.5, -6.5, NAVY)):
        m.cbox(bkx_i, bky_i, 0.45, 1.9, 1.4, 0.65, c_b, 0.04)  # cubed baled scrap blocks!
    m.cone(-14.5, -13.5, 0.0, 2.8, 0.4, 2.4, STEEL, n=8)    # shredded scrap metal mound

    # Static Lower Crusher Bed & Hydraulic Framing (`Rec_Scrapyard_And_Salvage`)
    cx_cr, cy_cr = -9.5, -4.5
    m.cbox(cx_cr, cy_cr, 0.45, 4.4, 2.4, 0.85, STEEL, 0.04)
    _add_scrap_car(m, cx_cr, cy_cr, 0.78, SAIL, 0.0, flat_crushed=True)  # sedan being compressed!
    for gx_c in (-1.9, 1.9):
        for gy_c in (-1.0, 1.0):
            m.box(cx_cr + gx_c, cy_cr + gy_c, 1.85, 0.28, 0.28, 3.2, ORANGE)
    m.cbox(cx_cr, cy_cr, 3.55, 4.3, 2.3, 0.45, COAL, 0.03)
    m.rod((cx_cr, cy_cr, 3.55), (cx_cr, cy_cr, 4.55), 0.26, CHROME, 8)  # top hydraulic ram cylinder!

    # Walkable Salvage & E-Waste Marketplace (`X=-16.5, Y=-18.0`, hollow w/ `*_Roof`!)
    sx, sy, sl, sw, sh = -15.0, -17.8, 10.2, 7.6, 3.9
    shl, shw = sl * 0.5, sw * 0.5
    m.box(sx, sy, 0.07, sl + 0.4, sw + 0.4, 0.14, STONE)
    add_wainscot_and_tile_floor(m, sx, sy, 0.14, sl, sw, c1=PALE, c2=BEACH, wainscot=NAVY, rail=TEAK, include_floor=False)
    add_plank_floor(m, sx, sy, 0.14, sl, sw, c1=TEAK, c2=CLAY)
    wall_pierced(m, (sx - shl, sy + shw), (sx + shl, sy + shw), 0.14, sh - 0.14, 0.24, BRICK,
                 [{"kind": "door", "s": -1.8, "w": 1.8, "z0": 0.0, "z1": 2.55, "hinge_open": 78.0, "door_col": TEAK},
                  {"kind": "window", "s": 2.0, "w": 3.0, "z0": 0.9, "z1": 2.6}], trim_col=CREAM, glass_col=CLEAR_GLASS)
    wall_pierced(m, (sx + shl, sy - shw), (sx - shl, sy - shw), 0.14, sh - 0.14, 0.24, BRICK, [], trim_col=CREAM)
    wall_pierced(m, (sx - shl, sy - shw), (sx - shl, sy + shw), 0.14, sh - 0.14, 0.24, BRICK, [], trim_col=CREAM)
    wall_pierced(m, (sx + shl, sy + shw), (sx + shl, sy - shw), 0.14, sh - 0.14, 0.24, BRICK,
                 [{"kind": "window", "s": 0.0, "w": 2.4, "z0": 0.9, "z1": 2.6}], trim_col=CREAM, glass_col=CLEAR_GLASS)
    add_slatted_counter(m, sx - 1.4, sy - 1.8, 0.16, length=3.4, col_body=NAVY, col_slat=TEAK, col_top=CREAM, rot_z=pi)
    add_packed_bookcase(m, sx + 2.4, sy - 2.6, 0.16, w=2.4, h=2.2, rot_z=pi)  # salvaged monitors, arcade parts & electronics!
    m.cbox(sx + 2.6, sy + 0.6, 0.92, 0.78, 0.78, 1.65, PLUM, 0.03)  # salvaged CRT arcade cabinet for sale!
    m.box(sx + 2.6, sy + 0.20, 1.25, 0.56, 0.04, 0.44, CYAN_GLOW)
    for tx_t in (-3.6, -2.6):
        m.disc(sx + tx_t, sy - 2.2, 0.55, 0.38, 0.22, TIRE, "y", 10)  # spare tires
    add_pendant_saucer_lamp(mr, sx, sy, sh - 0.06, drop=0.9, r=0.52)
    build_signboard_3d(ps, "SALVAGE & E-WASTE DEPOT", sx, sy + shw + 0.16, 3.35, 6.8, h=0.55,
                       bg=NAVY, trim=GOLD, ink=CREAM, facing="+y")
    add_gable_roof(mr, mr, sx, sy, sh, sl, sw, pitch_h=1.35, roof_col=ROOFGREEN, gable_col=BRICK, ridge_axis="x")

    ob_s = ps.done(); ro_s = rps.done(); ro_s.parent = ob_s
    avalon_paint(family(ob_s), tag="ScrapAndSalvage", emissive_hexes=wk.kit.EMISSIVE + (CYAN_GLOW,))
    made.append(ob_s)

    # 2. ANIMATED HYDRAULIC CAR CRUSHER PLATEN (`Scrap_Crusher_Platen`, vertical press `frames 1..160`)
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

    # 3. TOWERING ANIMATED MAGNETIC GRAPPLE CRANE (`Scrap_Magnetic_Crane`, `#1`/`#5`, rotating boom!)
    cb = Builder()
    cb.cone(0.0, 0.0, 0.0, 1.35, 1.05, 1.25, COAL, n=10)
    cb.lathe([(1.25, 0.92, 0.92, 0.0, 0.0), (4.1, 0.78, 0.78, 0.0, 0.0)], MARIGOLD, 10)
    ped = cb.build_mesh("Scrap_Crane_Pedestal", coll)
    ped.location = (-13.5, -1.5, 0.0)
    avalon_paint([ped], tag="CranePed")

    ca = Builder()
    ca.cbox(0.0, 0.0, 0.95, 2.6, 2.1, 1.55, MARIGOLD, 0.05)  # operator turret + cab
    ca.box(1.1, 0.65, 1.15, 0.95, 0.95, 1.25, CLEAR_GLASS)
    ca.rod((0.4, 0.0, 1.2), (3.8, 0.0, 4.6), 0.24, MARIGOLD, 8)   # main boom
    ca.rod((3.8, 0.0, 4.6), (6.8, 0.0, 2.8), 0.18, MARIGOLD, 8)   # stick jib
    ca.rod((6.8, 0.0, 2.8), (6.8, 0.0, 1.15), 0.05, STEEL, 6)
    ca.disc(6.8, 0.0, 1.05, 0.95, 0.24, COAL, "z", 12)            # electromagnetic pickup pad!
    ca.box(6.8, 0.0, 0.72, 2.4, 1.25, 0.42, BRICK)                # suspended car hulk on magnet!
    arm = ca.build_mesh("Scrap_Magnetic_Crane", coll)
    arm.parent = ped
    arm.location = (0.0, 0.0, 4.1)
    avalon_paint([arm], tag="CraneArm")
    for fr, rz in ((1, radians(-35)), (80, radians(45)), (160, radians(-35))):
        arm.rotation_euler = (0.0, 0.0, rz)
        arm.keyframe_insert(data_path="rotation_euler", frame=fr)
    made.extend([ped, arm])
    return made


def build_landfill_wte_depot_and_drain(coll):
    """NE Terraced Landfill + WTE Power Plant + Hazmat & SE Garage, Depot Trucks & Underground Drain (`WATER_SURFACE`)."""
    made = []

    # 1. NE TERRACED LANDFILL MOUND, WTE PLANT & HAZMAT CONTAINMENT (`X=+4..+24, Y=+4..+22`)
    pl = Piece("Rec_Landfill_And_WTE", coll)
    ml = pl.m
    # Stepped Terraced Landfill Tiers (`#2` bottom-right!)
    ml.cbox(15.5, 16.5, 1.1, 14.0, 10.5, 2.2, CLAY, 0.45)
    ml.cbox(16.0, 17.0, 2.8, 10.2, 7.6, 1.8, SAND, 0.35)
    ml.cbox(16.5, 17.5, 4.2, 6.4, 4.8, 1.4, COAL, 0.25)
    for tx, ty, tz, tc in (
        (11.5, 14.5, 2.3, TEAL), (13.8, 15.0, 3.8, RED), (17.5, 15.8, 5.0, MARIGOLD),
        (19.2, 16.5, 3.8, NAVY), (14.5, 18.2, 5.0, SNOW), (12.2, 17.0, 2.3, ORANGE),
    ):
        ml.cbox(tx, ty, tz, 0.95, 0.72, 0.48, tc, 0.08)
    # Landfill Bulldozer + Teal Excavator + Creeping Gulls (`#10`/`#11`)
    ml.cbox(15.5, 16.2, 5.35, 2.2, 1.55, 1.15, MARIGOLD, 0.04)
    ml.box(16.9, 16.2, 5.20, 0.45, 2.25, 0.85, COAL)  # dozer blade
    ml.box(15.5, 15.35, 5.05, 2.1, 0.38, 0.52, INK)
    ml.box(15.5, 17.05, 5.05, 2.1, 0.38, 0.52, INK)
    for gx, gy, gz in ((14.0, 15.0, 7.5), (16.8, 17.5, 8.2), (18.5, 15.5, 7.8)):
        ml.box(gx - 0.18, gy, gz, 0.38, 0.10, 0.05, SNOW, tilt_y=0.35)
        ml.box(gx + 0.18, gy, gz, 0.38, 0.10, 0.05, SNOW, tilt_y=-0.35)

    # Waste-to-Energy Turbine House & Twin Smokestacks (`X=+6.0, Y=+16.5`) + Hazmat Drum Yard (`X=+6.5, Y=+8.5`)
    ml.cbox(5.8, 16.5, 2.6, 5.8, 7.2, 5.2, STEEL, 0.05)
    ml.lathe([(5.2, 0.65, 0.65, 16.5, 5.8), (9.8, 0.45, 0.45, 16.5, 5.8)], BRICK, 12)
    ml.band(9.2, 0.48, 0.48, 0.35, MARIGOLD, 16.5, 5.8, 12)
    build_signboard_3d(pl, "WASTE-TO-ENERGY PLANT", 5.8, 12.8, 4.4, 5.2, h=0.48, bg=INK, trim=MARIGOLD, ink=LAMPGLOW, facing="-y")
    for dx_h in (4.5, 6.0, 7.5):
        for dy_h in (7.5, 9.2):
            furn_barrel(ml, dx_h, dy_h, 0.02, r=0.30, h=0.84, col=MARIGOLD if (int(dx_h + dy_h) % 2 == 0) else INK)

    ob_l = pl.done()
    avalon_paint(family(ob_l), tag="LandfillWTE")
    made.append(ob_l)

    # 2. SE MUNICIPAL COLLECTION DEPOT, MAINTENANCE GARAGE & UNDERGROUND DRAINAGE TUNNEL (`Z=-3.2`)
    pg = Piece("Rec_Collection_Depot_Garage", coll)
    rpg = Piece("Rec_Collection_Depot_Garage_Roof", coll)
    mg, mgr = pg.m, rpg.m
    gx, gy, gl, gw, gh = 13.0, -9.5, 14.0, 10.5, 4.6
    ghl, ghw = gl * 0.5, gw * 0.5
    mg.box(gx, gy, 0.07, gl + 0.4, gw + 0.4, 0.14, STONE)
    add_wainscot_and_tile_floor(mg, gx, gy, 0.14, gl, gw, c1=PALE, c2=SLATE, wainscot=NAVY, rail=MARIGOLD)
    wall_pierced(mg, (gx - ghl, gy + ghw), (gx + ghl, gy + ghw), 0.14, gh - 0.14, 0.26, CREAM,
                 [{"kind": "door", "s": -3.2, "w": 3.4, "z0": 0.0, "z1": 3.6, "hinge_open": 78.0, "door_col": MARIGOLD},
                  {"kind": "door", "s":  3.2, "w": 2.2, "z0": 0.0, "z1": 2.8, "hinge_open": 75.0, "door_col": NAVY}],
                 trim_col=NAVY, glass_col=CLEAR_GLASS)
    wall_pierced(mg, (gx + ghl, gy - ghw), (gx - ghl, gy - ghw), 0.14, gh - 0.14, 0.26, CREAM,
                 [{"kind": "window", "s": 0.0, "w": 3.4, "z0": 1.0, "z1": 2.8}], trim_col=NAVY, glass_col=CLEAR_GLASS)
    wall_pierced(mg, (gx - ghl, gy - ghw), (gx - ghl, gy + ghw), 0.14, gh - 0.14, 0.26, CREAM, [], trim_col=NAVY)
    wall_pierced(mg, (gx + ghl, gy + ghw), (gx + ghl, gy - ghw), 0.14, gh - 0.14, 0.26, CREAM, [], trim_col=NAVY)
    # 2-Post Hydraulic Truck Lift raising a Municipal Utility Van + Tool Bench + Slatted Dispatcher Counter!
    for lx_p in (gx - 4.8, gx - 2.2):
        mg.box(lx_p, gy - 0.6, 1.45, 0.28, 0.28, 2.7, RED)
    mg.box(gx - 3.5, gy - 0.6, 1.45, 2.8, 0.24, 0.14, COAL)
    _add_scrap_car(mg, gx - 3.5, gy - 0.6, 1.50, TEAL, 0.0)
    add_slatted_counter(mg, gx + 3.2, gy - 1.5, 0.16, length=3.4, col_body=NAVY, col_slat=MARIGOLD, col_top=CREAM, rot_z=0.0)
    add_packed_bookcase(mg, gx + 4.8, gy - 4.2, 0.16, w=2.2, h=2.1, rot_z=pi)
    add_pendant_saucer_lamp(mgr, gx, gy, gh - 0.08, drop=0.95, r=0.52)
    build_signboard_3d(pg, "MUNICIPAL GARAGE & DISPATCH", gx, gy + ghw + 0.16, 4.1, 8.2, h=0.58,
                       bg=NAVY, trim=MARIGOLD, ink=CREAM, facing="+y")
    add_gable_roof(mgr, mgr, gx, gy, gh, gl, gw, pitch_h=1.5, roof_col=ROOFGREEN, gable_col=CREAM, ridge_axis="x")
    # Parked Green Compactor Garbage Truck outside Depot Bay
    _add_garbage_truck(mg, 9.0, -0.5, 0.02, cab_col=SNOW, body_col=IRONGREEN, rot_z=pi * 0.5)

    ob_g = pg.done(); ro_g = rpg.done(); ro_g.parent = ob_g
    avalon_paint(family(ob_g), tag="DepotGarage")
    made.append(ob_g)

    # 3. UNDERGROUND DRAINAGE & SERVICE TUNNEL (`X=+6.5..+24.5, Y=-24..-14, Z=-3.2`) w/ Concrete Retaining Walls & `WATER_SURFACE`!
    pd = Piece("Rec_Underground_Drainage_Tunnel", coll)
    md = pd.m
    furn_staircase(md, (21.5, -14.2), (21.5, -19.5), 0.02, -3.2, width=1.9, col_step=STEEL, col_rail=MARIGOLD)
    md.box(15.5, -19.0, -3.35, 18.0, 10.0, 0.30, COAL)   # full sunken pit floor (zero sky gap!)
    md.box(15.5, -14.2, -1.65, 18.0, 0.40, 3.4, SLATE)   # North retaining wall flush with Garage yard
    md.box( 6.8, -19.0, -1.65, 0.40, 10.0, 3.4, SLATE)   # West retaining wall flush with Weighbridge yard
    md.box(24.3, -19.0, -1.65, 0.40, 10.0, 3.4, SLATE)   # East retaining wall
    md.box(15.5, -23.8, -1.65, 18.0, 0.40, 3.4, SLATE)   # South parapet wall
    for px_d in (9.5, 13.0, 16.5):
        md.rod((px_d, -23.3, -2.2), (px_d, -23.3, -0.6), 0.16, RUST_RED, 8)
        md.disc(px_d, -23.05, -1.4, 0.28, 0.06, MARIGOLD, "y", 10)
    md.box(14.5, -19.0, -3.05, 14.0, 1.4, 0.16, STEEL)   # dry service catwalk over drain water
    ob_d = pd.done()
    avalon_paint(family(ob_d), tag="DrainTunnel")
    made.append(ob_d)

    dw = build_ocean_sheet("Reclamation_DrainWater", coll, 17.0, 8.8, z_water=-3.05, nx=18, ny=10, amp=0.028, tag="DrainWater")
    dw.location = (15.5, -19.0, 0.0)
    made.append(dw)

    # Populate Hi-Vis Sorters, Salvagers, Crane Techs, Mechanics & Dispatchers!
    place_cast_crowd_figures(coll, [
        (-13.0, 13.1, 1.92, pi, False),     # MRF sorters on yellow catwalk
        ( -9.5, 13.1, 1.92, pi, False),
        (-14.5, -19.0, 0.18, 0.0, False),   # Salvage shop clerk behind counter
        ( 16.2, -11.0, 0.18, pi, False),    # Depot dispatcher behind counter
        (  6.5, -18.5, 0.02, -0.4, False),  # Weighbridge guard
        ( 12.5, -19.0, -2.95, pi, False),   # Underground drain tech inspecting valves
    ], tag="Reclamation_Crowd_Figures")
    return made


def main():
    coll = fresh("ReclamationDistrict_Facility")
    c_mrf = bpy.data.collections.new("Reclamation_Yard_And_MRF")
    c_scr = bpy.data.collections.new("Reclamation_Scrapyard_Machinery")
    c_lnd = bpy.data.collections.new("Reclamation_Landfill_And_Depot")
    for c in (c_mrf, c_scr, c_lnd):
        bpy.context.scene.collection.children.link(c)

    build_base_and_mrf_center(c_mrf)
    build_scrapyard_and_crusher(c_scr)
    build_landfill_wte_depot_and_drain(c_lnd)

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
            if ob.name.endswith("_Roof"):
                ob.hide_render = True
        shoot("reclamation_mrf_eyelevel.png", (-20.0, 1.5, 9.5), (-10.5, 14.0, 2.2), 26, (1600, 860))
        shoot("reclamation_landfill_garage.png", (30.0, -30.0, 15.5), (13.0, -4.0, 0.5), 28, (1600, 860))


if __name__ == "__main__":
    main()
