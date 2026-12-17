"""Build 12 Boston Aquarium Underwater Environments, Gallery Exhibits & Visitor Facilities:
  Underwater Environments (3):
    - Env_CoralReefBommie (sandy seabed + tabletop/brain corals + tube sponges + anemones)
    - Env_KelpForestBed (granite seabed + swaying tall golden-olive giant kelp fronds & air bladders)
    - Env_DeepSeaShipwreck (sunken timber hull bow + barnacle anchor + treasure chest on seabed)
  Aquarium Gallery Tanks & Exhibits (6):
    - Exhibit_EdgeOfSeaTouchTank (low oval tactile touch pool with tidepool rocks & sea stars)
    - Exhibit_AmazingJelliesPod (dark illuminated cylindrical jellyfish display glowing cyan/magenta)
    - Exhibit_GulfOfMaineTank (cold-water rocky display tank w/ lobster traps & red lobster)
    - Exhibit_TropicalWallTank (wide windowed wall tank w/ coral reef arch & reef fish)
    - Exhibit_FreshwaterAmazonTank (driftwood sunken logs, lily pads & reeds tank)
    - Exhibit_PenguinRockery (basalt rock shelf, splash water basin & penguin slide)
  Aquarium Visitor Facilities (3):
    - Fac_OrangeInfoDesk (signature sweeping orange Boston Aquarium lobby counter + maps)
    - Fac_AquariumCafe (cafe counter, pastry case, menu board & bistro table)
    - Fac_GiftShopBay (shelving rack with plush penguin/shark toys + postcard stand)

Outputs BostonAquarium_Exhibits_Envs.blend and .glb.
Run with:
  blender --background --factory-startup --python-exit-code 1 --python tools/blender/BostonAquarium/build_exhibits_and_environments.py
"""
from pathlib import Path
from math import sin, cos, pi, tau, radians
import bpy
import bmesh
from mathutils import Vector

HERE = Path(__file__).resolve().parent

SKIN, HAIR, COAT, PANTS, TRIM, IRIS, KNIT, WHISKERS, BLUSH = range(1, 10)
INK = "1b1e26"
SAND = "d8c49a"
ROCK = "646e78"
ROCK_DARK = "424a54"
WALL_SLATE = "384862"
WALL_DARK = "202b3c"
WATER_TURQ = "38b5d0"
WATER_DEEP = "1d7b9e"
GLASS_RIB = "8bbcd0"
ORANGE_KIOSK = "f08c24"
TEAK = "9e6b3b"
WOOD_OLD = "593f2b"
IVORY = "f5efe0"
GOLD = "e5b85c"
CORAL_PINK = "eb5e78"
CORAL_PURP = "8e52c2"
CORAL_ORG = "ee7a28"
KELP = "467e3c"
LOBSTER = "c82b24"
JELLY_CYAN = "5cf4ff"
JELLY_MAG = "ef5ec8"
STEEL_GREY = "7c8594"

PREVIEW_PAL = {
    1: "f2b98f",
    2: "462e27",
    3: WALL_SLATE,
    4: ROCK,
    5: ORANGE_KIOSK,
    6: WATER_TURQ,
    7: SAND,
    8: WALL_DARK,
    9: CORAL_PINK,
}


