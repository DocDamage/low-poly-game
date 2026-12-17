"""Build 32 Additional Distinct WorldBuilder Urban City NPCs:
  Row 1 (Commuters & Shoppers): Jogger, DogWalker, GroceryShopper, FashionShopper,
    CoffeeCommuter, SkateboardGirl, SeniorRetiree, SchoolStudent
  Row 2 (Civic & Trades): MailCarrier, ConstructionWorker, FirefighterOffDuty, ParamedicEMT,
    CrossingGuard, ParkRanger, WindowWasher, StreetSweeper
  Row 3 (Service & Culture): SousChef, Bartender, Librarian, ArtCurator,
    SushiChef, Florist, NewsAnchor, MuseumDocent
  Row 4 (Tech, Sports & Nightlife): VRDeveloper, DronePilot, YogaInstructor, TennisPlayer,
    SurferDude, GothClubber, JazzLover, UmbrellaCommuter

Outputs CityLife_MoreNPCs_32.blend and CityLife_MoreNPCs_32.glb.
Run with:
  blender --background --factory-startup --python-exit-code 1 --python tools/blender/CityLife/build_more_urban_npcs.py
"""
from pathlib import Path
from math import sin, cos, pi, tau, radians
import bpy
import bmesh
from mathutils import Vector

HERE = Path(__file__).resolve().parent

SKIN, HAIR, COAT, PANTS, TRIM, IRIS, KNIT, WHISKERS, BLUSH = range(1, 10)
INK = "221d28"
EYE_WHITE = "fffaf2"
EYE_GLINT = "e6f6ff"
TEETH = "fff8e4"
LIP = "8e4538"
SHADE_LENS = "1b2432"
GOLD = "e5b85c"
SILVER = "cfd6e2"
STEEL_GREY = "7c8594"
STEEL_DARK = "393f4d"
IVORY = "f3eee2"
WOOD_WARM = "9b683e"
DENIM = "344662"
RED = "c82b32"
BLUE = "245aa8"
ORANGE = "ee6c22"
LIME = "8ee238"
CYAN = "4ef0ff"
PINK = "e25ca8"
LEAF = "3b7a48"
KRAFT = "c69e6a"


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

    @staticmethod
    def shade(code, value):
        return (code, value)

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

    def lathe(self, spec, col, n=18):
        rows = []
        for entry in spec:
            z, rx, ry = entry[0], entry[1], entry[2]
            y_off = entry[3] if len(entry) > 3 else 0.0
            x_off = entry[4] if len(entry) > 4 else 0.0
            rows.append([(x_off + rx * cos(t * tau / n), y_off + ry * sin(t * tau / n), z) for t in range(n)])
        self.surface(rows, col)

    def band(self, z, rx, ry, h, col, y_off=0.0, x_off=0.0, n=18):
        self.lathe([(z, rx, ry, y_off, x_off), (z + h, rx, ry, y_off, x_off)], col, n)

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

    def strand(self, path, col, n=6):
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


