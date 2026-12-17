"""Shared Avalon-style low-poly world kit for explorable architecture, interiors, vehicles, boats & NPCs.

Reuses geometry primitives, face/character assemblies, palettes and material conventions
from Avalon1928/avalon1928_kit.py and CityLife/build_more_urban_npcs.py.
"""

import math
import sys
from math import cos, pi, radians, sin, tau
from pathlib import Path

import bpy
import bmesh
from mathutils import Vector

BLENDER_ROOT = Path(__file__).resolve().parent
AVALON1928_DIR = BLENDER_ROOT / "Avalon1928"
if str(AVALON1928_DIR) not in sys.path:
    sys.path.insert(0, str(AVALON1928_DIR))

import avalon1928_kit as kit
from avalon1928_kit import (
    AMBER, BLACK, BLUSH, BRICK, CANVAS, CHROME, CLAY, COAL, COAT, CREAM,
    GLASS, GLOW, GOLD, HAIR, INK, IRIS, IRONGREEN, KNIT, LAMPGLOW, LEAF,
    MARIGOLD, MOSS, NAVY, OLIVE, PANTS, RED, RUST, SAFELIGHT, SAIL, SAND,
    SEAL, SKIN, SLATE, STEEL, STONE, STOPYELLOW, STRAW, TEAK, TEAL, TIRE,
    TRIM, WHISKERS, Builder, Piece, family, fresh, npcs, report,
)

SAND = "955841"
BEACH = "ecd3a0"
PALE = "e9dfc6"
ROOFGREEN = "4f7a6c"
LAWN = "7fa650"
HEDGE = "3f7048"
ICE = "cfe9ef"
CLEAR_GLASS = "9ad4e6"
RUST_RED = "9c3a2c"
OCHRE = "d1983e"
COPPER = "b86c43"
SAGE = "6b8c76"
PLUM = "5e3a66"
SNOW = "eef4f8"
ORANGE = "e25d24"
JUMPSUIT = "e06422"
WATER_DEEP = "174c69"
WATER_MID = "226a87"
WATER_SURFACE = "3b9db5"
WATER_FOAM = "d9f5f8"
WATER_MUD = "5e4729"
FIRE_GLOW = "ff7a1f"

TRANSLUCENT_HEXES = {CLEAR_GLASS, ICE, WATER_SURFACE, WATER_MUD}


def avalon_paint(objs, palette=None, tag="AV", emissive_hexes=kit.EMISSIVE):
    """Apply Avalon PBR materials (Roughness=0.83, emissives, and translucent glass/ice/water/mud)."""
    npcs.apply_preview_materials(
        [o for o in objs if o.type == "MESH"],
        palette or {},
        tag,
        emissive_hexes=tuple(emissive_hexes) + (FIRE_GLOW,),
    )
    trans_lins = {tuple(round(c, 3) for c in npcs.hex_to_linear(h)) for h in TRANSLUCENT_HEXES}
    water_lin = tuple(round(c, 3) for c in npcs.hex_to_linear(WATER_SURFACE))
    mud_lin = tuple(round(c, 3) for c in npcs.hex_to_linear(WATER_MUD))
    glow_lins = {
        tuple(round(c, 3) for c in npcs.hex_to_linear(GLOW)): 0.55,
        tuple(round(c, 3) for c in npcs.hex_to_linear(SAFELIGHT)): 0.45,
        tuple(round(c, 3) for c in npcs.hex_to_linear(LAMPGLOW)): 2.2,
        tuple(round(c, 3) for c in npcs.hex_to_linear(FIRE_GLOW)): 2.4,
    }
    for mat in bpy.data.materials:
        if not mat.name.startswith(tag + "_Mat"):
            continue
        bsdf = mat.node_tree.nodes.get("Principled BSDF") if mat.node_tree else None
        if not bsdf:
            continue
        if "Specular IOR Level" in bsdf.inputs:
            bsdf.inputs["Specular IOR Level"].default_value = 0.25
        c_key = tuple(round(c, 3) for c in mat.diffuse_color[:3])
        if c_key == water_lin:
            bsdf.inputs["Roughness"].default_value = 0.06
            bsdf.inputs["Alpha"].default_value = 0.66
            if "Specular IOR Level" in bsdf.inputs:
                bsdf.inputs["Specular IOR Level"].default_value = 0.55
            if hasattr(mat, "surface_render_method"):
                mat.surface_render_method = "BLENDED"
        elif c_key == mud_lin:
            bsdf.inputs["Roughness"].default_value = 0.09
            bsdf.inputs["Alpha"].default_value = 0.74
            if "Specular IOR Level" in bsdf.inputs:
                bsdf.inputs["Specular IOR Level"].default_value = 0.50
            if hasattr(mat, "surface_render_method"):
                mat.surface_render_method = "BLENDED"
        elif c_key in trans_lins:
            bsdf.inputs["Roughness"].default_value = 0.14
            bsdf.inputs["Alpha"].default_value = 0.36
            if hasattr(mat, "surface_render_method"):
                mat.surface_render_method = "BLENDED"
        for gk, pwr in glow_lins.items():
            if all(abs(a - b) < 0.015 for a, b in zip(c_key, gk)):
                bsdf.inputs["Emission Color"].default_value = (*mat.diffuse_color[:3], 1.0)
                bsdf.inputs["Emission Strength"].default_value = pwr


def clean_export_glb(filepath):
    """Strip Wardrobe vertex-color layers from baked-material meshes before GLB export."""
    for ob in bpy.data.objects:
        if ob.type == "MESH" and ob.data and ob.data.materials:
            while ob.data.color_attributes:
                ob.data.color_attributes.remove(ob.data.color_attributes[0])
    bpy.ops.export_scene.gltf(
        filepath=str(filepath),
        export_format="GLB",
        export_yup=True,
        export_vertex_color="NONE",
        export_apply=False,
    )


