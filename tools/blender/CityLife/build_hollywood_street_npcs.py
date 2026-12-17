"""Build WorldBuilder Extensive City Life — 20 NPC & Hollywood Blvd Street Performers:
  Hollywood Blvd Performers (12):
    - Perf_SilverStatue, Perf_GoldRoman, Perf_SuperheroCap, Perf_CyberBot,
      Perf_GalacticKnight, Perf_RetroElvis, Perf_PopMoonwalk, Perf_Magician,
      Perf_Juggler, Perf_Caricaturist, Perf_Busker, Perf_Breakdancer
  Everyday Urban City NPCs (8):
    - NPC_BikeCourier, NPC_TourGuide, NPC_Paparazzi, NPC_BusinessExec,
      NPC_Barista, NPC_FoodVendor, NPC_SkateTeen, NPC_Tourist

Matches HarborCast / resident.gd pivots and Wardrobe shader vertex colors.
Outputs CityLife_NPCs_HollywoodPerformers.blend and .glb.
Run with:
  blender --background --factory-startup --python-exit-code 1 --python tools/blender/CityLife/build_hollywood_street_npcs.py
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
BRONZE = "c98e46"
STEEL_GREY = "7c8594"
STEEL_DARK = "393f4d"
IVORY = "f3eee2"
WOOD_WARM = "9b683e"
DENIM = "344662"
HERO_RED = "c82b32"
HERO_BLUE = "245aa8"
SABER_RED = "ff2e44"
ARC_CYAN = "4ef0ff"
NEON_LIME = "96e23c"
HOT_PINK = "df4ca0"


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

    def lathe(self, spec, col, n=20):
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

    def band(self, z, rx, ry, h, col, y_off=0.0, x_off=0.0, n=20):
        self.lathe([(z, rx, ry, y_off, x_off), (z + h, rx, ry, y_off, x_off)], col, n)

    def oval(self, x, y, z, rx, ry, rz, col, tilt_y=0.0, tilt_x=0.0, tilt_z=0.0, n=10, m=6):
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

    def rod(self, a, b, r, col, n=8):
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


def build_face(mb, cfg):
    head_c = SKIN
    mb.lathe([
        (0.000, 0.064, 0.067, 0.035),
        (0.026, 0.150, 0.132, 0.033),
        (0.088, 0.222, 0.181, 0.023),
        (0.150, 0.254, 0.210, 0.012),
        (0.238, 0.260, 0.218, 0.003),
        (0.337, 0.248, 0.210, 0.000),
        (0.433, 0.208, 0.178, 0.000),
        (0.483, 0.140, 0.120, 0.000),
        (0.506, 0.080, 0.074, 0.000),
    ], head_c, 24)

    for s in (-1, 1):
        mb.oval(s * 0.254, 0.0, 0.160, 0.046, 0.034, 0.064, head_c)
        if not cfg.get("monochrome"):
            mb.oval(s * 0.265, 0.028, 0.160, 0.020, 0.009, 0.034, BLUSH)
            mb.oval(s * 0.152, 0.182, 0.126, 0.038, 0.009, 0.017, BLUSH, tilt_y=0.12 * s)

    for s in (-1, 1):
        x = s * 0.102
        mb.oval(x, 0.206, 0.202, 0.046, 0.024, 0.066, INK, tilt_y=s * 0.04, n=14, m=8)
        mb.oval(x, 0.226, 0.195, 0.033, 0.008, 0.048, IRIS, tilt_y=s * 0.04, n=12)
        mb.oval(x, 0.234, 0.203, 0.021, 0.005, 0.036, INK)
        mb.oval(x - 0.012, 0.241, 0.226, 0.012, 0.003, 0.013, EYE_WHITE)
        mb.oval(x + 0.015, 0.236, 0.177, 0.006, 0.003, 0.006, EYE_GLINT, n=6, m=4)
        mb.strand([(s * 0.048, 0.216, 0.278, 0.008), (s * 0.090, 0.211, 0.294, 0.014), (s * 0.138, 0.188, 0.289, 0.011)], mb.shade(HAIR, 0.74), 6)

    mb.oval(0.0, 0.219, 0.146, 0.031, 0.030, 0.023, head_c)
    if cfg.get("smile"):
        mb.strand([(-0.044, 0.206, 0.098, 0.004), (-0.018, 0.213, 0.084, 0.006),
                   (0.018, 0.213, 0.084, 0.006), (0.044, 0.206, 0.098, 0.004)], LIP, 6)
        mb.oval(0.0, 0.214, 0.092, 0.029, 0.004, 0.009, TEETH)
    else:
        mb.strand([(-0.040, 0.208, 0.089, 0.004), (-0.010, 0.213, 0.087, 0.006),
                   (0.020, 0.212, 0.090, 0.006), (0.042, 0.206, 0.098, 0.004)], LIP, 6)

    if cfg.get("stache"):
        for s in (-1, 1):
            mb.strand([(0.0, 0.224, 0.114, 0.011), (0.046 * s, 0.233, 0.110, 0.014), (0.078 * s, 0.218, 0.096, 0.007)], WHISKERS, 6)

    g = cfg.get("glasses")
    if g == "hero_mask":
        # Open-eye hero domino mask strip across eyes!
        mb.box(0.0, 0.242, 0.215, 0.34, 0.03, 0.11, COAT)
        for s in (-1, 1):
            mb.oval(s * 0.102, 0.256, 0.215, 0.048, 0.015, 0.032, EYE_WHITE, n=10, m=4)
    elif g == "cyber_visor":
        mb.box(0.0, 0.262, 0.210, 0.36, 0.035, 0.095, ARC_CYAN)
        mb.box(0.0, 0.265, 0.258, 0.37, 0.038, 0.022, INK)
    elif g == "galactic":
        # Flared Sith / Knight lower breather + eye visor!
        mb.lathe([(0.000, 0.268, 0.235), (0.160, 0.285, 0.245), (0.380, 0.275, 0.230), (0.525, 0.185, 0.165)], INK, 20)
        mb.box(0.0, 0.245, 0.215, 0.26, 0.02, 0.055, STEEL_GREY)
        mb.oval(0.0, 0.235, 0.095, 0.085, 0.045, 0.065, STEEL_DARK, n=10, m=4)
    elif g == "aviator":
        for s in (-1, 1):
            path = [(s * 0.106 + 0.080 * cos(j * tau / 18), 0.264 - 0.05 * abs(s * 0.106 + 0.080 * cos(j * tau / 18)),
                     0.202 + 0.064 * sin(j * tau / 18), 0.008) for j in range(19)]
            mb.strand(path, GOLD, 6)
            mb.oval(s * 0.106, 0.250, 0.202, 0.072, 0.015, 0.058, SHADE_LENS, n=14, m=5)
        mb.rod((-0.028, 0.265, 0.218), (0.028, 0.265, 0.218), 0.007, GOLD, 6)


def add_headgear(mb, cfg):
    hat = cfg.get("hat", "crop")
    if cfg.get("glasses") == "galactic":
        mb.lathe([(0.34, 0.30, 0.26), (0.48, 0.28, 0.24), (0.56, 0.18, 0.16)], INK, 20)
        return

    mb.oval(0.0, -0.070, 0.275, 0.272, 0.194, 0.248, HAIR, n=16, m=9)
    for s in (-1, 1):
        mb.oval(s * 0.240, 0.064, 0.290, 0.038, 0.062, 0.105, HAIR, tilt_y=0.14 * s)

    if hat == "tophat":
        mb.oval(0.0, 0.0, 0.365, 0.415, 0.375, 0.022, INK, n=22)
        mb.lathe([(0.365, 0.265, 0.235, 0.0), (0.640, 0.278, 0.246, 0.0)], INK, 20)
        mb.band(0.375, 0.272, 0.240, 0.050, TRIM, n=20)
    elif hat == "fedora":
        mb.lathe([(0.345, 0.302, 0.264, 0.0), (0.455, 0.278, 0.246, 0.0), (0.555, 0.210, 0.185, 0.0)], COAT, 22)
        mb.band(0.358, 0.306, 0.268, 0.042, TRIM, n=22)
        mb.oval(0.0, 0.0, 0.355, 0.415, 0.375, 0.022, COAT, n=24)
    elif hat == "laurel":
        mb.lathe([(0.320, 0.276, 0.236, 0.0), (0.435, 0.268, 0.228, 0.0), (0.520, 0.205, 0.175, 0.0)], HAIR, 20)
        for s in (-1, 1):
            for k in range(4):
                a = 0.25 + k * 0.35
                mb.oval(s * 0.28 * cos(a * 0.4), 0.23 * cos(a), 0.36 + k * 0.03, 0.045, 0.028, 0.024, TRIM, tilt_z=s * a, n=6, m=3)
    elif hat == "bot_helmet":
        mb.lathe([(0.32, 0.295, 0.258, 0.0), (0.48, 0.285, 0.248, 0.0), (0.56, 0.185, 0.165, 0.0)], COAT, 20)
        mb.box(0.0, 0.0, 0.50, 0.09, 0.38, 0.14, TRIM)  # Center crest
    elif hat == "pompadour":
        mb.lathe([(0.320, 0.276, 0.236, 0.0), (0.425, 0.268, 0.228, 0.0), (0.520, 0.205, 0.175, 0.0)], HAIR, 20)
        mb.oval(0.0, 0.14, 0.49, 0.155, 0.165, 0.115, HAIR, tilt_x=radians(18), n=12, m=6)
    elif hat == "beret":
        mb.lathe([(0.335, 0.285, 0.248, 0.0), (0.435, 0.325, 0.285, 0.04, 0.04), (0.505, 0.240, 0.210, 0.05, 0.05)], COAT, 20)
        mb.rod((0.04, 0.04, 0.505), (0.04, 0.04, 0.545), 0.016, COAT, 6)
    elif hat == "bowler":
        mb.oval(0.0, 0.0, 0.355, 0.365, 0.325, 0.024, INK, n=20)
        mb.oval(0.0, 0.0, 0.445, 0.255, 0.225, 0.135, INK, n=18, m=8)
        mb.band(0.365, 0.260, 0.230, 0.035, TRIM, n=18)
    elif hat == "chef":
        mb.band(0.33, 0.285, 0.245, 0.10, IVORY, n=20)
        mb.oval(0.0, 0.0, 0.48, 0.30, 0.26, 0.12, IVORY, n=16, m=6)
    elif hat == "bike_helmet":
        mb.oval(0.0, -0.02, 0.40, 0.31, 0.285, 0.175, TRIM, n=16, m=7)
        mb.oval(0.0, 0.18, 0.35, 0.24, 0.16, 0.03, INK, n=12, m=4)
    elif hat == "bucket":
        mb.lathe([(0.350, 0.296, 0.258, 0.0), (0.485, 0.255, 0.224, 0.0), (0.530, 0.195, 0.170, 0.0)], TRIM, 22)
        mb.lathe([(0.295, 0.375, 0.340, 0.0), (0.355, 0.300, 0.262, 0.0)], TRIM, 22)
    elif hat == "back_cap":
        mb.lathe([(0.320, 0.298, 0.258, 0.0), (0.455, 0.278, 0.248, 0.0), (0.562, 0.205, 0.175, 0.0)], COAT, 22)
        mb.oval(0.0, -0.228, 0.326, 0.225, 0.175, 0.022, TRIM, n=20)
    elif hat == "cap":
        mb.lathe([(0.320, 0.298, 0.258, 0.0), (0.455, 0.278, 0.248, 0.0), (0.562, 0.205, 0.175, 0.0)], COAT, 22)
        mb.oval(0.0, 0.228, 0.326, 0.236, 0.175, 0.022, INK, n=20)
    elif hat == "beanie":
        mb.lathe([(0.312, 0.282, 0.244, 0.0), (0.418, 0.308, 0.270, 0.0), (0.535, 0.258, 0.220, 0.0), (0.615, 0.145, 0.125, -0.04)], KNIT, 24)
        mb.band(0.312, 0.306, 0.268, 0.092, TRIM, n=24)
    else:
        mb.lathe([(0.325, 0.276, 0.236, 0.0), (0.425, 0.266, 0.226, 0.0), (0.510, 0.195, 0.168, 0.0)], HAIR, 20)


def build_npc(coll, cfg):
    parts = {}
    mb = MeshBuilder()
    tag = cfg["id"]
    outfit = cfg["outfit"]
    w_w, w_c = 0.194, 0.218

    # 1. Chest
    if outfit == "suit":
        mb.lathe([(-0.040, w_w, 0.146), (0.065, w_w + 0.004, 0.149), (0.255, w_w + 0.004, 0.148),
                  (0.390, w_c, 0.144), (0.458, 0.196, 0.125), (0.498, 0.104, 0.095)], COAT, 20)
        mb.lathe([(0.462, 0.088, 0.082), (0.567, 0.075, 0.073)], SKIN, 16)
        mb.box(0.0, 0.150, 0.31, 0.11, 0.025, 0.32, IVORY)
        mb.box(0.0, 0.162, 0.26, 0.048, 0.020, 0.28, TRIM)
        arm_c = COAT
    elif outfit == "cape_hero":
        mb.lathe([(-0.040, w_w, 0.146), (0.065, w_w + 0.004, 0.149), (0.255, w_w + 0.004, 0.148),
                  (0.390, w_c, 0.144), (0.458, 0.196, 0.125), (0.498, 0.104, 0.095)], COAT, 20)
        mb.lathe([(0.462, 0.088, 0.082), (0.567, 0.075, 0.073)], SKIN, 16)
        mb.oval(0.0, 0.158, 0.28, 0.085, 0.022, 0.085, TRIM, n=10, m=4)
        mb.band(0.0, w_w + 0.006, 0.152, 0.045, TRIM, n=18)
        # Flowing Cape draped behind back!
        mb.box(0.0, -0.22, 0.05, 0.44, 0.045, 0.88, TRIM, tilt_x=radians(-10))
        arm_c = COAT
    elif outfit == "bot_armor":
        mb.lathe([(-0.040, w_w, 0.146), (0.065, w_w + 0.004, 0.149), (0.255, w_w + 0.004, 0.148),
                  (0.390, w_c, 0.144), (0.458, 0.196, 0.125), (0.498, 0.104, 0.095)], COAT, 20)
        mb.lathe([(0.462, 0.088, 0.082), (0.567, 0.075, 0.073)], SKIN, 16)
        mb.box(0.0, 0.0, 0.26, 0.46, 0.34, 0.38, TRIM)
        mb.oval(0.0, 0.18, 0.28, 0.072, 0.025, 0.072, ARC_CYAN, n=10, m=4)  # Glowing chest core
        arm_c = COAT
    elif outfit == "toga":
        mb.lathe([(-0.040, w_w, 0.146), (0.065, w_w + 0.004, 0.149), (0.255, w_w + 0.004, 0.148),
                  (0.390, w_c, 0.144), (0.458, 0.196, 0.125), (0.498, 0.104, 0.095)], COAT, 20)
        mb.lathe([(0.462, 0.088, 0.082), (0.567, 0.075, 0.073)], SKIN, 16)
        mb.strand([(-0.15, 0.15, 0.46, 0.055), (0.0, 0.175, 0.26, 0.055), (0.15, 0.12, 0.04, 0.055)], TRIM, 8)
        arm_c = SKIN
    elif outfit == "apron":
        mb.lathe([(-0.040, w_w, 0.146), (0.065, w_w + 0.004, 0.149), (0.255, w_w + 0.004, 0.148),
                  (0.390, w_c, 0.144), (0.458, 0.196, 0.125), (0.498, 0.104, 0.095)], COAT, 20)
        mb.lathe([(0.462, 0.088, 0.082), (0.567, 0.075, 0.073)], SKIN, 16)
        mb.box(0.0, 0.150, 0.18, 0.28, 0.045, 0.42, TRIM)
        arm_c = COAT
    elif outfit == "jumpsuit":
        mb.lathe([(-0.040, w_w, 0.146), (0.065, w_w + 0.004, 0.149), (0.255, w_w + 0.004, 0.148),
                  (0.390, w_c, 0.144), (0.458, 0.196, 0.125), (0.498, 0.104, 0.095)], COAT, 20)
        mb.lathe([(0.462, 0.088, 0.082), (0.567, 0.075, 0.073)], SKIN, 16)
        for s in (-1, 1):
            mb.box(s * 0.11, 0.11, 0.50, 0.08, 0.10, 0.12, TRIM)
        mb.band(0.0, w_w + 0.008, 0.154, 0.055, TRIM, n=18)
        mb.strand([(-0.12, 0.14, 0.36, 0.015), (0.0, 0.17, 0.22, 0.015), (0.12, 0.14, 0.36, 0.015)], GOLD, 6)
        arm_c = COAT
    elif outfit == "vest_shirt":
        mb.lathe([(-0.040, w_w, 0.146), (0.065, w_w + 0.004, 0.149), (0.255, w_w + 0.004, 0.148),
                  (0.390, w_c, 0.144), (0.458, 0.196, 0.125), (0.498, 0.104, 0.095)], KNIT, 20)
        mb.lathe([(0.462, 0.088, 0.082), (0.567, 0.075, 0.073)], SKIN, 16)
        for s in (-1, 1):
            mb.box(s * 0.13, 0.0, 0.20, 0.14, 0.31, 0.46, COAT)
        mb.box(0.0, -0.14, 0.20, 0.36, 0.06, 0.46, COAT)
        arm_c = KNIT
    else:  # hoodie / streetwear / courier
        mb.lathe([(-0.040, w_w, 0.146), (0.065, w_w + 0.004, 0.149), (0.255, w_w + 0.004, 0.148),
                  (0.390, w_c, 0.144), (0.458, 0.196, 0.125), (0.498, 0.104, 0.095)], COAT, 20)
        mb.lathe([(0.462, 0.088, 0.082), (0.567, 0.075, 0.073)], SKIN, 16)
        mb.band(0.18, w_w + 0.008, 0.154, 0.055, TRIM, n=18)
        arm_c = COAT

    if cfg.get("backpack"):
        mb.box(0.0, -0.28, 0.26, 0.38, 0.28, 0.42, TRIM)
    if cfg.get("neck_cam"):
        mb.box(0.0, 0.195, 0.32, 0.13, 0.07, 0.09, INK)
        mb.oval(0.0, 0.235, 0.32, 0.042, 0.025, 0.042, STEEL_GREY, n=10, m=4)
    if cfg.get("guitar_chest"):
        ang = radians(-52)
        cx, cy, cz = -0.09, 0.215, 0.12
        ux, uz = -sin(ang), cos(ang)
        mb.oval(cx - ux * 0.05, cy, cz - uz * 0.05, 0.17, 0.062, 0.18, WOOD_WARM, tilt_y=ang, n=14, m=5)
        mb.oval(cx + ux * 0.10, cy, cz + uz * 0.10, 0.13, 0.062, 0.14, WOOD_WARM, tilt_y=ang, n=14, m=5)
        mb.box(cx + ux * 0.38, cy, cz + uz * 0.38, 0.044, 0.028, 0.44, WOOD_WARM, tilt_y=ang)

    parts["Chest"] = mb.build_mesh(f"{tag}_Chest", coll)

    # 2. Head
    build_face(mb, cfg)
    add_headgear(mb, cfg)
    parts["Head"] = mb.build_mesh(f"{tag}_Head", coll)

    # 3. Arms & Hands + Street Performer / Urban Job Props!
    prop = cfg.get("prop")
    gloved = cfg.get("gloves", False)
    for s in (-1, 1):
        side = "Arm_L" if s > 0 else "Arm_R"
        mb.lathe([(0.038, 0.042, 0.046), (0.022, 0.066, 0.072), (-0.035, 0.086, 0.092),
                  (-0.185, 0.076, 0.082), (-0.280, 0.072, 0.076)], arm_c, 16)
        parts[side] = mb.build_mesh(f"{tag}_{side}", coll)

        side_h = "Hand_L" if s > 0 else "Hand_R"
        mb.lathe([(0.015, 0.066, 0.070), (-0.105, 0.068, 0.072), (-0.205, 0.056, 0.060)], arm_c, 14)
        hc = IVORY if gloved else SKIN
        mb.band(-0.228, 0.058, 0.062, 0.028, TRIM, n=14)
        mb.oval(0.0, 0.0, -0.281, 0.050, 0.059, 0.080, hc, n=10, m=6)
        mb.oval(-s * 0.032, 0.043, -0.267, 0.026, 0.032, 0.046, hc, n=8, m=5)

        if s < 0 and prop == "cane_statue":
            mb.rod((0.0, 0.06, -0.24), (0.0, 0.06, -0.95), 0.018, SKIN, 8)
            mb.oval(0.0, 0.06, -0.22, 0.036, 0.050, 0.036, SKIN, n=8, m=4)
        elif s < 0 and prop == "trident":
            mb.rod((0.0, 0.04, -0.52), (0.0, 0.04, 0.45), 0.018, GOLD, 7)
            for tx in (-0.08, 0.0, 0.08):
                mb.cone(tx, 0.04, 0.44, 0.018, 0.004, 0.14, GOLD, n=6)
        elif s < 0 and prop == "saber":
            mb.rod((0.0, 0.04, -0.32), (0.0, 0.18, -0.22), 0.022, STEEL_GREY, 8)
            mb.rod((0.0, 0.18, -0.22), (0.0, 0.85, 0.12), 0.020, SABER_RED, 8)
        elif s < 0 and prop == "mic":
            mb.rod((0.0, 0.01, -0.29), (0.0, 0.24, -0.17), 0.020, GOLD, 8)
            mb.oval(0.0, 0.26, -0.16, 0.042, 0.048, 0.042, GOLD, n=10, m=5)
        elif s < 0 and prop == "wand":
            mb.rod((0.0, 0.02, -0.28), (0.0, 0.34, -0.24), 0.012, INK, 6)
            mb.rod((0.0, 0.34, -0.24), (0.0, 0.42, -0.23), 0.012, IVORY, 6)
        elif prop == "pins":
            pin_c = HERO_RED if s < 0 else NEON_LIME
            mb.cone(0.0, 0.08, -0.28, 0.018, 0.055, 0.32, pin_c, n=8)
        elif s < 0 and prop == "palette":
            mb.oval(0.0, 0.16, -0.26, 0.16, 0.22, 0.02, WOOD_WARM, n=12, m=4)
            for pc, px, py in [(HERO_RED, -0.05, 0.18), (ARC_CYAN, 0.05, 0.22), (GOLD, 0.02, 0.10)]:
                mb.oval(px, py, -0.24, 0.032, 0.032, 0.012, pc, n=8, m=3)
        elif s < 0 and prop == "tour_flag":
            mb.rod((0.0, 0.04, -0.35), (0.0, 0.04, 0.65), 0.016, STEEL_GREY, 6)
            mb.box(0.0, 0.22, 0.52, 0.03, 0.36, 0.26, HOT_PINK)
        elif s < 0 and prop == "camera":
            mb.box(0.0, 0.14, -0.26, 0.14, 0.10, 0.10, INK)
            mb.strand([(0.0, 0.19, -0.26, 0.042), (0.0, 0.32, -0.26, 0.046)], STEEL_DARK, 10)
        elif s < 0 and prop == "briefcase":
            mb.box(-0.04, 0.0, -0.46, 0.10, 0.38, 0.28, WOOD_WARM)
        elif s < 0 and prop == "tray":
            mb.oval(0.0, 0.18, -0.26, 0.16, 0.16, 0.018, STEEL_GREY, n=12, m=4)
            mb.lathe([(-0.24, 0.035, 0.035, 0.18, 0.0), (-0.12, 0.045, 0.045, 0.18, 0.0)], IVORY, 10)
        elif s < 0 and prop == "skateboard":
            mb.box(-0.05, 0.0, -0.28, 0.06, 0.68, 0.20, TRIM)
            for wy in (-0.22, 0.22):
                mb.oval(-0.10, wy, -0.22, 0.03, 0.04, 0.04, HERO_RED, n=8, m=4)
        elif s < 0 and prop == "boombox":
            mb.box(-0.08, 0.06, -0.42, 0.44, 0.16, 0.26, STEEL_DARK)
            for bx in (-0.20, 0.04):
                mb.oval(bx, 0.15, -0.42, 0.070, 0.015, 0.070, INK, n=10, m=4)
        elif s < 0 and prop == "hotdog":
            mb.box(0.0, 0.18, -0.26, 0.24, 0.14, 0.06, IVORY)
            mb.oval(0.0, 0.18, -0.22, 0.08, 0.035, 0.028, GOLD, n=8, m=4)

        parts[side_h] = mb.build_mesh(f"{tag}_{side_h}", coll)

    # 4. Legs & Shoes
    leg_c = PANTS
    shoe_c = TRIM if cfg.get("boots") else INK
    for s in (-1, 1):
        side = "Thigh_L" if s > 0 else "Thigh_R"
        mb.lathe([(0.072, 0.108, 0.126), (-0.055, 0.108, 0.122), (-0.220, 0.100, 0.110), (-0.376, 0.094, 0.098)], leg_c, 16)
        parts[side] = mb.build_mesh(f"{tag}_{side}", coll)

        side_c = "Calf_L" if s > 0 else "Calf_R"
        mb.lathe([(0.036, 0.094, 0.098), (-0.140, 0.088, 0.090), (-0.335, 0.082, 0.084)], leg_c, 16)
        mb.oval(0.0, 0.060, -0.368, 0.090, 0.156, 0.058, shoe_c, n=14, m=8)
        mb.oval(0.0, 0.062, -0.405, 0.094, 0.160, 0.022, INK, n=14, m=5)
        parts[side_c] = mb.build_mesh(f"{tag}_{side_c}", coll)

    return parts


def assemble_character(name, parts, pos, rot_z, coll, build_scale=1.0, height_scale=1.0, pose_fn=None):
    hips = bpy.data.objects.new(f"{name}_Hips", None)
    coll.objects.link(hips)
    hips.location = (pos[0], pos[1], 0.798 * height_scale)
    hips.rotation_euler = (0.0, 0.0, rot_z)
    hips.scale = (build_scale, build_scale, height_scale)

    chest = parts["Chest"]
    chest.parent = hips
    head = parts["Head"]
    head.parent = chest
    head.location = (0.0, 0.0, 0.542)
    head.scale = (1.13 / build_scale * (0.94 + 0.06 * build_scale),
                  1.13 / build_scale * (0.94 + 0.06 * build_scale),
                  1.13 / height_scale)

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


def pose_hold_out(hips, p):
    p["Arm_R"].rotation_euler = (radians(38), radians(10), 0.0)
    p["Hand_R"].rotation_euler = (radians(38), 0.0, 0.0)

def pose_mic(hips, p):
    p["Arm_R"].rotation_euler = (radians(38), radians(16), 0.0)
    p["Hand_R"].rotation_euler = (radians(34), radians(-22), 0.0)

def pose_juggle(hips, p):
    p["Arm_R"].rotation_euler = (radians(42), radians(18), 0.0)
    p["Arm_L"].rotation_euler = (radians(48), radians(-18), 0.0)

def pose_guitar(hips, p):
    p["Arm_L"].rotation_euler = (radians(40), radians(-22), radians(10))
    p["Hand_L"].rotation_euler = (radians(42), 0.0, 0.0)
    p["Arm_R"].rotation_euler = (radians(34), radians(22), 0.0)

def pose_statue_tip(hips, p):
    p["Arm_L"].rotation_euler = (radians(45), radians(-12), 0.0)
    p["Hand_L"].rotation_euler = (radians(62), 0.0, 0.0)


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

    perf_coll = bpy.data.collections.new("HollywoodPerformers")
    urban_coll = bpy.data.collections.new("UrbanNPCs")
    for c in (perf_coll, urban_coll):
        scene.collection.children.link(c)

    # 20 Characters across 3 clean rows facing +Y
    roster = [
        # Row 1: Hollywood Performers A (Y = +3.2, X = -4.5 .. +4.5)
        {"id": "Perf_SilverStatue",   "cat": "perf", "pos": (-4.5,  3.2), "rot": -0.04, "skin": SILVER,   "hair": SILVER,   "coat": SILVER,   "pants": SILVER,   "trim": SILVER,   "knit": SILVER,   "iris": STEEL_GREY, "outfit": "suit",      "hat": "fedora",     "monochrome": True, "prop": "cane_statue", "pose": pose_statue_tip},
        {"id": "Perf_GoldRoman",      "cat": "perf", "pos": (-2.7,  3.2), "rot": -0.02, "skin": GOLD,     "hair": GOLD,     "coat": GOLD,     "pants": GOLD,     "trim": BRONZE,   "knit": GOLD,     "iris": BRONZE,     "outfit": "toga",      "hat": "laurel",     "monochrome": True, "prop": "trident",     "pose": pose_hold_out},
        {"id": "Perf_SuperheroCap",   "cat": "perf", "pos": (-0.9,  3.2), "rot":  0.00, "skin": "f2b98f", "hair": "c49654", "coat": HERO_BLUE,"pants": HERO_BLUE,"trim": HERO_RED, "knit": IVORY,    "iris": "5684b5",   "outfit": "cape_hero", "hat": "crop",       "glasses": "hero_mask", "boots": True, "smile": True, "pose": pose_juggle},
        {"id": "Perf_CyberBot",       "cat": "perf", "pos": ( 0.9,  3.2), "rot":  0.02, "skin": "e7a777", "hair": INK,      "coat": "e6b228", "pants": "262a34", "trim": HERO_RED, "knit": STEEL_GREY,"iris": ARC_CYAN,   "outfit": "bot_armor", "hat": "bot_helmet", "glasses": "cyber_visor", "gloves": True, "pose": pose_juggle},
        {"id": "Perf_GalacticKnight", "cat": "perf", "pos": ( 2.7,  3.2), "rot":  0.04, "skin": "edb18c", "hair": INK,      "coat": INK,      "pants": INK,      "trim": INK,      "knit": STEEL_DARK,"iris": SABER_RED,  "outfit": "cape_hero", "hat": "crop",       "glasses": "galactic", "prop": "saber", "pose": pose_hold_out},
        {"id": "Perf_RetroElvis",     "cat": "perf", "pos": ( 4.5,  3.2), "rot":  0.06, "skin": "f2b98f", "hair": INK,      "coat": IVORY,    "pants": IVORY,    "trim": GOLD,     "knit": GOLD,     "iris": "5684b5",   "outfit": "jumpsuit",  "hat": "pompadour",  "glasses": "aviator", "smile": True, "prop": "mic", "pose": pose_mic},

        # Row 2: Hollywood Performers B (Y = +0.2, X = -4.5 .. +4.5)
        {"id": "Perf_PopMoonwalk",    "cat": "perf", "pos": (-4.5,  0.2), "rot": -0.04, "skin": "ad6849", "hair": INK,      "coat": INK,      "pants": INK,      "trim": SILVER,   "knit": IVORY,    "iris": "75564b",   "outfit": "suit",      "hat": "fedora",     "glasses": "aviator", "gloves": True, "pose": pose_statue_tip},
        {"id": "Perf_Magician",       "cat": "perf", "pos": (-2.7,  0.2), "rot": -0.02, "skin": "edb18c", "hair": "302428", "coat": INK,      "pants": INK,      "trim": HERO_RED, "knit": IVORY,    "iris": "9076bc",   "outfit": "cape_hero", "hat": "tophat",     "stache": True, "prop": "wand", "pose": pose_hold_out},
        {"id": "Perf_Juggler",        "cat": "perf", "pos": (-0.9,  0.2), "rot":  0.00, "skin": "f6c6a2", "hair": "b83c24", "coat": "2a4e84", "pants": "22242c", "trim": GOLD,     "knit": HERO_RED, "iris": "5f805c",   "outfit": "vest_shirt","hat": "bowler",     "smile": True, "prop": "pins", "pose": pose_juggle},
        {"id": "Perf_Caricaturist",   "cat": "perf", "pos": ( 0.9,  0.2), "rot":  0.02, "skin": "d88e61", "hair": "462e27", "coat": "6e3c24", "pants": "2c3c56", "trim": IVORY,    "knit": "e8d49c", "iris": "ae8050",   "outfit": "apron",     "hat": "beret",      "stache": True, "prop": "palette", "pose": pose_hold_out},
        {"id": "Perf_Busker",         "cat": "perf", "pos": ( 2.7,  0.2), "rot":  0.04, "skin": "bf7651", "hair": "462e27", "coat": DENIM,    "pants": DENIM,    "trim": "a6422a", "knit": "e6dfc8", "iris": "5f805c",   "outfit": "vest_shirt","hat": "fedora",     "guitar_chest": True, "smile": True, "pose": pose_guitar},
        {"id": "Perf_Breakdancer",    "cat": "perf", "pos": ( 4.5,  0.2), "rot":  0.06, "skin": "935940", "hair": INK,      "coat": "1d8a78", "pants": "242630", "trim": HOT_PINK, "knit": IVORY,    "iris": "75564b",   "outfit": "courier",   "hat": "back_cap",   "prop": "boombox", "pose": pose_hold_out},

        # Row 3: Extensive Urban City NPCs (Y = -2.8, X = -5.6 .. +5.6)
        {"id": "NPC_BikeCourier",     "cat": "urban","pos": (-5.6, -2.8), "rot": -0.06, "skin": "e7a777", "hair": "302428", "coat": NEON_LIME,"pants": "242830", "trim": "1a7a5c", "knit": STEEL_DARK,"iris": "5684b5",  "outfit": "courier",   "hat": "bike_helmet", "backpack": True, "pose": pose_hold_out},
        {"id": "NPC_TourGuide",       "cat": "urban","pos": (-4.0, -2.8), "rot": -0.04, "skin": "f2b98f", "hair": "7c4c28", "coat": "2a7a84", "pants": "2c3c56", "trim": HOT_PINK, "knit": IVORY,    "iris": "5f805c",   "outfit": "suit",      "hat": "cap",        "smile": True, "prop": "tour_flag", "pose": pose_hold_out},
        {"id": "NPC_Paparazzi",       "cat": "urban","pos": (-2.4, -2.8), "rot": -0.02, "skin": "d88e61", "hair": "352c32", "coat": "9a8458", "pants": "2c343e", "trim": STEEL_DARK,"knit": IVORY,   "iris": "75564b",   "outfit": "vest_shirt","hat": "cap",        "prop": "camera", "pose": pose_hold_out},
        {"id": "NPC_BusinessExec",    "cat": "urban","pos": (-0.8, -2.8), "rot":  0.00, "skin": "935940", "hair": INK,      "coat": "1f3654", "pants": "1e2c44", "trim": HERO_RED, "knit": IVORY,    "iris": "ae8050",   "outfit": "suit",      "hat": "crop",       "glasses": "aviator", "prop": "briefcase"},
        {"id": "NPC_Barista",         "cat": "urban","pos": ( 0.8, -2.8), "rot":  0.00, "skin": "ffc99c", "hair": "a34a28", "coat": DENIM,    "pants": "24242c", "trim": "26643e", "knit": IVORY,    "iris": "5f805c",   "outfit": "apron",     "hat": "beanie",     "smile": True, "prop": "tray", "pose": pose_hold_out},
        {"id": "NPC_FoodVendor",      "cat": "urban","pos": ( 2.4, -2.8), "rot":  0.02, "skin": "edb18c", "hair": "462e27", "coat": IVORY,    "pants": "282c34", "trim": HERO_RED, "knit": IVORY,    "iris": "75564b",   "outfit": "apron",     "hat": "chef",       "stache": True, "prop": "hotdog", "pose": pose_hold_out},
        {"id": "NPC_SkateTeen",       "cat": "urban","pos": ( 4.0, -2.8), "rot":  0.04, "skin": "f2b98f", "hair": "d49844", "coat": HOT_PINK, "pants": "2c3c56", "trim": ARC_CYAN, "knit": "282a34", "iris": "5684b5",   "outfit": "courier",   "hat": "beanie",     "prop": "skateboard"},
        {"id": "NPC_Tourist",         "cat": "urban","pos": ( 5.6, -2.8), "rot":  0.06, "skin": "d88e61", "hair": "ded2c4", "coat": "2a96a2", "pants": "c8b288", "trim": GOLD,     "knit": IVORY,    "iris": "5388bf",   "outfit": "courier",   "hat": "bucket",     "neck_cam": True, "smile": True},
    ]

    batches = []
    for cfg in roster:
        coll = perf_coll if cfg["cat"] == "perf" else urban_coll
        parts = build_npc(coll, cfg)
        assemble_character(cfg["id"], parts, cfg["pos"], cfg["rot"], coll, pose_fn=cfg.get("pose"))
        pal = {
            SKIN: cfg["skin"], HAIR: cfg["hair"], WHISKERS: cfg["hair"], IRIS: cfg["iris"], BLUSH: "d88269",
            COAT: cfg["coat"], PANTS: cfg["pants"], TRIM: cfg["trim"], KNIT: cfg["knit"],
        }
        batches.append((list(parts.values()), pal, cfg["id"]))

    bpy.ops.export_scene.gltf(
        filepath=str(HERE / "CityLife_NPCs_HollywoodPerformers.glb"),
        export_format="GLB",
        export_yup=True,
        export_vertex_color="ACTIVE",
        export_apply=False,
    )

    for objs, pal, tag in batches:
        apply_preview_materials(objs, pal, tag, emissive_hexes=(SABER_RED, ARC_CYAN))

    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            space = area.spaces.active
            space.shading.color_type = "MATERIAL"
            space.overlay.show_overlays = False

    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "CityLife_NPCs_HollywoodPerformers.blend"), compress=True)
    print(f"Saved CityLife_NPCs_HollywoodPerformers.blend and .glb ({len(roster)} NPCs)")


if __name__ == "__main__":
    main()
