"""
WorldBuilder Asset Generator: Island Prison Storyline Characters & Diorama Props (12 Assets)
  Row 1 (6 Storyline Characters):
    1. Char_Warden                   - Stern island warden in dark brass coat & cap w/ master key ring
    2. Char_RiotGuard_Shotgun        - Armored corrections officer w/ visor helmet, baton/shotgun & radio
    3. Char_TowerSniper              - Long-range watchtower sharpshooter w/ scoped rifle & thermal goggles
    4. Char_Inmate_EscapeMastermind  - Orange jumpsuit #14 w/ concealed metal spoon-chisel & map roll
    5. Char_Inmate_YardBrawler       - Sleeveless orange jumpsuit inmate holding iron barbell
    6. Char_Visitor_Attorney         - Sharp suit defense attorney w/ leather dossier briefcase
  Row 2 (6 Fictional Prison Storyline Vignettes):
    7. Story_TunnelEscapeCell        - Cutaway Cell #14 w/ dummy head in bed & dug brick tunnel breach!
    8. Story_GlassVisitationBooth    - Twin-sided partitioned booth w/ red emergency phones & stool
    9. Story_SolitaryIsolationDoor   - Heavy bolted solitary cell hatch + rusted food slot + scratch tally!
   10. Story_YardContrabandDrop      - Weight bench hiding drone-dropped orange contraband parcel!
   11. Story_RiotLockdownBarricade   - Overturned mess bench, riot shields & flashing emergency siren beacon
   12. Story_RaincoatEscapeRaft      - Stitched orange-yellow makeshift raft + wooden broomstick paddle
"""
from math import cos, sin, pi, tau, radians
from pathlib import Path
import bpy
import bmesh
from mathutils import Vector, Euler

OUT_DIR = Path(r"f:\dev\lowpoly world\WorldBuilder\tools\blender\IslandPrison")

SKIN_LIGHT = "f2c6a0"
SKIN_TAN = "c98e62"
SKIN_DARK = "7d4c33"
SUIT_ORANGE = "eb681e"
GUARD_NAVY = "20334d"
WARDEN_BLK = "1b1f28"
ARMOR_DARK = "2b323d"
LAW_CHARCOAL = "363c47"
CONCRETE = "b8bec4"
CONCRETE_DARK = "6e7680"
WALL_PRISON = "9ca3ab"
GRASS_YARD = "4b7a48"
OCEAN_BLUE = "255d7d"
FERRY_WHITE = "edf2f7"
STEEL_GREY = "5a6675"
STEEL_DARK = "232830"
GLASS_TINT = "4e7894"
RAFT_YEL = "eba823"
WOOD_BR = "754b2b"
BOOT_DARK = "1a1d22"
EYE_BLACK = "0d0f14"

GLOW_RED = "ff3838"
GLOW_CYAN = "52dcff"


