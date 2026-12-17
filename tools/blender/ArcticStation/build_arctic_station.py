"""High-detail low-poly Secret Arctic Research Station builder (Blender 5.3).

Outputs:
  ArcticStation_Base_And_IceCaves.blend
  ArcticStation_Base_And_IceCaves.glb

Collections:
  - Arctic_Glacier_And_IceCaves
  - Arctic_ElevatedResearchPods
"""

import math
import os
import random
import bpy
import bmesh
from mathutils import Matrix, Vector

OUT_DIR = r"f:\dev\lowpoly world\WorldBuilder\tools\blender\ArcticStation"
BLEND_PATH = os.path.join(OUT_DIR, "ArcticStation_Base_And_IceCaves.blend")
GLB_PATH = os.path.join(OUT_DIR, "ArcticStation_Base_And_IceCaves.glb")


def hex_lin(h: str):
    h = h.lstrip("#")
    srgb = [int(h[i:i+2], 16) / 255.0 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in srgb]
    return (lin[0], lin[1], lin[2], 1.0)


PAL = {
    "SNOW_LIGHT":   hex_lin("#E9F2F7"),
    "SNOW_MID":     hex_lin("#C8DCE8"),
    "ICE_PALE":     hex_lin("#8CC5E3"),
    "ICE_DEEP":     hex_lin("#2D7CA8"),
    "ICE_DARK":     hex_lin("#123957"),
    "POD_ORANGE":   hex_lin("#DF5B26"),
    "POD_YELLOW":   hex_lin("#E2A42B"),
    "POD_WHITE":    hex_lin("#E4E8EC"),
    "STEEL_DARK":   hex_lin("#2C343C"),
    "STEEL_MID":    hex_lin("#64727D"),
    "STEEL_LIGHT":  hex_lin("#A2AFB8"),
    "TRUSS_YELLOW": hex_lin("#D69E2E"),
    "RADOME_WHITE": hex_lin("#F0F4F7"),
    "WOOD_DECK":    hex_lin("#8C6C4D"),
    "GLASS_CYAN":   hex_lin("#489BB8"),
    "DRUM_RED":     hex_lin("#B5352E"),
    "ALIEN_TITAN":  hex_lin("#3E4A56"),
    "SOLAR_BLUE":   hex_lin("#1A3566"),
}

EMIT_CYAN  = hex_lin("#40F0E0")
EMIT_AMBER = hex_lin("#FFAA3B")
EMIT_RED   = hex_lin("#FF4638")


def get_vc_material(name="Arctic_Mat"):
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

    def oval(self, cx, cy, cz, rx, ry, rz, col, segs=10, rings=4):
        pts = []
        for ir in range(1, rings):
            phi = math.pi * ir / rings
            ring = []
            for iseg in range(segs):
                th = 2.0 * math.pi * iseg / segs
                ring.append(self._add_v((cx + rx*math.sin(phi)*math.cos(th),
                                         cy + ry*math.sin(phi)*math.sin(th),
                                         cz + rz*math.cos(phi))))
            pts.append(ring)
        top = self._add_v((cx, cy, cz+rz))
        bot = self._add_v((cx, cy, cz-rz))
        for iseg in range(segs):
            inxt = (iseg+1)%segs
            self.add_face([top, pts[0][iseg], pts[0][inxt]], col)
            self.add_face([bot, pts[-1][inxt], pts[-1][iseg]], col)
        for ir in range(len(pts)-1):
            for iseg in range(segs):
                inxt = (iseg+1)%segs
                self.add_face([pts[ir][iseg], pts[ir+1][iseg], pts[ir+1][inxt], pts[ir][inxt]], col)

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

    def catenary(self, p0, p1, sag, r, col, steps=6):
        v0, v1 = Vector(p0), Vector(p1)
        pts = [v0.lerp(v1, i/steps) - Vector((0,0, sag*4*(i/steps)*(1-i/steps))) for i in range(steps+1)]
        for i in range(steps):
            self.cyl(pts[i], pts[i+1], r, r, col, segs=4)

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
# Chamfered Polar Pod, Cross-Braced Stilts, & Open-Truss Lattice Helpers
# ---------------------------------------------------------------------------

