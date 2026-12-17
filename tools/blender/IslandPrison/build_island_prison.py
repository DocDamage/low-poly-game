"""High-detail low-poly Maximum-Security Island Prison builder (Blender 5.3).

Outputs:
  IslandPrison_Compound.blend
  IslandPrison_Compound.glb

Collections:
  - Prison_IslandAndPerimeter
  - Prison_Cellblock_Cutaway
  - Prison_Visitation_And_Intake
"""

import math
import os
import random
import bpy
import bmesh
from mathutils import Matrix, Vector

OUT_DIR = r"f:\dev\lowpoly world\WorldBuilder\tools\blender\IslandPrison"
BLEND_PATH = os.path.join(OUT_DIR, "IslandPrison_Compound.blend")
GLB_PATH = os.path.join(OUT_DIR, "IslandPrison_Compound.glb")


def hex_lin(h: str):
    h = h.lstrip("#")
    srgb = [int(h[i:i+2], 16) / 255.0 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in srgb]
    return (lin[0], lin[1], lin[2], 1.0)


PAL = {
    "SEA_DEEP":     hex_lin("#133D57"),
    "SEA_FOAM":     hex_lin("#589FB8"),
    "CLIFF_DARK":   hex_lin("#3E4348"),
    "CLIFF_MID":    hex_lin("#5B6168"),
    "CLIFF_TOP":    hex_lin("#767C82"),
    "CONC_DARK":    hex_lin("#5E656B"),
    "CONC_WALL":    hex_lin("#8B9298"),
    "CONC_LIGHT":   hex_lin("#B4BAC0"),
    "ASPHALT":      hex_lin("#2E3236"),
    "PAINT_WHITE":  hex_lin("#E8ECEF"),
    "STEEL_DARK":   hex_lin("#252A2F"),
    "STEEL_MID":    hex_lin("#555E66"),
    "STEEL_LIGHT":  hex_lin("#9AA5AE"),
    "FERRY_NAVY":   hex_lin("#254563"),
    "FERRY_ORANGE": hex_lin("#D86327"),
    "PIER_WOOD":    hex_lin("#8A6D4E"),
    "BUNK_BLUE":    hex_lin("#3A6B9C"),
    "PILLOW_WHT":   hex_lin("#EDEAE0"),
    "JUMPSUIT_ORG": hex_lin("#E06424"),
    "OAK_DESK":     hex_lin("#70492D"),
    "GLASS_CYAN":   hex_lin("#5AA5BE"),
    "GOLD_BRASS":   hex_lin("#C89B3C"),
}

EMIT_SEARCH = hex_lin("#FFE094")
EMIT_CYAN   = hex_lin("#45DCE0")
EMIT_RED    = hex_lin("#FF4638")