class MeshBuilder:
    def __init__(self):
        self.verts = []
        self.faces = []
        self.colors = []
        self._hex_cache = {}

    def rgba(self, hex_str):
        if hex_str not in self._hex_cache:
            h = hex_str.lstrip("#")
            self._hex_cache[hex_str] = (
                int(h[0:2], 16) / 255.0,
                int(h[2:4], 16) / 255.0,
                int(h[4:6], 16) / 255.0,
                1.0,
            )
        return self._hex_cache[hex_str]

    def box(self, cx, cy, cz, sx, sy, sz, col, tilt_x=0.0, tilt_y=0.0, tilt_z=0.0):
        hx, hy, hz = sx * 0.5, sy * 0.5, sz * 0.5
        corners = [
            Vector((-hx, -hy, -hz)), Vector((hx, -hy, -hz)), Vector((hx, hy, -hz)), Vector((-hx, hy, -hz)),
            Vector((-hx, -hy, hz)), Vector((hx, -hy, hz)), Vector((hx, hy, hz)), Vector((-hx, hy, hz)),
        ]
        rot = Euler((tilt_x, tilt_y, tilt_z), 'XYZ').to_matrix()
        c_vec = Vector((cx, cy, cz))
        off = len(self.verts)
        for p in corners:
            self.verts.append(tuple(c_vec + rot @ p))
        self.faces.extend([
            (off + 3, off + 2, off + 1, off + 0),
            (off + 4, off + 5, off + 6, off + 7),
            (off + 0, off + 1, off + 5, off + 4),
            (off + 1, off + 2, off + 6, off + 5),
            (off + 2, off + 3, off + 7, off + 6),
            (off + 3, off + 0, off + 4, off + 7),
        ])
        self.colors.extend([col] * 6)

    def rod(self, a, b, radius, col, segs=8):
        va, vb = Vector(a), Vector(b)
        d = vb - va
        if d.length < 1e-6:
            return
        dn = d.normalized()
        up = Vector((0.0, 0.0, 1.0)) if abs(dn.z) < 0.9 else Vector((1.0, 0.0, 0.0))
        u = dn.cross(up).normalized()
        v = dn.cross(u).normalized()
        pts = []
        for c in (va, vb):
            for i in range(segs):
                th = tau * i / segs
                pts.append(tuple(c + (u * cos(th) + v * sin(th)) * radius))
        off = len(self.verts)
        self.verts.extend(pts)
        for i in range(segs):
            inext = (i + 1) % segs
            self.faces.append((off + i, off + inext, off + segs + inext, off + segs + i))
            self.colors.append(col)
        self.faces.append(tuple(off + i for i in range(segs - 1, -1, -1)))
        self.faces.append(tuple(off + segs + i for i in range(segs)))
        self.colors.extend([col, col])

    def oval(self, cx, cy, cz, rx, ry, rz, col, n=10, m=5, tilt_z=0.0):
        rot = Euler((0.0, 0.0, tilt_z), 'XYZ').to_matrix()
        c_vec = Vector((cx, cy, cz))
        rings = []
        for j in range(1, m):
            ph = pi * j / m
            sp, cp = sin(ph), cos(ph)
            ring = []
            for i in range(n):
                th = tau * i / n
                p = Vector((rx * sp * cos(th), ry * sp * sin(th), rz * cp))
                ring.append(len(self.verts))
                self.verts.append(tuple(c_vec + rot @ p))
            rings.append(ring)
        top_idx = len(self.verts)
        self.verts.append(tuple(c_vec + rot @ Vector((0.0, 0.0, rz))))
        bot_idx = len(self.verts)
        self.verts.append(tuple(c_vec + rot @ Vector((0.0, 0.0, -rz))))
        for i in range(n):
            inext = (i + 1) % n
            self.faces.append((top_idx, rings[0][i], rings[0][inext]))
            self.faces.append((bot_idx, rings[-1][inext], rings[-1][i]))
            self.colors.extend([col, col])
        for j in range(len(rings) - 1):
            r0, r1 = rings[j], rings[j + 1]
            for i in range(n):
                inext = (i + 1) % n
                self.faces.append((r0[i], r1[i], r1[inext], r0[inext]))
                self.colors.append(col)

    def build_human(self, leg_c, torso_c, skin_c, arm_l=(-0.22, 0.06, 0.90), arm_r=(0.22, 0.06, 0.90), sleeve_c=None):
        for sx in (-0.11, 0.11):
            self.box(sx, 0.03, 0.06, 0.12, 0.22, 0.12, BOOT_DARK)
            self.rod((sx, 0.0, 0.12), (sx, 0.0, 0.72), 0.075, leg_c, 7)
        self.oval(0.0, 0.0, 1.02, 0.21, 0.15, 0.34, torso_c, n=10, m=5)
        self.rod((-0.20, 0.0, 1.24), arm_l, 0.055, sleeve_c or torso_c, 7)
        self.oval(arm_l[0], arm_l[1], arm_l[2], 0.055, 0.055, 0.055, skin_c, n=7, m=3)
        self.rod((0.20, 0.0, 1.24), arm_r, 0.055, sleeve_c or torso_c, 7)
        self.oval(arm_r[0], arm_r[1], arm_r[2], 0.055, 0.055, 0.055, skin_c, n=7, m=3)
        self.rod((0.0, 0.0, 1.32), (0.0, 0.0, 1.45), 0.055, skin_c, 6)
        self.oval(0.0, 0.01, 1.56, 0.15, 0.16, 0.17, skin_c, n=10, m=5)
        for ex in (-0.055, 0.055):
            self.oval(ex, 0.15, 1.57, 0.025, 0.02, 0.025, EYE_BLACK, n=6, m=3)

    def build_mesh(self, name, collection):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(self.verts, [], self.faces)
        ca = mesh.color_attributes.new(name="Wardrobe", type="FLOAT_COLOR", domain="CORNER")
        mesh.color_attributes.active_color = ca
        ca.data.foreach_set("color", [v for f, c in zip(self.faces, self.colors) for _ in f for v in self.rgba(c)])
        bm = bmesh.new()
        bm.from_mesh(mesh)
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
        bm.to_mesh(mesh)
        bm.free()
        mesh.update()
        obj = bpy.data.objects.new(name, mesh)
        collection.objects.link(obj)
        self.verts.clear()
        self.faces.clear()
        self.colors.clear()
        return obj


