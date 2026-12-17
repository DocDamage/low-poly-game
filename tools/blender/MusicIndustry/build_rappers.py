"""Build 10 Distinct WorldBuilder Hip-Hop / Rap Performers:
  1. Rapper_01_KingGold     (Crimson puffer, chunky gold chain & medallion, gold shades, gold mic)
  2. Rapper_02_AlleyFlow    (Teal open hoodie + hood, gold tooth grin, shoulder boombox)
  3. Rapper_03_CyberBarz    (Silver cyber-bomber, neon visor specs, silver locs, MPC beat pad)
  4. Rapper_04_OldSchoolDJ  (Retro red/black tracksuit, bucket hat, rope chain, vinyl record)
  5. Rapper_05_FrostBite    (Fur-collar ice overcoat, iced pendant, beanie, chrome mic)
  6. Rapper_06_WestCoast    (Plaid flannel over white tank, backwards cap, dark shades, mic)
  7. Rapper_07_VarsityKid   (Purple/gold varsity jacket, high flattop, neck studio headphones, mic)
  8. Rapper_08_DrillShade   (Utility puffer vest + hoodie, beanie, bandana mask, chrome mic)
  9. Rapper_09_JazzHop      (Caramel suede jacket, fedora, wire specs, vintage mic)
 10. Rapper_10_DiamondQueen (Magenta/gold cropped bomber, twin afro puffs, hoops, gold mic)

Outputs MusicPerformers_Rappers.blend and MusicPerformers_Rappers.glb.
Run with:
  blender --background --factory-startup --python-exit-code 1 --python tools/blender/MusicIndustry/build_rappers.py
"""
from pathlib import Path
from math import sin, cos, pi, tau, radians
import bpy
import bmesh
from mathutils import Vector

HERE = Path(__file__).resolve().parent

