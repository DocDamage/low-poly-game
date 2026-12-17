"""Avalon-style Arctic Vehicles (hollow interiors + fenders + wheels), Crew & Discoveries (Blender 5.3).

Outputs:
  ArcticStation_Vehicles_Discoveries.blend
  ArcticStation_Vehicles_Discoveries.glb

Layout:
  2 rows x 6 columns at (-8.5 + col * 3.4, 2.8 - row * 5.0, 0.0)
"""

import sys
from math import cos, pi, radians, sin, tau
from pathlib import Path

import bpy

BLENDER_ROOT = Path(__file__).resolve().parents[1]
if str(BLENDER_ROOT) not in sys.path:
    sys.path.insert(0, str(BLENDER_ROOT))

import avalon_world_kit as wk
from avalon_world_kit import (
    AMBER, BLACK, BRICK, CANVAS, CHROME, CLAY, CLEAR_GLASS, COAL, CREAM,
    GLASS, GLOW, GOLD, ICE, INK, LAMPGLOW, LEAF, MARIGOLD, NAVY, OCHRE, ORANGE,
    RED, SAFELIGHT, SAIL, SAND, SEAL, SLATE, SNOW, STEEL, STONE, TEAK, TEAL,
    TIRE, Builder, Piece, add_avalon_wheel, add_fender_and_well, avalon_paint,
    build_avalon_npc, family, fresh,
)

HERE = wk.kit.HERE = Path(__file__).resolve().parent
CYAN_GLOW = "4ef0ff"


def slot_pos(idx):
    row = idx // 6
    col = idx % 6
    return (-8.5 + col * 3.4, 2.8 - row * 5.0, 0.0)


def track_pod(p_name, coll, parent, cx, cy, z0, L, wr=0.22, n_w=3, rim=AMBER):
    """Articulated Avalon track bogie with real circular spoked wheels + cleated rubber track wrap."""
    m = Builder()
    m.cbox(0, 0, wr, L * 0.85, 0.14, wr * 0.7, STEEL, 0.03)
    m.box(0, 0, wr * 2.0 + 0.02, L * 0.88, 0.32, 0.05, TIRE)
    m.box(0, 0, 0.025, L * 0.80, 0.32, 0.05, TIRE)
    m.box(L * 0.44, 0, wr, 0.06, 0.32, wr * 1.6, TIRE, tilt_y=0.45)
    m.box(-L * 0.44, 0, wr, 0.06, 0.32, wr * 1.6, TIRE, tilt_y=-0.45)
    ob = m.build_mesh(p_name, coll)
    ob.parent = parent; ob.location = (cx, cy, z0)
    for k in range(n_w):
        lx = -L * 0.35 + k * (L * 0.70 / max(1, n_w - 1))
        w_ob = add_avalon_wheel(f"{p_name}_W{k}", coll, ob, (lx, 0.0, wr), r=wr, w=0.28, spokes=6, rim_col=rim)
        w_ob.rotation_euler.z = radians(90)
    return ob