def build_ocean_sheet(name, coll, w, d, z_water=-0.02, nx=28, ny=24, amp=0.028, tag="WS"):
    """Build a translucent glossy undulating water surface over a modeled seabed."""
    m = Builder()
    rows = []
    for j in range(ny + 1):
        y = -d * 0.5 + d * (j / ny)
        row = []
        for i in range(nx + 1):
            x = -w * 0.5 + w * (i / nx)
            z = z_water + amp * (sin(x * 0.34 + 0.4 * cos(y * 0.25)) + 0.55 * cos(y * 0.42 - x * 0.18))
            row.append((x, y, z))
        rows.append(row)
    m.surface(rows, WATER_SURFACE, closed=False, caps=False)
    ob = m.build_mesh(name, coll)
    for poly in ob.data.polygons:
        poly.use_smooth = True
    avalon_paint([ob], tag=tag)
    return ob


# ---------------------------------------------------------------------------
# Hollow Pierced Walls & Avalon Exterior Architecture
# ---------------------------------------------------------------------------

def wall_pierced(m: Builder, p0, p1, z0, H, thick, wall_col, openings=(),
                 trim_col=CREAM, mul_col=TEAK, glass_col=CLEAR_GLASS):
    """Build a true solid hollow wall from p0->p1 with clear walk-in doorways & multi-pane windows.

    openings: list of dicts:
      {"kind": "door"|"window", "s": float_offset_from_start_or_center, "w": float, "z0": float, "z1": float, "hinge_open": deg}
    Note: s is measured from wall center (-L/2 .. +L/2).
    """
    v0, v1 = Vector((p0[0], p0[1], 0.0)), Vector((p1[0], p1[1], 0.0))
    d = v1 - v0
    L = d.length
    if L < 1e-4:
        return
    u = d / L
    # Exterior normal (+Y when u == +X? Wait: if wall runs -X->+X along +Y face, +Y is v=(-u.y, u.x)? No! (-0, 1)=+Y for +X! No wait: cross(Z, u) = (-u.y, u.x, 0) points left (North/+Y when u=(1,0)). And right hand normal (-u.y, u.x) rotated -90 is (u.y, -u.x) which points South (-Y when u=(1,0)). Let's define out = Vector((u.y, -u.x, 0)) so p0->p1 clockwise perimeter faces OUTWARD!
    out = Vector((u.y, -u.x, 0.0))
    ang = math.atan2(u.y, u.x)
    mid_xy = (v0 + v1) * 0.5

    def W(s, n_off, z):
        return mid_xy + u * s + out * n_off + Vector((0.0, 0.0, z))

    def seg_box(s0, s1, n0, n1, zb, zt, col):
        if s1 - s0 < 0.01 or zt - zb < 0.01 or n1 - n0 < 0.005:
            return
        c = W((s0 + s1) * 0.5, (n0 + n1) * 0.5, (zb + zt) * 0.5)
        m.box(c.x, c.y, c.z, s1 - s0, n1 - n0, zt - zb, col, tilt_z=ang)

    ops = sorted(openings, key=lambda o: o["s"])
    cur_s = -L * 0.5
    ht = thick * 0.5

    for op in ops:
        os_mid = op["s"]
        ow = op["w"]
        oa = max(cur_s, os_mid - ow * 0.5)
        ob = min(L * 0.5, os_mid + ow * 0.5)
        # Solid wall pier before opening
        if oa > cur_s + 0.01:
            seg_box(cur_s, oa, -ht, ht, z0, z0 + H, wall_col)

        oz0 = max(0.0, op.get("z0", 0.0))
        oz1 = min(H, op.get("z1", H * 0.78))
        # Apron below opening & header above opening
        if oz0 > 0.02:
            seg_box(oa, ob, -ht, ht, z0, z0 + oz0, wall_col)
        if oz1 < H - 0.02:
            seg_box(oa, ob, -ht, ht, z0 + oz1, z0 + H, wall_col)

        # Avalon Exterior Trim (sill, jambs, top lintel + keystone, mullions)
        t_out = ht + 0.05
        # Jamb trims
        seg_box(oa - 0.10, oa + 0.02, ht - 0.04, t_out, z0 + oz0, z0 + oz1, trim_col)
        seg_box(ob - 0.02, ob + 0.10, ht - 0.04, t_out, z0 + oz0, z0 + oz1, trim_col)
        # Lintel + central keystone
        seg_box(oa - 0.16, ob + 0.16, ht - 0.04, t_out + 0.06, z0 + oz1, z0 + oz1 + 0.16, trim_col)
        seg_box(os_mid - 0.10, os_mid + 0.10, ht - 0.02, t_out + 0.09, z0 + oz1 - 0.02, z0 + oz1 + 0.22, trim_col)

        if op["kind"] == "window":
            # Protruding sill
            seg_box(oa - 0.18, ob + 0.18, ht - 0.04, t_out + 0.10, z0 + oz0 - 0.12, z0 + oz0 + 0.02, trim_col)
            # Translucent or tinted window pane + mullions
            seg_box(oa + 0.02, ob - 0.02, -0.02, 0.02, z0 + oz0 + 0.02, z0 + oz1 - 0.02, glass_col)
            seg_box(os_mid - 0.03, os_mid + 0.03, -0.03, 0.04, z0 + oz0 + 0.02, z0 + oz1 - 0.02, mul_col)
            seg_box(oa + 0.02, ob - 0.02, -0.03, 0.04, z0 + (oz0 + oz1) * 0.5 - 0.03, z0 + (oz0 + oz1) * 0.5 + 0.03, mul_col)
        elif op["kind"] == "door":
            # Stone threshold step outside door
            seg_box(oa - 0.20, ob + 0.20, ht, ht + 0.42, z0, z0 + 0.10, STONE)
            # Swung-open wooden/steel door leaf (hinged at oa edge, open into room so walk-in path is wide open!)
            open_ang = op.get("hinge_open", 72.0)
            if open_ang != 0:
                leaf_w = min(ow - 0.06, 0.95)
                door_col = op.get("door_col", CLAY)
                hinge_p = W(oa + 0.04, -ht + 0.06, z0 + (oz0 + oz1) * 0.5)
                rad = ang + radians(open_ang)
                lc = hinge_p + Vector((math.cos(rad), math.sin(rad), 0.0)) * (leaf_w * 0.5)
                m.box(lc.x, lc.y, lc.z, leaf_w, 0.07, oz1 - oz0 - 0.04, door_col, tilt_z=rad)
                # Glass upper lite in open door + brass handle
                m.box(lc.x, lc.y, z0 + oz0 + (oz1 - oz0) * 0.65, leaf_w * 0.58, 0.08, (oz1 - oz0) * 0.32, glass_col, tilt_z=rad)
                kc = hinge_p + Vector((math.cos(rad), math.sin(rad), 0.0)) * (leaf_w * 0.85)
                m.ball(kc.x, kc.y, z0 + 0.98, 0.045, GOLD, 6, 4)

        cur_s = max(cur_s, ob)

    if cur_s < L * 0.5 - 0.01:
        seg_box(cur_s, L * 0.5, -ht, ht, z0, z0 + H, wall_col)


