"""Avalon-style Floating Shantytown residents (npcs.build_npc) & harbor craft (Blender 5.3).

Outputs:
  FloatingShantytown_Residents_Craft.blend
  FloatingShantytown_Residents_Craft.glb

Layout:
  2 rows x 6 columns at (-8.5 + col * 3.4, 2.8 - row * 5.0, 0.0)
"""

import math
import sys
from math import cos, pi, radians, sin, tau
from pathlib import Path

import bpy

BLENDER_ROOT = Path(__file__).resolve().parents[1]
if str(BLENDER_ROOT) not in sys.path:
    sys.path.insert(0, str(BLENDER_ROOT))

import avalon_world_kit as wk
from avalon_world_kit import (
    AMBER, BLACK, BRICK, CANVAS, CHROME, CLAY, CLEAR_GLASS, COAL, COPPER, CREAM,
    GLASS, GLOW, GOLD, ICE, INK, IRONGREEN, JUMPSUIT, LAMPGLOW, LEAF, MARIGOLD,
    MOSS, NAVY, OCHRE, OLIVE, RED, RUST, SAFELIGHT, SAGE, SAIL, SAND, SEAL, SLATE,
    STEEL, STONE, STRAW, TEAK, TEAL, TIRE, Builder, Piece, add_avalon_wheel,
    add_fender_and_well, avalon_paint, build_avalon_npc, build_awning_strip,
    family, fresh, furn_barrel,
)

HERE = wk.kit.HERE = Path(__file__).resolve().parent


def slot_pos(idx):
    row = idx // 6
    col = idx % 6
    return (-8.5 + col * 3.4, 2.8 - row * 5.0, 0.0)


def build_dock_plinth(coll, name, x, y):
    p = Piece(name, coll); m = p.m
    for k in range(-3, 4):
        m.box(x + k * 0.28, y, 0.04, 0.24, 1.75, 0.08, TEAK if k % 2 == 0 else SAND)
    ob = p.done()
    avalon_paint([ob], tag=name)
    return ob


def build_craft_harbor_courier(coll, pos):
    """Mini Avalon MARIGOLD-style courier launch with open walk-in helm cabin & bench."""
    p = Piece("Craft_HarborLaunch_Courier", coll); m = p.m
    px, py, pz = pos
    st = [(-1.35, 0.72, 0.56), (-0.5, 0.90, 0.54), (0.5, 0.86, 0.58), (1.35, 0.08, 0.76)]
    for lo, hi, col in ((-0.25, 0.14, BRICK), (0.14, 0.88, CREAM)):
        m.surface([[(px - w * 0.82, py + y, pz + lo * h + 0.25), (px + w * 0.82, py + y, pz + lo * h + 0.25),
                    (px + w * 0.95, py + y, pz + hi * h + 0.25), (px - w * 0.95, py + y, pz + hi * h + 0.25)]
                   for y, w, h in st], col)
    m.surface([[(px - w - 0.04, py + y, pz + h + 0.20), (px + w + 0.04, py + y, pz + h + 0.20),
                (px + w + 0.04, py + y, pz + h + 0.28), (px - w - 0.04, py + y, pz + h + 0.28)]
               for y, w, h in st], TEAK)
    # Hollow pilot cab with rear doorway & canopy roof
    for s in (-1, 1):
        m.box(px + s * 0.52, py + 0.15, pz + 1.05, 0.08, 1.15, 0.68, TEAK)
        m.box(px + s * 0.54, py + 0.15, pz + 1.16, 0.04, 0.85, 0.36, CLEAR_GLASS)
        m.rod((px + s * 0.55, py - 0.85, pz + 0.80), (px + s * 0.55, py - 0.85, pz + 1.48), 0.03, CHROME, 5)
    m.box(px, py + 0.72, pz + 1.05, 1.08, 0.08, 0.68, TEAK)
    m.box(px, py + 0.74, pz + 1.16, 0.82, 0.04, 0.36, CLEAR_GLASS)
    m.cbox(px, py - 0.08, pz + 1.48, 1.28, 1.95, 0.10, CANVAS, 0.04)
    p.t.text("COURIER", px + 0.82, py - 0.3, pz + 0.56, 0.16, NAVY, "+x", fit=1.0)
    ob = p.done()
    avalon_paint(family(ob), tag="Courier")
    return ob


