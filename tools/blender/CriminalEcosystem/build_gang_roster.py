"""Build a 12-member WorldBuilder Gang Roster across 3 rival street factions.

Factions (4 distinct archetypes each = 12 unique characters):
  1. Crimson Syndicate (Downtown Mob / Street Crew):
     - Crimson_Boss (fur-collar coat, shades, cash briefcase)
     - Crimson_Enforcer (open hoodie, bandana mask, puffer vest, crowbar)
     - Crimson_Muscle (sleeveless vest, wide build, backward cap, pipe wrench)
     - Crimson_Wheelman (striped bomber jacket, aviators, driving gloves)
  2. Emerald Vipers (Alley / Tech / Graffiti Crew):
     - Viper_Leader (striped tracksuit, pompadour, chain, phone)
     - Viper_TagArtist (open hoodie, dual-cartridge respirator mask, spray can)
     - Viper_Bruiser (plaid/flannel overshirt, watch cap, eye scar, baseball bat)
     - Viper_Hacker (tech hoodie, neon visor specs, satchel, open laptop)
  3. Purple Crowns (Nightlife / Heist Crew):
     - Crown_Mastermind (pinstripe suit, fedora, wire specs, silver cane)
     - Crown_Burglar (striped heist sweater, balaclava + beanie, bolt cutters & loot sack)
     - Crown_Runner (varsity letterman jacket, backwards cap, neck headphones, cash duffel)
     - Crown_Lookout (moto jacket, mohawk, bandana mask, walkie-talkie)

Outputs GangRoster.blend and GangRoster.glb (Wardrobe vertex-color encoded).
Run with:
  blender --background --factory-startup --python-exit-code 1 --python tools/blender/CriminalEcosystem/build_gang_roster.py
"""
from pathlib import Path
import math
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
STEEL_GREY = "7c8594"
STEEL_DARK = "393f4d"
IVORY = "eae4d7"
GOLD = "e5b85c"
SILVER = "cfd6e2"
CASH_GREEN = "4f9654"
WOOD_TAN = "9b6c45"
LEATHER_DARK = "28222a"
DENIM = "344662"
SCAR_PINK = "b9645a"

