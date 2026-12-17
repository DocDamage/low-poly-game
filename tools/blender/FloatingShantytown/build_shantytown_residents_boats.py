"""
WorldBuilder Asset Generator: Floating Shantytown Unconventional Residents & Modular Craft (12 Assets)
  Row 1 (6 Unconventional Residents):
    1. Char_TinkerCaptain        - Welding goggles, patched coveralls & heavy pipe wrench
    2. Char_NoodleVendorChef     - Straw conical hat, red apron & steaming noodle ladle
    3. Char_RadioHermit          - Antenna backpack rig, bulky headphones & tropical shirt
    4. Char_VintageScrapDiver    - Weighted brass diving helmet, copper suit & salvage harpoon
    5. Char_HydroponicBotanist   - Wide straw sunhat, overalls & potted lagoon sprout
    6. Char_SmugglerFisher       - Striped sailor sweater, captain beard & glowing lantern
  Row 2 (6 Floating Shantytown Modular Craft & Shops):
    7. Boat_PatchworkHouseboat   - Standalone 2-story barge cabin w/ solar panel & tyre fenders
    8. Shop_FloatingNoodleBarge  - Floating wok stall w/ lantern awning & glowing pink sign
    9. Shop_SalvageRepairBarge   - Welding barge w/ yellow davit crane & stacked drums
   10. Mod_SuspensionWalkway     - Arched barrel-float timber footbridge w/ string lanterns
   11. Mod_SolarRainCisternRaft  - Oil-drum utility float w/ slanted solar array & rainwater tank
   12. Boat_ScavengerOutboardSkiff - Cluttered small salvage skiff w/ outboard motor & net crate
"""
from math import cos, sin, pi, tau, radians
from pathlib import Path
import bpy
import bmesh
from mathutils import Vector, Euler

OUT_DIR = Path(r"f:\dev\lowpoly world\WorldBuilder\tools\blender\FloatingShantytown")

SKIN_LIGHT = "f2c6a0"
SKIN_TAN = "c98e62"
SKIN_DARK = "7d4c33"
WOOD_DRIFT = "7d5839"
WOOD_DARK = "4c3623"
TIN_RUST = "b85c3a"
TIN_TEAL = "3f8e94"
TIN_YELLOW = "e0ae2b"
TIN_BLUE = "3c6fa6"
BRASS_HELM = "d49e38"
APRON_RED = "bd3228"
STRAW_HAT = "d9ba78"
BAMBOO_TAN = "c9a86a"
DRUM_BLUE = "2b5f9e"
TIRE_BLK = "1e2229"
LEAF_GREEN = "469449"
SOLAR_BLUE = "204894"
WATER_BASE = "216e8a"
EYE_BLACK = "0d0f14"