def get_vc_material(name="Prison_Mat"):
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
        self.verts, self.faces, self.fcols = [], [], []

    def _add_v(self, p):
        idx = len(self.verts)
        self.verts.append((float(p[0]), float(p[1]), float(p[2])))
        return idx

    def add_face(self, idxs, col):
        if len(idxs) >= 3:
            self.faces.append(tuple(idxs))
            self.fcols.append(col)

    def box(self, cx, cy, cz, sx, sy, sz, col, rx=0.0, ry=0.0, rz=0.0):
        hx, hy, hz = sx*0.5, sy*0.5, sz*0.5
        raw = [(-hx,-hy,-hz),(hx,-hy,-hz),(hx,hy,-hz),(-hx,hy,-hz),
               (-hx,-hy,hz),(hx,-hy,hz),(hx,hy,hz),(-hx,hy,hz)]
        rot = Matrix.Rotation(rz,3,'Z') @ Matrix.Rotation(ry,3,'Y') @ Matrix.Rotation(rx,3,'X')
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
        up = Vector((0,0,1)) if abs(dn.z) < 0.95 else Vector((1,0,0))
        side = dn.cross(up).normalized()
        up2 = side.cross(dn).normalized()
        hw, hh = w*0.5, h*0.5
        ring = [(-hw,-hh),(hw,-hh),(hw,hh),(-hw,hh)]
        vi0 = [self._add_v(v0 + side*sx + up2*sy) for sx, sy in ring]
        vi1 = [self._add_v(v1 + side*sx + up2*sy) for sx, sy in ring]
        self.add_face([vi0[3], vi0[2], vi0[1], vi0[0]], col)
        self.add_face([vi1[0], vi1[1], vi1[2], vi1[3]], col)
        for k in range(4):
            kn = (k+1)%4
            self.add_face([vi0[k], vi0[kn], vi1[kn], vi1[k]], col)

    def cyl(self, p0, p1, r0, r1, col, segs=8, cap0=True, cap1=True):
        v0, v1 = Vector(p0), Vector(p1)
        d = v1 - v0
        L = d.length
        if L < 1e-5:
            return
        dn = d / L
        up = Vector((0,0,1)) if abs(dn.z) < 0.95 else Vector((1,0,0))
        ax = dn.cross(up).normalized()
        ay = dn.cross(ax).normalized()
        r0v, r1v = [], []
        for i in range(segs):
            a = 2.0*math.pi*i/segs
            off = ax*math.cos(a) + ay*math.sin(a)
            r0v.append(self._add_v(v0 + off*r0))
            r1v.append(self._add_v(v1 + off*r1))
        for i in range(segs):
            inxt = (i+1)%segs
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
        for r in range(len(rows)-1):
            count = n if close_u else n-1
            for j in range(count):
                jn = (j+1)%n
                self.add_face([grid[r][j], grid[r][jn], grid[r+1][jn], grid[r+1][j]], col)
        if cap_ends and close_u:
            self.add_face(list(reversed(grid[0])), col)
            self.add_face(grid[-1], col)

    def torus_ring(self, cx, cy, cz, R, r, col, axis='Z', segs_maj=10, segs_min=5):
        rot = Matrix.Identity(3)
        if axis == 'X':
            rot = Matrix.Rotation(math.pi*0.5, 3, 'Y')
        elif axis == 'Y':
            rot = Matrix.Rotation(math.pi*0.5, 3, 'X')
        c = Vector((cx, cy, cz))
        rings = []
        for i in range(segs_maj):
            u = 2.0*math.pi*i/segs_maj
            ring = []
            for j in range(segs_min):
                v = 2.0*math.pi*j/segs_min
                rr = R + r*math.cos(v)
                ring.append(c + rot @ Vector((rr*math.cos(u), rr*math.sin(u), r*math.sin(v))))
            rings.append(ring)
        for i in range(segs_maj):
            inxt = (i+1)%segs_maj
            for j in range(segs_min):
                jnxt = (j+1)%segs_min
                a = self._add_v(rings[i][j]); b = self._add_v(rings[inxt][j])
                c2 = self._add_v(rings[inxt][jnxt]); d = self._add_v(rings[i][jnxt])
                self.add_face([a, b, c2, d], col)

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
# Sub-Assembly Helpers
# ---------------------------------------------------------------------------

def add_guard_tower(mb: MeshBuilder, cx, cy, z_base, height=5.8):
    """Elevated steel-truss & concrete watchtower with exterior stairs, searchlights & parapet."""
    legs = [(-0.95, -0.95), (0.95, -0.95), (0.95, 0.95), (-0.95, 0.95)]
    top_s = 0.72
    for lx, ly in legs:
        mb.prism((cx + lx, cy + ly, z_base), (cx + lx * top_s, cy + ly * top_s, z_base + height), 0.16, 0.16, PAL["CONC_DARK"])
    for tz in (z_base + 1.8, z_base + 3.6):
        t = (tz - z_base) / height
        s = 1.0 * (1 - t) + top_s * t
        for i in range(4):
            a, b = legs[i], legs[(i+1)%4]
            mb.prism((cx + a[0]*s, cy + a[1]*s, tz), (cx + b[0]*s, cy + b[1]*s, tz), 0.10, 0.10, PAL["STEEL_MID"])
    # Exterior zig-zag steel stairs up to watchbox
    for st in range(10):
        t = st / 9.0
        mb.box(cx - 1.25, cy - 0.8 + t * 1.6, z_base + 0.35 + t * (height - 0.4), 0.55, 0.24, 0.06, PAL["STEEL_LIGHT"])
    mb.prism((cx - 1.50, cy - 0.8, z_base + 0.35), (cx - 1.50, cy + 0.8, z_base + height), 0.06, 0.06, PAL["STEEL_DARK"])
    # Watchbox balcony, lower concrete wall, glass windows, overhanging cap roof & searchlight
    wz = z_base + height
    mb.box(cx, cy, wz + 0.08, 2.55, 2.55, 0.18, PAL["CONC_WALL"])
    mb.box(cx, cy, wz + 0.65, 1.95, 1.95, 1.05, PAL["CONC_LIGHT"])
    mb.box(cx, cy, wz + 1.48, 1.85, 1.85, 0.65, PAL["GLASS_CYAN"])
    for kx, ky in ((-0.92, -0.92), (0.92, -0.92), (0.92, 0.92), (-0.92, 0.92)):
        mb.box(cx + kx, cy + ky, wz + 1.48, 0.14, 0.14, 0.72, PAL["STEEL_DARK"])
    mb.box(cx, cy, wz + 1.90, 2.55, 2.55, 0.22, PAL["CONC_DARK"])
    # Balcony safety handrail
    for bx in (-1.22, 1.22):
        mb.prism((cx + bx, cy - 1.22, wz + 0.95), (cx + bx, cy + 1.22, wz + 0.95), 0.05, 0.05, PAL["STEEL_DARK"])
        mb.prism((cx - 1.22, cy + bx, wz + 0.95), (cx + 1.22, cy + bx, wz + 0.95), 0.05, 0.05, PAL["STEEL_DARK"])
    # Searchlight turret on roof
    mb.cyl((cx, cy, wz + 2.02), (cx, cy, wz + 2.35), 0.14, 0.12, PAL["STEEL_DARK"], segs=7)
    mb.cyl((cx - 0.15, cy - 0.15, wz + 2.42), (cx + 0.20, cy + 0.20, wz + 2.32), 0.20, 0.24, PAL["STEEL_MID"], segs=8)
    return Vector((cx + 0.22, cy + 0.22, wz + 2.32))


