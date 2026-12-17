"""High-detail low-poly Island Prison cast & storyline props builder (Blender 5.3).

Outputs:
  IslandPrison_Cast_And_Story.blend
  IslandPrison_Cast_And_Story.glb

Layout:
  2 rows x 6 columns at (-8.25 + col * 3.3, 2.5 - row * 4.8, 0.0)
"""

import math
import os
import bpy
import bmesh
from mathutils import Matrix, Vector

OUT_DIR = r"f:\dev\lowpoly world\WorldBuilder\tools\blender\IslandPrison"
BLEND_PATH = os.path.join(OUT_DIR, "IslandPrison_Cast_And_Story.blend")
GLB_PATH = os.path.join(OUT_DIR, "IslandPrison_Cast_And_Story.glb")


def hex_lin(h: str):
    h = h.lstrip("#")
    srgb = [int(h[i:i+2], 16) / 255.0 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in srgb]
    return (lin[0], lin[1], lin[2], 1.0)


PAL = {
    "PLINTH_CONC":  hex_lin("#8F969C"),
    "SKIN_LIGHT":   hex_lin("#E8BA97"),
    "SKIN_TAN":     hex_lin("#C48A5E"),
    "SKIN_DEEP":    hex_lin("#74472D"),
    "NAVY_COAT":    hex_lin("#203247"),
    "GUARD_BLUE":   hex_lin("#2C4866"),
    "JUMPSUIT_ORG": hex_lin("#E26422"),
    "WHITE_LAB":    hex_lin("#ECEFF2"),
    "SCRUBS_TEAL":  hex_lin("#39858A"),
    "STEEL_DARK":   hex_lin("#252A30"),
    "STEEL_MID":    hex_lin("#606A73"),
    "STEEL_LIGHT":  hex_lin("#A6B0B8"),
    "GOLD_BRASS":   hex_lin("#CCA03E"),
    "WOOD_BROWN":   hex_lin("#6E482C"),
    "WOOD_PINE":    hex_lin("#B58E62"),
    "BUNK_BLUE":    hex_lin("#3B6B9B"),
    "GLASS_CYAN":   hex_lin("#58A6BF"),
    "HOUND_TAN":    hex_lin("#A67546"),
    "HAIR_BLACK":   hex_lin("#201F24"),
    "HAIR_BROWN":   hex_lin("#583926"),
    "HAIR_GREY":    hex_lin("#B5B8BC"),
}
EMIT_AMBER = hex_lin("#FFB34D")
EMIT_CYAN  = hex_lin("#45DCE0")


def get_vc_material(name="Prison_Cast_Mat"):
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


def add_plinth(mb: MeshBuilder, pos):
    mb.cyl((pos[0], pos[1], pos[2]), (pos[0], pos[1], pos[2] + 0.09), 1.05, 0.96, PAL["PLINTH_CONC"], segs=8)


