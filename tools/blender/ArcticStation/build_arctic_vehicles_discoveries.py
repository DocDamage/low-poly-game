"""
WorldBuilder Asset Generator: Arctic Tracked Vehicles, Field Gear, Crew & Unexplained Discoveries (12 Assets)
  Row 1 (Tracked Polar Vehicles, Equipment & Explorers):
    1. Veh_TrackedSnowcat_Orange - Dual tank treads, snowplow blade, crane bed & insulated cab
    2. Veh_TrackedIceDrillRig    - Tracked lattice core-drill derrick w/ sample barrel
    3. Veh_TwinTrackPolarScout   - Compact tracked polar recon buggy w/ roof radar dish
    4. Equip_CryoCoreSampleSkid  - Towed sled carrying glowing cyan ice-core tubes
    5. Char_Arctic_Glaciologist  - Fur-trimmed orange parka scientist w/ core auger
    6. Char_Arctic_Anomalist     - Sub-zero yellow bio-suit specialist w/ anomaly EMF scanner
  Row 2 (6 Unexplained Sub-Glacial Discoveries):
    7. Disc_FrozenAlienMonolith  - Obsidian runic obelisk glowing cyan in jagged ice spires
    8. Disc_SubglacialBioSphere  - Ancient creature silhouette frozen inside glowing amber crystal
    9. Disc_BuriedCraftWing      - Half-excavated metallic saucer edge jutting out of blue glacier ice
   10. Disc_MagneticAnomalyPylon - Levitating octahedron crystal tethered over ice emitter by beam rays
   11. Disc_GlowingMeteorCrater  - Impact crystal crater glowing chartreuse in melted ice rim
   12. Disc_FrozenSignalBeacon   - Metallic alien probe tripod transmitting pulsing cyan rings
"""
from math import cos, sin, pi, tau, radians
from pathlib import Path
import bpy
import bmesh
from mathutils import Vector, Euler

OUT_DIR = Path(r"f:\dev\lowpoly world\WorldBuilder\tools\blender\ArcticStation")

SNOW_WHITE = "edf4fa"
ICE_GLACIER = "7ec8e8"
POD_ORANGE = "eb641c"
DRILL_YELLOW = "ebb024"
STEEL_DARK = "232830"
STEEL_GREY = "586675"
GLASS_BLUE = "5c8eb2"
TREAD_DARK = "181b21"
ANOMALY_BLK = "151921"
FUR_BROWN = "6e4a32"
SKIN_LIGHT = "f2c6a0"
EYE_BLACK = "0d0f14"