def add_perimeter_fence_wall(mb: MeshBuilder, p0, p1, z_base):
    """Concrete perimeter wall + buttress ribs + steel barbed-wire Y-arm posts & wire strands."""
    v0, v1 = Vector((p0[0], p0[1], z_base)), Vector((p1[0], p1[1], z_base))
    d = v1 - v0
    L = d.length
    ang = math.atan2(d.y, d.x)
    mid = (v0 + v1) * 0.5
    mb.box(mid.x, mid.y, z_base + 1.25, L, 0.48, 2.5, PAL["CONC_WALL"], rz=ang)
    dn = d / L
    side = Vector((-dn.y, dn.x, 0))
    n_posts = max(3, int(L / 2.2) + 1)
    arm_tips_a, arm_tips_b = [], []
    for i in range(n_posts):
        t = i / (n_posts - 1)
        bp = v0.lerp(v1, t)
        # Concrete buttress pilaster
        mb.box(bp.x, bp.y, z_base + 1.30, 0.34, 0.72, 2.6, PAL["CONC_DARK"], rz=ang)
        # Y-arm fence stanchions atop wall
        top = bp + Vector((0, 0, 2.5))
        mb.cyl(top, top + Vector((0, 0, 0.85)), 0.04, 0.04, PAL["STEEL_MID"], segs=5)
        ta = top + Vector((0, 0, 1.15)) + side * 0.28
        tb = top + Vector((0, 0, 1.15)) - side * 0.28
        mb.prism(top + Vector((0,0,0.82)), ta, 0.04, 0.04, PAL["STEEL_MID"])
        mb.prism(top + Vector((0,0,0.82)), tb, 0.04, 0.04, PAL["STEEL_MID"])
        arm_tips_a.append(ta)
        arm_tips_b.append(tb)
    for i in range(len(arm_tips_a) - 1):
        mb.prism(arm_tips_a[i], arm_tips_a[i+1], 0.025, 0.025, PAL["STEEL_LIGHT"])
        mb.prism(arm_tips_b[i], arm_tips_b[i+1], 0.025, 0.025, PAL["STEEL_LIGHT"])