def build_quoins(m: Builder, x, y, w, d, z0, h, col1=CREAM, col2=TEAK, rot_z=0.0):
    cr, sr = cos(rot_z), sin(rot_z)
    n_q = max(2, int((h - 0.15) / 0.45))
    for sx in (-1, 1):
        for sy in (-1, 1):
            for k in range(n_q):
                lx = sx * (w * 0.5 - 0.14)
                ly = sy * (d * 0.5 - 0.14)
                wx = x + lx * cr - ly * sr
                wy = y + lx * sr + ly * cr
                qw = 0.36 if k % 2 else 0.44
                m.box(wx, wy, z0 + 0.24 + 0.45 * k, qw, qw, 0.42, col1 if k % 2 else col2, tilt_z=rot_z)


def build_cornice(m: Builder, x, y, z, w, d, col=CREAM, cap_col=INK, rot_z=0.0):
    m.box(x, y, z, w + 0.28, d + 0.28, 0.22, cap_col, tilt_z=rot_z)
    m.box(x, y, z - 0.18, w + 0.36, d + 0.36, 0.14, col, tilt_z=rot_z)
    # Dentil blocks along front/back & sides
    cr, sr = cos(rot_z), sin(rot_z)
    nx = max(4, int(w / 0.52))
    for side in (-1, 1):
        for k in range(nx):
            lx = -w * 0.5 + (k + 0.5) * (w / nx)
            ly = side * (d * 0.5 + 0.10)
            m.box(x + lx * cr - ly * sr, y + lx * sr + ly * cr, z - 0.32, 0.18, 0.18, 0.16, col, tilt_z=rot_z)


def build_awning_strip(m: Builder, x, y, z, w, d_face, out=1.1, drop=0.38, c1=RED, c2=CREAM, rot_z=0.0):
    """Striped Avalon canvas awning projecting on -Y (or rotated) facade."""
    cr, sr = cos(rot_z), sin(rot_z)
    n = max(4, round(w / 0.48))
    st = w / n
    def W(lx, ly, lz):
        return (x + lx * cr - ly * sr, y + lx * sr + ly * cr, z + lz)
    for k in range(n):
        lx0 = -w * 0.5 + k * st
        lx1 = lx0 + st
        c = c1 if k % 2 == 0 else c2
        m.surface([
            [W(lx0, d_face, d_off), W(lx1, d_face, d_off), W(lx1, d_face - out, -drop + d_off), W(lx0, d_face - out, -drop + d_off)]
            for d_off in (0.0, 0.08)
        ], c)
        vx, vy, vz = W((lx0 + lx1) * 0.5, d_face - out, -drop - 0.10)
        m.box(vx, vy, vz, st, 0.05, 0.22, c, tilt_z=rot_z)


def build_signboard_3d(p: Piece, words, x, y, z, w, h=0.72, bg=NAVY, trim=AMBER, ink=GOLD, facing="-y", rot_z=0.0):
    cr, sr = cos(rot_z), sin(rot_z)
    dy = -0.14 if facing == "-y" else 0.14
    sx, sy = x - dy * sr, y + dy * cr
    p.m.box(sx, sy, z, w + 0.1, 0.24, h, bg, tilt_z=rot_z)
    for s in (-1, 1):
        p.m.box(sx, sy, z + s * (h * 0.5 - 0.04), w + 0.16, 0.28, 0.08, trim, tilt_z=rot_z)
    tdy = (-0.27 if facing == "-y" else 0.27)
    tx, ty = x - tdy * sr, y + tdy * cr
    # Support world-rotated text face via canonical -y/+y then rotate around origin if needed; simplest if facing aligned or using helper
    if abs(rot_z) < 0.05:
        p.t.text(words, tx, ty, z, h * 0.62, ink, facing, fit=w - 0.45)
    elif abs(abs(rot_z) - pi) < 0.05:
        f_opp = "+y" if facing == "-y" else "-y"
        p.t.text(words, tx, ty, z, h * 0.62, ink, f_opp, fit=w - 0.45)
    else:
        # fallback +x/-x
        f_x = "+x" if math.sin(rot_z) > 0 else "-x"
        p.t.text(words, tx, ty, z, h * 0.62, ink, f_x, fit=w - 0.45)


def build_goosenecks(m: Builder, xs, x0, y0, z0, dir_y=-1.0):
    for lx in xs:
        x = x0 + lx
        m.strand([(x, y0, z0, 0.025), (x, y0 + dir_y * 0.22, z0 + 0.18, 0.025),
                  (x, y0 + dir_y * 0.52, z0 + 0.14, 0.025), (x, y0 + dir_y * 0.62, z0, 0.025)], INK, 5)
        m.cone(x, y0 + dir_y * 0.62, z0 - 0.18, 0.18, 0.05, 0.20, INK, n=8)
        m.ball(x, y0 + dir_y * 0.62, z0 - 0.18, 0.08, LAMPGLOW, 7, 4)


# ---------------------------------------------------------------------------
# Walkable Interior Architecture & Props
# ---------------------------------------------------------------------------

