"""Avalon-style Secret Arctic Research Station with full hollow walkable interiors (Blender 5.3).

Outputs:
  ArcticStation_Base_And_IceCaves.blend
  ArcticStation_Base_And_IceCaves.glb

Collections:
  - Arctic_Glacier_And_IceCaves
  - Arctic_ElevatedResearchPods
"""

import math
import random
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
    RED, RUST, SAFELIGHT, SAIL, SAND, SEAL, SLATE, SNOW, STEEL, STONE, TEAK,
    TEAL, TIRE, Builder, Piece, add_avalon_wheel, avalon_paint, build_cornice,
    build_goosenecks, build_quoins, build_signboard_3d, family, fresh, furn_bed,
    furn_desk_and_chair, furn_staircase, furn_table_and_stools, wall_pierced,
)

HERE = wk.kit.HERE = Path(__file__).resolve().parent
CYAN_GLOW = "4ef0ff"


def build_glacier_and_ice_caves(coll):
    p = Piece("Arctic_Glacier_And_IceCaves", coll); m = p.m
    # Smooth snowfield & frozen crevasse tray (no checkerboard!)
    m.box(0.0, 0.0, -0.30, 50.0, 38.0, 0.60, SNOW)
    m.box(5.5, -2.5, -0.01, 5.2, 7.6, 0.08, ICE)

    # Multi-tiered Sculpted Glacier Crags on NE (16, 8)
    rng = random.Random(205)
    for cx, cy, rx, ry, h in ((16.2, 8.6, 5.4, 4.4, 9.6), (10.5, 11.2, 3.6, 2.8, 6.4), (19.0, 2.5, 3.8, 3.0, 7.0)):
        rows = []
        for it in range(5):
            sc = 1.0 - 0.14 * it - (0.14 if it == 4 else 0.0)
            z = h * (it / 4.0) ** 0.9
            ring = []
            for k in range(10):
                a = k * tau / 10
                j = rng.uniform(0.84, 1.15)
                ring.append((cx + cos(a) * rx * sc * j, cy + sin(a) * ry * sc * j, z))
            rows.append(ring)
        for it in range(4):
            col = TEAL if it == 0 else (ICE if it < 3 else SNOW)
            m.surface([rows[it], rows[it + 1]], col)

    # Hollow Walk-In Vaulted Ice Cave Cavern (centered near 12.2, 6.0 opening West/SW)
    cx_c, cy_c = 12.2, 5.8
    for ri in range(5):
        ang = 2.45
        ca, sa = cos(ang), sin(ang)
        d_off = -1.6 + ri * 0.78
        for s in (-1, 1):
            bx = cx_c + d_off * ca - (s * 1.9) * sa
            by = cy_c + d_off * sa + (s * 1.9) * ca
            kx = cx_c + d_off * ca - (s * 1.45) * sa
            ky = cy_c + d_off * sa + (s * 1.45) * ca
            ax = cx_c + d_off * ca
            ay = cy_c + d_off * sa
            m.rod((bx, by, 0.0), (kx, ky, 2.65), 0.24, GLASS, 6)
            m.rod((kx, ky, 2.65), (ax, ay, 3.55), 0.22, ICE, 6)
        m.cone(cx_c + d_off * ca, cy_c + d_off * sa, 3.15, 0.12, 0.015, -0.75, ICE, n=5)
    # Interior buried Alien Precursor Saucer Rim inside walkable cave floor
    m.lathe([(0.05, 2.1, 2.1, cy_c - 0.5, cx_c), (0.45, 1.45, 1.45, cy_c - 0.5, cx_c)], COAL, 14)
    m.band(0.28, 1.92, 1.92, 0.08, CYAN_GLOW, cy_c - 0.5, cx_c, 14)
    m.ball(cx_c, cy_c - 0.5, 0.55, 0.34, CYAN_GLOW, 8, 5)

    # Trail marker flags
    for fx, fy in ((-2.0, -7.2), (3.6, -5.0), (8.2, 2.2)):
        m.rod((fx, fy, 0.0), (fx, fy, 1.65), 0.03, STEEL, 6)
        m.box(fx + 0.18, fy, 1.48, 0.34, 0.04, 0.22, RED)

    ob = p.done()
    avalon_paint([ob], tag="ArcIce", emissive_hexes=wk.kit.EMISSIVE + (CYAN_GLOW,))
    return ob