def add_ferry_boat(mb: MeshBuilder, cx, cy, z_water, rot_z=0.0):
    """Moored Armored Prison Ferry Boat with tapered lofted hull, window cabin & wheelhouse."""
    rot = Matrix.Rotation(rot_z, 3, 'Z')
    c = Vector((cx, cy, z_water))
    def W(x, y, z):
        return c + rot @ Vector((x, y, z))
    stations = [(-3.4, 0.85, 0.05), (-1.8, 1.38, 0.0), (0.8, 1.35, 0.0), (2.6, 0.85, 0.14), (3.6, 0.06, 0.28)]
    rows = []
    for sx, bw, rake in stations:
        rows.append([
            W(sx, -bw, 0.65 + rake), W(sx, -bw * 0.8, 0.05 + rake), W(sx, 0, -0.35 + rake),
            W(sx, bw * 0.8, 0.05 + rake), W(sx, bw, 0.65 + rake),
        ])
    mb.surface(rows, PAL["FERRY_NAVY"], close_u=False, cap_ends=False)
    # Transom cap
    mb.add_face([mb._add_v(p) for p in reversed(rows[0])], PAL["FERRY_NAVY"])
    # Orange sheer trim + planked deck + passenger cabin + bridge
    mb.box(cx, cy, z_water + 0.62, 5.6, 2.2, 0.09, PAL["PIER_WOOD"], rz=rot_z)
    cab = W(-0.6, 0, 1.32)
    mb.box(cab.x, cab.y, cab.z, 3.2, 1.85, 1.35, PAL["CONC_LIGHT"], rz=rot_z)
    mb.box(cab.x, cab.y, cab.z + 0.15, 3.3, 1.92, 0.45, PAL["GLASS_CYAN"], rz=rot_z)
    wh = W(0.4, 0, 2.38)
    mb.box(wh.x, wh.y, wh.z, 1.35, 1.45, 0.85, PAL["FERRY_ORANGE"], rz=rot_z)
    mb.box(wh.x + 0.1, wh.y, wh.z + 0.10, 1.42, 1.25, 0.42, PAL["GLASS_CYAN"], rz=rot_z)
    # Life ring
    lr = W(-1.8, 0.96, 1.25)
    mb.torus_ring(lr.x, lr.y, lr.z, 0.24, 0.06, PAL["FERRY_ORANGE"], axis='Y', segs_maj=8, segs_min=5)


# ---------------------------------------------------------------------------
# 1. Ocean, Coastal Rock Crags, Perimeter Walls, Guard Towers & Yard
# ---------------------------------------------------------------------------