SKIN, HAIR, COAT, PANTS, TRIM, IRIS, KNIT, WHISKERS, BLUSH = range(1, 10)
INK = "241d2b"
EYE_WHITE = "fffaf2"
EYE_GLINT = "e6f6ff"
TEETH = "fff8e4"
LIP = "8e4538"
SHADE_LENS = "1b2432"
TINT_PINK = "c44a84"
STEEL_GREY = "7c8594"
STEEL_DARK = "393f4d"
CHROME = "d4dce6"
GOLD = "ebb944"
SILVER = "d0d8e6"
IVORY = "eee8da"
WOOD_WARM = "9b683e"
DENIM = "344662"
ICE_WHITE = "eef4ff"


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

    def oval(self, x, y, z, rx, ry, rz, col, tilt_y=0.0, tilt_x=0.0, n=10, m=6):
        rows = []
        cy, sy = cos(tilt_y), sin(tilt_y)
        cx, sx = cos(tilt_x), sin(tilt_x)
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
                row.append((x + ax, y + ay, z + az2))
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

    def open_hood(self, col, inner_col=INK):
        ang0 = pi * 0.5 + 0.74
        ang1 = pi * 0.5 + tau - 0.74
        rows_o, rows_i = [], []
        hood_rings = [
            (0.025, 0.255, 0.225),
            (0.145, 0.308, 0.270),
            (0.310, 0.320, 0.282),
            (0.455, 0.290, 0.255),
            (0.545, 0.195, 0.175),
        ]
        for z, rx, ry in hood_rings:
            ro, ri = [], []
            for j in range(21):
                a = ang0 + (ang1 - ang0) * (j / 20)
                ro.append((rx * cos(a), -0.022 + ry * sin(a), z))
                ri.append(((rx - 0.024) * cos(a), -0.022 + (ry - 0.024) * sin(a), z))
            rows_o.append(ro)
            rows_i.append(ri)
        self.surface(rows_o, col, closed=False, caps=False)
        self.surface([list(reversed(r)) for r in rows_i], inner_col, closed=False, caps=False)
        self.surface([[rows_o[k][0], rows_i[k][0]] for k in range(len(hood_rings))], col, closed=False, caps=False)
        self.surface([[rows_i[k][-1], rows_o[k][-1]] for k in range(len(hood_rings))], col, closed=False, caps=False)
        self.oval(0.0, -0.022, 0.548, 0.195, 0.175, 0.042, col, n=16, m=5)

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
    jaw = cfg.get("jaw", 0.150)
    mb.lathe([
        (0.000, 0.064, 0.067, 0.035),
        (0.026, jaw, 0.132, 0.033),
        (0.088, 0.222, 0.181, 0.023),
        (0.150, 0.254, 0.210, 0.012),
        (0.238, 0.260, 0.218, 0.003),
        (0.337, 0.248, 0.210, 0.000),
        (0.433, 0.208, 0.178, 0.000),
        (0.483, 0.140, 0.120, 0.000),
        (0.506, 0.080, 0.074, 0.000),
    ], SKIN, 24)

    for s in (-1, 1):
        mb.oval(s * 0.254, 0.0, 0.160, 0.046, 0.034, 0.064, SKIN)
        mb.oval(s * 0.265, 0.028, 0.160, 0.020, 0.009, 0.034, BLUSH)
        mb.oval(s * 0.152, 0.182, 0.126, 0.038, 0.009, 0.017, BLUSH, tilt_y=0.12 * s)
        if cfg.get("hoops"):
            mb.oval(s * 0.265, 0.0, 0.092, 0.014, 0.046, 0.046, GOLD, n=10, m=5)

    for s in (-1, 1):
        x = s * 0.102
        mb.oval(x, 0.206, 0.202, 0.046, 0.024, 0.066, INK, tilt_y=s * 0.04, n=14, m=8)
        mb.oval(x, 0.226, 0.195, 0.033, 0.008, 0.048, IRIS, tilt_y=s * 0.04, n=12)
        mb.oval(x, 0.234, 0.203, 0.021, 0.005, 0.036, INK)
        mb.oval(x - 0.012, 0.241, 0.226, 0.012, 0.003, 0.013, EYE_WHITE)
        mb.oval(x + 0.015, 0.236, 0.177, 0.006, 0.003, 0.006, EYE_GLINT, n=6, m=4)
        mb.strand([(s * 0.048, 0.216, 0.278, 0.008), (s * 0.090, 0.211, 0.294, 0.014), (s * 0.138, 0.188, 0.289, 0.011)], mb.shade(HAIR, 0.74), 6)

    mb.oval(0.0, 0.219, 0.146, 0.031, 0.030, 0.023, SKIN)
    mouth = cfg.get("mouth", "grill")
    if mouth == "grill":
        # Big confident smile with gold grill!
        mb.strand([(-0.046, 0.206, 0.098, 0.004), (-0.018, 0.213, 0.084, 0.006),
                   (0.018, 0.213, 0.084, 0.006), (0.046, 0.206, 0.098, 0.004)], LIP, 6)
        mb.oval(0.0, 0.216, 0.092, 0.032, 0.005, 0.011, GOLD)
    elif mouth == "sing":
        mb.oval(0.0, 0.214, 0.088, 0.038, 0.016, 0.030, INK, n=12, m=5)
        mb.oval(0.0, 0.220, 0.105, 0.024, 0.006, 0.008, TEETH, n=10, m=4)
    else:
        mb.strand([(-0.040, 0.208, 0.089, 0.004), (-0.010, 0.213, 0.087, 0.006),
                   (0.020, 0.212, 0.090, 0.006), (0.042, 0.206, 0.098, 0.004)], LIP, 6)

    if cfg.get("beard"):
        mb.lathe([(-0.006, 0.068, 0.070, 0.036), (0.024, 0.168, 0.134, 0.033), (0.064, 0.208, 0.162, 0.024)], mb.shade(WHISKERS, 0.86), 20)
    elif cfg.get("goatee"):
        mb.oval(0.0, 0.195, 0.045, 0.065, 0.048, 0.055, WHISKERS, n=12, m=5)
    if cfg.get("stache") or cfg.get("beard") or cfg.get("goatee"):
        for s in (-1, 1):
            mb.strand([(0.0, 0.224, 0.114, 0.011), (0.046 * s, 0.233, 0.110, 0.014), (0.078 * s, 0.218, 0.096, 0.007)], WHISKERS, 6)

    if cfg.get("mask") == "bandana":
        mb.lathe([(0.008, 0.115, 0.112, 0.035), (0.055, 0.205, 0.168, 0.028),
                  (0.115, 0.242, 0.198, 0.018), (0.155, 0.235, 0.208, 0.010)], COAT, 22)
        mb.oval(0.0, 0.222, 0.132, 0.062, 0.035, 0.048, COAT, n=10, m=5)

    g = cfg.get("glasses")
    if g == "cyber":
        mb.box(0.0, 0.262, 0.205, 0.34, 0.018, 0.088, SHADE_LENS)
        mb.box(0.0, 0.264, 0.245, 0.35, 0.022, 0.016, TRIM)
        for s in (-1, 1):
            mb.rod((s * 0.175, 0.262, 0.225), (s * 0.255, 0.02, 0.210), 0.008, TRIM, 6)
    elif g:
        fc = GOLD if g in ("gold", "aviator", "pink", "wire") else INK
        lc = TINT_PINK if g == "pink" else SHADE_LENS
        for s in (-1, 1):
            path = [(s * 0.106 + 0.080 * cos(j * tau / 18), 0.264 - 0.05 * abs(s * 0.106 + 0.080 * cos(j * tau / 18)),
                     0.202 + 0.064 * sin(j * tau / 18), 0.008) for j in range(19)]
            mb.strand(path, fc, 6)
            mb.rod((s * 0.186, 0.252, 0.214), (s * 0.255, 0.02, 0.205), 0.007, fc, 6)
            if g != "wire":
                mb.oval(s * 0.106, 0.250, 0.202, 0.072, 0.015, 0.058, lc, n=14, m=5)
        mb.rod((-0.028, 0.265, 0.218), (0.028, 0.265, 0.218), 0.007, fc, 6)