def furn_staircase(m: Builder, p0, p1, z0, z1, width=0.95, col_step=TEAK, col_rail=INK):
    v0, v1 = Vector((p0[0], p0[1], z0)), Vector((p1[0], p1[1], z1))
    d = v1 - v0
    steps = max(5, int((z1 - z0) / 0.26))
    ang = math.atan2(d.y, d.x)
    step_len = math.hypot(d.x, d.y) / steps
    for i in range(steps):
        t = (i + 0.5) / steps
        sp = v0.lerp(v1, t)
        m.box(sp.x, sp.y, sp.z, step_len + 0.04, width, 0.07, col_step, tilt_z=ang)
    # Two handrail lines
    side = Vector((-d.y, d.x, 0)).normalized() * (width * 0.45)
    for s in (-1, 1):
        m.rod(tuple(v0 + side * s + Vector((0, 0, 0.85))), tuple(v1 + side * s + Vector((0, 0, 0.85))), 0.028, col_rail, 5)
        m.rod(tuple(v0 + side * s), tuple(v0 + side * s + Vector((0, 0, 0.88))), 0.03, col_rail, 5)
        m.rod(tuple(v1 + side * s), tuple(v1 + side * s + Vector((0, 0, 0.88))), 0.03, col_rail, 5)


def furn_table_and_stools(m: Builder, x, y, z0, top_col=TEAK, stool_col=RED, n_stools=4):
    m.lathe([(z0, 0.24, 0.24, y, x), (z0 + 0.06, 0.08, 0.08, y, x), (z0 + 0.72, 0.07, 0.07, y, x)], INK, 8)
    m.disc(x, y, z0 + 0.75, 0.55, 0.06, top_col, "z", 12)
    m.lathe([(z0 + 0.78, 0.08, 0.08, y, x), (z0 + 0.96, 0.08, 0.08, y, x)], LAMPGLOW, 8)
    for i in range(n_stools):
        a = i * tau / n_stools + 0.4
        sx, sy = x + cos(a) * 0.75, y + sin(a) * 0.75
        m.rod((sx, sy, z0), (sx, sy, z0 + 0.48), 0.04, INK, 6)
        m.disc(sx, sy, z0 + 0.50, 0.18, 0.06, stool_col, "z", 10)


def furn_bar_counter(m: Builder, x, y, z0, length=3.2, col_body=CLAY, col_top=TEAK, rot_z=0.0):
    m.box(x, y, z0 + 0.52, length, 0.58, 1.04, col_body, tilt_z=rot_z)
    m.box(x, y, z0 + 1.07, length + 0.14, 0.72, 0.08, col_top, tilt_z=rot_z)
    cr, sr = cos(rot_z), sin(rot_z)
    # Footrail & stools in front (-Y local)
    m.rod((x - length * 0.48 * cr, y - length * 0.48 * sr, z0 + 0.16),
          (x + length * 0.48 * cr, y + length * 0.48 * sr, z0 + 0.16), 0.025, GOLD, 6)
    for k in range(3):
        lx = -length * 0.34 + k * (length * 0.34)
        sx = x + lx * cr - (-0.65) * sr
        sy = y + lx * sr + (-0.65) * cr
        m.rod((sx, sy, z0), (sx, sy, z0 + 0.65), 0.04, INK, 6)
        m.disc(sx, sy, z0 + 0.68, 0.19, 0.06, RED, "z", 10)


def furn_bed(m: Builder, x, y, z0, col_frame=INK, col_blanket=NAVY, rot_z=0.0):
    m.box(x, y, z0 + 0.28, 1.78, 0.86, 0.12, col_frame, tilt_z=rot_z)
    m.box(x, y, z0 + 0.42, 1.70, 0.78, 0.18, CREAM, tilt_z=rot_z)
    m.box(x + 0.24 * cos(rot_z), y + 0.24 * sin(rot_z), z0 + 0.44, 1.15, 0.80, 0.19, col_blanket, tilt_z=rot_z)
    m.box(x - 0.62 * cos(rot_z), y - 0.62 * sin(rot_z), z0 + 0.54, 0.34, 0.58, 0.10, SAIL, tilt_z=rot_z)
    for sx in (-0.84, 0.84):
        for sy in (-0.38, 0.38):
            wx = x + sx * cos(rot_z) - sy * sin(rot_z)
            wy = y + sx * sin(rot_z) + sy * cos(rot_z)
            m.rod((wx, wy, z0), (wx, wy, z0 + 0.55), 0.035, col_frame, 6)


def furn_desk_and_chair(m: Builder, x, y, z0, col_desk=TEAK, has_monitor=False, rot_z=0.0):
    cr, sr = cos(rot_z), sin(rot_z)
    m.box(x, y, z0 + 0.74, 1.35, 0.72, 0.07, col_desk, tilt_z=rot_z)
    for side in (-0.52, 0.52):
        wx = x + side * cr
        wy = y + side * sr
        m.box(wx, wy, z0 + 0.36, 0.26, 0.64, 0.72, col_desk, tilt_z=rot_z)
    # Swivel chair behind desk (+Y local)
    cx, cy = x - 0.65 * sr, y + 0.65 * cr
    m.rod((cx, cy, z0), (cx, cy, z0 + 0.45), 0.045, STEEL, 6)
    m.box(cx, cy, z0 + 0.48, 0.46, 0.46, 0.08, CLAY, tilt_z=rot_z)
    m.box(cx - 0.20 * sr, cy + 0.20 * cr, z0 + 0.76, 0.44, 0.08, 0.50, CLAY, tilt_z=rot_z)
    if has_monitor:
        for mx_o in (-0.34, 0.34):
            mx, my = x + mx_o * cr, y + mx_o * sr
            m.box(mx, my, z0 + 1.02, 0.52, 0.06, 0.34, INK, tilt_z=rot_z)
            m.box(mx, my - 0.035 * cr, z0 + 1.02, 0.44, 0.02, 0.26, "4ef0ff", tilt_z=rot_z)
    else:
        m.lathe([(z0 + 0.78, 0.12, 0.12, y, x + 0.35 * cr), (z0 + 1.02, 0.03, 0.03, y, x + 0.35 * cr)], GOLD, 8)
        m.cone(x + 0.35 * cr, y, z0 + 0.98, 0.16, 0.06, 0.14, LEAF, n=8)


def furn_barrel(m: Builder, x, y, z0=0.0, r=0.28, h=0.76, col=CLAY):
    m.lathe([(z0 + t * h, r * k, r * k, y, x) for t, k in ((0, 0.82), (0.25, 0.97), (0.5, 1.0), (0.75, 0.97), (1, 0.82))], col, 10)
    for t in (0.20, 0.78):
        m.band(z0 + t * h, r * 0.99, r * 0.99, 0.045, INK, y, x, 10)