def build_face(mb, cfg):
    mb.lathe([
        (0.000, 0.064, 0.067, 0.035), (0.026, 0.150, 0.132, 0.033), (0.088, 0.222, 0.181, 0.023),
        (0.150, 0.254, 0.210, 0.012), (0.238, 0.260, 0.218, 0.003), (0.337, 0.248, 0.210, 0.000),
        (0.433, 0.208, 0.178, 0.000), (0.483, 0.140, 0.120, 0.000), (0.506, 0.080, 0.074, 0.000),
    ], SKIN, 22)
    for s in (-1, 1):
        mb.oval(s * 0.254, 0.0, 0.160, 0.046, 0.034, 0.064, SKIN)
        mb.oval(s * 0.265, 0.028, 0.160, 0.020, 0.009, 0.034, BLUSH)
        mb.oval(s * 0.152, 0.182, 0.126, 0.038, 0.009, 0.017, BLUSH, tilt_y=0.12 * s)
        x = s * 0.102
        mb.oval(x, 0.206, 0.202, 0.046, 0.024, 0.066, INK, tilt_y=s * 0.04, n=12, m=7)
        mb.oval(x, 0.226, 0.195, 0.033, 0.008, 0.048, IRIS, tilt_y=s * 0.04, n=10)
        mb.oval(x, 0.234, 0.203, 0.021, 0.005, 0.036, INK)
        mb.oval(x - 0.012, 0.241, 0.226, 0.012, 0.003, 0.013, EYE_WHITE)
        mb.oval(x + 0.015, 0.236, 0.177, 0.006, 0.003, 0.006, EYE_GLINT, n=6, m=4)
        mb.strand([(s * 0.048, 0.216, 0.278, 0.008), (s * 0.090, 0.211, 0.294, 0.014), (s * 0.138, 0.188, 0.289, 0.011)], mb.shade(HAIR, 0.74), 5)

    mb.oval(0.0, 0.219, 0.146, 0.031, 0.030, 0.023, SKIN)
    if cfg.get("smile"):
        mb.strand([(-0.044, 0.206, 0.098, 0.004), (-0.018, 0.213, 0.084, 0.006),
                   (0.018, 0.213, 0.084, 0.006), (0.044, 0.206, 0.098, 0.004)], LIP, 5)
        mb.oval(0.0, 0.214, 0.092, 0.029, 0.004, 0.009, TEETH)
    else:
        mb.strand([(-0.040, 0.208, 0.089, 0.004), (-0.010, 0.213, 0.087, 0.006),
                   (0.020, 0.212, 0.090, 0.006), (0.042, 0.206, 0.098, 0.004)], LIP, 5)

    if cfg.get("beard"):
        mb.lathe([(-0.006, 0.068, 0.070, 0.036), (0.024, 0.168, 0.134, 0.033), (0.064, 0.208, 0.162, 0.024)], mb.shade(WHISKERS, 0.86), 18)
    if cfg.get("stache") or cfg.get("beard"):
        for s in (-1, 1):
            mb.strand([(0.0, 0.224, 0.114, 0.011), (0.046 * s, 0.233, 0.110, 0.014), (0.078 * s, 0.218, 0.096, 0.007)], WHISKERS, 5)

    g = cfg.get("glasses")
    if g == "vr":
        mb.box(0.0, 0.258, 0.205, 0.34, 0.11, 0.13, IVORY)
        mb.box(0.0, 0.312, 0.205, 0.26, 0.02, 0.06, CYAN)
        mb.band(0.20, 0.268, 0.225, 0.04, INK, n=18)
    elif g:
        fc = GOLD if g in ("wire", "round") else INK
        for s in (-1, 1):
            path = [(s * 0.106 + 0.080 * cos(j * tau / 16), 0.264 - 0.05 * abs(s * 0.106 + 0.080 * cos(j * tau / 16)),
                     0.202 + 0.064 * sin(j * tau / 16), 0.007) for j in range(17)]
            mb.strand(path, fc, 5)
            mb.rod((s * 0.186, 0.252, 0.214), (s * 0.255, 0.02, 0.205), 0.006, fc, 5)
            if g == "shades":
                mb.oval(s * 0.106, 0.250, 0.202, 0.072, 0.015, 0.058, SHADE_LENS, n=12, m=4)
        mb.rod((-0.028, 0.265, 0.218), (0.028, 0.265, 0.218), 0.006, fc, 5)


