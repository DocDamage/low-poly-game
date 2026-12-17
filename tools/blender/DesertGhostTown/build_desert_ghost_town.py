"""
WorldBuilder Asset Generator: Desert Ghost Town ("Redbone Gulch")
Abandoned Wild West town, canyon gold mine, historic steam railroad & supernatural sightings:
  1. GhostTown_StreetAndSaloons  - Red canyon desert flat, saguaro cacti, weathered boardwalks, Saloon, Sheriff Jail, Undertaker & Boot Hill
  2. GhostTown_GoldMineAndRailroad - Craggy red cliff w/ timber Mine Portal, headframe derrick, ore chute, Timber Trestle Bridge & Haunted Steam Train
"""
from math import cos, sin, pi, tau, radians
from pathlib import Path
import bpy
import bmesh
from mathutils import Vector, Euler

OUT_DIR = Path(r"f:\dev\lowpoly world\WorldBuilder\tools\blender\DesertGhostTown")

DESERT_DUST = "d49b6b"
MESA_RED = "9e4a32"
MESA_DARK = "753322"
WOOD_WEATH = "6b5342"
WOOD_DARK = "423226"
TIMBER_TAN = "8f6d4e"
CACTUS_GREEN = "46783d"
IRON_RUST = "4a3630"
STEEL_DARK = "262a30"
GOLD_ORE = "e8b824"
BRASS_BELL = "d9a236"

GHOST_TEAL = "4ef5d6"
GHOST_GREEN = "6eff88"
LANTERN_AMBER = "ffaa2e"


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


