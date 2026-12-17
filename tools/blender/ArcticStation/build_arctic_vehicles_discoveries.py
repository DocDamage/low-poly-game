"""High-detail low-poly Arctic vehicles, crew & anomalies builder (Blender 5.3).

Outputs:
  ArcticStation_Vehicles_Discoveries.blend
  ArcticStation_Vehicles_Discoveries.glb

Layout:
  2 rows x 6 columns at (-8.5 + col * 3.4, 2.8 - row * 5.0, 0.0)
"""

import math
import os
import bpy
import bmesh
from mathutils import Matrix, Vector

OUT_DIR = r"f:\dev\lowpoly world\WorldBuilder\tools\blender\ArcticStation"
BLEND_PATH = os.path.join(OUT_DIR, "ArcticStation_Vehicles_Discoveries.blend")
GLB_PATH = os.path.join(OUT_DIR, "ArcticStation_Vehicles_Discoveries.glb")


def hex_lin(h: str):
    h = h.lstrip("#")
    srgb = [int(h[i:i+2], 16) / 255.0 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in srgb]
    return (lin[0], lin[1], lin[2], 1.0)


PAL = {
    "SNOW_PLINTH":  hex_lin("#DDEBF2"),
    "ICE_BLUE":     hex_lin("#7CC2E2"),
    "ICE_DEEP":     hex_lin("#2A7AA6"),
    "ORANGE":       hex_lin("#DF5B26"),
    "YELLOW":       hex_lin("#E0A52B"),
    "WHITE":        hex_lin("#EBEFF2"),
    "BLACK_TRACK":  hex_lin("#1D2126"),
    "STEEL_DARK":   hex_lin("#2E363E"),
    "STEEL_MID":    hex_lin("#6A7782"),
    "STEEL_LIGHT":  hex_lin("#A8B4BD"),
    "GLASS_CYAN":   hex_lin("#459BB9"),
    "SKIN_LIGHT":   hex_lin("#E8BA97"),
    "FUR_CREAM":    hex_lin("#E2DAC8"),
    "NAVY":         hex_lin("#233D58"),
    "BONE_FOSSIL":  hex_lin("#DDD6BE"),
    "BASALT":       hex_lin("#283038"),
    "ALIEN_TITAN":  hex_lin("#3F4D5A"),
}
EMIT_CYAN  = hex_lin("#40F0E0")
EMIT_AMBER = hex_lin("#FFAC38")


def get_vc_material(name="Arctic_Veh_Mat"):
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

    def oval(self, cx, cy, cz, rx, ry, rz, col, segs=8, rings=4):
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


def slot_pos(idx):
    row = idx // 6
    col = idx % 6
    return (-8.5 + col * 3.4, 2.8 - row * 5.0, 0.0)


def add_bogie_track_pod(mb: MeshBuilder, cx, cy, z0, length, width, height, n_wheels=4):
    """Articulated crawler track assembly with visible individual road wheels, sprockets, and track cleats!"""
    # Track tension beam frame
    mb.box(cx, cy, z0 + height * 0.5, length * 0.78, width * 0.45, height * 0.35, PAL["STEEL_MID"])
    # Individual road wheels & elevated drive idler
    for i in range(n_wheels):
        t = i / max(1, n_wheels - 1)
        wx = cx - length * 0.36 + t * length * 0.72
        wz = z0 + height * 0.42 + (0.08 if i in (0, n_wheels - 1) else 0.0)
        mb.cyl((wx, cy - width * 0.48, wz), (wx, cy + width * 0.48, wz), height * 0.34, height * 0.34, PAL["STEEL_DARK"], segs=8)
        mb.cyl((wx, cy - width * 0.50, wz), (wx, cy + width * 0.50, wz), height * 0.14, height * 0.14, PAL["YELLOW"], segs=6)
    # Upper & lower cleated track belt slabs wrapping wheels
    mb.box(cx, cy, z0 + height * 0.88, length * 0.82, width, 0.07, PAL["BLACK_TRACK"])
    mb.box(cx, cy, z0 + 0.04, length * 0.74, width, 0.07, PAL["BLACK_TRACK"])
    mb.box(cx - length * 0.44, cy, z0 + height * 0.46, 0.07, width, height * 0.52, PAL["BLACK_TRACK"], ry=-0.42)
    mb.box(cx + length * 0.44, cy, z0 + height * 0.46, 0.07, width, height * 0.52, PAL["BLACK_TRACK"], ry=0.42)