def add_polar_pod(mb: MeshBuilder, cx, cy, z_floor, length, width, height, col_main, col_rib, col_trim, rot_z=0.0):
    """Chamfered 8-corner octagonal polar research module on a cross-braced steel stilt frame."""
    rot = Matrix.Rotation(rot_z, 3, 'Z')
    c = Vector((cx, cy, z_floor))
    def W(x, y, z):
        return c + rot @ Vector((x, y, z))

    hl, hw = length * 0.5, width * 0.5
    ch = min(width, height) * 0.24
    # Octagonal YZ profile extruded along X with tapered end bulkheads
    yz_ring = [
        (-hw + ch, 0.0), ( hw - ch, 0.0),
        ( hw,      ch),  ( hw,      height - ch),
        ( hw - ch, height), (-hw + ch, height),
        (-hw,      height - ch), (-hw, ch),
    ]
    stations = [(-hl, 0.88), (-hl + 0.55, 1.0), (hl - 0.55, 1.0), (hl, 0.88)]
    rows = []
    for sx, scale in stations:
        yc = 0.0
        zc = height * 0.5
        rows.append([W(sx, yc + py * scale, zc + (pz - zc) * scale) for py, pz in yz_ring])
    mb.surface(rows, col_main, close_u=True, cap_ends=True)

    # Structural circumferential alloy rib bands + recessed glazed porthole windows on sides
    n_ribs = max(3, int(length / 1.8) + 1)
    for i in range(n_ribs):
        rx = -hl + 0.7 + i * ((length - 1.4) / max(1, n_ribs - 1))
        ring_a = [W(rx - 0.07, py * 1.025, height*0.5 + (pz - height*0.5)*1.025) for py, pz in yz_ring]
        ring_b = [W(rx + 0.07, py * 1.025, height*0.5 + (pz - height*0.5)*1.025) for py, pz in yz_ring]
        mb.surface([ring_a, ring_b], col_rib, close_u=True, cap_ends=False)

    # Framed recessed observation windows along both +Y and -Y flanks
    n_win = max(2, int(length / 2.6))
    for i in range(n_win):
        wx = -hl + 1.45 + i * ((length - 2.9) / max(1, n_win - 1))
        for side in (-1.0, 1.0):
            wp = W(wx, side * (hw + 0.02), height * 0.56)
            mb.box(wp.x, wp.y, wp.z, 1.15, 0.14, 0.82, col_trim, rz=rot_z)
            gp = W(wx, side * (hw + 0.06), height * 0.56)
            mb.box(gp.x, gp.y, gp.z, 0.92, 0.08, 0.62, PAL["GLASS_CYAN"], rz=rot_z)

    # Steel I-beam stilts + diagonal X-bracing down to snowpad (z = -z_floor)
    stilt_xs = (-hl * 0.72, 0.0, hl * 0.72)
    stilt_ys = (-hw * 0.75, hw * 0.75)
    for sx in stilt_xs:
        mb.prism(W(sx, -hw * 0.88, -0.10), W(sx, hw * 0.88, -0.10), 0.20, 0.22, col_trim)
        for sy in stilt_ys:
            top_p = W(sx, sy, -0.08)
            bot_p = W(sx, sy, -z_floor)
            mb.prism(bot_p, top_p, 0.22, 0.22, col_trim)
            # Footplate pad
            mb.box(bot_p.x, bot_p.y, bot_p.z + 0.07, 0.55, 0.55, 0.14, PAL["STEEL_MID"], rz=rot_z)
        # Transverse X-brace
        mb.prism(W(sx, -hw * 0.75, -z_floor + 0.2), W(sx, hw * 0.75, -0.2), 0.10, 0.10, PAL["STEEL_MID"])
        mb.prism(W(sx,  hw * 0.75, -z_floor + 0.2), W(sx, -hw * 0.75, -0.2), 0.10, 0.10, PAL["STEEL_MID"])
    for sy in stilt_ys:
        for k in range(len(stilt_xs) - 1):
            mb.prism(W(stilt_xs[k], sy, -z_floor + 0.2), W(stilt_xs[k+1], sy, -0.2), 0.10, 0.10, PAL["STEEL_MID"])
            mb.prism(W(stilt_xs[k+1], sy, -z_floor + 0.2), W(stilt_xs[k], sy, -0.2), 0.10, 0.10, PAL["STEEL_MID"])


