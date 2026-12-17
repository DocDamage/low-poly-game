"""High-detail low-poly Desert Ghost Town characters & haunted props (Blender 5.3).

Outputs:
  DesertGhostTown_Encounters_Cast.blend
  DesertGhostTown_Encounters_Cast.glb

Layout:
  2 rows x 6 columns at (-8.25 + col * 3.3, 2.5 - row * 4.8, 0.0)
"""

import math
import os
import bpy
import bmesh
from mathutils import Matrix, Vector

OUT_DIR = r"f:\dev\lowpoly world\WorldBuilder\tools\blender\DesertGhostTown"
BLEND_PATH = os.path.join(OUT_DIR, "DesertGhostTown_Encounters_Cast.blend")
GLB_PATH = os.path.join(OUT_DIR, "DesertGhostTown_Encounters_Cast.glb")


def hex_lin(h: str):
    h = h.lstrip("#")
    srgb = [int(h[i:i+2], 16) / 255.0 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in srgb]
    return (lin[0], lin[1], lin[2], 1.0)


PAL = {
    "SAND_PLINTH":  hex_lin("#D8B079"),
    "WOOD_PLANK":   hex_lin("#8A6D51"),
    "WOOD_DARK":    hex_lin("#4F3827"),
    "GHOST_CYAN":   hex_lin("#7EDAD2"),
    "GHOST_TEAL":   hex_lin("#378284"),
    "BONE":         hex_lin("#E4DEC8"),
    "SKIN_TAN":     hex_lin("#C88E63"),
    "HAIR_WHITE":   hex_lin("#DEDAD0"),
    "HAIR_BROWN":   hex_lin("#553827"),
    "COAT_DUSTER":  hex_lin("#705743"),
    "RED_PONCHO":   hex_lin("#9F352E"),
    "NAVY_UNIFORM": hex_lin("#25374E"),
    "SALOON_GOLD":  hex_lin("#D49B39"),
    "GOWN_PLUM":    hex_lin("#5E396E"),
    "HAT_BLACK":    hex_lin("#202025"),
    "IRON_DARK":    hex_lin("#262B30"),
    "STEEL_GREY":   hex_lin("#6A747D"),
    "BRASS":        hex_lin("#C99E3D"),
    "GOLD_ORE":     hex_lin("#F2C23A"),
    "IVORY":        hex_lin("#EDE6D6"),
    "TNT_RED":      hex_lin("#C8342A"),
    "CRATE_PINE":   hex_lin("#BA9566"),
}
EMIT_WARM  = hex_lin("#FFB350")
EMIT_GHOST = hex_lin("#4DE8D4")
EMIT_PURP  = hex_lin("#A758FF")


def get_vc_material(name="GhostTown_Cast_Mat"):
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
            a = 2.0 * math.pi * i / segs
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

    def spoked_wheel(self, cx, cy, cz, radius, tire_r, col_rim, col_hub, axis='Y', n_spokes=8):
        rot = Matrix.Rotation(math.pi*0.5, 3, 'X') if axis == 'Y' else Matrix.Rotation(math.pi*0.5, 3, 'Y')
        c = Vector((cx, cy, cz))
        rings = []
        smaj, smin = 10, 5
        for i in range(smaj):
            u = 2.0*math.pi*i/smaj
            ring = []
            for j in range(smin):
                v = 2.0*math.pi*j/smin
                rr = radius + tire_r*math.cos(v)
                ring.append(c + rot @ Vector((rr*math.cos(u), rr*math.sin(u), tire_r*math.sin(v))))
            rings.append(ring)
        for i in range(smaj):
            inxt = (i+1)%smaj
            for j in range(smin):
                jnxt = (j+1)%smin
                a = self._add_v(rings[i][j]); b = self._add_v(rings[inxt][j])
                c2 = self._add_v(rings[inxt][jnxt]); d = self._add_v(rings[i][jnxt])
                self.add_face([a, b, c2, d], col_rim)
        ax_vec = rot @ Vector((0,0,1))
        self.cyl(c - ax_vec*tire_r*1.3, c + ax_vec*tire_r*1.3, tire_r*2.2, tire_r*2.2, col_hub, segs=7)
        for k in range(n_spokes):
            a = 2.0*math.pi*k/n_spokes
            tip = c + rot @ Vector((math.cos(a)*radius*0.92, math.sin(a)*radius*0.92, 0))
            self.cyl(c, tip, tire_r*0.42, tire_r*0.36, col_hub, segs=5)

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
    return (-8.25 + col * 3.3, 2.5 - row * 4.8, 0.0)