FACTION_PALS = {
    "Crimson": {COAT: "a83232", PANTS: "272a36", TRIM: GOLD,      KNIT: "2c303e"},
    "Viper":   {COAT: "237d4e", PANTS: "222730", TRIM: "9ce046",  KNIT: "1d4c36"},
    "Crown":   {COAT: "6a3d8f", PANTS: "242234", TRIM: SILVER,    KNIT: "b886e3"},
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


def build_face(mb, cfg):
    balaclava = cfg.get("balaclava", False)
    head_c = INK if balaclava else SKIN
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
    ], head_c, 24)

    if balaclava:
        mb.oval(0.0, 0.202, 0.206, 0.168, 0.026, 0.066, SKIN, n=16, m=6)
    else:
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
        if not balaclava:
            mb.strand([(s * 0.048, 0.216, 0.278, 0.008), (s * 0.090, 0.211, 0.294, 0.014), (s * 0.138, 0.188, 0.289, 0.011)], mb.shade(HAIR, 0.74), 6)

    if cfg.get("scar"):
        mb.strand([(0.105, 0.226, 0.268, 0.005), (0.118, 0.218, 0.145, 0.005)], SCAR_PINK, 5)

    if not balaclava:
        mb.oval(0.0, 0.219, 0.146, 0.031, 0.030, 0.023, SKIN)
        if cfg.get("smile"):
            mb.strand([(-0.044, 0.206, 0.098, 0.004), (-0.018, 0.213, 0.084, 0.006),
                       (0.018, 0.213, 0.084, 0.006), (0.044, 0.206, 0.098, 0.004)], LIP, 6)
            mb.oval(0.0, 0.214, 0.092, 0.029, 0.004, 0.009, TEETH)
        else:
            mb.strand([(-0.040, 0.208, 0.089, 0.004), (-0.010, 0.213, 0.087, 0.006),
                       (0.020, 0.212, 0.090, 0.006), (0.042, 0.206, 0.098, 0.004)], LIP, 6)
        if cfg.get("beard"):
            mb.lathe([(-0.006, 0.068, 0.070, 0.036), (0.024, 0.168, 0.134, 0.033), (0.064, 0.208, 0.162, 0.024)], mb.shade(WHISKERS, 0.86), 20)
        if cfg.get("stache") or cfg.get("beard"):
            for s in (-1, 1):
                mb.strand([(0.0, 0.224, 0.114, 0.011), (0.046 * s, 0.233, 0.110, 0.014), (0.078 * s, 0.218, 0.096, 0.007)], WHISKERS, 6)

    mask_kind = cfg.get("mask")
    if mask_kind == "bandana":
        mb.lathe([(0.008, 0.115, 0.112, 0.035), (0.055, 0.205, 0.168, 0.028),
                  (0.115, 0.242, 0.198, 0.018), (0.155, 0.235, 0.208, 0.010)], COAT, 22)
        mb.oval(0.0, 0.222, 0.132, 0.062, 0.035, 0.048, COAT, n=10, m=5)
        mb.oval(0.0, -0.215, 0.140, 0.038, 0.025, 0.028, COAT)
    elif mask_kind == "respirator":
        # Graffiti / chemical half-mask respirator with dual cheek filter canisters!
        mb.oval(0.0, 0.215, 0.112, 0.105, 0.058, 0.068, INK, n=12, m=6)
        mb.oval(0.0, 0.258, 0.108, 0.038, 0.025, 0.036, STEEL_GREY, n=10, m=5)
        for s in (-1, 1):
            mb.oval(s * 0.115, 0.225, 0.095, 0.052, 0.038, 0.052, STEEL_DARK, tilt_y=s * radians(25), n=10, m=5)
            mb.oval(s * 0.130, 0.255, 0.092, 0.038, 0.015, 0.038, TRIM, tilt_y=s * radians(25), n=10, m=4)

    g = cfg.get("glasses")
    if g:
        if g == "cyber":
            # Single-piece neon-rimmed cyber visor specs!
            mb.box(0.0, 0.262, 0.205, 0.34, 0.018, 0.088, SHADE_LENS)
            mb.box(0.0, 0.264, 0.245, 0.35, 0.022, 0.016, TRIM)
            for s in (-1, 1):
                mb.rod((s * 0.175, 0.262, 0.225), (s * 0.255, 0.02, 0.210), 0.008, TRIM, 6)
        else:
            fc = SILVER if g in ("aviator", "wire") else INK
            for s in (-1, 1):
                path = [(s * 0.106 + 0.080 * cos(j * tau / 18), 0.264 - 0.05 * abs(s * 0.106 + 0.080 * cos(j * tau / 18)),
                         0.202 + 0.064 * sin(j * tau / 18), 0.008) for j in range(19)]
                mb.strand(path, fc, 6)
                mb.rod((s * 0.186, 0.252, 0.214), (s * 0.255, 0.02, 0.205), 0.007, fc, 6)
                if g in ("shades", "aviator"):
                    mb.oval(s * 0.106, 0.250, 0.202, 0.072, 0.015, 0.058, SHADE_LENS, n=14, m=5)
            mb.rod((-0.028, 0.265, 0.218), (0.028, 0.265, 0.218), 0.007, fc, 6)