def add_lattice_derrick(mb: MeshBuilder, cx, cy, z0, base_w, top_w, height, col_steel, col_acc):
    """True 4-legged open steel truss ice-core drilling derrick (zero solid box!)."""
    tiers = 5
    pts = []
    for it in range(tiers + 1):
        t = it / tiers
        hw = (base_w * (1.0 - t) + top_w * t) * 0.5
        z = z0 + height * t
        pts.append([
            (cx - hw, cy - hw, z), (cx + hw, cy - hw, z),
            (cx + hw, cy + hw, z), (cx - hw, cy + hw, z),
        ])
    # 4 corner legs + perimeter girts + X-diagonals
    for c_i in range(4):
        mb.prism(pts[0][c_i], pts[-1][c_i], 0.16, 0.16, col_steel)
    for it in range(tiers):
        for c_i in range(4):
            cn = (c_i + 1) % 4
            mb.prism(pts[it+1][c_i], pts[it+1][cn], 0.11, 0.11, col_steel)
            mb.prism(pts[it][c_i], pts[it+1][cn], 0.075, 0.075, col_acc)
            mb.prism(pts[it][cn], pts[it+1][c_i], 0.075, 0.075, col_acc)
    # Working platform deck at z0 + 1.5m + crow's nest cap + spinning central drill stem
    mb.box(cx, cy, z0 + 1.45, base_w * 0.92, base_w * 0.92, 0.16, PAL["STEEL_DARK"])
    mb.box(cx, cy, z0 + height + 0.10, top_w * 1.45, top_w * 1.45, 0.18, PAL["TRUSS_YELLOW"])
    mb.cyl((cx, cy, z0 - 0.1), (cx, cy, z0 + height + 0.1), 0.14, 0.12, PAL["STEEL_LIGHT"], segs=8)
    # Anchor guy-wires
    for c_i in range(4):
        mb.catenary(pts[3][c_i], (cx + (c_i in (1,2) and 4.5 or -4.5), cy + (c_i >= 2 and 4.5 or -4.5), 0.0), 0.15, 0.02, PAL["STEEL_MID"], steps=5)


def add_skybridge_tunnel(mb: MeshBuilder, p0, p1, w, h, col_shell, col_rib, col_truss):
    """Tubular corrugated skybridge connecting research pods with support truss below."""
    v0, v1 = Vector(p0), Vector(p1)
    d = v1 - v0
    L = d.length
    ang = math.atan2(d.y, d.x)
    mid = (v0 + v1) * 0.5
    mb.box(mid.x, mid.y, mid.z + h * 0.5, L, w, h, col_shell, rz=ang)
    # Under-slung truss spine & exterior rib bands + portholes
    mb.prism(v0 - Vector((0,0,0.35)), v1 - Vector((0,0,0.35)), 0.16, 0.16, col_truss)
    n_ribs = max(3, int(L / 1.1))
    for i in range(n_ribs):
        t = (i + 0.5) / n_ribs
        rp = v0.lerp(v1, t)
        mb.box(rp.x, rp.y, rp.z + h * 0.5, 0.14, w + 0.12, h + 0.12, col_rib, rz=ang)
        if i % 2 == 1:
            mb.box(rp.x, rp.y, rp.z + h * 0.55, 0.45, w + 0.16, 0.45, PAL["GLASS_CYAN"], rz=ang)


# ---------------------------------------------------------------------------
# 1. Glacier Terrain, Sculpted Ice Caves & Buried Precursor Wreck
# ---------------------------------------------------------------------------

