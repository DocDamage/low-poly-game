"""Build 5 WorldBuilder City Life Businesses (matching heritage.py & high_street.py style):
  1. Biz_SidewalkCafe_Bakery   (Brick bistro/bakery, striped awning, pastry counter window, outdoor tables)
  2. Biz_CinemaMarquee_Theater (Art-Deco movie palace, cantilevered glowing bulb marquee, ticket booth, posters)
  3. Biz_VinylComicBookshop    (Slate-teal boutique record & comic shop, neon guitar/record sign, sidewalk crate bins)
  4. Biz_Bodega_Newsstand      (Sandstone corner bodega, emerald awning, produce crates, magazine rack, OPEN sign)
  5. Biz_RetroDiner_Arcade     (Slate-green & chrome diner/arcade, glowing checkered signage, booth seating view)

Outputs CityLife_Businesses.blend and CityLife_Businesses.glb.
Run with:
  blender --background --factory-startup --python-exit-code 1 --python tools/blender/CityLife/build_city_businesses.py
"""
from pathlib import Path
from math import sin, cos, pi, tau, radians
import bpy
import bmesh
from mathutils import Vector

HERE = Path(__file__).resolve().parent

SKIN, HAIR, COAT, PANTS, TRIM, IRIS, KNIT, WHISKERS, BLUSH = range(1, 10)
INK = "221d28"
WB_BRICK = "935348"
WB_TEAL = "447873"
WB_SAND = "955841"
WB_SLATE = "536663"
WB_CREAM = "f7f1dc"
WB_TEAK = "b37a43"
WB_NAVY = "1a3958"
WB_GLASS = "538597"
WB_RED = "bd3f2d"
WB_GOLD = "eba952"
WB_OLIVE = "426634"
WB_LEAF = "71813a"
CHROME = "dce2ec"
CONCRETE = "b6b1a8"
EMERALD = "1c765a"
HOT_PINK = "e84ca4"
ARC_CYAN = "4ef0ff"
BULB_GLOW = "fff3b0"
NEON_RED = "ff3b4e"