# ---------------------------------------------------------------------------
# Avalon Vehicles & Wheels (exact PoliceForce / Avalon1928 design language)
# ---------------------------------------------------------------------------

def add_avalon_wheel(name, coll, parent, at, r=0.44, w=0.24, spokes=8, rim_col=CREAM, wood=False):
    m = Builder()
    tw = w if not wood else w * 0.65
    m.surface([[(x, rr * cos(t * tau / 18), rr * sin(t * tau / 18)) for t in range(18)]
               for x, rr in ((-tw * 0.5, r * 0.86), (-tw * 0.5 + 0.04, r), (tw * 0.5 - 0.04, r), (tw * 0.5, r * 0.86))],
              TIRE if not wood else STEEL)
    for s in (-1, 1):
        x = s * tw * 0.5
        m.disc(x, 0, 0, r * (0.68 if not wood else 0.86), 0.025, rim_col, "x", 16)
        m.disc(x + s * 0.012, 0, 0, r * (0.54 if not wood else 0.74), 0.025, SEAL if not wood else INK, "x", 14)
        for k in range(spokes):
            a = k * tau / spokes
            m.rod((x + s * 0.028, 0, 0), (x + s * 0.024, r * 0.62 * cos(a), r * 0.62 * sin(a)),
                  0.024 if not wood else 0.032, CHROME if not wood else rim_col, 4)
        m.disc(x + s * 0.035, 0, 0, r * 0.17, 0.05, GOLD if wood else CHROME, "x", 8)
    ob = m.build_mesh(name, coll)
    ob.parent, ob.location = parent, at
    return ob


def add_fender_and_well(m: Builder, x, y, z, r, col, w=0.34):
    """Avalon arched wheel mudguard + dark wheel well."""
    m.surface([[(x - w * 0.5, y + q * cos(k * pi / 9), z + q * sin(k * pi / 9)),
                (x + w * 0.5, y + q * cos(k * pi / 9), z + q * sin(k * pi / 9)),
                (x + w * 0.5, y + (q + 0.06) * cos(k * pi / 9), z + (q + 0.06) * sin(k * pi / 9)),
                (x - w * 0.5, y + (q + 0.06) * cos(k * pi / 9), z + (q + 0.06) * sin(k * pi / 9))]
               for k in range(10) for q in (r + 0.06,)], col)
    # Dark inner wheel well liner
    m.surface([[(x + d, y + r * cos(k * pi / 10), z + r * sin(k * pi / 10)) for k in range(11)] +
               [(x + d, y - r, z - 0.10), (x + d, y + r, z - 0.10)] for d in (-w * 0.35, w * 0.35)], SEAL)


# ---------------------------------------------------------------------------
# Avalon Expressive Characters (reuses npcs.build_npc cleanly)
# ---------------------------------------------------------------------------

def build_avalon_npc(coll, nid, pos, rot_z, outfit, hat, glasses, prop, skin, hair, iris, coat, trim, pants,
                     knit=CREAM, extra=None):
    """Build a crisp expressive Avalon character on a small grounded disc or standalone."""
    cfg = {"id": nid, "outfit": outfit, "hat": hat, "glasses": glasses, "prop": prop}
    if extra:
        cfg.update(extra)
    parts = npcs.build_npc(coll, cfg)
    npcs.assemble_character(nid, parts, (pos[0], pos[1]), pos[2], coll)
    root = parts.get("Root") or next(iter(parts.values()))
    root.rotation_euler.z = rot_z
    pal = {
        SKIN: skin, HAIR: hair, WHISKERS: hair,
        IRIS: iris, BLUSH: "d88269",
        COAT: coat, PANTS: pants, TRIM: trim, KNIT: knit,
    }
    avalon_paint(list(parts.values()), pal, tag=nid)
    return root


# ---------------------------------------------------------------------------
# Authentic Avalon Game-Art Scenery, Masonry & Interior Helpers
# ---------------------------------------------------------------------------

def add_avalon_tree(m: Builder, x, y, z=0.0, scale=1.0, trunk_col=TEAK, leaf_col=LEAF):
    """Low-poly faceted Avalon broadleaf tree matching Story & MedievalKingdom foliage."""
    m.rod((x, y, z), (x, y, z + 1.55 * scale), 0.14 * scale, trunk_col, 7)
    for ox, oy, oz, rr, cc in (
        (0.0,          0.0,          2.35 * scale, 0.92 * scale, leaf_col),
        (-0.55 * scale, 0.25 * scale, 1.95 * scale, 0.68 * scale, HEDGE),
        (0.50 * scale, -0.30 * scale, 2.05 * scale, 0.65 * scale, leaf_col),
        (0.05 * scale,  0.42 * scale, 2.65 * scale, 0.62 * scale, LAWN),
    ):
        m.ball(x + ox, y + oy, z + oz, rr, cc, 7, 5)


def add_pine_tree(m: Builder, x, y, z=0.0, scale=1.0, trunk_col=TEAK, needle_col=HEDGE):
    """Tiered alpine evergreen pine tree matching SnowMountain slopes."""
    m.rod((x, y, z), (x, y, z + 1.0 * scale), 0.13 * scale, trunk_col, 7)
    for tier_z, r_b, h_c, col_t in (
        (0.75 * scale, 1.05 * scale, 1.35 * scale, needle_col),
        (1.60 * scale, 0.82 * scale, 1.25 * scale, OLIVE),
        (2.40 * scale, 0.56 * scale, 1.15 * scale, needle_col),
    ):
        m.cone(x, y, z + tier_z, r_b, 0.04, h_c, col_t, n=8)


def add_avalon_lamp(m: Builder, x, y, z=0.0, h=3.6, post_col=INK):
    """Ornate 3-globe wrought-iron Avalon plaza & promenade lamppost."""
    m.lathe([(z, 0.22, 0.22, y, x), (z + 0.35, 0.16, 0.16, y, x)], post_col, 8)
    m.rod((x, y, z + 0.3), (x, y, z + h), 0.075, post_col, 8)
    m.box(x, y, z + h - 0.18, 0.68, 0.08, 0.08, post_col)
    m.ball(x, y, z + h + 0.18, 0.17, LAMPGLOW, 8, 5)
    for sx in (-0.34, 0.34):
        m.ball(x + sx, y, z + h + 0.02, 0.14, LAMPGLOW, 7, 4)