def build_snowcat_hauler(coll, pos):
    """Avalon expedition Snowcat with contoured cab, grille, headlights, fenders, quad-tracks, V-plow & hollow rear troop bay!"""
    p = Piece("Veh_Tracked_Snowcat_Hauler", coll); m = p.m
    px, py, pz = pos
    # Frame + sloped Avalon nose + grille + chrome bumper + LAMPGLOW headlights
    m.cbox(px, py, pz + 0.56, 2.35, 1.32, 0.18, INK, 0.04)
    m.surface([[(px + x, py - 0.62, pz + 0.64), (px + x, py + 0.62, pz + 0.64),
                (px + x, py + 0.58, pz + z_h), (px + x, py - 0.58, pz + z_h)]
               for x, z_h in ((0.45, 1.25), (1.15, 1.15))], ORANGE)
    m.cbox(px + 1.18, py, pz + 0.88, 0.10, 0.82, 0.46, CHROME, 0.03)
    for ky in range(-3, 4):
        m.box(px + 1.24, py + ky * 0.10, pz + 0.88, 0.03, 0.03, 0.36, SEAL)
    for sy in (-0.52, 0.52):
        m.disc(px + 1.22, py + sy, pz + 0.88, 0.11, 0.04, LAMPGLOW, "x", 10)
        add_fender_and_well(m, px + 0.72, py + sy * 1.18, pz + 0.25, 0.48, INK, 0.40)
        add_fender_and_well(m, px - 0.72, py + sy * 1.18, pz + 0.25, 0.48, INK, 0.40)
    # Hollow Cab + Clear Windshield & Hollow Rear Troop Bay (open back showing interior seats!)
    m.cbox(px + 0.28, py, pz + 1.28, 0.72, 1.30, 0.52, ORANGE, 0.05)
    m.box(px + 0.62, py, pz + 1.32, 0.08, 1.05, 0.44, CLEAR_GLASS, tilt_y=-0.25)
    m.cbox(px + 0.10, py, pz + 1.62, 0.92, 1.32, 0.12, SNOW, 0.04)
    # Hollow rear cargo/troop shell (floor, side walls w/ windows, top roof, open rear!)
    m.box(px - 0.72, py, pz + 0.68, 1.15, 1.28, 0.08, STEEL)
    for sy in (-0.60, 0.60):
        m.box(px - 0.72, py + sy, pz + 1.14, 1.15, 0.08, 0.82, ORANGE)
        m.box(px - 0.72, py + sy * 1.02, pz + 1.22, 0.75, 0.04, 0.36, CLEAR_GLASS)
        m.box(px - 0.72, py + sy * 0.65, pz + 0.80, 0.95, 0.28, 0.14, CLAY)  # Interior troop benches!
    m.cbox(px - 0.72, py, pz + 1.60, 1.20, 1.34, 0.12, SNOW, 0.04)
    p.t.text("POLAR-1", px - 0.72, py - 0.66, pz + 0.92, 0.16, CREAM, "-y", fit=1.0)
    m.cbox(px + 0.10, py, pz + 1.72, 0.22, 0.62, 0.10, AMBER, 0.02)
    # Front V-plow blade
    m.box(px + 1.56, py - 0.40, pz + 0.36, 0.12, 0.84, 0.54, AMBER, tilt_z=-0.32)
    m.box(px + 1.56, py + 0.40, pz + 0.36, 0.12, 0.84, 0.54, AMBER, tilt_z=0.32)
    ob = p.done()
    for sx in (-0.72, 0.72):
        for sy in (-0.64, 0.64):
            track_pod(f"Snowcat_Track_{sx}_{sy}", coll, ob, px + sx, py + sy, pz, 0.98, wr=0.21, n_w=3, rim=AMBER)
    avalon_paint(family(ob), tag="Snowcat")
    return ob


def build_drill_rig(coll, pos):
    p = Piece("Veh_Mobile_IceCore_DrillRig", coll); m = p.m
    px, py, pz = pos
    m.cbox(px, py, pz + 0.55, 2.35, 1.25, 0.20, INK, 0.04)
    # Avalon beveled operator cab w/ clear windows + hollow seat inside
    m.cbox(px + 0.72, py - 0.18, pz + 0.92, 0.82, 0.82, 0.56, AMBER, 0.05)
    m.box(px + 1.12, py - 0.18, pz + 1.02, 0.06, 0.68, 0.42, CLEAR_GLASS, tilt_y=-0.2)
    m.cbox(px + 0.72, py - 0.18, pz + 1.28, 0.86, 0.86, 0.10, CREAM, 0.04)
    m.disc(px + 1.16, py - 0.42, pz + 0.78, 0.09, 0.04, LAMPGLOW, "x", 8)
    m.disc(px + 1.16, py + 0.06, pz + 0.78, 0.09, 0.04, LAMPGLOW, "x", 8)
    # Folding steel lattice drill mast
    for dy in (-0.22, 0.22):
        m.rod((px - 0.65, py + dy, pz + 0.65), (px - 0.95, py + dy, pz + 2.45), 0.05, AMBER, 6)
    m.rod((px - 0.65, py - 0.22, pz + 1.0), (px - 0.95, py + 0.22, pz + 2.2), 0.035, INK, 5)
    m.rod((px - 0.90, py, pz + 0.25), (px - 1.15, py, pz + 2.45), 0.08, CHROME, 8)
    ob = p.done()
    for sy in (-0.64, 0.64):
        track_pod(f"Drill_Track_{sy}", coll, ob, px, py + sy, pz, 2.15, wr=0.21, n_w=5, rim=GOLD)
    avalon_paint(family(ob), tag="DrillRig")
    return ob