PREVIEW_PAL = {
    1: "f2b98f",
    2: "462e27",
    3: WB_BRICK,
    4: INK,
    5: WB_GOLD,
    6: WB_GLASS,
    7: WB_CREAM,
    8: WB_NAVY,
    9: WB_RED,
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
                lx = rx * cos(phi) * cos(i * tau / n)
                ly = ry * cos(phi) * sin(i * tau / n)
                lz = rz * sin(phi)
                ax = lx * cy - lz * sy
                az = lz * cy + lx * sy
                ay = ly * cx - az * sx
                az2 = az * cx + ly * sx
                fx = ax * cz - ay * sz
                fy = ay * cz + ax * sz
                row.append((x + fx, y + fy, z + az2))
            rows.append(row)
        self.surface(rows, col)

    def strand(self, path, col, n=7):
        rows = []
        for i, (x, y, z, r) in enumerate(path):
            p_next = Vector(path[min(i + 1, len(path) - 1)][:3])
            p_prev = Vector(path[max(i - 1, 0)][:3])
            tangent = p_next - p_prev
            if tangent.length < 1e-6:
                tangent = Vector((0, 0, 1))
            tangent.normalize()
            u = tangent.cross(Vector((0, 1, 0)))
            if u.length < 0.01:
                u = tangent.cross(Vector((1, 0, 0)))
            u.normalize()
            v = tangent.cross(u)
            rows.append([
                Vector((x, y, z)) + r * (u * cos(tau * j / n) + v * sin(tau * j / n))
                for j in range(n)
            ])
        self.surface(rows, col)

    def rod(self, a, b, r, col, n=7):
        self.strand([(*a, r), (*b, r)], col, n)

    def box(self, cx, cy, cz, sx, sy, sz, col, tilt_x=0.0, tilt_y=0.0, tilt_z=0.0):
        hx, hy, hz = sx * 0.5, sy * 0.5, sz * 0.5
        corners = [
            (-hx, -hy, -hz), (hx, -hy, -hz), (hx, hy, -hz), (-hx, hy, -hz),
            (-hx, -hy, hz), (hx, -hy, hz), (hx, hy, hz), (-hx, hy, hz),
        ]
        cx_r, sx_r = cos(tilt_x), sin(tilt_x)
        cy_r, sy_r = cos(tilt_y), sin(tilt_y)
        cz_r, sz_r = cos(tilt_z), sin(tilt_z)
        pts = []
        for x, y, z in corners:
            ax = x * cy_r - z * sy_r
            az = z * cy_r + x * sy_r
            ay = y * cx_r - az * sx_r
            az2 = az * cx_r + y * sx_r
            fx = ax * cz_r - ay * sz_r
            fy = ay * cz_r + ax * sz_r
            pts.append((cx + fx, cy + fy, cz + az2))
        offset = len(self.verts)
        self.verts.extend(pts)
        self.faces.extend([
            (offset + 3, offset + 2, offset + 1, offset + 0),
            (offset + 4, offset + 5, offset + 6, offset + 7),
            (offset + 0, offset + 1, offset + 5, offset + 4),
            (offset + 1, offset + 2, offset + 6, offset + 5),
            (offset + 2, offset + 3, offset + 7, offset + 6),
            (offset + 3, offset + 0, offset + 4, offset + 7),
        ])
        self.colors.extend([col] * 6)

    def cone(self, cx, cy, cz, r_bot, r_top, h, col, tilt_y=0.0, tilt_x=0.0, n=8):
        cy_r, sy_r = cos(tilt_y), sin(tilt_y)
        cx_r, sx_r = cos(tilt_x), sin(tilt_x)
        rows = []
        for z_local, rad in [(0.0, r_bot), (h, r_top)]:
            row = []
            for i in range(n):
                lx = rad * cos(i * tau / n)
                ly = rad * sin(i * tau / n)
                lz = z_local
                ax = lx * cy_r - lz * sy_r
                az = lz * cy_r + lx * sy_r
                ay = ly * cx_r - az * sx_r
                az2 = az * cx_r + ly * sx_r
                row.append((cx + ax, cy + ay, cz + az2))
            rows.append(row)
        self.surface(rows, col)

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


def add_heritage_shell(mb, wall_col, sign_col=WB_NAVY, w=7.4, d=4.8, h=7.4):
    # Concrete sidewalk plinth + main heritage shell + alternating corner quoins + slate coping + signboard frieze
    mb.box(0.0, 0.55, 0.08, w + 1.2, d + 2.4, 0.16, CONCRETE)
    mb.box(0.0, 0.0, h * 0.5 + 0.16, w, d, h, wall_col)
    mb.box(0.0, 0.0, h + 0.24, w + 0.26, d + 0.34, 0.34, INK)
    for sx in (-1, 1):
        for k in range(int(h / 0.50)):
            mb.box(sx * (w * 0.5 - 0.14), d * 0.5 + 0.06, 0.36 + k * 0.50, 0.36, 0.26, 0.46, WB_CREAM if k % 2 else WB_TEAK)
    mb.box(0.0, d * 0.5 + 0.14, 3.85, w + 0.14, 0.30, 0.84, sign_col)


def add_window(mb, x, y, z, w=1.85, h=2.30, col=WB_GLASS):
    mb.box(x, y, z, w, 0.22, h, WB_CREAM)
    mb.box(x, y + 0.04, z, w - 0.24, 0.20, h - 0.28, col)
    mb.box(x, y + 0.14, z, 0.09, 0.07, h - 0.28, WB_TEAK)
    mb.box(x, y + 0.14, z + 0.25, w - 0.24, 0.07, 0.09, WB_TEAK)
    mb.box(x, y + 0.11, z - h * 0.5, w + 0.16, 0.38, 0.13, WB_CREAM)


def add_door(mb, x, y, z=1.50):
    mb.box(x, y, z, 1.56, 0.16, 2.75, WB_TEAK)
    for s in (-1, 1):
        mb.box(x + s * 0.36, y + 0.08, z + 0.38, 0.58, 0.04, 1.50, WB_GLASS)
        mb.rod((x + s * 0.11, y + 0.12, z - 0.42), (x + s * 0.11, y + 0.12, z + 0.04), 0.032, WB_GOLD, 6)


def add_awning(mb, x0, x1, y, z, c1, c2=WB_CREAM):
    cnt = max(4, int((x1 - x0) / 0.52))
    step = (x1 - x0) / cnt
    for k in range(cnt):
        mb.box(x0 + (k + 0.5) * step, y, z, step - 0.02, 1.05, 0.12, c1 if k % 2 else c2, tilt_x=radians(20))


def build_businesses(coll):
    out = {}

    # 1) SIDEWALK CAFE & BAKERY (Terracotta Brick, Patio Tables, Striped Umbrellas, Flower Planters)
    mb = MeshBuilder()
    add_heritage_shell(mb, WB_BRICK, sign_col=WB_NAVY)
    add_awning(mb, -3.3, 3.3, 2.92, 3.05, WB_RED, WB_CREAM)
    add_door(mb, -1.85, 2.46)
    add_window(mb, 1.25, 2.46, 1.62, w=3.1)
    for wx in (-2.1, 0.0, 2.1):
        add_window(mb, wx, 2.46, 5.75)
    # Two outdoor sidewalk bistro tables + parasols + flower boxes!
    for tx in (0.65, 2.55):
        mb.rod((tx, 3.65, 0.16), (tx, 3.65, 0.92), 0.055, INK, 8)
        mb.oval(tx, 3.65, 0.96, 0.55, 0.55, 0.06, WB_CREAM, n=12, m=4)
        mb.rod((tx, 3.65, 0.96), (tx, 3.65, 2.35), 0.032, WB_TEAK, 6)
        mb.cone(tx, 3.65, 2.15, 1.05, 0.10, 0.42, WB_RED if tx < 1.5 else WB_OLIVE, n=10)
    mb.box(-2.95, 3.25, 0.45, 1.15, 0.48, 0.56, WB_TEAK)
    for fx in (-3.25, -2.95, -2.65):
        mb.oval(fx, 3.25, 0.85, 0.24, 0.22, 0.22, WB_OLIVE, n=8, m=4)
    out["CafeBakery"] = mb.build_mesh("Biz_SidewalkCafe_Bakery", coll)

    # 2) CLASSIC CINEMA MARQUEE THEATER (Art-Deco Navy & Cream + Glowing Marquee + Ticket Booth)
    mb = MeshBuilder()
    add_heritage_shell(mb, WB_NAVY, sign_col=WB_RED, w=7.8, d=5.0, h=7.8)
    # Cantilevered Glowing Trapezoid Marquee Canopy!
    mb.box(0.0, 3.35, 3.65, 4.6, 1.85, 0.72, WB_CREAM)
    mb.box(0.0, 4.28, 3.65, 4.5, 0.08, 0.54, BULB_GLOW)
    for s in (-1, 1):
        mb.box(s * 2.32, 3.35, 3.65, 0.08, 1.80, 0.54, BULB_GLOW)
    # Central Gold/Red Ticket Booth Kiosk + Velvet Rope Posts + Poster Cases
    mb.box(0.0, 2.75, 1.25, 1.25, 0.95, 2.2, WB_RED)
    mb.box(0.0, 2.75, 1.65, 1.02, 0.98, 0.92, WB_GLASS)
    mb.box(0.0, 2.75, 2.42, 1.38, 1.08, 0.22, WB_GOLD)
    for px in (-2.55, 2.55):
        mb.box(px, 2.56, 1.55, 1.15, 0.12, 1.65, WB_GOLD)
        mb.box(px, 2.63, 1.55, 0.92, 0.04, 1.38, HOT_PINK if px < 0 else ARC_CYAN)
    # Art-Deco Vertical Illuminated Blade Sign ("CINEMA")
    mb.box(0.0, 2.95, 6.25, 0.55, 0.95, 3.2, WB_RED)
    mb.box(0.0, 3.44, 6.25, 0.32, 0.06, 2.8, BULB_GLOW)
    out["Cinema"] = mb.build_mesh("Biz_CinemaMarquee_Theater", coll)

    # 3) VINYL & COMIC BOOKSHOP (Slate-Teal Masonry + Neon Vinyl Sign + Outdoor Crate Bins)
    mb = MeshBuilder()
    add_heritage_shell(mb, WB_TEAL, sign_col=WB_NAVY)
    add_awning(mb, -3.3, 3.3, 2.92, 3.05, WB_GOLD, INK)
    add_door(mb, -1.65, 2.46)
    add_window(mb, 1.35, 2.46, 1.62, w=2.9)
    for wx in (-2.1, 0.0, 2.1):
        add_window(mb, wx, 2.46, 5.75)
    # Giant Glowing Vinyl Record Sign mounted on Signboard Frieze!
    mb.oval(0.0, 2.65, 4.05, 0.85, 0.12, 0.85, INK, n=16, m=4)
    mb.oval(0.0, 2.75, 4.05, 0.32, 0.06, 0.32, HOT_PINK, n=12, m=4)
    # Sidewalk Vinyl Bargain Bins
    for bx in (0.65, 2.15):
        mb.box(bx, 3.15, 0.62, 1.15, 0.58, 0.65, WB_TEAK)
        for rx_o in (-0.35, -0.10, 0.15, 0.38):
            mb.box(bx + rx_o, 3.15, 1.02, 0.06, 0.42, 0.42, WB_RED if int((rx_o + 1) * 10) % 2 else ARC_CYAN)
    out["BookRecordShop"] = mb.build_mesh("Biz_VinylComicBookshop", coll)

    # 4) CORNER CITY BODEGA & NEWSSTAND (Sandstone + Emerald Awning + Produce Crates + Open Neon)
    mb = MeshBuilder()
    add_heritage_shell(mb, WB_SAND, sign_col=EMERALD)
    add_awning(mb, -3.3, 3.3, 2.92, 3.05, EMERALD, WB_CREAM)
    add_door(mb, 0.0, 2.46)
    add_window(mb, -2.15, 2.46, 1.62, w=1.9)
    add_window(mb, 2.15, 2.46, 1.62, w=1.9)
    for wx in (-2.1, 0.0, 2.1):
        add_window(mb, wx, 2.46, 5.75)
    # Neon OPEN sign inside window + outdoor angled produce crates & ice chest!
    mb.box(2.15, 2.66, 1.85, 0.85, 0.06, 0.36, NEON_RED)
    for fx, fc in [(-2.65, WB_RED), (-1.75, WB_GOLD), (-2.20, WB_LEAF)]:
        mb.box(fx, 3.15, 0.52, 0.72, 0.65, 0.55, WB_TEAK, tilt_x=radians(18))
        mb.oval(fx, 3.15, 0.84, 0.25, 0.22, 0.14, fc, n=9, m=4)
    mb.box(2.25, 3.15, 0.58, 1.25, 0.68, 0.82, WB_CREAM)  # Sidewalk Ice Cooler
    out["Bodega"] = mb.build_mesh("Biz_Bodega_Newsstand", coll)

    # 5) RETRO DINER & ARCADE (Slate-Green + Chrome Fascia + Glowing Roof Sign)
    mb = MeshBuilder()
    add_heritage_shell(mb, WB_SLATE, sign_col=INK, h=5.2)
    mb.box(0.0, 2.85, 3.05, 7.3, 0.92, 0.24, CHROME)  # Stainless diner canopy fascia
    mb.box(0.0, 3.33, 3.05, 7.32, 0.06, 0.08, ARC_CYAN)  # Neon accent trim strip
    add_door(mb, -2.15, 2.46)
    add_window(mb, 1.15, 2.46, 1.62, w=3.6)
    # Rooftop Glowing "DINER / ARCADE" Neon Box Sign
    mb.box(0.0, 1.85, 6.25, 4.4, 0.32, 1.35, WB_RED)
    mb.box(0.0, 2.04, 6.25, 3.9, 0.06, 0.95, ARC_CYAN)
    for sx in (-1.2, 0.0, 1.2):
        mb.box(sx, 2.08, 6.25, 0.52, 0.06, 0.52, BULB_GLOW)
    out["RetroDiner"] = mb.build_mesh("Biz_RetroDiner_Arcade", coll)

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
    coll = bpy.data.collections.new("Businesses")
    scene.collection.children.link(coll)

    biz = build_businesses(coll)
    positions = {
        "CafeBakery": (-18.0, 0.0, 0.0),
        "Cinema": (-9.0, 0.0, 0.0),
        "BookRecordShop": (0.0, 0.0, 0.0),
        "Bodega": (9.0, 0.0, 0.0),
        "RetroDiner": (18.0, 0.0, 0.0),
    }
    for k, ob in biz.items():
        ob.location = positions[k]

    bpy.ops.export_scene.gltf(
        filepath=str(HERE / "CityLife_Businesses.glb"),
        export_format="GLB",
        export_yup=True,
        export_vertex_color="ACTIVE",
        export_apply=False,
    )

    apply_preview_materials(
        list(biz.values()), PREVIEW_PAL, "Biz",
        emissive_hexes=(HOT_PINK, ARC_CYAN, BULB_GLOW, NEON_RED),
    )

    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            space = area.spaces.active
            space.shading.color_type = "MATERIAL"
            space.overlay.show_overlays = False

    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "CityLife_Businesses.blend"), compress=True)
    print("Saved CityLife_Businesses.blend and .glb")


if __name__ == "__main__":
    main()
