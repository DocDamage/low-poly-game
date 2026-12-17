"""High-detail low-poly Desert Ghost Town builder (Blender 5.3).

Outputs:
  DesertGhostTown_Town_Mine_Rail.blend
  DesertGhostTown_Town_Mine_Rail.glb

Collections:
  - GhostTown_StreetAndSaloons
  - GhostTown_GoldMineAndRailroad
"""

import math
import os
import random
import bpy
import bmesh
from mathutils import Matrix, Vector

OUT_DIR = r"f:\dev\lowpoly world\WorldBuilder\tools\blender\DesertGhostTown"
BLEND_PATH = os.path.join(OUT_DIR, "DesertGhostTown_Town_Mine_Rail.blend")
GLB_PATH = os.path.join(OUT_DIR, "DesertGhostTown_Town_Mine_Rail.glb")


def hex_lin(h: str):
    h = h.lstrip("#")
    srgb = [int(h[i:i+2], 16) / 255.0 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in srgb]
    return (lin[0], lin[1], lin[2], 1.0)


PAL = {
    "SAND_LIGHT":   hex_lin("#DFBA85"),
    "SAND_MID":     hex_lin("#C89B62"),
    "RUT_DARK":     hex_lin("#9A7145"),
    "MESA_BASE":    hex_lin("#A64C32"),
    "MESA_MID":     hex_lin("#BA603B"),
    "MESA_CAP":     hex_lin("#8B3826"),
    "WOOD_WEATHER": hex_lin("#8A6E53"),
    "WOOD_DARK":    hex_lin("#523B29"),
    "WOOD_PINE":    hex_lin("#B89162"),
    "SALOON_RED":   hex_lin("#8F352E"),
    "SALOON_OCHRE": hex_lin("#C99642"),
    "SALOON_TEAL":  hex_lin("#486D6E"),
    "STORE_CREAM":  hex_lin("#DDD2BD"),
    "SHINGLE_DARK": hex_lin("#3D322D"),
    "TIN_RUST":     hex_lin("#8C4B33"),
    "IRON_DARK":    hex_lin("#26292E"),
    "STEEL_GREY":   hex_lin("#5A6269"),
    "BRASS":        hex_lin("#C99E3D"),
    "GOLD_ORE":     hex_lin("#F0BD38"),
    "COAL":         hex_lin("#1A1C20"),
    "WHEEL_RED":    hex_lin("#9C322A"),
    "HEARSE_BLK":   hex_lin("#201F24"),
    "CACTUS_GRN":   hex_lin("#4A7A42"),
    "SAGE_BRUSH":   hex_lin("#7F8C58"),
    "STONE_GRAVE":  hex_lin("#8D8E88"),
    "GLASS_DARK":   hex_lin("#293945"),
    "ROPE":         hex_lin("#C5AC7C"),
}

EMIT_WARM  = hex_lin("#FFB350")
EMIT_GHOST = hex_lin("#4DE8D4")