def build_street_and_saloons(coll):
    """Dusty ghost main street, crooked boardwalks, Last Chance Saloon, Sheriff Jail, Undertaker & Boot Hill."""
    mb = MeshBuilder()

    # Sun-baked Red Canyon Valley Floor (68 x 58m, top Z = 0.0)
    mb.box(0.0, 0.0, -0.35, 68.0, 58.0, 0.70, DESERT_DUST)
    # Main Dusty Roadway
    mb.box(0.0, -4.0, 0.02, 56.0, 7.5, 0.06, TIMBER_TAN)

    # 1) LAST CHANCE SALOON (2-Story crooked boardwalk facade, X=-12, Y=+4.2, facing -Y!)
    sx, sy = -12.0, 4.2
    mb.box(sx, sy - 3.6, 0.16, 10.2, 2.2, 0.32, TIMBER_TAN)     # Boardwalk porch
    mb.box(sx, sy, 2.35, 9.2, 6.2, 4.4, WOOD_WEATH)             # Main timber body
    mb.box(sx, sy - 3.12, 3.25, 9.6, 0.35, 6.2, WOOD_DARK, tilt_y=radians(2.5))  # Crooked False Front!
    mb.box(sx, sy - 3.25, 4.85, 6.8, 0.22, 1.05, TIMBER_TAN, tilt_y=radians(2.5))  # Hanging signboard
    # Swinging Batwing Half-Doors + Balcony Porch Columns
    for bx in (-0.55, 0.55):
        mb.box(sx + bx, sy - 3.18, 1.25, 0.75, 0.12, 1.05, TIMBER_TAN, tilt_z=radians(22 * (1 if bx > 0 else -1)))
    for px in (-4.0, -1.6, 1.6, 4.0):
        mb.rod((sx + px, sy - 4.4, 0.32), (sx + px, sy - 4.4, 3.0), 0.10, WOOD_DARK, 6)
    mb.box(sx, sy - 3.9, 2.95, 9.4, 1.8, 0.20, TIMBER_TAN)      # Upper balcony deck
    # Supernatural Glowing Green Player Piano visible out front porch / doorway!
    mb.box(sx - 2.6, sy - 3.6, 0.95, 1.45, 0.65, 1.25, WOOD_DARK)
    mb.oval(sx - 2.6, sy - 3.6, 1.85, 0.35, 0.35, 0.45, GHOST_GREEN, n=8, m=4)  # Haunting piano wisp!

    # 2) ABANDONED SHERIFF & BARRED JAIL CELL (X=+1.5, Y=+4.2)
    shx, shy = 1.5, 4.2
    mb.box(shx, shy - 3.2, 0.16, 7.6, 1.8, 0.32, TIMBER_TAN)
    mb.box(shx, shy, 1.85, 6.8, 5.2, 3.4, WOOD_WEATH)
    mb.box(shx, shy - 2.62, 2.55, 7.2, 0.30, 4.6, WOOD_DARK, tilt_y=radians(-2.0))
    mb.box(shx + 1.8, shy - 2.55, 1.65, 1.6, 0.22, 1.6, STEEL_DARK)  # Barred Jail window!

    # 3) UNDERTAKER CABIN & BOOT HILL GRAVEYARD (South-West X=-14, Y=-14)
    ux, uy = -14.0, -14.0
    mb.box(ux, uy, 1.75, 5.8, 4.8, 3.2, WOOD_DARK, tilt_z=radians(-12))
    mb.box(ux + 2.4, uy - 2.8, 0.35, 1.85, 0.85, 0.45, WOOD_WEATH, tilt_z=radians(15))  # Pine Coffin!
    # Crooked Graveyard Crosses + Rising Spectral Teals!
    for gx, gy, tl in [(-20, -16, 8), (-22, -13, -12), (-18, -19, 14), (-23, -18, -6)]:
        mb.box(gx, gy, 0.72, 0.14, 0.14, 1.45, WOOD_DARK, tilt_y=radians(tl))
        mb.box(gx, gy, 1.05, 0.75, 0.12, 0.14, WOOD_DARK, tilt_y=radians(tl))
        mb.oval(gx, gy, 0.35, 0.22, 0.22, 0.35, GHOST_TEAL, n=7, m=3)

    # 4) Derelict Wooden Windmill Water Tower + Saguaro Cacti around Gulch!
    wx, wy = -23.0, 2.0
    for lx, ly in [(-0.85, -0.85), (0.85, -0.85), (0.85, 0.85), (-0.85, 0.85)]:
        mb.rod((wx + lx, wy + ly, 0.0), (wx + lx * 0.55, wy + ly * 0.55, 5.6), 0.12, TIMBER_TAN, 6)
    mb.tapered_cyl(wx, wy, 5.4, 7.8, 1.45, 1.45, WOOD_WEATH, segs=12)
    mb.tapered_cyl(wx, wy, 7.8, 8.8, 1.55, 0.12, IRON_RUST, segs=12)
    for cx, cy, h in [(-26, -6, 3.2), (24, -14, 3.6), (12, -18, 2.8), (-6, -18, 3.0)]:
        mb.tapered_cyl(cx, cy, 0.0, h, 0.24, 0.20, CACTUS_GREEN, segs=8)
        mb.rod((cx + 0.2, cy, h * 0.55), (cx + 0.65, cy, h * 0.82), 0.14, CACTUS_GREEN, 6)

    return mb.build_mesh("GhostTown_StreetAndSaloons", coll)