def add_flower_box(m: Builder, x, y, z, w=1.4, facing="-y", rot_z=0.0):
    """Timber window flower box with colorful Avalon blossoms."""
    cr, sr = cos(rot_z), sin(rot_z)
    dy = -0.18 if facing == "-y" else 0.18
    bx, by = x - dy * sr, y + dy * cr
    m.box(bx, by, z, w, 0.28, 0.22, TEAK, tilt_z=rot_z)
    m.box(bx, by, z + 0.13, w - 0.08, 0.22, 0.08, HEDGE, tilt_z=rot_z)
    n_f = max(3, int(w / 0.32))
    for k in range(n_f):
        lx = -w * 0.36 + k * (w * 0.72 / max(1, n_f - 1))
        fx, fy = bx + lx * cr, by + lx * sr
        m.ball(fx, fy, z + 0.20, 0.09, (RED, GOLD, PLUM, SNOW)[k % 4], 6, 4)


def add_gable_roof(mr: Builder, m_gable: Builder, cx, cy, z_eave, w, d, pitch_h=1.8,
                   roof_col=ROOFGREEN, gable_col=PALE, trim_col=CREAM, ridge_axis="y"):
    """Pitched gable roof slopes on `mr` (*_Roof) + solid triangular gable tympanum infills."""
    slope_len = math.hypot((w if ridge_axis == "y" else d) * 0.5 + 0.35, pitch_h)
    ang = math.atan2(pitch_h, (w if ridge_axis == "y" else d) * 0.5)
    if ridge_axis == "y":
        dx_c = (w * 0.25 + 0.16)
        cz_c = z_eave + pitch_h * 0.5
        mr.box(cx - dx_c, cy, cz_c, slope_len, d + 0.55, 0.18, roof_col, tilt_y= ang)
        mr.box(cx + dx_c, cy, cz_c, slope_len, d + 0.55, 0.18, roof_col, tilt_y=-ang)
        mr.box(cx, cy, z_eave + pitch_h + 0.08, 0.24, d + 0.62, 0.18, trim_col)
        # Solid closed gable end triangles + raking fascia inside mr (so cutaway hides whole attic cleanly!)
        for sy in (cy - d * 0.5 + 0.10, cy + d * 0.5 - 0.10):
            mr.surface([
                [(cx - w * 0.5, sy - 0.12, z_eave), (cx + w * 0.5, sy - 0.12, z_eave), (cx, sy - 0.12, z_eave + pitch_h)],
                [(cx - w * 0.5, sy + 0.12, z_eave), (cx + w * 0.5, sy + 0.12, z_eave), (cx, sy + 0.12, z_eave + pitch_h)],
            ], gable_col)
    else:
        dy_c = (d * 0.25 + 0.16)
        cz_c = z_eave + pitch_h * 0.5
        mr.box(cx, cy - dy_c, cz_c, w + 0.55, slope_len, 0.18, roof_col, tilt_x= ang)
        mr.box(cx, cy + dy_c, cz_c, w + 0.55, slope_len, 0.18, roof_col, tilt_x=-ang)
        mr.box(cx, cy, z_eave + pitch_h + 0.08, w + 0.62, 0.24, 0.18, trim_col)
        for sx in (cx - w * 0.5 + 0.10, cx + w * 0.5 - 0.10):
            mr.surface([
                [(sx - 0.12, cy - d * 0.5, z_eave), (sx - 0.12, cy + d * 0.5, z_eave), (sx - 0.12, cy, z_eave + pitch_h)],
                [(sx + 0.12, cy - d * 0.5, z_eave), (sx + 0.12, cy + d * 0.5, z_eave), (sx + 0.12, cy, z_eave + pitch_h)],
            ], gable_col)


def add_ashlar_relief(m: Builder, x0, y0, x1, y1, z0, z1, normal_dir="-y", col=STONE):
    """Scattered projecting ashlar masonry blocks matching MedievalKingdom castle stonework."""
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy)
    if L < 1.0:
        return
    ang = math.atan2(dy, dx)
    nx = 0.10 if normal_dir == "+x" else (-0.10 if normal_dir == "-x" else 0.0)
    ny = 0.10 if normal_dir == "+y" else (-0.10 if normal_dir == "-y" else 0.0)
    n_blocks = max(3, int(L / 1.8))
    for k in range(n_blocks):
        t = (k + 0.5) / n_blocks
        bz = z0 + 0.45 + ((k * 1.37) % max(0.6, (z1 - z0 - 0.9)))
        m.box(x0 + dx * t + nx, y0 + dy * t + ny, bz, 0.68 if k % 2 == 0 else 0.92, 0.14, 0.34, col, tilt_z=ang)


def add_wainscot_and_tile_floor(m: Builder, cx, cy, z0, w, d, c1=CREAM, c2=SLATE, wainscot=NAVY, rail=TEAK, include_floor=True):
    """Checkered Avalon floor + rich interior wainscoting dado rail around perimeter walls."""
    if include_floor:
        nx = max(4, int(w / 1.0))
        ny = max(4, int(d / 1.0))
        tw, td = (w - 0.45) / nx, (d - 0.45) / ny
        for i in range(nx):
            for j in range(ny):
                col_t = c1 if (i + j) % 2 == 0 else c2
                tx = cx - (w - 0.45) * 0.5 + (i + 0.5) * tw
                ty = cy - (d - 0.45) * 0.5 + (j + 0.5) * td
                m.box(tx, ty, z0 + 0.015, tw - 0.02, td - 0.02, 0.03, col_t)
    # Interior dado wainscot + oak chair rail (set 0.14 inside walls)
    iw, id_ = w - 0.48, d - 0.48
    for sx in (-iw * 0.5, iw * 0.5):
        m.box(cx + sx, cy, z0 + 0.38, 0.06, id_, 0.72, wainscot)
        m.box(cx + sx, cy, z0 + 0.76, 0.08, id_, 0.06, rail)
    for sy in (-id_ * 0.5, id_ * 0.5):
        m.box(cx, cy + sy, z0 + 0.38, iw, 0.06, 0.72, wainscot)
        m.box(cx, cy + sy, z0 + 0.76, iw, 0.08, 0.06, rail)