def add_headgear(mb, cfg):
    hat = cfg.get("hat", "crop")
    mb.oval(0.0, -0.070, 0.275, 0.272, 0.194, 0.248, HAIR, n=14, m=8)
    for s in (-1, 1):
        mb.oval(s * 0.240, 0.064, 0.290, 0.038, 0.062, 0.105, HAIR, tilt_y=0.14 * s)

    if hat == "hardhat":
        mb.lathe([(0.34, 0.30, 0.265), (0.48, 0.275, 0.24), (0.56, 0.16, 0.14)], ORANGE, 20)
        mb.box(0.0, 0.0, 0.48, 0.08, 0.38, 0.14, ORANGE)
        mb.oval(0.0, 0.22, 0.34, 0.24, 0.14, 0.02, ORANGE, n=16, m=4)
    elif hat == "ranger":
        mb.oval(0.0, 0.0, 0.355, 0.45, 0.41, 0.022, TRIM, n=22)
        mb.lathe([(0.355, 0.28, 0.24), (0.54, 0.22, 0.19)], TRIM, 18)
        mb.band(0.365, 0.285, 0.245, 0.04, INK, n=18)
    elif hat == "chef":
        mb.band(0.33, 0.285, 0.245, 0.10, IVORY, n=20)
        mb.oval(0.0, 0.0, 0.50, 0.31, 0.27, 0.15, IVORY, n=16, m=6)
    elif hat == "sunhat":
        mb.oval(0.0, 0.0, 0.355, 0.52, 0.48, 0.020, TRIM, n=24)
        mb.lathe([(0.355, 0.28, 0.24), (0.50, 0.20, 0.18)], TRIM, 18)
        mb.band(0.36, 0.285, 0.245, 0.04, COAT, n=18)
    elif hat == "bun":
        mb.lathe([(0.325, 0.274, 0.234), (0.425, 0.264, 0.224), (0.510, 0.195, 0.165)], HAIR, 18)
        mb.oval(0.0, -0.18, 0.44, 0.13, 0.13, 0.13, HAIR, n=12, m=6)
    elif hat == "ponytail":
        mb.lathe([(0.325, 0.274, 0.234), (0.425, 0.264, 0.224), (0.510, 0.195, 0.165)], HAIR, 18)
        mb.strand([(0.0, -0.22, 0.38, 0.05), (0.0, -0.32, 0.24, 0.06), (0.0, -0.34, 0.08, 0.04)], HAIR, 7)
    elif hat == "afro":
        mb.oval(0.0, -0.05, 0.42, 0.36, 0.32, 0.28, HAIR, n=16, m=9)
    elif hat == "sweatband":
        mb.lathe([(0.325, 0.274, 0.234), (0.425, 0.264, 0.224), (0.510, 0.195, 0.165)], HAIR, 18)
        mb.band(0.325, 0.282, 0.242, 0.055, TRIM, n=20)
    elif hat == "newsboy":
        mb.oval(0.0, 0.02, 0.40, 0.32, 0.30, 0.11, COAT, n=18, m=6)
        mb.oval(0.0, 0.22, 0.34, 0.22, 0.15, 0.02, COAT, n=16, m=4)
    elif hat == "porkpie":
        mb.oval(0.0, 0.0, 0.355, 0.38, 0.35, 0.02, COAT, n=20)
        mb.lathe([(0.355, 0.27, 0.24), (0.47, 0.25, 0.22)], COAT, 18)
        mb.band(0.36, 0.275, 0.245, 0.04, TRIM, n=18)
    elif hat == "back_cap":
        mb.lathe([(0.320, 0.298, 0.258), (0.455, 0.278, 0.248), (0.562, 0.205, 0.175)], COAT, 20)
        mb.oval(0.0, -0.228, 0.326, 0.225, 0.175, 0.022, TRIM, n=18)
    elif hat == "cap":
        mb.lathe([(0.320, 0.298, 0.258), (0.455, 0.278, 0.248), (0.562, 0.205, 0.175)], COAT, 20)
        mb.oval(0.0, 0.228, 0.326, 0.236, 0.175, 0.022, TRIM, n=18)
    elif hat == "beanie":
        mb.lathe([(0.312, 0.282, 0.244), (0.418, 0.308, 0.270), (0.535, 0.258, 0.220), (0.615, 0.145, 0.125, -0.04)], KNIT, 20)
        mb.band(0.312, 0.306, 0.268, 0.092, TRIM, n=20)
    elif hat == "rainhat":
        mb.oval(0.0, 0.0, 0.355, 0.44, 0.42, 0.025, COAT, n=20)
        mb.lathe([(0.355, 0.28, 0.24), (0.50, 0.22, 0.20)], COAT, 18)
    elif hat == "headphones":
        mb.lathe([(0.325, 0.274, 0.234), (0.425, 0.264, 0.224), (0.510, 0.195, 0.165)], HAIR, 18)
        for s in (-1, 1):
            mb.oval(s * 0.27, 0.0, 0.18, 0.045, 0.075, 0.085, TRIM, n=10, m=5)
        mb.strand([(-0.27, 0.0, 0.24, 0.018), (0.0, 0.0, 0.56, 0.018), (0.27, 0.0, 0.24, 0.018)], INK, 7)
    else:
        mb.lathe([(0.325, 0.276, 0.236), (0.425, 0.266, 0.226), (0.510, 0.195, 0.168)], HAIR, 18)