def build_craft_outrigger(coll, pos):
    p = Piece("Craft_Outrigger_FishingCanoe", coll); m = p.m
    px, py, pz = pos
    st = [(-1.55, 0.06, 0.22), (-0.75, 0.28, 0.04), (0.0, 0.34, 0.0), (0.75, 0.26, 0.05), (1.55, 0.06, 0.24)]
    m.surface([[(px + x, py - w, pz + 0.36 + rk), (px + x, py - w * 0.5, pz + 0.10 + rk),
                (px + x, py + w * 0.5, pz + 0.10 + rk), (px + x, py + w, pz + 0.36 + rk)]
               for x, w, rk in st], TEAK)
    m.lathe([(pz + 0.14, 0.10, 0.10, py + 1.05, px - 1.05), (pz + 0.14, 0.10, 0.10, py + 1.05, px + 1.05)], STRAW, 8)
    for sx in (-0.65, 0.65):
        m.rod((px + sx, py, pz + 0.35), (px + sx, py + 1.05, pz + 0.18), 0.04, STRAW, 6)
    ob = p.done()
    avalon_paint(family(ob), tag="Outrigger")
    return ob


def build_craft_tug(coll, pos):
    p = Piece("Craft_SteamJunk_TugSkiff", coll); m = p.m
    px, py, pz = pos
    st = [(-1.25, 0.62, 0.08), (-0.35, 0.85, 0.0), (0.55, 0.80, 0.02), (1.35, 0.10, 0.24)]
    m.surface([[(px + x, py - w, pz + 0.45 + rk), (px + x, py - w * 0.7, pz + 0.10 + rk),
                (px + x, py + w * 0.7, pz + 0.10 + rk), (px + x, py + w, pz + 0.45 + rk)]
               for x, w, rk in st], NAVY)
    m.box(px, py, pz + 0.42, 1.85, 1.25, 0.08, TEAK)
    m.lathe([(pz + 0.45, 0.28, 0.28, py, px - 0.25), (pz + 1.15, 0.28, 0.28, py, px - 0.25)], COPPER, 12)
    m.lathe([(pz + 1.15, 0.11, 0.11, py, px - 0.25), (pz + 1.88, 0.10, 0.10, py, px - 0.25)], INK, 10)
    m.band(pz + 1.68, 0.11, 0.11, 0.10, RED, py, px - 0.25, 10)
    ob = p.done()
    avalon_paint(family(ob), tag="SteamTug")
    return ob


def build_craft_pedal_market(coll, pos):
    p = Piece("Craft_PedalPaddleBoat_Market", coll); m = p.m
    px, py, pz = pos
    for sy in (-0.65, 0.65):
        m.lathe([(pz + 0.22, 0.20, 0.20, py + sy, px - 1.25), (pz + 0.22, 0.20, 0.20, py + sy, px + 1.15)], RED, 10)
    m.box(px, py, pz + 0.42, 2.25, 1.50, 0.10, TEAK)
    build_awning_strip(m, px, py + 0.68, pz + 1.55, 1.95, 0.0, out=1.35, drop=0.12, c1=RED, c2=CREAM)
    for cx_o in (-0.82, 0.82):
        for cy_o in (-0.60, 0.60):
            m.rod((px + cx_o, py + cy_o, pz + 0.46), (px + cx_o, py + cy_o, pz + 1.55), 0.03, CHROME, 5)
    m.box(px + 0.35, py, pz + 0.64, 0.55, 0.82, 0.34, STRAW)
    ob = p.done()
    avalon_paint(family(ob), tag="PedalBoat")
    return ob


def build_prop_crane_barge(coll, pos):
    p = Piece("Prop_FloatingCraneBarge_Mini", coll); m = p.m
    px, py, pz = pos
    for sx in (-0.90, 0.90):
        for sy in (-0.70, 0.70):
            furn_barrel(m, px + sx, py + sy, pz, 0.22, 0.62, OCHRE)
    m.box(px, py, pz + 0.65, 2.35, 1.75, 0.12, CLAY)
    m.cbox(px - 0.55, py, pz + 1.05, 0.82, 0.85, 0.65, BRICK, 0.05)
    m.rod((px - 0.25, py - 0.22, pz + 1.05), (px + 1.05, py, pz + 2.30), 0.055, GOLD, 6)
    m.rod((px - 0.25, py + 0.22, pz + 1.05), (px + 1.05, py, pz + 2.30), 0.055, GOLD, 6)
    m.rod((px + 1.05, py, pz + 2.30), (px + 1.05, py, pz + 1.25), 0.02, INK, 4)
    m.box(px + 1.05, py, pz + 1.02, 0.44, 0.40, 0.36, TEAK)
    ob = p.done()
    avalon_paint(family(ob), tag="CraneBarge")
    return ob