LANTERN_AMBER = "ffaa2e"
NEON_PINK = "ff5ed2"
NEON_CYAN = "4ef0ff"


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

    def tapered_cyl(self, cx, cy, z0, z1, r0, r1, col, segs=10):
        pts = []
        for z, r in ((z0, r0), (z1, r1)):
            for i in range(segs):
                th = tau * i / segs
                pts.append((cx + r * cos(th), cy + r * sin(th), z))
        off = len(self.verts)
        self.verts.extend(pts)
        for i in range(segs):
            inext = (i + 1) % segs
            self.faces.append((off + i, off + inext, off + segs + inext, off + segs + i))
            self.colors.append(col)
        self.faces.append(tuple(off + i for i in range(segs - 1, -1, -1)))
        self.faces.append(tuple(off + segs + i for i in range(segs)))
        self.colors.extend([col, col])

    def oval(self, cx, cy, cz, rx, ry, rz, col, n=10, m=4, tilt_z=0.0):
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

    def build_resident(self, leg_c, torso_c, skin_c, arm_r=(0.24, 0.12, 0.94), arm_l=(-0.22, 0.08, 0.90)):
        for sx in (-0.11, 0.11):
            self.box(sx, 0.03, 0.06, 0.12, 0.22, 0.12, TIRE_BLK)
            self.rod((sx, 0.0, 0.12), (sx, 0.0, 0.72), 0.075, leg_c, 7)
        self.oval(0.0, 0.0, 1.02, 0.20, 0.14, 0.32, torso_c, n=10, m=5)
        self.rod((-0.20, 0.0, 1.24), arm_l, 0.055, torso_c, 7)
        self.rod((0.20, 0.0, 1.24), arm_r, 0.055, torso_c, 7)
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

    # --- ROW 1: 6 UNCONVENTIONAL RESIDENTS ---
    # 1) Char_TinkerCaptain
    mb = MeshBuilder()
    mb.build_resident(TIN_BLUE, TIN_TEAL, SKIN_TAN, arm_r=(0.24, 0.18, 1.04))
    mb.box(0.0, 0.16, 1.62, 0.22, 0.06, 0.06, BRASS_HELM)
    mb.rod((0.24, 0.18, 0.88), (0.24, 0.24, 1.28), 0.035, TIRE_BLK, 6)
    objs.append(mb.build_mesh("Char_TinkerCaptain", coll))

    # 2) Char_NoodleVendorChef
    mb = MeshBuilder()
    mb.build_resident(WOOD_DARK, APRON_RED, SKIN_LIGHT, arm_r=(0.24, 0.18, 1.0))
    mb.tapered_cyl(0.0, 0.0, 1.66, 1.94, 0.34, 0.03, STRAW_HAT, segs=12)  # Conical straw hat!
    mb.rod((0.24, 0.18, 0.96), (0.24, 0.36, 1.22), 0.025, STRAW_HAT, 5)
    objs.append(mb.build_mesh("Char_NoodleVendorChef", coll))

    # 3) Char_RadioHermit
    mb = MeshBuilder()
    mb.build_resident(WOOD_DRIFT, TIN_YELLOW, SKIN_DARK, arm_l=(-0.22, 0.12, 0.94))
    mb.box(0.0, -0.20, 1.08, 0.28, 0.18, 0.42, TIRE_BLK)
    mb.rod((0.08, -0.22, 1.28), (0.08, -0.22, 2.08), 0.025, NEON_CYAN, 5)  # Antenna mast!
    objs.append(mb.build_mesh("Char_RadioHermit", coll))

    # 4) Char_VintageScrapDiver
    mb = MeshBuilder()
    mb.build_resident(WOOD_DARK, TIN_RUST, SKIN_LIGHT, arm_r=(0.24, 0.16, 1.02))
    mb.oval(0.0, 0.0, 1.56, 0.21, 0.21, 0.22, BRASS_HELM, n=10, m=5)     # Heavy Brass Dive Helmet!
    mb.box(0.0, 0.20, 1.56, 0.14, 0.05, 0.14, NEON_CYAN)
    objs.append(mb.build_mesh("Char_VintageScrapDiver", coll))

    # 5) Char_HydroponicBotanist
    mb = MeshBuilder()
    mb.build_resident(TIN_BLUE, LEAF_GREEN, SKIN_TAN, arm_r=(0.16, 0.22, 1.0))
    mb.oval(0.0, 0.0, 1.68, 0.32, 0.32, 0.04, STRAW_HAT, n=10, m=3)
    mb.oval(0.16, 0.26, 1.02, 0.12, 0.12, 0.14, TIN_RUST, n=8, m=4)
    mb.oval(0.16, 0.26, 1.22, 0.12, 0.12, 0.14, LEAF_GREEN, n=7, m=3)
    objs.append(mb.build_mesh("Char_HydroponicBotanist", coll))

    # 6) Char_SmugglerFisher
    mb = MeshBuilder()
    mb.build_resident(TIRE_BLK, DRUM_BLUE, SKIN_LIGHT, arm_r=(0.24, 0.20, 1.04))
    mb.oval(0.0, 0.14, 1.44, 0.12, 0.08, 0.14, STRAW_HAT, n=8, m=3)
    mb.oval(0.24, 0.22, 0.90, 0.10, 0.10, 0.14, LANTERN_AMBER, n=7, m=3)
    objs.append(mb.build_mesh("Char_SmugglerFisher", coll))

    # --- ROW 2: 6 FLOATING SHANTYTOWN MODULAR CRAFT & SHOPS ---
    # 7) Boat_PatchworkHouseboat
    mb = MeshBuilder()
    mb.box(0.0, 0.0, 0.28, 3.0, 2.2, 0.48, WOOD_DARK)
    mb.box(0.0, 0.0, 1.02, 2.4, 1.7, 1.10, TIN_TEAL)
    mb.box(-0.2, 0.0, 1.85, 1.7, 1.3, 0.72, TIN_YELLOW)
    mb.box(0.95, 0.0, 1.72, 0.75, 0.95, 0.08, SOLAR_BLUE, tilt_y=radians(-20))
    objs.append(mb.build_mesh("Boat_PatchworkHouseboat", coll))

    # 8) Shop_FloatingNoodleBarge
    mb = MeshBuilder()
    mb.box(0.0, 0.0, 0.26, 2.8, 2.2, 0.44, WOOD_DRIFT)
    mb.box(0.0, -0.35, 1.05, 2.4, 1.15, 1.25, BAMBOO_TAN)
    mb.box(0.0, 0.55, 0.65, 2.2, 0.55, 0.48, APRON_RED)
    mb.box(0.0, 0.20, 1.85, 2.6, 2.0, 0.18, APRON_RED, tilt_x=radians(12))
    mb.box(0.0, 1.15, 1.55, 1.45, 0.12, 0.35, NEON_PINK)
    objs.append(mb.build_mesh("Shop_FloatingNoodleBarge", coll))

    # 9) Shop_SalvageRepairBarge
    mb = MeshBuilder()
    mb.box(0.0, 0.0, 0.26, 3.0, 2.2, 0.48, TIRE_BLK)
    mb.box(-0.65, 0.0, 0.95, 1.45, 1.5, 0.95, TIN_RUST)
    mb.rod((0.75, 0.0, 0.45), (0.75, 0.0, 2.15), 0.09, TIN_YELLOW, 7)
    mb.rod((0.75, 0.0, 2.15), (-0.15, 0.35, 1.95), 0.06, TIN_YELLOW, 6)
    mb.oval(0.85, 0.55, 0.72, 0.28, 0.28, 0.32, DRUM_BLUE, n=8, m=4)
    objs.append(mb.build_mesh("Shop_SalvageRepairBarge", coll))

    # 10) Mod_SuspensionWalkway
    mb = MeshBuilder()
    for px in (-1.1, 0.0, 1.1):
        mb.oval(px, 0.0, 0.14, 0.32, 0.85, 0.22, DRUM_BLUE if px == 0 else APRON_RED, n=8, m=3)
    mb.box(0.0, 0.0, 0.42, 3.0, 1.4, 0.14, WOOD_DRIFT)
    for rx in (-1.2, 1.2):
        mb.rod((rx, -0.62, 0.45), (rx, -0.62, 1.55), 0.05, WOOD_DARK, 5)
    mb.rod((-1.2, -0.62, 1.45), (1.2, -0.62, 1.45), 0.025, TIRE_BLK, 4)
    mb.oval(0.0, -0.62, 1.35, 0.12, 0.12, 0.16, LANTERN_AMBER, n=7, m=3)
    objs.append(mb.build_mesh("Mod_SuspensionWalkway", coll))

    # 11) Mod_SolarRainCisternRaft
    mb = MeshBuilder()
    mb.box(0.0, 0.0, 0.22, 2.6, 2.0, 0.32, WOOD_DRIFT)
    mb.tapered_cyl(-0.65, 0.0, 0.38, 1.45, 0.52, 0.52, TIN_BLUE, segs=10)
    mb.box(0.65, 0.0, 0.85, 1.1, 1.2, 0.10, SOLAR_BLUE, tilt_y=radians(-24))
    mb.rod((0.65, 0.0, 0.38), (0.65, 0.0, 0.82), 0.07, WOOD_DARK, 6)
    objs.append(mb.build_mesh("Mod_SolarRainCisternRaft", coll))

    # 12) Boat_ScavengerOutboardSkiff
    mb = MeshBuilder()
    mb.box(0.0, 0.0, 0.28, 2.4, 1.25, 0.45, WOOD_DRIFT)
    mb.box(-1.25, 0.0, 0.45, 0.32, 0.36, 0.42, TIRE_BLK)
    mb.box(0.45, 0.0, 0.68, 0.85, 0.82, 0.42, LEAF_GREEN)  # Netted salvage crate!
    objs.append(mb.build_mesh("Boat_ScavengerOutboardSkiff", coll))

    for idx, ob in enumerate(objs):
        row = idx // 6
        col = idx % 6
        ob.location = (-8.5 + col * 3.4, 2.8 - row * 5.0, 0.0)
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
                mat = bpy.data.materials.new(f"ShantyCast_Mat_{len(mats)}")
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
    coll = bpy.data.collections.new("ShantytownResidents")
    bpy.context.scene.collection.children.link(coll)

    objs = build_all(coll)
    apply_preview_materials(objs, emissive_hexes=(LANTERN_AMBER, NEON_PINK, NEON_CYAN))

    bpy.ops.export_scene.gltf(
        filepath=str(OUT_DIR / "FloatingShantytown_Residents_Craft.glb"),
        export_format='GLB',
        export_apply=True,
        export_attributes=True,
    )
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_DIR / "FloatingShantytown_Residents_Craft.blend"))
    print("Saved FloatingShantytown_Residents_Craft.blend and .glb cleanly.")


if __name__ == "__main__":
    main()