def build_hovercraft(coll, pos):
    """Avalon hovercraft with beveled skirt, hollow patrol cab & ducted stern propellers."""
    p = Piece("Veh_Arctic_Hovercraft_Patrol", coll); m = p.m
    px, py, pz = pos
    m.cbox(px, py, pz + 0.22, 2.45, 1.48, 0.34, COAL, 0.08)
    m.cbox(px, py, pz + 0.46, 2.22, 1.32, 0.14, ORANGE, 0.05)
    # Hollow patrol cabin (clear wrap windows + open back + seat inside)
    m.box(px + 0.32, py, pz + 0.54, 1.15, 0.92, 0.06, STEEL)
    for sy in (-0.42, 0.42):
        m.box(px + 0.32, py + sy, pz + 0.84, 1.15, 0.07, 0.52, SNOW)
        m.box(px + 0.32, py + sy * 1.02, pz + 0.94, 0.85, 0.04, 0.26, CLEAR_GLASS)
    m.box(px + 0.88, py, pz + 0.86, 0.07, 0.90, 0.52, SNOW)
    m.box(px + 0.90, py, pz + 0.96, 0.04, 0.72, 0.30, CLEAR_GLASS)
    m.cbox(px + 0.32, py, pz + 1.14, 1.20, 0.96, 0.10, NAVY, 0.04)
    p.t.text("PATROL-2", px + 0.32, py - 0.68, pz + 0.46, 0.14, CREAM, "-y", fit=1.0)
    # Stern ducted shrouds
    for sy in (-0.36, 0.36):
        ring = [(px - 0.92, py + sy + 0.30 * cos(t * tau / 12), pz + 0.90 + 0.30 * sin(t * tau / 12), 0.05) for t in range(13)]
        m.strand(ring, ORANGE, 5)
        m.disc(px - 0.92, py + sy, pz + 0.90, 0.08, 0.10, STEEL, "x", 8)
    ob = p.done(); avalon_paint([ob], tag="Hovercraft")
    return ob


def build_snowmobile(coll, pos):
    p = Piece("Veh_Polar_Scout_Snowmobile", coll); m = p.m
    px, py, pz = pos
    for sy in (-0.42, 0.42):
        m.cbox(px + 0.72, py + sy, pz + 0.05, 0.92, 0.16, 0.05, TIRE, 0.02)
        m.rod((px + 0.55, py + sy, pz + 0.08), (px + 0.35, py + sy * 0.45, pz + 0.42), 0.035, CHROME, 5)
    m.cbox(px + 0.18, py, pz + 0.52, 1.15, 0.62, 0.38, ORANGE, 0.06)
    m.box(px - 0.35, py, pz + 0.64, 0.72, 0.38, 0.22, INK)
    m.box(px + 0.46, py, pz + 0.84, 0.08, 0.52, 0.34, CLEAR_GLASS, tilt_y=-0.5)
    m.disc(px + 0.76, py, pz + 0.56, 0.09, 0.04, LAMPGLOW, "x", 8)
    ob = p.done()
    track_pod("Snowmobile_Track", coll, ob, px - 0.46, py, pz, 1.05, wr=0.16, n_w=3, rim=ORANGE)
    avalon_paint(family(ob), tag="Snowmobile")
    return ob