def add_headgear(mb, cfg):
    hat = cfg.get("hat", "fade")
    mb.oval(0.0, -0.070, 0.275, 0.272, 0.194, 0.248, HAIR, n=16, m=9)
    for s in (-1, 1):
        mb.oval(s * 0.240, 0.064, 0.290, 0.038, 0.062, 0.105, HAIR, tilt_y=0.14 * s)

    if hat == "hood":
        mb.lathe([(0.320, 0.268, 0.230, 0.0), (0.410, 0.258, 0.220, 0.0)], HAIR, 18)
        for i in range(5):
            mb.oval(-0.12 + i * 0.06, 0.195, 0.345, 0.048, 0.042, 0.062, HAIR, tilt_y=0.25)
        mb.open_hood(COAT)
    elif hat == "afro_puffs":
        mb.lathe([(0.320, 0.274, 0.234, 0.0), (0.425, 0.264, 0.224, 0.0), (0.505, 0.195, 0.165, 0.0)], HAIR, 20)
        for s in (-1, 1):
            mb.oval(s * 0.22, -0.02, 0.54, 0.155, 0.155, 0.155, HAIR, n=14, m=8)
    elif hat == "locs":
        mb.lathe([(0.320, 0.278, 0.236, 0.0), (0.420, 0.268, 0.228, 0.0), (0.508, 0.200, 0.170, 0.0)], HAIR, 20)
        for j in range(10):
            a = -0.35 + j * (pi + 0.70) / 9
            mb.strand([(0.20 * cos(a), -0.02 - 0.15 * sin(a), 0.45, 0.036),
                       (0.26 * cos(a), -0.06 - 0.20 * sin(a), 0.20, 0.034),
                       (0.25 * cos(a), -0.08 - 0.20 * sin(a), -0.02, 0.028)], mb.shade(HAIR, 0.88 + 0.08 * (j % 2)), 7)
    elif hat == "flattop":
        mb.lathe([(0.315, 0.276, 0.236, 0.0), (0.425, 0.274, 0.236, 0.0), (0.575, 0.270, 0.234, 0.0)], HAIR, 20)
    elif hat == "bucket":
        mb.lathe([(0.350, 0.296, 0.258, 0.0), (0.485, 0.255, 0.224, 0.0), (0.530, 0.195, 0.170, 0.0)], COAT, 22)
        mb.band(0.355, 0.300, 0.262, 0.032, TRIM, n=22)
        mb.lathe([(0.295, 0.375, 0.340, 0.0), (0.355, 0.300, 0.262, 0.0)], COAT, 22)
    elif hat == "beanie":
        mb.lathe([(0.312, 0.282, 0.244, 0.0), (0.418, 0.308, 0.270, 0.0), (0.535, 0.258, 0.220, 0.0), (0.615, 0.145, 0.125, -0.04)], COAT, 24)
        mb.band(0.312, 0.306, 0.268, 0.092, TRIM, n=24)
    elif hat == "back_cap":
        mb.lathe([(0.320, 0.298, 0.258, 0.0), (0.455, 0.278, 0.248, 0.0), (0.562, 0.205, 0.175, 0.0), (0.578, 0.140, 0.125, 0.0)], COAT, 22)
        mb.band(0.325, 0.302, 0.262, 0.028, TRIM, n=22)
        mb.oval(0.0, -0.228, 0.326, 0.225, 0.175, 0.022, TRIM, n=20)
    elif hat == "fedora":
        mb.lathe([(0.345, 0.302, 0.264, 0.0), (0.455, 0.278, 0.246, 0.0), (0.555, 0.210, 0.185, 0.0)], COAT, 22)
        mb.band(0.358, 0.306, 0.268, 0.042, TRIM, n=22)
        mb.oval(0.0, 0.0, 0.355, 0.415, 0.375, 0.022, COAT, n=24)
    else:  # fade
        mb.lathe([(0.320, 0.276, 0.236, 0.0), (0.435, 0.268, 0.228, 0.0), (0.520, 0.205, 0.175, 0.0)], HAIR, 20)


