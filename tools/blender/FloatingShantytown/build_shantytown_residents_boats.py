"""High-detail low-poly Floating Shantytown residents & handcrafted craft (Blender 5.3).

Outputs:
  FloatingShantytown_Residents_Craft.blend
  FloatingShantytown_Residents_Craft.glb

Layout:
  2 rows x 6 columns centered at (-8.5 + col * 3.4, 2.8 - row * 5.0, 0.0)
"""

import math
import os
import bpy
import bmesh
from mathutils import Matrix, Vector

OUT_DIR = r"f:\dev\lowpoly world\WorldBuilder\tools\blender\FloatingShantytown"
BLEND_PATH = os.path.join(OUT_DIR, "FloatingShantytown_Residents_Craft.blend")
GLB_PATH = os.path.join(OUT_DIR, "FloatingShantytown_Residents_Craft.glb")


def hex_lin(h: str):
    h = h.lstrip("#")
    srgb = [int(h[i:i+2], 16) / 255.0 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in srgb]
    return (lin[0], lin[1], lin[2], 1.0)


PAL = {
    "SKIN_LIGHT":   hex_lin("#E8BA97"),
    "SKIN_TAN":     hex_lin("#C88E63"),
    "SKIN_DEEP":    hex_lin("#7B4D32"),
    "HAIR_WHITE":   hex_lin("#E0DDD6"),
    "HAIR_BLACK":   hex_lin("#232024"),
    "HAIR_RED":     hex_lin("#A6432B"),
    "HAIR_BROWN":   hex_lin("#583926"),
    "YELLOW_COAT":  hex_lin("#E2A92A"),
    "NAVY":         hex_lin("#243E5C"),
    "TEAL":         hex_lin("#2E7880"),
    "RUST_RED":     hex_lin("#A23F35"),
    "APRON_CREAM":  hex_lin("#EDE4D0"),
    "DENIM":        hex_lin("#375A82"),
    "OLIVE":        hex_lin("#587042"),
    "LEATHER":      hex_lin("#5D3B24"),
    "BOOT_DARK":    hex_lin("#242428"),
    "BRASS":        hex_lin("#C99E3D"),
    "COPPER":       hex_lin("#B76742"),
    "SILVER":       hex_lin("#9AA6AD"),
    "IRON_DARK":    hex_lin("#2F353B"),
    "PLANK_LIGHT":  hex_lin("#B48C63"),
    "PLANK_DARK":   hex_lin("#604530"),
    "BAMBOO":       hex_lin("#B9A159"),
    "ROPE":         hex_lin("#CCB284"),
    "CANVAS_RED":   hex_lin("#BA3C36"),
    "CANVAS_BLUE":  hex_lin("#2F659B"),
    "CANVAS_CREAM": hex_lin("#EFE6D3"),
    "LEAF_GREEN":   hex_lin("#54964B"),
    "SOLAR_BLUE":   hex_lin("#1B3668"),
    "BARREL_BLUE":  hex_lin("#2268A6"),
    "BARREL_ORG":   hex_lin("#D96428"),
    "GLASS_DARK":   hex_lin("#29475B"),
    "GOLD_ACCENT":  hex_lin("#E2B94A"),
}
EMIT_WARM = hex_lin("#FFB85C")
EMIT_CYAN = hex_lin("#4DE6D8")


