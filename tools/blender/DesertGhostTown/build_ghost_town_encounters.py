"""Avalon-style Desert Ghost Town encounters cast, hollow stagecoach & props (Blender 5.3).

Outputs:
  DesertGhostTown_Encounters_Cast.blend
  DesertGhostTown_Encounters_Cast.glb

Layout:
  2 rows x 6 columns at (-8.25 + col * 3.3, 2.5 - row * 4.8, 0.0)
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
    GLASS, GLOW, GOLD, ICE, INK, IRONGREEN, LAMPGLOW, LEAF, MARIGOLD, NAVY,
    OCHRE, PLUM, RED, RUST, SAFELIGHT, SAIL, SAND, SEAL, SLATE, STEEL, STONE,
    STRAW, TEAK, TEAL, TIRE, Builder, Piece, add_avalon_wheel, avalon_paint,
    build_avalon_npc, family, fresh, furn_barrel,
)

HERE = wk.kit.HERE = Path(__file__).resolve().parent


def slot_pos(idx):
    row = idx // 6
    col = idx % 6
    return (-8.25 + col * 3.3, 2.5 - row * 4.8, 0.0)


def sand_plinth(coll, name, x, y):
    p = Piece(name, coll)
    p.m.lathe([(0.0, 1.0, 1.0, y, x), (0.08, 0.92, 0.92, y, x)], SAND, 10)
    ob = p.done(); avalon_paint([ob], tag=name)
    return ob


def build_stagecoach(coll, pos):
    """Hollow walk-in / open-door Concord Stagecoach with Avalon spoked wheels."""
    p = Piece("Prop_Broken_Stagecoach", coll); m = p.m
    px, py, pz = pos
    # Hollow coach body with open doorway on +X side & interior velvet seats
    m.box(px, py, pz + 0.45, 1.25, 1.75, 0.10, TEAK)
    m.box(px, py + 0.85, pz + 0.98, 1.25, 0.08, 0.98, RED)
    m.box(px, py - 0.85, pz + 0.98, 1.25, 0.08, 0.98, RED)
    m.box(px - 0.60, py, pz + 0.98, 0.08, 1.70, 0.98, RED)
    m.box(px + 0.60, py - 0.55, pz + 0.98, 0.08, 0.60, 0.98, RED)  # Doorway opening on +X!
    m.box(px + 0.60, py + 0.55, pz + 0.98, 0.08, 0.60, 0.98, RED)
    m.box(px + 0.82, py + 0.25, pz + 0.98, 0.06, 0.55, 0.88, RED, tilt_z=radians(-55))  # Open coach door
    m.box(px, py - 0.58, pz + 0.68, 1.05, 0.42, 0.18, CLAY)  # Interior rear bench
    m.box(px, py + 0.58, pz + 0.68, 1.05, 0.42, 0.18, CLAY)  # Interior front bench
    m.cbox(px, py, pz + 1.54, 1.32, 1.82, 0.14, INK, 0.05)
    p.t.text("STAGE", px - 0.66, py, pz + 1.05, 0.22, GOLD, "-x", fit=1.1)
    ob = p.done()
    for tag, wx, wy, wz, rx_t in (("FL", px - 0.72, py + 0.62, pz + 0.38, 0.0),
                                  ("RL", px - 0.72, py - 0.62, pz + 0.44, 0.0),
                                  ("FR", px + 0.72, py + 0.62, pz + 0.38, 0.0),
                                  ("RR", px + 0.72, py - 0.62, pz + 0.44, 0.28)):  # One wheel skewed off axle
        add_avalon_wheel(f"Stage_W_{tag}", coll, ob, (wx, wy, wz), r=0.40, w=0.14, spokes=10, rim_col=GOLD, wood=True).rotation_euler.x = rx_t
    avalon_paint(family(ob), tag="Stagecoach")
    return ob


def main():
    coll = fresh("DesertGhostTown_Encounters_Cast")

    # Row 1: 6 Expressive Avalon Cast (Spectral ghosts in glowing cyan/ice skin & western outfits!)
    cast_specs = [
        ("Char_Spectral_Sheriff_Wraith",   "blazer",   "ranger",  None,     None,      "9ee8e4", "67b8b8", "4ef0ff", TEAL,     GOLD,  INK,   {"stache": True, "smile": True}),
        ("Char_Prospector_Ghost_Clem",     "apron",    "hardhat", None,     "wrench",  "9ee8e4", "e0f2f2", "4ef0ff", CLAY,     LAMPGLOW, NAVY, {"beard": True}),
        ("Char_Outlaw_Skeleton_Bandit",    "casual",   "ranger",  "shades", None,      "efeae0", "221d24", "ff4438", BRICK,    GOLD,  INK,   {"scarf": True}),
        ("Char_Saloon_Barkeep_Living",     "apron",    "newsboy", None,     "shaker",  "d88e61", "462e27", "ae8050", CREAM,    GOLD,  INK,   {"stache": True, "smile": True}),
        ("Char_Railroad_Conductor_Spirit", "blazer",   "cap",     "round",  "coffee",  "9ee8e4", "ded2c4", "4ef0ff", NAVY,     GOLD,  NAVY,  {"stache": True}),
        ("Char_Banshee_SaloonSinger",      "cardigan", "sunhat",  None,     "bouquet", "9ee8e4", "5e3a66", "4ef0ff", PLUM,     GOLD,  PLUM,  {"smile": True}),
    ]
    for idx, (nid, outfit, hat, gl, prop, sk, hr, ir, ct, tr, pn, ex) in enumerate(cast_specs):
        x, y, z = slot_pos(idx)
        sand_plinth(coll, f"{nid}_Base", x, y)
        build_avalon_npc(coll, nid, (x, y, 0.08), 0.0, outfit, hat, gl, prop, sk, hr, ir, ct, tr, pn, extra=ex)

    # Row 2: 6 Western Props & Hollow Stagecoach
    # 7. Haunted Player Piano
    x, y, z = slot_pos(6); sand_plinth(coll, "Piano_Base", x, y)
    p = Piece("Prop_Haunted_PlayerPiano", coll); m = p.m
    m.cbox(x, y - 0.14, 0.72, 1.38, 0.48, 1.28, CLAY, 0.05)
    m.box(x, y + 0.22, 0.78, 1.30, 0.34, 0.12, TEAK)
    m.box(x, y + 0.24, 0.87, 1.18, 0.22, 0.05, CREAM)
    for ki in range(-5, 6):
        m.box(x + ki * 0.10, y + 0.20, 0.91, 0.04, 0.12, 0.04, INK)
    m.rod((x, y + 0.62, 0.08), (x, y + 0.62, 0.50), 0.06, INK, 6)
    m.disc(x, y + 0.62, 0.52, 0.22, 0.06, RED, "z", 10)
    m.ball(x - 0.52, y + 0.16, 1.42, 0.07, LAMPGLOW, 6, 4)
    ob = p.done(); avalon_paint([ob], tag="Piano")

    # 8. Gold Ore Mine Cart on Track
    x, y, z = slot_pos(7); sand_plinth(coll, "Cart_Base", x, y)
    p = Piece("Prop_GoldOre_MineCart", coll); m = p.m
    for ti in (-0.52, 0.0, 0.52):
        m.box(x + ti, y, 0.11, 0.16, 1.2, 0.06, CLAY)
    for ry in (-0.42, 0.42):
        m.box(x, y + ry, 0.16, 1.45, 0.06, 0.06, STEEL)
    m.surface([[(x - 0.50, y - 0.35, 0.35), (x + 0.50, y - 0.35, 0.35), (x + 0.50, y + 0.35, 0.35), (x - 0.50, y + 0.35, 0.35)],
               [(x - 0.65, y - 0.48, 0.95), (x + 0.65, y - 0.48, 0.95), (x + 0.65, y + 0.48, 0.95), (x - 0.65, y + 0.48, 0.95)]], STEEL)
    m.cbox(x, y, 0.98, 1.05, 0.72, 0.26, GOLD, 0.06)
    ob = p.done()
    for sx in (-0.42, 0.42):
        for sy in (-0.42, 0.42):
            add_avalon_wheel(f"Cart_W_{sx}_{sy}", coll, ob, (x + sx, y + sy, 0.30), r=0.15, w=0.08, spokes=6, rim_col=GOLD).rotation_euler.z = radians(90)
    avalon_paint(family(ob), tag="MineCart")

    # 9. Hollow Stagecoach
    build_stagecoach(coll, slot_pos(8))

    # 10. TNT Detonator Crates
    x, y, z = slot_pos(9); sand_plinth(coll, "TNT_Base", x, y)
    p = Piece("Prop_TNT_Detonator_Crates", coll); m = p.m
    m.cbox(x - 0.25, y, 0.34, 0.65, 0.55, 0.52, TEAK, 0.04)
    m.cbox(x + 0.38, y + 0.1, 0.26, 0.32, 0.32, 0.36, RED, 0.03)
    m.rod((x + 0.38, y + 0.1, 0.44), (x + 0.38, y + 0.1, 0.70), 0.025, GOLD, 6)
    m.rod((x + 0.24, y + 0.1, 0.70), (x + 0.52, y + 0.1, 0.70), 0.03, TEAK, 6)
    p.t.text("TNT", x - 0.25, y - 0.29, 0.34, 0.22, RED, "-y")
    ob = p.done(); avalon_paint([ob], tag="TNT")

    # 11. Boot Hill Gallows Signpost
    x, y, z = slot_pos(10); sand_plinth(coll, "Post_Base", x, y)
    p = Piece("Prop_Hanging_Gallows_LanternPost", coll); m = p.m
    m.rod((x - 0.35, y, 0.08), (x - 0.35, y, 1.98), 0.07, CLAY, 7)
    m.rod((x - 0.35, y, 1.88), (x + 0.45, y, 1.88), 0.055, CLAY, 6)
    m.box(x + 0.08, y, 1.50, 0.72, 0.06, 0.26, TEAK, tilt_y=-0.08)
    p.t.text("BOOT HILL", x + 0.08, y - 0.04, 1.50, 0.14, CREAM, "-y", fit=0.62)
    m.ball(x + 0.42, y, 1.66, 0.11, LAMPGLOW, 8, 5)
    ob = p.done(); avalon_paint([ob], tag="Signpost")

    # 12. Crystal Altar
    x, y, z = slot_pos(11); sand_plinth(coll, "Cry_Base", x, y)
    p = Piece("Prop_Glowing_GhostCrystal_Altar", coll); m = p.m
    m.cbox(x, y, 0.32, 0.85, 0.75, 0.50, STONE, 0.05)
    m.cone(x, y, 0.55, 0.18, 0.02, 0.98, "4ef0ff", n=6)
    m.cone(x - 0.25, y + 0.12, 0.52, 0.12, 0.02, 0.72, CLEAR_GLASS, tilt_y=-0.25, n=5)
    m.cone(x + 0.25, y - 0.10, 0.52, 0.11, 0.02, 0.65, "4ef0ff", tilt_y=0.22, n=5)
    ob = p.done(); avalon_paint([ob], tag="Altar", emissive_hexes=wk.kit.EMISSIVE + ("4ef0ff",))

    bpy.ops.export_scene.gltf(filepath=str(HERE / "DesertGhostTown_Encounters_Cast.glb"), export_format="GLB", export_yup=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "DesertGhostTown_Encounters_Cast.blend"), compress=True)
    print(f"Exported {HERE / 'DesertGhostTown_Encounters_Cast.blend'} and .glb")


if __name__ == "__main__":
    main()
