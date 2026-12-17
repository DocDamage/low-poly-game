"""Build WorldBuilder City Life Furnishings & Interactive Objects (16 assets):
  Furnishings (8):
    - Furn_Bench_Lamp, Furn_PatioSet, Furn_BusShelter, Furn_DisplayMannequin,
      Furn_DinerBooth_Jukebox, Furn_OfficeDesk, Furn_BookcaseLadder, Furn_ParkFountain
  Interactive Objects (8):
    - Inter_ATMKiosk, Inter_VendingMachine, Inter_ArcadeCabinet, Inter_EVCharger_Meter,
      Inter_Mailbox_Newsstand, Inter_BikeShareDock, Inter_HotDogCart, Inter_PhotoBooth

Outputs CityLife_Furnishings_Interactives.blend and .glb.
Run with:
  blender --background --factory-startup --python-exit-code 1 --python tools/blender/CityLife/build_city_furnishings_interactives.py
"""
from pathlib import Path
from math import sin, cos, pi, tau, radians
import bpy
import bmesh
from mathutils import Vector

HERE = Path(__file__).resolve().parent

SKIN, HAIR, COAT, PANTS, TRIM, IRIS, KNIT, WHISKERS, BLUSH = range(1, 10)
INK = "221d28"
WB_CREAM = "f7f1dc"
WB_TEAK = "b37a43"
WB_NAVY = "1a3958"
WB_GLASS = "538597"
WB_RED = "bd3f2d"
WB_GOLD = "eba952"
WB_OLIVE = "426634"
CHROME = "dce2ec"
STEEL_GREY = "7c8594"
STEEL_DARK = "393f4d"
CONCRETE = "b6b1a8"
EMERALD = "1d8a5c"
TEAL_BIKE = "28a4aa"
WATER_BLUE = "38bdcf"
ARC_CYAN = "4ef0ff"
HOT_PINK = "e84ca4"
BULB_GLOW = "fff4b8"
SCREEN_GREEN = "4ee876"