def get_vc_material(name="Shantytown_Res_Mat"):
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

    def oval(self, cx, cy, cz, rx, ry, rz, col, segs=8, rings=4):
        pts = []
        for ir in range(1, rings):
            phi = math.pi * ir / rings
            ring = []
            for iseg in range(segs):
                th = 2.0 * math.pi * iseg / segs
                px = cx + rx * math.sin(phi) * math.cos(th)
                py = cy + ry * math.sin(phi) * math.sin(th)
                pz = cz + rz * math.cos(phi)
                ring.append(self._add_v((px, py, pz)))
            pts.append(ring)
        top = self._add_v((cx, cy, cz + rz))
        bot = self._add_v((cx, cy, cz - rz))
        for iseg in range(segs):
            inxt = (iseg + 1) % segs
            self.add_face([top, pts[0][iseg], pts[0][inxt]], col)
            self.add_face([bot, pts[-1][inxt], pts[-1][iseg]], col)
        for ir in range(len(pts) - 1):
            for iseg in range(segs):
                inxt = (iseg + 1) % segs
                self.add_face([pts[ir][iseg], pts[ir+1][iseg], pts[ir+1][inxt], pts[ir][inxt]], col)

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

    def torus_ring(self, cx, cy, cz, R, r, col, axis='Z', segs_maj=10, segs_min=6):
        rot = Matrix.Identity(3)
        if axis == 'X':
            rot = Matrix.Rotation(math.pi * 0.5, 3, 'Y')
        elif axis == 'Y':
            rot = Matrix.Rotation(math.pi * 0.5, 3, 'X')
        c = Vector((cx, cy, cz))
        rings = []
        for i in range(segs_maj):
            u = 2.0 * math.pi * i / segs_maj
            ring = []
            for j in range(segs_min):
                v = 2.0 * math.pi * j / segs_min
                rr = R + r * math.cos(v)
                ring.append(c + rot @ Vector((rr * math.cos(u), rr * math.sin(u), r * math.sin(v))))
            rings.append(ring)
        for i in range(segs_maj):
            inxt = (i + 1) % segs_maj
            for j in range(segs_min):
                jnxt = (j + 1) % segs_min
                a = self._add_v(rings[i][j])
                b = self._add_v(rings[inxt][j])
                c2 = self._add_v(rings[inxt][jnxt])
                d = self._add_v(rings[i][jnxt])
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
# Stylized Low-Poly Resident Builder
# ---------------------------------------------------------------------------

def add_plank_vignette(mb: MeshBuilder, pos):
    cx, cy, cz = pos
    for i in range(-3, 4):
        mb.box(cx + i * 0.28, cy, cz + 0.05, 0.24, 1.85, 0.10,
               PAL["PLANK_LIGHT"] if i % 2 == 0 else PAL["PLANK_DARK"])
    mb.box(cx, cy - 0.72, cz + 0.01, 2.0, 0.14, 0.08, PAL["BAMBOO"])
    mb.box(cx, cy + 0.72, cz + 0.01, 2.0, 0.14, 0.08, PAL["BAMBOO"])


def add_character_base(mb: MeshBuilder, origin, skin, coat_col, pants_col, hair_col,
                       l_arm_pose=(-0.32, 0.18, -0.36), r_arm_pose=(0.32, 0.18, -0.36),
                       coat_skirt=False, vest_col=None):
    ox, oy, oz = origin[0], origin[1], origin[2] + 0.10
    # Boots + legs
    for s in (-0.13, 0.13):
        mb.box(ox + s, oy + 0.04, oz + 0.07, 0.14, 0.24, 0.14, PAL["BOOT_DARK"])
        mb.cyl((ox + s, oy, oz + 0.14), (ox + s, oy, oz + 0.72), 0.085, 0.095, pants_col, segs=7)
    # Hips + tapered torso
    mb.cyl((ox, oy, oz + 0.68), (ox, oy, oz + 0.84), 0.22, 0.21, coat_col if coat_skirt else pants_col, segs=8)
    mb.cyl((ox, oy, oz + 0.82), (ox, oy, oz + 1.36), 0.19, 0.24, coat_col, segs=8)
    mb.cyl((ox, oy, oz + 0.84), (ox, oy, oz + 0.90), 0.21, 0.21, PAL["LEATHER"], segs=8)
    if vest_col:
        mb.box(ox, oy + 0.04, oz + 1.09, 0.34, 0.24, 0.44, vest_col)
    # Neck + Head + nose + eyes
    mb.cyl((ox, oy, oz + 1.34), (ox, oy, oz + 1.44), 0.075, 0.07, skin, segs=6)
    mb.oval(ox, oy, oz + 1.60, 0.18, 0.19, 0.21, skin, segs=8, rings=4)
    mb.box(ox, oy + 0.19, oz + 1.59, 0.05, 0.06, 0.06, skin)
    for ex in (-0.065, 0.065):
        mb.box(ox + ex, oy + 0.175, oz + 1.63, 0.035, 0.03, 0.035, PAL["IRON_DARK"])
    # Hair cap
    mb.oval(ox, oy - 0.02, oz + 1.66, 0.19, 0.20, 0.17, hair_col, segs=8, rings=3)
    # Articulated arms & hands
    for side_x, pose in ((-0.25, l_arm_pose), (0.25, r_arm_pose)):
        sh = Vector((ox + side_x, oy, oz + 1.30))
        el = sh + Vector((pose[0] * 0.55, pose[1] * 0.55, pose[2] * 0.55))
        wr = sh + Vector(pose)
        mb.cyl(sh, el, 0.068, 0.058, coat_col, segs=6)
        mb.cyl(el, wr, 0.056, 0.048, coat_col, segs=6)
        mb.oval(wr.x, wr.y, wr.z, 0.055, 0.055, 0.055, skin, segs=6, rings=2)
    return oz