def build_gold_mine_and_railroad(coll):
    """Craggy Terracotta Mine Cliff, Shaft Portal, Headframe, Ore Carts, Historic Trestle & Haunted Steam Train."""
    mb = MeshBuilder()

    # 1) Craggy Red-Rock Butte Cliff on East Side (X=+18..+30, Y=+6..+24)
    mb.box(22.0, 14.0, 5.5, 16.0, 18.0, 11.0, MESA_RED)
    mb.oval(24.0, 18.0, 10.5, 7.2, 6.5, 3.5, MESA_DARK, n=10, m=4)

    # Timbered GOLD MINE TUNNEL PORTAL cutting cleanly out toward West (-X -> X=+13.5, Y=+12)!
    mb.box(13.8, 12.0, 1.8, 1.4, 3.6, 3.6, STEEL_DARK)          # Dark mine cavern interior opening
    for py in (10.1, 13.9):
        mb.box(13.4, py, 1.85, 0.45, 0.45, 3.7, WOOD_DARK)
    mb.box(13.4, 12.0, 3.75, 0.65, 4.4, 0.45, TIMBER_TAN)       # Heavy mine lintel timber
    # Tall Wooden Headframe Gallows Derrick beside Mine Mouth (X=+11.5, Y=+17.5)
    for hx, hy in [(-1.2, -1.2), (1.2, -1.2), (1.2, 1.2), (-1.2, 1.2)]:
        mb.rod((11.5 + hx, 17.5 + hy, 0.0), (11.5 + hx * 0.45, 17.5 + hy * 0.45, 9.2), 0.16, TIMBER_TAN, 6)
    mb.oval(11.5, 17.5, 9.3, 0.95, 0.25, 0.95, IRON_RUST, n=10, m=3)  # Winding sheave wheel!
    # Ore Cart Track + Derelict Ore Cart Spilling Glowing Cursed Gold!
    mb.box(9.5, 12.0, 0.10, 9.5, 1.4, 0.14, IRON_RUST)
    mb.box(7.5, 12.0, 0.65, 1.65, 1.15, 0.85, STEEL_DARK)
    mb.oval(7.5, 12.0, 1.15, 0.62, 0.45, 0.28, GOLD_ORE, n=8, m=4)
    mb.oval(7.5, 12.0, 1.65, 0.35, 0.35, 0.42, GHOST_TEAL, n=8, m=3)  # Spectral ore mist!

    # 2) HISTORIC TIMBER RAILROAD TRESTLE & DERELICT 1880s STEAM TRAIN (curving across North Y=+20..+24!)
    tx0, tx1, ty = -30.0, 14.0, 21.5
    mb.box((tx0 + tx1) * 0.5, ty, 3.65, tx1 - tx0, 3.2, 0.38, TIMBER_TAN)  # Elevated Trestle Deck!
    for s in (-0.75, 0.75):
        mb.box((tx0 + tx1) * 0.5, ty + s, 3.92, tx1 - tx0, 0.14, 0.14, IRON_RUST)
    for bx in range(-28, 15, 5):
        for py_o in (-1.2, 1.2):
            mb.rod((bx, ty + py_o, 0.0), (bx, ty + py_o * 0.75, 3.55), 0.16, WOOD_DARK, 6)
        mb.box(bx, ty, 1.85, 0.25, 2.4, 0.22, TIMBER_TAN)

    # Haunted 1880s Cowcatcher Steam Locomotive & Coal Tender atop the Trestle!
    lx = -10.5
    mb.box(lx, ty, 5.15, 4.4, 1.85, 1.65, STEEL_DARK)
    mb.tapered_cyl(lx + 1.4, ty, 5.95, 7.25, 0.28, 0.42, IRON_RUST, segs=10)  # Flared funnel!
    mb.box(lx - 1.5, ty, 5.45, 1.4, 1.95, 2.15, IRON_RUST)      # Cab
    mb.box(lx - 4.4, ty, 5.05, 3.2, 1.75, 1.35, WOOD_DARK)      # Coal tender car
    mb.oval(lx + 1.8, ty, 5.25, 0.35, 0.35, 0.35, LANTERN_AMBER, n=8, m=3)  # Ghostly headlight!
    # Glowing Ectoplasm Smoke Plumes puffing from funnel!
    for idx, sr in enumerate((0.45, 0.65, 0.85)):
        mb.oval(lx + 1.0 - idx * 1.1, ty, 7.8 + idx * 0.75, sr, sr * 0.85, sr * 0.85, GHOST_TEAL, n=8, m=4)

    return mb.build_mesh("GhostTown_GoldMineAndRailroad", coll)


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
                mat = bpy.data.materials.new(f"GhostTown_Mat_{len(mats)}")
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
    coll = bpy.data.collections.new("DesertGhostTown")
    bpy.context.scene.collection.children.link(coll)

    objs = [build_street_and_saloons(coll), build_gold_mine_and_railroad(coll)]
    apply_preview_materials(objs, emissive_hexes=(GHOST_TEAL, GHOST_GREEN, LANTERN_AMBER))

    bpy.ops.export_scene.gltf(
        filepath=str(OUT_DIR / "DesertGhostTown_Town_Mine_Rail.glb"),
        export_format='GLB',
        export_apply=True,
        export_attributes=True,
    )
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_DIR / "DesertGhostTown_Town_Mine_Rail.blend"))
    print("Saved DesertGhostTown_Town_Mine_Rail.blend and .glb cleanly.")


if __name__ == "__main__":
    main()