def add_arctic_crew(mb: MeshBuilder, pos, parka_col, pants_col, hood_fur=True, gear="core"):
    ox, oy, oz = pos[0], pos[1], pos[2] + 0.08
    mb.cyl((ox, oy, oz - 0.08), (ox, oy, oz), 1.0, 0.92, PAL["SNOW_PLINTH"], segs=8)
    for s in (-0.13, 0.13):
        mb.box(ox + s, oy + 0.04, oz + 0.07, 0.15, 0.25, 0.14, PAL["BLACK_TRACK"])
        mb.cyl((ox + s, oy, oz + 0.14), (ox + s, oy, oz + 0.72), 0.09, 0.10, pants_col, segs=7)
    mb.cyl((ox, oy, oz + 0.68), (ox, oy, oz + 1.38), 0.23, 0.26, parka_col, segs=8)
    mb.oval(ox, oy, oz + 1.60, 0.18, 0.19, 0.21, PAL["SKIN_LIGHT"], segs=8, rings=4)
    if hood_fur:
        mb.torus_ring(ox, oy + 0.08, oz + 1.60, 0.21, 0.06, PAL["FUR_CREAM"], axis='Y', segs_maj=10, segs_min=5)
    mb.box(ox, oy + 0.18, oz + 1.66, 0.22, 0.07, 0.08, PAL["GLASS_CYAN"])
    for sx, pose in ((-0.26, (-0.10, 0.24, -0.32)), (0.26, (0.10, 0.26, -0.10))):
        sh = Vector((ox + sx, oy, oz + 1.30))
        wr = sh + Vector(pose)
        mb.cyl(sh, wr, 0.07, 0.05, parka_col, segs=6)
        mb.oval(wr.x, wr.y, wr.z, 0.06, 0.06, 0.06, PAL["BLACK_TRACK"], segs=6, rings=2)
    if gear == "core":
        mb.cyl((ox + 0.36, oy + 0.26, oz + 0.4), (ox + 0.36, oy + 0.26, oz + 1.45), 0.07, 0.07, PAL["ICE_BLUE"], segs=8)
    elif gear == "wrench":
        mb.prism((ox + 0.36, oy + 0.26, oz + 1.1), (ox + 0.36, oy + 0.34, oz + 1.65), 0.05, 0.05, PAL["STEEL_LIGHT"])
        mb.box(ox, oy - 0.24, oz + 1.05, 0.34, 0.18, 0.42, PAL["STEEL_DARK"])
    elif gear == "rifle":
        mb.prism((ox + 0.30, oy + 0.18, oz + 1.15), (ox + 0.30, oy + 0.72, oz + 1.25), 0.05, 0.08, PAL["STEEL_DARK"])
        mb.cyl((ox - 0.18, oy - 0.22, oz + 1.2), (ox - 0.18, oy - 0.22, oz + 1.95), 0.015, 0.01, PAL["STEEL_LIGHT"], segs=4)
    return oz


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    coll = bpy.data.collections.new("Arctic_Vehicles_And_Discoveries")
    scene.collection.children.link(coll)

    ec = get_emit_material("Emit_AlienCyan", EMIT_CYAN, 3.2)
    ea = get_emit_material("Emit_Amber", EMIT_AMBER, 3.2)

    # 1. Tracked Snowcat Hauler (4 independent quad-track bogie pods + sloped cab + V-plow!)
    p = slot_pos(0); mb = MeshBuilder(); px, py, pz = p
    for sx in (-0.82, 0.78):
        for sy in (-0.68, 0.68):
            add_bogie_track_pod(mb, px + sx, py + sy, pz, 1.08, 0.38, 0.46, n_wheels=3)
    mb.box(px, py, pz + 0.56, 2.35, 1.25, 0.18, PAL["STEEL_DARK"])
    # Sloped forward cab + windshield + cargo shelter + V-plow
    mb.box(px + 0.65, py, pz + 1.05, 0.95, 1.32, 0.85, PAL["ORANGE"])
    mb.box(px + 1.15, py, pz + 1.18, 0.12, 1.12, 0.52, PAL["GLASS_CYAN"], ry=-0.35)
    mb.box(px - 0.55, py, pz + 1.08, 1.35, 1.36, 0.92, PAL["ORANGE"])
    mb.box(px - 0.55, py, pz + 1.58, 1.15, 1.15, 0.10, PAL["STEEL_MID"])
    # Articulated front snowplow blade
    mb.prism((px + 1.1, py - 0.4, pz + 0.45), (px + 1.55, py, pz + 0.35), 0.10, 0.10, PAL["YELLOW"])
    mb.prism((px + 1.1, py + 0.4, pz + 0.45), (px + 1.55, py, pz + 0.35), 0.10, 0.10, PAL["YELLOW"])
    mb.box(px + 1.62, py - 0.44, pz + 0.38, 0.14, 0.92, 0.58, PAL["YELLOW"], rz=-0.32)
    mb.box(px + 1.62, py + 0.44, pz + 0.38, 0.14, 0.92, 0.58, PAL["YELLOW"], rz=0.32)
    mb.build_object("Veh_Tracked_Snowcat_Hauler", coll)
    emit_orb("Snowcat_Beacon", coll, (px + 0.65, py, pz + 1.58), 0.10, ea)

    # 2. Mobile Ice-Core Drill Rig (6-bogie crawler + folding truss mast + auger)
    p = slot_pos(1); mb = MeshBuilder(); px, py, pz = p
    for sy in (-0.65, 0.65):
        add_bogie_track_pod(mb, px, py + sy, pz, 2.35, 0.36, 0.44, n_wheels=5)
    mb.box(px, py, pz + 0.56, 2.25, 1.15, 0.22, PAL["STEEL_DARK"])
    mb.box(px + 0.65, py - 0.22, pz + 0.98, 0.85, 0.68, 0.68, PAL["YELLOW"])
    mb.box(px + 1.08, py - 0.22, pz + 1.05, 0.08, 0.52, 0.40, PAL["GLASS_CYAN"], ry=-0.2)
    # Tilted open-truss drill mast
    m0 = Vector((px - 0.65, py, pz + 0.65))
    m1 = Vector((px - 0.95, py, pz + 2.45))
    for dy in (-0.20, 0.20):
        mb.prism(m0 + Vector((0, dy, 0)), m1 + Vector((0, dy, 0)), 0.07, 0.07, PAL["YELLOW"])
    mb.prism(m0 + Vector((0, -0.2, 0.4)), m1 + Vector((0, 0.2, 0)), 0.05, 0.05, PAL["STEEL_MID"])
    mb.cyl(m0 + Vector((-0.25, 0, -0.4)), m1 + Vector((-0.20, 0, 0)), 0.09, 0.09, PAL["STEEL_LIGHT"], segs=8)
    mb.build_object("Veh_Mobile_IceCore_DrillRig", coll)

    # 3. Arctic Hovercraft Patrol (Beveled skirt + stern ducted twin rotors)
    p = slot_pos(2); mb = MeshBuilder(); px, py, pz = p
    mb.box(px, py, pz + 0.22, 2.5, 1.48, 0.36, PAL["STEEL_DARK"])
    mb.box(px, py, pz + 0.48, 2.25, 1.32, 0.16, PAL["ORANGE"])
    mb.box(px + 0.35, py, pz + 0.88, 1.15, 0.92, 0.64, PAL["WHITE"])
    mb.box(px + 0.94, py, pz + 0.95, 0.10, 0.82, 0.44, PAL["GLASS_CYAN"], ry=-0.35)
    for sy in (-0.36, 0.36):
        mb.torus_ring(px - 0.92, py + sy, pz + 0.92, 0.30, 0.06, PAL["ORANGE"], axis='X', segs_maj=10, segs_min=5)
        mb.cyl((px - 0.96, py + sy, pz + 0.92), (px - 0.88, py + sy, pz + 0.92), 0.10, 0.10, PAL["STEEL_LIGHT"], segs=6)
    mb.build_object("Veh_Arctic_Hovercraft_Patrol", coll)

    # 4. Polar Scout Snowmobile (Twin curved front skis + track rear)
    p = slot_pos(3); mb = MeshBuilder(); px, py, pz = p
    for sy in (-0.42, 0.42):
        mb.box(px + 0.72, py + sy, pz + 0.05, 0.92, 0.16, 0.05, PAL["BLACK_TRACK"])
        mb.prism((px + 0.55, py + sy, pz + 0.08), (px + 0.35, py + sy*0.5, pz + 0.42), 0.05, 0.05, PAL["STEEL_LIGHT"])
    add_bogie_track_pod(mb, px - 0.48, py, pz, 1.15, 0.46, 0.34, n_wheels=3)
    mb.box(px + 0.18, py, pz + 0.52, 1.15, 0.62, 0.40, PAL["ORANGE"], ry=0.12)
    mb.box(px - 0.38, py, pz + 0.62, 0.75, 0.38, 0.24, PAL["BLACK_TRACK"])
    mb.box(px + 0.45, py, pz + 0.85, 0.12, 0.52, 0.35, PAL["GLASS_CYAN"], ry=-0.5)
    mb.build_object("Veh_Polar_Scout_Snowmobile", coll)

    # 5. Lab Bench Core Scanner Console (Open tubular frame desk + drawer + scanner gantry)
    p = slot_pos(4); mb = MeshBuilder(); px, py, pz = p
    for lx in (-0.82, 0.82):
        for ly in (-0.40, 0.40):
            mb.cyl((px + lx, py + ly, pz), (px + lx, py + ly, pz + 0.78), 0.04, 0.04, PAL["STEEL_DARK"], segs=6)
    mb.box(px, py, pz + 0.82, 1.85, 0.95, 0.09, PAL["STEEL_MID"])
    mb.box(px + 0.50, py, pz + 0.46, 0.52, 0.76, 0.62, PAL["STEEL_DARK"])
    mb.torus_ring(px - 0.35, py, pz + 1.14, 0.30, 0.05, PAL["STEEL_LIGHT"], axis='X', segs_maj=10, segs_min=5)
    mb.cyl((px - 0.75, py, pz + 1.14), (px + 0.05, py, pz + 1.14), 0.11, 0.11, PAL["ICE_BLUE"], segs=8)
    mb.box(px + 0.48, py - 0.15, pz + 1.14, 0.08, 0.68, 0.46, PAL["STEEL_DARK"], rz=0.2)
    mb.build_object("Lab_Bench_CoreScanner_Console", coll)
    emit_orb("Scanner_Laser", coll, (px - 0.35, py, pz + 1.14), 0.12, ec)

    # 6. Cryo-Thermal Generator Pod (Roll-cage + louvered vents + muffler + wheels)
    p = slot_pos(5); mb = MeshBuilder(); px, py, pz = p
    mb.box(px, py, pz + 0.16, 1.95, 1.15, 0.14, PAL["STEEL_DARK"])
    for wy_o in (-0.62, 0.62):
        mb.cyl((px - 0.55, py + wy_o - 0.08, pz + 0.22), (px - 0.55, py + wy_o + 0.08, pz + 0.22), 0.22, 0.22, PAL["BLACK_TRACK"], segs=8)
    mb.box(px - 0.25, py, pz + 0.68, 1.25, 0.90, 0.88, PAL["ORANGE"])
    for vz in (0.45, 0.65, 0.85):
        mb.box(px - 0.25, py, pz + vz, 0.95, 0.94, 0.06, PAL["STEEL_DARK"])
    for rx_o in (-0.90, 0.38):
        mb.cyl((px + rx_o, py - 0.52, pz + 0.22), (px + rx_o, py - 0.52, pz + 1.25), 0.04, 0.04, PAL["YELLOW"], segs=6)
        mb.cyl((px + rx_o, py + 0.52, pz + 0.22), (px + rx_o, py + 0.52, pz + 1.25), 0.04, 0.04, PAL["YELLOW"], segs=6)
    mb.cyl((px + 0.62, py, pz + 0.22), (px + 0.62, py, pz + 0.98), 0.24, 0.24, PAL["YELLOW"], segs=8)
    mb.cyl((px - 0.55, py + 0.28, pz + 1.12), (px - 0.55, py + 0.28, pz + 1.72), 0.08, 0.07, PAL["STEEL_DARK"], segs=7)
    mb.build_object("Equip_Cryo_Thermal_GeneratorPod", coll)

    # 7-9. Arctic Station Personnel
    mb = MeshBuilder(); add_arctic_crew(mb, slot_pos(6), PAL["ORANGE"], PAL["NAVY"], True, "core")
    mb.build_object("Char_Glaciologist_DrVoss", coll)

    mb = MeshBuilder(); add_arctic_crew(mb, slot_pos(7), PAL["YELLOW"], PAL["STEEL_DARK"], False, "wrench")
    mb.build_object("Char_Expedition_Mechanic_Kovacs", coll)

    mb = MeshBuilder(); add_arctic_crew(mb, slot_pos(8), PAL["WHITE"], PAL["STEEL_MID"], True, "rifle")
    mb.build_object("Char_Security_ColdWeather_Guard", coll)

    # 10. Frozen Plesiosaur Ribs & Spine inside Jagged Ice Shard Cluster (no cube!)
    p = slot_pos(9); mb = MeshBuilder(); px, py, pz = p
    mb.cyl((px, py, pz), (px, py, pz + 0.16), 1.05, 0.90, PAL["SNOW_PLINTH"], segs=8)
    for sx_i, sy_i, h_i, r_i in ((-0.35, -0.15, 1.25, 0.32), (0.32, 0.18, 1.38, 0.34), (0.0, 0.30, 1.05, 0.28), (-0.1, -0.32, 0.95, 0.26)):
        mb.cyl((px + sx_i, py + sy_i, pz + 0.14), (px + sx_i * 1.15, py + sy_i * 1.15, pz + h_i), r_i, 0.05, PAL["ICE_BLUE"], segs=5)
    mb.cyl((px - 0.55, py, pz + 0.72), (px + 0.55, py, pz + 0.72), 0.09, 0.05, PAL["BONE_FOSSIL"], segs=7)
    for rx in (-0.38, -0.15, 0.08, 0.30):
        mb.prism((px + rx, py, pz + 0.72), (px + rx, py - 0.42, pz + 1.06), 0.06, 0.05, PAL["BONE_FOSSIL"])
        mb.prism((px + rx, py, pz + 0.72), (px + rx, py + 0.42, pz + 1.06), 0.06, 0.05, PAL["BONE_FOSSIL"])
    mb.build_object("Discovery_Frozen_Plesiosaur_Ribs", coll)

    # 11. Crashed Saucer Hull Fragment in Snow
    p = slot_pos(10); mb = MeshBuilder(); px, py, pz = p
    mb.cyl((px, py, pz), (px, py, pz + 0.16), 1.1, 0.95, PAL["SNOW_PLINTH"], segs=8)
    mb.box(px, py, pz + 0.65, 1.35, 0.24, 1.25, PAL["ALIEN_TITAN"], ry=0.35, rz=0.2)
    mb.prism((px - 0.3, py, pz + 0.25), (px + 0.4, py + 0.12, pz + 1.15), 0.09, 0.09, PAL["STEEL_LIGHT"])
    mb.build_object("Discovery_Crashed_Saucer_HullFragment", coll)
    emit_orb("Saucer_Conduit", coll, (px + 0.18, py + 0.15, pz + 0.85), 0.16, ec)

    # 12. Bioluminescent Cryo-Monolith with Floating Halo Ring
    p = slot_pos(11); mb = MeshBuilder(); px, py, pz = p
    mb.cyl((px, py, pz), (px, py, pz + 0.14), 1.05, 0.90, PAL["SNOW_PLINTH"], segs=8)
    mb.cyl((px, py, pz + 0.14), (px, py, pz + 1.75), 0.36, 0.16, PAL["BASALT"], segs=6)
    mb.torus_ring(px, py, pz + 1.18, 0.56, 0.05, PAL["STEEL_LIGHT"], axis='Z', segs_maj=10, segs_min=5)
    mb.build_object("Discovery_Bioluminescent_CryoMonolith", coll)
    emit_orb("Monolith_Core", coll, (px, py, pz + 1.88), 0.20, ec)

    bpy.ops.wm.save_as_mainfile(filepath=BLEND_PATH)
    bpy.ops.export_scene.gltf(filepath=GLB_PATH, export_format="GLB", use_selection=False)
    print(f"Exported {BLEND_PATH} and {GLB_PATH}")


if __name__ == "__main__":
    main()