PREVIEW_PAL = {
    1: "f2b98f",
    2: "462e27",
    3: WB_RED,
    4: INK,
    5: WB_GOLD,
    6: WB_GLASS,
    7: WB_CREAM,
    8: WB_NAVY,
    9: STEEL_GREY,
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

    def lathe(self, spec, col, n=14):
        rows = []
        for entry in spec:
            z, rx, ry = entry[0], entry[1], entry[2]
            y_off = entry[3] if len(entry) > 3 else 0.0
            x_off = entry[4] if len(entry) > 4 else 0.0
            rows.append([
                (x_off + rx * cos(t * tau / n), y_off + ry * sin(t * tau / n), z)
                for t in range(n)
            ])
        self.surface(rows, col)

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


def build_furnishings(coll):
    out = {}

    # 1) Park Bench & Victorian Streetlamp
    mb = MeshBuilder()
    for sx in (-0.75, 0.75):
        mb.box(sx, 0.0, 0.22, 0.10, 0.56, 0.44, INK)
    for k in range(3):
        mb.box(0.0, -0.16 + k * 0.16, 0.46, 1.72, 0.12, 0.06, WB_TEAK)
    for k in range(2):
        mb.box(0.0, -0.26, 0.68 + k * 0.20, 1.72, 0.06, 0.14, WB_TEAK)
    # Streetlamp post beside bench
    mb.lathe([(0.0, 0.18, 0.18, 0.0, 1.25), (0.35, 0.13, 0.13, 0.0, 1.25)], INK, 10)
    mb.rod((1.25, 0.0, 0.35), (1.25, 0.0, 3.05), 0.07, INK, 8)
    mb.oval(1.25, 0.0, 3.22, 0.19, 0.19, 0.24, BULB_GLOW, n=10, m=5)
    mb.cone(1.25, 0.0, 3.42, 0.24, 0.04, 0.18, INK, n=8)
    out["BenchLamp"] = mb.build_mesh("Furn_Bench_Lamp", coll)

    # 2) Sidewalk Patio Cafe Set (table, 2 chairs, umbrella & coffee cups)
    mb = MeshBuilder()
    mb.rod((0.0, 0.0, 0.0), (0.0, 0.0, 0.76), 0.04, INK, 8)
    mb.oval(0.0, 0.0, 0.03, 0.28, 0.28, 0.04, INK, n=12, m=4)
    mb.oval(0.0, 0.0, 0.78, 0.56, 0.56, 0.05, WB_CREAM, n=14, m=4)
    mb.rod((0.0, 0.0, 0.78), (0.0, 0.0, 2.25), 0.03, WB_TEAK, 6)
    mb.cone(0.0, 0.0, 2.02, 1.05, 0.10, 0.42, WB_RED, n=10)
    for sx in (-0.82, 0.82):
        mb.box(sx, 0.0, 0.44, 0.44, 0.44, 0.06, WB_TEAK)
        for lx in (-0.18, 0.18):
            for ly in (-0.18, 0.18):
                mb.rod((sx + lx, ly, 0.0), (sx + lx, ly, 0.42), 0.025, INK, 5)
        mb.box(sx + (0.20 if sx > 0 else -0.20), 0.0, 0.68, 0.06, 0.44, 0.42, WB_TEAK)
    for cx in (-0.20, 0.20):
        mb.lathe([(0.81, 0.06, 0.06, 0.0, cx), (0.94, 0.07, 0.07, 0.0, cx)], WB_RED, 10)
    out["PatioSet"] = mb.build_mesh("Furn_PatioSet", coll)

    # 3) Covered Glass Bus Stop Shelter (with map panel + bench)
    mb = MeshBuilder()
    mb.box(0.0, 0.0, 0.06, 3.2, 1.5, 0.12, CONCRETE)
    for sx in (-1.45, 1.45):
        mb.rod((sx, -0.60, 0.12), (sx, -0.60, 2.28), 0.06, STEEL_DARK, 8)
        mb.rod((sx, 0.55, 0.12), (sx, 0.55, 2.28), 0.06, STEEL_DARK, 8)
    mb.box(0.0, -0.60, 1.25, 2.8, 0.05, 1.95, WB_GLASS)
    mb.box(-1.45, 0.0, 1.25, 0.16, 1.15, 2.05, INK)
    mb.box(-1.36, 0.0, 1.28, 0.04, 0.92, 1.55, ARC_CYAN)  # Illuminated transit map
    mb.box(0.0, 0.0, 2.34, 3.3, 1.45, 0.14, WB_NAVY)
    mb.box(0.35, -0.22, 0.50, 1.75, 0.44, 0.08, WB_GOLD)  # Shelter bench
    for bx in (-0.35, 1.05):
        mb.rod((bx, -0.22, 0.12), (bx, -0.22, 0.46), 0.035, INK, 6)
    out["BusShelter"] = mb.build_mesh("Furn_BusShelter", coll)

    # 4) Boutique Display Plinth & Tailor Mannequin
    mb = MeshBuilder()
    mb.box(0.0, 0.0, 0.28, 0.95, 0.95, 0.56, WB_CREAM)
    mb.rod((0.0, 0.0, 0.56), (0.0, 0.0, 1.08), 0.035, CHROME, 8)
    mb.lathe([(1.06, 0.19, 0.14), (1.35, 0.21, 0.15), (1.55, 0.18, 0.13), (1.62, 0.08, 0.08)], WB_GOLD, 14)
    mb.oval(0.0, 0.0, 1.76, 0.12, 0.12, 0.14, WB_CREAM, n=12, m=5)
    out["Mannequin"] = mb.build_mesh("Furn_DisplayMannequin", coll)

    # 5) Diner Booth & Glowing Rainbow Jukebox
    mb = MeshBuilder()
    # Two red vinyl booths facing central cream/chrome table
    for sy in (-0.75, 0.75):
        mb.box(-0.45, sy, 0.28, 1.35, 0.52, 0.52, WB_RED)
        mb.box(-0.45, sy + (0.20 if sy > 0 else -0.20), 0.68, 1.35, 0.16, 0.65, WB_RED)
    mb.box(-0.45, 0.0, 0.74, 1.30, 0.75, 0.08, WB_CREAM)
    mb.rod((-0.45, 0.0, 0.0), (-0.45, 0.0, 0.72), 0.055, CHROME, 8)
    # Jukebox beside booth
    mb.box(0.85, 0.0, 0.68, 0.85, 0.62, 1.35, WB_TEAK)
    mb.oval(0.85, 0.0, 1.35, 0.42, 0.31, 0.36, WB_GOLD, n=14, m=5)
    mb.box(0.85, 0.32, 0.92, 0.62, 0.04, 0.85, HOT_PINK)
    mb.oval(0.85, 0.32, 1.38, 0.26, 0.04, 0.26, ARC_CYAN, n=12, m=4)
    out["DinerJukebox"] = mb.build_mesh("Furn_DinerBooth_Jukebox", coll)

    # 6) Office Desk Workstation & Potted Plant
    mb = MeshBuilder()
    mb.box(0.0, 0.0, 0.74, 1.65, 0.82, 0.08, WB_TEAK)
    for lx in (-0.74, 0.74):
        mb.box(lx, 0.0, 0.36, 0.08, 0.74, 0.72, STEEL_DARK)
    for mx in (-0.34, 0.34):
        mb.box(mx, -0.15, 1.05, 0.56, 0.05, 0.36, INK)
        mb.box(mx, -0.12, 1.05, 0.50, 0.02, 0.30, ARC_CYAN)
    mb.rod((0.0, 0.65, 0.0), (0.0, 0.65, 0.46), 0.04, CHROME, 8)
    mb.box(0.0, 0.65, 0.48, 0.48, 0.46, 0.08, WB_NAVY)
    mb.box(0.0, 0.86, 0.78, 0.46, 0.08, 0.54, WB_NAVY)
    # Potted plant
    mb.lathe([(0.0, 0.18, 0.18, 0.0, 1.15), (0.42, 0.22, 0.22, 0.0, 1.15)], WB_RED, 10)
    mb.oval(1.15, 0.0, 0.68, 0.32, 0.32, 0.34, WB_OLIVE, n=9, m=5)
    out["OfficeDesk"] = mb.build_mesh("Furn_OfficeDesk", coll)

    # 7) Tall Library Bookcase & Rolling Ladder (thin rear backboard so books are cleanly visible!)
    mb = MeshBuilder()
    mb.box(0.0, -0.14, 1.15, 1.55, 0.14, 2.30, WB_TEAK)  # Rear backplate
    for sx in (-0.74, 0.74):
        mb.box(sx, 0.02, 1.15, 0.08, 0.44, 2.30, WB_TEAK)
    mb.box(0.0, 0.02, 2.28, 1.56, 0.44, 0.08, WB_TEAK)
    cols = [WB_RED, WB_NAVY, WB_GOLD, EMERALD, HOT_PINK]
    for sz in (0.35, 0.82, 1.28, 1.75):
        mb.box(0.0, 0.02, sz, 1.44, 0.44, 0.06, WB_CREAM)
        for bk in range(7):
            mb.box(-0.56 + bk * 0.19, 0.06, sz + 0.18, 0.14, 0.28, 0.28, cols[(bk + int(sz * 10)) % 5])
    # Leaning Library Ladder
    for lx in (0.32, 0.68):
        mb.rod((lx, 0.52, 0.0), (lx, 0.24, 2.25), 0.022, WB_GOLD, 6)
    for r_i in range(6):
        t = (r_i + 1) / 6.5
        mb.rod((0.32, 0.52 - t * 0.28, t * 2.25), (0.68, 0.52 - t * 0.28, t * 2.25), 0.018, WB_GOLD, 5)
    out["Bookcase"] = mb.build_mesh("Furn_BookcaseLadder", coll)

    # 8) Plaza Tiered Park Fountain
    mb = MeshBuilder()
    mb.lathe([(0.0, 1.45, 1.45), (0.48, 1.45, 1.45), (0.48, 1.25, 1.25)], CONCRETE, 8)
    mb.oval(0.0, 0.0, 0.42, 1.22, 1.22, 0.06, WATER_BLUE, n=8, m=4)
    mb.rod((0.0, 0.0, 0.42), (0.0, 0.0, 1.45), 0.18, CONCRETE, 8)
    mb.oval(0.0, 0.0, 1.25, 0.68, 0.68, 0.12, CONCRETE, n=8, m=4)
    mb.cone(0.0, 0.0, 1.35, 0.12, 0.35, 0.55, ARC_CYAN, n=8)
    out["Fountain"] = mb.build_mesh("Furn_ParkFountain", coll)

    return out


def build_interactives(coll):
    out = {}

    # 9) Illuminated Bank ATM Kiosk
    mb = MeshBuilder()
    mb.box(0.0, 0.0, 0.92, 0.78, 0.68, 1.84, WB_NAVY)
    mb.box(0.0, 0.28, 1.42, 0.62, 0.14, 0.54, STEEL_GREY)
    mb.box(0.0, 0.36, 1.44, 0.46, 0.04, 0.36, ARC_CYAN)
    mb.box(-0.08, 0.36, 1.04, 0.28, 0.12, 0.14, CHROME)  # Keypad deck
    mb.box(0.18, 0.36, 1.04, 0.12, 0.04, 0.04, SCREEN_GREEN)  # Card slot
    mb.box(0.0, 0.36, 0.80, 0.38, 0.04, 0.10, INK)  # Cash dispense slot
    out["ATMKiosk"] = mb.build_mesh("Inter_ATMKiosk", coll)

    # 10) Glowing Drink / Snack Vending Machine
    mb = MeshBuilder()
    mb.box(0.0, 0.0, 0.98, 0.96, 0.78, 1.96, WB_RED)
    mb.box(-0.12, 0.39, 1.18, 0.56, 0.06, 1.18, BULB_GLOW)
    for rz in (0.75, 1.05, 1.35, 1.62):
        for rx in (-0.28, -0.12, 0.04):
            mb.box(rx, 0.42, rz, 0.10, 0.04, 0.16, ARC_CYAN if int((rx + 1) * 10) % 2 else HOT_PINK)
    mb.box(-0.12, 0.40, 0.32, 0.58, 0.05, 0.24, INK)
    out["Vending"] = mb.build_mesh("Inter_VendingMachine", coll)

    # 11) Retro Arcade Cabinet
    mb = MeshBuilder()
    mb.box(0.0, 0.0, 0.85, 0.72, 0.76, 1.70, WB_NAVY)
    mb.box(0.0, 0.36, 1.62, 0.68, 0.12, 0.26, HOT_PINK)  # Marquee
    mb.box(0.0, 0.22, 1.20, 0.58, 0.18, 0.48, ARC_CYAN, tilt_x=radians(-22))  # Screen
    mb.box(0.0, 0.42, 0.92, 0.68, 0.28, 0.08, WB_GOLD)  # Joystick deck
    mb.rod((-0.14, 0.46, 0.96), (-0.14, 0.46, 1.08), 0.015, INK, 6)
    mb.oval(-0.14, 0.46, 1.10, 0.032, 0.032, 0.032, WB_RED, n=8, m=4)
    out["ArcadeCab"] = mb.build_mesh("Inter_ArcadeCabinet", coll)

    # 12) EV Charger Station & Coin Parking Meter
    mb = MeshBuilder()
    mb.box(0.0, 0.0, 0.85, 0.44, 0.32, 1.70, STEEL_DARK)
    mb.box(0.0, 0.17, 1.38, 0.30, 0.04, 0.32, SCREEN_GREEN)
    mb.strand([(0.22, 0.0, 1.10, 0.025), (0.38, 0.10, 0.65, 0.025), (0.28, 0.15, 0.95, 0.025)], EMERALD, 6)
    # Classic Parking Meter beside it
    mb.rod((0.75, 0.0, 0.0), (0.75, 0.0, 1.05), 0.035, STEEL_GREY, 8)
    mb.oval(0.75, 0.0, 1.22, 0.12, 0.10, 0.18, STEEL_GREY, n=10, m=5)
    mb.box(0.75, 0.10, 1.24, 0.10, 0.03, 0.10, WB_GOLD)
    out["EVCharger"] = mb.build_mesh("Inter_EVCharger_Meter", coll)

    # 13) Street Mailbox & Newspaper Box Duo
    mb = MeshBuilder()
    mb.box(0.0, 0.0, 0.45, 0.56, 0.56, 0.85, WB_NAVY)
    mb.strand([(-0.28, 0.0, 0.92, 0.28), (0.28, 0.0, 0.92, 0.28)], WB_NAVY, 12)
    mb.box(0.0, 0.29, 0.85, 0.42, 0.04, 0.14, WB_RED)
    # Newspaper Box beside it
    mb.box(0.72, 0.0, 0.52, 0.46, 0.42, 1.04, WB_RED)
    mb.box(0.72, 0.22, 0.72, 0.34, 0.03, 0.38, WB_CREAM)
    out["Mailbox"] = mb.build_mesh("Inter_Mailbox_Newsstand", coll)

    # 14) Urban Bike-Share Docking Station (3 Cruiser Bikes + Tap Terminal)
    mb = MeshBuilder()
    mb.box(0.0, 0.0, 0.06, 2.8, 1.2, 0.12, STEEL_DARK)
    mb.box(-1.25, -0.35, 0.75, 0.32, 0.24, 1.35, INK)
    mb.box(-1.25, -0.22, 1.15, 0.24, 0.04, 0.28, ARC_CYAN)
    for bx in (-0.45, 0.35, 1.15):
        # Docked city bike (2 wheels + step-through teal frame + basket!)
        for wy in (-0.38, 0.42):
            mb.strand([(bx - 0.04, wy, 0.36, 0.28), (bx + 0.04, wy, 0.36, 0.28)], INK, 12)
        mb.rod((bx, -0.38, 0.36), (bx, 0.0, 0.72), 0.03, TEAL_BIKE, 6)
        mb.rod((bx, 0.0, 0.72), (bx, 0.42, 0.36), 0.03, TEAL_BIKE, 6)
        mb.rod((bx, 0.26, 0.62), (bx, 0.22, 0.92), 0.025, CHROME, 6)
        mb.box(bx, 0.32, 0.85, 0.26, 0.22, 0.16, WB_GOLD)  # Front basket
    out["BikeDock"] = mb.build_mesh("Inter_BikeShareDock", coll)

    # 15) Sidewalk Hot Dog Street Cart
    mb = MeshBuilder()
    mb.box(0.0, 0.0, 0.62, 1.45, 0.85, 0.68, CHROME)
    mb.box(0.0, 0.44, 0.62, 1.38, 0.04, 0.42, WB_RED)
    for wx in (-0.76, 0.76):
        mb.strand([(wx - 0.05, 0.0, 0.28, 0.28), (wx + 0.05, 0.0, 0.28, 0.28)], INK, 12)
    mb.rod((0.0, 0.0, 0.96), (0.0, 0.0, 2.28), 0.03, CHROME, 6)
    mb.cone(0.0, 0.0, 2.02, 1.05, 0.12, 0.42, WB_GOLD, n=10)
    mb.box(-0.32, 0.0, 1.00, 0.42, 0.36, 0.12, STEEL_GREY)
    mb.oval(0.35, 0.12, 1.04, 0.05, 0.05, 0.14, WB_RED, n=8, m=4)
    mb.oval(0.48, 0.12, 1.04, 0.05, 0.05, 0.14, WB_GOLD, n=8, m=4)
    out["HotDogCart"] = mb.build_mesh("Inter_HotDogCart", coll)

    # 16) Walk-In Photo Booth & Coin Payphone
    mb = MeshBuilder()
    mb.box(0.0, 0.0, 1.05, 1.25, 1.05, 2.10, WB_CREAM)
    mb.box(0.0, 0.0, 2.18, 1.30, 1.10, 0.24, WB_RED)
    mb.box(0.0, 0.56, 2.18, 1.05, 0.04, 0.16, BULB_GLOW)
    mb.box(0.0, 0.54, 0.92, 0.78, 0.04, 1.65, HOT_PINK)  # Privacy curtain!
    mb.box(-0.66, 0.15, 0.95, 0.08, 0.42, 0.52, STEEL_DARK)
    # Payphone kiosk pedestal next to booth
    mb.box(1.15, 0.0, 0.95, 0.52, 0.48, 1.85, WB_NAVY)
    mb.box(1.15, 0.26, 1.32, 0.36, 0.08, 0.46, CHROME)
    out["PhotoBooth"] = mb.build_mesh("Inter_PhotoBooth", coll)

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

    f_coll = bpy.data.collections.new("Furnishings")
    i_coll = bpy.data.collections.new("InteractiveObjects")
    for c in (f_coll, i_coll):
        scene.collection.children.link(c)

    furn = build_furnishings(f_coll)
    for idx, (k, ob) in enumerate(furn.items()):
        ob.location = (-12.25 + idx * 3.5, 3.0, 0.0)

    inter = build_interactives(i_coll)
    for idx, (k, ob) in enumerate(inter.items()):
        ob.location = (-11.2 + idx * 3.2, -3.0, 0.0)

    bpy.ops.export_scene.gltf(
        filepath=str(HERE / "CityLife_Furnishings_Interactives.glb"),
        export_format="GLB",
        export_yup=True,
        export_vertex_color="ACTIVE",
        export_apply=False,
    )

    all_objs = list(furn.values()) + list(inter.values())
    apply_preview_materials(
        all_objs, PREVIEW_PAL, "Furn",
        emissive_hexes=(ARC_CYAN, HOT_PINK, BULB_GLOW, SCREEN_GREEN),
    )

    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            space = area.spaces.active
            space.shading.color_type = "MATERIAL"
            space.overlay.show_overlays = False

    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "CityLife_Furnishings_Interactives.blend"), compress=True)
    print("Saved CityLife_Furnishings_Interactives.blend and .glb")


if __name__ == "__main__":
    main()