def build_npc(coll, cfg):
    parts = {}
    mb = MeshBuilder()
    tag = cfg["id"]
    outfit = cfg["outfit"]
    w_w, w_c = 0.194, 0.218

    # 1. Chest
    if outfit == "hivis":
        mb.lathe([(-0.040, w_w, 0.146), (0.065, w_w + 0.004, 0.149), (0.255, w_w + 0.004, 0.148),
                  (0.390, w_c, 0.144), (0.458, 0.196, 0.125), (0.498, 0.104, 0.095)], KNIT, 18)
        mb.lathe([(0.462, 0.088, 0.082), (0.567, 0.075, 0.073)], SKIN, 14)
        mb.box(0.0, 0.0, 0.20, 0.44, 0.32, 0.46, COAT)
        mb.band(0.14, w_w + 0.025, 0.17, 0.045, SILVER, n=18)
        arm_c = KNIT
    elif outfit == "apron":
        mb.lathe([(-0.040, w_w, 0.146), (0.065, w_w + 0.004, 0.149), (0.255, w_w + 0.004, 0.148),
                  (0.390, w_c, 0.144), (0.458, 0.196, 0.125), (0.498, 0.104, 0.095)], KNIT, 18)
        mb.lathe([(0.462, 0.088, 0.082), (0.567, 0.075, 0.073)], SKIN, 14)
        mb.box(0.0, 0.155, 0.18, 0.28, 0.04, 0.44, TRIM)
        arm_c = KNIT
    elif outfit == "blazer":
        mb.lathe([(-0.040, w_w, 0.146), (0.065, w_w + 0.004, 0.149), (0.255, w_w + 0.004, 0.148),
                  (0.390, w_c, 0.144), (0.458, 0.196, 0.125), (0.498, 0.104, 0.095)], COAT, 18)
        mb.lathe([(0.462, 0.088, 0.082), (0.567, 0.075, 0.073)], SKIN, 14)
        mb.box(0.0, 0.152, 0.30, 0.12, 0.025, 0.32, IVORY)
        mb.box(0.0, 0.165, 0.26, 0.045, 0.020, 0.28, TRIM)
        arm_c = COAT
    elif outfit == "cardigan":
        mb.lathe([(-0.040, w_w, 0.146), (0.065, w_w + 0.004, 0.149), (0.255, w_w + 0.004, 0.148),
                  (0.390, w_c, 0.144), (0.458, 0.196, 0.125), (0.498, 0.104, 0.095)], IVORY, 18)
        mb.lathe([(0.462, 0.088, 0.082), (0.567, 0.075, 0.073)], SKIN, 14)
        for s in (-1, 1):
            mb.box(s * 0.13, 0.0, 0.19, 0.14, 0.31, 0.48, COAT)
        mb.box(0.0, -0.14, 0.19, 0.36, 0.06, 0.48, COAT)
        arm_c = COAT
    else:
        mb.lathe([(-0.040, w_w, 0.146), (0.065, w_w + 0.004, 0.149), (0.255, w_w + 0.004, 0.148),
                  (0.390, w_c, 0.144), (0.458, 0.196, 0.125), (0.498, 0.104, 0.095)], COAT, 18)
        mb.lathe([(0.462, 0.088, 0.082), (0.567, 0.075, 0.073)], SKIN, 14)
        mb.band(0.18, w_w + 0.008, 0.154, 0.05, TRIM, n=18)
        arm_c = COAT

    if cfg.get("backpack"):
        mb.oval(0.0, -0.21, 0.24, 0.17, 0.10, 0.22, TRIM, n=10, m=5)
    if cfg.get("satchel"):
        mb.box(0.24, 0.0, -0.02, 0.14, 0.32, 0.26, TRIM)
    if cfg.get("scarf"):
        mb.lathe([(0.44, 0.16, 0.14), (0.50, 0.15, 0.13)], TRIM, 16)
        mb.box(0.06, 0.16, 0.28, 0.09, 0.04, 0.28, TRIM)

    parts["Chest"] = mb.build_mesh(f"{tag}_Chest", coll)

    # 2. Head
    build_face(mb, cfg)
    add_headgear(mb, cfg)
    parts["Head"] = mb.build_mesh(f"{tag}_Head", coll)

    # 3. Arms & Hands + Everyday Props!
    prop = cfg.get("prop")
    for s in (-1, 1):
        side = "Arm_L" if s > 0 else "Arm_R"
        mb.lathe([(0.038, 0.042, 0.046), (0.022, 0.066, 0.072), (-0.035, 0.086, 0.092),
                  (-0.185, 0.076, 0.082), (-0.280, 0.072, 0.076)], arm_c, 14)
        parts[side] = mb.build_mesh(f"{tag}_{side}", coll)

        side_h = "Hand_L" if s > 0 else "Hand_R"
        mb.lathe([(0.015, 0.066, 0.070), (-0.105, 0.068, 0.072), (-0.205, 0.056, 0.060)], arm_c, 12)
        mb.band(-0.228, 0.058, 0.062, 0.028, TRIM, n=12)
        mb.oval(0.0, 0.0, -0.281, 0.050, 0.059, 0.080, SKIN, n=9, m=5)

        if s < 0 and prop == "grocery":
            mb.box(-0.04, 0.08, -0.34, 0.16, 0.28, 0.34, KRAFT)
            mb.oval(-0.04, 0.12, -0.14, 0.04, 0.04, 0.12, GOLD, n=8, m=4)
        elif s < 0 and prop == "shopbags":
            mb.box(-0.08, 0.0, -0.44, 0.10, 0.28, 0.28, PINK)
        elif s < 0 and prop == "umbrella":
            mb.rod((0.0, 0.05, -0.32), (0.0, 0.05, 0.56), 0.018, INK, 6)
            mb.cone(0.0, 0.05, 0.42, 0.58, 0.05, 0.26, TRIM, n=10)
        elif s < 0 and prop == "stop_sign":
            mb.rod((0.0, 0.05, -0.40), (0.0, 0.05, 0.46), 0.020, STEEL_GREY, 6)
            mb.oval(0.0, 0.05, 0.56, 0.22, 0.03, 0.22, RED, n=8, m=4)
        elif s < 0 and prop == "broom":
            mb.rod((0.0, 0.05, -0.58), (0.0, 0.05, 0.48), 0.018, WOOD_WARM, 6)
            mb.box(0.0, 0.05, -0.60, 0.36, 0.10, 0.12, ORANGE)
        elif s < 0 and prop == "bouquet":
            mb.cone(0.0, 0.16, -0.32, 0.04, 0.14, 0.22, KRAFT, tilt_x=radians(30), n=8)
            for fx, fy, fc in [(-0.04, 0.22, PINK), (0.04, 0.24, GOLD), (0.0, 0.26, RED)]:
                mb.oval(fx, fy, -0.14, 0.045, 0.045, 0.045, fc, n=7, m=4)
        elif s < 0 and prop == "tennis":
            mb.rod((0.0, 0.05, -0.28), (0.0, 0.28, -0.28), 0.015, INK, 6)
            mb.oval(0.0, 0.42, -0.28, 0.13, 0.16, 0.02, LIME, n=10, m=4)
        elif s < 0 and prop == "surfboard":
            mb.oval(-0.10, 0.05, -0.25, 0.035, 0.55, 0.18, CYAN, n=10, m=5)
        elif s < 0 and prop == "coffee":
            mb.lathe([(-0.26, 0.038, 0.038, 0.05), (-0.12, 0.048, 0.048, 0.05)], IVORY, 10)
        elif s < 0 and prop == "newsmic":
            mb.rod((0.0, 0.01, -0.29), (0.0, 0.24, -0.17), 0.018, INK, 7)
            mb.box(0.0, 0.26, -0.15, 0.09, 0.09, 0.09, RED)
        elif s < 0 and prop == "drone_rc":
            mb.box(0.0, 0.18, -0.24, 0.24, 0.14, 0.06, STEEL_DARK)
            mb.rod((-0.07, 0.22, -0.21), (-0.07, 0.22, -0.10), 0.008, CHROME if 'CHROME' in globals() else SILVER, 5)
            mb.rod((0.07, 0.22, -0.21), (0.07, 0.22, -0.10), 0.008, SILVER, 5)
        elif s < 0 and prop == "yoga":
            mb.strand([(-0.08, -0.18, -0.24, 0.085), (-0.08, 0.24, -0.24, 0.085)], PINK, 10)
        elif s < 0 and prop == "cane":
            mb.rod((0.0, 0.06, -0.24), (0.0, 0.06, -0.95), 0.016, WOOD_WARM, 6)
        elif s < 0 and prop == "vinyl":
            mb.box(-0.06, 0.04, -0.32, 0.03, 0.34, 0.34, GOLD)
        elif s < 0 and prop == "book":
            mb.box(0.0, 0.18, -0.26, 0.22, 0.16, 0.06, BLUE)
        elif s < 0 and prop == "shaker":
            mb.lathe([(-0.28, 0.038, 0.038, 0.06), (-0.12, 0.048, 0.048, 0.06)], SILVER, 10)
        elif s < 0 and prop == "medkit":
            mb.box(-0.06, 0.0, -0.44, 0.10, 0.34, 0.24, ORANGE)
        elif s < 0 and prop == "wrench":
            mb.rod((0.0, 0.04, -0.28), (0.0, 0.36, -0.24), 0.018, STEEL_GREY, 7)

        parts[side_h] = mb.build_mesh(f"{tag}_{side_h}", coll)

    # 4. Legs & Shoes
    for s in (-1, 1):
        side = "Thigh_L" if s > 0 else "Thigh_R"
        mb.lathe([(0.072, 0.108, 0.126), (-0.055, 0.108, 0.122), (-0.220, 0.100, 0.110), (-0.376, 0.094, 0.098)], PANTS, 14)
        parts[side] = mb.build_mesh(f"{tag}_{side}", coll)

        side_c = "Calf_L" if s > 0 else "Calf_R"
        mb.lathe([(0.036, 0.094, 0.098), (-0.140, 0.088, 0.090), (-0.335, 0.082, 0.084)], PANTS, 14)
        mb.oval(0.0, 0.060, -0.368, 0.090, 0.156, 0.058, INK, n=12, m=7)
        parts[side_c] = mb.build_mesh(f"{tag}_{side_c}", coll)

    return parts