def build_scanner_console(coll, pos):
    p = Piece("Lab_Bench_CoreScanner_Console", coll); m = p.m
    px, py, pz = pos
    for lx in (-0.82, 0.82):
        for ly in (-0.40, 0.40):
            m.rod((px + lx, py + ly, pz), (px + lx, py + ly, pz + 0.80), 0.04, INK, 6)
    m.cbox(px, py, pz + 0.82, 1.85, 0.95, 0.09, STEEL, 0.03)
    m.box(px + 0.50, py, pz + 0.46, 0.52, 0.76, 0.60, SEAL)
    ring = [(px - 0.35, py + 0.30 * cos(t * tau / 12), pz + 1.16 + 0.30 * sin(t * tau / 12), 0.05) for t in range(13)]
    m.strand(ring, CHROME, 6)
    m.lathe([(pz + 1.16, 0.11, 0.11, py, px - 0.75), (pz + 1.16, 0.11, 0.11, py, px + 0.05)], CYAN_GLOW, 10)
    m.box(px + 0.48, py - 0.15, pz + 1.14, 0.08, 0.68, 0.46, INK, tilt_z=0.2)
    m.box(px + 0.44, py - 0.15, pz + 1.14, 0.03, 0.56, 0.34, CYAN_GLOW, tilt_z=0.2)
    ob = p.done(); avalon_paint([ob], tag="Scanner", emissive_hexes=wk.kit.EMISSIVE + (CYAN_GLOW,))
    return ob


def build_gen_trailer(coll, pos):
    p = Piece("Equip_Cryo_Thermal_GeneratorPod", coll); m = p.m
    px, py, pz = pos
    m.cbox(px, py, pz + 0.38, 1.85, 1.15, 0.14, INK, 0.03)
    m.cbox(px - 0.15, py, pz + 0.82, 1.32, 0.92, 0.78, ORANGE, 0.06)
    for vz in (0.62, 0.82, 1.02):
        m.box(px - 0.15, py, pz + vz, 0.98, 0.95, 0.05, SEAL)
    m.rod((px - 0.55, py + 0.25, pz + 1.18), (px - 0.55, py + 0.25, pz + 1.78), 0.06, CHROME, 8)
    m.rod((px + 0.88, py, pz + 0.36), (px + 1.45, py, pz + 0.26), 0.04, INK, 6)
    ob = p.done()
    for s in (-1, 1):
        w_ob = add_avalon_wheel(f"Gen_W_{s}", coll, ob, (px - 0.25, py + s * 0.64, pz + 0.32), r=0.32, w=0.16, spokes=6, rim_col=AMBER)
        w_ob.rotation_euler.z = radians(90)
    avalon_paint(family(ob), tag="GenTrailer")
    return ob