def build_glacier_and_caves(col):
    mb = MeshBuilder()
    rng = random.Random(202)
    emit_cyan = []

    # Sculpted snow/ice field with sunken glacial crevasse on east side
    gx, gy = 18, 14
    pts = []
    for iy in range(gy + 1):
        row = []
        wy = -17.0 + iy * (34.0 / gy)
        for ix in range(gx + 1):
            wx = -24.0 + ix * (48.0 / gx)
            # Lift glacier shelves toward N/NE corners, gentle drifts elsewhere
            ridge = 0.0
            if wx > 9.0 and wy > 3.0:
                ridge = 0.45
            crev = -0.35 if (4.0 < wx < 9.0 and -7.0 < wy < 1.0) else 0.0
            wz = ridge + crev + rng.uniform(-0.06, 0.10)
            row.append((wx, wy, wz))
        pts.append(row)
    for iy in range(gy):
        for ix in range(gx):
            p00 = mb._add_v(pts[iy][ix]); p10 = mb._add_v(pts[iy][ix+1])
            p11 = mb._add_v(pts[iy+1][ix+1]); p01 = mb._add_v(pts[iy+1][ix])
            h_n = (ix * 11 + iy * 7 + (ix * iy)) % 5
            c = PAL["ICE_PALE"] if pts[iy][ix][2] < -0.15 else (PAL["SNOW_MID"] if h_n in (0, 2) else PAL["SNOW_LIGHT"])
            mb.add_face([p00, p10, p11, p01], c)

    # ---- Sculpted Terraced Glacier Massif & Ribbed Ice Cave Cavern at (13.5, 7.5) ----
    # Layered glacial crag tiers (zero single blocks!)
    def glacier_crag(cx, cy, rx, ry, h, seed):
        r2 = random.Random(seed)
        rows = []
        for it in range(5):
            t = it / 4.0
            sc = 1.0 - 0.15 * it
            ring = []
            for iseg in range(9):
                a = 2.0 * math.pi * iseg / 9
                jit = r2.uniform(0.78, 1.22)
                ring.append((cx + math.cos(a)*rx*sc*jit, cy + math.sin(a)*ry*sc*jit, h*(t**0.88)))
            rows.append(ring)
        for it in range(4):
            c = PAL["ICE_DEEP"] if it == 0 else (PAL["ICE_PALE"] if it < 3 else PAL["SNOW_LIGHT"])
            mb.surface([rows[it], rows[it+1]], c, close_u=True, cap_ends=False)
        mb.add_face([mb._add_v(p) for p in rows[-1]], PAL["SNOW_LIGHT"])

    glacier_crag(16.5, 8.8, 5.4, 4.4, 9.8, 11)
    glacier_crag(10.8, 11.2, 3.8, 3.0, 6.6, 22)
    glacier_crag(19.2, 2.8, 3.8, 3.2, 7.2, 33)

    # Arched Blue Ice Cavern Portal tucked smoothly into glacier crags (no protruding block!)
    cx_c, cy_c = 13.4, 6.8
    ang_c = 2.45
    rotc = Matrix.Rotation(ang_c, 3, 'Z')
    mb.cyl((cx_c, cy_c, 0.0), (cx_c, cy_c, 3.4), 2.55, 1.55, PAL["ICE_DARK"], segs=7)
    # Jagged tapered ice cavern portal arches + hanging icicles
    for ri in range(4):
        d_off = -1.6 + ri * 0.72
        for side in (-1.0, 1.0):
            p_base = Vector((cx_c, cy_c, 0.0)) + rotc @ Vector((d_off, side * 2.15, 0.0))
            p_knee = Vector((cx_c, cy_c, 0.0)) + rotc @ Vector((d_off, side * 1.65, 2.75))
            p_apex = Vector((cx_c, cy_c, 0.0)) + rotc @ Vector((d_off, 0.0, 3.65))
            mb.prism(p_base, p_knee, 0.42, 0.42, PAL["ICE_DEEP"])
            mb.prism(p_knee, p_apex, 0.36, 0.36, PAL["ICE_PALE"])
        ic_p = Vector((cx_c, cy_c, 3.3)) + rotc @ Vector((d_off, 0.45 * (1 if ri % 2 else -1), 0.0))
        mb.cyl(ic_p, ic_p - Vector((0, 0, 0.90)), 0.14, 0.015, PAL["ICE_PALE"], segs=5)

    # Unexplained Buried Alien Precursor Hull Arc protruding from ice cave mouth!
    ufo_p = Vector((cx_c - 1.2, cy_c - 0.8, 0.95))
    mb.cyl(ufo_p - Vector((0, 0, 0.35)), ufo_p + Vector((0, 0, 0.35)), 2.25, 1.55, PAL["ALIEN_TITAN"], segs=12)
    for k in range(6):
        a = k * 0.6 + 1.8
        rib_e = ufo_p + Vector((math.cos(a) * 2.15, math.sin(a) * 2.15, 0.05))
        mb.prism(ufo_p + Vector((0,0,0.32)), rib_e, 0.14, 0.12, PAL["STEEL_LIGHT"])
        emit_cyan.append((rib_e + Vector((0,0,0.12)), 0.11))
    emit_cyan.append((ufo_p + Vector((0,0,0.45)), 0.38))

    # Ice-Core Sample Yard & Flags along snow trail
    for fx, fy in ((-2.0, -7.5), (3.5, -5.5), (8.2, 2.2)):
        mb.cyl((fx, fy, 0.0), (fx, fy, 1.65), 0.03, 0.025, PAL["STEEL_MID"], segs=5)
        mb.box(fx + 0.18, fy, 1.48, 0.34, 0.04, 0.24, PAL["DRUM_RED"])

    mb.build_object("Arctic_Glacier_And_IceCaves_Mesh", col)
    ec = get_emit_material("Emit_AlienCyan", EMIT_CYAN, 3.2)
    for idx, (pos, r) in enumerate(emit_cyan):
        emit_orb(f"IceCave_Anomaly_{idx}", col, pos, r, ec)