def build_all(coll):
    objs = []

    # --- ROW 1: 6 STORYLINE CHARACTERS ---
    # 1) Char_Warden
    mb = MeshBuilder()
    mb.build_human(WARDEN_BLK, WARDEN_BLK, SKIN_LIGHT, arm_r=(0.24, 0.10, 0.92))
    mb.oval(0.0, 0.0, 1.68, 0.17, 0.19, 0.08, WARDEN_BLK, n=10, m=4)
    mb.box(0.0, 0.15, 1.64, 0.22, 0.14, 0.03, BOOT_DARK)
    mb.oval(0.24, 0.12, 0.84, 0.07, 0.03, 0.07, RAFT_YEL, n=8, m=3)  # Master key ring!
    objs.append(mb.build_mesh("Char_Warden", coll))

    # 2) Char_RiotGuard_Shotgun
    mb = MeshBuilder()
    mb.build_human(GUARD_NAVY, ARMOR_DARK, SKIN_TAN, arm_l=(-0.10, 0.24, 1.02), arm_r=(0.14, 0.24, 1.02))
    mb.oval(0.0, 0.0, 1.63, 0.175, 0.19, 0.14, ARMOR_DARK, n=10, m=4)
    mb.box(0.0, 0.17, 1.58, 0.18, 0.05, 0.10, GLASS_TINT)
    mb.box(0.02, 0.26, 1.02, 0.07, 0.65, 0.12, STEEL_DARK, tilt_z=radians(12))
    objs.append(mb.build_mesh("Char_RiotGuard_Shotgun", coll))

    # 3) Char_TowerSniper
    mb = MeshBuilder()
    mb.build_human(GUARD_NAVY, GUARD_NAVY, SKIN_LIGHT, arm_l=(-0.10, 0.26, 1.05), arm_r=(0.12, 0.22, 1.04))
    mb.oval(0.0, 0.0, 1.63, 0.165, 0.18, 0.12, ARMOR_DARK, n=10, m=4)
    mb.box(0.02, 0.34, 1.05, 0.06, 0.88, 0.12, STEEL_DARK, tilt_z=radians(10))
    objs.append(mb.build_mesh("Char_TowerSniper", coll))

    # 4) Char_Inmate_EscapeMastermind (#14 holding spoon chisel & contraband map roll!)
    mb = MeshBuilder()
    mb.build_human(SUIT_ORANGE, SUIT_ORANGE, SKIN_LIGHT, arm_l=(-0.22, 0.14, 0.96), arm_r=(0.24, 0.16, 1.04))
    mb.oval(0.0, -0.02, 1.63, 0.155, 0.17, 0.10, BOOT_DARK, n=10, m=4)
    mb.rod((0.24, 0.16, 1.04), (0.24, 0.32, 1.12), 0.022, STEEL_GREY, 6)  # Carved metal spoon tool!
    mb.rod((-0.22, 0.14, 0.96), (-0.22, 0.28, 0.96), 0.04, CONCRETE, 7)    # Tunnel map roll!
    objs.append(mb.build_mesh("Char_Inmate_EscapeMastermind", coll))

    # 5) Char_Inmate_YardBrawler (sleeveless arms + iron barbell)
    mb = MeshBuilder()
    mb.build_human(SUIT_ORANGE, SUIT_ORANGE, SKIN_DARK, arm_l=(-0.24, 0.20, 1.04), arm_r=(0.24, 0.20, 1.04), sleeve_c=SKIN_DARK)
    mb.rod((-0.34, 0.22, 1.04), (0.34, 0.22, 1.04), 0.03, STEEL_GREY, 6)
    for wx in (-0.34, 0.34):
        mb.oval(wx, 0.22, 1.04, 0.06, 0.12, 0.12, STEEL_DARK, n=8, m=4)
    objs.append(mb.build_mesh("Char_Inmate_YardBrawler", coll))

    # 6) Char_Visitor_Attorney
    mb = MeshBuilder()
    mb.build_human(LAW_CHARCOAL, LAW_CHARCOAL, SKIN_TAN, arm_r=(0.24, 0.04, 0.78))
    mb.box(0.0, 0.12, 1.12, 0.08, 0.06, 0.22, FERRY_WHITE if False else CONCRETE)
    mb.box(0.26, 0.04, 0.56, 0.08, 0.38, 0.28, WOOD_BR)
    objs.append(mb.build_mesh("Char_Visitor_Attorney", coll))

    # --- ROW 2: 6 STORYLINE VIGNETTE DIORAMA MODULES ---
    # 7) Story_TunnelEscapeCell (Cutaway Cell #14 w/ dummy head & breached wall!)
    mb = MeshBuilder()
    mb.box(0.0, 0.0, 0.08, 2.8, 2.4, 0.16, CONCRETE_DARK)
    mb.box(0.0, -1.10, 1.15, 2.8, 0.22, 2.1, CONCRETE)
    mb.box(-0.55, -0.55, 0.42, 1.35, 0.75, 0.48, STEEL_GREY)
    mb.box(-0.55, -0.55, 0.72, 1.25, 0.65, 0.12, SUIT_ORANGE)
    mb.oval(-0.95, -0.55, 0.88, 0.16, 0.16, 0.18, CONCRETE, n=8, m=4)  # Paper-mache dummy head!
    mb.box(0.75, -0.88, 0.48, 0.72, 0.32, 0.78, STEEL_DARK)            # Dug-out brick tunnel hole!
    objs.append(mb.build_mesh("Story_TunnelEscapeCell", coll))

    # 8) Story_GlassVisitationBooth
    mb = MeshBuilder()
    mb.box(0.0, 0.0, 0.08, 2.6, 2.4, 0.16, CONCRETE_DARK)
    mb.box(0.0, 0.0, 0.48, 2.2, 0.95, 0.68, CONCRETE)
    mb.box(0.0, 0.0, 1.25, 2.1, 0.10, 0.95, GLASS_TINT)
    for sx in (-1.05, 1.05):
        mb.box(sx, 0.0, 1.05, 0.14, 1.4, 1.85, CONCRETE)
    for sy in (-0.82, 0.82):
        mb.rod((0.0, sy, 0.16), (0.0, sy, 0.52), 0.05, STEEL_DARK, 6)
        mb.oval(0.0, sy, 0.56, 0.22, 0.22, 0.05, SUIT_ORANGE if sy < 0 else STEEL_GREY, n=8, m=3)
    objs.append(mb.build_mesh("Story_GlassVisitationBooth", coll))

    # 9) Story_SolitaryIsolationDoor
    mb = MeshBuilder()
    mb.box(0.0, 0.0, 0.08, 2.4, 1.8, 0.16, CONCRETE_DARK)
    mb.box(0.0, 0.0, 1.25, 2.2, 0.35, 2.2, WALL_PRISON)
    mb.box(0.0, 0.16, 1.15, 1.05, 0.18, 1.95, STEEL_DARK)
    mb.box(0.0, 0.26, 0.95, 0.48, 0.08, 0.16, STEEL_GREY)             # Meal slot!
    objs.append(mb.build_mesh("Story_SolitaryIsolationDoor", coll))

    # 10) Story_YardContrabandDrop
    mb = MeshBuilder()
    mb.box(0.0, 0.0, 0.08, 2.6, 2.2, 0.16, GRASS_YARD)
    mb.box(0.0, 0.0, 0.35, 1.65, 0.52, 0.38, CONCRETE)                 # Yard bench
    mb.box(0.35, 0.55, 0.28, 0.45, 0.35, 0.24, RAFT_YEL)               # Drone contraband drop box!
    objs.append(mb.build_mesh("Story_YardContrabandDrop", coll))

    # 11) Story_RiotLockdownBarricade
    mb = MeshBuilder()
    mb.box(0.0, 0.0, 0.08, 2.6, 2.2, 0.16, CONCRETE_DARK)
    mb.box(0.0, 0.0, 0.58, 2.1, 0.28, 0.92, STEEL_GREY, tilt_x=radians(18))  # Upended mess table!
    mb.box(-0.75, 0.38, 0.65, 0.55, 0.10, 0.95, GLASS_TINT)            # Riot shield!
    mb.oval(0.75, 0.25, 0.72, 0.16, 0.16, 0.20, GLOW_RED, n=8, m=4)    # Flashing siren beacon!
    objs.append(mb.build_mesh("Story_RiotLockdownBarricade", coll))

    # 12) Story_RaincoatEscapeRaft
    mb = MeshBuilder()
    mb.box(0.0, 0.0, 0.08, 2.8, 2.2, 0.16, OCEAN_BLUE)
    mb.oval(0.0, 0.0, 0.32, 1.15, 0.68, 0.24, SUIT_ORANGE, n=12, m=4)
    mb.oval(0.0, 0.0, 0.35, 0.82, 0.42, 0.12, RAFT_YEL, n=10, m=3)
    mb.rod((-0.85, -0.35, 0.45), (0.85, 0.35, 0.45), 0.04, WOOD_BR, 6)  # Broomstick paddle!
    objs.append(mb.build_mesh("Story_RaincoatEscapeRaft", coll))

    for idx, ob in enumerate(objs):
        row = idx // 6
        col = idx % 6
        ob.location = (-8.25 + col * 3.3, 2.5 - row * 4.8, 0.0)
    return objs