def slot_pos(idx):
    row = idx // 6
    col = idx % 6
    return (-8.5 + col * 3.4, 2.8 - row * 5.0, 0.0)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    coll = bpy.data.collections.new("Shantytown_Residents_And_Craft")
    scene.collection.children.link(coll)

    emit_w = get_emit_material("Emit_WarmLantern", EMIT_WARM, 3.2)
    emit_c = get_emit_material("Emit_CyanNeon", EMIT_CYAN, 3.2)

    # 1. Captain Barnacle (Elder Mayor)
    p = slot_pos(0)
    mb = MeshBuilder()
    add_plank_vignette(mb, p)
    oz = add_character_base(mb, p, PAL["SKIN_TAN"], PAL["YELLOW_COAT"], PAL["NAVY"], PAL["HAIR_WHITE"],
                            l_arm_pose=(-0.10, 0.25, -0.32), r_arm_pose=(0.06, 0.24, -0.10), coat_skirt=True)
    # White beard + Sou'wester yellow hat + spyglass + bollard prop
    mb.cyl((p[0], p[1] + 0.14, oz + 1.54), (p[0], p[1] + 0.18, oz + 1.32), 0.11, 0.04, PAL["HAIR_WHITE"], segs=6)
    mb.cyl((p[0], p[1] - 0.02, oz + 1.75), (p[0], p[1] - 0.02, oz + 1.88), 0.28, 0.18, PAL["YELLOW_COAT"], segs=9)
    mb.cyl((p[0] + 0.30, p[1] + 0.24, oz + 1.22), (p[0] + 0.30, p[1] + 0.62, oz + 1.34), 0.035, 0.055, PAL["BRASS"], segs=7)
    mb.cyl((p[0] - 0.52, p[1] + 0.15, oz), (p[0] - 0.52, p[1] + 0.15, oz + 0.52), 0.10, 0.10, PAL["IRON_DARK"], segs=7)
    mb.build_object("Resident_CaptBarnacle_Elder", coll)

    # 2. Mina (Floating Noodle Chef)
    p = slot_pos(1)
    mb = MeshBuilder()
    add_plank_vignette(mb, p)
    oz = add_character_base(mb, p, PAL["SKIN_LIGHT"], PAL["RUST_RED"], PAL["IRON_DARK"], PAL["HAIR_BLACK"],
                            l_arm_pose=(-0.05, 0.32, -0.25), r_arm_pose=(0.08, 0.28, 0.05), vest_col=PAL["APRON_CREAM"])
    mb.oval(p[0], p[1] - 0.12, oz + 1.80, 0.10, 0.10, 0.10, PAL["HAIR_BLACK"], segs=7, rings=3)
    mb.cyl((p[0] + 0.25, p[1] + 0.28, oz + 1.22), (p[0] + 0.35, p[1] + 0.45, oz + 1.56), 0.018, 0.018, PAL["SILVER"], segs=5)
    # Noodle cart brazier beside chef
    mb.box(p[0] - 0.55, p[1] + 0.10, oz + 0.42, 0.55, 0.55, 0.84, PAL["PLANK_DARK"])
    mb.cyl((p[0] - 0.55, p[1] + 0.10, oz + 0.84), (p[0] - 0.55, p[1] + 0.10, oz + 1.02), 0.24, 0.16, PAL["COPPER"], segs=8)
    mb.build_object("Resident_Mina_NoodleChef", coll)

    # 3. Sparky (Salvage Tinker)
    p = slot_pos(2)
    mb = MeshBuilder()
    add_plank_vignette(mb, p)
    oz = add_character_base(mb, p, PAL["SKIN_TAN"], PAL["TEAL"], PAL["DENIM"], PAL["HAIR_BROWN"],
                            l_arm_pose=(-0.10, 0.22, -0.35), r_arm_pose=(0.06, 0.30, -0.05), vest_col=PAL["LEATHER"])
    # Copper tank backpack + goggles + pipe wrench
    mb.cyl((p[0] - 0.10, p[1] - 0.22, oz + 0.86), (p[0] - 0.10, p[1] - 0.22, oz + 1.38), 0.09, 0.09, PAL["COPPER"], segs=7)
    mb.cyl((p[0] + 0.10, p[1] - 0.22, oz + 0.86), (p[0] + 0.10, p[1] - 0.22, oz + 1.38), 0.09, 0.09, PAL["SILVER"], segs=7)
    mb.box(p[0], p[1] + 0.18, oz + 1.66, 0.24, 0.08, 0.09, PAL["BRASS"])
    mb.prism((p[0] + 0.30, p[1] + 0.28, oz + 1.15), (p[0] + 0.30, p[1] + 0.35, oz + 1.68), 0.04, 0.04, PAL["SILVER"])
    mb.build_object("Resident_Sparky_SalvageTinker", coll)

    # 4. Coral (Kelp Botanist)
    p = slot_pos(3)
    mb = MeshBuilder()
    add_plank_vignette(mb, p)
    oz = add_character_base(mb, p, PAL["SKIN_DEEP"], PAL["OLIVE"], PAL["DENIM"], PAL["HAIR_BLACK"],
                            l_arm_pose=(-0.12, 0.24, -0.38), r_arm_pose=(0.08, 0.26, -0.22), vest_col=PAL["BAMBOO"])
    # Wide straw sun-hat + copper watering can + kelp pot
    mb.cyl((p[0], p[1], oz + 1.76), (p[0], p[1], oz + 1.88), 0.34, 0.16, PAL["BAMBOO"], segs=10)
    mb.cyl((p[0] + 0.34, p[1] + 0.26, oz + 0.86), (p[0] + 0.34, p[1] + 0.26, oz + 1.08), 0.11, 0.11, PAL["COPPER"], segs=7)
    mb.box(p[0] - 0.56, p[1], oz + 0.18, 0.42, 0.42, 0.36, PAL["TEAK"] if "TEAK" in PAL else PAL["PLANK_DARK"])
    mb.cyl((p[0] - 0.56, p[1], oz + 0.36), (p[0] - 0.56, p[1], oz + 0.84), 0.03, 0.16, PAL["LEAF_GREEN"], segs=6)
    mb.build_object("Resident_Coral_KelpBotanist", coll)

    # 5. Squeezebox Busker
    p = slot_pos(4)
    mb = MeshBuilder()
    add_plank_vignette(mb, p)
    oz = add_character_base(mb, p, PAL["SKIN_LIGHT"], PAL["APRON_CREAM"], PAL["NAVY"], PAL["HAIR_RED"],
                            l_arm_pose=(0.08, 0.30, -0.20), r_arm_pose=(-0.08, 0.30, -0.20), vest_col=PAL["RUST_RED"])
    # Bowler hat + pleated red/gold accordion + lantern post
    mb.cyl((p[0], p[1], oz + 1.74), (p[0], p[1], oz + 1.92), 0.23, 0.14, PAL["IRON_DARK"], segs=9)
    mb.box(p[0], p[1] + 0.28, oz + 1.08, 0.38, 0.18, 0.28, PAL["RUST_RED"])
    mb.box(p[0], p[1] + 0.28, oz + 1.08, 0.22, 0.19, 0.25, PAL["GOLD_ACCENT"])
    mb.cyl((p[0] + 0.56, p[1], oz), (p[0] + 0.56, p[1], oz + 1.55), 0.04, 0.03, PAL["IRON_DARK"], segs=6)
    mb.build_object("Resident_Squeezebox_Busker", coll)
    emit_orb("Busker_Lantern", coll, (p[0] + 0.56, p[1], oz + 1.62), 0.10, emit_w)

    # 6. DeepDive Hermit
    p = slot_pos(5)
    mb = MeshBuilder()
    add_plank_vignette(mb, p)
    oz = add_character_base(mb, p, PAL["SKIN_TAN"], PAL["TEAL"], PAL["IRON_DARK"], PAL["HAIR_BROWN"],
                            l_arm_pose=(-0.12, 0.20, -0.34), r_arm_pose=(0.12, 0.22, -0.15))
    # Brass Mark-V dive helmet + front viewport + harpoon trident + treasure chest
    mb.oval(p[0], p[1], oz + 1.62, 0.24, 0.24, 0.25, PAL["BRASS"], segs=10, rings=4)
    mb.cyl((p[0], p[1] + 0.19, oz + 1.62), (p[0], p[1] + 0.26, oz + 1.62), 0.09, 0.09, PAL["GLASS_DARK"], segs=8)
    mb.cyl((p[0] + 0.38, p[1] + 0.20, oz), (p[0] + 0.38, p[1] + 0.20, oz + 2.05), 0.028, 0.025, PAL["SILVER"], segs=6)
    mb.box(p[0] - 0.56, p[1], oz + 0.20, 0.52, 0.36, 0.36, PAL["LEATHER"])
    mb.box(p[0] - 0.56, p[1], oz + 0.34, 0.54, 0.38, 0.07, PAL["BRASS"])
    mb.build_object("Resident_DeepDive_Hermit", coll)

    # 7. Craft: Pedal PaddleBoat Market
    p = slot_pos(6)
    mb = MeshBuilder()
    px, py, pz = p
    for sy in (-0.68, 0.68):
        mb.cyl((px - 1.35, py + sy, pz + 0.24), (px + 1.35, py + sy, pz + 0.24), 0.20, 0.22, PAL["CANVAS_RED"], segs=8)
        mb.cyl((px + 1.35, py + sy, pz + 0.24), (px + 1.65, py + sy, pz + 0.34), 0.22, 0.04, PAL["CANVAS_RED"], segs=8)
    mb.box(px, py, pz + 0.42, 2.3, 1.55, 0.10, PAL["PLANK_LIGHT"])
    # Stern paddlewheel
    for k in range(6):
        a = k * math.pi / 3.0
        mb.box(px - 1.15 + math.cos(a) * 0.22, py, pz + 0.34 + math.sin(a) * 0.22, 0.12, 0.72, 0.05, PAL["BAMBOO"], ry=-a)
    # Canopy roof + poles
    for cx_o in (-0.85, 0.85):
        for cy_o in (-0.65, 0.65):
            mb.cyl((px + cx_o, py + cy_o, pz + 0.46), (px + cx_o, py + cy_o, pz + 1.65), 0.035, 0.03, PAL["BAMBOO"], segs=5)
    mb.box(px, py, pz + 1.68, 2.1, 1.55, 0.08, PAL["CANVAS_CREAM"])
    mb.box(px + 0.35, py, pz + 0.65, 0.55, 0.85, 0.35, PAL["BAMBOO"])
    mb.build_object("Craft_PedalPaddleBoat_Market", coll)

    # 8. Craft: Outrigger Fishing Canoe
    p = slot_pos(7)
    mb = MeshBuilder()
    px, py, pz = p
    stations = [(-1.6, 0.04, 0.24), (-0.8, 0.24, 0.05), (0.0, 0.30, 0.0), (0.8, 0.22, 0.06), (1.6, 0.04, 0.28)]
    rows = []
    for sx, bw, rake in stations:
        rows.append([
            (px + sx, py - bw, pz + 0.38 + rake),
            (px + sx, py - bw * 0.6, pz + 0.14 + rake),
            (px + sx, py, pz + 0.06 + rake),
            (px + sx, py + bw * 0.6, pz + 0.14 + rake),
            (px + sx, py + bw, pz + 0.38 + rake),
        ])
    mb.surface(rows, PAL["PLANK_DARK"])
    # Outrigger ama float + cross spars
    mb.cyl((px - 1.15, py + 1.15, pz + 0.16), (px + 1.15, py + 1.15, pz + 0.16), 0.11, 0.11, PAL["BAMBOO"], segs=7)
    for sx in (-0.65, 0.65):
        mb.prism((px + sx, py - 0.15, pz + 0.36), (px + sx, py + 1.15, pz + 0.20), 0.06, 0.06, PAL["BAMBOO"])
    mb.box(px - 0.2, py, pz + 0.36, 0.45, 0.36, 0.28, PAL["ROPE"])
    mb.build_object("Craft_Outrigger_FishingCanoe", coll)

    # 9. Craft: Steam Junk Tug Skiff
    p = slot_pos(8)
    mb = MeshBuilder()
    px, py, pz = p
    rows = []
    for sx, bw, rake in [(-1.3, 0.62, 0.08), (-0.5, 0.85, 0.0), (0.5, 0.82, 0.0), (1.35, 0.10, 0.25)]:
        rows.append([
            (px + sx, py - bw, pz + 0.48 + rake),
            (px + sx, py - bw * 0.75, pz + 0.15 + rake),
            (px + sx, py, pz + 0.05 + rake),
            (px + sx, py + bw * 0.75, pz + 0.15 + rake),
            (px + sx, py + bw, pz + 0.48 + rake),
        ])
    mb.surface(rows, PAL["IRON_DARK"])
    mb.box(px, py, pz + 0.44, 1.9, 1.25, 0.08, PAL["PLANK_LIGHT"])
    # Brass steam boiler + smokestack + ship's wheel
    mb.cyl((px - 0.25, py, pz + 0.48), (px - 0.25, py, pz + 1.18), 0.32, 0.32, PAL["COPPER"], segs=9)
    mb.cyl((px - 0.25, py, pz + 1.18), (px - 0.25, py, pz + 1.95), 0.11, 0.10, PAL["IRON_DARK"], segs=8)
    mb.torus_ring(px + 0.48, py, pz + 0.92, 0.22, 0.035, PAL["BRASS"], axis='X', segs_maj=8, segs_min=5)
    mb.build_object("Craft_SteamJunk_TugSkiff", coll)

    # 10. Craft: Solar Catamaran Courier
    p = slot_pos(9)
    mb = MeshBuilder()
    px, py, pz = p
    for sy in (-0.65, 0.65):
        mb.cyl((px - 1.35, py + sy, pz + 0.20), (px + 1.15, py + sy, pz + 0.20), 0.18, 0.20, PAL["CANVAS_BLUE"], segs=7)
        mb.cyl((px + 1.15, py + sy, pz + 0.20), (px + 1.55, py + sy, pz + 0.32), 0.20, 0.03, PAL["CANVAS_BLUE"], segs=7)
    mb.box(px - 0.1, py, pz + 0.38, 2.2, 1.45, 0.08, PAL["SILVER"])
    # Curved arch + tilted solar canopy
    for sy in (-0.65, 0.65):
        mb.cyl((px - 0.85, py + sy, pz + 0.42), (px - 0.55, py + sy, pz + 1.42), 0.04, 0.04, PAL["SILVER"], segs=6)
        mb.cyl((px + 0.55, py + sy, pz + 0.42), (px + 0.45, py + sy, pz + 1.42), 0.04, 0.04, PAL["SILVER"], segs=6)
    mb.box(px - 0.05, py, pz + 1.46, 1.65, 1.42, 0.07, PAL["SOLAR_BLUE"], ry=-0.12)
    mb.box(px - 0.55, py, pz + 0.65, 0.65, 0.72, 0.45, PAL["BARREL_ORG"])
    mb.build_object("Craft_SolarCatamaran_Courier", coll)

    # 11. Prop: Floating Crane Barge Mini
    p = slot_pos(10)
    mb = MeshBuilder()
    px, py, pz = p
    for sx, sy in ((-0.95, -0.75), (-0.95, 0.75), (0.95, -0.75), (0.95, 0.75)):
        mb.cyl((px + sx - 0.3, py + sy, pz + 0.22), (px + sx + 0.3, py + sy, pz + 0.22), 0.22, 0.22, PAL["BARREL_ORG"], segs=8)
    mb.box(px, py, pz + 0.44, 2.4, 1.8, 0.12, PAL["PLANK_DARK"])
    # Winch house + lattice crane boom
    mb.box(px - 0.55, py, pz + 0.82, 0.85, 0.90, 0.68, PAL["RUST_RED"])
    mb.prism((px - 0.3, py - 0.22, pz + 0.85), (px + 1.1, py, pz + 2.25), 0.07, 0.07, PAL["GOLD_ACCENT"])
    mb.prism((px - 0.3, py + 0.22, pz + 0.85), (px + 1.1, py, pz + 2.25), 0.07, 0.07, PAL["GOLD_ACCENT"])
    mb.cyl((px - 0.35, py, pz + 1.2), (px + 1.1, py, pz + 2.25), 0.02, 0.02, PAL["IRON_DARK"], segs=4)
    mb.cyl((px + 1.1, py, pz + 2.25), (px + 1.1, py, pz + 1.15), 0.02, 0.02, PAL["IRON_DARK"], segs=4)
    mb.box(px + 1.1, py, pz + 0.95, 0.46, 0.42, 0.38, PAL["PLANK_LIGHT"])
    mb.build_object("Prop_FloatingCraneBarge_Mini", coll)

    # 12. Prop: Solar Water Still & Channel Buoy
    p = slot_pos(11)
    mb = MeshBuilder()
    px, py, pz = p
    for s in (-0.65, 0.65):
        mb.cyl((px - 0.9, py + s, pz + 0.22), (px + 0.9, py + s, pz + 0.22), 0.18, 0.18, PAL["BARREL_BLUE"], segs=8)
    mb.box(px, py, pz + 0.42, 1.9, 1.6, 0.10, PAL["PLANK_LIGHT"])
    # Pyramid glass desalination still + blue collection tank
    b_pts = [(px - 0.55, py - 0.55, pz + 0.48), (px + 0.45, py - 0.55, pz + 0.48),
             (px + 0.45, py + 0.55, pz + 0.48), (px - 0.55, py + 0.55, pz + 0.48)]
    apex = (px - 0.05, py, pz + 1.28)
    for bp in b_pts:
        mb.prism(bp, apex, 0.05, 0.05, PAL["BAMBOO"])
    mb.cyl((px + 0.68, py + 0.42, pz + 0.48), (px + 0.68, py + 0.42, pz + 1.15), 0.22, 0.22, PAL["BARREL_BLUE"], segs=8)
    # Channel buoy next to still
    mb.cyl((px + 0.72, py - 0.55, pz + 0.10), (px + 0.72, py - 0.55, pz + 0.65), 0.32, 0.26, PAL["CANVAS_RED"], segs=8)
    mb.cyl((px + 0.72, py - 0.55, pz + 0.65), (px + 0.72, py - 0.55, pz + 1.65), 0.12, 0.06, PAL["SILVER"], segs=6)
    mb.build_object("Prop_SolarWaterStill_And_BuoyDock", coll)
    emit_orb("Buoy_Beacon", coll, (px + 0.72, py - 0.55, pz + 1.72), 0.12, emit_c)

    bpy.ops.wm.save_as_mainfile(filepath=BLEND_PATH)
    bpy.ops.export_scene.gltf(filepath=GLB_PATH, export_format="GLB", use_selection=False)
    print(f"Exported {BLEND_PATH} and {GLB_PATH}")


if __name__ == "__main__":
    main()