def build_rapper(coll, cfg):
    parts = {}
    mb = MeshBuilder()
    tag = cfg["id"]
    outfit = cfg["outfit"]
    heavy = cfg.get("heavy", False)
    w_w = 0.212 if heavy else 0.194
    w_c = 0.236 if heavy else 0.218

    # 1. Chest
    if outfit == "puffer":
        mb.lathe([(-0.040, w_w, 0.146), (0.065, w_w + 0.005, 0.150), (0.255, w_w + 0.005, 0.150),
                  (0.390, w_c, 0.146), (0.458, 0.196, 0.126), (0.498, 0.104, 0.095)], INK, 20)
        mb.lathe([(0.462, 0.088, 0.082), (0.567, 0.075, 0.073)], SKIN, 16)
        for z_puf in (0.02, 0.14, 0.26, 0.38):
            mb.oval(0.0, 0.0, z_puf, w_c + 0.024, 0.185, 0.075, COAT, n=18, m=5)
        arm_c = COAT
    elif outfit == "fur_coat":
        mb.lathe([(-0.040, w_w, 0.148), (0.065, w_w + 0.005, 0.152), (0.255, w_w + 0.005, 0.150),
                  (0.390, w_c, 0.146), (0.458, 0.198, 0.126), (0.498, 0.104, 0.095)], INK, 20)
        mb.lathe([(0.462, 0.088, 0.082), (0.567, 0.075, 0.073)], SKIN, 16)
        for s in (-1, 1):
            mb.box(s * 0.145, -0.015, 0.155, 0.135, 0.315, 0.56, COAT)
        mb.box(0.0, -0.145, 0.155, 0.38, 0.06, 0.56, COAT)
        mb.lathe([(0.440, 0.225, 0.165, -0.02), (0.515, 0.238, 0.175, -0.02), (0.545, 0.168, 0.135, -0.02)], ICE_WHITE, 20)
        arm_c = COAT
    elif outfit == "hoodie":
        mb.lathe([(-0.040, w_w + 0.006, 0.150), (0.065, w_w + 0.010, 0.154), (0.255, w_w + 0.010, 0.154),
                  (0.390, w_c + 0.008, 0.150), (0.460, 0.202, 0.132), (0.502, 0.112, 0.102)], COAT, 20)
        mb.lathe([(0.462, 0.088, 0.082), (0.567, 0.075, 0.073)], SKIN, 16)
        mb.oval(0.0, 0.145, 0.095, 0.155, 0.042, 0.085, mb.shade(COAT, 0.78), n=12, m=5)
        arm_c = COAT
    elif outfit == "hoodie_vest":
        mb.lathe([(-0.035, w_w, 0.150), (0.065, w_w + 0.006, 0.154), (0.255, w_w + 0.010, 0.158),
                  (0.390, w_c + 0.010, 0.156), (0.465, 0.205, 0.138), (0.510, 0.130, 0.120)], KNIT, 20)
        mb.lathe([(0.462, 0.088, 0.082), (0.567, 0.075, 0.073)], SKIN, 16)
        mb.lathe([(0.025, w_w + 0.012, 0.162), (0.260, w_w + 0.018, 0.168), (0.455, 0.212, 0.148)], COAT, 20)
        arm_c = KNIT
    elif outfit == "tracksuit":
        mb.lathe([(-0.040, w_w, 0.146), (0.065, w_w + 0.004, 0.149), (0.255, w_w + 0.004, 0.148),
                  (0.390, w_c, 0.144), (0.458, 0.196, 0.125), (0.498, 0.104, 0.095)], COAT, 20)
        mb.lathe([(0.462, 0.088, 0.082), (0.567, 0.075, 0.073)], SKIN, 16)
        mb.band(0.46, 0.118, 0.106, 0.055, TRIM, n=18)
        mb.rod((0.0, 0.152, 0.45), (0.0, 0.152, 0.0), 0.009, TRIM, 6)
        arm_c = COAT
    elif outfit == "flannel":
        mb.lathe([(-0.040, w_w, 0.146), (0.065, w_w + 0.004, 0.149), (0.255, w_w + 0.004, 0.148),
                  (0.390, w_c, 0.144), (0.458, 0.196, 0.125), (0.498, 0.104, 0.095)], ICE_WHITE, 20)
        mb.lathe([(0.462, 0.088, 0.082), (0.567, 0.075, 0.073)], SKIN, 16)
        for s in (-1, 1):
            mb.box(s * 0.13, 0.0, 0.19, 0.14, 0.31, 0.50, COAT)
        mb.box(0.0, -0.135, 0.19, 0.36, 0.06, 0.50, COAT)
        for z_pl in (0.06, 0.20, 0.34):
            mb.box(0.0, -0.155, z_pl, 0.37, 0.025, 0.04, TRIM)
        arm_c = COAT
    elif outfit == "varsity":
        mb.lathe([(-0.040, w_w + 0.008, 0.152), (0.080, w_w + 0.012, 0.156), (0.260, w_w + 0.010, 0.156),
                  (0.390, w_c + 0.008, 0.152), (0.460, 0.200, 0.132), (0.502, 0.108, 0.098)], COAT, 20)
        mb.lathe([(0.462, 0.088, 0.082), (0.567, 0.075, 0.073)], SKIN, 16)
        mb.band(-0.04, w_w + 0.012, 0.156, 0.055, TRIM, n=20)
        mb.box(0.0, 0.158, 0.24, 0.036, 0.02, 0.38, TRIM)
        mb.box(0.09, 0.158, 0.31, 0.08, 0.02, 0.09, KNIT)
        arm_c = TRIM
    else:  # bomber / chore
        mb.lathe([(-0.040, w_w, 0.146), (0.065, w_w + 0.004, 0.149), (0.255, w_w + 0.004, 0.148),
                  (0.390, w_c, 0.144), (0.458, 0.196, 0.125), (0.498, 0.104, 0.095)], KNIT, 20)
        mb.lathe([(0.462, 0.088, 0.082), (0.567, 0.075, 0.073)], SKIN, 16)
        mb.lathe([(0.055, w_w + 0.012, 0.156), (0.260, w_w + 0.014, 0.160), (0.450, w_c + 0.010, 0.154)], COAT, 20)
        mb.band(0.055, w_w + 0.015, 0.158, 0.045, TRIM, n=20)
        arm_c = COAT

    # Bling / Chains / Neck Headphones (proud Y=+0.205 so never hidden by coats)!
    chain = cfg.get("chain")
    if chain in ("gold", "medallion", "silver"):
        ch_c = SILVER if chain == "silver" else GOLD
        mb.strand([(-0.095, 0.11, 0.465, 0.020), (0.0, 0.215, 0.27, 0.024), (0.095, 0.11, 0.465, 0.020)], ch_c, 8)
        if chain == "medallion":
            mb.oval(0.0, 0.225, 0.20, 0.068, 0.018, 0.068, GOLD, n=12, m=4)
            mb.oval(0.0, 0.238, 0.20, 0.036, 0.010, 0.036, ICE_WHITE, n=8, m=4)
    if cfg.get("neck_phones"):
        mb.strand([(-0.125, 0.04, 0.46, 0.016), (0.0, -0.10, 0.47, 0.016), (0.125, 0.04, 0.46, 0.016)], INK, 7)
        for s in (-1, 1):
            mb.oval(s * 0.13, 0.12, 0.43, 0.042, 0.042, 0.050, TRIM, n=10, m=5)

    parts["Chest"] = mb.build_mesh(f"{tag}_Chest", coll)

    # 2. Head
    build_face(mb, cfg)
    add_headgear(mb, cfg)
    parts["Head"] = mb.build_mesh(f"{tag}_Head", coll)

    # 3. Arms & Hands + Hip-Hop Props!
    prop = cfg.get("prop")
    for s in (-1, 1):
        side = "Arm_L" if s > 0 else "Arm_R"
        mb.lathe([(0.038, 0.042, 0.046), (0.022, 0.066, 0.072), (-0.035, 0.086, 0.092),
                  (-0.185, 0.076, 0.082), (-0.280, 0.072, 0.076)], arm_c, 16)
        if outfit == "tracksuit":
            mb.rod((s * 0.080, 0.0, 0.02), (s * 0.072, 0.0, -0.27), 0.009, TRIM, 6)
        parts[side] = mb.build_mesh(f"{tag}_{side}", coll)

        side_h = "Hand_L" if s > 0 else "Hand_R"
        mb.lathe([(0.015, 0.066, 0.070), (-0.105, 0.068, 0.072), (-0.205, 0.056, 0.060)], arm_c, 14)
        mb.band(-0.228, 0.058, 0.062, 0.028, GOLD, n=14)
        mb.oval(0.0, 0.0, -0.281, 0.050, 0.059, 0.080, SKIN, n=10, m=6)
        mb.oval(-s * 0.032, 0.043, -0.267, 0.026, 0.032, 0.046, SKIN, n=8, m=5)

        if s < 0 and prop in ("mic_gold", "mic_chrome", "mic_vintage"):
            hc = GOLD if prop == "mic_gold" else CHROME
            mb.rod((0.0, 0.01, -0.29), (0.0, 0.24, -0.17), 0.020, hc, 8)
            mb.oval(0.0, 0.26, -0.16, 0.042, 0.048, 0.042, ICE_WHITE if prop == "mic_chrome" else GOLD, n=10, m=6)
        elif s < 0 and prop == "boombox":
            # Carried cleanly outward on right side, facing forward!
            mb.box(-0.08, 0.06, -0.42, 0.48, 0.18, 0.28, STEEL_DARK)
            for bx in (-0.22, 0.06):
                mb.oval(bx, 0.16, -0.42, 0.078, 0.015, 0.078, INK, n=10, m=4)
            mb.box(-0.08, 0.16, -0.42, 0.11, 0.015, 0.08, GOLD)
            mb.strand([(-0.20, 0.06, -0.28, 0.015), (-0.20, 0.06, -0.21, 0.015), (0.04, 0.06, -0.21, 0.015), (0.04, 0.06, -0.28, 0.015)], CHROME, 6)
        elif s < 0 and prop == "mpc":
            # Tilted forward so colorful beat-pads are clearly visible!
            mb.box(0.0, 0.18, -0.22, 0.34, 0.04, 0.26, STEEL_DARK, tilt_x=radians(32))
            for px in (-0.09, 0.0, 0.09):
                for pz in (-0.28, -0.17):
                    mb.box(px, 0.205, pz, 0.055, 0.018, 0.055, TRIM, tilt_x=radians(32))
        elif s < 0 and prop == "vinyl":
            mb.oval(0.0, 0.16, -0.25, 0.18, 0.022, 0.18, INK, n=16, m=4)
            mb.oval(0.0, 0.16, -0.25, 0.060, 0.026, 0.060, TRIM, n=10, m=4)

        parts[side_h] = mb.build_mesh(f"{tag}_{side_h}", coll)

    # 4. Legs & Sneakers
    leg_c = DENIM if cfg.get("denim") else PANTS
    for s in (-1, 1):
        side = "Thigh_L" if s > 0 else "Thigh_R"
        mb.lathe([(0.072, 0.108, 0.126), (-0.055, 0.108, 0.122), (-0.220, 0.100, 0.110), (-0.376, 0.094, 0.098)], leg_c, 16)
        if outfit == "tracksuit":
            mb.rod((s * 0.105, 0.0, 0.05), (s * 0.094, 0.0, -0.36), 0.009, TRIM, 6)
        parts[side] = mb.build_mesh(f"{tag}_{side}", coll)

        side_c = "Calf_L" if s > 0 else "Calf_R"
        mb.lathe([(0.036, 0.094, 0.098), (-0.140, 0.088, 0.090), (-0.335, 0.082, 0.084)], leg_c, 16)
        if outfit == "tracksuit":
            mb.rod((s * 0.090, 0.0, 0.02), (s * 0.082, 0.0, -0.31), 0.008, TRIM, 6)
        mb.oval(0.0, 0.060, -0.368, 0.090, 0.156, 0.058, COAT, n=14, m=8)
        mb.oval(0.0, 0.062, -0.405, 0.094, 0.160, 0.022, ICE_WHITE, n=14, m=5)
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


