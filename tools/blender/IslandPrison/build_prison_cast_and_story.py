"""Avalon-style Island Prison cast (npcs.build_npc) & interactive storyline props (Blender 5.3).

Outputs:
  IslandPrison_Cast_And_Story.blend
  IslandPrison_Cast_And_Story.glb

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
    GLASS, GLOW, GOLD, ICE, INK, JUMPSUIT, LAMPGLOW, MARIGOLD, NAVY, ORANGE,
    RED, SAFELIGHT, SAIL, SAND, SEAL, SLATE, STEEL, STONE, TEAK, TEAL, TIRE,
    Builder, Piece, avalon_paint, build_avalon_npc, family, fresh,
)

HERE = wk.kit.HERE = Path(__file__).resolve().parent
CYAN_GLOW = "4ef0ff"


def slot_pos(idx):
    row = idx // 6
    col = idx % 6
    return (-8.25 + col * 3.3, 2.5 - row * 4.8, 0.0)


def stone_plinth(coll, name, x, y):
    p = Piece(name, coll)
    p.m.lathe([(0.0, 1.0, 1.0, y, x), (0.08, 0.92, 0.92, y, x)], STONE, 10)
    ob = p.done(); avalon_paint([ob], tag=name)
    return ob


def main():
    coll = fresh("IslandPrison_Cast_And_Story")

    # Row 1: 6 Expressive Avalon Characters
    cast = [
        ("Char_Warden_Vance",            "blazer",   "cap",     "wire",   "cane",    "f2b98f", "c8b8a4", "5684b5", NAVY,     GOLD,  NAVY,     {"stache": True}),
        ("Char_Riot_Guard_Officer",      "hivis",    "hardhat", "shades", "wrench",  "d88e61", "221d24", "75564b", NAVY,     INK,   NAVY,     {}),
        ("Char_K9_Handler_And_Hound",    "casual",   "cap",     None,     None,      "f2b98f", "462e27", "5f805c", NAVY,     GOLD,  NAVY,     {"smile": True}),
        ("Char_Inmate_Tunnel_Mastermind","casual",   "beanie",  None,     "wrench",  "d88e61", "221d24", "ae8050", JUMPSUIT, STONE, JUMPSUIT, {}),
        ("Char_Inmate_Yard_Lifter",      "casual",   "sweatband",None,    None,      "935940", "221d24", "75564b", JUMPSUIT, STONE, JUMPSUIT, {"smile": True}),
        ("Char_Prison_Doctor_MedBay",    "blazer",   "crop",    "round",  "medkit",  "f2b98f", "5e3a2e", "5684b5", CREAM,    TEAL,  TEAL,     {"smile": True}),
    ]
    for idx, (nid, outfit, hat, gl, prop, sk, hr, ir, ct, tr, pn, ex) in enumerate(cast):
        x, y, z = slot_pos(idx)
        stone_plinth(coll, f"{nid}_Base", x, y)
        build_avalon_npc(coll, nid, (x, y, 0.08), 0.0, outfit, hat, gl, prop, sk, hr, ir, ct, tr, pn, extra=ex)
        # Add Avalon K9 hound next to handler & barbell for lifter
        if nid == "Char_K9_Handler_And_Hound":
            pk = Piece("K9_Hound", coll); km = pk.m
            km.oval(x - 0.48, y + 0.10, 0.44, 0.13, 0.28, 0.14, CLAY, n=10, m=5)
            km.oval(x - 0.48, y + 0.36, 0.56, 0.10, 0.13, 0.10, CLAY, n=8, m=4)
            km.cone(x - 0.54, y + 0.34, 0.68, 0.03, 0.005, 0.10, INK, n=4)
            km.cone(x - 0.42, y + 0.34, 0.68, 0.03, 0.005, 0.10, INK, n=4)
            for lx in (-0.54, -0.42):
                for ly in (-0.06, 0.24):
                    km.rod((x + lx + 0.48 - 0.48, y + ly, 0.08), (x + lx, y + ly, 0.38), 0.035, CLAY, 5)
            avalon_paint([pk.done()], tag="K9Hound")
        elif nid == "Char_Inmate_Yard_Lifter":
            pb = Piece("Lifter_Barbell", coll); bm = pb.m
            bm.rod((x - 0.55, y + 0.32, 0.96), (x + 0.55, y + 0.32, 0.96), 0.025, CHROME, 6)
            for wx in (-0.42, 0.42):
                bm.disc(x + wx, y + 0.32, 0.96, 0.18, 0.08, TIRE, "x", 10)
            avalon_paint([pb.done()], tag="Barbell")

    # Row 2: 6 Storyline Props (with hinged door / hollow interior locker & escape tunnel!)
    # 7. Hinged Escape Tunnel Bunk
    x, y, z = slot_pos(6); stone_plinth(coll, "T_B", x, y)
    p = Piece("Story_Cell_EscapeTunnel_Bunk", coll); m = p.m
    m.lathe([(0.08, 0.44, 0.44, y, x + 0.15), (0.20, 0.40, 0.40, y, x + 0.15)], INK, 10)
    for lx in (-0.65, 0.65):
        for ly in (-0.34, 0.34):
            m.rod((x + lx, y + ly, 0.08), (x + lx, y + ly, 0.85), 0.03, STEEL, 6)
    m.cbox(x - 0.05, y + 0.05, 0.62, 1.32, 0.72, 0.12, NAVY, 0.03)
    m.lathe([(0.08, 0.16, 0.16, y - 0.25, x + 0.55), (0.42, 0.20, 0.20, y - 0.25, x + 0.55)], STEEL, 8)
    avalon_paint([p.done()], tag="EscBunk")

    # 8. Yard Contraband Drain
    x, y, z = slot_pos(7); stone_plinth(coll, "D_B", x, y)
    p = Piece("Story_Yard_Contraband_Stash_Drain", coll); m = p.m
    m.box(x, y, 0.18, 0.95, 0.95, 0.20, INK)
    m.box(x + 0.15, y + 0.28, 0.36, 0.78, 0.78, 0.07, STEEL, tilt_x=0.35)
    m.cbox(x - 0.12, y - 0.05, 0.34, 0.34, 0.26, 0.20, BRICK, 0.03)
    avalon_paint([p.done()], tag="DrainStash")

    # 9. Visitation Booth Pair
    x, y, z = slot_pos(8); stone_plinth(coll, "V_B", x, y)
    p = Piece("Story_Visitation_Booth_Pair", coll); m = p.m
    m.box(x, y, 0.58, 0.38, 1.35, 1.00, STONE)
    m.box(x, y, 1.48, 0.06, 1.28, 0.80, CLEAR_GLASS)
    for sx in (-0.48, 0.48):
        m.rod((x + sx, y, 0.08), (x + sx, y, 0.62), 0.045, INK, 6)
        m.disc(x + sx, y, 0.64, 0.19, 0.06, JUMPSUIT if sx < 0 else NAVY, "z", 10)
        m.box(x + (0.06 if sx > 0 else -0.06), y - 0.32, 1.32, 0.06, 0.08, 0.22, INK)
    avalon_paint([p.done()], tag="VisitPair")

    # 10. Isolation Steel Cell Door (Framed concrete arch + openable/ajar steel door leaf!)
    x, y, z = slot_pos(9); stone_plinth(coll, "I_B", x, y)
    p = Piece("Story_Solitary_Isolation_Door", coll); m = p.m
    for sx in (-0.64, 0.64):
        m.box(x + sx, y, 1.12, 0.22, 0.38, 2.08, STONE)
    m.box(x, y, 2.16, 1.50, 0.40, 0.22, STONE)
    # Hinged steel door leaf slightly swung open (32 deg) showing rivets & viewport hatch!
    m.cbox(x - 0.04, y + 0.22, 1.08, 1.06, 0.12, 1.96, STEEL, 0.03)
    m.box(x, y + 0.30, 1.55, 0.36, 0.05, 0.16, INK)
    m.ball(x + 0.45, y + 0.25, 1.95, 0.08, LAMPGLOW, 7, 4)
    avalon_paint([p.done()], tag="IsoDoor")

    # 11. Contraband Carpenter Bench w/ Dummy Head
    x, y, z = slot_pos(10); stone_plinth(coll, "W_B", x, y)
    p = Piece("Story_Contraband_Workshop_Bench", coll); m = p.m
    for lx in (-0.64, 0.64):
        for ly in (-0.28, 0.28):
            m.box(x + lx, y + ly, 0.48, 0.09, 0.09, 0.80, CLAY)
    m.box(x, y, 0.32, 1.32, 0.58, 0.06, CLAY)
    m.box(x, y, 0.90, 1.48, 0.74, 0.09, TEAK)
    m.oval(x - 0.28, y, 1.14, 0.15, 0.17, 0.19, "f2b98f", n=10, m=5)
    m.oval(x - 0.28, y - 0.02, 1.22, 0.16, 0.17, 0.15, INK, n=9, m=4)
    avalon_paint([p.done()], tag="WorkBench")

    # 12. Open-Front Armory Locker
    x, y, z = slot_pos(11); stone_plinth(coll, "A_B", x, y)
    p = Piece("Story_Searchlight_Armory_Locker", coll); m = p.m
    m.box(x, y - 0.26, 1.08, 1.25, 0.10, 2.00, INK)
    m.box(x - 0.58, y, 1.08, 0.10, 0.60, 2.00, INK)
    m.box(x + 0.58, y, 1.08, 0.10, 0.60, 2.00, INK)
    for sz in (0.12, 0.78, 1.44, 2.02):
        m.box(x, y, sz, 1.18, 0.58, 0.07, STEEL)
    m.oval(x - 0.26, y + 0.04, 1.62, 0.17, 0.18, 0.16, NAVY, n=9, m=4)
    m.oval(x + 0.24, y + 0.04, 1.62, 0.17, 0.18, 0.16, NAVY, n=9, m=4)
    for rx in (-0.30, 0.0, 0.30):
        m.box(x + rx, y + 0.04, 0.96, 0.10, 0.12, 0.24, CREAM)
    m.ball(x + 0.30, y + 0.20, 0.92, 0.07, CYAN_GLOW, 6, 4)
    avalon_paint([p.done()], tag="ArmoryLocker", emissive_hexes=wk.kit.EMISSIVE + (CYAN_GLOW,))

    bpy.ops.export_scene.gltf(filepath=str(HERE / "IslandPrison_Cast_And_Story.glb"), export_format="GLB", export_yup=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "IslandPrison_Cast_And_Story.blend"), compress=True)
    print(f"Exported {HERE / 'IslandPrison_Cast_And_Story.blend'} and .glb")


if __name__ == "__main__":
    main()