def add_headgear(mb, cfg):
    hat = cfg.get("hat", "crop")
    if hat not in ("balaclava_beanie",):
        mb.oval(0.0, -0.070, 0.275, 0.272, 0.194, 0.248, HAIR, n=16, m=9)
        for s in (-1, 1):
            mb.oval(s * 0.240, 0.064, 0.290, 0.038, 0.062, 0.105, HAIR, tilt_y=0.14 * s)

    if hat == "hood":
        # Hair bangs peeking cleanly under front of hood
        mb.lathe([(0.320, 0.268, 0.230, 0.0), (0.410, 0.258, 0.220, 0.0)], HAIR, 18)
        for i in range(5):
            mb.oval(-0.12 + i * 0.06, 0.195, 0.345, 0.048, 0.042, 0.062, HAIR, tilt_y=0.25)
        mb.open_hood(COAT if cfg.get("hood_coat") else KNIT)
    elif hat == "beanie":
        mb.lathe([(0.312, 0.282, 0.244, 0.0), (0.418, 0.308, 0.270, 0.0), (0.535, 0.258, 0.220, 0.0), (0.615, 0.145, 0.125, -0.04)], COAT, 24)
        mb.band(0.312, 0.306, 0.268, 0.092, KNIT, n=24)
    elif hat == "balaclava_beanie":
        mb.lathe([(0.312, 0.282, 0.244, 0.0), (0.418, 0.308, 0.270, 0.0), (0.535, 0.258, 0.220, 0.0), (0.615, 0.145, 0.125, -0.04)], COAT, 24)
        mb.band(0.312, 0.306, 0.268, 0.092, INK, n=24)
    elif hat == "back_cap":
        mb.lathe([(0.320, 0.298, 0.258, 0.0), (0.455, 0.278, 0.248, 0.0), (0.562, 0.205, 0.175, 0.0), (0.578, 0.140, 0.125, 0.0)], COAT, 22)
        mb.band(0.325, 0.302, 0.262, 0.028, TRIM, n=22)
        mb.oval(0.0, -0.228, 0.326, 0.225, 0.175, 0.022, TRIM, n=20)  # Backwards bill!
    elif hat == "cap":
        mb.lathe([(0.320, 0.298, 0.258, 0.0), (0.455, 0.278, 0.248, 0.0), (0.562, 0.205, 0.175, 0.0), (0.578, 0.140, 0.125, 0.0)], KNIT, 22)
        mb.band(0.325, 0.302, 0.262, 0.028, TRIM, n=22)
        mb.oval(0.0, 0.228, 0.326, 0.236, 0.175, 0.022, INK, n=20)
    elif hat == "fedora":
        mb.lathe([(0.345, 0.302, 0.264, 0.0), (0.455, 0.278, 0.246, 0.0), (0.555, 0.210, 0.185, 0.0)], COAT, 22)
        mb.band(0.358, 0.306, 0.268, 0.042, TRIM, n=22)
        mb.oval(0.0, 0.0, 0.355, 0.415, 0.375, 0.022, COAT, n=24)
    elif hat == "mohawk":
        mb.lathe([(0.325, 0.268, 0.230, 0.0), (0.415, 0.255, 0.218, 0.0)], mb.shade(HAIR, 0.78), 18)
        for i in range(6):
            a = -0.55 + i * 0.32
            mb.cone(0.0, 0.22 * sin(-a) + 0.02, 0.44 + 0.08 * cos(a), 0.068, 0.014, 0.21, COAT if i % 2 == 0 else TRIM, tilt_x=radians(a * 55), n=7)
    elif hat == "slick":
        mb.lathe([(0.320, 0.276, 0.236, 0.0), (0.415, 0.264, 0.226, 0.0), (0.505, 0.195, 0.165, 0.0)], HAIR, 20)
        for i in range(7):
            x = (i - 3) * 0.058
            mb.strand([(x, 0.205, 0.365, 0.032), (x * 0.9, 0.02, 0.495, 0.045), (x * 0.85, -0.175, 0.445, 0.034)], mb.shade(HAIR, 0.92 + 0.04 * (i % 2)), 7)
    elif hat == "quiff":
        mb.lathe([(0.325, 0.274, 0.234, 0.0), (0.415, 0.264, 0.224, 0.0), (0.505, 0.195, 0.165, 0.0)], HAIR, 20)
        mb.oval(0.03, 0.10, 0.495, 0.145, 0.135, 0.095, HAIR, tilt_y=0.22)
    else:
        mb.lathe([(0.325, 0.274, 0.234, 0.0), (0.415, 0.264, 0.224, 0.0), (0.505, 0.195, 0.165, 0.0)], HAIR, 20)