def assemble_character(name, parts, pos, rot_z, coll, pose_fn=None):
    hips = bpy.data.objects.new(f"{name}_Hips", None)
    coll.objects.link(hips)
    hips.location = (pos[0], pos[1], 0.798)
    hips.rotation_euler = (0.0, 0.0, rot_z)
    chest = parts["Chest"]
    chest.parent = hips
    head = parts["Head"]
    head.parent = chest
    head.location = (0.0, 0.0, 0.542)
    head.scale = (1.13, 1.13, 1.13)
    for s, suffix in ((1, "L"), (-1, "R")):
        arm = parts[f"Arm_{suffix}"]
        arm.parent = chest
        arm.location = (0.214 * s, 0.0, 0.422)
        arm.rotation_euler = (0.0, -0.113 * s, 0.0)
        hand = parts[f"Hand_{suffix}"]
        hand.parent = arm
        hand.location = (0.0, 0.0, -0.270)
        hand.rotation_euler = (0.19, 0.0, 0.0)
        thigh = parts[f"Thigh_{suffix}"]
        thigh.parent = hips
        thigh.location = (0.094 * s, 0.0, 0.0)
        calf = parts[f"Calf_{suffix}"]
        calf.parent = thigh
        calf.location = (0.0, 0.0, -0.360)
    if pose_fn:
        pose_fn(hips, parts)
    return hips


