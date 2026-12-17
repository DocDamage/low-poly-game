"""
WorldBuilder Character Pack: Area 51 Military, Black-Ops, Scientists & Extraterrestrials (12 Characters)
Styled directly after WorldBuilder low-poly characters (0.83 matte PBR, corner Wardrobe vertex colors):
  Row 1 (Military, Black-Ops & Containment Security):
    1. Char_GateMP_Rifle          - Desert camo MP sentry w/ helmet, tactical vest & carbine rifle
    2. Char_BaseCommander         - Air Force / Classified Ops Commander w/ peaked cap & classified tablet
    3. Char_HeavySpecOps          - Quad-NVG matte-black Spec-Ops trooper w/ heavy plasma pulse rifle
    4. Char_MIB_Agent             - Black suit Men-In-Black liaison w/ dark glasses & locked briefcase
    5. Char_FlightDeckCrew        - Stealth hangar ground marshal w/ headset & glowing marshaling wands
    6. Char_RadHazmatGuard        - Armed yellow containment guard w/ respirator visor & Geiger scanner
  Row 2 (Scientists, Bio-Labs & Alien Specimens):
    7. Char_LeadXenobiologist     - White lab coat scientist w/ glasses & specimen clipboard
    8. Char_QuantumPhysicist      - White lab coat physicist holding glowing cyan Zero-Point energy canister
    9. Char_CleanroomHazmatTech   - Sealed white/orange bio-containment tech w/ pressurized hood
   10. Char_CyberneticsEngineer   - Lab-vest engineer w/ AR visor & robotic servo wrench
   11. Char_AlienGreySubject      - Classic Area 51 Grey Alien w/ bulbous cranium, large black almond eyes & wrist band
   12. Char_AlienCommanderPod     - Tall cosmic Bio-Suit Extraterrestrial w/ glowing teal containment collar
"""
from math import cos, sin, pi, tau, radians
from pathlib import Path
import bpy
import bmesh
from mathutils import Vector, Euler

OUT_DIR = Path(r"f:\dev\lowpoly world\WorldBuilder\tools\blender\Area51Complex")

SKIN_LIGHT = "f2c6a0"
SKIN_TAN = "c98e62"
SKIN_DARK = "7d4c33"
ALIEN_GREY = "9ea8ad"
ALIEN_MANTIS = "5b8c7a"
SUIT_BLACK = "1b1e24"
TAC_CAMO = "b8a682"
TAC_OLIVE = "4a5c3c"
ARMOR_DARK = "2a3038"
AIRFORCE_NAVY = "263854"
LAB_WHITE = "f0f3f7"
SHIRT_BLUE = "3d6899"
VEST_ORANGE = "eb681e"
HAZMAT_YELLOW = "ebd028"
BRIEFCASE_BR = "4f3422"
BOOT_DARK = "1c1e22"
HAIR_DARK = "2e221a"
HAIR_SILVER = "b8c0c8"
EYE_BLACK = "0d0f14"

GLOW_CYAN = "4ef0ff"
GLOW_LIME = "6eff6e"
GLOW_NVG = "44ff77"
GLOW_WAND = "ff8c2e"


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

    def oval(self, cx, cy, cz, rx, ry, rz, col, n=10, m=5, tilt_x=0.0, tilt_y=0.0, tilt_z=0.0):
        rot = Euler((tilt_x, tilt_y, tilt_z), 'XYZ').to_matrix()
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

    def build_humanoid(self, leg_col, torso_col, coat_col, skin_col, boot_col=BOOT_DARK,
                       arm_r_pos=(0.24, 0.05, 0.92), arm_l_pos=(-0.24, 0.05, 0.92), head_scale=1.0):
        # Boots + Legs (grounded cleanly at Z = 0.0!)
        for sx in (-0.11, 0.11):
            self.box(sx, 0.03, 0.06, 0.12, 0.22, 0.12, boot_col)
            self.rod((sx, 0.0, 0.12), (sx, 0.0, 0.72), 0.075, leg_col, 7)
        # Torso & Optional Lab Coat / Tactical Vest Skirt
        self.oval(0.0, 0.0, 1.02, 0.21, 0.15, 0.34, torso_col, n=10, m=5)
        if coat_col is not None:
            self.box(0.0, -0.02, 0.88, 0.42, 0.28, 0.48, coat_col)
        # Arms + Hands (shoulder anchored cleanly at +/-0.21, Z=1.26)
        self.rod((-0.20, 0.0, 1.24), arm_l_pos, 0.055, coat_col or torso_col, 7)
        self.oval(arm_l_pos[0], arm_l_pos[1], arm_l_pos[2], 0.055, 0.055, 0.055, skin_col, n=7, m=3)
        self.rod((0.20, 0.0, 1.24), arm_r_pos, 0.055, coat_col or torso_col, 7)
        self.oval(arm_r_pos[0], arm_r_pos[1], arm_r_pos[2], 0.055, 0.055, 0.055, skin_col, n=7, m=3)
        # Neck + Head + Eyes (facing +Y forward!)
        self.rod((0.0, 0.0, 1.32), (0.0, 0.0, 1.45), 0.055, skin_col, 6)
        hr = 0.16 * head_scale
        self.oval(0.0, 0.01, 1.56, hr * 0.92, hr * 1.02, hr * 1.08, skin_col, n=10, m=5)
        for ex in (-0.055, 0.055):
            self.oval(ex * head_scale, hr * 0.88, 1.57, 0.025, 0.020, 0.025, EYE_BLACK, n=6, m=3)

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