def build_polar_pod(coll, name, cx, cy, z_floor, L, Wd, H, wall_col, trim_col, title, room_kind="command"):
    """Elevated Avalon chamfered polar research pod on braced steel stilts with walkable interior, doors, & *_Roof."""
    p = Piece(name, coll)
    rp = Piece(f"{name}_Roof", coll)
    m, mr = p.m, rp.m
    hl, hw = L * 0.5, Wd * 0.5

    # Cross-braced steel stilts down to Z=0 snowpad
    xs = (-hl * 0.72, 0.0, hl * 0.72)
    ys = (-hw * 0.76, hw * 0.76)
    for sx in xs:
        m.rod((cx + sx, cy - hw * 0.85, z_floor - 0.10), (cx + sx, cy + hw * 0.85, z_floor - 0.10), 0.11, INK, 6)
        for sy in ys:
            m.rod((cx + sx, cy + sy, 0.0), (cx + sx, cy + sy, z_floor - 0.05), 0.11, INK, 6)
            m.box(cx + sx, cy + sy, 0.08, 0.52, 0.52, 0.14, STONE)
        m.rod((cx + sx, cy - hw * 0.76, 0.2), (cx + sx, cy + hw * 0.76, z_floor - 0.2), 0.055, STEEL, 5)
        m.rod((cx + sx, cy + hw * 0.76, 0.2), (cx + sx, cy - hw * 0.76, z_floor - 0.2), 0.055, STEEL, 5)
    for sy in ys:
        for k in range(len(xs) - 1):
            m.rod((cx + xs[k], cy + sy, 0.2), (cx + xs[k + 1], cy + sy, z_floor - 0.2), 0.055, STEEL, 5)
            m.rod((cx + xs[k + 1], cy + sy, 0.2), (cx + xs[k], cy + sy, z_floor - 0.2), 0.055, STEEL, 5)

    # Insulated Floor Deck inside & entry porch
    m.box(cx, cy, z_floor + 0.06, L, Wd, 0.14, STEEL)
    # 4 Hollow Pierced Walls (clear walk-in doorways on East staircase & South/North skybridge link!)
    sides = [
        ("south", (cx - hl, cy - hw), (cx + hl, cy - hw), L,
         ([{"kind": "door", "s": 0.0, "w": 1.35, "z0": 0.0, "z1": 2.15, "hinge_open": 0.0}] if room_kind == "command"
          else [{"kind": "window", "s": -2.0, "w": 1.25, "z0": 0.75, "z1": 2.05}, {"kind": "window", "s": 2.0, "w": 1.25, "z0": 0.75, "z1": 2.05}])),
        ("east",  (cx + hl, cy - hw), (cx + hl, cy + hw), Wd,
         [{"kind": "door", "s": 0.0, "w": 1.35, "z0": 0.0, "z1": 2.15, "hinge_open": 75.0, "door_col": STEEL}]),
        ("north", (cx + hl, cy + hw), (cx - hl, cy + hw), L,
         ([{"kind": "door", "s": 0.0, "w": 1.35, "z0": 0.0, "z1": 2.15, "hinge_open": 0.0}] if room_kind == "cryolab"
          else [{"kind": "window", "s": -2.0, "w": 1.25, "z0": 0.75, "z1": 2.05}, {"kind": "window", "s": 2.0, "w": 1.25, "z0": 0.75, "z1": 2.05}])),
        ("west",  (cx - hl, cy + hw), (cx - hl, cy - hw), Wd,
         [{"kind": "window", "s": 0.0, "w": 1.35, "z0": 0.75, "z1": 2.05}]),
    ]
    for sname, pa, pb, span, ops in sides:
        wall_pierced(m, pa, pb, z_floor + 0.12, H - 0.12, 0.22, wall_col, ops,
                     trim_col=trim_col, mul_col=INK, glass_col=CLEAR_GLASS)
    build_quoins(m, cx, cy, L + 0.04, Wd + 0.04, z_floor + 0.12, H - 0.12, CREAM, trim_col)

    # Walkable Interior Equipment per Pod!
    iz = z_floor + 0.14
    if room_kind == "command":
        furn_desk_and_chair(m, cx - 2.2, cy + 0.9, iz, TEAK, has_monitor=True)
        furn_desk_and_chair(m, cx + 1.8, cy + 0.9, iz, TEAK, has_monitor=True)
        furn_table_and_stools(m, cx - 0.2, cy - 0.6, iz, STEEL, ORANGE, n_stools=3)
        furn_bed(m, cx - 2.4, cy - 1.1, iz, INK, ORANGE)
    else:
        # AlienTanks-inspired Cryo Specimen Chamber inside Cryo Lab!
        for tx_o, col_sp in ((-1.8, CYAN_GLOW), (1.8, LAMPGLOW)):
            m.lathe([(iz, 0.56, 0.56, cy, cx + tx_o), (iz + 0.25, 0.56, 0.56, cy, cx + tx_o)], INK, 12)
            m.band(iz + 0.12, 0.58, 0.58, 0.06, col_sp, cy, cx + tx_o, 12)
            m.lathe([(iz + 0.25, 0.44, 0.44, cy, cx + tx_o), (iz + 1.75, 0.44, 0.44, cy, cx + tx_o)], CLEAR_GLASS, 12)
            m.ball(cx + tx_o, cy, iz + 1.0, 0.22, col_sp, 8, 5)
            m.lathe([(iz + 1.75, 0.54, 0.54, cy, cx + tx_o), (iz + 1.95, 0.40, 0.40, cy, cx + tx_o)], INK, 12)
        furn_desk_and_chair(m, cx, cy + 1.1, iz, STEEL, has_monitor=True)

    # Separate Roof Piece with Cornice, Radome / Solar / Sat Dish
    rz = z_floor + H
    build_cornice(mr, cx, cy, rz + 0.10, L, Wd, trim_col, INK)
    mr.cbox(cx, cy, rz + 0.26, L - 0.3, Wd - 0.3, 0.26, trim_col, 0.08)
    if room_kind == "command":
        mr.oval(cx - 1.8, cy, rz + 0.95, 1.05, 1.05, 0.95, SNOW, n=12, m=6)
        mr.ball(cx - 1.8, cy, rz + 1.92, 0.14, SAFELIGHT, 7, 4)
        mr.cone(cx + 1.2, cy + 0.4, rz + 0.4, 0.10, 0.72, 0.95, CREAM, tilt_y=0.45, n=12)
    else:
        mr.box(cx, cy, rz + 0.52, 2.2, 1.5, 0.08, NAVY, tilt_y=0.28)
    build_signboard_3d(p, title, cx, cy - hw, z_floor + H - 0.18, min(L - 0.6, 4.6), 0.62, NAVY, GOLD, CREAM, facing="-y")
    build_goosenecks(m, (-1.6, 1.6), cx, cy - hw - 0.1, z_floor + H + 0.1, dir_y=-1.0)

    ob = p.done(); ro = rp.done(); ro.parent = ob
    return ob