def build_island_and_perimeter(col):
    mb = MeshBuilder()
    rng = random.Random(303)
    search_orbs = []

    # Faceted Ocean plane + turquoise surf foam around cliff perimeter
    gx, gy = 18, 16
    pts = []
    for iy in range(gy + 1):
        row = []
        wy = -22.0 + iy * (44.0 / gy)
        for ix in range(gx + 1):
            wx = -24.0 + ix * (48.0 / gx)
            wz = 0.05 * math.sin(wx * 0.4) * math.cos(wy * 0.4) + rng.uniform(-0.02, 0.02)
            row.append((wx, wy, wz))
        pts.append(row)
    for iy in range(gy):
        for ix in range(gx):
            p00 = mb._add_v(pts[iy][ix]); p10 = mb._add_v(pts[iy][ix+1])
            p11 = mb._add_v(pts[iy+1][ix+1]); p01 = mb._add_v(pts[iy+1][ix])
            wx_c = (pts[iy][ix][0] + pts[iy+1][ix+1][0]) * 0.5
            wy_c = (pts[iy][ix][1] + pts[iy+1][ix+1][1]) * 0.5
            r_surf = (wx_c / 19.8) ** 2 + (wy_c / 16.8) ** 2
            c = PAL["SEA_FOAM"] if (0.72 < r_surf < 1.15) else PAL["SEA_DEEP"]
            mb.add_face([p00, p10, p11, p01], c)

    # Sculpted Multi-Tiered Basalt Coastal Island Plateau (Z = 0 -> 1.60m)
    rows = []
    segs = 18
    for tier, (rx, ry, z, col_t) in enumerate([(18.8, 15.8, -0.2, PAL["CLIFF_DARK"]),
                                                (17.2, 14.2, 0.85, PAL["CLIFF_MID"]),
                                                (15.8, 12.8, 1.58, PAL["CLIFF_TOP"])]):
        ring = []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            jit = rng.uniform(0.92, 1.07) if tier < 2 else 1.0
            ring.append((math.cos(a) * rx * jit, math.sin(a) * ry * jit, z))
        rows.append(ring)
    mb.surface([rows[0], rows[1]], PAL["CLIFF_DARK"], close_u=True, cap_ends=False)
    mb.surface([rows[1], rows[2]], PAL["CLIFF_MID"], close_u=True, cap_ends=False)
    mb.add_face([mb._add_v(p) for p in rows[2]], PAL["ASPHALT"])

    # Coastal boulders along water breakline
    for bi in range(16):
        a = bi * 2.0 * math.pi / 16.0
        bx = math.cos(a) * 18.2 * rng.uniform(0.94, 1.06)
        by = math.sin(a) * 15.2 * rng.uniform(0.94, 1.06)
        r = rng.uniform(0.85, 1.65)
        mb.cyl((bx, by, -0.2), (bx, by, r * 0.75), r, r * 0.45, PAL["CLIFF_DARK"] if bi % 2 else PAL["CLIFF_MID"], segs=6)

    # Perimeter Wall + Barbed-Wire Y-Arm Fence around Z=1.58 compound rectangle (-12.5..12.5, -10.0..10.0)
    z0 = 1.58
    add_perimeter_fence_wall(mb, (-12.5, -10.0), (12.5, -10.0), z0)
    add_perimeter_fence_wall(mb, (-12.5,  10.0), (-2.2, 10.0), z0)   # north dock sally-port gate gap!
    add_perimeter_fence_wall(mb, (  2.2,  10.0), (12.5, 10.0), z0)
    add_perimeter_fence_wall(mb, (-12.5, -10.0), (-12.5, 10.0), z0)
    add_perimeter_fence_wall(mb, ( 12.5, -10.0), ( 12.5, 10.0), z0)

    # 4 Corner Guard Towers with exterior stairs & spotlights
    for tx, ty in ((-12.2, -9.8), (12.2, -9.8), (-12.2, 9.8), (12.2, 9.8)):
        sp = add_guard_tower(mb, tx, ty, z0, height=5.8)
        search_orbs.append(sp)

    # North Timber Security Pier & Moored Armored Ferry Boat
    mb.box(0.0, 14.5, 0.75, 4.2, 8.2, 0.28, PAL["PIER_WOOD"])
    for py in (11.2, 14.0, 16.8):
        for px in (-1.75, 1.75):
            mb.cyl((px, py, -0.4), (px, py, 1.35), 0.14, 0.14, PAL["CLIFF_DARK"], segs=7)
    add_ferry_boat(mb, -5.8, 17.5, 0.0, rot_z=0.14)

    # Exercise Yard Court (Center-South at (0.0, -5.5, z=1.60)): Basketball Court, Hoops, Bleachers & Weights!
    mb.box(0.0, -5.5, z0 + 0.03, 7.6, 4.6, 0.05, PAL["CONC_DARK"])
    mb.box(0.0, -5.5, z0 + 0.06, 7.2, 4.2, 0.02, PAL["PAINT_WHITE"])
    mb.box(0.0, -5.5, z0 + 0.075, 6.9, 3.9, 0.02, PAL["CONC_DARK"])
    mb.box(0.0, -5.5, z0 + 0.085, 0.12, 3.9, 0.02, PAL["PAINT_WHITE"])
    for bx_s, dir_x in ((-3.55, 1.0), (3.55, -1.0)):
        mb.cyl((bx_s, -5.5, z0), (bx_s, -5.5, z0 + 2.65), 0.08, 0.07, PAL["STEEL_DARK"], segs=6)
        mb.box(bx_s + dir_x * 0.25, -5.5, z0 + 2.68, 0.08, 1.15, 0.80, PAL["PAINT_WHITE"])
        mb.torus_ring(bx_s + dir_x * 0.48, -5.5, z0 + 2.45, 0.19, 0.025, PAL["FERRY_ORANGE"], axis='Z', segs_maj=9, segs_min=4)
    # Tiered Bleachers & Weight Rack
    for bi in range(3):
        mb.box(-2.2 + bi * 0.48, -8.3, z0 + 0.28 + bi * 0.32, 0.42, 3.2, 0.12, PAL["STEEL_LIGHT"])
    mb.box(2.5, -8.4, z0 + 0.35, 1.25, 0.50, 0.35, PAL["STEEL_DARK"])
    mb.cyl((2.5, -9.0, z0 + 0.72), (2.5, -7.8, z0 + 0.72), 0.03, 0.03, PAL["STEEL_LIGHT"], segs=6)
    for dy_w in (-0.48, 0.48):
        mb.cyl((2.5, -8.4 + dy_w - 0.04, z0 + 0.72), (2.5, -8.4 + dy_w + 0.04, z0 + 0.72), 0.18, 0.18, PAL["STEEL_DARK"], segs=8)

    mb.build_object("Prison_IslandAndPerimeter_Mesh", col)
    es = get_emit_material("Emit_Searchlight", EMIT_SEARCH, 3.2)
    for idx, p in enumerate(search_orbs):
        emit_orb(f"Tower_Searchlight_{idx}", col, p, 0.18, es)


# ---------------------------------------------------------------------------
# 2. West Cellblock D Cutaway (Two Tiers of Cells, Catwalk, Roof Trusses & Mess)
# ---------------------------------------------------------------------------

