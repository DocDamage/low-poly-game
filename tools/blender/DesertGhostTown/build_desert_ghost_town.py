"""Avalon-style Desert Ghost Town with hollow walk-in buildings, interiors, mine & locomotive (Blender 5.3).

Outputs:
  DesertGhostTown_Town_Mine_Rail.blend
  DesertGhostTown_Town_Mine_Rail.glb

Collections:
  - GhostTown_StreetAndSaloons
  - GhostTown_GoldMineAndRailroad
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
    GLASS, GLOW, GOLD, ICE, INK, IRONGREEN, LAMPGLOW, LEAF, MARIGOLD, MOSS,
    NAVY, OCHRE, OLIVE, RED, RUST, RUST_RED, SAFELIGHT, SAIL, SAND, SEAL,
    SLATE, STEEL, STONE, STRAW, TEAK, TEAL, TIRE, Builder, Piece,
    add_avalon_wheel, add_fender_and_well, avalon_paint, build_awning_strip,
    build_cornice, build_goosenecks, build_quoins, build_signboard_3d,
    family, fresh, furn_bar_counter, furn_barrel, furn_bed, furn_desk_and_chair,
    furn_staircase, furn_table_and_stools, wall_pierced,
)

HERE = wk.kit.HERE = Path(__file__).resolve().parent


def western_hollow_building(coll, name, cx, cy, z0, L, Wd, H, wall_col, roof_col, trim_col=CREAM,
                            door_face="south", rot_z=0.0, false_front=True, title=None):
    """Build hollow Avalon western building with quoins, pierced windows on ALL 4 walls, open doors & child *_Roof."""
    p = Piece(name, coll)
    rp = Piece(f"{name}_Roof", coll)
    m, mr = p.m, rp.m
    cr, sr = cos(rot_z), sin(rot_z)
    def W(lx, ly, lz=0.0):
        return (cx + lx * cr - ly * sr, cy + lx * sr + ly * cr, z0 + lz)

    hl, hw = L * 0.5, Wd * 0.5
    thick = 0.24
    # Raised Avalon STONE plinth + boardwalk wood floor inside
    m.box(cx, cy, z0 + 0.08, L + 0.14, Wd + 0.14, 0.16, STONE, tilt_z=rot_z)
    m.box(cx, cy, z0 + 0.18, L - 0.16, Wd - 0.16, 0.06, TEAK, tilt_z=rot_z)

    sides = [
        ("south", (-hl, -hw), ( hl, -hw), L),
        ("east",  ( hl, -hw), ( hl,  hw), Wd),
        ("north", ( hl,  hw), (-hl,  hw), L),
        ("west",  (-hl,  hw), (-hl, -hw), Wd),
    ]
    z_floor = z0 + 0.20
    wh = H - 0.20
    for sname, pa, pb, span in sides:
        ops = []
        if sname == door_face:
            ops.append({"kind": "door", "s": 0.0, "w": 1.35, "z0": 0.0, "z1": min(wh - 0.35, 2.30), "hinge_open": 75.0, "door_col": CLAY})
            if span >= 4.8:
                ops.append({"kind": "window", "s": -span * 0.30, "w": 1.25, "z0": 0.78, "z1": min(wh - 0.42, 2.25)})
                ops.append({"kind": "window", "s":  span * 0.30, "w": 1.25, "z0": 0.78, "z1": min(wh - 0.42, 2.25)})
        else:
            if sname in ("north", "south") and span >= 4.5:
                ops.append({"kind": "window", "s": -span * 0.26, "w": 1.15, "z0": 0.78, "z1": min(wh - 0.42, 2.25)})
                if sname == "south":
                    ops.append({"kind": "door", "s": 0.0, "w": 1.10, "z0": 0.0, "z1": min(wh - 0.35, 2.15), "hinge_open": 70.0, "door_col": TEAK})
                ops.append({"kind": "window", "s":  span * 0.26, "w": 1.15, "z0": 0.78, "z1": min(wh - 0.42, 2.25)})
            else:
                ops.append({"kind": "window", "s": 0.0, "w": 1.15, "z0": 0.78, "z1": min(wh - 0.42, 2.25)})
        wall_pierced(m, W(*pa), W(*pb), z_floor, wh, thick, wall_col, ops, trim_col=trim_col, mul_col=TEAK, glass_col=CLEAR_GLASS)

    build_quoins(m, cx, cy, L + 0.04, Wd + 0.04, z0 + 0.16, wh, CREAM, TEAK, rot_z=rot_z)

    # Separate Roof piece with overhanging Avalon cornice, gable & western false front
    rz = z0 + H
    build_cornice(mr, cx, cy, rz + 0.10, L, Wd, trim_col, INK, rot_z=rot_z)
    mr.surface([[W(-hl - 0.25, sy, H + 0.18), W(hl + 0.25, sy, H + 0.18), W(0, sy, H + 1.15)]
                for sy in (-hw - 0.25, hw + 0.25)], roof_col)
    if false_front:
        fy = -hw if door_face == "south" else hw
        fx0, fy0, fz0 = W(0, fy, H + 0.65)
        mr.box(fx0, fy0, fz0, L + 0.1, 0.26, 1.15, wall_col, tilt_z=rot_z)
        mr.box(fx0, fy0, fz0 + 0.62, L * 0.62, 0.30, 0.52, trim_col, tilt_z=rot_z)

    if title:
        f_str = "-y" if door_face == "south" else "+y"
        fy_s = (-hw - 0.04) if door_face == "south" else (hw + 0.04)
        sx, sy, sz = W(0, fy_s, z0 + H - 0.05)
        build_signboard_3d(p, title, sx, sy, sz, min(L - 0.5, 5.2), 0.72, NAVY, AMBER, GOLD, facing=f_str, rot_z=rot_z)
        build_goosenecks(m, (-1.8, 1.8), sx, sy, sz + 0.58, dir_y=-1.0 if door_face == "south" else 1.0)

    return p, rp


def build_street_and_saloons(coll):
    made = []

    # 1. Desert Earth, Wagon Street & Canyon Mesas (smooth Avalon ground, zero grid checker!)
    pg = Piece("GhostTown_GroundAndMesas", coll); gm = pg.m
    gm.box(0.0, 0.0, -0.30, 50.0, 38.0, 0.60, SAND)
    gm.box(-3.0, 0.0, 0.015, 30.0, 5.2, 0.04, CLAY)  # Wagon main street track

    # Stratified Red-Rock Canyon Mesas at NE behind mine
    rng = random.Random(77)
    for cx_b, cy_b, rx, ry, h in ((15.5, 7.2, 5.2, 4.2, 10.2), (10.5, 10.0, 3.4, 2.8, 6.8), (18.8, 2.0, 3.6, 3.0, 7.2)):
        rows = []
        for it in range(5):
            sc = 1.0 - 0.14 * it - (0.16 if it == 4 else 0.0)
            z = h * (it / 4.0) ** 0.90
            ring = []
            for iseg in range(10):
                a = iseg * tau / 10
                j = rng.uniform(0.84, 1.15)
                ring.append((cx_b + cos(a) * rx * sc * j, cy_b + sin(a) * ry * sc * j, z))
            rows.append(ring)
        for it in range(4):
            gm.surface([rows[it], rows[it + 1]], BRICK if it in (0, 3) else RUST)
        # Toe boulders
        for k in range(6):
            a = k * tau / 6 + 0.3
            gm.oval(cx_b + cos(a) * rx * 1.05, cy_b + sin(a) * ry * 1.05, 0.45, 0.85, 0.72, 0.55, RUST, n=7, m=4)
    # Saguaros & Boot Hill
    for sx_c, sy_c, h_c in ((-16.2, 4.2, 3.1), (-14.5, 8.8, 2.5), (5.0, 8.5, 2.9)):
        gm.rod((sx_c, sy_c, 0), (sx_c, sy_c, h_c), 0.14, LEAF, 8)
        gm.rod((sx_c, sy_c, h_c * 0.48), (sx_c + 0.35, sy_c, h_c * 0.48), 0.09, LEAF, 6)
        gm.rod((sx_c + 0.35, sy_c, h_c * 0.48), (sx_c + 0.35, sy_c, h_c * 0.80), 0.09, LEAF, 6)
    for gi in range(6):
        gx = -18.2 + (gi % 3) * 1.65
        gy = -7.0 + (gi // 3) * 1.9
        gm.box(gx, gy, 0.42, 0.52, 0.16, 0.84, STONE, tilt_y=0.12 if gi % 2 else -0.10)
        gm.rod((gx, gy, 0.0), (gx, gy, 0.95), 0.04, TEAK, 5)
    g_ob = pg.done(); avalon_paint([g_ob], tag="GT_Ground"); made.append(g_ob)

    # 2. "THE LAST SPUR" Two-Story Hollow Saloon (-9.5, 6.4) facing street South (-Y)
    p1, r1 = western_hollow_building(coll, "GhostTown_Saloon_LastSpur", -9.5, 6.4, 0.0, 7.6, 5.2, 3.2, BRICK, INK, CREAM,
                                     door_face="south", false_front=False, title="SALOON")
    # Walkable Porch Veranda + Second Story Hollow Floor & Balcony!
    m1, rm1 = p1.m, r1.m
    m1.box(-9.5, 3.0, 0.12, 7.8, 1.8, 0.24, TEAK)
    for px in (-13.0, -10.8, -8.2, -6.0):
        m1.lathe([(0.24, 0.10, 0.10, 2.25, px), (3.25, 0.08, 0.08, 2.25, px)], CREAM, 8)
        m1.lathe([(3.30, 0.09, 0.09, 2.25, px), (5.85, 0.08, 0.08, 2.25, px)], CREAM, 8)
    m1.box(-9.5, 3.0, 3.22, 7.8, 1.85, 0.14, TEAK)  # Upper balcony
    # Bar room furnishings inside Floor 1 + Interior Staircase to Floor 2!
    furn_bar_counter(m1, -9.8, 7.6, 0.21, length=3.8, col_body=CLAY, col_top=TEAK)
    furn_table_and_stools(m1, -11.4, 5.4, 0.21, TEAK, RED, n_stools=4)
    furn_table_and_stools(m1, -7.8, 5.4, 0.21, TEAK, MARIGOLD, n_stools=4)
    furn_staircase(m1, (-12.5, 7.8), (-10.5, 7.8), 0.22, 3.22, 0.85, TEAK, INK)
    # 2nd Floor Hollow Room atop Saloon (Floor slab + interior beds + pierced upper facade!)
    m1.box(-9.5, 6.4, 3.16, 7.2, 4.8, 0.12, TEAK)
    p1_up, r1_up = western_hollow_building(coll, "GhostTown_Saloon_UpperFloor", -9.5, 6.4, 3.18, 7.6, 5.2, 2.8, BRICK, INK, CREAM,
                                           door_face="south", false_front=True)
    furn_bed(p1_up.m, -11.5, 7.2, 3.25, INK, RED)
    furn_bed(p1_up.m, -7.5, 7.2, 3.25, INK, NAVY)
    furn_barrel(m1, -6.5, 3.0, 0.24, 0.28, 0.78, CLAY)
    s_ob = p1.done(); u_ob = p1_up.done(); ro1 = r1_up.done()
    # remove duplicate r1 (we used r1_up above Ground cornice!)
    bpy.data.objects.remove(r1.done())
    u_ob.parent = s_ob; ro1.parent = u_ob
    made.append(s_ob)

    # 3. Sheriff's Office & Indoor Barred Jailhouse (-0.8, 6.0)
    p2, r2 = western_hollow_building(coll, "GhostTown_Sheriff_Jailhouse", -0.8, 6.0, 0.0, 5.6, 4.8, 3.3, SAND, SLATE, CREAM,
                                     door_face="south", false_front=True, title="SHERIFF")
    p2.m.box(-0.8, 2.9, 0.12, 5.8, 1.5, 0.24, TEAK)
    build_awning_strip(p2.m, -0.8, 3.55, 2.95, 5.4, 0.0, out=1.4, drop=0.35, c1=NAVY, c2=CREAM)
    # Interior Sheriff desk front + Iron Bar Jail Cell partition & bed in back half!
    furn_desk_and_chair(p2.m, -1.5, 4.9, 0.21, TEAK, has_monitor=False)
    for bx in range(-26, 26, 3):
        if -5 <= bx <= 5:
            continue
        p2.m.rod((-0.8 + bx * 0.1, 6.2, 0.21), (-0.8 + bx * 0.1, 6.2, 3.15), 0.03, INK, 6)
    furn_bed(p2.m, 0.6, 7.2, 0.21, INK, COAL)
    sh_ob = p2.done(); sh_r = r2.done(); sh_r.parent = sh_ob
    made.append(sh_ob)

    # 4. General Store & Assay (-10.2, -6.2) facing street North (+Y)
    p3, r3 = western_hollow_building(coll, "GhostTown_Assay_GeneralStore", -10.2, -6.2, 0.0, 6.2, 4.8, 3.4, CANVAS, BRICK, TEAK,
                                     door_face="north", false_front=True, title="GENERAL STORE")
    p3.m.box(-10.2, -3.1, 0.12, 6.4, 1.5, 0.24, TEAK)
    build_awning_strip(p3.m, -10.2, -3.8, 2.95, 5.8, 0.0, out=-1.35, drop=0.35, c1=RED, c2=CREAM)
    furn_bar_counter(p3.m, -10.2, -5.6, 0.21, length=3.4, col_body=TEAK, col_top=CREAM, rot_z=pi)
    furn_barrel(p3.m, -12.0, -7.2, 0.21, 0.28, 0.78, CLAY)
    furn_barrel(p3.m, -8.4, -7.2, 0.21, 0.28, 0.78, OLIVE)
    st_ob = p3.done(); st_r = r3.done(); st_r.parent = st_ob
    made.append(st_ob)

    # 5. Undertaker Chapel & Hearse (-2.0, -6.4) + Horse-Drawn Black Hearse outside
    p4, r4 = western_hollow_building(coll, "GhostTown_Undertaker_Chapel", -2.0, -6.4, 0.0, 4.8, 5.4, 3.5, COAL, INK, STONE,
                                     door_face="north", false_front=False, title="UNDERTAKER")
    # Belfry bell spire on roof + interior coffin & chapel benches
    r4.m.box(-2.0, -4.6, 4.6, 1.25, 1.25, 1.25, COAL)
    r4.m.cone(-2.0, -4.6, 5.25, 0.95, 0.05, 1.15, INK, n=4)
    r4.m.cone(-2.0, -4.6, 4.75, 0.22, 0.08, 0.30, GOLD, n=10)
    p4.m.box(-2.0, -6.4, 0.56, 0.75, 1.85, 0.42, TEAK)  # Open-room pine coffin on bier
    p4.m.box(-2.0, -7.8, 0.45, 3.2, 0.52, 0.45, CLAY)
    # Avalon Horse-Drawn Black Hearse parked outside (-0.2, -2.5)
    hx, hy = -0.2, -2.5
    p4.m.box(hx, hy, 0.78, 1.4, 2.35, 0.12, INK)
    for s in (-1, 1):
        p4.m.box(hx + s * 0.62, hy - 0.15, 1.32, 0.07, 1.85, 0.98, INK)
        p4.m.box(hx + s * 0.63, hy - 0.15, 1.40, 0.04, 1.35, 0.58, CLEAR_GLASS)
    p4.m.box(hx, hy - 1.08, 1.32, 1.30, 0.08, 0.98, INK)
    p4.m.cbox(hx, hy - 0.15, 1.88, 1.42, 2.15, 0.14, BLACK, 0.05)
    p4.m.box(hx, hy + 0.95, 1.18, 1.25, 0.45, 0.45, CLAY)
    u_ob = p4.done(); u_r = r4.done(); u_r.parent = u_ob
    for tag, wx, wy, wr in (("FL", hx - 0.78, hy + 0.75, 0.44), ("FR", hx + 0.78, hy + 0.75, 0.44),
                            ("RL", hx - 0.78, hy - 0.85, 0.54), ("RR", hx + 0.78, hy - 0.85, 0.54)):
        add_avalon_wheel(f"Hearse_Wheel_{tag}", coll, u_ob, (wx, wy, wr), r=wr, w=0.14, spokes=10, rim_col=GOLD, wood=True)
    made.append(u_ob)

    for ob in made:
        avalon_paint(family(ob), tag=ob.name)
    return made


def build_mine_and_railroad(coll):
    made = []
    # Gold Mine Tunnel + Headframe + Water Tower
    pm = Piece("GhostTown_GoldMine_Rig", coll); m = pm.m
    # Hollow walk-in mine adit tunnel collar (11.5, 4.4) facing South-West
    mx, my = 11.5, 4.4
    for sx in (-1.15, 1.15):
        m.box(mx + sx, my, 1.35, 0.30, 2.6, 2.7, CLAY)
    m.box(mx, my, 2.82, 2.9, 2.8, 0.30, TEAK)
    m.box(mx, my + 1.2, 1.35, 2.0, 0.2, 2.6, COAL)
    # Timber A-Frame Mine Headframe (10.2, 0.2)
    hx, hy = 10.2, 0.2
    for lx in (-1.25, 1.25):
        for ly in (-1.15, 1.15):
            m.rod((hx + lx, hy + ly, 0.0), (hx + lx * 0.25, hy, 7.6), 0.11, CLAY, 6)
    for tz in (2.2, 4.6, 6.8):
        s = 1.0 - tz / 9.0
        m.rod((hx - 1.25*s, hy - 1.15*s, tz), (hx + 1.25*s, hy - 1.15*s, tz), 0.07, TEAK, 6)
        m.rod((hx - 1.25*s, hy + 1.15*s, tz), (hx + 1.25*s, hy + 1.15*s, tz), 0.07, TEAK, 6)
    m.box(hx + 2.4, hy, 1.9, 2.0, 1.8, 1.4, TEAK)
    m.box(hx + 2.4, hy, 2.75, 1.7, 1.5, 0.45, GOLD)
    # Track & Ties along Y = -11.5
    ty = -11.5
    m.box(2.0, ty, 0.06, 36.0, 2.9, 0.12, CLAY)
    for ti in range(-18, 19):
        m.box(2.0 + ti * 0.95, ty, 0.15, 0.24, 2.35, 0.10, TEAK)
    for ry in (-0.68, 0.68):
        m.box(2.0, ty + ry, 0.24, 36.0, 0.10, 0.12, STEEL)
    # Water Tower (14.2, -7.8)
    wtx, wty = 14.2, -7.8
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            m.rod((wtx + sx, wty + sy, 0.0), (wtx + sx * 0.82, wty + sy * 0.82, 3.2), 0.09, CLAY, 6)
    m.box(wtx, wty, 3.26, 2.6, 2.6, 0.16, TEAK)
    m.lathe([(3.34, 1.22, 1.22, wty, wtx), (5.55, 1.18, 1.18, wty, wtx)], CANVAS, 14)
    for hz in (3.7, 4.4, 5.1):
        m.band(hz, 1.24, 1.24, 0.06, INK, wty, wtx, 14)
    m.cone(wtx, wty, 5.55, 1.46, 0.05, 1.20, INK, n=14)
    m_ob = pm.done()
    add_avalon_wheel("Mine_CrownSheave", coll, m_ob, (hx, hy, 7.9), r=0.72, w=0.14, spokes=8, rim_col=GOLD)
    avalon_paint(family(m_ob), tag="MineRail"); made.append(m_ob)

    # Avalon 4-4-0 Steam Locomotive + Tender (centered on track at X = 5.5, Y = -11.5 facing -X)
    pl = Piece("GhostTown_SteamLocomotive", coll); lm = pl.m
    lx, ly, lz = 5.5, ty, 0.28
    # Boiler & Frame along X (use tilted cylinder / surface)
    lm.box(lx, ly, lz + 0.56, 6.8, 1.50, 0.30, INK)
    for cy_o in (-0.65, -0.32, 0.0, 0.32, 0.65):
        lm.rod((lx - 3.35, ly + cy_o, lz + 0.66), (lx - 4.15, ly + cy_o * 0.25, lz + 0.14), 0.04, RED, 5)
    # Lathe boiler rotated along X using surface rings
    b_rings = [[(lx + x_o, ly + 0.72 * cos(t * tau / 14), lz + 1.55 + 0.72 * sin(t * tau / 14)) for t in range(14)]
               for x_o in (-3.35, 0.85)]
    lm.surface(b_rings, INK)
    for bx_o in (-2.6, -1.6, -0.6, 0.4):
        band_r = [[(lx + bx_o + dx, ly + 0.74 * cos(t * tau / 14), lz + 1.55 + 0.74 * sin(t * tau / 14)) for t in range(14)]
                  for dx in (-0.04, 0.04)]
        lm.surface(band_r, GOLD)
    lm.lathe([(lz + 2.22, 0.18, 0.18, ly, lx - 2.75), (lz + 3.00, 0.36, 0.36, ly, lx - 2.75), (lz + 3.22, 0.22, 0.22, ly, lx - 2.75)], RED, 10)
    lm.lathe([(lz + 2.22, 0.28, 0.28, ly, lx - 1.25), (lz + 2.68, 0.22, 0.22, ly, lx - 1.25)], GOLD, 10)
    lm.box(lx - 3.45, ly, lz + 2.45, 0.32, 0.34, 0.38, GOLD)
    lm.disc(lx - 3.62, ly, lz + 2.45, 0.15, 0.04, LAMPGLOW, "x", 10)
    # Hollow Walk-In Engineer Cab (front wall w/ gauges + left/right windowed walls + roof)
    lm.box(lx + 1.85, ly, lz + 0.74, 1.95, 1.90, 0.12, TEAK)
    lm.box(lx + 0.92, ly, lz + 1.75, 0.12, 1.85, 1.95, BRICK)
    for s in (-1, 1):
        lm.box(lx + 1.85, ly + s * 0.92, lz + 1.25, 1.95, 0.10, 0.95, BRICK)
        lm.box(lx + 1.85, ly + s * 0.92, lz + 2.05, 1.95, 0.06, 0.72, CLEAR_GLASS)
    lm.cbox(lx + 1.85, ly, lz + 2.78, 2.25, 2.15, 0.16, INK, 0.05)
    # Tender
    tx = lx + 4.95
    lm.box(tx, ly, lz + 0.95, 3.2, 1.80, 1.05, INK)
    lm.cbox(tx, ly, lz + 1.55, 2.8, 1.50, 0.34, COAL, 0.06)
    pl.t.text("AVALON PACIFIC", tx, ly - 0.92, lz + 1.05, 0.20, GOLD, "-y", fit=2.6)
    l_ob = pl.done()
    # Drive Wheels & Tender Wheels (axle along Y -> rotate wheel parent Z by 90 deg)
    for wx_o, rad in ((-0.75, 0.58), (0.55, 0.58), (-2.75, 0.32), (-1.95, 0.32),
                      (tx - 1.05, 0.34), (tx - 0.35, 0.34), (tx + 0.55, 0.34), (tx + 1.25, 0.34)):
        for side in (-0.72, 0.72):
            w_ob = add_avalon_wheel(f"Loco_Wheel_{wx_o}_{side}", coll, l_ob, (lx + (wx_o if wx_o < 2 else wx_o - lx), ly + side, lz + rad),
                                    r=rad, w=0.18, spokes=8, rim_col=RED if rad > 0.4 else GOLD)
            w_ob.rotation_euler.z = radians(90)
    avalon_paint(family(l_ob), tag="Locomotive"); made.append(l_ob)
    return made


def main():
    coll = fresh("DesertGhostTown_Town_Mine_Rail")
    c_st = bpy.data.collections.new("GhostTown_StreetAndSaloons")
    c_mn = bpy.data.collections.new("GhostTown_GoldMineAndRailroad")
    bpy.context.scene.collection.children.link(c_st)
    bpy.context.scene.collection.children.link(c_mn)

    build_street_and_saloons(c_st)
    build_mine_and_railroad(c_mn)

    bpy.ops.export_scene.gltf(filepath=str(HERE / "DesertGhostTown_Town_Mine_Rail.glb"), export_format="GLB", export_yup=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "DesertGhostTown_Town_Mine_Rail.blend"), compress=True)
    print(f"Exported {HERE / 'DesertGhostTown_Town_Mine_Rail.blend'} and .glb")


if __name__ == "__main__":
    main()