def get_vc_material(name="GhostTown_Mat"):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.83
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.25
    vcol = nt.nodes.new("ShaderNodeVertexColor")
    vcol.layer_name = "Col"
    nt.links.new(vcol.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def get_emit_material(name, rgba, strength=3.2):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = rgba
    bsdf.inputs["Emission Color"].default_value = rgba
    bsdf.inputs["Emission Strength"].default_value = strength
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


class MeshBuilder:
    def __init__(self):
        self.verts = []
        self.faces = []
        self.fcols = []

    def _add_v(self, p):
        idx = len(self.verts)
        self.verts.append((float(p[0]), float(p[1]), float(p[2])))
        return idx

    def add_face(self, idxs, col):
        if len(idxs) >= 3:
            self.faces.append(tuple(idxs))
            self.fcols.append(col)

    def box(self, cx, cy, cz, sx, sy, sz, col, rx=0.0, ry=0.0, rz=0.0):
        hx, hy, hz = sx * 0.5, sy * 0.5, sz * 0.5
        raw = [
            (-hx, -hy, -hz), ( hx, -hy, -hz), ( hx,  hy, -hz), (-hx,  hy, -hz),
            (-hx, -hy,  hz), ( hx, -hy,  hz), ( hx,  hy,  hz), (-hx,  hy,  hz),
        ]
        rot = Matrix.Rotation(rz, 3, 'Z') @ Matrix.Rotation(ry, 3, 'Y') @ Matrix.Rotation(rx, 3, 'X')
        c = Vector((cx, cy, cz))
        vi = [self._add_v(c + rot @ Vector(p)) for p in raw]
        for q in ((0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):
            self.add_face([vi[k] for k in q], col)

    def prism(self, p0, p1, w, h, col):
        v0, v1 = Vector(p0), Vector(p1)
        d = v1 - v0
        L = d.length
        if L < 1e-5:
            return
        dn = d / L
        up = Vector((0, 0, 1)) if abs(dn.z) < 0.95 else Vector((1, 0, 0))
        side = dn.cross(up).normalized()
        up2 = side.cross(dn).normalized()
        hw, hh = w * 0.5, h * 0.5
        ring = [(-hw,-hh),(hw,-hh),(hw,hh),(-hw,hh)]
        vi0 = [self._add_v(v0 + side*sx + up2*sy) for sx, sy in ring]
        vi1 = [self._add_v(v1 + side*sx + up2*sy) for sx, sy in ring]
        self.add_face([vi0[3], vi0[2], vi0[1], vi0[0]], col)
        self.add_face([vi1[0], vi1[1], vi1[2], vi1[3]], col)
        for k in range(4):
            kn = (k+1) % 4
            self.add_face([vi0[k], vi0[kn], vi1[kn], vi1[k]], col)

    def cyl(self, p0, p1, r0, r1, col, segs=8, cap0=True, cap1=True):
        v0, v1 = Vector(p0), Vector(p1)
        d = v1 - v0
        L = d.length
        if L < 1e-5:
            return
        dn = d / L
        up = Vector((0, 0, 1)) if abs(dn.z) < 0.95 else Vector((1, 0, 0))
        ax = dn.cross(up).normalized()
        ay = dn.cross(ax).normalized()
        r0v, r1v = [], []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            off = ax * math.cos(a) + ay * math.sin(a)
            r0v.append(self._add_v(v0 + off * r0))
            r1v.append(self._add_v(v1 + off * r1))
        for i in range(segs):
            inxt = (i + 1) % segs
            self.add_face([r0v[i], r0v[inxt], r1v[inxt], r1v[i]], col)
        if cap0 and r0 > 1e-4:
            self.add_face(list(reversed(r0v)), col)
        if cap1 and r1 > 1e-4:
            self.add_face(r1v, col)

    def surface(self, rows, col, close_u=False, cap_ends=True):
        if len(rows) < 2:
            return
        n = len(rows[0])
        grid = [[self._add_v(p) for p in row] for row in rows]
        for r in range(len(rows) - 1):
            count = n if close_u else n - 1
            for j in range(count):
                jn = (j + 1) % n
                self.add_face([grid[r][j], grid[r][jn], grid[r+1][jn], grid[r+1][j]], col)
        if cap_ends and close_u:
            self.add_face(list(reversed(grid[0])), col)
            self.add_face(grid[-1], col)

    def spoked_wheel(self, cx, cy, cz, radius, tire_r, hub_r, col_rim, col_hub, axis='Y', n_spokes=8):
        rot = Matrix.Identity(3)
        if axis == 'X':
            rot = Matrix.Rotation(math.pi * 0.5, 3, 'Y')
        elif axis == 'Y':
            rot = Matrix.Rotation(math.pi * 0.5, 3, 'X')
        c = Vector((cx, cy, cz))
        rings = []
        segs_maj, segs_min = 12, 5
        for i in range(segs_maj):
            u = 2.0 * math.pi * i / segs_maj
            ring = []
            for j in range(segs_min):
                v = 2.0 * math.pi * j / segs_min
                rr = radius + tire_r * math.cos(v)
                ring.append(c + rot @ Vector((rr * math.cos(u), rr * math.sin(u), tire_r * math.sin(v))))
            rings.append(ring)
        for i in range(segs_maj):
            inxt = (i + 1) % segs_maj
            for j in range(segs_min):
                jnxt = (j + 1) % segs_min
                a = self._add_v(rings[i][j])
                b = self._add_v(rings[inxt][j])
                c2 = self._add_v(rings[inxt][jnxt])
                d = self._add_v(rings[i][jnxt])
                self.add_face([a, b, c2, d], col_rim)
        # Hub & spokes
        ax_vec = rot @ Vector((0, 0, 1))
        self.cyl(c - ax_vec * (tire_r * 1.4), c + ax_vec * (tire_r * 1.4), hub_r, hub_r, col_hub, segs=8)
        for k in range(n_spokes):
            a = 2.0 * math.pi * k / n_spokes
            tip = c + rot @ Vector((math.cos(a) * radius * 0.94, math.sin(a) * radius * 0.94, 0))
            self.cyl(c, tip, tire_r * 0.45, tire_r * 0.40, col_hub, segs=5)

    def build_object(self, name, collection):
        me = bpy.data.meshes.new(name + "_Mesh")
        me.from_pydata(self.verts, [], self.faces)
        me.update()
        col_attr = me.color_attributes.new(name="Col", type="FLOAT_COLOR", domain="CORNER")
        cf = []
        for f, col in zip(me.polygons, self.fcols):
            for _ in range(len(f.vertices)):
                cf.extend(col)
        if cf:
            col_attr.data.foreach_set("color", cf)
        me.polygons.foreach_set("use_smooth", [False] * len(me.polygons))
        obj = bpy.data.objects.new(name, me)
        collection.objects.link(obj)
        obj.data.materials.append(get_vc_material())
        return obj


def emit_orb(name, col_collection, pos, r, mat):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r)
    me = bpy.data.meshes.new(name + "_M")
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(name, me)
    obj.location = pos
    col_collection.objects.link(obj)
    obj.data.materials.append(mat)
    return obj


# ---------------------------------------------------------------------------
# Architectural Helpers (Western Gable Roofs, Shutters, Porches, Terraced Mesas)
# ---------------------------------------------------------------------------

def add_gable_roof(mb: MeshBuilder, cx, cy, z_eave, length, width, peak_h, col_roof, col_trim, rot_z=0.0):
    rot = Matrix.Rotation(rot_z, 3, 'Z')
    c = Vector((cx, cy, z_eave))
    def W(x, y, z):
        return c + rot @ Vector((x, y, z))
    hl, hw = length * 0.5 + 0.25, width * 0.5 + 0.25
    # Exposed rafters
    n_raf = max(4, int(length / 0.9))
    for i in range(n_raf):
        rx = -hl + 0.15 + i * ((2 * hl - 0.30) / max(1, n_raf - 1))
        mb.prism(W(rx, -hw * 0.96, -0.02), W(rx, 0, peak_h - 0.04), 0.09, 0.11, col_trim)
        mb.prism(W(rx,  hw * 0.96, -0.02), W(rx, 0, peak_h - 0.04), 0.09, 0.11, col_trim)
    for side in (-1.0, 1.0):
        top = [W(-hl, side*hw, 0.04), W(hl, side*hw, 0.04), W(hl, 0, peak_h+0.06), W(-hl, 0, peak_h+0.06)]
        bot = [W(-hl, side*hw, -0.05), W(hl, side*hw, -0.05), W(hl, 0, peak_h-0.04), W(-hl, 0, peak_h-0.04)]
        mb.surface([bot, top], col_roof, close_u=True, cap_ends=True)
    mb.prism(W(-hl - 0.04, 0, peak_h + 0.07), W(hl + 0.04, 0, peak_h + 0.07), 0.15, 0.10, col_trim)
    for gx in (-length * 0.5, length * 0.5):
        v0 = mb._add_v(W(gx, -width * 0.5, -0.02))
        v1 = mb._add_v(W(gx,  width * 0.5, -0.02))
        v2 = mb._add_v(W(gx,  0.0,         peak_h - 0.02))
        mb.add_face([v1, v0, v2] if gx < 0 else [v0, v1, v2], col_trim)


def add_shuttered_window(mb: MeshBuilder, cx, cy, cz, w, h, rot_z, col_frame, col_glass, col_shutter=None, crooked=0.0):
    rot = Matrix.Rotation(rot_z, 3, 'Z')
    c = Vector((cx, cy, cz))
    def W(x, y, z):
        return c + rot @ Vector((x, y, z))
    mb.box(c.x, c.y, c.z, w - 0.08, 0.06, h - 0.08, col_glass, rz=rot_z)
    p_bot = W(0, 0.05, -h * 0.5)
    p_top = W(0, 0.04,  h * 0.5)
    mb.box(p_bot.x, p_bot.y, p_bot.z, w + 0.14, 0.12, 0.08, col_frame, rz=rot_z)
    mb.box(p_top.x, p_top.y, p_top.z, w + 0.08, 0.09, 0.07, col_frame, rz=rot_z)
    for sx in (-w * 0.5, w * 0.5):
        ps = W(sx, 0.04, 0)
        mb.box(ps.x, ps.y, ps.z, 0.07, 0.09, h, col_frame, rz=rot_z)
    if col_shutter:
        sw = w * 0.44
        for side in (-1.0, 1.0):
            sp = W(side * (w * 0.5 + sw * 0.5 + 0.04), 0.06, 0)
            mb.box(sp.x, sp.y, sp.z, sw, 0.05, h - 0.04, col_shutter, rx=side * crooked, rz=rot_z - side * 0.22)


def add_western_porch(mb: MeshBuilder, cx, cy, z0, length, depth, height, rot_z, col_deck, col_post, col_roof, rail=True):
    rot = Matrix.Rotation(rot_z, 3, 'Z')
    c = Vector((cx, cy, z0))
    def W(x, y, z):
        return c + rot @ Vector((x, y, z))
    # Boardwalk deck planks
    n_p = max(6, int(length / 0.36))
    for i in range(n_p):
        px = -length * 0.48 + (i + 0.5) * (length * 0.96 / n_p)
        pp = W(px, 0, 0.08)
        mb.box(pp.x, pp.y, pp.z, (length / n_p) * 0.85, depth, 0.12, col_deck if i % 2 == 0 else PAL["WOOD_DARK"], rz=rot_z)
    # Posts + diagonal knee braces
    n_posts = max(3, int(length / 2.2) + 1)
    for i in range(n_posts):
        px = -length * 0.45 + i * (length * 0.90 / (n_posts - 1))
        pb = W(px, depth * 0.42, 0.12)
        pt = W(px, depth * 0.42, height)
        mb.box(pb.x, pb.y, (pb.z + pt.z) * 0.5, 0.14, 0.14, height - 0.12, col_post, rz=rot_z)
        mb.prism(pt - Vector((0, 0, 0.45)), W(px, 0.0, height - 0.1), 0.08, 0.08, col_post)
    # Sloped porch canopy roof
    rc = W(0, 0.05, height + 0.08)
    mb.box(rc.x, rc.y, rc.z, length + 0.3, depth + 0.35, 0.10, col_roof, rx=0.18, rz=rot_z)
    if rail:
        p0 = W(-length * 0.45, depth * 0.42, 0.88)
        p1 = W( length * 0.45, depth * 0.42, 0.88)
        mb.prism(p0, p1, 0.08, 0.07, col_post)


def add_stratified_butte(mb: MeshBuilder, cx, cy, base_rx, base_ry, height, seed=1):
    """Sculpted tiered desert red-rock mesa / canyon crag (zero blocky single-cube cliff!)."""
    rng = random.Random(seed)
    tiers = 5
    segs = 10
    rows = []
    for it in range(tiers):
        t = it / (tiers - 1)
        # Stepped canyon ledge profile
        scale = 1.0 - 0.14 * it - (0.18 if it == tiers - 1 else 0.0)
        z = height * (t ** 0.92)
        ring = []
        for iseg in range(segs):
            a = 2.0 * math.pi * iseg / segs
            jit = rng.uniform(0.80, 1.18)
            rx = base_rx * scale * jit
            ry = base_ry * scale * jit
            ring.append((cx + math.cos(a) * rx, cy + math.sin(a) * ry, z))
        rows.append(ring)
    # Stratified rock bands: paint lower, mid, cap rows sequentially
    for it in range(tiers - 1):
        col = PAL["MESA_BASE"] if it == 0 else (PAL["MESA_MID"] if it < tiers - 2 else PAL["MESA_CAP"])
        mb.surface([rows[it], rows[it+1]], col, close_u=True, cap_ends=False)
    # Cap plateau top face
    top_vis = [mb._add_v(p) for p in rows[-1]]
    mb.add_face(top_vis, PAL["MESA_CAP"])
    # Scree boulders at cliff toe
    for bi in range(8):
        a = bi * 0.82 + rng.uniform(-0.2, 0.2)
        br = rng.uniform(0.65, 1.35)
        bx = cx + math.cos(a) * base_rx * rng.uniform(0.95, 1.25)
        by = cy + math.sin(a) * base_ry * rng.uniform(0.95, 1.25)
        mb.cyl((bx, by, 0.0), (bx, by, br * 0.85), br, br * 0.55, PAL["MESA_MID"] if bi % 2 == 0 else PAL["MESA_BASE"], segs=6)


def add_saguaro_cactus(mb: MeshBuilder, cx, cy, z0, h):
    mb.cyl((cx, cy, z0), (cx, cy, z0 + h), 0.16, 0.13, PAL["CACTUS_GRN"], segs=7)
    for side, arm_z, arm_h in ((-1, h * 0.48, h * 0.34), (1, h * 0.58, h * 0.28)):
        p_j = (cx + side * 0.38, cy, z0 + arm_z)
        mb.cyl((cx, cy, z0 + arm_z), p_j, 0.10, 0.09, PAL["CACTUS_GRN"], segs=6)
        mb.cyl(p_j, (p_j[0], p_j[1], p_j[2] + arm_h), 0.09, 0.08, PAL["CACTUS_GRN"], segs=6)


# ---------------------------------------------------------------------------
# 1. Main Street, Saloons, Undertaker/Hearse, Sheriff & Boot Hill
# ---------------------------------------------------------------------------

def build_street_and_saloons(col):
    mb = MeshBuilder()
    rng = random.Random(101)
    emit_lamps = []
    emit_ghosts = []

    # Sculpted desert floor with depressed wagon ruts down Y=0 street axis
    gx, gy = 18, 14
    pts = []
    for iy in range(gy + 1):
        row = []
        wy = -17.0 + iy * (34.0 / gy)
        for ix in range(gx + 1):
            wx = -24.0 + ix * (48.0 / gx)
            rut = -0.10 if (-3.2 < wy < 3.2 and wx < 10.0) else rng.uniform(-0.04, 0.08)
            row.append((wx, wy, rut))
        pts.append(row)
    for iy in range(gy):
        for ix in range(gx):
            p00 = mb._add_v(pts[iy][ix])
            p10 = mb._add_v(pts[iy][ix+1])
            p11 = mb._add_v(pts[iy+1][ix+1])
            p01 = mb._add_v(pts[iy+1][ix])
            wy = pts[iy][ix][1]
            h_n = (ix * 7 + iy * 13 + (ix * iy)) % 5
            c = PAL["RUT_DARK"] if -2.8 < wy < 2.8 else (PAL["SAND_MID"] if h_n in (0, 3) else PAL["SAND_LIGHT"])
            mb.add_face([p00, p10, p11, p01], c)

    # ---- Building 1: "The Last Spur" Two-Story Saloon at (-9.5, 6.2) facing South (-Y -> rot_z=pi) ----
    sx, sy, sr = -9.5, 6.2, math.pi
    mb.box(sx, sy, 2.75, 7.6, 5.4, 5.5, PAL["SALOON_RED"], rz=sr)
    # Corner timber trim + upper false-front stepped boomtown parapet facing street (-Y)
    for cx_o in (-3.8, 3.8):
        for cy_o in (-2.7, 2.7):
            mb.box(sx + cx_o, sy + cy_o, 2.8, 0.18, 0.18, 5.6, PAL["WOOD_DARK"])
    mb.box(sx, sy - 2.65, 5.95, 7.7, 0.35, 1.35, PAL["SALOON_OCHRE"])
    mb.box(sx, sy - 2.65, 6.72, 4.8, 0.42, 0.65, PAL["WOOD_DARK"])
    mb.box(sx, sy - 2.86, 5.85, 4.4, 0.10, 0.72, PAL["WOOD_PINE"])
    add_gable_roof(mb, sx, sy + 0.15, 5.48, 7.4, 5.0, 1.05, PAL["SHINGLE_DARK"], PAL["WOOD_DARK"], rot_z=0.0)
    # Two-tier veranda porch with upper balcony railing & lower swinging batwing doors
    add_western_porch(mb, sx, sy - 3.65, 0.0, 7.6, 2.0, 2.75, sr, PAL["WOOD_PINE"], PAL["WOOD_DARK"], PAL["SHINGLE_DARK"], rail=False)
    add_western_porch(mb, sx, sy - 3.65, 2.75, 7.6, 1.9, 2.55, sr, PAL["WOOD_PINE"], PAL["WOOD_DARK"], PAL["TIN_RUST"], rail=True)
    # Batwing doors + windows + exterior side stairs up to 2nd balcony
    mb.box(sx, sy - 2.72, 1.15, 1.55, 0.14, 2.15, PAL["WOOD_DARK"])
    mb.box(sx - 0.38, sy - 2.82, 1.05, 0.62, 0.07, 1.25, PAL["WOOD_PINE"], rz=0.22)
    mb.box(sx + 0.38, sy - 2.82, 1.05, 0.62, 0.07, 1.25, PAL["WOOD_PINE"], rz=-0.18)
    for wx in (-2.2, 2.2):
        add_shuttered_window(mb, sx + wx, sy - 2.72, 1.48, 1.05, 1.15, sr, PAL["WOOD_DARK"], PAL["GLASS_DARK"], PAL["SALOON_TEAL"], crooked=0.14)
        add_shuttered_window(mb, sx + wx, sy - 2.72, 4.15, 1.00, 1.10, sr, PAL["WOOD_DARK"], PAL["GLASS_DARK"], PAL["SALOON_TEAL"])
    # Side stairs climbing to balcony
    for st in range(8):
        mb.box(sx - 4.35, sy - 1.5 - st * 0.32, 0.20 + st * 0.34, 1.0, 0.34, 0.12, PAL["WOOD_WEATHER"])
    # Hitching post & whiskey barrels on saloon porch
    mb.cyl((sx - 2.8, sy - 5.1, 0.0), (sx - 2.8, sy - 5.1, 1.05), 0.07, 0.07, PAL["WOOD_DARK"], segs=6)
    mb.cyl((sx + 2.8, sy - 5.1, 0.0), (sx + 2.8, sy - 5.1, 1.05), 0.07, 0.07, PAL["WOOD_DARK"], segs=6)
    mb.prism((sx - 2.85, sy - 5.1, 0.96), (sx + 2.85, sy - 5.1, 0.96), 0.08, 0.08, PAL["WOOD_WEATHER"])
    mb.cyl((sx + 2.9, sy - 3.3, 0.14), (sx + 2.9, sy - 3.3, 0.92), 0.28, 0.28, PAL["WOOD_DARK"], segs=9)
    emit_lamps.append((sx - 2.5, sy - 4.3, 2.45))
    emit_lamps.append((sx + 2.5, sy - 4.3, 2.45))

    # ---- Building 2: Sheriff's Office & Barred Jailhouse at (-0.8, 5.8) ----
    sx, sy, sr = -0.8, 5.8, math.pi
    mb.box(sx, sy, 1.75, 5.2, 4.4, 3.5, PAL["WOOD_WEATHER"], rz=sr)
    add_gable_roof(mb, sx, sy, 3.50, 5.4, 4.6, 1.15, PAL["SHINGLE_DARK"], PAL["WOOD_DARK"])
    mb.box(sx, sy - 2.15, 3.95, 5.3, 0.28, 1.05, PAL["STORE_CREAM"])
    add_western_porch(mb, sx, sy - 3.1, 0.0, 5.2, 1.8, 2.65, sr, PAL["WOOD_PINE"], PAL["WOOD_DARK"], PAL["SHINGLE_DARK"], rail=False)
    mb.box(sx - 0.9, sy - 2.22, 1.25, 1.0, 0.12, 2.15, PAL["WOOD_DARK"])
    # Barred jail window with steel vertical bars!
    jw_x, jw_y, jw_z = sx + 1.25, sy - 2.22, 1.55
    add_shuttered_window(mb, jw_x, jw_y, jw_z, 1.15, 0.95, sr, PAL["IRON_DARK"], PAL["GLASS_DARK"])
    for bi in range(-2, 3):
        mb.cyl((jw_x + bi * 0.22, jw_y - 0.07, jw_z - 0.44), (jw_x + bi * 0.22, jw_y - 0.07, jw_z + 0.44), 0.025, 0.025, PAL["IRON_DARK"], segs=5)
    emit_lamps.append((sx - 0.9, sy - 3.7, 2.35))

    # ---- Building 3: Assay & General Store at (-10.2, -6.2) facing North (+Y -> rot_z=0) ----
    sx, sy, sr = -10.2, -6.2, 0.0
    mb.box(sx, sy, 1.85, 6.0, 4.6, 3.7, PAL["STORE_CREAM"], rz=sr)
    for cz_r in (0.9, 1.8, 2.7):
        mb.box(sx, sy, cz_r, 6.08, 4.68, 0.06, PAL["WOOD_WEATHER"])
    for cx_c in (-2.95, 2.95):
        for cy_c in (-2.25, 2.25):
            mb.box(sx + cx_c, sy + cy_c, 1.85, 0.16, 0.16, 3.72, PAL["WOOD_DARK"])
    mb.box(sx, sy + 2.25, 4.15, 6.1, 0.30, 1.15, PAL["SALOON_TEAL"])
    add_gable_roof(mb, sx, sy, 3.70, 6.2, 4.8, 1.05, PAL["TIN_RUST"], PAL["WOOD_DARK"])
    add_western_porch(mb, sx, sy + 3.25, 0.0, 6.0, 1.9, 2.7, sr, PAL["WOOD_PINE"], PAL["WOOD_DARK"], PAL["TIN_RUST"], rail=False)
    for wx in (-1.75, 1.75):
        add_shuttered_window(mb, sx + wx, sy + 2.32, 1.55, 1.25, 1.15, sr, PAL["WOOD_DARK"], PAL["GLASS_DARK"], PAL["SALOON_RED"])
        add_shuttered_window(mb, sx + wx, sy - 2.32, 1.65, 1.05, 1.05, math.pi, PAL["WOOD_DARK"], PAL["GLASS_DARK"], PAL["SALOON_TEAL"])
    mb.box(sx, sy - 2.32, 1.12, 0.95, 0.12, 2.10, PAL["WOOD_DARK"])
    mb.box(sx + 1.15, sy - 2.75, 0.40, 0.65, 0.55, 0.62, PAL["WOOD_PINE"], rz=0.22)
    mb.cyl((sx - 1.0, sy - 2.75, 0.0), (sx - 1.0, sy - 2.75, 0.85), 0.28, 0.28, PAL["WOOD_DARK"], segs=8)
    mb.box(sx - 2.1, sy + 3.1, 0.48, 0.72, 0.62, 0.68, PAL["WOOD_PINE"], rz=0.2)
    mb.box(sx + 2.0, sy + 3.1, 0.42, 0.56, 0.56, 0.56, PAL["WOOD_DARK"])

    # ---- Building 4: Undertaker Chapel & Hearse Carriage at (-2.0, -6.4) (Steep gable + steeple + hearse!) ----
    ux, uy, ur = -2.0, -6.4, 0.0
    mb.box(ux, uy, 1.95, 4.6, 5.4, 3.9, PAL["WOOD_DARK"], rz=ur)
    for cz_r in (0.95, 1.90, 2.85):
        mb.box(ux, uy, cz_r, 4.68, 5.48, 0.06, PAL["HEARSE_BLK"])
    add_shuttered_window(mb, ux - 1.15, uy - 2.72, 1.85, 0.82, 1.45, math.pi, PAL["WOOD_WEATHER"], PAL["GLASS_DARK"], PAL["HEARSE_BLK"])
    add_shuttered_window(mb, ux + 1.15, uy - 2.72, 1.85, 0.82, 1.45, math.pi, PAL["WOOD_WEATHER"], PAL["GLASS_DARK"], PAL["HEARSE_BLK"])
    add_shuttered_window(mb, ux + 2.32, uy, 1.85, 0.90, 1.45, math.pi * 0.5, PAL["WOOD_WEATHER"], PAL["GLASS_DARK"], PAL["HEARSE_BLK"])
    mb.box(ux, uy - 2.72, 1.12, 0.95, 0.12, 2.15, PAL["WOOD_WEATHER"])
    add_gable_roof(mb, ux, uy, 3.90, 5.6, 4.8, 1.45, PAL["SHINGLE_DARK"], PAL["HEARSE_BLK"], rot_z=math.pi * 0.5)
    # Belfry bell-tower spire on front ridge + hanging brass bell
    mb.box(ux, uy + 1.85, 5.65, 1.15, 1.15, 1.05, PAL["WOOD_DARK"])
    for cx_o in (-0.42, 0.42):
        for cy_o in (-0.42, 0.42):
            mb.cyl((ux + cx_o, uy + 1.85 + cy_o, 6.15), (ux + cx_o, uy + 1.85 + cy_o, 6.85), 0.06, 0.05, PAL["HEARSE_BLK"], segs=6)
    mb.cyl((ux, uy + 1.85, 6.85), (ux, uy + 1.85, 7.65), 0.88, 0.04, PAL["SHINGLE_DARK"], segs=4)
    mb.cyl((ux, uy + 1.85, 6.30), (ux, uy + 1.85, 6.65), 0.24, 0.10, PAL["BRASS"], segs=8)
    # Pine coffin resting on porch trestles
    add_western_porch(mb, ux, uy + 3.55, 0.0, 4.6, 1.7, 2.7, ur, PAL["WOOD_WEATHER"], PAL["HEARSE_BLK"], PAL["SHINGLE_DARK"], rail=False)
    mb.box(ux + 1.35, uy + 3.35, 0.62, 1.55, 0.58, 0.40, PAL["WOOD_PINE"], rz=0.12)
    # Detailed Horse-Drawn Hearse Carriage parked at (-2.0, -2.5)
    hx, hy = ux + 1.2, uy + 4.9
    mb.box(hx, hy, 1.25, 2.3, 1.25, 1.15, PAL["HEARSE_BLK"])
    mb.box(hx, hy, 1.88, 2.4, 1.32, 0.12, PAL["SHINGLE_DARK"])
    mb.box(hx - 1.35, hy, 1.15, 0.65, 1.15, 0.45, PAL["WOOD_DARK"])
    mb.spoked_wheel(hx - 0.85, hy - 0.72, 0.52, 0.50, 0.055, 0.12, PAL["WOOD_DARK"], PAL["BRASS"], axis='Y')
    mb.spoked_wheel(hx - 0.85, hy + 0.72, 0.52, 0.50, 0.055, 0.12, PAL["WOOD_DARK"], PAL["BRASS"], axis='Y')
    mb.spoked_wheel(hx + 0.80, hy - 0.72, 0.62, 0.60, 0.060, 0.13, PAL["WOOD_DARK"], PAL["BRASS"], axis='Y')
    mb.spoked_wheel(hx + 0.80, hy + 0.72, 0.62, 0.60, 0.060, 0.13, PAL["WOOD_DARK"], PAL["BRASS"], axis='Y')
    emit_ghosts.append((ux, uy + 3.1, 2.35))

    # ---- Boot Hill Graveyard (Eastern Sidewalk at (-16.5, -5.8)) ----
    gx0, gy0 = -16.8, -6.0
    # Fence posts + rails around cemetery
    for fx in (-2.4, 0.0, 2.4):
        for fy in (-2.2, 2.2):
            mb.cyl((gx0 + fx, gy0 + fy, 0.0), (gx0 + fx, gy0 + fy, 1.05), 0.07, 0.06, PAL["WOOD_DARK"], segs=6)
    mb.prism((gx0 - 2.4, gy0 + 2.2, 0.88), (gx0 + 2.4, gy0 + 2.2, 0.78), 0.06, 0.06, PAL["WOOD_WEATHER"])
    # Gravestones & crooked crosses
    for gi in range(6):
        px = gx0 - 1.7 + (gi % 3) * 1.65
        py = gy0 - 1.0 + (gi // 3) * 2.0
        tilt = rng.uniform(-0.18, 0.18)
        if gi % 2 == 0:
            mb.box(px, py, 0.45, 0.55, 0.18, 0.90, PAL["STONE_GRAVE"], ry=tilt)
        else:
            mb.cyl((px, py, 0.0), (px + math.sin(tilt)*0.2, py, 1.05), 0.05, 0.05, PAL["WOOD_WEATHER"], segs=5)
            mb.prism((px - 0.28, py, 0.75), (px + 0.28, py, 0.78), 0.07, 0.07, PAL["WOOD_WEATHER"])
    emit_ghosts.append((gx0, gy0 + 0.2, 1.45))

    # Saguaro cacti & tumbleweed sage along periphery
    for cx_s, cy_s, ch in ((-16.5, 4.5, 3.2), (-14.8, 8.8, 2.6), (4.8, 8.5, 3.0), (4.5, -8.5, 2.8)):
        add_saguaro_cactus(mb, cx_s, cy_s, 0.0, ch)

    mb.build_object("GhostTown_StreetAndSaloons_Mesh", col)
    ew = get_emit_material("Emit_WarmLantern", EMIT_WARM, 3.2)
    eg = get_emit_material("Emit_GhostGlow", EMIT_GHOST, 3.2)
    for idx, p in enumerate(emit_lamps):
        emit_orb(f"Street_Lantern_{idx}", col, p, 0.13, ew)
    for idx, p in enumerate(emit_ghosts):
        emit_orb(f"Ghost_Wisp_{idx}", col, p, 0.18, eg)


# ---------------------------------------------------------------------------
# 2. Stratified Red-Rock Mesa, Gold Mine Headframe, Railroad & 4-4-0 Locomotive
# ---------------------------------------------------------------------------

def build_mine_and_railroad(col):
    mb = MeshBuilder()
    emit_headlamp = []
    emit_ghost = []

    # ---- Sculpted Multi-Tiered Red-Rock Mesa & Timber Mine Portal at (14.5, 6.2) ----
    add_stratified_butte(mb, 15.8, 7.0, 5.2, 4.2, 10.5, seed=7)
    add_stratified_butte(mb, 10.8, 9.8, 3.4, 2.8, 6.8, seed=13)
    add_stratified_butte(mb, 18.8, 2.2, 3.6, 3.0, 7.4, seed=21)

    # Mine adit timber portal set against south-west mesa toe at (11.5, 4.4)
    mx, my, mr = 11.5, 4.4, -0.55
    rotm = Matrix.Rotation(mr, 3, 'Z')
    cm = Vector((mx, my, 0.0))
    # Dark cave recess + heavy square-set mine timbers
    mb.box(mx, my, 1.35, 2.4, 2.6, 2.7, PAL["COAL"], rz=mr)
    for lx in (-1.25, 1.25):
        for ly in (-0.8, 0.0):
            p = cm + rotm @ Vector((lx, ly, 1.45))
            mb.box(p.x, p.y, p.z, 0.24, 0.24, 2.9, PAL["WOOD_DARK"], rz=mr)
        cap_p = cm + rotm @ Vector((0, ly, 2.92))
        mb.box(cap_p.x, cap_p.y, cap_p.z, 2.9, 0.26, 0.28, PAL["WOOD_WEATHER"], rz=mr)

    # Tall Timber A-Frame Mine Headframe rising over shaft at (10.2, 0.5)
    hx, hy = 10.2, 0.5
    legs = [
        ((hx - 1.3, hy - 1.2, 0.0), (hx - 0.35, hy, 7.6)),
        ((hx - 1.3, hy + 1.2, 0.0), (hx - 0.35, hy, 7.6)),
        ((hx + 1.3, hy - 1.2, 0.0), (hx + 0.35, hy, 7.6)),
        ((hx + 1.3, hy + 1.2, 0.0), (hx + 0.35, hy, 7.6)),
    ]
    for a, b in legs:
        mb.prism(a, b, 0.20, 0.20, PAL["WOOD_DARK"])
    # Horizontal girts & X-bracing diagonals on headframe
    for tz in (2.2, 4.6, 6.8):
        s = 1.0 - (tz / 9.0)
        mb.prism((hx - 1.3*s, hy - 1.2*s, tz), (hx + 1.3*s, hy - 1.2*s, tz), 0.14, 0.14, PAL["WOOD_WEATHER"])
        mb.prism((hx - 1.3*s, hy + 1.2*s, tz), (hx + 1.3*s, hy + 1.2*s, tz), 0.14, 0.14, PAL["WOOD_WEATHER"])
        mb.prism((hx - 1.3*s, hy - 1.2*s, tz), (hx - 1.3*s, hy + 1.2*s, tz), 0.14, 0.14, PAL["WOOD_WEATHER"])
        mb.prism((hx + 1.3*s, hy - 1.2*s, tz), (hx + 1.3*s, hy + 1.2*s, tz), 0.14, 0.14, PAL["WOOD_WEATHER"])
    # Diagonal X-braces
    mb.prism((hx - 1.1, hy - 1.0, 0.4), (hx + 0.9, hy - 0.8, 4.6), 0.11, 0.11, PAL["WOOD_WEATHER"])
    mb.prism((hx + 1.1, hy - 1.0, 0.4), (hx - 0.9, hy - 0.8, 4.6), 0.11, 0.11, PAL["WOOD_WEATHER"])
    # Crown sheave pulley wheel + hoisting cable + ore hopper bin
    mb.spoked_wheel(hx, hy, 7.95, 0.72, 0.09, 0.16, PAL["IRON_DARK"], PAL["BRASS"], axis='Y')
    mb.cyl((hx, hy, 7.95), (hx, hy, 0.3), 0.03, 0.03, PAL["STEEL_GREY"], segs=5)
    mb.box(hx + 2.4, hy, 2.2, 2.2, 2.0, 1.8, PAL["WOOD_WEATHER"])
    mb.box(hx + 2.4, hy, 3.25, 1.8, 1.6, 0.55, PAL["GOLD_ORE"])
    for cx_o in (-0.9, 0.9):
        for cy_o in (-0.8, 0.8):
            mb.prism((hx + 2.4 + cx_o, hy + cy_o, 0.0), (hx + 2.4 + cx_o, hy + cy_o, 1.4), 0.16, 0.16, PAL["WOOD_DARK"])

    # ---- Railroad Track Bed, Ties, Rails & Conical Water Tower along Y = -4.0 (east-west/NE) ----
    track_y = -11.5
    mb.box(2.0, track_y, 0.05, 36.0, 2.9, 0.12, PAL["RUT_DARK"])
    for ti in range(-18, 19):
        mb.box(2.0 + ti * 0.95, track_y, 0.14, 0.24, 2.35, 0.10, PAL["WOOD_DARK"])
    for ry in (-0.68, 0.68):
        mb.box(2.0, track_y + ry, 0.23, 36.0, 0.10, 0.12, PAL["STEEL_GREY"])

    # Railroad Water Tower at (14.0, -7.8)
    wtx, wty = 14.0, -7.8
    for sx in (-1.05, 1.05):
        for sy in (-1.05, 1.05):
            mb.prism((wtx + sx, wty + sy, 0.0), (wtx + sx * 0.82, wty + sy * 0.82, 3.2), 0.18, 0.18, PAL["WOOD_DARK"])
    mb.prism((wtx - 1.0, wty - 1.0, 0.4), (wtx + 0.9, wty - 0.9, 3.0), 0.10, 0.10, PAL["WOOD_WEATHER"])
    mb.prism((wtx + 1.0, wty - 1.0, 0.4), (wtx - 0.9, wty - 0.9, 3.0), 0.10, 0.10, PAL["WOOD_WEATHER"])
    mb.box(wtx, wty, 3.28, 2.7, 2.7, 0.18, PAL["WOOD_DARK"])
    mb.cyl((wtx, wty, 3.35), (wtx, wty, 5.55), 1.25, 1.22, PAL["WOOD_PINE"], segs=12)
    for hz in (3.7, 4.4, 5.1):
        mb.cyl((wtx, wty, hz), (wtx, wty, hz + 0.07), 1.28, 1.28, PAL["IRON_DARK"], segs=12)
    mb.cyl((wtx, wty, 5.55), (wtx, wty, 6.75), 1.48, 0.05, PAL["SHINGLE_DARK"], segs=12)
    mb.cyl((wtx - 1.1, wty - 0.8, 3.6), (wtx - 2.2, wty - 1.8, 2.6), 0.14, 0.10, PAL["IRON_DARK"], segs=7)

    # ---- Historic 4-4-0 Steam Locomotive & Coal Tender on Track at (5.5, -11.5) facing -X ----
    lx, ly, lz = 5.5, track_y, 0.28
    # Heavy locomotive frame chassis
    mb.box(lx, ly, lz + 0.56, 6.8, 1.55, 0.34, PAL["IRON_DARK"])
    # Cowcatcher pilot bars angled at front (-X)
    cow_tip = Vector((lx - 4.15, ly, lz + 0.12))
    for cy_o in (-0.65, -0.32, 0.0, 0.32, 0.65):
        mb.prism((lx - 3.35, ly + cy_o, lz + 0.68), (cow_tip.x, cow_tip.y + cy_o * 0.25, cow_tip.z), 0.07, 0.07, PAL["WHEEL_RED"])
    mb.prism((lx - 4.15, ly - 0.72, lz + 0.12), (lx - 4.15, ly + 0.72, lz + 0.12), 0.10, 0.10, PAL["IRON_DARK"])
    # Cylindrical boiler + brass bands + smokebox + diamond smokestack + steam dome
    mb.cyl((lx + 0.85, ly, lz + 1.55), (lx - 3.35, ly, lz + 1.55), 0.72, 0.72, PAL["IRON_DARK"], segs=12)
    for bx_o in (-2.6, -1.6, -0.6, 0.4):
        mb.cyl((lx + bx_o - 0.04, ly, lz + 1.55), (lx + bx_o + 0.04, ly, lz + 1.55), 0.74, 0.74, PAL["BRASS"], segs=12)
    # Diamond smokestack + headlight
    mb.cyl((lx - 2.75, ly, lz + 2.22), (lx - 2.75, ly, lz + 2.95), 0.18, 0.34, PAL["IRON_DARK"], segs=10)
    mb.cyl((lx - 2.75, ly, lz + 2.95), (lx - 2.75, ly, lz + 3.25), 0.34, 0.20, PAL["WHEEL_RED"], segs=10)
    mb.cyl((lx - 1.25, ly, lz + 2.22), (lx - 1.25, ly, lz + 2.72), 0.28, 0.24, PAL["BRASS"], segs=10)
    mb.box(lx - 3.45, ly, lz + 2.48, 0.35, 0.38, 0.42, PAL["BRASS"])
    emit_headlamp.append((lx - 3.68, ly, lz + 2.48))
    # Steam cylinders & connecting drive rods on both sides
    for side in (-0.90, 0.90):
        mb.cyl((lx - 3.0, ly + side, lz + 0.65), (lx - 2.1, ly + side, lz + 0.65), 0.26, 0.26, PAL["STEEL_GREY"], segs=8)
        mb.prism((lx - 2.1, ly + side * 1.04, lz + 0.65), (lx + 0.55, ly + side * 1.04, lz + 0.65), 0.07, 0.07, PAL["STEEL_GREY"])
    # 4 Big Flanged Spoked Red Drive Wheels + 4 Smaller Front Pilot Bogie Wheels
    for wx_o in (-0.75, 0.55):
        for side in (-0.72, 0.72):
            mb.spoked_wheel(lx + wx_o, ly + side, lz + 0.62, 0.60, 0.07, 0.16, PAL["WHEEL_RED"], PAL["BRASS"], axis='Y')
    for wx_o in (-2.75, -1.95):
        for side in (-0.72, 0.72):
            mb.spoked_wheel(lx + wx_o, ly + side, lz + 0.34, 0.32, 0.055, 0.10, PAL["WHEEL_RED"], PAL["STEEL_GREY"], axis='Y', n_spokes=6)
    # Engineer Cab with arched roof & open side windows
    mb.box(lx + 1.85, ly, lz + 1.78, 1.95, 1.95, 2.05, PAL["SALOON_RED"])
    mb.box(lx + 1.85, ly, lz + 2.86, 2.25, 2.15, 0.14, PAL["SHINGLE_DARK"])
    for side in (-0.99, 0.99):
        mb.box(lx + 1.85, ly + side, lz + 2.05, 1.15, 0.06, 0.75, PAL["GLASS_DARK"])
    # Coupled Coal Tender behind locomotive (+X)
    tx = lx + 4.95
    mb.box(tx, ly, lz + 0.98, 3.3, 1.85, 1.15, PAL["IRON_DARK"])
    mb.box(tx, ly, lz + 1.62, 2.9, 1.55, 0.35, PAL["COAL"], rx=0.05, rz=0.04)
    mb.box(tx - 1.9, ly, lz + 0.55, 0.9, 0.25, 0.15, PAL["STEEL_GREY"])
    for wx_o in (-1.05, -0.35, 0.55, 1.25):
        for side in (-0.72, 0.72):
            mb.spoked_wheel(tx + wx_o, ly + side, lz + 0.36, 0.34, 0.055, 0.10, PAL["IRON_DARK"], PAL["STEEL_GREY"], axis='Y', n_spokes=6)

    emit_ghost.append((hx, hy, 7.6))
    emit_ghost.append((mx - 0.6, my - 0.8, 1.7))

    mb.build_object("GhostTown_GoldMineAndRailroad_Mesh", col)
    ew = get_emit_material("Emit_WarmLantern", EMIT_WARM, 3.2)
    eg = get_emit_material("Emit_GhostGlow", EMIT_GHOST, 3.2)
    for idx, p in enumerate(emit_headlamp):
        emit_orb(f"Loco_Headlamp_{idx}", col, p, 0.19, ew)
    for idx, p in enumerate(emit_ghost):
        emit_orb(f"Mine_GhostOrb_{idx}", col, p, 0.22, eg)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"

    c_street = bpy.data.collections.new("GhostTown_StreetAndSaloons")
    c_mine = bpy.data.collections.new("GhostTown_GoldMineAndRailroad")
    scene.collection.children.link(c_street)
    scene.collection.children.link(c_mine)

    build_street_and_saloons(c_street)
    build_mine_and_railroad(c_mine)

    bpy.ops.wm.save_as_mainfile(filepath=BLEND_PATH)
    bpy.ops.export_scene.gltf(filepath=GLB_PATH, export_format="GLB", use_selection=False)
    print(f"Exported {BLEND_PATH} and {GLB_PATH}")


if __name__ == "__main__":
    main()