class MeshBuilder:
    def __init__(self):
        self.verts = []
        self.faces = []
        self.colors = []

    @staticmethod
    def rgba(c):
        key, tone = c if isinstance(c, tuple) else (c, 1.0)
        if isinstance(key, int):
            return (key / 10.0, tone, 0.0, 0.0)
        return (*[int(key[k:k + 2], 16) / 255.0 for k in (0, 2, 4)], 1.0)

    def surface(self, rows, col, closed=True, caps=True):
        n = len(rows[0])
        offset = len(self.verts)
        for row in rows:
            self.verts.extend(row)
        for k in range(len(rows) - 1):
            for j in range(n if closed else n - 1):
                i = offset + n * k
                a = i + j
                b = i + (j + 1) % n
                self.faces.append((a, b, b + n, a + n))
                self.colors.append(col)
        if caps and closed:
            self.faces.append(tuple(offset + i for i in reversed(range(n))))
            self.faces.append(tuple(offset + len(rows) * n - n + i for i in range(n)))
            self.colors.extend([col, col])

    def oval(self, x, y, z, rx, ry, rz, col, tilt_y=0.0, tilt_x=0.0, tilt_z=0.0, n=10, m=5):
        rows = []
        cy, sy = cos(tilt_y), sin(tilt_y)
        cx, sx = cos(tilt_x), sin(tilt_x)
        cz, sz = cos(tilt_z), sin(tilt_z)
        for j in range(m + 1):
            phi = (j / m - 0.5) * 3.03
            row = []
            for i in range(n):
                lx, ly, lz = rx * cos(phi) * cos(i * tau / n), ry * cos(phi) * sin(i * tau / n), rz * sin(phi)
                ax, az = lx * cy - lz * sy, lz * cy + lx * sy
                ay, az2 = ly * cx - az * sx, az * cx + ly * sx
                fx, fy = ax * cz - ay * sz, ay * cz + ax * sz
                row.append((x + fx, y + fy, z + az2))
            rows.append(row)
        self.surface(rows, col)

    def strand(self, path, col, n=7):
        rows = []
        for i, (x, y, z, r) in enumerate(path):
            p_next, p_prev = Vector(path[min(i + 1, len(path) - 1)][:3]), Vector(path[max(i - 1, 0)][:3])
            tangent = p_next - p_prev
            if tangent.length < 1e-6:
                tangent = Vector((0, 0, 1))
            tangent.normalize()
            u = tangent.cross(Vector((0, 1, 0)))
            if u.length < 0.01:
                u = tangent.cross(Vector((1, 0, 0)))
            u.normalize()
            v = tangent.cross(u)
            rows.append([Vector((x, y, z)) + r * (u * cos(tau * j / n) + v * sin(tau * j / n)) for j in range(n)])
        self.surface(rows, col)

    def rod(self, a, b, r, col, n=7):
        self.strand([(*a, r), (*b, r)], col, n)

    def box(self, cx, cy, cz, sx, sy, sz, col, tilt_x=0.0, tilt_y=0.0, tilt_z=0.0):
        hx, hy, hz = sx * 0.5, sy * 0.5, sz * 0.5
        corners = [(-hx, -hy, -hz), (hx, -hy, -hz), (hx, hy, -hz), (-hx, hy, -hz),
                   (-hx, -hy, hz), (hx, -hy, hz), (hx, hy, hz), (-hx, hy, hz)]
        cx_r, sx_r, cy_r, sy_r, cz_r, sz_r = cos(tilt_x), sin(tilt_x), cos(tilt_y), sin(tilt_y), cos(tilt_z), sin(tilt_z)
        pts = []
        for x, y, z in corners:
            ax, az = x * cy_r - z * sy_r, z * cy_r + x * sy_r
            ay, az2 = y * cx_r - az * sx_r, az * cx_r + y * sx_r
            fx, fy = ax * cz_r - ay * sz_r, ay * cz_r + ax * sz_r
            pts.append((cx + fx, cy + fy, cz + az2))
        offset = len(self.verts)
        self.verts.extend(pts)
        self.faces.extend([(offset + 3, offset + 2, offset + 1, offset + 0), (offset + 4, offset + 5, offset + 6, offset + 7),
                           (offset + 0, offset + 1, offset + 5, offset + 4), (offset + 1, offset + 2, offset + 6, offset + 5),
                           (offset + 2, offset + 3, offset + 7, offset + 6), (offset + 3, offset + 0, offset + 4, offset + 7)])
        self.colors.extend([col] * 6)

    def cone(self, cx, cy, cz, r_bot, r_top, h, col, tilt_y=0.0, tilt_x=0.0, n=8):
        cy_r, sy_r, cx_r, sx_r = cos(tilt_y), sin(tilt_y), cos(tilt_x), sin(tilt_x)
        rows = []
        for z_local, rad in [(0.0, r_bot), (h, r_top)]:
            row = []
            for i in range(n):
                lx, ly, lz = rad * cos(i * tau / n), rad * sin(i * tau / n), z_local
                ax, az = lx * cy_r - lz * sy_r, lz * cy_r + lx * sy_r
                ay, az2 = ly * cx_r - az * sx_r, az * cx_r + ly * sx_r
                row.append((cx + ax, cy + ay, cz + az2))
            rows.append(row)
        self.surface(rows, col)

    def ring(self, cx, cy, z0, z1, r_in, r_out, col, segs=20):
        pts = []
        for i in range(segs):
            a = i * tau / segs
            ca, sa = cos(a), sin(a)
            pts.extend([
                (cx + r_in * ca, cy + r_in * sa, z0), (cx + r_out * ca, cy + r_out * sa, z0),
                (cx + r_out * ca, cy + r_out * sa, z1), (cx + r_in * ca, cy + r_in * sa, z1),
            ])
        offset = len(self.verts)
        self.verts.extend(pts)
        for i in range(segs):
            b0 = offset + i * 4
            b1 = offset + ((i + 1) % segs) * 4
            for k in range(4):
                kn = (k + 1) % 4
                self.faces.append((b0 + k, b1 + k, b1 + kn, b0 + kn))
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


