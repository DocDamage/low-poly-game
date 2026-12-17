"""
WorldBuilder Asset Generator: Floating Shantytown ("Tidewater Drift")
Connected maritime shantytown village on the water:
  1. Shantytown_WaterAndWalkways  - Lagoon bay, barrel-pontoon piers, arched rope walkways & festoon string-light cables
  2. Shantytown_ConnectedHouseboats - 6 colorful patchwork multi-story houseboats w/ gardens, solar roofs & wind turbines
  3. Shantytown_FloatingShops     - Floating Noodle Barge, Scrap & Salvage Crane Boat, Greenhouse Dome Boat & Tiki Radio Shack
"""
from math import cos, sin, pi, tau, radians
from pathlib import Path
import bpy
import bmesh
from mathutils import Vector, Euler

OUT_DIR = Path(r"f:\dev\lowpoly world\WorldBuilder\tools\blender\FloatingShantytown")

WATER_LAGOON = "216e8a"
WOOD_DRIFT = "7d5839"
WOOD_DARK = "4c3623"
TIN_RUST = "b85c3a"
TIN_TEAL = "3f8e94"
TIN_YELLOW = "e0ae2b"
TIN_BLUE = "3c6fa6"
TIN_RED = "c4382c"
STEEL_DARK = "262a30"
CONT_GREEN = "427a4e"
DRUM_RED = "c4382c"
DRUM_BLUE = "2b5f9e"
TIRE_BLK = "1e2229"
BAMBOO_TAN = "c9a86a"
GLASS_GREEN = "68ab8a"
SOLAR_BLUE = "204894"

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


def build_water_and_walkways(coll):
    """Lagoon water slab + connected barrel-drum pier spine + arched bridges + overhead festoon lights."""
    mb = MeshBuilder()

    # Lagoon Bay Slab (60 x 52m, surface Z = 0.0)
    mb.box(0.0, 0.0, -0.35, 60.0, 52.0, 0.70, WATER_LAGOON)

    # Central Floating Main Walkways & Cross Piers (distinct heights eliminate coplanar Z-fighting!)
    mb.box(0.0, 0.0, 0.26, 36.0, 2.6, 0.28, WOOD_DRIFT)        # Main East-West Boardwalk Spine
    mb.box(0.0, 0.0, 0.24, 2.6, 32.0, 0.28, WOOD_DRIFT)        # Main North-South Cross Spine
    # Buoyant Red & Blue Oil-Drum Pontoons & Timber Pilings under walkway joints
    for px in range(-16, 18, 4):
        for dy in (-1.0, 1.0):
            mb.oval(px, dy, 0.05, 0.42, 0.42, 0.35, DRUM_RED if px % 8 == 0 else DRUM_BLUE, n=8, m=4)
    for py in range(-14, 16, 4):
        for dx in (-1.0, 1.0):
            mb.oval(dx, py, 0.05, 0.42, 0.42, 0.35, DRUM_BLUE if py % 8 == 0 else DRUM_RED, n=8, m=4)

    # Four Arched Suspension Footbridges linking inner quad canals!
    for bx, by, rz in [(-8.0, 7.5, 0.0), (8.0, 7.5, 0.0), (-8.0, -7.5, 0.0), (8.0, -7.5, 0.0)]:
        mb.box(bx, by, 0.45, 7.5, 1.6, 0.22, WOOD_DARK, tilt_z=radians(rz))
        for rx in (-3.5, 3.5):
            mb.rod((bx + rx, by - 0.7, 0.45), (bx + rx, by - 0.7, 1.55), 0.07, WOOD_DARK, 5)
            mb.rod((bx + rx, by + 0.7, 0.45), (bx + rx, by + 0.7, 1.55), 0.07, WOOD_DARK, 5)

    # String-Light Poles + Overhead Festoon Lantern Lines crossing main canal!
    poles = [(-14, 1.3), (-4, 1.3), (4, 1.3), (14, 1.3), (-14, -1.3), (-4, -1.3), (4, -1.3), (14, -1.3)]
    for lx, ly in poles:
        mb.rod((lx, ly, 0.3), (lx, ly, 3.8), 0.08, WOOD_DARK, 6)
    for x0, x1 in [(-14, -4), (-4, 4), (4, 14)]:
        mb.rod((x0, 1.3, 3.65), (x1, -1.3, 3.65), 0.025, TIRE_BLK, 4)
        mb.oval((x0 + x1) * 0.5, 0.0, 3.52, 0.16, 0.16, 0.22, LANTERN_AMBER, n=7, m=3)

    return mb.build_mesh("Shantytown_WaterAndWalkways", coll)