# ---------------------------------------------------------------------------
# 2. Elevated Polar Research Modules, Skybridges & Open-Truss Drill Derrick
# ---------------------------------------------------------------------------

def build_elevated_pods(col):
    mb = MeshBuilder()
    emit_warm = []
    emit_red = []
    emit_cyan = []

    # ---- Pod A: Chamfered Octagonal Command Hab at (-9.5, 4.2, z_floor=2.2) ----
    add_polar_pod(mb, -9.5, 4.2, 2.2, 8.4, 4.2, 2.9, PAL["POD_ORANGE"], PAL["POD_WHITE"], PAL["STEEL_DARK"], rot_z=0.10)
    # Exterior elevated entry balcony + safety yellow handrail + diagonal caged steel staircase
    mb.box(-5.2, 4.4, 2.22, 1.6, 2.4, 0.14, PAL["STEEL_MID"], rz=0.10)
    mb.prism((-4.5, 3.3, 3.15), (-4.5, 5.5, 3.15), 0.06, 0.06, PAL["TRUSS_YELLOW"])
    for st in range(7):
        t = st / 6.0
        sx = -4.5 + t * 2.2
        sz = 2.0 - t * 1.8
        mb.box(sx, 3.7, sz, 0.36, 1.15, 0.08, PAL["STEEL_LIGHT"], rz=0.10)
    mb.prism((-4.5, 3.15, 2.2), (-2.3, 3.15, 0.2), 0.08, 0.12, PAL["TRUSS_YELLOW"])
    mb.prism((-4.5, 4.25, 2.2), (-2.3, 4.25, 0.2), 0.08, 0.12, PAL["TRUSS_YELLOW"])
    # Roof geodesic radome + sat dish + solar panels + beacon
    mb.oval(-11.2, 4.1, 5.35, 1.05, 1.05, 0.95, PAL["RADOME_WHITE"], segs=10, rings=4)
    mb.cyl((-8.2, 4.6, 5.10), (-7.8, 5.1, 6.25), 0.10, 0.72, PAL["POD_WHITE"], segs=10)
    mb.box(-6.8, 4.0, 5.35, 1.4, 2.2, 0.08, PAL["SOLAR_BLUE"], ry=0.32, rz=0.10)
    emit_red.append(((-11.2, 4.1, 6.38), 0.14))
    emit_warm.append(((-5.2, 4.4, 3.6), 0.14))

    # ---- Pod B: Cryo-Biology Laboratory at (-8.8, -5.2, z_floor=2.2) ----
    add_polar_pod(mb, -8.8, -5.2, 2.2, 7.6, 3.8, 2.8, PAL["POD_WHITE"], PAL["POD_ORANGE"], PAL["STEEL_DARK"], rot_z=-0.08)
    # Corrugated Skybridge linking Pod A & Pod B!
    add_skybridge_tunnel(mb, (-9.2, 2.0, 2.45), (-9.0, -3.2, 2.45), 1.85, 2.15, PAL["STEEL_LIGHT"], PAL["POD_ORANGE"], PAL["TRUSS_YELLOW"])
    # Exterior vertical cryo spheres + stainless piping
    for cx_t in (-13.6, -13.6):
        pass
    for ty_t, tcol in ((-6.1, PAL["POD_WHITE"]), (-4.3, PAL["ICE_PALE"])):
        mb.cyl((-13.4, ty_t, 0.0), (-13.4, ty_t, 2.6), 0.65, 0.65, tcol, segs=10)
        mb.oval(-13.4, ty_t, 2.6, 0.65, 0.65, 0.45, tcol, segs=10, rings=3)
        mb.prism((-13.4, ty_t, 2.4), (-12.5, ty_t, 2.4), 0.10, 0.10, PAL["STEEL_MID"])
    emit_cyan.append(((-8.8, -3.3, 3.7), 0.15))

    # ---- Pod C: Open Lattice Steel Ice-Core Drill Derrick at (3.2, 5.4) ----
    add_lattice_derrick(mb, 3.2, 5.4, 0.0, 3.6, 1.5, 9.2, PAL["TRUSS_YELLOW"], PAL["STEEL_DARK"])
    # Adjacent yellow generator & fuel drum sled
    mb.box(-0.6, 6.2, 0.85, 2.8, 1.8, 1.45, PAL["POD_YELLOW"])
    mb.box(-0.6, 6.2, 0.12, 3.2, 2.1, 0.18, PAL["STEEL_DARK"])
    mb.cyl((-1.2, 6.2, 1.58), (-1.2, 6.2, 2.45), 0.10, 0.09, PAL["STEEL_DARK"], segs=7)
    for dy_d in (4.5, 5.3):
        mb.cyl((-1.8, dy_d, 0.0), (-1.8, dy_d, 0.85), 0.28, 0.28, PAL["DRUM_RED"], segs=8)
    emit_red.append(((3.2, 5.4, 9.55), 0.18))

    # ---- Helipad & Windsock Mast at (2.8, -7.8) ----
    hx, hy = 2.8, -7.8
    mb.cyl((hx, hy, 0.0), (hx, hy, 0.22), 4.2, 4.0, PAL["STEEL_DARK"], segs=8)
    mb.cyl((hx, hy, 0.22), (hx, hy, 0.26), 3.4, 3.4, PAL["STEEL_MID"], segs=8)
    # Crisp painted 'H' marking slightly above deck (0.04m offset, zero Z-fighting)
    mb.box(hx - 0.85, hy, 0.29, 0.34, 2.2, 0.05, PAL["TRUSS_YELLOW"])
    mb.box(hx + 0.85, hy, 0.29, 0.34, 2.2, 0.05, PAL["TRUSS_YELLOW"])
    mb.box(hx, hy, 0.29, 1.7, 0.34, 0.05, PAL["TRUSS_YELLOW"])
    for k in range(6):
        a = k * math.pi / 3.0
        emit_warm.append(((hx + math.cos(a)*3.8, hy + math.sin(a)*3.8, 0.32), 0.11))
    # Windsock mast
    mb.cyl((hx - 4.4, hy + 2.5, 0.0), (hx - 4.4, hy + 2.5, 3.8), 0.06, 0.05, PAL["STEEL_LIGHT"], segs=6)
    mb.cyl((hx - 4.4, hy + 2.5, 3.65), (hx - 3.3, hy + 2.6, 3.45), 0.24, 0.09, PAL["POD_ORANGE"], segs=8)

    mb.build_object("Arctic_ElevatedResearchPods_Mesh", col)
    ew = get_emit_material("Emit_Warm", EMIT_AMBER, 3.2)
    er = get_emit_material("Emit_Red", EMIT_RED, 3.2)
    ec = get_emit_material("Emit_AlienCyan", EMIT_CYAN, 3.2)
    for idx, (pos, r) in enumerate(emit_warm):
        emit_orb(f"Pad_Strobe_{idx}", col, pos, r, ew)
    for idx, (pos, r) in enumerate(emit_red):
        emit_orb(f"Tower_Beacon_{idx}", col, pos, r, er)
    for idx, (pos, r) in enumerate(emit_cyan):
        emit_orb(f"Lab_Glow_{idx}", col, pos, r, ec)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"

    c_ice = bpy.data.collections.new("Arctic_Glacier_And_IceCaves")
    c_pods = bpy.data.collections.new("Arctic_ElevatedResearchPods")
    scene.collection.children.link(c_ice)
    scene.collection.children.link(c_pods)

    build_glacier_and_caves(c_ice)
    build_elevated_pods(c_pods)

    bpy.ops.wm.save_as_mainfile(filepath=BLEND_PATH)
    bpy.ops.export_scene.gltf(filepath=GLB_PATH, export_format="GLB", use_selection=False)
    print(f"Exported {BLEND_PATH} and {GLB_PATH}")


if __name__ == "__main__":
    main()