def build_member(coll, cfg):
    parts = {}
    mb = MeshBuilder()
    tag = cfg["id"]
    outfit = cfg["outfit"]
    heavy = cfg.get("heavy", False)
    w_w = 0.210 if heavy else 0.194
    w_c = 0.236 if heavy else 0.218

    # 1. Chest
    if outfit == "coat":
        mb.lathe([(-0.040, w_w, 0.148), (0.065, w_w + 0.005, 0.152), (0.255, w_w + 0.005, 0.150),
                  (0.390, w_c, 0.146), (0.458, 0.198, 0.126), (0.498, 0.104, 0.095)], INK, 20)
        mb.lathe([(0.462, 0.088, 0.082), (0.567, 0.075, 0.073)], SKIN, 16)
        for s in (-1, 1):
            mb.box(s * 0.145, -0.015, 0.160, 0.135, 0.315, 0.58, COAT)
        mb.box(0.0, -0.145, 0.160, 0.38, 0.06, 0.58, COAT)
        mb.lathe([(0.440, 0.225, 0.165, -0.02), (0.515, 0.235, 0.172, -0.02), (0.545, 0.165, 0.135, -0.02)], WOOD_TAN, 20)
        mb.strand([(-0.082, 0.085, 0.455, 0.010), (0.0, 0.168, 0.320, 0.010), (0.082, 0.085, 0.455, 0.010)], TRIM, 6)
        arm_c, bare_arms = COAT, False
    elif outfit == "hoodie_vest":
        mb.lathe([(-0.035, w_w, 0.150), (0.065, w_w + 0.006, 0.154), (0.255, w_w + 0.010, 0.158),
                  (0.390, w_c + 0.010, 0.156), (0.465, 0.205, 0.138), (0.510, 0.130, 0.120)], KNIT, 20)
        mb.lathe([(0.462, 0.088, 0.082), (0.567, 0.075, 0.073)], SKIN, 16)
        mb.lathe([(0.025, w_w + 0.012, 0.162), (0.260, w_w + 0.018, 0.168), (0.455, 0.212, 0.148)], COAT, 20)
        mb.band(0.475, 0.158, 0.142, 0.048, KNIT, n=20)
        mb.strand([(-0.085, 0.095, 0.465, 0.012), (0.0, 0.178, 0.315, 0.012), (0.085, 0.095, 0.465, 0.012)], TRIM, 6)
        mb.oval(0.0, 0.184, 0.295, 0.028, 0.012, 0.028, TRIM)
        arm_c, bare_arms = KNIT, False
    elif outfit == "cut_vest":
        # Sleeveless biker/street vest over bare chest/tank!
        mb.lathe([(-0.035, w_w, 0.150), (0.065, w_w + 0.005, 0.154), (0.255, w_w + 0.012, 0.158),
                  (0.390, w_c + 0.010, 0.152), (0.458, 0.200, 0.130), (0.498, 0.104, 0.094)], SKIN, 20)
        mb.lathe([(0.462, 0.088, 0.082), (0.567, 0.075, 0.073)], SKIN, 16)
        mb.lathe([(-0.030, w_w + 0.006, 0.154), (0.255, w_w + 0.016, 0.162), (0.390, w_c + 0.014, 0.156)], INK, 20)
        for s in (-1, 1):
            mb.box(s * 0.145, 0.010, 0.240, 0.145, 0.325, 0.44, COAT)
        mb.box(0.0, -0.145, 0.240, 0.38, 0.06, 0.44, COAT)
        arm_c, bare_arms = SKIN, True
    elif outfit == "bomber":
        mb.lathe([(-0.035, w_w, 0.146), (0.065, w_w + 0.006, 0.150), (0.255, w_w + 0.010, 0.154),
                  (0.390, w_c, 0.148), (0.458, 0.195, 0.125), (0.498, 0.104, 0.094)], LEATHER_DARK, 20)
        mb.lathe([(0.462, 0.088, 0.082), (0.567, 0.075, 0.073)], SKIN, 16)
        mb.band(-0.032, w_w + 0.006, 0.152, 0.048, COAT, n=20)
        mb.band(0.474, 0.124, 0.112, 0.028, COAT, n=20)
        mb.band(0.285, w_w + 0.015, 0.158, 0.036, COAT, n=20)
        mb.band(0.322, w_w + 0.015, 0.158, 0.016, TRIM, n=20)
        mb.rod((0.0, 0.158, 0.465), (0.0, 0.158, 0.020), 0.008, TRIM, 6)
        arm_c, bare_arms = LEATHER_DARK, False
    elif outfit == "tracksuit":
        mb.lathe([(-0.035, w_w, 0.146), (0.065, w_w + 0.006, 0.150), (0.255, w_w + 0.010, 0.154),
                  (0.390, w_c, 0.148), (0.458, 0.195, 0.125), (0.498, 0.104, 0.094)], COAT, 20)
        mb.lathe([(0.462, 0.088, 0.082), (0.567, 0.075, 0.073)], SKIN, 16)
        mb.band(0.474, 0.124, 0.112, 0.036, TRIM, n=20)
        mb.band(-0.032, w_w + 0.006, 0.152, 0.040, TRIM, n=20)
        mb.rod((0.0, 0.158, 0.475), (0.0, 0.158, 0.015), 0.007, TRIM, 6)
        for s in (-1, 1):
            mb.strand([(s * 0.198, 0.0, 0.440, 0.010), (s * 0.214, 0.0, 0.260, 0.010), (s * 0.198, 0.0, 0.020, 0.010)], TRIM, 6)
        arm_c, bare_arms = COAT, False
    elif outfit == "hoodie":
        mb.lathe([(-0.035, w_w, 0.148), (0.065, w_w + 0.008, 0.152), (0.255, w_w + 0.010, 0.154),
                  (0.390, w_c, 0.148), (0.465, 0.200, 0.132), (0.505, 0.125, 0.115)], COAT, 20)
        mb.lathe([(0.462, 0.088, 0.082), (0.567, 0.075, 0.073)], SKIN, 16)
        mb.band(0.472, 0.152, 0.138, 0.044, KNIT, n=20)
        mb.oval(0.0, 0.150, 0.125, 0.135, 0.026, 0.072, KNIT)  # Kangaroo pocket
        for s in (-1, 1):
            mb.strand([(s * 0.045, 0.152, 0.460, 0.007), (s * 0.052, 0.162, 0.310, 0.007)], TRIM, 5)
        arm_c, bare_arms = COAT, False
    elif outfit == "flannel":
        mb.lathe([(-0.035, w_w, 0.152), (0.065, w_w + 0.008, 0.156), (0.255, w_w + 0.012, 0.160),
                  (0.390, w_c + 0.008, 0.154), (0.458, 0.202, 0.130), (0.498, 0.106, 0.096)], INK, 20)
        mb.lathe([(0.462, 0.088, 0.082), (0.567, 0.075, 0.073)], SKIN, 16)
        for s in (-1, 1):
            mb.box(s * 0.145, -0.010, 0.235, 0.145, 0.320, 0.46, COAT)
        mb.box(0.0, -0.150, 0.235, 0.38, 0.06, 0.46, COAT)
        for zf in (0.14, 0.28, 0.40):
            mb.band(zf, w_w + 0.022, 0.170, 0.020, KNIT, n=20)
        arm_c, bare_arms = COAT, False
    elif outfit == "pinstripe":
        mb.lathe([(-0.035, w_w, 0.146), (0.065, w_w + 0.006, 0.150), (0.255, w_w + 0.006, 0.148),
                  (0.390, w_c, 0.142), (0.458, 0.192, 0.122), (0.498, 0.102, 0.092)], IVORY, 20)
        mb.lathe([(0.462, 0.088, 0.082), (0.567, 0.075, 0.073)], SKIN, 16)
        mb.strand([(0.0, 0.142, 0.465, 0.020), (0.0, 0.158, 0.220, 0.024)], COAT, 6)
        for s in (-1, 1):
            mb.box(s * 0.142, -0.010, 0.225, 0.130, 0.305, 0.46, PANTS)
            mb.rod((s * 0.115, 0.146, 0.43), (s * 0.115, 0.146, 0.02), 0.006, TRIM, 5)
        mb.box(0.0, -0.145, 0.225, 0.36, 0.06, 0.46, PANTS)
        arm_c, bare_arms = PANTS, False
    elif outfit == "burglar":
        # Classic black & ivory striped heist sweater!
        mb.lathe([(-0.035, w_w, 0.146), (0.065, w_w + 0.006, 0.150), (0.255, w_w + 0.008, 0.152),
                  (0.390, w_c, 0.146), (0.458, 0.192, 0.122), (0.498, 0.104, 0.094)], INK, 20)
        mb.lathe([(0.462, 0.088, 0.082), (0.567, 0.075, 0.073)], INK, 16)
        for zb in (0.04, 0.14, 0.24, 0.34, 0.43):
            mb.band(zb, w_w + 0.018, 0.156, 0.036, IVORY, n=20)
        arm_c, bare_arms = INK, False
    elif outfit == "varsity":
        mb.lathe([(-0.035, w_w, 0.146), (0.065, w_w + 0.006, 0.150), (0.255, w_w + 0.008, 0.152),
                  (0.390, w_c, 0.146), (0.458, 0.192, 0.122), (0.498, 0.104, 0.094)], COAT, 20)
        mb.lathe([(0.462, 0.088, 0.082), (0.567, 0.075, 0.073)], SKIN, 16)
        mb.band(-0.032, w_w + 0.008, 0.152, 0.042, TRIM, n=20)
        mb.band(0.474, 0.124, 0.112, 0.030, TRIM, n=20)
        mb.oval(0.092, 0.148, 0.345, 0.035, 0.012, 0.042, TRIM)  # Letterman patch
        # Headphones around neck!
        mb.strand([(-0.125, 0.05, 0.48, 0.018), (0.0, 0.14, 0.41, 0.018), (0.125, 0.05, 0.48, 0.018)], INK, 7)
        for s in (-1, 1):
            mb.oval(s * 0.132, 0.09, 0.45, 0.035, 0.048, 0.052, TRIM)
        arm_c, bare_arms = IVORY, False
    else:  # moto
        mb.lathe([(-0.035, w_w, 0.146), (0.065, w_w + 0.006, 0.150), (0.255, w_w + 0.008, 0.152),
                  (0.390, w_c, 0.146), (0.458, 0.192, 0.122), (0.498, 0.102, 0.092)], INK, 20)
        mb.lathe([(0.462, 0.088, 0.082), (0.567, 0.075, 0.073)], SKIN, 16)
        for s in (-1, 1):
            mb.box(s * 0.135, 0.010, 0.235, 0.135, 0.305, 0.44, COAT)
        mb.box(0.0, -0.145, 0.235, 0.36, 0.06, 0.44, COAT)
        mb.rod((0.095, 0.165, 0.41), (0.095, 0.165, 0.04), 0.008, TRIM, 6)
        arm_c, bare_arms = COAT, False

    if cfg.get("backpack"):
        mb.oval(0.0, -0.205, 0.245, 0.175, 0.095, 0.220, KNIT, n=12, m=6)
        for s in (-1, 1):
            mb.strand([(s * 0.135, -0.16, 0.06, 0.022), (s * 0.145, 0.0, 0.46, 0.024), (s * 0.125, 0.14, 0.08, 0.020)], KNIT, 6)

    parts["Chest"] = mb.build_mesh(f"{tag}_Chest", coll)

    # 2. Head
    build_face(mb, cfg)
    add_headgear(mb, cfg)
    parts["Head"] = mb.build_mesh(f"{tag}_Head", coll)

    # 3. Arms & Hands + Street Weapons / Tools / Loot Props!
    prop = cfg.get("prop")
    for s in (-1, 1):
        side = "Arm_L" if s > 0 else "Arm_R"
        mb.lathe([(0.054, 0.044, 0.050), (0.036, 0.070, 0.078), (-0.030, 0.088, 0.094),
                  (-0.185, 0.076, 0.082), (-0.280, 0.072, 0.076)], arm_c, 16)
        if bare_arms and s > 0:
            mb.band(-0.165, 0.080, 0.085, 0.035, COAT, n=14)  # Armband/tattoo band
        if outfit == "tracksuit":
            mb.rod((s * 0.080, 0.0, 0.02), (s * 0.072, 0.0, -0.27), 0.009, TRIM, 6)
        if outfit == "burglar":
            for zb, rb in ((-0.06, 0.092), (-0.16, 0.086), (-0.25, 0.080)):
                mb.band(zb, rb, rb + 0.004, 0.032, IVORY, n=14)
        parts[side] = mb.build_mesh(f"{tag}_{side}", coll)

        side_h = "Hand_L" if s > 0 else "Hand_R"
        mb.lathe([(0.015, 0.066, 0.070), (-0.105, 0.068, 0.072), (-0.205, 0.056, 0.060)], arm_c, 14)
        if outfit == "burglar":
            for zb, rb in ((-0.04, 0.073), (-0.14, 0.070)):
                mb.band(zb, rb, rb + 0.004, 0.032, IVORY, n=14)
        gloved = cfg.get("gloves", False)
        mb.band(-0.228, 0.058, 0.062, 0.028, INK if gloved else TRIM, n=14)
        hc = INK if gloved else SKIN
        mb.oval(0.0, 0.0, -0.281, 0.050, 0.059, 0.080, hc, n=10, m=6)
        mb.oval(-s * 0.032, 0.043, -0.267, 0.026, 0.032, 0.046, hc if cfg.get("full_gloves") else SKIN, n=8, m=5)

        if s < 0 and prop:
            if prop == "briefcase":
                mb.box(-0.04, 0.0, -0.46, 0.11, 0.42, 0.30, STEEL_GREY)
                mb.box(-0.04, 0.0, -0.30, 0.04, 0.12, 0.04, INK)
            elif prop == "crowbar":
                mb.rod((0.0, 0.04, -0.28), (0.0, 0.45, -0.22), 0.018, COAT, 7)
                mb.strand([(0.0, 0.45, -0.22, 0.018), (0.0, 0.54, -0.14, 0.018)], COAT, 7)
            elif prop == "wrench":
                mb.rod((0.0, 0.04, -0.28), (0.0, 0.42, -0.24), 0.020, STEEL_GREY, 8)
                mb.box(0.0, 0.46, -0.24, 0.09, 0.11, 0.04, STEEL_DARK)
            elif prop == "spray":
                mb.lathe([(-0.34, 0.042, 0.042, 0.05), (-0.18, 0.042, 0.042, 0.05)], STEEL_GREY, 12)
                mb.band(-0.28, 0.044, 0.044, 0.06, TRIM, y_off=0.05, n=12)
                mb.cone(0.0, 0.05, -0.18, 0.040, 0.016, 0.04, IVORY, n=10)
            elif prop == "bat":
                mb.lathe([(0.0, 0.018, 0.018, 0.05), (0.35, 0.024, 0.024, 0.05), (0.72, 0.046, 0.046, 0.05)], WOOD_TAN, 10)
            elif prop == "laptop":
                mb.box(0.0, 0.14, -0.28, 0.28, 0.20, 0.02, STEEL_DARK)
                mb.box(0.0, 0.24, -0.18, 0.28, 0.02, 0.20, STEEL_DARK, tilt_x=radians(-15))
                mb.box(0.0, 0.228, -0.18, 0.24, 0.01, 0.16, TRIM, tilt_x=radians(-15))
            elif prop == "cane":
                mb.rod((0.0, 0.06, -0.24), (0.0, 0.06, -0.95), 0.018, INK, 8)
                mb.oval(0.0, 0.06, -0.23, 0.036, 0.055, 0.032, GOLD, n=10, m=5)
            elif prop == "cutters":
                for sc in (-1, 1):
                    mb.rod((sc * 0.03, 0.04, -0.28), (sc * 0.05, 0.34, -0.26), 0.016, COAT, 6)
                    mb.rod((sc * 0.02, 0.34, -0.26), (-sc * 0.01, 0.48, -0.26), 0.016, STEEL_GREY, 6)
            elif prop == "duffel":
                mb.oval(-0.08, 0.02, -0.44, 0.16, 0.34, 0.18, COAT, n=12, m=6)
                mb.box(-0.08, 0.02, -0.27, 0.08, 0.16, 0.04, CASH_GREEN)
            elif prop == "walkie":
                mb.box(0.0, 0.05, -0.26, 0.05, 0.04, 0.13, INK)
                mb.rod((0.015, 0.05, -0.19), (0.015, 0.05, -0.09), 0.007, INK, 5)
            elif prop == "phone":
                mb.box(0.0, 0.06, -0.28, 0.06, 0.11, 0.015, INK)
                mb.box(0.0, 0.06, -0.27, 0.05, 0.09, 0.008, TRIM)
        if s > 0 and prop == "cutters":
            # Loot sack in Burglar's left hand!
            mb.oval(0.08, 0.04, -0.42, 0.16, 0.16, 0.20, WOOD_TAN, n=12, m=6)
            mb.band(-0.25, 0.075, 0.075, 0.03, INK, y_off=0.04, x_off=0.08, n=10)
        parts[side_h] = mb.build_mesh(f"{tag}_{side_h}", coll)

    # 4. Legs & Shoes
    leg_c = DENIM if cfg.get("denim") else PANTS
    shoe_c = COAT if cfg.get("sneakers") else INK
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
                    base = (sk[0] * 1.0, sk[1] * 0.63, sk[2] * 0.61)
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