def build_prop_buoy_still(coll, pos):
    p = Piece("Prop_SolarWaterStill_And_BuoyDock", coll); m = p.m
    px, py, pz = pos
    m.box(px, py, pz + 0.25, 2.0, 1.6, 0.12, TEAK)
    b_pts = [(px - 0.6, py - 0.5, pz + 0.32), (px + 0.35, py - 0.5, pz + 0.32),
             (px + 0.35, py + 0.5, pz + 0.32), (px - 0.6, py + 0.5, pz + 0.32)]
    apex = (px - 0.12, py, pz + 1.15)
    for bp in b_pts:
        m.rod(bp, apex, 0.035, CHROME, 5)
    m.surface([[b_pts[0], b_pts[1], b_pts[2], b_pts[3]], [apex, apex, apex, apex]], CLEAR_GLASS)
    m.lathe([(pz + 0.25, 0.32, 0.32, py - 0.4, px + 0.72), (pz + 0.75, 0.26, 0.26, py - 0.4, px + 0.72)], RED, 10)
    m.rod((px + 0.72, py - 0.4, pz + 0.75), (px + 0.72, py - 0.4, pz + 1.55), 0.06, STEEL, 6)
    m.ball(px + 0.72, py - 0.4, pz + 1.64, 0.12, LAMPGLOW, 8, 5)
    ob = p.done()
    avalon_paint(family(ob), tag="StillBuoy")
    return ob


def main():
    coll = fresh("FloatingShantytown_Residents_Craft")

    # Row 1: 6 Expressive Avalon Characters on dock planks
    cast_specs = [
        ("Resident_CaptBarnacle_Elder",  "blazer",   "rainhat",   None,     "cane",    "d88e61", "ded2c4", "5684b5", MARIGOLD, CREAM,    NAVY,      {"beard": True, "stache": True}),
        ("Resident_Mina_NoodleChef",     "apron",    "bun",       None,     "coffee",  "f2b98f", "221d24", "75564b", BRICK,    CREAM,    INK,       {"smile": True}),
        ("Resident_Sparky_SalvageTinker","hivis",    "hardhat",   "wire",   "wrench",  "d88e61", "5e3a2e", "ae8050", TEAL,     GOLD,     NAVY,      {"beard": True}),
        ("Resident_Coral_KelpBotanist",  "cardigan", "sunhat",    None,     "bouquet", "bf7651", "221d24", "5f805c", LEAF,     STRAW,    NAVY,      {"smile": True}),
        ("Resident_Squeezebox_Busker",   "blazer",   "porkpie",   "round",  None,      "f2b98f", "a34a28", "5684b5", RED,      GOLD,     NAVY,      {"stache": True}),
        ("Resident_DeepDive_Hermit",     "hivis",    "beanie",    "shades", "wrench",  "ad6849", "462e27", "779997", TEAL,     GOLD,     STEEL,     {"beard": True}),
    ]
    for idx, (nid, outfit, hat, gl, prop, sk, hr, ir, ct, tr, pn, ex) in enumerate(cast_specs):
        x, y, z = slot_pos(idx)
        build_dock_plinth(coll, f"{nid}_Dock", x, y)
        build_avalon_npc(coll, nid, (x, y, 0.08), 0.0, outfit, hat, gl, prop, sk, hr, ir, ct, tr, pn, extra=ex)

    # Row 2: 6 Harbor Craft & Interactive Props
    build_craft_harbor_courier(coll, slot_pos(6))
    build_craft_outrigger(coll, slot_pos(7))
    build_craft_tug(coll, slot_pos(8))
    build_craft_pedal_market(coll, slot_pos(9))
    build_prop_crane_barge(coll, slot_pos(10))
    build_prop_buoy_still(coll, slot_pos(11))

    bpy.ops.export_scene.gltf(filepath=str(HERE / "FloatingShantytown_Residents_Craft.glb"), export_format="GLB", export_yup=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "FloatingShantytown_Residents_Craft.blend"), compress=True)
    print(f"Exported {HERE / 'FloatingShantytown_Residents_Craft.blend'} and .glb")


if __name__ == "__main__":
    main()
