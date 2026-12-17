"""
WorldBuilder Asset Generator: Secret Arctic Research Station ("Outpost Zero")
Modular glacial outpost & sub-surface unexplained discovery cavern:
  1. Arctic_Glacier_And_IceCaves   - Carved glacial shelf, translucent glacier-blue ice gorge/caves & frozen alien ship/monolith!
  2. Arctic_ElevatedResearchPods   - Stilt-mounted orange Command Hab, Geodesic Dome, Skybridges, Drill Tower into ice cave & Wind Turbines
"""
from math import cos, sin, pi, tau, radians
from pathlib import Path
import bpy
import bmesh
from mathutils import Vector, Euler

OUT_DIR = Path(r"f:\dev\lowpoly world\WorldBuilder\tools\blender\ArcticStation")

SNOW_WHITE = "eef4fa"
SNOW_SHADOW = "cfdbe8"
ICE_GLACIER = "7ec8e8"
ICE_DEEP = "2d6c94"
ROCK_FROZEN = "3b4552"
POD_ORANGE = "eb641c"
STEEL_DARK = "252b34"
STEEL_GREY = "586675"
GLASS_BLUE = "5e92b5"
TURBINE_WHITE = "f4f7fa"
TANK_YELLOW = "ebb024"
ANOMALY_BLK = "151921"

GLOW_CYAN = "4ef0ff"
GLOW_AMBER = "ffaa2e"
GLOW_VIOLET = "b866ff"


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

    def tapered_cyl(self, cx, cy, z0, z1, r0, r1, col, segs=12):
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

    def oval(self, cx, cy, cz, rx, ry, rz, col, n=12, m=5, tilt_x=0.0, tilt_y=0.0, tilt_z=0.0):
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


def build_glacier_and_ice_caves(coll):
    """Carved polar snow shelf + deep open-cutaway sub-glacial Ice Cavern + Frozen Alien Discovery."""
    mb = MeshBuilder()

    # Sub-glacial Bedrock Ice Floor (Z = -6.5m across full 64x58m extent!)
    mb.box(0.0, 0.0, -6.8, 64.0, 58.0, 1.0, ICE_DEEP)

    # Raised Upper Glacier Shelf (top Z = 0.0) split open in Front/East (Y=-18..+6, X=+2..+22)
    # creating a dramatic Cutaway Ice Cave Gorge straight under the Drill Tower!
    mb.box(-14.5, 0.0, -3.15, 35.0, 58.0, 6.3, SNOW_WHITE)      # West solid glacial shelf
    mb.box(17.5, 19.0, -3.15, 29.0, 20.0, 6.3, SNOW_WHITE)      # North-East glacier shelf
    mb.box(27.0, -10.0, -3.15, 10.0, 38.0, 6.3, SNOW_WHITE)     # Far East glacier ridge

    # Jagged Glacier-Blue Ice Cliffs & Natural Arches framing the Cutaway Cave!
    for ix, iy, sx, sy, sz, rotz in [
        (3.5, 8.5, 3.2, 3.8, 6.0, 18),
        (21.5, 6.5, 3.5, 4.2, 6.0, -22),
        (3.5, -14.0, 2.8, 4.8, 5.8, -12),
        (12.5, 8.8, 4.8, 2.8, 5.4, 8),
    ]:
        mb.box(ix, iy, -3.35, sx, sy, sz, ICE_GLACIER, tilt_z=radians(rotz))
    # Jagged Crystalline Ice Spires & Stalagmites along Cavern rim
    for sx, sy, h in [(5.5, 4.2, 4.2), (18.5, -3.5, 3.8), (7.5, -11.5, 3.5), (17.5, -14.5, 4.5)]:
        mb.tapered_cyl(sx, sy, -6.3, -6.3 + h, 0.95, 0.08, ICE_GLACIER, segs=6)

    # UNEXPLAINED SUB-GLACIAL DISCOVERY INSIDE THE ICE CAVE (X = +12.5, Y = -4.5, Z = -6.3):
    # Half-buried Glowing Obsidian Alien Disk + Monolith Pylon locked under glacier!
    dx, dy, dz = 12.5, -4.5, -6.3
    mb.oval(dx, dy, dz + 1.15, 4.8, 4.8, 0.85, ANOMALY_BLK, n=16, m=5, tilt_y=radians(16))
    mb.oval(dx, dy, dz + 1.45, 2.2, 2.2, 0.55, GLOW_CYAN, n=12, m=4, tilt_y=radians(16))
    mb.box(dx - 2.2, dy + 2.8, dz + 2.4, 0.85, 0.85, 4.8, ANOMALY_BLK)
    mb.box(dx - 2.2, dy + 2.35, dz + 2.6, 0.25, 0.10, 3.8, GLOW_VIOLET)  # Glowing glyph slit!
    # Floodlight Tripods illuminating the excavation inside the Ice Cave
    for lx, ly in [(8.5, -9.5), (17.2, -9.5)]:
        mb.rod((lx, ly, dz), (lx, ly, dz + 2.4), 0.08, TANK_YELLOW, 6)
        mb.oval(lx, ly, dz + 2.55, 0.28, 0.28, 0.22, GLOW_AMBER, n=8, m=3)

    return mb.build_mesh("Arctic_Glacier_And_IceCaves", coll)