def build_all_characters(coll):
    objs = []

    # 1) Char_GateMP_Rifle (Desert camo MP sentry w/ helmet & carbine)
    mb = MeshBuilder()
    mb.build_humanoid(TAC_CAMO, TAC_CAMO, None, SKIN_LIGHT, arm_r_pos=(0.14, 0.24, 1.02), arm_l_pos=(-0.10, 0.28, 1.04))
    mb.box(0.0, 0.0, 1.05, 0.38, 0.28, 0.36, TAC_OLIVE)               # Tactical armor vest
    mb.oval(0.0, 0.0, 1.63, 0.175, 0.195, 0.135, TAC_OLIVE, n=10, m=4)  # Combat helmet
    mb.box(0.02, 0.26, 1.03, 0.07, 0.62, 0.12, ARMOR_DARK, tilt_z=radians(12))  # Carbine rifle
    objs.append(mb.build_mesh("Char_GateMP_Rifle", coll))

    # 2) Char_BaseCommander (USAF / Black-Ops Commander w/ peaked service cap & tablet)
    mb = MeshBuilder()
    mb.build_humanoid(AIRFORCE_NAVY, AIRFORCE_NAVY, None, SKIN_TAN, arm_r_pos=(0.24, 0.06, 0.88), arm_l_pos=(-0.18, 0.22, 1.02))
    mb.box(0.08, 0.13, 1.14, 0.12, 0.05, 0.06, GLOW_CYAN)               # Ribbons / Brass tag
    mb.oval(0.0, 0.0, 1.68, 0.17, 0.19, 0.08, AIRFORCE_NAVY, n=10, m=4)
    mb.box(0.0, 0.16, 1.64, 0.22, 0.14, 0.03, BOOT_DARK)                # Peaked cap visor
    mb.box(-0.18, 0.26, 1.05, 0.22, 0.04, 0.26, ARMOR_DARK, tilt_x=radians(-25))
    objs.append(mb.build_mesh("Char_BaseCommander", coll))

    # 3) Char_HeavySpecOps (Quad-NVG matte black Spec-Ops w/ pulse rifle)
    mb = MeshBuilder()
    mb.build_humanoid(ARMOR_DARK, SUIT_BLACK, None, SKIN_DARK, arm_r_pos=(0.14, 0.22, 1.02), arm_l_pos=(-0.08, 0.28, 1.04))
    mb.box(0.0, 0.0, 1.05, 0.42, 0.30, 0.40, ARMOR_DARK)
    mb.oval(0.0, 0.0, 1.63, 0.18, 0.20, 0.14, ARMOR_DARK, n=10, m=4)
    for gx in (-0.07, -0.025, 0.025, 0.07):
        mb.oval(gx, 0.19, 1.60, 0.022, 0.04, 0.022, GLOW_NVG, n=6, m=3)  # Quad-NVG green tubes!
    mb.box(0.04, 0.27, 1.04, 0.08, 0.72, 0.14, SUIT_BLACK)
    mb.box(0.04, 0.36, 1.07, 0.09, 0.28, 0.04, GLOW_CYAN)                # Pulse coil strip
    objs.append(mb.build_mesh("Char_HeavySpecOps", coll))

    # 4) Char_MIB_Agent (Black suit Men-In-Black liaison w/ sunglasses & classified briefcase)
    mb = MeshBuilder()
    mb.build_humanoid(SUIT_BLACK, SUIT_BLACK, None, SKIN_LIGHT, arm_r_pos=(0.24, 0.02, 0.78), arm_l_pos=(-0.22, 0.04, 0.85))
    mb.box(0.0, 0.12, 1.12, 0.08, 0.06, 0.22, LAB_WHITE)                # Shirt V + tie
    mb.box(0.0, 0.14, 1.58, 0.20, 0.05, 0.05, EYE_BLACK)                # Dark MIB sunglasses!
    mb.oval(0.0, -0.02, 1.63, 0.155, 0.17, 0.11, HAIR_DARK, n=10, m=4)
    mb.box(0.26, 0.04, 0.56, 0.08, 0.38, 0.28, BRIEFCASE_BR)            # Briefcase
    objs.append(mb.build_mesh("Char_MIB_Agent", coll))

    # 5) Char_FlightDeckCrew (Stealth hangar ground marshal w/ headset & glowing wands)
    mb = MeshBuilder()
    mb.build_humanoid(ARMOR_DARK, SHIRT_BLUE, None, SKIN_TAN, arm_r_pos=(0.30, 0.18, 1.38), arm_l_pos=(-0.30, 0.18, 1.38))
    mb.box(0.0, 0.0, 1.05, 0.40, 0.28, 0.38, VEST_ORANGE)
    mb.oval(0.0, 0.0, 1.63, 0.16, 0.17, 0.10, ARMOR_DARK, n=10, m=4)
    for ex in (-0.17, 0.17):
        mb.oval(ex, 0.01, 1.57, 0.04, 0.06, 0.07, GLOW_WAND, n=6, m=3)  # Ear defenders
    for wx in (-0.32, 0.32):
        mb.rod((wx, 0.20, 1.38), (wx, 0.28, 1.66), 0.03, GLOW_WAND, 6)   # Glowing marshaling wands!
    objs.append(mb.build_mesh("Char_FlightDeckCrew", coll))

    # 6) Char_RadHazmatGuard (Yellow containment sentry w/ visor & Geiger scanner)
    mb = MeshBuilder()
    mb.build_humanoid(HAZMAT_YELLOW, HAZMAT_YELLOW, None, HAZMAT_YELLOW, arm_r_pos=(0.24, 0.18, 0.94), arm_l_pos=(-0.24, 0.06, 0.88))
    mb.oval(0.0, 0.0, 1.58, 0.18, 0.19, 0.18, HAZMAT_YELLOW, n=10, m=5) # Containment hood
    mb.box(0.0, 0.16, 1.58, 0.18, 0.06, 0.11, ARMOR_DARK)               # Tinted visor
    mb.box(0.0, -0.18, 1.08, 0.26, 0.14, 0.36, ARMOR_DARK)              # Air tank backpack
    mb.box(0.24, 0.28, 0.94, 0.10, 0.28, 0.10, GLOW_LIME)               # Glowing Geiger wand!
    objs.append(mb.build_mesh("Char_RadHazmatGuard", coll))

    # 7) Char_LeadXenobiologist (White lab coat scientist w/ glasses & clipboard)
    mb = MeshBuilder()
    mb.build_humanoid(ARMOR_DARK, SHIRT_BLUE, LAB_WHITE, SKIN_LIGHT, arm_r_pos=(0.24, 0.06, 0.86), arm_l_pos=(-0.18, 0.24, 1.04))
    mb.oval(0.0, -0.02, 1.63, 0.16, 0.175, 0.12, HAIR_SILVER, n=10, m=4)
    mb.box(0.0, 0.15, 1.58, 0.18, 0.03, 0.04, ARMOR_DARK)               # Glasses
    mb.box(-0.18, 0.28, 1.08, 0.22, 0.03, 0.28, TAC_CAMO, tilt_x=radians(-20))
    objs.append(mb.build_mesh("Char_LeadXenobiologist", coll))

    # 8) Char_QuantumPhysicist (Lab coat physicist holding glowing cyan Zero-Point core!)
    mb = MeshBuilder()
    mb.build_humanoid(SUIT_BLACK, ARMOR_DARK, LAB_WHITE, SKIN_TAN, arm_r_pos=(0.14, 0.24, 1.02), arm_l_pos=(-0.14, 0.24, 1.02))
    mb.oval(0.0, -0.02, 1.63, 0.16, 0.175, 0.11, HAIR_DARK, n=10, m=4)
    mb.oval(0.0, 0.28, 1.04, 0.12, 0.12, 0.18, GLOW_CYAN, n=8, m=4)     # Glowing ZPE canister!
    objs.append(mb.build_mesh("Char_QuantumPhysicist", coll))

    # 9) Char_CleanroomHazmatTech (White/Orange pressurized containment suit)
    mb = MeshBuilder()
    mb.build_humanoid(LAB_WHITE, LAB_WHITE, None, LAB_WHITE, arm_r_pos=(0.24, 0.08, 0.90), arm_l_pos=(-0.22, 0.18, 0.98))
    mb.box(0.0, 0.0, 1.12, 0.42, 0.28, 0.28, VEST_ORANGE)
    mb.oval(0.0, 0.0, 1.58, 0.19, 0.20, 0.19, LAB_WHITE, n=10, m=5)
    mb.box(0.0, 0.16, 1.58, 0.20, 0.06, 0.12, GLOW_CYAN)
    mb.box(-0.22, 0.24, 0.88, 0.12, 0.30, 0.22, ARMOR_DARK)             # Bio sample case
    objs.append(mb.build_mesh("Char_CleanroomHazmatTech", coll))

    # 10) Char_CyberneticsEngineer (Cleanroom vest + AR visor + robotic wrench)
    mb = MeshBuilder()
    mb.build_humanoid(ARMOR_DARK, VEST_ORANGE, None, SKIN_DARK, arm_r_pos=(0.25, 0.16, 1.08), arm_l_pos=(-0.22, 0.08, 0.90))
    mb.oval(0.0, -0.02, 1.63, 0.155, 0.17, 0.10, HAIR_DARK, n=10, m=4)
    mb.box(0.0, 0.15, 1.58, 0.22, 0.06, 0.05, GLOW_CYAN)                # Glowing AR Visor
    mb.rod((0.25, 0.16, 1.08), (0.25, 0.34, 1.24), 0.035, HAIR_SILVER, 6)  # Servo tool
    objs.append(mb.build_mesh("Char_CyberneticsEngineer", coll))

    # 11) Char_AlienGreySubject (Classic Roswell/Area 51 Grey Extraterrestrial!)
    mb = MeshBuilder()
    mb.build_humanoid(ALIEN_GREY, ALIEN_GREY, None, ALIEN_GREY, boot_col=ALIEN_GREY,
                      arm_r_pos=(0.22, 0.10, 0.86), arm_l_pos=(-0.22, 0.10, 0.86), head_scale=1.45)
    # Iconic huge tilted black almond eyes on bulbous grey cranium + containment wrist band!
    for ex, tz in ((-0.08, 20), (0.08, -20)):
        mb.oval(ex, 0.18, 1.56, 0.052, 0.038, 0.078, EYE_BLACK, n=8, m=4, tilt_z=radians(tz))
    mb.oval(0.22, 0.10, 0.90, 0.055, 0.055, 0.04, GLOW_CYAN, n=8, m=3)  # Biometric containment cuff
    objs.append(mb.build_mesh("Char_AlienGreySubject", coll))

    # 12) Char_AlienCommanderPod (Tall Cosmic Bio-Suit Alien Entity w/ glowing teal neck collar!)
    mb = MeshBuilder()
    mb.build_humanoid(ALIEN_MANTIS, SUIT_BLACK, None, ALIEN_MANTIS, boot_col=ARMOR_DARK,
                      arm_r_pos=(0.24, 0.14, 0.95), arm_l_pos=(-0.24, 0.14, 0.95), head_scale=1.35)
    for ex, tz in ((-0.07, 16), (0.07, -16)):
        mb.oval(ex, 0.17, 1.58, 0.045, 0.035, 0.070, GLOW_LIME, n=8, m=4, tilt_z=radians(tz))
    mb.oval(0.0, 0.0, 1.38, 0.24, 0.20, 0.06, GLOW_CYAN, n=10, m=3)     # Neural stasis collar!
    mb.box(0.0, 0.0, 1.05, 0.36, 0.28, 0.42, SUIT_BLACK)
    objs.append(mb.build_mesh("Char_AlienCommanderPod", coll))

    # Arrange 12 characters into 2 showcase rows (6 per row) facing +Y!
    for idx, ob in enumerate(objs):
        row = idx // 6
        col = idx % 6
        ob.location = (-6.25 + col * 2.5, 2.5 - row * 4.5, 0.0)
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
                mat = bpy.data.materials.new(f"Area51Char_Mat_{len(mats)}")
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
    coll = bpy.data.collections.new("Area51Characters")
    bpy.context.scene.collection.children.link(coll)

    objs = build_all_characters(coll)
    apply_preview_materials(objs, emissive_hexes=(GLOW_CYAN, GLOW_LIME, GLOW_NVG, GLOW_WAND))

    bpy.ops.export_scene.gltf(
        filepath=str(OUT_DIR / "Area51_MilitaryAndScientists.glb"),
        export_format='GLB',
        export_apply=True,
        export_attributes=True,
    )
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_DIR / "Area51_MilitaryAndScientists.blend"))
    print("Saved Area51_MilitaryAndScientists.blend and .glb cleanly.")


if __name__ == "__main__":
    main()