def build_skybridge_and_station(coll):
    made = []
    # Pod A: Command Hub at (-9.0, 4.2, z=2.2)
    pA = build_polar_pod(coll, "Arctic_PodA_CommandHub", -9.0, 4.2, 2.2, 8.2, 4.2, 2.8, ORANGE, CREAM, "COMMAND HUB", "command")
    made.append(pA)

    # Pod B: Cryo Lab at (-9.0, -5.0, z=2.2)
    pB = build_polar_pod(coll, "Arctic_PodB_CryoLab", -9.0, -5.0, 2.2, 7.6, 4.0, 2.8, SNOW, ORANGE, "CRYO LAB", "cryolab")
    made.append(pB)

    # Walkable Enclosed Skybridge Tunnel linking Pod A South door to Pod B North door + Exterior Staircase!
    ps = Piece("Arctic_Skybridge_And_Stairs", coll)
    prs = Piece("Arctic_Skybridge_Roof", coll)
    m, mr = ps.m, prs.m
    # Bridge runs Y = -3.0 -> +2.1 at X = -9.0, z = 2.2
    m.box(-9.0, -0.45, 2.26, 1.85, 5.2, 0.12, STEEL)
    for sx in (-9.85, -8.15):
        wall_pierced(m, (sx, -3.0), (sx, 2.1), 2.32, 2.2, 0.14, SNOW,
                     [{"kind": "window", "s": -1.4, "w": 1.1, "z0": 0.6, "z1": 1.85},
                      {"kind": "window", "s":  1.4, "w": 1.1, "z0": 0.6, "z1": 1.85}],
                     trim_col=ORANGE, mul_col=INK, glass_col=CLEAR_GLASS)
    mr.box(-9.0, -0.45, 4.58, 2.0, 5.3, 0.14, ORANGE)
    # Exterior Entry Platform & Walkable Steel Staircase on Pod A East Door (-4.9, 4.2 -> -2.2, 4.2)
    m.box(-4.35, 4.2, 2.26, 1.35, 2.2, 0.12, STEEL)
    furn_staircase(m, (-2.0, 4.2), (-3.8, 4.2), 0.0, 2.28, 1.1, STEEL, MARIGOLD)
    # Cryo Sphere Storage Tanks West of Pod B (-13.6, -5.0)
    for ty_t in (-6.0, -4.0):
        m.oval(-13.6, ty_t, 1.35, 0.72, 0.72, 0.72, SNOW, n=12, m=6)
        m.rod((-13.6, ty_t, 0.0), (-13.6, ty_t, 1.0), 0.25, INK, 8)
        m.rod((-13.6, ty_t, 1.9), (-12.8, ty_t, 2.4), 0.06, CHROME, 6)

    # Open-Truss Steel Core Drill Derrick at (3.2, 5.4) + Helipad at (2.8, -7.8)
    hx, hy = 3.2, 5.4
    pts = []
    for it in range(6):
        t = it / 5.0
        hw = 1.8 * (1 - t) + 0.72 * t
        z = 9.0 * t
        pts.append([(hx - hw, hy - hw, z), (hx + hw, hy - hw, z), (hx + hw, hy + hw, z), (hx - hw, hy + hw, z)])
    for ci in range(4):
        m.rod(pts[0][ci], pts[-1][ci], 0.08, AMBER, 6)
    for it in range(5):
        for ci in range(4):
            cn = (ci + 1) % 4
            m.rod(pts[it + 1][ci], pts[it + 1][cn], 0.055, AMBER, 5)
            m.rod(pts[it][ci], pts[it + 1][cn], 0.04, INK, 4)
            m.rod(pts[it][cn], pts[it + 1][ci], 0.04, INK, 4)
    m.box(hx, hy, 1.45, 3.2, 3.2, 0.14, INK)
    m.box(hx, hy, 9.10, 1.95, 1.95, 0.16, AMBER)
    m.rod((hx, hy, 0.0), (hx, hy, 9.1), 0.13, CHROME, 10)
    m.ball(hx, hy, 9.36, 0.18, SAFELIGHT, 8, 5)

    # Helipad
    px_h, py_h = 2.8, -7.8
    m.lathe([(0.0, 4.1, 4.1, py_h, px_h), (0.20, 3.9, 3.9, py_h, px_h)], INK, 12)
    m.lathe([(0.20, 3.3, 3.3, py_h, px_h), (0.24, 3.3, 3.3, py_h, px_h)], STEEL, 12)
    m.box(px_h - 0.85, py_h, 0.27, 0.34, 2.2, 0.04, AMBER)
    m.box(px_h + 0.85, py_h, 0.27, 0.34, 2.2, 0.04, AMBER)
    m.box(px_h, py_h, 0.27, 1.7, 0.34, 0.04, AMBER)
    for k in range(6):
        a = k * tau / 6
        m.ball(px_h + 3.7 * cos(a), py_h + 3.7 * sin(a), 0.26, 0.12, LAMPGLOW, 7, 4)

    so = ps.done(); sro = prs.done(); sro.parent = so
    made.append(so)
    for ob in made:
        avalon_paint(family(ob), tag=ob.name, emissive_hexes=wk.kit.EMISSIVE + (CYAN_GLOW,))
    return made


def main():
    coll = fresh("ArcticStation_Base_And_IceCaves")
    c_ice = bpy.data.collections.new("Arctic_Glacier_And_IceCaves")
    c_pod = bpy.data.collections.new("Arctic_ElevatedResearchPods")
    bpy.context.scene.collection.children.link(c_ice)
    bpy.context.scene.collection.children.link(c_pod)

    build_glacier_and_ice_caves(c_ice)
    build_skybridge_and_station(c_pod)

    bpy.ops.export_scene.gltf(filepath=str(HERE / "ArcticStation_Base_And_IceCaves.glb"), export_format="GLB", export_yup=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "ArcticStation_Base_And_IceCaves.blend"), compress=True)
    print(f"Exported {HERE / 'ArcticStation_Base_And_IceCaves.blend'} and .glb")


if __name__ == "__main__":
    main()