def add_bunting_strand(m: Builder, p0, p1, sag=0.45, colors=(RED, GOLD, TEAL, CREAM)):
    """Overhead triangular festival bunting line matching MedievalKingdom & Bell Street."""
    dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
    L = math.hypot(dx, dy)
    n = max(5, int(L / 1.1))
    yaw = math.atan2(dy, dx)
    for i in range(n):
        t0, t1 = i / n, (i + 1) / n
        z_s0 = -sag * 4 * t0 * (1.0 - t0)
        z_s1 = -sag * 4 * t1 * (1.0 - t1)
        x0, y0, z0 = p0[0] + dx * t0, p0[1] + dy * t0, p0[2] + dz * t0 + z_s0
        x1, y1, z1 = p0[0] + dx * t1, p0[1] + dy * t1, p0[2] + dz * t1 + z_s1
        m.rod((x0, y0, z0), (x1, y1, z1), 0.018, INK, 4)
        xm, ym, zm = (x0 + x1) * 0.5, (y0 + y1) * 0.5, (z0 + z1) * 0.5
        m.box(xm, ym, zm - 0.16, 0.36, 0.04, 0.30, colors[i % len(colors)], tilt_z=yaw)


def add_slatted_counter(m: Builder, x, y, z0, length=3.2, col_body=NAVY, col_slat=TEAK, col_top=CREAM, rot_z=0.0):
    """Story-mode slatted reception/shop counter with glowing edge trim & brass foot rail."""
    cr, sr = cos(rot_z), sin(rot_z)
    def W(lx, ly, lz):
        return (x + lx * cr - ly * sr, y + lx * sr + ly * cr, z0 + lz)
    m.box(x, y, z0 + 0.54, length, 0.78, 1.08, col_body, tilt_z=rot_z)
    n = max(4, int(length / 0.24))
    for k in range(n):
        lx = -length * 0.5 + (k + 0.5) * (length / n)
        wx, wy, wz = W(lx, -0.41, 0.54)
        m.box(wx, wy, wz, 0.12, 0.05, 0.82, col_slat, tilt_z=rot_z)
    tcx, tcy, tcz = W(0.0, -0.04, 1.12)
    m.cbox(tcx, tcy, tcz, length + 0.22, 0.96, 0.10, col_top, 0.03)
    gcx, gcy, gcz = W(0.0, -0.43, 1.02)
    m.box(gcx, gcy, gcz, length - 0.12, 0.04, 0.04, LAMPGLOW, tilt_z=rot_z)
    r0, r1 = W(-length * 0.48, -0.58, 0.17), W(length * 0.48, -0.58, 0.17)
    m.rod(r0, r1, 0.028, GOLD, 6)


# ---------------------------------------------------------------------------
# Authentic Avalon1928 / ScienceMuseum / SnowMountain Facade Craftsmanship
# ---------------------------------------------------------------------------

def _face_frame(facing):
    """Return local (right_vec, out_vec, tilt_z) for '-y', '+y', '+x', '-x' facades."""
    if facing == "-y":
        return (1.0, 0.0), (0.0, -1.0), 0.0
    if facing == "+y":
        return (-1.0, 0.0), (0.0, 1.0), pi
    if facing == "+x":
        return (0.0, 1.0), (1.0, 0.0), pi * 0.5
    return (0.0, -1.0), (-1.0, 0.0), -pi * 0.5


def add_avalon_window(m: Builder, x, y, z, w=1.75, h=2.24, facing="-y", trim=CREAM, glass=GLASS, sash=TEAK, bars=1, keystone=True):
    """Authentic Avalon1928 multi-layer window w/ casing, recessed mullions, projected sill & keystone lintel."""
    rx, ry = _face_frame(facing)[0]
    ox, oy = _face_frame(facing)[1]
    tz = _face_frame(facing)[2]
    def P(u, n, dz):
        return (x + rx * u + ox * n, y + ry * u + oy * n, z + dz)
    m.box(*P(0, 0.02, 0), w + 0.25, 0.20, h + 0.26, trim, tilt_z=tz)
    m.box(*P(0, 0.06, 0), w, 0.20, h, glass, tilt_z=tz)
    for k in range(bars):
        u = (k + 1) * w / (bars + 1) - w * 0.5
        m.box(*P(u, 0.16, 0), 0.07, 0.06, h, sash, tilt_z=tz)
    m.box(*P(0, 0.17, 0.05), w, 0.06, 0.10, sash, tilt_z=tz)
    m.box(*P(0, 0.14, -h * 0.5 - 0.14), w + 0.42, 0.40, 0.13, trim, tilt_z=tz)
    if keystone:
        m.box(*P(0, 0.10, h * 0.5 + 0.22), w + 0.42, 0.30, 0.22, trim, tilt_z=tz)
        m.box(*P(0, 0.16, h * 0.5 + 0.24), 0.24, 0.34, 0.34, trim, tilt_z=tz)


def add_avalon_corner_quoins(m: Builder, cx, cy, w, d, z0, z1, c1=CREAM, c2=TEAK):
    """Alternating stepped rusticated quoins on all 4 vertical building corners (Avalon1928 style)."""
    n_q = max(3, int((z1 - z0 - 0.2) / 0.5))
    hw, hd = w * 0.5, d * 0.5
    for k in range(n_q):
        kz = z0 + 0.28 + k * 0.5
        col = c1 if k % 2 else c2
        bw = 0.38 if k % 2 else 0.48
        for sx in (-1, 1):
            for sy in (-1, 1):
                m.box(cx + sx * (hw - bw * 0.42), cy + sy * (hd + 0.02), kz, bw, 0.28, 0.46, col)
                m.box(cx + sx * (hw + 0.02), cy + sy * (hd - bw * 0.42), kz, 0.28, bw, 0.46, col)