def add_sand_plinth(mb: MeshBuilder, pos):
    mb.cyl((pos[0], pos[1], pos[2]), (pos[0], pos[1], pos[2] + 0.10), 1.05, 0.95, PAL["SAND_PLINTH"], segs=8)


def add_western_char(mb: MeshBuilder, pos, head_col, coat_col, pants_col, hat_col=None,
                     ghost_tail=False, arm_l=(-0.10, 0.24, -0.32), arm_r=(0.10, 0.26, -0.15)):
    ox, oy, oz = pos[0], pos[1], pos[2] + 0.10
    if ghost_tail:
        mb.cyl((ox, oy, oz + 0.08), (ox, oy, oz + 0.85), 0.34, 0.22, coat_col, segs=8)
    else:
        for s in (-0.13, 0.13):
            mb.box(ox + s, oy + 0.04, oz + 0.07, 0.14, 0.24, 0.14, PAL["WOOD_DARK"])
            mb.cyl((ox + s, oy, oz + 0.14), (ox + s, oy, oz + 0.72), 0.085, 0.095, pants_col, segs=7)
        mb.cyl((ox, oy, oz + 0.68), (ox, oy, oz + 0.84), 0.22, 0.21, coat_col, segs=8)
    mb.cyl((ox, oy, oz + 0.82), (ox, oy, oz + 1.36), 0.19, 0.24, coat_col, segs=8)
    mb.cyl((ox, oy, oz + 1.34), (ox, oy, oz + 1.44), 0.075, 0.07, head_col, segs=6)
    mb.oval(ox, oy, oz + 1.60, 0.18, 0.19, 0.21, head_col, segs=8, rings=4)
    for ex in (-0.065, 0.065):
        mb.box(ox + ex, oy + 0.175, oz + 1.63, 0.04, 0.03, 0.04, PAL["IRON_DARK"])
    for sx, pose in ((-0.25, arm_l), (0.25, arm_r)):
        sh = Vector((ox + sx, oy, oz + 1.30))
        el = sh + Vector(pose) * 0.55
        wr = sh + Vector(pose)
        mb.cyl(sh, el, 0.068, 0.056, coat_col, segs=6)
        mb.cyl(el, wr, 0.056, 0.046, coat_col, segs=6)
        mb.oval(wr.x, wr.y, wr.z, 0.055, 0.055, 0.055, head_col, segs=6, rings=2)
    if hat_col:
        mb.cyl((ox, oy, oz + 1.74), (ox, oy, oz + 1.78), 0.34, 0.34, hat_col, segs=10)
        mb.cyl((ox, oy, oz + 1.78), (ox, oy, oz + 1.96), 0.18, 0.15, hat_col, segs=9)
    return oz


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    coll = bpy.data.collections.new("GhostTown_Cast_And_Encounters")
    scene.collection.children.link(coll)

    ew = get_emit_material("Emit_Warm", EMIT_WARM, 3.2)
    eg = get_emit_material("Emit_Ghost", EMIT_GHOST, 3.2)
    ep = get_emit_material("Emit_Purple", EMIT_PURP, 3.2)

    # 1. Spectral Sheriff Wraith
    p = slot_pos(0); mb = MeshBuilder(); add_sand_plinth(mb, p)
    oz = add_western_char(mb, p, PAL["GHOST_CYAN"], PAL["GHOST_TEAL"], PAL["GHOST_TEAL"], PAL["HAT_BLACK"], ghost_tail=True)
    mb.box(p[0] - 0.10, p[1] + 0.22, oz + 1.22, 0.10, 0.04, 0.10, PAL["BRASS"])
    mb.prism((p[0] + 0.35, p[1] + 0.26, oz + 1.15), (p[0] + 0.35, p[1] + 0.52, oz + 1.20), 0.05, 0.07, PAL["STEEL_GREY"])
    mb.build_object("Char_Spectral_Sheriff_Wraith", coll)
    emit_orb("Sheriff_WraithGlow", coll, (p[0], p[1] + 0.18, oz + 1.63), 0.08, eg)

    # 2. Prospector Ghost Clem
    p = slot_pos(1); mb = MeshBuilder(); add_sand_plinth(mb, p)
    oz = add_western_char(mb, p, PAL["GHOST_CYAN"], PAL["COAT_DUSTER"], PAL["NAVY_UNIFORM"], PAL["WOOD_PLANK"],
                          arm_l=(-0.10, 0.20, -0.35), arm_r=(0.12, 0.25, 0.15))
    mb.cyl((p[0], p[1] + 0.14, oz + 1.54), (p[0], p[1] + 0.18, oz + 1.30), 0.12, 0.05, PAL["HAIR_WHITE"], segs=6)
    mb.prism((p[0] + 0.36, p[1] + 0.25, oz + 0.90), (p[0] + 0.36, p[1] + 0.25, oz + 1.85), 0.05, 0.05, PAL["WOOD_DARK"])
    mb.prism((p[0] + 0.36, p[1] + 0.02, oz + 1.82), (p[0] + 0.36, p[1] + 0.52, oz + 1.76), 0.06, 0.09, PAL["STEEL_GREY"])
    mb.build_object("Char_Prospector_Ghost_Clem", coll)
    emit_orb("Miner_Headlamp", coll, (p[0], p[1] + 0.20, oz + 1.85), 0.09, ew)

    # 3. Outlaw Skeleton Bandit
    p = slot_pos(2); mb = MeshBuilder(); add_sand_plinth(mb, p)
    oz = add_western_char(mb, p, PAL["BONE"], PAL["RED_PONCHO"], PAL["IRON_DARK"], PAL["HAT_BLACK"])
    mb.box(p[0], p[1] + 0.15, oz + 1.52, 0.26, 0.14, 0.10, PAL["RED_PONCHO"])
    mb.prism((p[0] - 0.16, p[1] + 0.20, oz + 1.32), (p[0] + 0.16, p[1] - 0.20, oz + 0.90), 0.08, 0.04, PAL["BRASS"])
    mb.build_object("Char_Outlaw_Skeleton_Bandit", coll)

    # 4. Living Saloon Barkeep
    p = slot_pos(3); mb = MeshBuilder(); add_sand_plinth(mb, p)
    oz = add_western_char(mb, p, PAL["SKIN_TAN"], PAL["IVORY"], PAL["IRON_DARK"])
    mb.box(p[0], p[1] + 0.05, oz + 1.08, 0.34, 0.26, 0.44, PAL["SALOON_GOLD"])
    mb.cyl((p[0] - 0.55, p[1] + 0.10, oz), (p[0] - 0.55, p[1] + 0.10, oz + 0.78), 0.26, 0.26, PAL["WOOD_DARK"], segs=9)
    mb.build_object("Char_Saloon_Barkeep_Living", coll)

    # 5. Railroad Conductor Spirit
    p = slot_pos(4); mb = MeshBuilder(); add_sand_plinth(mb, p)
    oz = add_western_char(mb, p, PAL["GHOST_CYAN"], PAL["NAVY_UNIFORM"], PAL["NAVY_UNIFORM"], ghost_tail=True)
    mb.cyl((p[0], p[1], oz + 1.74), (p[0], p[1], oz + 1.92), 0.19, 0.21, PAL["NAVY_UNIFORM"], segs=9)
    mb.box(p[0], p[1] + 0.16, oz + 1.74, 0.22, 0.14, 0.04, PAL["HAT_BLACK"])
    mb.build_object("Char_Railroad_Conductor_Spirit", coll)
    emit_orb("Conductor_Lantern", coll, (p[0] + 0.36, p[1] + 0.26, oz + 1.08), 0.11, ew)

    # 6. Banshee Saloon Singer
    p = slot_pos(5); mb = MeshBuilder(); add_sand_plinth(mb, p)
    oz = add_western_char(mb, p, PAL["GHOST_CYAN"], PAL["GOWN_PLUM"], PAL["GOWN_PLUM"], ghost_tail=True,
                          arm_l=(-0.22, 0.18, -0.10), arm_r=(0.22, 0.18, 0.12))
    mb.cyl((p[0], p[1], oz + 0.12), (p[0], p[1], oz + 0.85), 0.44, 0.20, PAL["GOWN_PLUM"], segs=10)
    mb.cyl((p[0] + 0.08, p[1], oz + 1.78), (p[0] + 0.18, p[1] - 0.1, oz + 2.02), 0.04, 0.01, PAL["RED_PONCHO"], segs=5)
    mb.build_object("Char_Banshee_SaloonSinger", coll)
    emit_orb("Banshee_Aura", coll, (p[0], p[1], oz + 0.25), 0.14, eg)

    # 7. Prop: Haunted Player Piano
    p = slot_pos(6); mb = MeshBuilder(); add_sand_plinth(mb, p); px, py, pz = p[0], p[1], p[2] + 0.10
    mb.box(px, py - 0.12, pz + 0.65, 1.35, 0.46, 1.30, PAL["WOOD_DARK"])
    mb.box(px, py + 0.22, pz + 0.72, 1.30, 0.32, 0.14, PAL["WOOD_PLANK"])
    mb.box(px, py + 0.24, pz + 0.81, 1.18, 0.22, 0.05, PAL["IVORY"])
    for ki in range(-4, 5):
        mb.box(px + ki * 0.12, py + 0.20, pz + 0.85, 0.04, 0.12, 0.04, PAL["IRON_DARK"])
    mb.cyl((px, py + 0.62, pz), (px, py + 0.62, pz + 0.50), 0.06, 0.06, PAL["WOOD_DARK"], segs=6)
    mb.cyl((px, py + 0.62, pz + 0.50), (px, py + 0.62, pz + 0.56), 0.22, 0.22, PAL["RED_PONCHO"], segs=8)
    mb.build_object("Prop_Haunted_PlayerPiano", coll)
    emit_orb("Piano_Candle", coll, (px - 0.52, py + 0.15, pz + 1.38), 0.08, eg)

    # 8. Prop: Gold Ore Mine Cart on Track
    p = slot_pos(7); mb = MeshBuilder(); add_sand_plinth(mb, p); px, py, pz = p[0], p[1], p[2] + 0.10
    for ti in (-0.55, 0.0, 0.55):
        mb.box(px + ti, py, pz + 0.04, 0.16, 1.25, 0.07, PAL["WOOD_DARK"])
    for ry in (-0.42, 0.42):
        mb.box(px, py + ry, pz + 0.10, 1.45, 0.06, 0.07, PAL["STEEL_GREY"])
    for sx in (-0.42, 0.42):
        for sy in (-0.42, 0.42):
            mb.spoked_wheel(px + sx, py + sy, pz + 0.26, 0.16, 0.035, PAL["IRON_DARK"], PAL["STEEL_GREY"], axis='Y', n_spokes=6)
    mb.cyl((px - 0.62, py, pz + 0.65), (px + 0.62, py, pz + 0.65), 0.46, 0.46, PAL["IRON_DARK"], segs=4)
    mb.box(px, py, pz + 0.66, 1.25, 0.92, 0.62, PAL["STEEL_GREY"])
    mb.box(px, py, pz + 1.02, 0.98, 0.72, 0.26, PAL["GOLD_ORE"], rx=0.08, rz=0.2)
    mb.build_object("Prop_GoldOre_MineCart", coll)

    # 9. Prop: Broken Concord Stagecoach
    p = slot_pos(8); mb = MeshBuilder(); add_sand_plinth(mb, p); px, py, pz = p[0], p[1], p[2] + 0.10
    mb.box(px, py, pz + 0.85, 1.45, 0.95, 0.92, PAL["RED_PONCHO"], rx=0.14, ry=-0.12)
    mb.box(px, py, pz + 1.35, 1.52, 1.02, 0.10, PAL["WOOD_DARK"], rx=0.14, ry=-0.12)
    mb.spoked_wheel(px - 0.55, py - 0.55, pz + 0.38, 0.38, 0.045, PAL["WOOD_PLANK"], PAL["IRON_DARK"], axis='Y')
    mb.spoked_wheel(px + 0.55, py - 0.55, pz + 0.42, 0.42, 0.045, PAL["WOOD_PLANK"], PAL["IRON_DARK"], axis='Y')
    mb.spoked_wheel(px + 0.45, py + 0.78, pz + 0.06, 0.42, 0.045, PAL["WOOD_PLANK"], PAL["IRON_DARK"], axis='Z')
    mb.build_object("Prop_Broken_Stagecoach", coll)

    # 10. Prop: TNT & Detonator Crates
    p = slot_pos(9); mb = MeshBuilder(); add_sand_plinth(mb, p); px, py, pz = p[0], p[1], p[2] + 0.10
    mb.box(px - 0.28, py, pz + 0.26, 0.65, 0.55, 0.52, PAL["CRATE_PINE"], rz=0.15)
    mb.box(px + 0.38, py + 0.1, pz + 0.18, 0.32, 0.32, 0.36, PAL["TNT_RED"])
    mb.cyl((px + 0.38, py + 0.1, pz + 0.36), (px + 0.38, py + 0.1, pz + 0.62), 0.025, 0.025, PAL["BRASS"], segs=6)
    mb.prism((px + 0.24, py + 0.1, pz + 0.62), (px + 0.52, py + 0.1, pz + 0.62), 0.05, 0.05, PAL["WOOD_DARK"])
    for k in range(3):
        mb.cyl((px - 0.28 + (k-1)*0.12, py, pz + 0.52), (px - 0.28 + (k-1)*0.12, py, pz + 0.74), 0.045, 0.045, PAL["TNT_RED"], segs=6)
    mb.build_object("Prop_TNT_Detonator_Crates", coll)

    # 11. Prop: Hanging Gallows Signpost & Lantern
    p = slot_pos(10); mb = MeshBuilder(); add_sand_plinth(mb, p); px, py, pz = p[0], p[1], p[2] + 0.10
    mb.cyl((px - 0.35, py, pz), (px - 0.32, py, pz + 1.95), 0.08, 0.07, PAL["WOOD_DARK"], segs=7)
    mb.prism((px - 0.32, py, pz + 1.82), (px + 0.45, py, pz + 1.86), 0.09, 0.09, PAL["WOOD_DARK"])
    mb.box(px + 0.06, py, pz + 1.50, 0.65, 0.06, 0.26, PAL["WOOD_PLANK"], ry=-0.08)
    mb.build_object("Prop_Hanging_Gallows_LanternPost", coll)
    emit_orb("Signpost_Lantern", coll, (px + 0.42, py, pz + 1.62), 0.11, ew)

    # 12. Prop: Glowing Ghost Crystal Altar
    p = slot_pos(11); mb = MeshBuilder(); add_sand_plinth(mb, p); px, py, pz = p[0], p[1], p[2] + 0.10
    mb.box(px, py, pz + 0.25, 0.85, 0.75, 0.50, PAL["WOOD_DARK"], rz=0.2)
    mb.cyl((px, py, pz + 0.48), (px, py, pz + 1.48), 0.16, 0.02, PAL["GHOST_CYAN"], segs=6)
    mb.cyl((px - 0.22, py + 0.15, pz + 0.45), (px - 0.35, py + 0.22, pz + 1.18), 0.11, 0.02, PAL["GHOST_TEAL"], segs=5)
    mb.cyl((px + 0.24, py - 0.12, pz + 0.45), (px + 0.36, py - 0.18, pz + 1.05), 0.10, 0.02, PAL["GHOST_CYAN"], segs=5)
    mb.oval(px, py + 0.24, pz + 0.62, 0.12, 0.14, 0.13, PAL["BONE"], segs=7, rings=3)
    mb.build_object("Prop_Glowing_GhostCrystal_Altar", coll)
    emit_orb("Crystal_CoreGlow", coll, (px, py, pz + 1.02), 0.15, ep)

    bpy.ops.wm.save_as_mainfile(filepath=BLEND_PATH)
    bpy.ops.export_scene.gltf(filepath=GLB_PATH, export_format="GLB", use_selection=False)
    print(f"Exported {BLEND_PATH} and {GLB_PATH}")


if __name__ == "__main__":
    main()