def pose_rap_mic(hips, p):
    p["Arm_R"].rotation_euler = (radians(38), radians(16), 0.0)
    p["Hand_R"].rotation_euler = (radians(34), radians(-22), 0.0)
    p["Arm_L"].rotation_euler = (radians(26), radians(-22), 0.0)
    p["Hand_L"].rotation_euler = (radians(28), 0.0, 0.0)

def pose_shoulder_box(hips, p):
    p["Arm_R"].rotation_euler = (radians(16), radians(16), 0.0)
    p["Hand_R"].rotation_euler = (radians(24), 0.0, 0.0)
    p["Arm_L"].rotation_euler = (radians(22), radians(-24), 0.0)

def pose_mpc_hold(hips, p):
    p["Arm_R"].rotation_euler = (radians(24), radians(10), 0.0)
    p["Hand_R"].rotation_euler = (radians(34), 0.0, 0.0)
    p["Arm_L"].rotation_euler = (radians(32), radians(-16), 0.0)
    p["Hand_L"].rotation_euler = (radians(36), 0.0, 0.0)


def hex_to_linear(h):
    return tuple((int(h[k:k + 2], 16) / 255.0) ** 2.2 for k in (0, 2, 4))


def apply_preview_materials(objs, pal_hex, prefix):
    pal = {k: hex_to_linear(v) for k, v in pal_hex.items()}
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
                mats[key] = mat
            mat = mats[key]
            if me.materials.find(mat.name) < 0:
                me.materials.append(mat)
            poly.material_index = me.materials.find(mat.name)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    coll = bpy.data.collections.new("Rappers")
    scene.collection.children.link(coll)

    # 10 Distinct Rappers in 2 clean staggered rows (Front Row Y=+1.4, Back Row Y=-1.4 facing +Y!)
    roster = [
        {"id": "Rapper_01_KingGold",    "pos": (-4.4,  1.4), "rot": -0.06, "build": 1.08, "height": 1.03, "heavy": True,  "skin": "935940", "hair": "201b22", "iris": "ae8050", "coat": "b82a2a", "pants": "22222a", "trim": GOLD,      "knit": "262630", "outfit": "puffer",      "hat": "fade",       "glasses": "gold",  "chain": "medallion", "goatee": True,  "prop": "mic_gold",   "pose": pose_rap_mic},
        {"id": "Rapper_02_AlleyFlow",   "pos": (-2.4,  1.4), "rot": -0.03, "build": 1.00, "height": 1.00, "skin": "ad6849", "hair": "241f28", "iris": "5f805c", "coat": "1d7868", "pants": "262a34", "trim": GOLD,      "knit": "f0ece0", "outfit": "hoodie",      "hat": "hood",       "chain": "gold",      "mouth": "grill", "prop": "boombox",  "pose": pose_shoulder_box},
        {"id": "Rapper_03_CyberBarz",   "pos": (-0.4,  1.4), "rot":  0.00, "build": 0.98, "height": 1.01, "skin": "d88e61", "hair": "d0d8e6", "iris": "34d8dc", "coat": "5c6878", "pants": "1e2028", "trim": "34d8dc",  "knit": "222430", "outfit": "bomber",      "hat": "locs",       "glasses": "cyber", "chain": "silver",    "prop": "mpc",      "pose": pose_mpc_hold},
        {"id": "Rapper_04_OldSchoolDJ", "pos": ( 1.6,  1.4), "rot":  0.03, "build": 1.06, "height": 1.02, "skin": "73432f", "hair": "221d24", "iris": "75564b", "coat": "c63232", "pants": "222228", "trim": ICE_WHITE, "knit": "222228", "outfit": "tracksuit",   "hat": "bucket",     "glasses": "aviator", "chain": "gold",    "stache": True, "prop": "vinyl", "pose": pose_mpc_hold},
        {"id": "Rapper_05_FrostBite",   "pos": ( 3.6,  1.4), "rot":  0.06, "build": 1.10, "height": 1.04, "heavy": True,  "skin": "f2b98f", "hair": "462e27", "iris": "5684b5", "coat": "323c4c", "pants": "1f222a", "trim": ICE_WHITE, "knit": "1e222c", "outfit": "fur_coat",    "hat": "beanie",     "glasses": "aviator", "chain": "medallion", "beard": True, "prop": "mic_chrome", "pose": pose_rap_mic},

        {"id": "Rapper_06_WestCoast",   "pos": (-3.4, -1.4), "rot": -0.06, "build": 1.04, "height": 1.02, "skin": "bf7651", "hair": "241f28", "iris": "75564b", "coat": "2a4e84", "pants": "2c3c56", "trim": ICE_WHITE, "knit": "24242c", "outfit": "flannel",     "hat": "back_cap",   "glasses": "shades",  "chain": "silver",    "goatee": True, "denim": True, "prop": "mic_gold", "pose": pose_rap_mic},
        {"id": "Rapper_07_VarsityKid",  "pos": (-1.4, -1.4), "rot": -0.03, "build": 0.98, "height": 1.01, "skin": "935940", "hair": "201b22", "iris": "ae8050", "coat": "62348c", "pants": "22202c", "trim": GOLD,      "knit": "e8ecf4", "outfit": "varsity",     "hat": "flattop",    "neck_phones": True, "mouth": "sing",    "prop": "mic_chrome", "pose": pose_rap_mic},
        {"id": "Rapper_08_DrillShade",  "pos": ( 0.6, -1.4), "rot":  0.00, "build": 1.02, "height": 1.00, "skin": "73432f", "hair": "1e1a22", "iris": "75564b", "coat": "22242c", "pants": "1a1c22", "trim": "d4483a",  "knit": "4c525e", "outfit": "hoodie_vest", "hat": "beanie",     "mask": "bandana", "glasses": "shades",  "prop": "mic_chrome", "pose": pose_rap_mic},
        {"id": "Rapper_09_JazzHop",     "pos": ( 2.6, -1.4), "rot":  0.03, "build": 1.00, "height": 1.01, "skin": "d88e61", "hair": "3d231c", "iris": "5f805c", "coat": "b8742c", "pants": "322824", "trim": "eed49c",  "knit": "282428", "outfit": "bomber",      "hat": "fedora",     "glasses": "wire",    "goatee": True,    "prop": "mic_vintage", "pose": pose_rap_mic},
        {"id": "Rapper_10_DiamondQueen","pos": ( 4.6, -1.4), "rot":  0.06, "build": 0.92, "height": 0.97, "skin": "ad6849", "hair": "241c24", "iris": "9076bc", "coat": "c6387e", "pants": "24202c", "trim": GOLD,      "knit": "f2e8dc", "outfit": "bomber",      "hat": "afro_puffs", "glasses": "pink",    "hoops": True,     "chain": "gold", "mouth": "sing", "prop": "mic_gold", "pose": pose_rap_mic},
    ]

    batches = []
    for cfg in roster:
        parts = build_rapper(coll, cfg)
        assemble_character(cfg["id"], parts, cfg["pos"], cfg["rot"], coll,
                           build_scale=cfg["build"], height_scale=cfg["height"], pose_fn=cfg.get("pose"))
        pal = {
            SKIN: cfg["skin"], HAIR: cfg["hair"], WHISKERS: cfg["hair"], IRIS: cfg["iris"], BLUSH: "d88269",
            COAT: cfg["coat"], PANTS: cfg["pants"], TRIM: cfg["trim"], KNIT: cfg["knit"],
        }
        batches.append((list(parts.values()), pal, cfg["id"]))

    bpy.ops.export_scene.gltf(
        filepath=str(HERE / "MusicPerformers_Rappers.glb"),
        export_format="GLB",
        export_yup=True,
        export_vertex_color="ACTIVE",
        export_apply=False,
    )

    for objs, pal, tag in batches:
        apply_preview_materials(objs, pal, tag)

    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            space = area.spaces.active
            space.shading.color_type = "MATERIAL"
            space.overlay.show_overlays = False

    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "MusicPerformers_Rappers.blend"), compress=True)
    print(f"Saved MusicPerformers_Rappers.blend and .glb ({len(roster)} rappers)")


if __name__ == "__main__":
    main()