def p_hold(h, p):
    p["Arm_R"].rotation_euler = (radians(34), radians(10), 0.0)
    p["Hand_R"].rotation_euler = (radians(38), 0.0, 0.0)

def p_mic(h, p):
    p["Arm_R"].rotation_euler = (radians(38), radians(16), 0.0)
    p["Hand_R"].rotation_euler = (radians(34), radians(-22), 0.0)

def p_wave(h, p):
    p["Arm_L"].rotation_euler = (radians(42), radians(-18), 0.0)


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
                if slot == BLUSH:
                    sk = pal[SKIN]
                    base = (sk[0], sk[1] * 0.63, sk[2] * 0.61)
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
    coll = bpy.data.collections.new("MoreUrbanNPCs")
    scene.collection.children.link(coll)

    skins = ["ffc99c", "f2b98f", "edb18c", "e7a777", "d88e61", "bf7651", "ad6849", "935940", "73432f"]
    hairs = ["221d24", "462e27", "8a4220", "d49844", "c8b8a4", "ded2c4", "a34a28", "5e3a2e"]
    irises = ["5684b5", "5f805c", "ae8050", "75564b", "779997"]

    specs = [
        # Row 1 (Y = +4.5): Commuters & Shoppers
        ("NPC_01_MorningJogger",   "hivis",    "sweatband",  None,     "coffee",    p_hold, {"smile": True}, BLUE, LIME, INK),
        ("NPC_02_DogWalker",       "casual",   "beanie",     "wire",   None,        p_wave, {"scarf": True}, LEAF, ORANGE, DENIM),
        ("NPC_03_GroceryShopper",  "cardigan", "bun",        "round",  "grocery",   p_hold, {"smile": True}, "a84836", GOLD, DENIM),
        ("NPC_04_FashionShopper",  "blazer",   "sunhat",     "shades", "shopbags",  None,   {"scarf": True}, PINK, IVORY, INK),
        ("NPC_05_CoffeeCommuter",  "cardigan", "afro",       None,     "coffee",    p_hold, {"scarf": True}, DENIM, RED, INK),
        ("NPC_06_SkateboardGirl",  "casual",   "back_cap",   None,     "yoga",      None,   {"backpack": True}, CYAN, PINK, DENIM),
        ("NPC_07_SeniorRetiree",   "cardigan", "newsboy",    "wire",   "cane",      None,   {"stache": True}, "7d6854", IVORY, "2a2e38"),
        ("NPC_08_SchoolStudent",   "blazer",   "crop",       "round",  "book",      p_hold, {"backpack": True}, BLUE, RED, STEEL_DARK),

        # Row 2 (Y = +1.5): Civic & Trades Workers
        ("NPC_09_MailCarrier",     "casual",   "cap",        None,     None,        p_wave, {"satchel": True}, "4a88c8", IVORY, BLUE),
        ("NPC_10_Construction",    "hivis",    "hardhat",    None,     "wrench",    p_hold, {"beard": True}, LIME, DENIM, DENIM),
        ("NPC_11_FireOffDuty",     "casual",   "cap",        None,     None,        p_hold, {"stache": True}, RED, GOLD, INK),
        ("NPC_12_ParamedicEMT",    "casual",   "cap",        "shades", "medkit",    None,   {"smile": True}, BLUE, IVORY, BLUE),
        ("NPC_13_CrossingGuard",   "hivis",    "cap",        None,     "stop_sign", p_hold, {"smile": True}, ORANGE, INK, INK),
        ("NPC_14_ParkRanger",      "blazer",   "ranger",     None,     None,        p_wave, {"beard": True}, LEAF, WOOD_WARM, LEAF),
        ("NPC_15_WindowWasher",    "apron",    "beanie",     None,     "wrench",    p_hold, {}, BLUE, DENIM, BLUE),
        ("NPC_16_StreetSweeper",   "hivis",    "cap",        None,     "broom",     p_hold, {"stache": True}, LIME, ORANGE, INK),

        # Row 3 (Y = -1.5): Service & Culture Citizens
        ("NPC_17_SousChef",        "apron",    "chef",       None,     "coffee",    p_hold, {"stache": True}, IVORY, RED, INK),
        ("NPC_18_Bartender",       "blazer",   "crop",       None,     "shaker",    p_hold, {"smile": True}, INK, RED, INK),
        ("NPC_19_Librarian",       "cardigan", "bun",        "round",  "book",      p_hold, {}, GOLD, LEAF, INK),
        ("NPC_20_ArtCurator",      "casual",   "crop",       "round",  "book",      p_hold, {"scarf": True}, INK, SILVER, INK),
        ("NPC_21_SushiChef",       "apron",    "sweatband",  None,     None,        p_hold, {"smile": True}, BLUE, IVORY, INK),
        ("NPC_22_Florist",         "apron",    "sunhat",     None,     "bouquet",   p_hold, {"smile": True}, IVORY, LEAF, DENIM),
        ("NPC_23_NewsAnchor",      "blazer",   "ponytail",   None,     "newsmic",   p_mic,  {"smile": True}, RED, IVORY, RED),
        ("NPC_24_MuseumDocent",    "blazer",   "crop",       "wire",   "book",      p_hold, {}, KRAFT, BLUE, "3c342e"),

        # Row 4 (Y = -4.5): Tech, Sports & Nightlife
        ("NPC_25_VRDeveloper",     "casual",   "crop",       "vr",     "drone_rc",  p_hold, {"backpack": True}, STEEL_DARK, CYAN, INK),
        ("NPC_26_DronePilot",      "hivis",    "cap",        "shades", "drone_rc",  p_hold, {}, ORANGE, STEEL_DARK, DENIM),
        ("NPC_27_YogaInstructor",  "casual",   "ponytail",   None,     "yoga",      p_wave, {"smile": True}, "36a89c", PINK, INK),
        ("NPC_28_TennisPlayer",    "casual",   "sweatband",  None,     "tennis",    p_hold, {"smile": True}, IVORY, LIME, IVORY),
        ("NPC_29_SurferDude",      "casual",   "crop",       "shades", "surfboard", None,   {"smile": True}, ORANGE, CYAN, KRAFT),
        ("NPC_30_GothClubber",     "blazer",   "crop",       "shades", None,        p_wave, {}, INK, PINK, INK),
        ("NPC_31_JazzLover",       "blazer",   "porkpie",    "wire",   "vinyl",     None,   {"beard": True}, "761d34", GOLD, INK),
        ("NPC_32_UmbrellaCommuter","casual",   "rainhat",    None,     "umbrella",  p_hold, {}, GOLD, BLUE, BLUE),
    ]

    batches = []
    for idx, (nid, outfit, hat, glasses, prop, pose, extra, c_col, t_col, p_col) in enumerate(specs):
        row = idx // 8
        col = idx % 8
        pos = (-6.3 + col * 1.8, 4.5 - row * 3.0)
        cfg = {
            "id": nid, "outfit": outfit, "hat": hat, "glasses": glasses, "prop": prop, **extra
        }
        parts = build_npc(coll, cfg)
        assemble_character(nid, parts, pos, 0.0, coll, pose_fn=pose)
        hair_c = hairs[idx % len(hairs)]
        if nid == "NPC_07_SeniorRetiree":
            hair_c = "ded2c4"
        elif nid == "NPC_30_GothClubber":
            hair_c = PINK
        pal = {
            SKIN: skins[idx % len(skins)], HAIR: hair_c, WHISKERS: hair_c,
            IRIS: irises[idx % len(irises)], BLUSH: "d88269",
            COAT: c_col, PANTS: p_col, TRIM: t_col, KNIT: IVORY,
        }
        batches.append((list(parts.values()), pal, nid))

    bpy.ops.export_scene.gltf(
        filepath=str(HERE / "CityLife_MoreNPCs_32.glb"),
        export_format="GLB",
        export_yup=True,
        export_vertex_color="ACTIVE",
        export_apply=False,
    )

    for objs, pal, tag in batches:
        apply_preview_materials(objs, pal, tag, emissive_hexes=(CYAN,))

    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            space = area.spaces.active
            space.shading.color_type = "MATERIAL"
            space.overlay.show_overlays = False

    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "CityLife_MoreNPCs_32.blend"), compress=True)
    print(f"Saved CityLife_MoreNPCs_32.blend and .glb ({len(specs)} NPCs)")


if __name__ == "__main__":
    main()