def build_environments(coll):
    out = {}

    # 1) Coral Reef Bommie
    mb = MeshBuilder()
    mb.oval(0.0, 0.0, 0.08, 1.55, 1.35, 0.12, SAND, n=14, m=4)
    mb.oval(0.0, 0.0, 0.45, 0.85, 0.72, 0.48, ROCK, n=10, m=5)
    for cx, cy, cz, cr, cc in [(-0.45, 0.25, 0.78, 0.34, CORAL_PINK), (0.38, 0.20, 0.65, 0.30, CORAL_ORG),
                               (0.0, -0.35, 0.85, 0.28, GOLD)]:
        mb.oval(cx, cy, cz, cr, cr, cr * 0.75, cc, n=9, m=4)
    for sx in (-0.65, -0.50, -0.78):
        mb.rod((sx, -0.20, 0.25), (sx - 0.05, -0.22, 1.15), 0.075, CORAL_PURP, 7)
    out["CoralBommie"] = mb.build_mesh("Env_CoralReefBommie", coll)

    # 2) Kelp Forest Bed (Gulf of Maine rocky seabed + soaring swaying kelp stalks)
    mb = MeshBuilder()
    mb.oval(0.0, 0.0, 0.10, 1.55, 1.35, 0.14, ROCK_DARK, n=12, m=4)
    for kx, ky, kh in [(-0.55, 0.25, 2.35), (0.0, -0.15, 2.75), (0.52, 0.32, 2.15), (-0.25, -0.45, 1.95)]:
        mb.strand([(kx, ky, 0.18, 0.045), (kx + 0.12, ky + 0.08, kh * 0.5, 0.040), (kx - 0.08, ky, kh, 0.025)], KELP, 6)
        for kz in (0.75, 1.35, 1.85):
            if kz < kh:
                mb.oval(kx + 0.16, ky, kz, 0.16, 0.05, 0.09, KELP, tilt_y=radians(28), n=6, m=3)
    out["KelpForest"] = mb.build_mesh("Env_KelpForestBed", coll)

    # 3) Deep-Sea Shipwreck (Sunken wooden hull prow + anchor + treasure chest!)
    mb = MeshBuilder()
    mb.oval(0.0, 0.0, 0.08, 1.75, 1.45, 0.12, SAND, n=14, m=4)
    mb.box(0.0, 0.0, 0.55, 1.15, 1.85, 0.78, WOOD_OLD, tilt_y=radians(16), tilt_x=radians(-8))
    mb.rod((0.0, 0.65, 0.68), (0.0, 1.65, 1.15), 0.065, WOOD_OLD, 6)  # Bowsprit
    mb.box(-0.92, 0.35, 0.26, 0.52, 0.36, 0.28, TEAK)
    mb.box(-0.92, 0.35, 0.44, 0.54, 0.38, 0.08, GOLD)  # Treasure chest!
    mb.rod((0.88, 0.45, 0.14), (0.88, 0.45, 0.85), 0.04, STEEL_GREY, 6)  # Anchor shaft
    out["Shipwreck"] = mb.build_mesh("Env_DeepSeaShipwreck", coll)

    return out


