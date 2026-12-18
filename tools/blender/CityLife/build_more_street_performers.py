"""Build 32 Additional Distinct WorldBuilder Street Performers (Hollywood Blvd & Buskers):
  Row 1 (Living Statues & History): CopperLiberty, BronzeCowboy, MarbleGreek,
    SteampunkClock, PirateCaptain, MedievalKnight, EgyptianPharaoh, VictorianGhost
  Row 2 (Cosplay & Icons): SpaceAstronaut, WizardMerlin, NeonCybergirl, MaskedLuchador,
    KungFuMonk, DinoMascot, RetroGreaser, DiscoDiva
  Row 3 (Circus & Variety): ClassicMime, Puppeteer, BalloonTwister, FireJuggler,
    OneManBand, BubbleArtist, FortuneTeller, JesterClown
  Row 4 (Musicians & Blvd Acts): MariachiTrumpet, SaxBusker, ViolinVirtuoso, BucketDrummer,
    TapDancer, RollerDisco, SprayArtist, GlamourStar

Outputs CityLife_MorePerformers_32.blend and CityLife_MorePerformers_32.glb.
Run with:
  blender --background --factory-startup --python-exit-code 1 --python tools/blender/CityLife/build_more_street_performers.py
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
BRONZE = "c48446"
COPPER_PATINA = "6ec4a6"
MARBLE_WHITE = "ece8df"
GHOST_PALE = "9ab2c8"
STEEL_GREY = "7c8594"
STEEL_DARK = "393f4d"
IVORY = "f6f2e8"
WOOD_WARM = "9b683e"
RED = "c82b32"
BLUE = "245aa8"
ORANGE = "ee6c22"
PURPLE = "6c3696"
EMERALD = "1f8a58"
HOT_PINK = "e84ca4"
ARC_CYAN = "4ef0ff"
FIRE_GLOW = "ff8c28"
ORB_GLOW = "a4f4ff"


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
    head_c = SKIN
    if cfg.get("hat") == "dino":
        # Walkabout friendly chunky teal Dinosaur Mascot head (replaces human face cleanly!)
        mb.oval(0.0, 0.04, 0.24, 0.30, 0.34, 0.28, COAT, n=14, m=8)
        mb.oval(0.0, 0.26, 0.16, 0.22, 0.18, 0.14, TRIM, n=12, m=6)  # Snout
        for s in (-1, 1):
            mb.oval(s * 0.14, 0.28, 0.30, 0.048, 0.035, 0.048, IVORY, n=8, m=4)
            mb.oval(s * 0.14, 0.31, 0.30, 0.025, 0.015, 0.028, INK, n=6, m=3)
        for kz in range(4):
            mb.cone(0.0, -0.18 - kz * 0.03, 0.44 - kz * 0.09, 0.06, 0.01, 0.14, TRIM, tilt_x=radians(-65 - kz * 15), n=6)
        return

    mb.lathe([
        (0.000, 0.064, 0.067, 0.035), (0.026, 0.150, 0.132, 0.033), (0.088, 0.222, 0.181, 0.023),
        (0.150, 0.254, 0.210, 0.012), (0.238, 0.260, 0.218, 0.003), (0.337, 0.248, 0.210, 0.000),
        (0.433, 0.208, 0.178, 0.000), (0.483, 0.140, 0.120, 0.000), (0.506, 0.080, 0.074, 0.000),
    ], head_c, 22)

    for s in (-1, 1):
        mb.oval(s * 0.254, 0.0, 0.160, 0.046, 0.034, 0.064, head_c)
        if not cfg.get("monochrome"):
            mb.oval(s * 0.265, 0.028, 0.160, 0.020, 0.009, 0.034, BLUSH)
            mb.oval(s * 0.152, 0.182, 0.126, 0.038, 0.009, 0.017, BLUSH, tilt_y=0.12 * s)
        x = s * 0.102
        mb.oval(x, 0.206, 0.202, 0.046, 0.024, 0.066, INK, tilt_y=s * 0.04, n=12, m=7)
        mb.oval(x, 0.226, 0.195, 0.033, 0.008, 0.048, IRIS, tilt_y=s * 0.04, n=10)
        mb.oval(x, 0.234, 0.203, 0.021, 0.005, 0.036, INK)
        mb.oval(x - 0.012, 0.241, 0.226, 0.012, 0.003, 0.013, EYE_WHITE)
        mb.oval(x + 0.015, 0.236, 0.177, 0.006, 0.003, 0.006, EYE_GLINT, n=6, m=4)
        mb.strand([(s * 0.048, 0.216, 0.278, 0.008), (s * 0.090, 0.211, 0.294, 0.014), (s * 0.138, 0.188, 0.289, 0.011)], mb.shade(HAIR, 0.74), 5)

    mb.oval(0.0, 0.219, 0.146, 0.031, 0.030, 0.023, RED if cfg.get("rednose") else head_c)
    if cfg.get("eyepatch"):
        mb.oval(-0.102, 0.248, 0.205, 0.055, 0.018, 0.055, INK, n=10, m=4)
    if cfg.get("smile"):
        mb.strand([(-0.044, 0.206, 0.098, 0.004), (-0.018, 0.213, 0.084, 0.006),
                   (0.018, 0.213, 0.084, 0.006), (0.044, 0.206, 0.098, 0.004)], LIP, 5)
        mb.oval(0.0, 0.214, 0.092, 0.029, 0.004, 0.009, TEETH)
    else:
        mb.strand([(-0.040, 0.208, 0.089, 0.004), (-0.010, 0.213, 0.087, 0.006),
                   (0.020, 0.212, 0.090, 0.006), (0.042, 0.206, 0.098, 0.004)], LIP, 5)

    if cfg.get("longbeard"):
        mb.lathe([(-0.16, 0.03, 0.03, 0.12), (-0.02, 0.14, 0.11, 0.06), (0.07, 0.20, 0.16, 0.02)], WHISKERS, 16)
    elif cfg.get("beard"):
        mb.lathe([(-0.006, 0.068, 0.070, 0.036), (0.024, 0.168, 0.134, 0.033), (0.064, 0.208, 0.162, 0.024)], mb.shade(WHISKERS, 0.86), 18)
    if cfg.get("stache") or cfg.get("beard") or cfg.get("longbeard"):
        for s in (-1, 1):
            mb.strand([(0.0, 0.224, 0.114, 0.011), (0.046 * s, 0.233, 0.110, 0.014), (0.078 * s, 0.218, 0.096, 0.007)], WHISKERS, 5)

    g = cfg.get("glasses")
    if g == "respirator":
        mb.oval(0.0, 0.215, 0.112, 0.105, 0.058, 0.068, INK, n=10, m=5)
        for s in (-1, 1):
            mb.oval(s * 0.115, 0.235, 0.095, 0.048, 0.030, 0.048, TRIM, n=8, m=4)
    elif g == "lucha":
        # Open-mouth lucha libre half-brow mask accent!
        mb.lathe([(0.16, 0.264, 0.222), (0.34, 0.270, 0.228), (0.48, 0.215, 0.185)], COAT, 20)
        for s in (-1, 1):
            mb.oval(s * 0.102, 0.244, 0.205, 0.062, 0.018, 0.062, TRIM, n=10, m=4)
    elif g == "astro":
        mb.oval(0.0, 0.02, 0.22, 0.34, 0.33, 0.32, IVORY, n=16, m=9)
        mb.oval(0.0, 0.16, 0.22, 0.25, 0.22, 0.22, GOLD, n=14, m=7)
    elif g == "knight":
        mb.lathe([(0.02, 0.285, 0.255), (0.48, 0.280, 0.250), (0.56, 0.19, 0.17)], SILVER, 16)
        mb.box(0.0, 0.258, 0.22, 0.26, 0.02, 0.045, INK)
    elif g in ("shades", "star_shades", "brass_goggles"):
        fc = GOLD if g != "shades" else INK
        for s in (-1, 1):
            mb.oval(s * 0.106, 0.252, 0.204, 0.082, 0.018, 0.072, fc, n=12, m=4)
            mb.oval(s * 0.106, 0.262, 0.204, 0.062, 0.012, 0.052, HOT_PINK if g == "star_shades" else ARC_CYAN if g == "brass_goggles" else SHADE_LENS, n=10, m=4)
        mb.rod((-0.028, 0.265, 0.218), (0.028, 0.265, 0.218), 0.008, fc, 5)


def add_headgear(mb, cfg):
    hat = cfg.get("hat", "crop")
    if cfg.get("glasses") in ("astro", "knight") or hat in ("dino", "shaved"):
        if cfg.get("glasses") == "knight":
            mb.cone(0.0, -0.02, 0.52, 0.09, 0.02, 0.24, RED, tilt_x=radians(-25), n=7)
        return

    mb.oval(0.0, -0.070, 0.275, 0.272, 0.194, 0.248, HAIR, n=14, m=8)
    for s in (-1, 1):
        mb.oval(s * 0.240, 0.064, 0.290, 0.038, 0.062, 0.105, HAIR, tilt_y=0.14 * s)

    if hat == "liberty":
        mb.band(0.32, 0.285, 0.245, 0.08, COAT, n=20)
        for k in range(7):
            a = -1.05 + k * 0.35
            mb.cone(0.24 * sin(a), 0.24 * cos(a), 0.38, 0.045, 0.008, 0.26, COAT, tilt_y=-a * 0.85, tilt_x=-0.35, n=6)
    elif hat == "wizard":
        mb.oval(0.0, 0.0, 0.36, 0.46, 0.42, 0.024, COAT, n=22)
        mb.cone(0.0, -0.02, 0.36, 0.28, 0.02, 0.54, COAT, tilt_x=radians(-12), n=14)
        mb.band(0.36, 0.285, 0.245, 0.05, GOLD, n=18)
    elif hat == "pharaoh":
        mb.lathe([(0.32, 0.285, 0.245), (0.48, 0.315, 0.27), (0.56, 0.20, 0.18)], GOLD, 18)
        for s in (-1, 1):
            mb.box(s * 0.26, 0.02, 0.22, 0.10, 0.22, 0.42, GOLD, tilt_z=s * radians(-12))
            mb.box(s * 0.27, 0.06, 0.22, 0.06, 0.18, 0.36, BLUE, tilt_z=s * radians(-12))
    elif hat == "sombrero":
        mb.oval(0.0, 0.0, 0.36, 0.58, 0.54, 0.028, COAT, n=24)
        mb.oval(0.0, 0.0, 0.37, 0.56, 0.52, 0.015, SILVER, n=24)
        mb.lathe([(0.36, 0.26, 0.23), (0.54, 0.20, 0.18)], COAT, 18)
    elif hat == "pirate":
        mb.lathe([(0.36, 0.32, 0.28), (0.52, 0.28, 0.24)], INK, 16)
        mb.oval(0.0, 0.18, 0.42, 0.36, 0.24, 0.04, INK, tilt_x=radians(35), n=16, m=4)
        mb.oval(0.0, 0.28, 0.44, 0.06, 0.02, 0.06, IVORY, n=8, m=4)
    elif hat == "tophat":
        mb.oval(0.0, 0.0, 0.365, 0.415, 0.375, 0.022, COAT, n=20)
        mb.lathe([(0.365, 0.265, 0.235), (0.640, 0.278, 0.246)], COAT, 18)
        mb.band(0.375, 0.272, 0.240, 0.050, TRIM, n=18)
    elif hat == "clown":
        for s in (-1, 1):
            mb.oval(s * 0.26, 0.0, 0.34, 0.12, 0.14, 0.14, RED, n=10, m=5)
        mb.cone(0.0, 0.0, 0.42, 0.15, 0.02, 0.28, TRIM, tilt_y=radians(-15), n=8)
    elif hat == "buns":
        mb.lathe([(0.325, 0.274, 0.234), (0.425, 0.264, 0.224), (0.510, 0.195, 0.165)], HAIR, 18)
        for s in (-1, 1):
            mb.oval(s * 0.22, -0.02, 0.54, 0.15, 0.15, 0.15, HAIR, n=12, m=6)
    elif hat == "afro":
        mb.oval(0.0, -0.05, 0.42, 0.36, 0.32, 0.28, HAIR, n=16, m=9)
    elif hat == "beret":
        mb.lathe([(0.335, 0.285, 0.248), (0.435, 0.325, 0.285, 0.04, 0.04), (0.505, 0.240, 0.210, 0.05, 0.05)], INK, 18)
    elif hat == "veil":
        mb.lathe([(0.32, 0.285, 0.245), (0.44, 0.275, 0.238), (0.52, 0.20, 0.175)], COAT, 18)
        mb.oval(0.0, -0.14, 0.24, 0.26, 0.16, 0.22, COAT, n=12, m=6)
        mb.oval(0.0, 0.24, 0.35, 0.045, 0.02, 0.045, GOLD, n=8, m=4)
    elif hat == "stetson":
        mb.oval(0.0, 0.0, 0.355, 0.45, 0.41, 0.024, COAT, n=22)
        mb.lathe([(0.355, 0.28, 0.24), (0.53, 0.22, 0.19)], COAT, 18)
    elif hat == "boater":
        mb.oval(0.0, 0.0, 0.365, 0.40, 0.37, 0.020, IVORY, n=20)
        mb.lathe([(0.365, 0.27, 0.24), (0.49, 0.27, 0.24)], IVORY, 18)
        mb.band(0.37, 0.275, 0.245, 0.05, RED, n=18)
    elif hat == "pompadour":
        mb.lathe([(0.320, 0.276, 0.236), (0.425, 0.268, 0.228), (0.520, 0.205, 0.175)], HAIR, 18)
        mb.oval(0.0, 0.14, 0.49, 0.155, 0.165, 0.115, HAIR, tilt_x=radians(18), n=12, m=6)
    elif hat == "shaved":
        pass
    elif hat == "back_cap":
        mb.lathe([(0.320, 0.298, 0.258), (0.455, 0.278, 0.248), (0.562, 0.205, 0.175)], COAT, 20)
        mb.oval(0.0, -0.228, 0.326, 0.225, 0.175, 0.022, TRIM, n=18)
    else:
        mb.lathe([(0.325, 0.276, 0.236), (0.425, 0.266, 0.226), (0.510, 0.195, 0.168)], HAIR, 18)


def build_performer(coll, cfg):
    parts = {}
    mb = MeshBuilder()
    tag = cfg["id"]
    outfit = cfg["outfit"]
    w_w, w_c = 0.194, 0.218

    # 1. Chest
    if outfit == "tunic":
        mb.lathe([(-0.040, w_w, 0.146), (0.065, w_w + 0.004, 0.149), (0.255, w_w + 0.004, 0.148),
                  (0.390, w_c, 0.144), (0.458, 0.196, 0.125), (0.498, 0.104, 0.095)], COAT, 18)
        mb.lathe([(0.462, 0.088, 0.082), (0.567, 0.075, 0.073)], SKIN, 14)
        mb.strand([(-0.14, 0.15, 0.45, 0.045), (0.0, 0.175, 0.26, 0.045), (0.14, 0.12, 0.04, 0.045)], TRIM, 7)
        arm_c = COAT
    elif outfit == "cape_belt":
        mb.lathe([(-0.040, w_w, 0.146), (0.065, w_w + 0.004, 0.149), (0.255, w_w + 0.004, 0.148),
                  (0.390, w_c, 0.144), (0.458, 0.196, 0.125), (0.498, 0.104, 0.095)], COAT, 18)
        mb.lathe([(0.462, 0.088, 0.082), (0.567, 0.075, 0.073)], SKIN, 14)
        mb.band(0.0, w_w + 0.012, 0.16, 0.075, GOLD, n=18)
        mb.box(0.0, -0.22, 0.05, 0.44, 0.045, 0.88, TRIM, tilt_x=radians(-10))
        arm_c = SKIN
    elif outfit == "striped":
        mb.lathe([(-0.040, w_w, 0.146), (0.065, w_w + 0.004, 0.149), (0.255, w_w + 0.004, 0.148),
                  (0.390, w_c, 0.144), (0.458, 0.196, 0.125), (0.498, 0.104, 0.095)], COAT, 18)
        mb.lathe([(0.462, 0.088, 0.082), (0.567, 0.075, 0.073)], SKIN, 14)
        for zb in (0.06, 0.20, 0.34):
            mb.band(zb, w_c + 0.004, 0.152, 0.045, TRIM, n=18)
        arm_c = COAT
    elif outfit == "vest":
        mb.lathe([(-0.040, w_w, 0.146), (0.065, w_w + 0.004, 0.149), (0.255, w_w + 0.004, 0.148),
                  (0.390, w_c, 0.144), (0.458, 0.196, 0.125), (0.498, 0.104, 0.095)], KNIT, 18)
        mb.lathe([(0.462, 0.088, 0.082), (0.567, 0.075, 0.073)], SKIN, 14)
        for s in (-1, 1):
            mb.box(s * 0.13, 0.0, 0.20, 0.14, 0.31, 0.46, COAT)
        mb.box(0.0, -0.14, 0.20, 0.36, 0.06, 0.46, COAT)
        arm_c = KNIT
    else:
        mb.lathe([(-0.040, w_w, 0.146), (0.065, w_w + 0.004, 0.149), (0.255, w_w + 0.004, 0.148),
                  (0.390, w_c, 0.144), (0.458, 0.196, 0.125), (0.498, 0.104, 0.095)], COAT, 18)
        mb.lathe([(0.462, 0.088, 0.082), (0.567, 0.075, 0.073)], SKIN, 14)
        mb.band(0.16, w_w + 0.008, 0.155, 0.055, TRIM, n=18)
        arm_c = COAT

    if cfg.get("pack") == "astro":
        mb.box(0.0, -0.24, 0.26, 0.40, 0.22, 0.44, IVORY)
    elif cfg.get("pack") == "gears":
        mb.oval(0.0, -0.20, 0.26, 0.14, 0.04, 0.14, GOLD, n=10, m=4)
        mb.rod((0.0, -0.24, 0.26), (0.0, -0.32, 0.26), 0.025, GOLD, 6)
    elif cfg.get("pack") == "onemanband":
        mb.lathe([(0.12, 0.14, 0.14, 0.22, 0.0), (0.36, 0.14, 0.14, 0.22, 0.0)], RED, 12)
        mb.oval(0.0, 0.24, 0.46, 0.09, 0.09, 0.015, GOLD, n=10, m=3)
    elif cfg.get("sax_chest"):
        mb.strand([(0.02, 0.22, 0.34, 0.016), (-0.01, 0.24, 0.22, 0.022), (-0.03, 0.23, 0.04, 0.026),
                   (0.02, 0.23, -0.02, 0.030), (0.08, 0.24, 0.04, 0.042), (0.11, 0.26, 0.14, 0.064)], GOLD, 9)

    parts["Chest"] = mb.build_mesh(f"{tag}_Chest", coll)

    # 2. Head
    build_face(mb, cfg)
    add_headgear(mb, cfg)
    parts["Head"] = mb.build_mesh(f"{tag}_Head", coll)

    # 3. Arms & Hands + Street Performer Props!
    prop = cfg.get("prop")
    gloved = cfg.get("gloves", False)
    for s in (-1, 1):
        side = "Arm_L" if s > 0 else "Arm_R"
        mb.lathe([(0.038, 0.042, 0.046), (0.022, 0.066, 0.072), (-0.035, 0.086, 0.092),
                  (-0.185, 0.076, 0.082), (-0.280, 0.072, 0.076)], arm_c, 14)
        parts[side] = mb.build_mesh(f"{tag}_{side}", coll)

        side_h = "Hand_L" if s > 0 else "Hand_R"
        mb.lathe([(0.015, 0.066, 0.070), (-0.105, 0.068, 0.072), (-0.205, 0.056, 0.060)], arm_c, 12)
        hc = IVORY if gloved else SKIN
        mb.band(-0.228, 0.058, 0.062, 0.028, TRIM, n=12)
        mb.oval(0.0, 0.0, -0.281, 0.050, 0.059, 0.080, hc, n=9, m=5)
        parts[side_h] = mb.build_mesh(f"{tag}_{side_h}", coll)
        # what they hold is its own mesh ("Prop" in the game), so it can be
        # hidden, dropped or swung as a weapon

        if s < 0 and prop == "torch":
            # Vertical along forearm when raised overhead with p_torch
            mb.rod((0.0, 0.03, -0.32), (0.0, 0.03, -0.58), 0.024, GOLD, 7)
            mb.oval(0.0, 0.03, -0.64, 0.06, 0.06, 0.11, FIRE_GLOW, n=7, m=4)
        elif prop == "firesticks":
            mb.rod((0.0, 0.04, -0.28), (0.0, 0.32, -0.18), 0.016, STEEL_GREY, 6)
            mb.oval(0.0, 0.36, -0.16, 0.055, 0.055, 0.085, FIRE_GLOW, n=7, m=4)
        elif s < 0 and prop == "staff_orb":
            mb.rod((0.0, 0.06, -0.95), (0.0, 0.06, 0.42), 0.020, WOOD_WARM, 7)
            mb.oval(0.0, 0.06, 0.50, 0.085, 0.085, 0.085, ORB_GLOW, n=10, m=5)
        elif s < 0 and prop == "cutlass":
            mb.rod((0.0, 0.05, -0.28), (0.0, 0.55, -0.22), 0.022, SILVER, 6)
            mb.oval(0.0, 0.12, -0.28, 0.045, 0.02, 0.055, GOLD, n=7, m=4)
        elif s > 0 and prop == "shield":
            mb.oval(0.10, 0.06, -0.24, 0.04, 0.24, 0.28, STEEL_GREY, n=10, m=4)
            mb.oval(0.13, 0.06, -0.24, 0.03, 0.08, 0.08, GOLD, n=8, m=4)
        elif s < 0 and prop == "ankh":
            mb.rod((0.0, 0.05, -0.55), (0.0, 0.05, 0.25), 0.018, GOLD, 6)
            mb.oval(0.0, 0.05, 0.34, 0.065, 0.02, 0.085, GOLD, n=10, m=4)
        elif s < 0 and prop == "bo_staff":
            mb.rod((0.0, -0.50, -0.281), (0.0, 1.00, -0.281), 0.018, WOOD_WARM, 7)
        elif s < 0 and prop == "trumpet":
            mb.rod((0.0, 0.04, -0.26), (0.0, 0.36, -0.20), 0.016, GOLD, 7)
            mb.cone(0.0, 0.36, -0.20, 0.02, 0.075, 0.10, GOLD, tilt_x=radians(-90), n=10)
        elif s < 0 and prop == "crystal_ball":
            mb.oval(0.0, 0.16, -0.24, 0.095, 0.095, 0.095, ORB_GLOW, n=10, m=5)
        elif s < 0 and prop == "lantern":
            mb.box(0.0, 0.06, -0.44, 0.14, 0.14, 0.20, FIRE_GLOW)
        elif s < 0 and prop == "balloon":
            mb.strand([(0.0, 0.04, -0.28, 0.032), (0.0, 0.38, -0.18, 0.032), (0.08, 0.24, -0.24, 0.028)], HOT_PINK, 7)
        elif s < 0 and prop == "bubble_wand":
            mb.rod((0.0, 0.04, -0.28), (0.0, 0.42, -0.18), 0.012, WOOD_WARM, 5)
            mb.oval(0.0, 0.50, -0.16, 0.08, 0.01, 0.08, ORB_GLOW, n=10, m=4)
        elif s < 0 and prop == "puppet":
            mb.box(0.0, 0.16, -0.26, 0.18, 0.18, 0.02, WOOD_WARM)
            mb.oval(0.0, 0.16, -0.52, 0.07, 0.07, 0.11, RED, n=8, m=4)
        elif prop == "drumsticks":
            mb.rod((0.0, 0.05, -0.27), (0.0, 0.42, -0.21), 0.012, WOOD_WARM, 6)
        elif s < 0 and prop == "spray":
            mb.lathe([(-0.34, 0.042, 0.042, 0.05), (-0.18, 0.042, 0.042, 0.05)], STEEL_GREY, 10)
            mb.cone(0.0, 0.05, -0.18, 0.040, 0.016, 0.04, IVORY, n=8)
        elif s < 0 and prop == "oscar":
            mb.lathe([(-0.28, 0.045, 0.045, 0.06), (-0.08, 0.035, 0.035, 0.06)], GOLD, 10)
            mb.oval(0.0, 0.06, -0.04, 0.032, 0.032, 0.04, GOLD, n=8, m=4)
        elif s < 0 and prop == "scroll":
            mb.strand([(-0.14, 0.08, -0.26, 0.028), (0.14, 0.08, -0.26, 0.028)], IVORY, 8)
        elif s < 0 and prop == "violin":
            mb.oval(0.0, 0.16, -0.24, 0.11, 0.18, 0.03, WOOD_WARM, n=10, m=4)
        elif s < 0 and prop == "cane":
            mb.rod((0.0, 0.06, -0.30), (0.0, 0.06, -0.95), 0.016, WOOD_WARM, 7)
            mb.oval(0.0, 0.06, -0.29, 0.03, 0.03, 0.03, GOLD, n=7, m=4)
        if mb.faces:
            mb.build_mesh(f"{tag}_Prop", coll).parent = parts[side_h]

    # 4. Legs & Shoes
    roller = cfg.get("roller")
    for s in (-1, 1):
        side = "Thigh_L" if s > 0 else "Thigh_R"
        mb.lathe([(0.072, 0.108, 0.126), (-0.055, 0.108, 0.122), (-0.220, 0.100, 0.110), (-0.376, 0.094, 0.098)], PANTS, 14)
        parts[side] = mb.build_mesh(f"{tag}_{side}", coll)

        side_c = "Calf_L" if s > 0 else "Calf_R"
        mb.lathe([(0.036, 0.094, 0.098), (-0.140, 0.088, 0.090), (-0.335, 0.082, 0.084)], PANTS, 14)
        mb.oval(0.0, 0.060, -0.368, 0.090, 0.156, 0.058, IVORY if roller else INK, n=12, m=7)
        if roller:
            for wy in (-0.02, 0.12):
                mb.oval(0.0, wy, -0.415, 0.075, 0.035, 0.035, HOT_PINK, n=8, m=4)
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


def p_torch(h, p):
    # Arm raised high overhead (+155° X rot aims -Z fist & torch straight up!)
    p["Arm_R"].rotation_euler = (radians(155), radians(10), 0.0)
    p["Hand_R"].rotation_euler = (radians(12), 0.0, 0.0)

def p_hold(h, p):
    p["Arm_R"].rotation_euler = (radians(34), radians(10), 0.0)
    p["Hand_R"].rotation_euler = (radians(38), 0.0, 0.0)

def p_both_up(h, p):
    p["Arm_R"].rotation_euler = (radians(52), radians(14), 0.0)
    p["Arm_L"].rotation_euler = (radians(52), radians(-14), 0.0)

def p_mime(h, p):
    p["Arm_R"].rotation_euler = (radians(65), radians(6), 0.0)
    p["Arm_L"].rotation_euler = (radians(65), radians(-6), 0.0)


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
    coll = bpy.data.collections.new("MoreStreetPerformers")
    scene.collection.children.link(coll)

    skins = ["ffc99c", "f2b98f", "edb18c", "e7a777", "d88e61", "bf7651", "ad6849", "935940", "73432f"]
    hairs = ["221d24", "462e27", "8a4220", "d49844", "ded2c4", "a34a28"]
    irises = ["5684b5", "5f805c", "ae8050", "75564b", "9076bc"]

    specs = [
        # Row 1: Living Statues & History
        ("Perf_01_CopperLiberty", "tunic", "liberty",  None,        "torch",    p_torch, {"monochrome": True}, COPPER_PATINA, COPPER_PATINA, COPPER_PATINA, COPPER_PATINA, COPPER_PATINA),
        ("Perf_02_BronzeCowboy",  "vest",  "stetson",  None,        "lantern",  p_hold,  {"monochrome": True, "stache": True}, BRONZE, BRONZE, BRONZE, BRONZE, BRONZE),
        ("Perf_03_MarbleGreek",   "tunic", "crop",     None,        "scroll",   p_hold,  {"monochrome": True, "beard": True}, MARBLE_WHITE, GOLD, MARBLE_WHITE, MARBLE_WHITE, MARBLE_WHITE),
        ("Perf_04_Steampunk",     "vest",  "tophat",   "brass_goggles", None,   p_hold,  {"pack": "gears", "stache": True}, "6e2432", GOLD, STEEL_DARK, None, None),
        ("Perf_05_PirateCaptain", "vest",  "pirate",   None,        "cutlass",  p_hold,  {"eyepatch": True, "beard": True}, RED, GOLD, INK, None, None),
        ("Perf_06_MedievalKnight","tunic", "crop",     "knight",    "shield",   p_both_up, {}, SILVER, RED, STEEL_DARK, None, None),
        ("Perf_07_Pharaoh",       "tunic", "pharaoh",  None,        "ankh",     p_hold,  {}, GOLD, BLUE, IVORY, None, None),
        ("Perf_08_VictorianGhost","tunic", "tophat",   None,        "lantern",  p_hold,  {"monochrome": True}, GHOST_PALE, SILVER, GHOST_PALE, GHOST_PALE, GHOST_PALE),

        # Row 2: Cosplay & Icons
        ("Perf_09_Astronaut",     "tunic", "crop",     "astro",     None,       p_both_up, {"pack": "astro", "gloves": True}, IVORY, ORANGE, IVORY, None, None),
        ("Perf_10_WizardMerlin",  "tunic", "wizard",   None,        "staff_orb",p_hold,  {"longbeard": True}, BLUE, GOLD, BLUE, None, "ded2c4"),
        ("Perf_11_CyberGirl",     "tunic", "buns",     "shades",    "scroll",   p_hold,  {"smile": True}, PURPLE, HOT_PINK, INK, None, ARC_CYAN),
        ("Perf_12_Luchador",      "cape_belt","crop",  "lucha",     None,       p_both_up, {"smile": True}, RED, GOLD, RED, None, None),
        ("Perf_13_KungFuMonk",    "tunic", "shaved",   None,        "bo_staff", p_hold,  {}, ORANGE, GOLD, ORANGE, None, None),
        ("Perf_14_DinoMascot",    "tunic", "dino",     None,        None,       p_both_up, {}, EMERALD, GOLD, EMERALD, None, None),
        ("Perf_15_50sGreaser",    "vest",  "pompadour",None,        None,       p_hold,  {"smile": True}, INK, IVORY, "2c3c56", None, INK),
        ("Perf_16_DiscoDiva",     "tunic", "afro",     "star_shades",None,      p_both_up, {"smile": True}, GOLD, HOT_PINK, GOLD, None, "d49844"),

        # Row 3: Circus, Magic & Variety Buskers
        ("Perf_17_ClassicMime",   "striped","beret",   None,        None,       p_mime,  {"gloves": True, "monochrome": True}, INK, IVORY, INK, IVORY, INK),
        ("Perf_18_Puppeteer",     "vest",  "boater",   None,        "puppet",   p_hold,  {"stache": True}, PURPLE, GOLD, INK, None, None),
        ("Perf_19_BalloonTwister","striped","crop",    None,        "balloon",  p_hold,  {"smile": True}, BLUE, HOT_PINK, GOLD, None, None),
        ("Perf_20_FireJuggler",   "vest",  "crop",     None,        "firesticks",p_both_up, {"smile": True}, RED, ORANGE, INK, None, None),
        ("Perf_21_OneManBand",    "vest",  "tophat",   None,        "trumpet",  p_hold,  {"pack": "onemanband", "stache": True}, RED, GOLD, INK, None, None),
        ("Perf_22_BubbleArtist",  "tunic", "stetson",  None,        "bubble_wand",p_hold,{"smile": True}, ARC_CYAN, HOT_PINK, "2c3c56", None, None),
        ("Perf_23_FortuneTeller", "tunic", "veil",     None,        "crystal_ball",p_hold,{}, PURPLE, GOLD, PURPLE, None, None),
        ("Perf_24_JesterClown",   "striped","clown",   None,        "balloon",  p_both_up, {"rednose": True, "gloves": True}, HOT_PINK, GOLD, BLUE, None, RED),

        # Row 4: Musicians & Blvd Characters
        ("Perf_25_Mariachi",      "vest",  "sombrero", None,        "trumpet",  p_hold,  {"stache": True}, INK, SILVER, INK, None, None),
        ("Perf_26_SaxBusker",     "vest",  "tophat",   "shades",    None,       p_hold,  {"sax_chest": True}, "761d34", GOLD, INK, None, None),
        ("Perf_27_ViolinVirtuoso","vest",  "crop",     None,        "violin",   p_hold,  {"smile": True}, INK, IVORY, INK, None, None),
        ("Perf_28_BucketDrummer", "tunic", "back_cap", None,        "drumsticks",p_both_up, {"smile": True}, STEEL_DARK, RED, "2c3c56", None, None),
        ("Perf_29_TapDancer",     "vest",  "boater",   None,        "cane",     p_hold,  {"smile": True}, INK, RED, INK, None, None),
        ("Perf_30_RollerDisco",   "striped","crop",    "star_shades",None,      p_both_up, {"roller": True, "smile": True}, ARC_CYAN, HOT_PINK, BLUE, None, None),
        ("Perf_31_SprayArtist",   "tunic", "back_cap", "respirator","spray",    p_hold,  {}, EMERALD, ARC_CYAN, INK, None, None),
        ("Perf_32_GlamourStar",   "tunic", "buns",     "shades",    "oscar",    p_hold,  {"smile": True}, EMERALD, GOLD, EMERALD, None, "e8cf86"),
    ]

    batches = []
    for idx, (pid, outfit, hat, glasses, prop, pose, extra, c_col, t_col, p_col, skin_ov, hair_ov) in enumerate(specs):
        row = idx // 8
        col = idx % 8
        pos = (-6.3 + col * 1.8, 4.5 - row * 3.0)
        cfg = {
            "id": pid, "outfit": outfit, "hat": hat, "glasses": glasses, "prop": prop, **extra
        }
        parts = build_performer(coll, cfg)
        assemble_character(pid, parts, pos, 0.0, coll, pose_fn=pose)
        sk = skin_ov or skins[idx % len(skins)]
        hr = hair_ov or hairs[idx % len(hairs)]
        pal = {
            SKIN: sk, HAIR: hr, WHISKERS: hr,
            IRIS: irises[idx % len(irises)], BLUSH: "d88269",
            COAT: c_col, PANTS: p_col, TRIM: t_col, KNIT: IVORY,
        }
        batches.append((list(parts.values()), pal, pid))

    bpy.ops.export_scene.gltf(
        filepath=str(HERE / "CityLife_MorePerformers_32.glb"),
        export_format="GLB",
        export_yup=True,
        export_vertex_color="ACTIVE",
        export_apply=False,
    )

    for objs, pal, tag in batches:
        apply_preview_materials(objs, pal, tag, emissive_hexes=(FIRE_GLOW, ORB_GLOW))

    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            space = area.spaces.active
            space.shading.color_type = "MATERIAL"
            space.overlay.show_overlays = False

    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "CityLife_MorePerformers_32.blend"), compress=True)
    print(f"Saved CityLife_MorePerformers_32.blend and .glb ({len(specs)} performers)")


if __name__ == "__main__":
    main()