def main():
    coll = fresh("ArcticStation_Vehicles_Discoveries")

    # Row 1: 6 Avalon Expedition Vehicles & Instruments
    build_snowcat_hauler(coll, slot_pos(0))
    build_drill_rig(coll, slot_pos(1))
    build_hovercraft(coll, slot_pos(2))
    build_snowmobile(coll, slot_pos(3))
    build_scanner_console(coll, slot_pos(4))
    build_gen_trailer(coll, slot_pos(5))

    # Row 2: 3 Expressive Avalon Crew + 3 Polar Discoveries
    crew = [
        ("Char_Glaciologist_DrVoss",        "blazer",  "beanie",  "round",  "book",   "f2b98f", "ded2c4", "5684b5", SNOW,   ORANGE, NAVY, {}),
        ("Char_Expedition_Mechanic_Kovacs", "hivis",   "hardhat", "wire",   "wrench", "d88e61", "462e27", "75564b", AMBER,  INK,    NAVY, {"beard": True}),
        ("Char_Security_ColdWeather_Guard", "hivis",   "cap",     "shades", None,     "ad6849", "221d24", "5f805c", SNOW,   TEAL,   STEEL, {"smile": True}),
    ]
    for idx, (nid, outfit, hat, gl, prop, sk, hr, ir, ct, tr, pn, ex) in enumerate(crew):
        x, y, z = slot_pos(6 + idx)
        p_b = Piece(f"{nid}_Pad", coll); p_b.m.lathe([(0.0, 0.98, 0.98, y, x), (0.08, 0.90, 0.90, y, x)], SNOW, 10)
        avalon_paint([p_b.done()], tag=f"{nid}_Pad")
        build_avalon_npc(coll, nid, (x, y, 0.08), 0.0, outfit, hat, gl, prop, sk, hr, ir, ct, tr, pn, extra=ex)

    # 10. Frozen Plesiosaur Fossil inside Jagged Ice Shards
    x, y, z = slot_pos(9)
    p = Piece("Discovery_Frozen_Plesiosaur_Ribs", coll); m = p.m
    m.lathe([(0.0, 1.0, 1.0, y, x), (0.08, 0.90, 0.90, y, x)], SNOW, 10)
    for sx, sy, h, r in ((-0.32, -0.15, 1.15, 0.28), (0.30, 0.16, 1.28, 0.30), (0.0, 0.26, 0.98, 0.24)):
        m.cone(x + sx, y + sy, 0.08, r, 0.04, h, ICE, n=5)
    m.rod((x - 0.55, y, 0.68), (x + 0.55, y, 0.68), 0.07, CREAM, 7)
    for rx in (-0.36, -0.14, 0.08, 0.30):
        m.rod((x + rx, y, 0.68), (x + rx, y - 0.38, 1.02), 0.04, CREAM, 5)
        m.rod((x + rx, y, 0.68), (x + rx, y + 0.38, 1.02), 0.04, CREAM, 5)
    avalon_paint([p.done()], tag="Plesiosaur")

    # 11. AlienTanks-styled Saucer Fragment
    x, y, z = slot_pos(10)
    p = Piece("Discovery_Crashed_Saucer_HullFragment", coll); m = p.m
    m.lathe([(0.0, 1.05, 1.05, y, x), (0.10, 0.95, 0.95, y, x)], SNOW, 10)
    m.box(x, y, 0.68, 1.35, 0.24, 1.25, COAL, tilt_y=0.35, tilt_z=0.2)
    m.ball(x + 0.16, y + 0.14, 0.84, 0.16, CYAN_GLOW, 8, 5)
    avalon_paint([p.done()], tag="SaucerFrag", emissive_hexes=wk.kit.EMISSIVE + (CYAN_GLOW,))

    # 12. Cryo Monolith
    x, y, z = slot_pos(11)
    p = Piece("Discovery_Bioluminescent_CryoMonolith", coll); m = p.m
    m.lathe([(0.0, 1.0, 1.0, y, x), (0.08, 0.90, 0.90, y, x)], SNOW, 10)
    m.lathe([(0.08, 0.36, 0.36, y, x), (1.72, 0.16, 0.16, y, x)], INK, 6)
    m.band(1.12, 0.56, 0.56, 0.06, CHROME, y, x, 12)
    m.ball(x, y, 1.86, 0.20, CYAN_GLOW, 8, 5)
    avalon_paint([p.done()], tag="Monolith", emissive_hexes=wk.kit.EMISSIVE + (CYAN_GLOW,))

    bpy.ops.export_scene.gltf(filepath=str(HERE / "ArcticStation_Vehicles_Discoveries.glb"), export_format="GLB", export_yup=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "ArcticStation_Vehicles_Discoveries.blend"), compress=True)
    print(f"Exported {HERE / 'ArcticStation_Vehicles_Discoveries.blend'} and .glb")


if __name__ == "__main__":
    main()