def build_exhibits(coll):
    out = {}

    # 4) Edge of the Sea Tactile Touch Tank (Low open oval pool + rocks + orange sea stars)
    mb = MeshBuilder()
    mb.ring(0.0, 0.0, 0.0, 0.72, 1.15, 1.45, WALL_SLATE, segs=18)
    mb.oval(0.0, 0.0, 0.62, 1.20, 1.20, 0.06, WATER_TURQ, n=16, m=4)
    mb.oval(0.25, -0.15, 0.58, 0.48, 0.42, 0.22, ROCK, n=9, m=4)
    mb.oval(-0.35, 0.25, 0.66, 0.18, 0.18, 0.06, CORAL_ORG, n=6, m=3)
    out["TouchTank"] = mb.build_mesh("Exhibit_EdgeOfSeaTouchTank", coll)

    # 5) Amazing Jellies Glowing Cylinder Pod
    mb = MeshBuilder()
    mb.ring(0.0, 0.0, 0.0, 0.45, 0.0, 0.82, WALL_DARK, segs=16)
    for k in range(4):
        a = k * tau / 4
        mb.rod((0.76 * cos(a), 0.76 * sin(a), 0.42), (0.76 * cos(a), 0.76 * sin(a), 2.15), 0.05, STEEL_GREY, 6)
    mb.ring(0.0, 0.0, 2.05, 2.35, 0.0, 0.84, WALL_DARK, segs=16)
    mb.oval(0.0, 0.25, 1.35, 0.24, 0.24, 0.16, JELLY_CYAN, n=10, m=4)
    mb.oval(-0.22, -0.15, 1.05, 0.20, 0.20, 0.14, JELLY_MAG, n=10, m=4)
    out["JelliesPod"] = mb.build_mesh("Exhibit_AmazingJelliesPod", coll)

    # 6) Gulf of Maine Cold-Water Tank (w/ Lobster trap + Red Lobster grounded on rock/sand)
    mb = MeshBuilder()
    mb.box(0.0, 0.0, 0.45, 2.2, 1.3, 0.90, WALL_SLATE)
    for s in (-1, 1):
        mb.rod((s * 1.05, 0.62, 0.88), (s * 1.05, 0.62, 2.10), 0.05, STEEL_GREY, 6)
        mb.rod((s * 1.05, -0.62, 0.88), (s * 1.05, -0.62, 2.10), 0.05, STEEL_GREY, 6)
    mb.box(0.0, -0.58, 1.48, 2.15, 0.08, 1.20, WALL_DARK)
    mb.box(0.0, 0.0, 2.15, 2.24, 1.34, 0.16, WALL_SLATE)
    mb.box(-0.45, 0.0, 1.09, 0.62, 0.42, 0.38, TEAK)  # Grounded on tank bed (z=0.90)
    mb.oval(0.45, 0.10, 0.98, 0.24, 0.14, 0.09, LOBSTER, n=8, m=4)
    out["GulfMaineTank"] = mb.build_mesh("Exhibit_GulfOfMaineTank", coll)

    # 7) Tropical Wall Tank (Corals grounded on reef base mound)
    mb = MeshBuilder()
    mb.box(0.0, 0.0, 0.45, 2.5, 1.2, 0.90, SAND)
    mb.box(0.0, -0.55, 1.50, 2.5, 0.10, 1.25, WATER_DEEP)
    for s in (-1, 1):
        mb.rod((s * 1.20, 0.56, 0.88), (s * 1.20, 0.56, 2.12), 0.05, GLASS_RIB, 6)
    mb.box(0.0, 0.0, 2.18, 2.56, 1.26, 0.18, WALL_SLATE)
    mb.oval(0.0, 0.0, 0.96, 0.95, 0.42, 0.18, ROCK, n=10, m=4)
    mb.oval(-0.40, 0.04, 1.16, 0.30, 0.26, 0.24, CORAL_PINK, n=8, m=4)
    mb.oval(0.40, 0.04, 1.18, 0.24, 0.18, 0.22, CORAL_ORG, n=8, m=4)
    out["TropicalTank"] = mb.build_mesh("Exhibit_TropicalWallTank", coll)

    # 8) Freshwater Amazon Gallery Tank (Driftwood + Top Water Plane + Lily Pads)
    mb = MeshBuilder()
    mb.box(0.0, 0.0, 0.45, 2.2, 1.2, 0.90, WOOD_OLD)
    mb.box(0.0, -0.55, 1.48, 2.2, 0.10, 1.20, WALL_DARK)
    for s in (-1, 1):
        mb.rod((s * 1.05, 0.56, 0.88), (s * 1.05, 0.56, 2.10), 0.05, STEEL_GREY, 6)
    mb.box(0.0, 0.0, 2.15, 2.24, 1.24, 0.16, WALL_SLATE)
    mb.rod((-0.65, -0.1, 0.90), (0.65, 0.15, 1.65), 0.08, TEAK, 7)  # Driftwood log
    mb.box(0.0, 0.0, 1.72, 2.10, 1.10, 0.04, WATER_TURQ)  # Water surface supporting pads
    for lx, ly in [(-0.45, 0.20), (0.20, -0.15), (0.58, 0.18)]:
        mb.oval(lx, ly, 1.76, 0.22, 0.20, 0.025, KELP, n=10, m=3)
    out["FreshwaterTank"] = mb.build_mesh("Exhibit_FreshwaterAmazonTank", coll)

    # 9) Penguin Coastal Rockery Slide Pool
    mb = MeshBuilder()
    mb.oval(0.0, 0.0, 0.18, 1.65, 1.35, 0.22, WATER_TURQ, n=14, m=4)
    mb.oval(-0.35, -0.15, 0.42, 0.95, 0.78, 0.36, ROCK, n=10, m=4)
    mb.box(0.45, 0.0, 0.36, 0.72, 0.42, 0.10, ROCK, tilt_y=radians(22))  # Diving ledge!
    out["PenguinRockery"] = mb.build_mesh("Exhibit_PenguinRockery", coll)

    return out