def pose_hold_up(hips, p):
    p["Arm_R"].rotation_euler = (radians(38), radians(12), 0.0)
    p["Hand_R"].rotation_euler = (radians(52), 0.0, 0.0)


def pose_bat_ready(hips, p):
    p["Arm_R"].rotation_euler = (radians(26), radians(18), 0.0)
    p["Hand_R"].rotation_euler = (radians(48), 0.0, radians(-16))


def pose_laptop(hips, p):
    p["Arm_R"].rotation_euler = (radians(32), radians(8), 0.0)
    p["Hand_R"].rotation_euler = (radians(58), 0.0, 0.0)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene

    colls = {k: bpy.data.collections.new(k) for k in ("CrimsonSyndicate", "EmeraldVipers", "PurpleCrowns")}
    for c in colls.values():
        scene.collection.children.link(c)

    roster = [
        # Crimson Syndicate (Left: X = -5.6 .. -2.5, clear staggered spacing)
        {"id": "Crimson_Boss",     "fac": "Crimson", "pos": (-5.35,  0.55), "rot": -0.14, "build": 1.06, "height": 1.04, "skin": "edb18c", "hair": "462e27", "iris": "5684b5", "outfit": "coat",        "hat": "slick",    "glasses": "shades",  "stache": True, "beard": True, "prop": "briefcase"},
        {"id": "Crimson_Enforcer", "fac": "Crimson", "pos": (-4.40,  0.60), "rot": -0.08, "build": 1.08, "height": 1.02, "skin": "935940", "hair": "241f28", "iris": "779997", "outfit": "hoodie_vest", "hat": "hood",     "glasses": "shades",  "mask": "bandana", "denim": True, "sneakers": True, "prop": "crowbar", "pose": pose_hold_up},
        {"id": "Crimson_Muscle",   "fac": "Crimson", "pos": (-3.50, -0.50), "rot": -0.06, "build": 1.18, "height": 1.05, "skin": "d88e61", "hair": "302428", "iris": "ae8050", "outfit": "cut_vest",    "hat": "back_cap", "beard": True, "jaw": 0.168, "gloves": True, "denim": True, "prop": "wrench", "pose": pose_hold_up},
        {"id": "Crimson_Wheelman", "fac": "Crimson", "pos": (-2.60,  0.55), "rot": -0.04, "build": 0.98, "height": 0.99, "skin": "f2b98f", "hair": "a34a28", "iris": "5388bf", "outfit": "bomber",      "hat": "quiff",    "glasses": "aviator", "smile": True, "gloves": True, "prop": "phone", "pose": pose_hold_up},

        # Emerald Vipers (Center: X = -1.5 .. +1.5)
        {"id": "Viper_Leader",     "fac": "Viper",   "pos": (-1.45,  0.60), "rot": -0.04, "build": 1.02, "height": 1.02, "skin": "e7a777", "hair": "241f28", "iris": "5f805c", "outfit": "tracksuit",   "hat": "quiff",    "glasses": "shades",  "stache": True, "sneakers": True, "prop": "phone", "pose": pose_hold_up},
        {"id": "Viper_TagArtist",  "fac": "Viper",   "pos": (-0.50,  0.62), "rot":  0.00, "build": 0.96, "height": 0.98, "skin": "f2b98f", "hair": "61372b", "iris": "7893b5", "outfit": "hoodie",      "hat": "hood",     "hood_coat": True, "mask": "respirator", "gloves": True, "sneakers": True, "prop": "spray", "pose": pose_hold_up},
        {"id": "Viper_Bruiser",    "fac": "Viper",   "pos": ( 0.50,  0.62), "rot":  0.04, "build": 1.16, "height": 1.04, "skin": "bf7651", "hair": "352c32", "iris": "967462", "outfit": "flannel",     "hat": "beanie",   "beard": True, "scar": True, "jaw": 0.165, "denim": True, "prop": "bat", "pose": pose_bat_ready},
        {"id": "Viper_Hacker",     "fac": "Viper",   "pos": ( 1.45,  0.60), "rot":  0.06, "build": 0.94, "height": 0.97, "skin": "ffc99c", "hair": "462e27", "iris": "5f805c", "outfit": "hoodie",      "hat": "cap",      "glasses": "cyber",   "backpack": True, "sneakers": True, "prop": "laptop", "pose": pose_laptop},

        # Purple Crowns (Right: X = +2.6 .. +5.6, clear staggered spacing)
        {"id": "Crown_Mastermind", "fac": "Crown",   "pos": ( 2.60,  0.55), "rot":  0.04, "build": 1.02, "height": 1.03, "skin": "edb18c", "hair": "ded2c4", "iris": "9076bc", "outfit": "pinstripe",   "hat": "fedora",   "glasses": "wire",    "beard": True, "prop": "cane"},
        {"id": "Crown_Lookout",    "fac": "Crown",   "pos": ( 3.50, -0.50), "rot":  0.06, "build": 1.04, "height": 1.02, "skin": "d88e61", "hair": "241f28", "iris": "9076bc", "outfit": "moto",        "hat": "mohawk",   "mask": "bandana", "gloves": True, "prop": "walkie", "pose": pose_hold_up},
        {"id": "Crown_Burglar",    "fac": "Crown",   "pos": ( 4.40,  0.60), "rot":  0.08, "build": 1.00, "height": 1.00, "skin": "ad6849", "hair": "241f28", "iris": "75564b", "outfit": "burglar",     "hat": "balaclava_beanie", "balaclava": True, "gloves": True, "full_gloves": True, "prop": "cutters", "pose": pose_hold_up},
        {"id": "Crown_Runner",     "fac": "Crown",   "pos": ( 5.35,  0.55), "rot":  0.14, "build": 0.96, "height": 0.99, "skin": "73432f", "hair": "241f28", "iris": "75564b", "outfit": "varsity",     "hat": "back_cap", "smile": True, "denim": True, "sneakers": True, "prop": "duffel"},
    ]

    batches = []
    for cfg in roster:
        coll = colls[{"Crimson": "CrimsonSyndicate", "Viper": "EmeraldVipers", "Crown": "PurpleCrowns"}[cfg["fac"]]]
        parts = build_member(coll, cfg)
        assemble_character(cfg["id"], parts, cfg["pos"], cfg["rot"], coll,
                           build_scale=cfg["build"], height_scale=cfg["height"], pose_fn=cfg.get("pose"))
        pal = {**FACTION_PALS[cfg["fac"]], SKIN: cfg["skin"], HAIR: cfg["hair"], WHISKERS: cfg["hair"], IRIS: cfg["iris"], BLUSH: "d88269"}
        batches.append((list(parts.values()), pal, cfg["id"]))

    bpy.ops.export_scene.gltf(
        filepath=str(HERE / "GangRoster.glb"),
        export_format="GLB",
        export_yup=True,
        export_vertex_color="ACTIVE",
        export_apply=False,
    )

    for objs, pal, prefix in batches:
        apply_preview_materials(objs, pal, prefix)

    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            space = area.spaces.active
            space.shading.color_type = "MATERIAL"
            space.overlay.show_overlays = False

    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "GangRoster.blend"), compress=True)
    print("Saved GangRoster.blend and GangRoster.glb (12 gang members)")


if __name__ == "__main__":
    main()