def add_avalon_dentil_cornice(m: Builder, cx, cy, w, d, z_top, col=CREAM, cap=INK):
    """Stepped Avalon1928 cornice w/ dark parapet cap, projecting crown fillets & rhythmic dentil brackets."""
    m.box(cx, cy, z_top, w + 0.26, d + 0.30, 0.30, cap)
    m.box(cx, cy, z_top - 0.24, w + 0.34, d + 0.36, 0.20, col)
    m.box(cx, cy, z_top - 0.50, w + 0.16, d + 0.20, 0.34, col)
    for facing, span, depth_off, swap in (("-y", w, -d * 0.5 - 0.22, False), ("+y", w, d * 0.5 + 0.22, False),
                                          ("-x", d, -w * 0.5 - 0.22, True),  ("+x", d, w * 0.5 + 0.22, True)):
        n = max(4, int(span / 0.5))
        for k in range(n):
            t = (k + 0.5) * span / n - span * 0.5
            px = cx + (depth_off if swap else t)
            py = cy + (t if swap else depth_off)
            m.box(px, py, z_top - 0.42, 0.18 if swap else 0.20, 0.20 if swap else 0.18, 0.18, col)


def add_avalon_awning_valance(m: Builder, cx, cy, z_top, w, facing="-y", c1=RED, c2=CREAM, out=1.15):
    """Sloped striped fabric awning w/ vertical scalloped valance fringe (1928_buildings_2.png!)."""
    rx, ry = _face_frame(facing)[0]
    ox, oy = _face_frame(facing)[1]
    tz = _face_frame(facing)[2]
    n = max(4, round(w / 0.5))
    st = w / n
    for k in range(n):
        u = (k + 0.5) * st - w * 0.5
        c = c1 if k % 2 else c2
        px0, py0 = cx + rx * (u - st * 0.5), cy + ry * (u - st * 0.5)
        px1, py1 = cx + rx * (u + st * 0.5), cy + ry * (u + st * 0.5)
        m.surface([
            [(px0, py0, z_top + d), (px1, py1, z_top + d),
             (px1 + ox * out, py1 + oy * out, z_top - 0.42 + d), (px0 + ox * out, py0 + oy * out, z_top - 0.42 + d)]
            for d in (0.0, 0.09)
        ], c)
        m.box(cx + rx * u + ox * out, cy + ry * u + oy * out, z_top - 0.50, st, 0.05, 0.26, c, tilt_z=tz)


def add_pediment_portico(m: Builder, cx, cy, z0, w=8.2, d=2.6, col_h=4.6, pitch_h=1.8, facing="-y", wall=PALE, trim=CREAM, roof=ROOFGREEN, n_cols=4):
    """Classical ScienceMuseum / Exchange portico w/ tapered columns, plinths, entablature & triangular tympanum."""
    rx, ry = _face_frame(facing)[0]
    ox, oy = _face_frame(facing)[1]
    tz = _face_frame(facing)[2]
    m.box(cx + ox * (d * 0.5), cy + oy * (d * 0.5), z0 + 0.16, w + 0.6, d + 0.4, 0.32, STONE, tilt_z=tz)
    for k in range(n_cols):
        u = -w * 0.42 + k * (w * 0.84 / max(1, n_cols - 1))
        kx, ky = cx + rx * u + ox * (d - 0.45), cy + ry * u + oy * (d - 0.45)
        m.box(kx, ky, z0 + 0.48, 0.64, 0.64, 0.34, trim, tilt_z=tz)
        m.lathe([(z0 + 0.65, 0.22, 0.22, ky, kx), (z0 + col_h - 0.25, 0.17, 0.17, ky, kx)], trim, 12)
        m.box(kx, ky, z0 + col_h - 0.10, 0.62, 0.62, 0.26, trim, tilt_z=tz)
    # Entablature beam + Pitched pediment roof & solid tympanum emblem
    z_ent = z0 + col_h + 0.32
    m.box(cx + ox * (d * 0.5), cy + oy * (d * 0.5), z_ent, w + 0.45, d + 0.45, 0.64, trim, tilt_z=tz)
    m.surface([
        [(cx + rx * (-w * 0.52) + ox * j, cy + ry * (-w * 0.52) + oy * j, z_ent + 0.32),
         (cx + rx * ( w * 0.52) + ox * j, cy + ry * ( w * 0.52) + oy * j, z_ent + 0.32),
         (cx + ox * j, cy + oy * j, z_ent + 0.32 + pitch_h)]
        for j in (0.0, d + 0.3)
    ], wall)
    m.disc(cx + ox * (d + 0.34), cy + oy * (d + 0.34), z_ent + 0.32 + pitch_h * 0.45, 0.52, 0.10, GOLD, "y" if facing in ("-y", "+y") else "x", 12)


def add_timber_truss_frieze(m: Builder, cx, cy, z_bot, w, d, facing="-y", timber=CLAY, wall=PALE):
    """Half-timbered cross-braced frieze band (SnowMountain/lodge_front.png!) along top wall apron."""
    rx, ry = _face_frame(facing)[0]
    ox, oy = _face_frame(facing)[1]
    tz = _face_frame(facing)[2]
    m.box(cx + ox * 0.04, cy + oy * 0.04, z_bot + 0.04, w, 0.14, 0.08, timber, tilt_z=tz)
    m.box(cx + ox * 0.04, cy + oy * 0.04, z_bot + 0.72, w, 0.14, 0.08, timber, tilt_z=tz)
    n_b = max(4, int(w / 1.2))
    bw = w / n_b
    for k in range(n_b):
        u0 = -w * 0.5 + k * bw
        u1 = u0 + bw
        um = (u0 + u1) * 0.5
        m.box(cx + rx * u0 + ox * 0.04, cy + ry * u0 + oy * 0.04, z_bot + 0.38, 0.09, 0.12, 0.68, timber, tilt_z=tz)
        if k % 2 == 0:
            m.rod((cx + rx * u0 + ox * 0.04, cy + ry * u0 + oy * 0.04, z_bot + 0.06),
                  (cx + rx * u1 + ox * 0.04, cy + ry * u1 + oy * 0.04, z_bot + 0.70), 0.04, timber, 5)
            m.rod((cx + rx * u1 + ox * 0.04, cy + ry * u1 + oy * 0.04, z_bot + 0.06),
                  (cx + rx * u0 + ox * 0.04, cy + ry * u0 + oy * 0.04, z_bot + 0.70), 0.04, timber, 5)