def build_facilities(coll):
    out = {}

    # 10) Signature Orange Information & Member Desk
    mb = MeshBuilder()
    mb.box(0.0, 0.0, 0.48, 3.2, 0.95, 0.96, ORANGE_KIOSK)
    mb.box(0.0, 0.0, 0.98, 3.3, 1.05, 0.08, IVORY)
    for mx in (-1.0, 0.0, 1.0):
        mb.box(mx, -0.10, 1.24, 0.52, 0.06, 0.34, INK)
    out["InfoDesk"] = mb.build_mesh("Fac_OrangeInfoDesk", coll)

    # 11) Aquarium Cafe Counter & Seating (Menu board supported by counter stanchions)
    mb = MeshBuilder()
    mb.box(0.0, 0.0, 0.48, 2.8, 0.85, 0.96, WALL_SLATE)
    mb.box(-0.75, 0.05, 1.15, 0.95, 0.65, 0.48, GLASS_RIB)  # Pastry display
    for sx in (-1.10, 1.10):
        mb.rod((sx, -0.35, 0.92), (sx, -0.35, 1.95), 0.045, STEEL_GREY, 7)
    mb.box(0.0, -0.35, 1.95, 2.6, 0.10, 0.65, ORANGE_KIOSK)  # Menu board
    mb.rod((1.85, 0.0, 0.0), (1.85, 0.0, 0.76), 0.04, INK, 7)
    mb.oval(1.85, 0.0, 0.78, 0.46, 0.46, 0.05, IVORY, n=12, m=4)
    out["CafeCounter"] = mb.build_mesh("Fac_AquariumCafe", coll)

    # 12) Aquarium Gift Shop Plush & Souvenir Bay (Grounded spinner stand + front plushies)
    mb = MeshBuilder()
    mb.box(0.0, -0.18, 0.92, 2.4, 0.42, 1.84, TEAK)  # Backing wall
    for sz in (0.45, 0.98, 1.48):
        mb.box(0.0, 0.12, sz, 2.30, 0.56, 0.06, IVORY)  # Open front shelves (+Y)
    for px in (-0.75, 0.0, 0.75):
        mb.oval(px, 0.18, 1.13, 0.14, 0.18, 0.14, WATER_TURQ, n=8, m=4)
        mb.oval(px, 0.18, 1.64, 0.12, 0.12, 0.18, INK, n=8, m=4)
    mb.oval(1.65, 0.0, 0.04, 0.36, 0.36, 0.04, STEEL_GREY, n=10, m=4)  # Spinner base
    mb.rod((1.65, 0.0, 0.04), (1.65, 0.0, 1.65), 0.045, STEEL_GREY, 7)  # Spinner pole
    mb.oval(1.65, 0.0, 1.05, 0.28, 0.28, 0.52, STEEL_GREY, n=8, m=4)  # Postcard rack
    out["GiftShop"] = mb.build_mesh("Fac_GiftShopBay", coll)

    return out