def build_cellblock_cutaway(col):
    mb = MeshBuilder()
    z0 = 1.58
    bx0, by0 = -7.2, 2.2   # 7.2 x 10.4 footprint on west yard

    # Concrete foundation slab & outer West/North/South structural walls (Cutaway opens +X East!)
    mb.box(bx0, by0, z0 + 0.12, 6.2, 10.6, 0.24, PAL["CONC_LIGHT"])
    mb.box(bx0 - 2.95, by0, z0 + 2.85, 0.35, 10.6, 5.5, PAL["CONC_WALL"])   # Rear west wall
    mb.box(bx0, by0 + 5.12, z0 + 2.85, 6.2, 0.35, 5.5, PAL["CONC_WALL"])   # North end wall
    mb.box(bx0, by0 - 5.12, z0 + 2.85, 6.2, 0.35, 5.5, PAL["CONC_WALL"])   # South end wall
    # Exterior concrete pilasters, yard access door, fire pipe & vents on South gable wall!
    for px_s in (-2.9, 0.0, 2.9):
        mb.box(bx0 + px_s, by0 - 5.32, z0 + 2.85, 0.36, 0.24, 5.6, PAL["CONC_DARK"])
    mb.box(bx0 - 1.35, by0 - 5.32, z0 + 1.25, 1.05, 0.14, 2.15, PAL["STEEL_DARK"])
    mb.box(bx0 - 1.35, by0 - 5.40, z0 + 1.65, 0.42, 0.05, 0.36, PAL["GLASS_CYAN"])
    mb.box(bx0 + 1.35, by0 - 5.32, z0 + 3.65, 1.15, 0.14, 0.72, PAL["STEEL_MID"])
    mb.cyl((bx0 + 2.45, by0 - 5.38, z0), (bx0 + 2.45, by0 - 5.38, z0 + 5.4), 0.07, 0.07, PAL["STEEL_LIGHT"], segs=6)
    # Barred clerestory windows on exterior west wall
    for wy_o in (-3.2, -1.0, 1.2, 3.4):
        mb.box(bx0 - 3.12, by0 + wy_o, z0 + 4.2, 0.10, 1.15, 0.72, PAL["GLASS_CYAN"])
        for bi in range(-2, 3):
            mb.cyl((bx0 - 3.16, by0 + wy_o + bi * 0.22, z0 + 3.85), (bx0 - 3.16, by0 + wy_o + bi * 0.22, z0 + 4.55), 0.025, 0.025, PAL["STEEL_DARK"], segs=4)

    # Exposed Pitched Steel Open-Web Roof Trusses + Partial Edge Overhang (architectural silhouette, unobstructed cutaway!)
    for ty_o in (-4.8, -2.4, 0.0, 2.4, 4.8):
        pL = (bx0 - 3.1, by0 + ty_o, z0 + 5.65)
        pR = (bx0 + 3.1, by0 + ty_o, z0 + 5.65)
        pTop = (bx0, by0 + ty_o, z0 + 6.75)
        mb.prism(pL, pR, 0.12, 0.12, PAL["STEEL_DARK"])
        mb.prism(pL, pTop, 0.14, 0.14, PAL["STEEL_MID"])
        mb.prism(pR, pTop, 0.14, 0.14, PAL["STEEL_MID"])
        mb.prism((bx0, by0 + ty_o, z0 + 5.65), pTop, 0.10, 0.10, PAL["STEEL_MID"])
    mb.box(bx0 - 1.55, by0, z0 + 6.22, 3.25, 10.8, 0.10, PAL["CONC_DARK"], ry=-0.34)   # Rear west half-roof panel so cells show clearly!

    # Two Tiers of 4 Detailed Prison Cells along West Wall (cells extend X = bx0-2.8 to bx0-0.2)
    cell_depth = 2.6
    for tier in (0, 1):
        cz = z0 + 0.24 + tier * 2.65
        if tier == 1:
            # Second-tier concrete slab + East Catwalk Balcony + Railings
            mb.box(bx0 - 1.0, by0, cz - 0.10, 3.8, 10.2, 0.20, PAL["CONC_LIGHT"])
            for post_i in range(11):
                py = by0 - 4.8 + post_i * 0.96
                mb.cyl((bx0 + 0.85, py, cz), (bx0 + 0.85, py, cz + 0.95), 0.035, 0.035, PAL["STEEL_LIGHT"], segs=5)
            mb.prism((bx0 + 0.85, by0 - 4.85, cz + 0.95), (bx0 + 0.85, by0 + 4.85, cz + 0.95), 0.06, 0.06, PAL["STEEL_LIGHT"])
            mb.prism((bx0 + 0.85, by0 - 4.85, cz + 0.50), (bx0 + 0.85, by0 + 4.85, cz + 0.50), 0.04, 0.04, PAL["STEEL_LIGHT"])

        for ci in range(4):
            cy_c = by0 - 3.6 + ci * 2.4
            # Cell concrete divider walls
            mb.box(bx0 - 1.5, cy_c - 1.2, cz + 1.25, 2.7, 0.16, 2.5, PAL["CONC_WALL"])
            # Front barred cell grille wall along X = bx0 - 0.20
            for bi in range(-4, 5):
                mb.cyl((bx0 - 0.20, cy_c + bi * 0.22, cz), (bx0 - 0.20, cy_c + bi * 0.22, cz + 2.45), 0.03, 0.03, PAL["STEEL_DARK"], segs=5)
            mb.box(bx0 - 0.20, cy_c, cz + 2.45, 0.14, 2.3, 0.12, PAL["STEEL_DARK"])
            # Bunk bed frame + blue mattress + white pillow against north partition
            mb.box(bx0 - 1.65, cy_c - 0.65, cz + 0.45, 1.85, 0.78, 0.12, PAL["STEEL_MID"])
            mb.box(bx0 - 1.65, cy_c - 0.65, cz + 0.58, 1.75, 0.72, 0.14, PAL["BUNK_BLUE"])
            mb.box(bx0 - 2.30, cy_c - 0.65, cz + 0.70, 0.36, 0.56, 0.10, PAL["PILLOW_WHT"])
            # Stainless toilet + pedestal sink against back wall
            mb.cyl((bx0 - 2.45, cy_c + 0.72, cz), (bx0 - 2.45, cy_c + 0.72, cz + 0.42), 0.18, 0.20, PAL["STEEL_LIGHT"], segs=8)
            mb.box(bx0 - 2.55, cy_c + 0.22, cz + 0.78, 0.32, 0.42, 0.16, PAL["STEEL_LIGHT"])

    # Mess Hall Tables & Steel Benches on ground floor East strip (bx0 + 1.8)
    for my_t in (-2.4, 2.0):
        mb.box(bx0 + 1.85, by0 + my_t, z0 + 0.92, 1.05, 2.4, 0.10, PAL["STEEL_LIGHT"])
        mb.box(bx0 + 1.85, by0 + my_t, z0 + 0.52, 0.25, 1.8, 0.75, PAL["STEEL_DARK"])
        for side_x in (-0.75, 0.75):
            mb.box(bx0 + 1.85 + side_x, by0 + my_t, z0 + 0.58, 0.34, 2.2, 0.08, PAL["JUMPSUIT_ORG"])
        mb.box(bx0 + 1.85, by0 + my_t - 0.5, z0 + 1.00, 0.36, 0.28, 0.04, PAL["JUMPSUIT_ORG"])

    mb.build_object("Prison_Cellblock_Cutaway_Mesh", col)