def hex_to_linear(h):
    return tuple((int(h[k:k + 2], 16) / 255.0) ** 2.2 for k in (0, 2, 4))


def apply_preview_materials(objs, emissive_hexes=()):
    emissive_lin = {tuple(round(c, 3) for c in hex_to_linear(h)) for h in emissive_hexes}
    mats = {}
    for obj in objs:
        me = obj.data
        ca = me.color_attributes.active_color
        for poly in me.polygons:
            r, g, b, _ = ca.data[poly.loop_start].color
            rgb = (r ** 2.2, g ** 2.2, b ** 2.2)
            key = tuple(round(c, 4) for c in rgb)
            if key not in mats:
                mat = bpy.data.materials.new(f"PrisonCast_Mat_{len(mats)}")
                mat.diffuse_color = (*rgb, 1.0)
                if not mat.node_tree:
                    mat.use_nodes = True
                bsdf = mat.node_tree.nodes.get("Principled BSDF") if mat.node_tree else None
                if bsdf:
                    bsdf.inputs["Base Color"].default_value = (*rgb, 1.0)
                    bsdf.inputs["Roughness"].default_value = 0.83
                    if tuple(round(c, 3) for c in rgb) in emissive_lin:
                        bsdf.inputs["Emission Color"].default_value = (*rgb, 1.0)
                        bsdf.inputs["Emission Strength"].default_value = 3.2
                mats[key] = mat
            mat = mats[key]
            if mat.name not in [m.name for m in me.materials]:
                me.materials.append(mat)
            poly.material_index = me.materials.find(mat.name)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    coll = bpy.data.collections.new("IslandPrisonCast")
    bpy.context.scene.collection.children.link(coll)

    objs = build_all(coll)
    apply_preview_materials(objs, emissive_hexes=(GLOW_RED, GLOW_CYAN))

    bpy.ops.export_scene.gltf(
        filepath=str(OUT_DIR / "IslandPrison_Cast_And_Story.glb"),
        export_format='GLB',
        export_apply=True,
        export_attributes=True,
    )
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_DIR / "IslandPrison_Cast_And_Story.blend"))
    print("Saved IslandPrison_Cast_And_Story.blend and .glb cleanly.")


if __name__ == "__main__":
    main()