GLOW_CYAN = "4ef0ff"
GLOW_AMBER = "ffaa2e"
GLOW_VIOLET = "b866ff"
GLOW_LIME = "6eff6e"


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

    def oval(self, cx, cy, cz, rx, ry, rz, col, n=10, m=4, tilt_y=0.0, tilt_z=0.0):
        rot = Euler((0.0, tilt_y, tilt_z), 'XYZ').to_matrix()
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

    def build_parka_char(self, parka_c, hood_c, hand_tool_fn):
        for sx in (-0.11, 0.11):
            self.box(sx, 0.03, 0.06, 0.13, 0.24, 0.12, STEEL_DARK)
            self.rod((sx, 0.0, 0.12), (sx, 0.0, 0.72), 0.085, parka_c, 7)
        self.oval(0.0, 0.0, 1.02, 0.24, 0.18, 0.36, parka_c, n=10, m=5)
        self.rod((-0.22, 0.0, 1.24), (-0.22, 0.10, 0.90), 0.065, parka_c, 7)
        self.rod((0.22, 0.0, 1.24), (0.24, 0.18, 0.98), 0.065, parka_c, 7)
        self.oval(0.0, 0.0, 1.56, 0.18, 0.19, 0.19, hood_c, n=10, m=5)
        self.box(0.0, 0.16, 1.58, 0.18, 0.06, 0.08, GLOW_AMBER)  # Ski/polar visor!
        hand_tool_fn(self)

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

    # --- ROW 1: TRACKED VEHICLES, FIELD GEAR & EXPLORERS ---
    # 1) Veh_TrackedSnowcat_Orange (Wide tank treads + plow blade + cab + cargo crane)
    mb = MeshBuilder()
    for tx in (-0.95, 0.95):
        mb.box(tx, 0.0, 0.34, 0.48, 2.8, 0.56, TREAD_DARK)
    mb.box(0.0, 0.45, 1.05, 1.85, 1.35, 1.05, POD_ORANGE)
    mb.box(0.0, 1.15, 1.18, 1.55, 0.08, 0.48, GLASS_BLUE)
    mb.box(0.0, -0.75, 0.85, 1.85, 1.35, 0.48, STEEL_GREY)
    mb.box(0.0, 1.58, 0.38, 2.25, 0.24, 0.62, DRILL_YELLOW)  # Snowplow blade!
    objs.append(mb.build_mesh("Veh_TrackedSnowcat_Orange", coll))

    # 2) Veh_TrackedIceDrillRig
    mb = MeshBuilder()
    for tx in (-0.85, 0.85):
        mb.box(tx, 0.0, 0.30, 0.42, 2.5, 0.50, TREAD_DARK)
    mb.box(0.0, 0.0, 0.72, 1.75, 2.2, 0.42, DRILL_YELLOW)
    mb.box(0.0, 0.65, 1.25, 1.45, 0.85, 0.72, STEEL_DARK)
    mb.box(0.0, -0.65, 1.95, 0.72, 0.72, 2.35, DRILL_YELLOW)
    mb.tapered_cyl(0.0, -0.65, 0.30, 2.85, 0.16, 0.08, STEEL_GREY, segs=8)
    objs.append(mb.build_mesh("Veh_TrackedIceDrillRig", coll))

    # 3) Veh_TwinTrackPolarScout
    mb = MeshBuilder()
    for tx in (-0.75, 0.75):
        mb.box(tx, 0.0, 0.28, 0.38, 2.2, 0.46, TREAD_DARK)
    mb.box(0.0, 0.0, 0.82, 1.45, 1.95, 0.72, SNOW_WHITE)
    mb.box(0.0, 0.35, 1.05, 1.25, 0.75, 0.45, GLASS_BLUE)
    mb.rod((0.0, -0.45, 1.18), (0.0, -0.45, 1.78), 0.05, STEEL_GREY, 6)
    mb.oval(0.0, -0.35, 1.85, 0.35, 0.14, 0.35, POD_ORANGE, n=8, m=4)
    objs.append(mb.build_mesh("Veh_TwinTrackPolarScout", coll))

    # 4) Equip_CryoCoreSampleSkid
    mb = MeshBuilder()
    for sx in (-0.65, 0.65):
        mb.box(sx, 0.0, 0.08, 0.14, 2.2, 0.12, STEEL_DARK)
    mb.box(0.0, 0.0, 0.24, 1.55, 2.0, 0.18, POD_ORANGE)
    for cz, cx in [(0.52, -0.35), (0.52, 0.35), (0.86, 0.0)]:
        mb.tapered_cyl(cx, -0.3, cz, cz + 0.26, 0.16, 0.16, GLOW_CYAN, segs=8)
    mb.box(0.0, 0.65, 0.58, 0.95, 0.55, 0.52, DRILL_YELLOW)
    objs.append(mb.build_mesh("Equip_CryoCoreSampleSkid", coll))

    # 5) Char_Arctic_Glaciologist
    mb = MeshBuilder()
    mb.build_parka_char(POD_ORANGE, FUR_BROWN, lambda m: m.tapered_cyl(0.24, 0.22, 0.25, 1.25, 0.04, 0.04, STEEL_GREY, 6))
    objs.append(mb.build_mesh("Char_Arctic_Glaciologist", coll))

    # 6) Char_Arctic_Anomalist
    mb = MeshBuilder()
    mb.build_parka_char(DRILL_YELLOW, DRILL_YELLOW, lambda m: m.box(0.24, 0.28, 1.0, 0.12, 0.24, 0.12, GLOW_LIME))
    objs.append(mb.build_mesh("Char_Arctic_Anomalist", coll))

    # --- ROW 2: 6 UNEXPLAINED SUB-GLACIAL DISCOVERIES ---
    # 7) Disc_FrozenAlienMonolith
    mb = MeshBuilder()
    mb.oval(0.0, 0.0, 0.14, 1.35, 1.25, 0.20, SNOW_WHITE, n=12, m=4)
    mb.box(0.0, 0.0, 1.25, 0.58, 0.58, 2.35, ANOMALY_BLK, tilt_z=radians(15))
    mb.box(0.0, 0.28, 1.35, 0.16, 0.08, 1.85, GLOW_CYAN)
    for ix, iy, h in [(-0.65, 0.35, 1.2), (0.65, -0.35, 1.1)]:
        mb.tapered_cyl(ix, iy, 0.18, 0.18 + h, 0.32, 0.06, ICE_GLACIER, segs=6)
    objs.append(mb.build_mesh("Disc_FrozenAlienMonolith", coll))

    # 8) Disc_SubglacialBioSphere (Frozen creature glowing inside crystal ice!)
    mb = MeshBuilder()
    mb.oval(0.0, 0.0, 0.14, 1.35, 1.25, 0.20, ICE_GLACIER, n=12, m=4)
    mb.tapered_cyl(0.0, 0.0, 0.20, 2.15, 0.72, 0.42, GLOW_AMBER, segs=7)
    mb.oval(0.0, 0.0, 1.25, 0.28, 0.24, 0.55, ANOMALY_BLK, n=8, m=4)
    objs.append(mb.build_mesh("Disc_SubglacialBioSphere", coll))

    # 9) Disc_BuriedCraftWing (Tilted metallic craft edge sticking out of blue ice!)
    mb = MeshBuilder()
    mb.oval(0.0, 0.0, 0.14, 1.45, 1.35, 0.22, ICE_GLACIER, n=12, m=4)
    mb.oval(0.0, 0.0, 0.75, 1.25, 1.15, 0.32, STEEL_DARK, n=12, m=4, tilt_y=radians(32))
    mb.oval(0.0, 0.0, 0.95, 0.52, 0.52, 0.18, GLOW_CYAN, n=10, m=3, tilt_y=radians(32))
    objs.append(mb.build_mesh("Disc_BuriedCraftWing", coll))

    # 10) Disc_MagneticAnomalyPylon (Floating violet shard tethered by emitter beams!)
    mb = MeshBuilder()
    mb.tapered_cyl(0.0, 0.0, 0.0, 0.28, 1.05, 0.95, STEEL_DARK, segs=12)
    for k in range(3):
        a = k * tau / 3
        mb.rod((0.72 * cos(a), 0.72 * sin(a), 0.28), (0.0, 0.0, 1.45), 0.035, GLOW_CYAN, 5)
    mb.oval(0.0, 0.0, 1.45, 0.35, 0.35, 0.52, GLOW_VIOLET, n=6, m=3)
    objs.append(mb.build_mesh("Disc_MagneticAnomalyPylon", coll))

    # 11) Disc_GlowingMeteorCrater
    mb = MeshBuilder()
    mb.oval(0.0, 0.0, 0.16, 1.35, 1.35, 0.22, SNOW_WHITE, n=12, m=4)
    mb.oval(0.0, 0.0, 0.24, 0.85, 0.85, 0.12, ICE_GLACIER, n=10, m=3)
    mb.oval(0.0, 0.0, 0.45, 0.36, 0.32, 0.34, GLOW_LIME, n=7, m=3)
    objs.append(mb.build_mesh("Disc_GlowingMeteorCrater", coll))

    # 12) Disc_FrozenSignalBeacon
    mb = MeshBuilder()
    mb.oval(0.0, 0.0, 0.14, 1.25, 1.25, 0.18, ICE_GLACIER, n=10, m=4)
    for k in range(3):
        a = k * tau / 3
        mb.rod((0.68 * cos(a), 0.68 * sin(a), 0.20), (0.0, 0.0, 1.45), 0.06, STEEL_GREY, 6)
    mb.tapered_cyl(0.0, 0.0, 1.45, 1.95, 0.28, 0.12, ANOMALY_BLK, segs=8)
    mb.oval(0.0, 0.0, 2.05, 0.22, 0.22, 0.22, GLOW_CYAN, n=8, m=4)
    objs.append(mb.build_mesh("Disc_FrozenSignalBeacon", coll))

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
                mat = bpy.data.materials.new(f"ArcticDet_Mat_{len(mats)}")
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
    coll = bpy.data.collections.new("ArcticDetails")
    bpy.context.scene.collection.children.link(coll)

    objs = build_all(coll)
    apply_preview_materials(objs, emissive_hexes=(GLOW_CYAN, GLOW_AMBER, GLOW_VIOLET, GLOW_LIME))

    bpy.ops.export_scene.gltf(
        filepath=str(OUT_DIR / "ArcticStation_Vehicles_Discoveries.glb"),
        export_format='GLB',
        export_apply=True,
        export_attributes=True,
    )
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_DIR / "ArcticStation_Vehicles_Discoveries.blend"))
    print("Saved ArcticStation_Vehicles_Discoveries.blend and .glb cleanly.")


if __name__ == "__main__":
    main()