# ---------------------------------------------------------------------------
# 3. East Visitation, Security Control & Intake Wing (Rich Cutaway)
# ---------------------------------------------------------------------------

def build_visitation_and_intake(col):
    mb = MeshBuilder()
    z0 = 1.58
    vx0, vy0 = 6.8, 2.2
    emit_cyan = []

    # Foundation + outer East/North/South walls (Cutaway opens West toward Yard!)
    mb.box(vx0, vy0, z0 + 0.12, 6.2, 9.6, 0.24, PAL["CONC_LIGHT"])
    mb.box(vx0 + 2.95, vy0, z0 + 2.15, 0.35, 9.6, 4.1, PAL["CONC_WALL"])
    mb.box(vx0, vy0 + 4.62, z0 + 2.15, 6.2, 0.35, 4.1, PAL["CONC_WALL"])
    mb.box(vx0, vy0 - 4.62, z0 + 2.15, 6.2, 0.35, 4.1, PAL["CONC_WALL"])
    # Exterior concrete pilasters, steel security door & conduit pipes on South Visitation end wall!
    for px_s in (-2.9, 0.0, 2.9):
        mb.box(vx0 + px_s, vy0 - 4.82, z0 + 2.15, 0.36, 0.24, 4.2, PAL["CONC_DARK"])
    mb.box(vx0 + 1.25, vy0 - 4.82, z0 + 1.22, 1.05, 0.14, 2.10, PAL["STEEL_DARK"])
    mb.box(vx0 - 1.35, vy0 - 4.82, z0 + 2.65, 1.25, 0.14, 0.75, PAL["GLASS_CYAN"])
    mb.box(vx0 + 0.0,  vy0 - 4.82, z0 + 3.45, 0.75, 0.16, 0.35, PAL["FERRY_ORANGE"])

    # Open-web flat steel roof trusses + partial east overhang + HVAC units
    for ty_o in (-4.2, -1.4, 1.4, 4.2):
        mb.prism((vx0 - 2.9, vy0 + ty_o, z0 + 4.22), (vx0 + 2.9, vy0 + ty_o, z0 + 4.22), 0.14, 0.16, PAL["STEEL_DARK"])
        mb.prism((vx0 - 2.9, vy0 + ty_o, z0 + 3.85), (vx0 + 2.9, vy0 + ty_o, z0 + 3.85), 0.10, 0.10, PAL["STEEL_MID"])
    mb.box(vx0 + 1.55, vy0, z0 + 4.35, 3.2, 9.8, 0.14, PAL["CONC_DARK"])
    mb.box(vx0 + 1.65, vy0 + 2.2, z0 + 4.78, 1.45, 1.65, 0.72, PAL["STEEL_LIGHT"])

    # 3 Visitation Cubicle Stations (Polycarbonate glass screen + intercoms + stools on South side)
    mb.box(vx0, vy0 - 1.6, z0 + 0.65, 0.85, 5.2, 1.05, PAL["CONC_LIGHT"])
    mb.box(vx0, vy0 - 1.6, z0 + 1.65, 0.08, 5.1, 1.05, PAL["GLASS_CYAN"])
    for cy_v in (-3.2, -1.6, 0.0):
        # Divider screens & inmate/visitor stools + black intercom handsets
        mb.box(vx0, vy0 + cy_v + 0.78, z0 + 1.25, 1.4, 0.10, 1.75, PAL["STEEL_MID"])
        for side_s in (-0.95, 0.95):
            mb.cyl((vx0 + side_s, vy0 + cy_v, z0 + 0.24), (vx0 + side_s, vy0 + cy_v, z0 + 0.65), 0.06, 0.06, PAL["STEEL_DARK"], segs=6)
            mb.cyl((vx0 + side_s, vy0 + cy_v, z0 + 0.65), (vx0 + side_s, vy0 + cy_v, z0 + 0.72), 0.22, 0.22, PAL["JUMPSUIT_ORG"] if side_s < 0 else PAL["BUNK_BLUE"], segs=8)
            mb.box(vx0 + (0.08 if side_s > 0 else -0.08), vy0 + cy_v - 0.18, z0 + 1.55, 0.08, 0.10, 0.26, PAL["STEEL_DARK"])

    # Warden's Desk, Security CCTV Monitors & Filing Cabinets on North end (vy0 + 2.8)
    mb.box(vx0 + 0.8, vy0 + 2.9, z0 + 0.62, 1.25, 2.2, 0.78, PAL["OAK_DESK"])
    for my_m in (2.3, 3.3):
        mb.box(vx0 + 0.65, vy0 + my_m, z0 + 1.25, 0.10, 0.68, 0.46, PAL["STEEL_DARK"])
        emit_cyan.append((vx0 + 0.58, vy0 + my_m, z0 + 1.25))
    mb.box(vx0 + 2.35, vy0 + 2.9, z0 + 1.15, 0.75, 1.85, 1.85, PAL["STEEL_MID"])

    mb.build_object("Prison_Visitation_And_Intake_Mesh", col)
    ec = get_emit_material("Emit_MonitorCyan", EMIT_CYAN, 3.2)
    for idx, p in enumerate(emit_cyan):
        emit_orb(f"CCTV_Glow_{idx}", col, p, 0.12, ec)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"

    c_perim = bpy.data.collections.new("Prison_IslandAndPerimeter")
    c_cell  = bpy.data.collections.new("Prison_Cellblock_Cutaway")
    c_visit = bpy.data.collections.new("Prison_Visitation_And_Intake")
    for c in (c_perim, c_cell, c_visit):
        scene.collection.children.link(c)

    build_island_and_perimeter(c_perim)
    build_cellblock_cutaway(c_cell)
    build_visitation_and_intake(c_visit)

    bpy.ops.wm.save_as_mainfile(filepath=BLEND_PATH)
    bpy.ops.export_scene.gltf(filepath=GLB_PATH, export_format="GLB", use_selection=False)
    print(f"Exported {BLEND_PATH} and {GLB_PATH}")


if __name__ == "__main__":
    main()