def build_elevated_research_pods(coll):
    """Elevated Polar Pods on Steel Stilts, Geodesic Dome, Skybridges & Sub-Glacial Core Drill Rig."""
    mb = MeshBuilder()

    # 1) Main Stilt-Elevated Research Command Hab (X=-14, Y=-4, floor Z=1.8m above snow)
    cx, cy = -14.0, -4.0
    for sx in (-4.8, 0.0, 4.8):
        for sy in (-3.2, 3.2):
            mb.rod((cx + sx, cy + sy, -0.2), (cx + sx, cy + sy, 1.85), 0.24, STEEL_DARK, 7)
    mb.box(cx, cy, 3.45, 11.2, 7.6, 3.2, POD_ORANGE)
    mb.box(cx, cy - 3.82, 3.65, 8.8, 0.16, 1.25, GLASS_BLUE)       # Wide observation window
    mb.box(cx - 2.5, cy + 5.2, 3.45, 1.4, 2.8, 2.4, STEEL_GREY)     # Thermal airlock vestibule
    # Boarding Ramp down to Snow (-14, +9)
    mb.box(cx - 2.5, cy + 8.5, 1.45, 1.8, 4.8, 0.22, STEEL_GREY, tilt_x=radians(-28))

    # 2) Geodesic Bio-Dome Lab Pod (North-West at X=-14, Y=+12)
    gx, gy = -14.0, 12.0
    for k in range(6):
        a = k * tau / 6
        mb.rod((gx + 3.6 * cos(a), gy + 3.6 * sin(a), -0.2), (gx + 3.6 * cos(a), gy + 3.6 * sin(a), 1.8), 0.20, STEEL_DARK, 6)
    mb.tapered_cyl(gx, gy, 1.75, 2.45, 4.4, 4.4, STEEL_DARK, segs=12)
    mb.oval(gx, gy, 2.45, 4.1, 4.1, 3.2, GLASS_BLUE, n=12, m=6)
    # Glowing Hydroponic Cryo Core glowing inside dome!
    mb.tapered_cyl(gx, gy, 2.45, 4.1, 1.15, 1.15, GLOW_CYAN, segs=10)
    # Elevated Heated Skybridge linking Command Hab -> Bio-Dome
    mb.box(-14.0, 4.0, 3.2, 2.2, 8.6, 2.2, POD_ORANGE)

    # 3) Core Drilling Tower & Sub-Glacial Skybridge spanning straight out over the Ice Cave! (X=+12.5, Y=-4.5)
    # Elevated Bridge from Command Hab (-8.4, -4) -> Drill Rig Platform (+12.5, -4.5) anchored on tall cave piers!
    # Elevated Bridge from Command Hab (-8.4, -4) flush onto Drill Rig Platform (+9.6)
    mb.box(0.5, -4.2, 3.2, 18.6, 2.0, 1.9, POD_ORANGE)
    mb.box(12.5, -4.5, 2.6, 6.2, 6.2, 1.2, STEEL_GREY)              # Drill Gantry Deck directly above Ice Cave!
    for ax, ay in [(-2.6, -2.6), (2.6, -2.6), (2.6, 2.6), (-2.6, 2.6)]:
        mb.rod((12.5 + ax, -4.5 + ay, -6.3), (12.5 + ax, -4.5 + ay, 2.2), 0.22, STEEL_DARK, 7)
    # Derrick Frame + Active Cryo Drill Stem boring down into Anomaly below!
    mb.box(12.5, -4.5, 6.2, 2.8, 2.8, 6.0, TANK_YELLOW)
    mb.rod((12.5, -4.5, -4.8), (12.5, -4.5, 8.8), 0.28, GLOW_AMBER, 8)

    # 4) Two Wind Turbines, Fuel Tanks & Orange Polar Helipad on West Apron!
    for wx, wy in [(-26.0, 16.0), (-26.0, -14.0)]:
        mb.tapered_cyl(wx, wy, -0.2, 9.8, 0.42, 0.22, TURBINE_WHITE, segs=10)
        mb.box(wx, wy - 0.45, 9.9, 0.65, 1.35, 0.65, POD_ORANGE)
        for bi in range(3):
            ba = bi * tau / 3 + radians(25)
            mb.rod((wx, wy - 1.1, 9.9), (wx + 3.2 * cos(ba), wy - 1.1, 9.9 + 3.2 * sin(ba)), 0.12, TURBINE_WHITE, 5)
    mb.tapered_cyl(-24.0, 3.0, -0.1, 0.35, 4.2, 4.2, POD_ORANGE, segs=12)  # Polar Helipad

    return mb.build_mesh("Arctic_ElevatedResearchPods", coll)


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
                mat = bpy.data.materials.new(f"Arctic_Mat_{len(mats)}")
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
    coll = bpy.data.collections.new("ArcticStation")
    bpy.context.scene.collection.children.link(coll)

    objs = [build_glacier_and_ice_caves(coll), build_elevated_research_pods(coll)]
    apply_preview_materials(objs, emissive_hexes=(GLOW_CYAN, GLOW_AMBER, GLOW_VIOLET))

    bpy.ops.export_scene.gltf(
        filepath=str(OUT_DIR / "ArcticStation_Base_And_IceCaves.glb"),
        export_format='GLB',
        export_apply=True,
        export_attributes=True,
    )
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_DIR / "ArcticStation_Base_And_IceCaves.blend"))
    print("Saved ArcticStation_Base_And_IceCaves.blend and .glb cleanly.")


if __name__ == "__main__":
    main()