def add_prison_char(mb: MeshBuilder, pos, skin, torso_col, pants_col, hair_col, vest_col=None,
                    arm_l=(-0.10, 0.24, -0.32), arm_r=(0.10, 0.24, -0.20)):
    ox, oy, oz = pos[0], pos[1], pos[2] + 0.09
    for s in (-0.13, 0.13):
        mb.box(ox + s, oy + 0.04, oz + 0.07, 0.14, 0.24, 0.14, PAL["STEEL_DARK"])
        mb.cyl((ox + s, oy, oz + 0.14), (ox + s, oy, oz + 0.72), 0.085, 0.095, pants_col, segs=7)
    mb.cyl((ox, oy, oz + 0.68), (ox, oy, oz + 1.38), 0.20, 0.24, torso_col, segs=8)
    if vest_col:
        mb.box(ox, oy + 0.04, oz + 1.08, 0.36, 0.28, 0.44, vest_col)
    mb.cyl((ox, oy, oz + 1.34), (ox, oy, oz + 1.44), 0.075, 0.07, skin, segs=6)
    mb.oval(ox, oy, oz + 1.60, 0.18, 0.19, 0.21, skin, segs=8, rings=4)
    for ex in (-0.065, 0.065):
        mb.box(ox + ex, oy + 0.175, oz + 1.63, 0.035, 0.03, 0.035, PAL["STEEL_DARK"])
    mb.oval(ox, oy - 0.02, oz + 1.66, 0.19, 0.20, 0.17, hair_col, segs=8, rings=3)
    for sx, pose in ((-0.25, arm_l), (0.25, arm_r)):
        sh = Vector((ox + sx, oy, oz + 1.30))
        el = sh + Vector(pose) * 0.55
        wr = sh + Vector(pose)
        mb.cyl(sh, el, 0.068, 0.056, torso_col, segs=6)
        mb.cyl(el, wr, 0.056, 0.046, torso_col, segs=6)
        mb.oval(wr.x, wr.y, wr.z, 0.055, 0.055, 0.055, skin, segs=6, rings=2)
    return oz


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    coll = bpy.data.collections.new("IslandPrison_Cast_And_Story")
    scene.collection.children.link(coll)

    ea = get_emit_material("Emit_Amber", EMIT_AMBER, 3.2)
    ec = get_emit_material("Emit_Cyan", EMIT_CYAN, 3.2)

    # 1. Warden Vance
    p = slot_pos(0); mb = MeshBuilder(); add_plinth(mb, p)
    oz = add_prison_char(mb, p, PAL["SKIN_LIGHT"], PAL["NAVY_COAT"], PAL["NAVY_COAT"], PAL["HAIR_GREY"])
    mb.cyl((p[0], p[1], oz + 1.74), (p[0], p[1], oz + 1.92), 0.19, 0.22, PAL["NAVY_COAT"], segs=9)
    mb.box(p[0], p[1] + 0.16, oz + 1.74, 0.22, 0.14, 0.04, PAL["STEEL_DARK"])
    mb.box(p[0], p[1] + 0.19, oz + 1.84, 0.09, 0.04, 0.09, PAL["GOLD_BRASS"])
    mb.build_object("Char_Warden_Vance", coll)

    # 2. Riot Guard Officer
    p = slot_pos(1); mb = MeshBuilder(); add_plinth(mb, p)
    oz = add_prison_char(mb, p, PAL["SKIN_TAN"], PAL["GUARD_BLUE"], PAL["GUARD_BLUE"], PAL["HAIR_BLACK"], vest_col=PAL["STEEL_DARK"],
                         arm_l=(-0.12, 0.28, -0.25), arm_r=(0.12, 0.28, -0.05))
    mb.oval(p[0], p[1], oz + 1.66, 0.21, 0.22, 0.20, PAL["STEEL_DARK"], segs=9, rings=3)
    mb.box(p[0], p[1] + 0.19, oz + 1.62, 0.24, 0.06, 0.12, PAL["GLASS_CYAN"])
    # Polycarbonate riot shield + baton
    mb.box(p[0] - 0.36, p[1] + 0.32, oz + 1.05, 0.07, 0.56, 0.96, PAL["GLASS_CYAN"], rz=0.25)
    mb.prism((p[0] + 0.35, p[1] + 0.28, oz + 1.05), (p[0] + 0.35, p[1] + 0.42, oz + 1.58), 0.05, 0.05, PAL["STEEL_DARK"])
    mb.build_object("Char_Riot_Guard_Officer", coll)

    # 3. K9 Handler & Security Hound
    p = slot_pos(2); mb = MeshBuilder(); add_plinth(mb, p)
    oz = add_prison_char(mb, p, PAL["SKIN_LIGHT"], PAL["GUARD_BLUE"], PAL["GUARD_BLUE"], PAL["HAIR_BLACK"],
                         arm_l=(-0.18, 0.26, -0.35))
    # Belgian Malinois K9 dog beside handler
    dx, dy = p[0] - 0.52, p[1] + 0.12
    mb.box(dx, dy, oz + 0.38, 0.22, 0.55, 0.22, PAL["HOUND_TAN"])
    mb.box(dx, dy + 0.28, oz + 0.54, 0.18, 0.22, 0.18, PAL["HOUND_TAN"])
    mb.box(dx, dy + 0.40, oz + 0.50, 0.11, 0.14, 0.10, PAL["STEEL_DARK"])
    for lx in (-0.08, 0.08):
        for ly in (-0.20, 0.20):
            mb.cyl((dx + lx, dy + ly, oz), (dx + lx, dy + ly, oz + 0.32), 0.04, 0.035, PAL["HOUND_TAN"], segs=5)
    mb.prism((p[0] - 0.38, p[1] + 0.24, oz + 1.0), (dx, dy + 0.22, oz + 0.56), 0.025, 0.025, PAL["STEEL_LIGHT"])
    mb.build_object("Char_K9_Handler_And_Hound", coll)

    # 4. Inmate Tunnel Mastermind
    p = slot_pos(3); mb = MeshBuilder(); add_plinth(mb, p)
    oz = add_prison_char(mb, p, PAL["SKIN_TAN"], PAL["JUMPSUIT_ORG"], PAL["JUMPSUIT_ORG"], PAL["HAIR_BLACK"],
                         arm_l=(-0.05, 0.28, -0.25), arm_r=(0.10, 0.26, -0.20))
    mb.cyl((p[0] - 0.28, p[1] + 0.28, oz + 1.0), (p[0] + 0.18, p[1] + 0.32, oz + 1.15), 0.05, 0.05, PAL["WHITE_LAB"], segs=7)
    mb.build_object("Char_Inmate_Tunnel_Mastermind", coll)

    # 5. Inmate Yard Lifter
    p = slot_pos(4); mb = MeshBuilder(); add_plinth(mb, p)
    oz = add_prison_char(mb, p, PAL["SKIN_DEEP"], PAL["JUMPSUIT_ORG"], PAL["JUMPSUIT_ORG"], PAL["HAIR_BLACK"],
                         arm_l=(0.0, 0.28, -0.10), arm_r=(0.0, 0.28, -0.10))
    mb.cyl((p[0] - 0.55, p[1] + 0.30, oz + 1.22), (p[0] + 0.55, p[1] + 0.30, oz + 1.22), 0.028, 0.028, PAL["STEEL_LIGHT"], segs=6)
    for wx in (-0.42, 0.42):
        mb.cyl((p[0] + wx - 0.05, p[1] + 0.30, oz + 1.22), (p[0] + wx + 0.05, p[1] + 0.30, oz + 1.22), 0.18, 0.18, PAL["STEEL_DARK"], segs=8)
    mb.build_object("Char_Inmate_Yard_Lifter", coll)

    # 6. Prison Doctor MedBay
    p = slot_pos(5); mb = MeshBuilder(); add_plinth(mb, p)
    oz = add_prison_char(mb, p, PAL["SKIN_LIGHT"], PAL["WHITE_LAB"], PAL["SCRUBS_TEAL"], PAL["HAIR_BROWN"])
    mb.box(p[0] + 0.30, p[1] + 0.24, oz + 1.10, 0.24, 0.04, 0.32, PAL["WOOD_BROWN"], ry=0.2)
    mb.cyl((p[0], p[1] + 0.17, oz + 1.72), (p[0], p[1] + 0.23, oz + 1.72), 0.06, 0.06, PAL["STEEL_LIGHT"], segs=8)
    mb.build_object("Char_Prison_Doctor_MedBay", coll)

    # 7. Story Prop: Tipped Bunk Frame & Escape Tunnel Shaft
    p = slot_pos(6); mb = MeshBuilder(); add_plinth(mb, p); px, py, pz = p[0], p[1], p[2] + 0.09
    mb.cyl((px + 0.15, py, pz), (px + 0.15, py, pz + 0.16), 0.44, 0.40, PAL["STEEL_DARK"], segs=8)
    for lx in (-0.65, 0.65):
        for ly in (-0.34, 0.34):
            mb.cyl((px + lx, py + ly, pz), (px + lx, py + ly, pz + 0.78), 0.035, 0.035, PAL["STEEL_MID"], segs=6)
    mb.prism((px - 0.65, py + 0.34, pz + 0.42), (px + 0.65, py + 0.34, pz + 0.42), 0.05, 0.05, PAL["STEEL_MID"])
    mb.box(px - 0.05, py + 0.05, pz + 0.56, 1.32, 0.72, 0.12, PAL["BUNK_BLUE"], rx=0.45)
    mb.cyl((px + 0.52, py - 0.25, pz), (px + 0.52, py - 0.25, pz + 0.36), 0.16, 0.20, PAL["STEEL_LIGHT"], segs=7)
    mb.build_object("Story_Cell_EscapeTunnel_Bunk", coll)

    # 8. Story Prop: Yard Contraband Drain Stash
    p = slot_pos(7); mb = MeshBuilder(); add_plinth(mb, p); px, py, pz = p[0], p[1], p[2] + 0.09
    mb.box(px, py, pz + 0.12, 0.95, 0.95, 0.22, PAL["STEEL_DARK"])
    mb.box(px + 0.15, py + 0.28, pz + 0.28, 0.78, 0.78, 0.08, PAL["STEEL_MID"], rx=0.32)
    mb.box(px - 0.12, py - 0.05, pz + 0.28, 0.35, 0.26, 0.22, PAL["GUARD_BLUE"])
    mb.build_object("Story_Yard_Contraband_Stash_Drain", coll)

    # 9. Story Prop: Visitation Booth Pair
    p = slot_pos(8); mb = MeshBuilder(); add_plinth(mb, p); px, py, pz = p[0], p[1], p[2] + 0.09
    mb.box(px, py, pz + 0.50, 0.35, 1.35, 1.00, PAL["PLINTH_CONC"])
    mb.box(px, py, pz + 1.40, 0.06, 1.30, 0.80, PAL["GLASS_CYAN"])
    for sx in (-0.48, 0.48):
        mb.cyl((px + sx, py, pz), (px + sx, py, pz + 0.55), 0.05, 0.05, PAL["STEEL_DARK"], segs=6)
        mb.cyl((px + sx, py, pz + 0.55), (px + sx, py, pz + 0.62), 0.19, 0.19, PAL["JUMPSUIT_ORG"] if sx < 0 else PAL["BUNK_BLUE"], segs=8)
        mb.box(px + (0.06 if sx > 0 else -0.06), py - 0.32, pz + 1.25, 0.06, 0.08, 0.22, PAL["STEEL_DARK"])
    mb.build_object("Story_Visitation_Booth_Pair", coll)

    # 10. Story Prop: Solitary Isolation Heavy Steel Door (Frame + lock bar + armor bands)
    p = slot_pos(9); mb = MeshBuilder(); add_plinth(mb, p); px, py, pz = p[0], p[1], p[2] + 0.09
    for sx_d in (-0.64, 0.64):
        mb.box(px + sx_d, py, pz + 1.05, 0.18, 0.38, 2.15, PAL["PLINTH_CONC"])
    mb.box(px, py, pz + 2.12, 1.46, 0.38, 0.18, PAL["PLINTH_CONC"])
    mb.box(px, py, pz + 1.00, 1.10, 0.22, 2.00, PAL["STEEL_MID"])
    for bz in (0.42, 1.12, 1.78):
        mb.box(px, py + 0.13, pz + bz, 1.08, 0.06, 0.08, PAL["STEEL_DARK"])
    mb.cyl((px + 0.36, py + 0.16, pz + 0.75), (px + 0.36, py + 0.16, pz + 1.25), 0.035, 0.035, PAL["GOLD_BRASS"], segs=6)
    mb.box(px, py + 0.14, pz + 1.50, 0.36, 0.06, 0.16, PAL["STEEL_DARK"])
    mb.box(px, py + 0.14, pz + 0.85, 0.42, 0.08, 0.14, PAL["STEEL_DARK"])
    mb.build_object("Story_Solitary_Isolation_Door", coll)
    emit_orb("Solitary_Sconce", coll, (px + 0.46, py + 0.22, pz + 1.92), 0.08, ea)

    # 11. Story Prop: Contraband Workshop & Dummy Decoy Head (Open 4-leg bench + vise)
    p = slot_pos(10); mb = MeshBuilder(); add_plinth(mb, p); px, py, pz = p[0], p[1], p[2] + 0.09
    for lx in (-0.64, 0.64):
        for ly in (-0.28, 0.28):
            mb.box(px + lx, py + ly, pz + 0.40, 0.09, 0.09, 0.80, PAL["WOOD_BROWN"])
    mb.box(px, py, pz + 0.25, 1.32, 0.58, 0.06, PAL["WOOD_BROWN"])
    mb.box(px, py, pz + 0.84, 1.48, 0.74, 0.09, PAL["WOOD_PINE"])
    mb.box(px + 0.55, py + 0.36, pz + 0.82, 0.22, 0.14, 0.16, PAL["STEEL_MID"])
    mb.oval(px - 0.28, py, pz + 1.08, 0.15, 0.17, 0.20, PAL["SKIN_LIGHT"], segs=8, rings=4)
    mb.oval(px - 0.28, py - 0.02, pz + 1.15, 0.16, 0.17, 0.15, PAL["HAIR_BLACK"], segs=8, rings=3)
    mb.prism((px + 0.22, py - 0.1, pz + 0.92), (px + 0.52, py + 0.15, pz + 0.92), 0.05, 0.08, PAL["WOOD_BROWN"])
    mb.build_object("Story_Contraband_Workshop_Bench", coll)

    # 12. Story Prop: Open-Front Armory Security Locker (visible gear shelves & bars!)
    p = slot_pos(11); mb = MeshBuilder(); add_plinth(mb, p); px, py, pz = p[0], p[1], p[2] + 0.09
    mb.box(px, py - 0.26, pz + 1.00, 1.25, 0.10, 2.00, PAL["STEEL_DARK"])
    mb.box(px - 0.58, py, pz + 1.00, 0.10, 0.60, 2.00, PAL["STEEL_DARK"])
    mb.box(px + 0.58, py, pz + 1.00, 0.10, 0.60, 2.00, PAL["STEEL_DARK"])
    for sz_s in (0.06, 0.72, 1.38, 1.96):
        mb.box(px, py, pz + sz_s, 1.18, 0.58, 0.07, PAL["STEEL_MID"])
    # Riot helmets & walkie radios visible inside locker shelves!
    mb.oval(px - 0.26, py + 0.04, pz + 1.56, 0.17, 0.18, 0.16, PAL["GUARD_BLUE"], segs=8, rings=3)
    mb.oval(px + 0.24, py + 0.04, pz + 1.56, 0.17, 0.18, 0.16, PAL["GUARD_BLUE"], segs=8, rings=3)
    for rx_r in (-0.30, 0.0, 0.30):
        mb.box(px + rx_r, py + 0.04, pz + 0.90, 0.10, 0.12, 0.24, PAL["STEEL_LIGHT"])
        mb.cyl((px + rx_r, py + 0.04, pz + 1.02), (px + rx_r, py + 0.04, pz + 1.22), 0.015, 0.01, PAL["STEEL_DARK"], segs=4)
    for bx_f in (-0.35, 0.0, 0.35):
        mb.cyl((px + bx_f, py + 0.28, pz + 0.08), (px + bx_f, py + 0.28, pz + 1.94), 0.02, 0.02, PAL["STEEL_LIGHT"], segs=4)
    mb.build_object("Story_Searchlight_Armory_Locker", coll)
    emit_orb("Armory_ChargerLED", coll, (px + 0.30, py + 0.20, pz + 0.85), 0.08, ec)

    bpy.ops.wm.save_as_mainfile(filepath=BLEND_PATH)
    bpy.ops.export_scene.gltf(filepath=GLB_PATH, export_format="GLB", use_selection=False)
    print(f"Exported {BLEND_PATH} and {GLB_PATH}")


if __name__ == "__main__":
    main()