def hex_to_linear(h):
    return tuple((int(h[k:k + 2], 16) / 255.0) ** 2.2 for k in (0, 2, 4))


def apply_preview_materials(objs, pal_hex, prefix, emissive_hexes=()):
    pal = {k: hex_to_linear(v) for k, v in pal_hex.items()}
    emissive_lin = {tuple(round(c, 3) for c in hex_to_linear(h)) for h in emissive_hexes}
    mats = {}
    for obj in objs:
        me = obj.data
        ca = me.color_attributes.active_color
        for poly in me.polygons:
            r, g, b, a = ca.data[poly.loop_start].color
            if a < 0.5:
                slot = int(round(r * 10.0))
                base = pal.get(slot, (0.8, 0.8, 0.8))
                rgb = tuple(base[i] * (g * g) for i in range(3))
            else:
                rgb = (r ** 2.2, g ** 2.2, b ** 2.2)
            key = tuple(round(c, 4) for c in rgb)
            if key not in mats:
                mat = bpy.data.materials.new(f"{prefix}_Mat_{len(mats)}")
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
            if me.materials.find(mat.name) < 0:
                me.materials.append(mat)
            poly.material_index = me.materials.find(mat.name)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene

    e_coll = bpy.data.collections.new("Environments")
    x_coll = bpy.data.collections.new("Exhibits")
    f_coll = bpy.data.collections.new("Facilities")
    for c in (e_coll, x_coll, f_coll):
        scene.collection.children.link(c)

    envs = build_environments(e_coll)
    for idx, ob in enumerate(envs.values()):
        ob.location = (-4.5 + idx * 4.5, 5.5, 0.0)

    exhibits = build_exhibits(x_coll)
    for idx, ob in enumerate(exhibits.values()):
        ob.location = (-8.5 + idx * 3.4, 0.0, 0.0)

    facs = build_facilities(f_coll)
    for idx, ob in enumerate(facs.values()):
        ob.location = (-5.5 + idx * 5.5, -5.5, 0.0)

    bpy.ops.export_scene.gltf(
        filepath=str(HERE / "BostonAquarium_Exhibits_Envs.glb"),
        export_format="GLB",
        export_yup=True,
        export_vertex_color="ACTIVE",
        export_apply=False,
    )

    all_objs = list(envs.values()) + list(exhibits.values()) + list(facs.values())
    apply_preview_materials(all_objs, PREVIEW_PAL, "Exhib", emissive_hexes=(JELLY_CYAN, JELLY_MAG))

    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            space = area.spaces.active
            space.shading.color_type = "MATERIAL"
            space.overlay.show_overlays = False

    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "BostonAquarium_Exhibits_Envs.blend"), compress=True)
    print("Saved BostonAquarium_Exhibits_Envs.blend and .glb")


if __name__ == "__main__":
    main()