def build_connected_houseboats(coll):
    """6 Colorful Multi-Story Patchwork Houseboats moored cleanly to the central boardwalk."""
    mb = MeshBuilder()
    boats = [
        (-11.5, 11.5, TIN_TEAL, CONT_GREEN, True),
        (11.5, 11.5, TIN_YELLOW, TIN_RUST, False),
        (-11.5, -11.5, TIN_BLUE, BAMBOO_TAN, True),
        (11.5, -11.5, TIN_RUST, TIN_TEAL, False),
        (-18.5, 3.5, CONT_GREEN, TIN_YELLOW, False),
        (18.5, -3.5, TIN_TEAL, TIN_BLUE, True),
    ]
    for bx, by, c1, c2, has_turbine in boats:
        # Barge Hull + Tyre Fenders along gunwale!
        mb.box(bx, by, 0.35, 7.6, 5.2, 0.95, WOOD_DARK)
        for fx in (-3.2, 0.0, 3.2):
            mb.oval(bx + fx, by - 2.65, 0.45, 0.32, 0.16, 0.32, TIRE_BLK, n=8, m=3)
        # Main Cabin + Offset Shipping Container 2nd Story Loft!
        mb.box(bx, by, 1.85, 6.2, 4.0, 2.2, c1)
        mb.box(bx - 0.6, by + 0.2, 3.45, 4.4, 2.8, 1.6, c2, tilt_z=radians(4))
        mb.box(bx - 0.6, by + 0.2, 4.35, 4.8, 3.1, 0.18, TIN_RUST, tilt_x=radians(6), tilt_z=radians(4))
        # Rooftop Solar Collector Panel + Warm Lantern
        mb.box(bx + 1.8, by - 0.6, 3.1, 1.6, 1.1, 0.10, SOLAR_BLUE, tilt_y=radians(-22))
        mb.oval(bx - 2.5, by - 2.05, 1.95, 0.18, 0.18, 0.24, LANTERN_AMBER, n=7, m=3)
        if has_turbine:
            mb.rod((bx + 2.4, by + 1.2, 2.9), (bx + 2.4, by + 1.2, 5.4), 0.08, WOOD_DRIFT, 6)
            for bi in range(3):
                a = bi * tau / 3
                mb.rod((bx + 2.4, by + 1.2, 5.4), (bx + 2.4 + 0.95 * cos(a), by + 1.2, 5.4 + 0.95 * sin(a)), 0.06, BAMBOO_TAN, 5)

    return mb.build_mesh("Shantytown_ConnectedHouseboats", coll)


def build_floating_shops(coll):
    """4 Floating Shops: Noodle & Lantern Barge, Scrap Crane Boat, Greenhouse Barge, Tiki Radio Shack."""
    mb = MeshBuilder()

    # 1) Floating Noodle & Lantern Barge (North at X=-4.5, Y=12.5)
    nx, ny = -4.5, 12.5
    mb.box(nx, ny, 0.35, 7.2, 5.0, 0.90, WOOD_DRIFT)
    mb.box(nx, ny + 0.6, 1.75, 5.8, 2.8, 2.0, BAMBOO_TAN)
    mb.box(nx, ny - 0.8, 1.05, 5.2, 0.85, 0.65, DRUM_RED)         # Noodle serving counter
    mb.box(nx, ny + 0.2, 2.95, 6.4, 4.4, 0.24, TIN_RED if False else DRUM_RED, tilt_x=radians(10))
    mb.box(nx, ny - 1.9, 2.55, 2.8, 0.18, 0.65, NEON_PINK)        # Glowing Noodle sign!
    for lx in (-2.2, 0.0, 2.2):
        mb.oval(nx + lx, ny - 1.85, 2.2, 0.18, 0.18, 0.25, LANTERN_AMBER, n=7, m=3)

    # 2) Scrap & Salvage Crane Boat (East at X=18.5, Y=6.5)
    sx, sy = 18.5, 6.5
    mb.box(sx, sy, 0.35, 7.4, 5.2, 0.95, STEEL_DARK if False else TIRE_BLK)
    mb.box(sx - 1.4, sy, 1.55, 3.2, 3.4, 1.8, TIN_RUST)
    mb.rod((sx + 1.5, sy, 0.8), (sx + 1.5, sy, 4.2), 0.18, TIN_YELLOW, 7)  # Salvage Crane Post
    mb.rod((sx + 1.5, sy, 4.2), (sx - 0.8, sy - 1.4, 3.8), 0.12, TIN_YELLOW, 6)
    mb.box(sx + 1.8, sy - 1.4, 1.15, 1.2, 1.2, 1.2, DRUM_BLUE)     # Salvage scrap drums

    # 3) Aqua-Botanical Greenhouse Dome Boat (South at X=-4.5, Y=-12.5)
    gx, gy = -4.5, -12.5
    mb.box(gx, gy, 0.35, 7.0, 5.4, 0.90, WOOD_DRIFT)
    mb.oval(gx, gy, 1.15, 2.6, 2.2, 2.2, GLASS_GREEN, n=12, m=5)
    mb.box(gx, gy, 1.25, 3.2, 2.2, 0.65, CONT_GREEN)

    # 4) Tidewater Tiki Radio Shack (South-East X=+4.5, Y=-12.5)
    tx, ty = 4.5, -12.5
    mb.box(tx, ty, 0.35, 6.4, 4.8, 0.90, WOOD_DRIFT)
    mb.box(tx, ty, 1.65, 4.8, 3.6, 1.9, BAMBOO_TAN)
    mb.box(tx, ty, 2.85, 5.4, 4.2, 0.45, TIN_TEAL)
    mb.rod((tx, ty, 3.0), (tx, ty, 7.2), 0.10, TIN_YELLOW, 7)      # Tall Radio Mast
    mb.oval(tx, ty, 7.35, 0.22, 0.22, 0.22, NEON_CYAN, n=8, m=3)

    return mb.build_mesh("Shantytown_FloatingShops", coll)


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
                mat = bpy.data.materials.new(f"Shanty_Mat_{len(mats)}")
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
    coll = bpy.data.collections.new("FloatingShantytown")
    bpy.context.scene.collection.children.link(coll)

    objs = [build_water_and_walkways(coll), build_connected_houseboats(coll), build_floating_shops(coll)]
    apply_preview_materials(objs, emissive_hexes=(LANTERN_AMBER, NEON_PINK, NEON_CYAN))

    bpy.ops.export_scene.gltf(
        filepath=str(OUT_DIR / "FloatingShantytown_District.glb"),
        export_format='GLB',
        export_apply=True,
        export_attributes=True,
    )
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_DIR / "FloatingShantytown_District.blend"))
    print("Saved FloatingShantytown_District.blend and .glb cleanly.")


if __name__ == "__main__":
    main()
