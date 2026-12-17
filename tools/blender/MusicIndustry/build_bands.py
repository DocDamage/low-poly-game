"""Build WorldBuilder Music Industry Performers — Bands & Vocal Groups:
  - 3 Rock Bands (4 members each = 12): The Iron Volts, Neon Static, Crimson Tide
  - 3 R&B Groups (3 members each = 9): Velvet Harmony, Midnight Silk, Solar Groove
  - 2 Boy Bands (4 members each = 8): Starlight 4, Apex Crew

Total: 29 stylized low-poly performers matching HarborCast / resident.gd pivots
and Wardrobe shader vertex-color encoding.

Outputs MusicPerformers_Bands.blend and MusicPerformers_Bands.glb.
Run with:
  blender --background --factory-startup --python-exit-code 1 --python tools/blender/MusicIndustry/build_bands.py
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
TINT_PINK = "b84c78"
TINT_AMBER = "c48436"
STEEL_GREY = "7c8594"
STEEL_DARK = "393f4d"
CHROME = "d4dce6"
GOLD = "e5b85c"
SILVER = "cfd6e2"
IVORY = "eee8da"
WOOD_WARM = "9b683e"
WOOD_DARK = "4e3426"
DENIM = "344662"
CRIMSON = "b22a34"
NEON_CYAN = "34d8dc"
NEON_PINK = "de4ca2"

GROUP_PALS = {
    # 3 Rock Bands
    "IronVolts":   {COAT: "23242c", PANTS: "1f2026", TRIM: "c82834", KNIT: "b8222e"},
    "NeonStatic":  {COAT: "262336", PANTS: "201e2b", TRIM: "34d8dc", KNIT: "de4ca2"},
    "CrimsonTide": {COAT: "8c4c28", PANTS: "2c3c56", TRIM: "e2a43c", KNIT: "a4322b"},
    # 3 R&B Groups
    "VelvetHarmony": {COAT: "761d34", PANTS: "241a24", TRIM: GOLD,     KNIT: "eadfc8"},
    "MidnightSilk":  {COAT: "185c54", PANTS: "1b252e", TRIM: GOLD,     KNIT: "f0ede6"},
    "SolarGroove":   {COAT: "d4882a", PANTS: "3a261c", TRIM: "fff0c4", KNIT: "4c1f3a"},
    # 2 Boy Bands
    "Starlight4":  {COAT: "4294d8", PANTS: "e8ecf2", TRIM: "fffdf8", KNIT: "7cc8f4"},
    "ApexCrew":    {COAT: "20222a", PANTS: "1e2028", TRIM: GOLD,     KNIT: "ef5c52"},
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


def add_strapped_instrument(mb, kind, body_col):
    """Builds a guitar, bass, keytar, or sax strapped cleanly in front of Chest."""
    if kind == "sax":
        # Neck strap + curved golden alto saxophone across torso front
        mb.strand([(-0.085, 0.08, 0.45, 0.010), (0.02, 0.18, 0.25, 0.010), (0.085, 0.08, 0.45, 0.010)], INK, 6)
        mb.strand([(0.02, 0.22, 0.34, 0.016), (-0.01, 0.24, 0.22, 0.022), (-0.03, 0.23, 0.04, 0.026),
                   (0.02, 0.23, -0.02, 0.030), (0.08, 0.24, 0.04, 0.042), (0.11, 0.26, 0.14, 0.064)], GOLD, 10)
        mb.strand([(0.02, 0.22, 0.34, 0.014), (0.0, 0.24, 0.43, 0.011)], INK, 6)
        return

    # Shoulder strap over character's left shoulder (+X) to right hip (-X)
    mb.strand([(0.125, -0.15, 0.34, 0.016), (0.115, 0.02, 0.465, 0.018),
               (0.085, 0.17, 0.36, 0.016), (-0.11, 0.19, 0.10, 0.016)], INK, 6)

    # Diagonal orientation in Chest X-Z plane (front face around y = +0.205)
    # Body center at (-0.08, 0.205, 0.14), neck pointing toward (+0.34, 0.205, 0.42)
    ang = radians(-54.0)  # +Z rotated by -54° around Y moves toward +X,+Z! Wait: in box: ax = -z*sin(-54)=+z*0.81, az=+z*0.59!
    cx, cy, cz = -0.09, 0.215, 0.12
    ux, uz = -sin(ang), cos(ang)  # unit vector along neck (+X, +Z)

    if kind == "keytar":
        mb.box(cx + ux * 0.10, cy, cz + uz * 0.10, 0.19, 0.055, 0.60, body_col, tilt_y=ang)
        mb.box(cx + ux * 0.08, cy + 0.032, cz + uz * 0.08, 0.10, 0.018, 0.46, IVORY, tilt_y=ang)
        mb.box(cx + ux * 0.46, cy, cz + uz * 0.46, 0.075, 0.045, 0.28, INK, tilt_y=ang)
        return

    if kind == "flyingv":
        mb.box(cx - 0.08, cy, cz - 0.03, 0.11, 0.045, 0.42, body_col, tilt_y=ang + radians(-20))
        mb.box(cx + 0.07, cy, cz - 0.06, 0.11, 0.045, 0.42, body_col, tilt_y=ang + radians(20))
        mb.box(cx + ux * 0.08, cy + 0.026, cz + uz * 0.08, 0.13, 0.015, 0.16, IVORY, tilt_y=ang)
    elif kind == "acoustic":
        mb.oval(cx - ux * 0.06, cy, cz - uz * 0.06, 0.18, 0.066, 0.19, WOOD_WARM, tilt_y=ang, n=14, m=5)
        mb.oval(cx + ux * 0.11, cy, cz + uz * 0.11, 0.14, 0.066, 0.15, WOOD_WARM, tilt_y=ang, n=14, m=5)
        mb.oval(cx + ux * 0.06, cy + 0.064, cz + uz * 0.06, 0.052, 0.010, 0.052, WOOD_DARK, tilt_y=ang, n=10, m=4)
    else:
        # Classic double-cut electric / bass body silhouette (upper & lower bouts + cutaway waist)
        mb.oval(cx - ux * 0.04, cy, cz - uz * 0.04, 0.175, 0.045, 0.165, body_col, tilt_y=ang, n=14, m=5)
        mb.oval(cx + ux * 0.09, cy, cz + uz * 0.09, 0.145, 0.045, 0.135, body_col, tilt_y=ang, n=14, m=5)
        mb.box(cx - 0.04, cy, cz + 0.12, 0.055, 0.042, 0.16, body_col, tilt_y=ang + radians(18))
        mb.oval(cx + ux * 0.05, cy + 0.046, cz + uz * 0.05, 0.105, 0.012, 0.135, IVORY, tilt_y=ang, n=12, m=4)

    nlen = 0.56 if kind == "bass" else 0.44
    n_start = 0.17
    mid = n_start + nlen * 0.5
    mb.box(cx + ux * mid, cy, cz + uz * mid, 0.044, 0.028, nlen, WOOD_WARM, tilt_y=ang)
    head_d = n_start + nlen + 0.05
    mb.box(cx + ux * head_d, cy, cz + uz * head_d, 0.065, 0.026, 0.11, body_col if kind != "acoustic" else WOOD_DARK, tilt_y=ang)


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

    for s in (-1, 1):
        x = s * 0.102
        mb.oval(x, 0.206, 0.202, 0.046, 0.024, 0.066, INK, tilt_y=s * 0.04, n=14, m=8)
        mb.oval(x, 0.226, 0.195, 0.033, 0.008, 0.048, IRIS, tilt_y=s * 0.04, n=12)
        mb.oval(x, 0.234, 0.203, 0.021, 0.005, 0.036, INK)
        mb.oval(x - 0.012, 0.241, 0.226, 0.012, 0.003, 0.013, EYE_WHITE)
        mb.oval(x + 0.015, 0.236, 0.177, 0.006, 0.003, 0.006, EYE_GLINT, n=6, m=4)
        mb.strand([(s * 0.048, 0.216, 0.278, 0.008), (s * 0.090, 0.211, 0.294, 0.014), (s * 0.138, 0.188, 0.289, 0.011)], mb.shade(HAIR, 0.74), 6)

    mb.oval(0.0, 0.219, 0.146, 0.031, 0.030, 0.023, SKIN)
    mouth = cfg.get("mouth", "smile")
    if mouth == "sing":
        # Open expressive singing mouth!
        mb.oval(0.0, 0.214, 0.088, 0.038, 0.016, 0.030, INK, n=12, m=5)
        mb.oval(0.0, 0.220, 0.105, 0.024, 0.006, 0.008, TEETH, n=10, m=4)
    elif mouth == "smile":
        mb.strand([(-0.044, 0.206, 0.098, 0.004), (-0.018, 0.213, 0.084, 0.006),
                   (0.018, 0.213, 0.084, 0.006), (0.044, 0.206, 0.098, 0.004)], LIP, 6)
        mb.oval(0.0, 0.214, 0.092, 0.029, 0.004, 0.009, TEETH)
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

    if cfg.get("headset"):
        # Pop/Boy-band sleek over-ear wireless headset + curved boom mic to cheek/mouth!
        mb.oval(-0.268, 0.0, 0.175, 0.028, 0.045, 0.052, INK, n=10, m=5)
        mb.strand([(-0.268, 0.04, 0.175, 0.008), (-0.235, 0.16, 0.135, 0.007), (-0.095, 0.235, 0.098, 0.006)], INK, 6)
        mb.oval(-0.085, 0.242, 0.098, 0.016, 0.014, 0.016, SILVER, n=8, m=4)

    g = cfg.get("glasses")
    if g:
        lens_c = {"shades": SHADE_LENS, "tint_pink": TINT_PINK, "tint_amber": TINT_AMBER, "aviator": SHADE_LENS}.get(g, SHADE_LENS)
        fc = GOLD if g in ("tint_pink", "tint_amber", "aviator") else INK
        for s in (-1, 1):
            path = [(s * 0.106 + 0.080 * cos(j * tau / 18), 0.264 - 0.05 * abs(s * 0.106 + 0.080 * cos(j * tau / 18)),
                     0.202 + 0.064 * sin(j * tau / 18), 0.008) for j in range(19)]
            mb.strand(path, fc, 6)
            mb.rod((s * 0.186, 0.252, 0.214), (s * 0.255, 0.02, 0.205), 0.007, fc, 6)
            mb.oval(s * 0.106, 0.250, 0.202, 0.072, 0.015, 0.058, lens_c, n=14, m=5)
        mb.rod((-0.028, 0.265, 0.218), (0.028, 0.265, 0.218), 0.007, fc, 6)


def add_headgear(mb, cfg):
    hat = cfg.get("hat", "quiff")
    mb.oval(0.0, -0.070, 0.275, 0.272, 0.194, 0.248, HAIR, n=16, m=9)
    for s in (-1, 1):
        mb.oval(s * 0.240, 0.064, 0.290, 0.038, 0.062, 0.105, HAIR, tilt_y=0.14 * s)

    if hat == "mohawk":
        mb.lathe([(0.325, 0.268, 0.230, 0.0), (0.415, 0.255, 0.218, 0.0)], mb.shade(HAIR, 0.78), 18)
        for i in range(6):
            a = -0.55 + i * 0.32
            mb.cone(0.0, 0.22 * sin(-a) + 0.02, 0.44 + 0.08 * cos(a), 0.068, 0.014, 0.22, KNIT if i % 2 == 0 else TRIM, tilt_x=radians(a * 55), n=7)
    elif hat == "long_rock":
        mb.lathe([(0.320, 0.280, 0.238, 0.0), (0.425, 0.272, 0.230, 0.0), (0.515, 0.205, 0.175, 0.0)], HAIR, 20)
        for s in (-1, 1):
            for k in range(3):
                mb.strand([(s * (0.21 - k * 0.06), -0.04 - k * 0.06, 0.34, 0.055),
                           (s * (0.25 - k * 0.06), -0.10 - k * 0.05, 0.12, 0.052),
                           (s * (0.24 - k * 0.05), -0.14 - k * 0.04, -0.10, 0.038)], mb.shade(HAIR, 0.88 + 0.06 * (k % 2)), 7)
    elif hat == "headband_spiky":
        mb.lathe([(0.320, 0.278, 0.236, 0.0), (0.415, 0.266, 0.226, 0.0)], HAIR, 20)
        mb.band(0.325, 0.282, 0.242, 0.055, TRIM, n=22)
        for ix, iy in [(-0.12, 0.10), (0.0, 0.14), (0.12, 0.10), (-0.08, -0.02), (0.08, -0.02), (0.0, -0.12)]:
            mb.cone(ix, iy, 0.44, 0.085, 0.015, 0.19, HAIR, tilt_y=ix * 1.4, tilt_x=-iy * 1.4, n=7)
    elif hat == "curtain":
        # Boy-band / Pop idol K-pop center-part curtain bangs!
        mb.lathe([(0.335, 0.280, 0.242, 0.0), (0.435, 0.272, 0.234, 0.0), (0.520, 0.205, 0.175, 0.0)], HAIR, 20)
        for s in (-1, 1):
            mb.oval(s * 0.115, 0.195, 0.365, 0.115, 0.065, 0.095, HAIR, tilt_y=s * 0.35, tilt_x=0.25, n=12, m=6)
    elif hat == "afro":
        mb.oval(0.0, -0.02, 0.38, 0.38, 0.34, 0.30, HAIR, n=18, m=10)
    elif hat == "flattop":
        mb.lathe([(0.315, 0.276, 0.236, 0.0), (0.425, 0.274, 0.236, 0.0), (0.565, 0.268, 0.232, 0.0)], HAIR, 20)
    elif hat == "locs":
        mb.lathe([(0.320, 0.278, 0.236, 0.0), (0.420, 0.268, 0.228, 0.0), (0.508, 0.200, 0.170, 0.0)], HAIR, 20)
        for j in range(10):
            a = -0.35 + j * (pi + 0.70) / 9
            mb.strand([(0.20 * cos(a), -0.02 - 0.15 * sin(a), 0.45, 0.036),
                       (0.26 * cos(a), -0.06 - 0.20 * sin(a), 0.20, 0.034),
                       (0.25 * cos(a), -0.08 - 0.20 * sin(a), -0.02, 0.028)], mb.shade(HAIR, 0.85 + 0.08 * (j % 2)), 7)
    elif hat == "fedora":
        mb.lathe([(0.345, 0.302, 0.264, 0.0), (0.455, 0.278, 0.246, 0.0), (0.555, 0.210, 0.185, 0.0)], COAT, 22)
        mb.band(0.358, 0.306, 0.268, 0.042, TRIM, n=22)
        mb.oval(0.0, 0.0, 0.355, 0.415, 0.375, 0.022, COAT, n=24)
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
    elif hat == "quiff":
        mb.lathe([(0.325, 0.274, 0.234, 0.0), (0.415, 0.264, 0.224, 0.0), (0.505, 0.195, 0.165, 0.0)], HAIR, 20)
        mb.oval(0.03, 0.10, 0.495, 0.145, 0.135, 0.095, HAIR, tilt_y=0.22)
    else:  # slick / pompadour
        mb.lathe([(0.320, 0.276, 0.236, 0.0), (0.415, 0.264, 0.226, 0.0), (0.505, 0.195, 0.165, 0.0)], HAIR, 20)
        for i in range(7):
            x = (i - 3) * 0.058
            mb.strand([(x, 0.205, 0.365, 0.032), (x * 0.9, 0.02, 0.495, 0.045), (x * 0.85, -0.175, 0.445, 0.034)], mb.shade(HAIR, 0.92 + 0.04 * (i % 2)), 7)


def build_member(coll, cfg):
    parts = {}
    mb = MeshBuilder()
    tag = cfg["id"]
    outfit = cfg["outfit"]
    heavy = cfg.get("heavy", False)
    w_w = 0.208 if heavy else 0.192
    w_c = 0.232 if heavy else 0.216

    # 1. Chest + Strapped Instrument (if guitarist/bassist/keytarist/saxophonist)
    if outfit == "moto":
        mb.lathe([(-0.040, w_w, 0.146), (0.065, w_w + 0.004, 0.149), (0.255, w_w + 0.004, 0.148),
                  (0.390, w_c, 0.144), (0.458, 0.196, 0.125), (0.498, 0.104, 0.095)], TRIM, 20)
        mb.lathe([(0.462, 0.088, 0.082), (0.567, 0.075, 0.073)], SKIN, 16)
        mb.box(-0.06, 0.0, 0.18, 0.26, 0.31, 0.50, COAT)
        mb.box(0.08, 0.0, 0.18, 0.22, 0.31, 0.50, COAT)
        mb.box(0.0, -0.135, 0.18, 0.36, 0.06, 0.50, COAT)
        for s in (-1, 1):
            mb.oval(s * 0.12, 0.158, 0.37, 0.042, 0.014, 0.085, COAT, tilt_y=s * 0.28, n=8, m=4)
        mb.rod((0.06, 0.160, 0.40), (0.06, 0.160, -0.02), 0.010, SILVER, 6)
        mb.band(-0.03, 0.200, 0.154, 0.045, INK, n=18)
        mb.box(0.0, 0.160, -0.01, 0.08, 0.02, 0.055, SILVER)
        arm_c, bare_arms = COAT, False
    elif outfit == "rock_vest":
        mb.lathe([(-0.040, w_w, 0.146), (0.065, w_w + 0.004, 0.149), (0.255, w_w + 0.004, 0.148),
                  (0.390, w_c, 0.144), (0.458, 0.196, 0.125), (0.498, 0.104, 0.095)], INK, 20)
        mb.lathe([(0.462, 0.088, 0.082), (0.567, 0.075, 0.073)], SKIN, 16)
        for s in (-1, 1):
            mb.box(s * 0.13, 0.0, 0.20, 0.14, 0.31, 0.48, COAT)
            mb.oval(s * 0.12, 0.155, 0.36, 0.016, 0.010, 0.016, SILVER, n=6, m=3)
            mb.oval(s * 0.12, 0.155, 0.28, 0.016, 0.010, 0.016, SILVER, n=6, m=3)
        mb.box(0.0, -0.14, 0.20, 0.36, 0.06, 0.48, COAT)
        arm_c, bare_arms = SKIN, True
    elif outfit == "flannel":
        mb.lathe([(-0.040, w_w, 0.146), (0.065, w_w + 0.004, 0.149), (0.255, w_w + 0.004, 0.148),
                  (0.390, w_c, 0.144), (0.458, 0.196, 0.125), (0.498, 0.104, 0.095)], IVORY, 20)
        mb.lathe([(0.462, 0.088, 0.082), (0.567, 0.075, 0.073)], SKIN, 16)
        for s in (-1, 1):
            mb.box(s * 0.13, 0.0, 0.19, 0.14, 0.31, 0.50, KNIT)
        mb.box(0.0, -0.135, 0.19, 0.36, 0.06, 0.50, KNIT)
        for z_pl in (0.06, 0.20, 0.34):
            mb.box(0.0, -0.155, z_pl, 0.37, 0.025, 0.04, COAT)
        arm_c, bare_arms = KNIT, False
    elif outfit == "velvet_suit":
        mb.lathe([(-0.040, w_w, 0.146), (0.065, w_w + 0.004, 0.149), (0.255, w_w + 0.004, 0.148),
                  (0.390, w_c, 0.144), (0.458, 0.196, 0.125), (0.498, 0.104, 0.095)], KNIT, 20)
        mb.lathe([(0.462, 0.088, 0.082), (0.567, 0.075, 0.073)], SKIN, 16)
        mb.box(0.0, 0.0, 0.15, 0.42, 0.31, 0.56, COAT)
        for s in (-1, 1):
            mb.strand([(s * 0.085, 0.145, 0.44, 0.026), (s * 0.025, 0.165, 0.24, 0.020)], mb.shade(COAT, 0.65), 6)
        mb.box(0.0, 0.155, 0.41, 0.09, 0.022, 0.045, TRIM)  # Satin bow/tie accent!
        arm_c, bare_arms = COAT, False
    elif outfit == "silk_open":
        mb.lathe([(-0.040, w_w, 0.146), (0.065, w_w + 0.004, 0.149), (0.255, w_w + 0.004, 0.148),
                  (0.390, w_c, 0.144), (0.458, 0.196, 0.125), (0.498, 0.104, 0.095)], KNIT, 20)
        mb.lathe([(0.462, 0.088, 0.082), (0.567, 0.075, 0.073)], SKIN, 16)
        for s in (-1, 1):
            mb.box(s * 0.135, 0.0, 0.17, 0.135, 0.31, 0.52, COAT)
        mb.box(0.0, -0.135, 0.17, 0.36, 0.06, 0.52, COAT)
        mb.strand([(-0.09, 0.09, 0.46, 0.014), (0.0, 0.168, 0.31, 0.016), (0.09, 0.09, 0.46, 0.014)], GOLD, 8)
        arm_c, bare_arms = COAT, False
    elif outfit == "varsity":
        mb.lathe([(-0.040, w_w + 0.008, 0.152), (0.080, w_w + 0.012, 0.156), (0.260, w_w + 0.010, 0.156),
                  (0.390, w_c + 0.008, 0.152), (0.460, 0.200, 0.132), (0.502, 0.108, 0.098)], COAT, 20)
        mb.lathe([(0.462, 0.088, 0.082), (0.567, 0.075, 0.073)], SKIN, 16)
        mb.band(-0.04, w_w + 0.012, 0.156, 0.055, TRIM, n=20)
        mb.box(0.0, 0.158, 0.24, 0.036, 0.02, 0.38, TRIM)
        mb.box(0.09, 0.158, 0.31, 0.08, 0.02, 0.09, KNIT)
        arm_c, bare_arms = TRIM, False
    else:  # pop_crop / bomber
        mb.lathe([(-0.040, w_w, 0.146), (0.065, w_w + 0.004, 0.149), (0.255, w_w + 0.004, 0.148),
                  (0.390, w_c, 0.144), (0.458, 0.196, 0.125), (0.498, 0.104, 0.095)], TRIM, 20)
        mb.lathe([(0.462, 0.088, 0.082), (0.567, 0.075, 0.073)], SKIN, 16)
        mb.lathe([(-0.010, w_w + 0.012, 0.156), (0.260, w_w + 0.014, 0.160), (0.450, w_c + 0.010, 0.154)], COAT, 20)
        mb.band(-0.010, w_w + 0.015, 0.158, 0.042, KNIT, n=20)
        mb.strand([(-0.09, 0.11, 0.45, 0.012), (0.0, 0.180, 0.34, 0.012), (0.09, 0.11, 0.45, 0.012)], SILVER, 7)
        arm_c, bare_arms = COAT, False

    if cfg.get("strapped"):
        add_strapped_instrument(mb, cfg["strapped"], cfg.get("inst_col", CRIMSON))

    parts["Chest"] = mb.build_mesh(f"{tag}_Chest", coll)

    # 2. Head
    build_face(mb, cfg)
    add_headgear(mb, cfg)
    parts["Head"] = mb.build_mesh(f"{tag}_Head", coll)

    # 3. Arms & Hands + Held Props!
    prop = cfg.get("prop")
    for s in (-1, 1):
        side = "Arm_L" if s > 0 else "Arm_R"
        mb.lathe([(0.038, 0.042, 0.046), (0.022, 0.066, 0.072), (-0.035, 0.086, 0.092),
                  (-0.185, 0.076, 0.082), (-0.280, 0.072, 0.076)], arm_c, 16)
        if bare_arms and s > 0:
            mb.band(-0.165, 0.080, 0.085, 0.035, TRIM, n=14)
        parts[side] = mb.build_mesh(f"{tag}_{side}", coll)

        side_h = "Hand_L" if s > 0 else "Hand_R"
        mb.lathe([(0.015, 0.066, 0.070), (-0.105, 0.068, 0.072), (-0.205, 0.056, 0.060)],
                 SKIN if bare_arms else arm_c, 14)
        gloved = cfg.get("gloves", False)
        mb.band(-0.228, 0.058, 0.062, 0.028, INK if gloved else GOLD, n=14)
        hc = INK if gloved else SKIN
        mb.oval(0.0, 0.0, -0.281, 0.050, 0.059, 0.080, hc, n=10, m=6)
        mb.oval(-s * 0.032, 0.043, -0.267, 0.026, 0.032, 0.046, SKIN, n=8, m=5)

        if prop == "drumsticks":
            stick_col = NEON_CYAN if cfg.get("neon_sticks") else WOOD_WARM
            mb.rod((0.0, 0.05, -0.27), (0.0, 0.42, -0.21), 0.012, stick_col, 7)
            mb.oval(0.0, 0.43, -0.208, 0.018, 0.022, 0.018, IVORY, n=8, m=4)
        elif s < 0 and prop in ("mic_hand", "mic_gold", "mic_vintage"):
            handle_c = GOLD if prop == "mic_gold" else CHROME if prop == "mic_vintage" else INK
            mb.rod((0.0, 0.01, -0.29), (0.0, 0.24, -0.17), 0.020, handle_c, 8)
            if prop == "mic_vintage":
                mb.oval(0.0, 0.27, -0.155, 0.046, 0.056, 0.040, CHROME, n=10, m=6)
            else:
                mb.oval(0.0, 0.26, -0.16, 0.042, 0.046, 0.042, STEEL_GREY if prop == "mic_hand" else GOLD, n=10, m=5)
        elif s < 0 and prop == "tambourine":
            mb.oval(0.0, 0.14, -0.26, 0.13, 0.025, 0.13, WOOD_WARM, n=14, m=5)
            for j in range(6):
                ang_j = j * tau / 6
                mb.oval(0.11 * cos(ang_j), 0.14, -0.26 + 0.11 * sin(ang_j), 0.022, 0.032, 0.022, CHROME, n=6, m=4)

        parts[side_h] = mb.build_mesh(f"{tag}_{side_h}", coll)

    # 4. Legs & Shoes
    leg_c = DENIM if cfg.get("denim") else PANTS
    shoe_c = COAT if cfg.get("sneakers") else INK
    for s in (-1, 1):
        side = "Thigh_L" if s > 0 else "Thigh_R"
        mb.lathe([(0.072, 0.108, 0.126), (-0.055, 0.108, 0.122), (-0.220, 0.100, 0.110), (-0.376, 0.094, 0.098)], leg_c, 16)
        parts[side] = mb.build_mesh(f"{tag}_{side}", coll)

        side_c = "Calf_L" if s > 0 else "Calf_R"
        mb.lathe([(0.036, 0.094, 0.098), (-0.140, 0.088, 0.090), (-0.335, 0.082, 0.084)], leg_c, 16)
        mb.oval(0.0, 0.060, -0.368, 0.090, 0.156, 0.058, shoe_c, n=14, m=8)
        mb.oval(0.0, 0.062, -0.405, 0.094, 0.160, 0.022, IVORY if cfg.get("sneakers") else INK, n=14, m=5)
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


# Expressive stage poses!
def pose_mic_sing(hips, p):
    # Forearm raised forward-inward (-ry brings fist toward centerline); mic +Y points straight UP toward mouth!
    p["Arm_R"].rotation_euler = (radians(38), radians(16), 0.0)
    p["Hand_R"].rotation_euler = (radians(34), radians(-22), 0.0)
    p["Arm_L"].rotation_euler = (radians(22), radians(-26), 0.0)

def pose_guitar(hips, p):
    p["Arm_L"].rotation_euler = (radians(40), radians(-22), radians(10))
    p["Hand_L"].rotation_euler = (radians(42), 0.0, 0.0)
    p["Arm_R"].rotation_euler = (radians(34), radians(22), 0.0)
    p["Hand_R"].rotation_euler = (radians(36), 0.0, radians(-14))

def pose_drums(hips, p):
    p["Arm_R"].rotation_euler = (radians(44), radians(12), 0.0)
    p["Hand_R"].rotation_euler = (radians(36), 0.0, 0.0)
    p["Arm_L"].rotation_euler = (radians(52), radians(-12), 0.0)
    p["Hand_L"].rotation_euler = (radians(28), 0.0, 0.0)

def pose_rnb_croon(hips, p):
    p["Arm_R"].rotation_euler = (radians(38), radians(14), 0.0)
    p["Hand_R"].rotation_euler = (radians(34), radians(-20), 0.0)
    p["Arm_L"].rotation_euler = (radians(20), radians(-10), 0.0)
    p["Hand_L"].rotation_euler = (radians(32), 0.0, 0.0)

def pose_boyband_a(hips, p):
    p["Arm_R"].rotation_euler = (radians(58), radians(22), 0.0)
    p["Hand_R"].rotation_euler = (radians(25), 0.0, 0.0)
    p["Arm_L"].rotation_euler = (radians(-15), radians(-18), 0.0)

def pose_boyband_b(hips, p):
    p["Arm_L"].rotation_euler = (radians(58), radians(-22), 0.0)
    p["Hand_L"].rotation_euler = (radians(25), 0.0, 0.0)
    p["Arm_R"].rotation_euler = (radians(28), radians(10), 0.0)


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

    coll_names = ("RockBands", "RnBGroups", "BoyBands")
    colls = {k: bpy.data.collections.new(k) for k in coll_names}
    for c in colls.values():
        scene.collection.children.link(c)

    roster = [
        # ---------------- 3 ROCK BANDS (Y = +3.5, 4 members each) ----------------
        # Band 1: The Iron Volts (Heavy Rock)
        {"id": "IronVolts_Frontman",  "cat": "RockBands", "grp": "IronVolts",   "pos": (-7.8, 3.5), "rot": -0.06, "build": 1.02, "height": 1.03, "skin": "edb18c", "hair": "221c26", "iris": "5684b5", "outfit": "moto",      "hat": "slick",          "glasses": "shades",    "mouth": "sing",  "prop": "mic_hand",   "pose": pose_mic_sing},
        {"id": "IronVolts_Guitar",    "cat": "RockBands", "grp": "IronVolts",   "pos": (-6.9, 3.5), "rot": -0.02, "build": 1.00, "height": 1.01, "skin": "d88e61", "hair": "3d231c", "iris": "779997", "outfit": "rock_vest", "hat": "headband_spiky", "gloves": True,          "mouth": "sing",  "strapped": "flyingv", "inst_col": CRIMSON, "pose": pose_guitar},
        {"id": "IronVolts_Bass",      "cat": "RockBands", "grp": "IronVolts",   "pos": (-6.0, 3.5), "rot":  0.02, "build": 1.06, "height": 1.04, "skin": "f2b98f", "hair": "282026", "iris": "ae8050", "outfit": "moto",      "hat": "long_rock",      "glasses": "aviator",   "goatee": True,   "strapped": "bass",    "inst_col": INK,     "pose": pose_guitar},
        {"id": "IronVolts_Drums",     "cat": "RockBands", "grp": "IronVolts",   "pos": (-5.1, 3.5), "rot":  0.06, "build": 1.12, "height": 1.02, "skin": "935940", "hair": "c82834", "iris": "75564b", "outfit": "rock_vest", "hat": "mohawk",         "beard": True,           "mouth": "smile", "prop": "drumsticks", "pose": pose_drums},

        # Band 2: Neon Static (Synth-Punk Rock)
        {"id": "NeonStatic_Frontman", "cat": "RockBands", "grp": "NeonStatic",  "pos": (-2.2, 3.5), "rot": -0.06, "build": 0.96, "height": 1.00, "skin": "ffc99c", "hair": "de4ca2", "iris": "34d8dc", "outfit": "moto",      "hat": "mohawk",         "glasses": "tint_pink", "mouth": "sing",  "prop": "mic_hand",   "pose": pose_mic_sing},
        {"id": "NeonStatic_Keytar",   "cat": "RockBands", "grp": "NeonStatic",  "pos": (-1.3, 3.5), "rot": -0.02, "build": 0.98, "height": 1.01, "skin": "e7a777", "hair": "34d8dc", "iris": "5684b5", "outfit": "pop_crop",  "hat": "quiff",          "glasses": "shades",    "gloves": True,   "strapped": "keytar",  "inst_col": NEON_PINK, "pose": pose_guitar},
        {"id": "NeonStatic_Guitar",   "cat": "RockBands", "grp": "NeonStatic",  "pos": (-0.4, 3.5), "rot":  0.02, "build": 1.00, "height": 0.99, "skin": "f2b98f", "hair": "241f28", "iris": "9076bc", "outfit": "rock_vest", "hat": "curtain",        "mouth": "smile",         "denim": True,    "strapped": "strat",   "inst_col": NEON_CYAN, "pose": pose_guitar},
        {"id": "NeonStatic_Drums",    "cat": "RockBands", "grp": "NeonStatic",  "pos": ( 0.5, 3.5), "rot":  0.06, "build": 1.04, "height": 1.00, "skin": "bf7651", "hair": "241f28", "iris": "779997", "outfit": "pop_crop",  "hat": "beanie",         "goatee": True,          "prop": "drumsticks", "neon_sticks": True, "pose": pose_drums},

        # Band 3: Crimson Tide (Southern / Indie Rock)
        {"id": "CrimsonTide_Frontman","cat": "RockBands", "grp": "CrimsonTide", "pos": ( 3.4, 3.5), "rot": -0.06, "build": 1.04, "height": 1.03, "skin": "edb18c", "hair": "6e3c24", "iris": "5388bf", "outfit": "flannel",   "hat": "fedora",         "beard": True,           "denim": True,    "mouth": "sing",  "prop": "mic_vintage", "pose": pose_mic_sing},
        {"id": "CrimsonTide_Guitar",  "cat": "RockBands", "grp": "CrimsonTide", "pos": ( 4.3, 3.5), "rot": -0.02, "build": 1.02, "height": 1.01, "skin": "d88e61", "hair": "8a4220", "iris": "5f805c", "outfit": "flannel",   "hat": "long_rock",      "stache": True,          "denim": True,    "strapped": "acoustic","inst_col": WOOD_WARM, "pose": pose_guitar},
        {"id": "CrimsonTide_Bass",    "cat": "RockBands", "grp": "CrimsonTide", "pos": ( 5.2, 3.5), "rot":  0.02, "build": 0.98, "height": 1.00, "skin": "f2b98f", "hair": "c49654", "iris": "ae8050", "outfit": "varsity",   "hat": "quiff",          "glasses": "tint_amber","denim": True,    "strapped": "bass",    "inst_col": IVORY,     "pose": pose_guitar},
        {"id": "CrimsonTide_Drums",   "cat": "RockBands", "grp": "CrimsonTide", "pos": ( 6.1, 3.5), "rot":  0.06, "build": 1.10, "height": 1.02, "skin": "ad6849", "hair": "302428", "iris": "75564b", "outfit": "rock_vest", "hat": "back_cap",       "beard": True,           "denim": True,    "prop": "drumsticks", "pose": pose_drums},

        # ---------------- 3 R&B GROUPS (Y = 0.0, 3 members each) ----------------
        # Group 1: Velvet Harmony (Burgundy Classic Soul Trio)
        {"id": "Velvet_Lead",         "cat": "RnBGroups", "grp": "VelvetHarmony","pos": (-6.5, 0.0), "rot": -0.04, "build": 1.02, "height": 1.03, "skin": "935940", "hair": "201b22", "iris": "75564b", "outfit": "velvet_suit", "hat": "slick",   "goatee": True,          "mouth": "sing",  "prop": "mic_vintage", "pose": pose_rnb_croon},
        {"id": "Velvet_Tenor",        "cat": "RnBGroups", "grp": "VelvetHarmony","pos": (-5.6, 0.0), "rot":  0.00, "build": 1.00, "height": 1.01, "skin": "73432f", "hair": "1e1920", "iris": "75564b", "outfit": "velvet_suit", "hat": "flattop", "glasses": "tint_amber",  "mouth": "smile", "prop": "tambourine",  "pose": pose_rnb_croon},
        {"id": "Velvet_Baritone",     "cat": "RnBGroups", "grp": "VelvetHarmony","pos": (-4.7, 0.0), "rot":  0.04, "build": 1.08, "height": 1.04, "skin": "bf7651", "hair": "241f28", "iris": "967462", "outfit": "velvet_suit", "hat": "locs",    "beard": True,           "mouth": "sing",  "prop": "mic_gold",    "pose": pose_rnb_croon},

        # Group 2: Midnight Silk (Emerald 90s R&B Trio)
        {"id": "Midnight_Lead",       "cat": "RnBGroups", "grp": "MidnightSilk", "pos": (-0.9, 0.0), "rot": -0.04, "build": 1.00, "height": 1.02, "skin": "ad6849", "hair": "241f28", "iris": "5f805c", "outfit": "silk_open",   "hat": "quiff",   "glasses": "shades",      "goatee": True, "prop": "mic_gold", "pose": pose_rnb_croon},
        {"id": "Midnight_Harmony1",   "cat": "RnBGroups", "grp": "MidnightSilk", "pos": ( 0.0, 0.0), "rot":  0.00, "build": 0.98, "height": 1.00, "skin": "73432f", "hair": "201b22", "iris": "75564b", "outfit": "silk_open",   "hat": "flattop", "glasses": "tint_pink",   "mouth": "sing", "prop": "mic_gold", "pose": pose_rnb_croon},
        {"id": "Midnight_Harmony2",   "cat": "RnBGroups", "grp": "MidnightSilk", "pos": ( 0.9, 0.0), "rot":  0.04, "build": 1.02, "height": 1.01, "skin": "d88e61", "hair": "282026", "iris": "ae8050", "outfit": "velvet_suit", "hat": "fedora",  "glasses": "shades",      "mouth": "smile","prop": "mic_gold", "pose": pose_rnb_croon},

        # Group 3: Solar Groove (Amber Neo-Soul & Funk Trio)
        {"id": "Solar_Lead",          "cat": "RnBGroups", "grp": "SolarGroove",  "pos": ( 4.7, 0.0), "rot": -0.04, "build": 1.00, "height": 1.02, "skin": "935940", "hair": "241f28", "iris": "ae8050", "outfit": "silk_open",   "hat": "afro",    "glasses": "tint_amber",  "mouth": "sing",  "prop": "mic_vintage", "pose": pose_rnb_croon},
        {"id": "Solar_Sax",           "cat": "RnBGroups", "grp": "SolarGroove",  "pos": ( 5.6, 0.0), "rot":  0.00, "build": 1.05, "height": 1.03, "skin": "bf7651", "hair": "1e1a22", "iris": "75564b", "outfit": "velvet_suit", "hat": "bucket",  "glasses": "shades",      "stache": True,  "strapped": "sax", "pose": pose_guitar},
        {"id": "Solar_Vocal",         "cat": "RnBGroups", "grp": "SolarGroove",  "pos": ( 6.5, 0.0), "rot":  0.04, "build": 0.98, "height": 1.00, "skin": "d88e61", "hair": "3d231c", "iris": "5f805c", "outfit": "silk_open",   "hat": "locs",    "mouth": "smile",               "prop": "tambourine", "pose": pose_rnb_croon},

        # ---------------- 2 BOY BANDS (Y = -3.5, 4 members each + Headset Boom Mics!) ----------------
        # Group 1: Starlight 4 (Sky Blue & Crisp White Pop Idols)
        {"id": "Starlight_Center",    "cat": "BoyBands",  "grp": "Starlight4",   "pos": (-5.5, -3.5), "rot": -0.04, "build": 0.96, "height": 1.00, "skin": "f6c6a2", "hair": "e8cf86", "iris": "5684b5", "outfit": "varsity",  "hat": "curtain",        "headset": True, "sneakers": True, "mouth": "smile", "pose": pose_boyband_a},
        {"id": "Starlight_Rapper",    "cat": "BoyBands",  "grp": "Starlight4",   "pos": (-4.6, -3.5), "rot": -0.02, "build": 0.98, "height": 1.01, "skin": "e7a777", "hair": "241f28", "iris": "5f805c", "outfit": "pop_crop", "hat": "back_cap",       "headset": True, "sneakers": True, "gloves": True, "pose": pose_boyband_b},
        {"id": "Starlight_Visual",    "cat": "BoyBands",  "grp": "Starlight4",   "pos": (-3.7, -3.5), "rot":  0.02, "build": 0.95, "height": 0.99, "skin": "ffc99c", "hair": "66a4dc", "iris": "5388bf", "outfit": "varsity",  "hat": "quiff",          "headset": True, "sneakers": True, "mouth": "sing",  "pose": pose_boyband_a},
        {"id": "Starlight_Maknae",    "cat": "BoyBands",  "grp": "Starlight4",   "pos": (-2.8, -3.5), "rot":  0.04, "build": 0.94, "height": 0.97, "skin": "edb18c", "hair": "462e27", "iris": "779997", "outfit": "pop_crop", "hat": "beanie",         "headset": True, "sneakers": True, "mouth": "smile", "pose": pose_boyband_b},

        # Group 2: Apex Crew (Charcoal, Gold & Coral Street-Pop Idols)
        {"id": "Apex_Leader",         "cat": "BoyBands",  "grp": "ApexCrew",     "pos": ( 1.5, -3.5), "rot": -0.04, "build": 0.98, "height": 1.01, "skin": "e7a777", "hair": "ef5c52", "iris": "ae8050", "outfit": "pop_crop", "hat": "curtain",        "headset": True, "sneakers": True, "gloves": True, "mouth": "sing", "pose": pose_boyband_a},
        {"id": "Apex_Dancer",         "cat": "BoyBands",  "grp": "ApexCrew",     "pos": ( 2.4, -3.5), "rot": -0.02, "build": 0.96, "height": 1.00, "skin": "bf7651", "hair": "241f28", "iris": "75564b", "outfit": "varsity",  "hat": "headband_spiky", "headset": True, "sneakers": True, "gloves": True, "pose": pose_boyband_b},
        {"id": "Apex_Vocal",          "cat": "BoyBands",  "grp": "ApexCrew",     "pos": ( 3.3, -3.5), "rot":  0.02, "build": 0.95, "height": 0.99, "skin": "f2b98f", "hair": "ded2c4", "iris": "5684b5", "outfit": "pop_crop", "hat": "quiff",          "headset": True, "sneakers": True, "glasses": "tint_amber", "pose": pose_boyband_a},
        {"id": "Apex_Sub",            "cat": "BoyBands",  "grp": "ApexCrew",     "pos": ( 4.2, -3.5), "rot":  0.04, "build": 0.97, "height": 1.00, "skin": "d88e61", "hair": "241f28", "iris": "9076bc", "outfit": "varsity",  "hat": "bucket",         "headset": True, "sneakers": True, "mouth": "smile", "pose": pose_boyband_b},
    ]

    batches = []
    for cfg in roster:
        coll = colls[cfg["cat"]]
        parts = build_member(coll, cfg)
        assemble_character(cfg["id"], parts, cfg["pos"], cfg["rot"], coll,
                           build_scale=cfg["build"], height_scale=cfg["height"], pose_fn=cfg.get("pose"))
        pal = {**GROUP_PALS[cfg["grp"]], SKIN: cfg["skin"], HAIR: cfg["hair"], WHISKERS: cfg["hair"], IRIS: cfg["iris"], BLUSH: "d88269"}
        batches.append((list(parts.values()), pal, cfg["id"]))

    bpy.ops.export_scene.gltf(
        filepath=str(HERE / "MusicPerformers_Bands.glb"),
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
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "MusicPerformers_Bands.blend"), compress=True)
    print(f"Saved MusicPerformers_Bands.blend and .glb ({len(roster)} performers)")


if __name__ == "__main__":
    main()
