"""Build WorldBuilder-compatible Criminal Ecosystem characters and equipment.

Includes:
  - Gang Members (3): Enforcer (hoodie + bandana mask), Lookout (moto jacket + beanie + bat),
    Boss (fur-collar coat + shades + cash briefcase).
  - Detectives (2): Lead Trenchcoat Detective (fedora + badge + notebook),
    Forensic Investigator (shoulder holster + nitrile gloves + evidence camera).
  - Police Officers (3): Patrol Beat Cop (peaked cap + duty belt + radio),
    Traffic/Moto Officer (helmet + hi-vis vest + radar gun),
    SWAT Tactical Officer (NVG helmet + balaclava + plate carrier + riot shield).
  - Equipment & Props: Cracked Safe & Cash Duffels, Crime Scene Barricades & Evidence Markers,
    Forensics Evidence Table, Mugshot Height Chart + Camera Tripod, Tactical Gear & Spike Strip.

Matches WorldBuilder's resident.gd pivot hierarchy and Wardrobe vertex-color shader.
Run with:
  blender --background --factory-startup --python-exit-code 1 --python tools/blender/CriminalEcosystem/build_criminal_ecosystem.py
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

# Palette constants matching WorldBuilder (incl. AvalonMotors Patrol colors)
PD_NAVY = "192130"
PD_BLUE = "276ae9"
PD_GOLD = "e5b85c"
PD_IVORY = "eae4d7"
HIVIS_LIME = "d4e334"
TRENCH_TAN = "b6986c"
NITRILE_BLUE = "4aa8df"
SWAT_CHARCOAL = "252a36"
STEEL_GREY = "7c8594"
STEEL_DARK = "393f4d"
GANG_CRIMSON = "a83232"
GANG_HOODIE = "2c303e"
DENIM_BLUE = "374a66"
LEATHER_DARK = "2a2228"
LEATHER_BROWN = "6e4128"
CASH_GREEN = "4f9654"
TAPE_YELLOW = "f2c438"
SAFETY_ORANGE = "ea5c22"
WOOD_CRATE = "986842"
GLASS_CLEAR = "a9cad9"
SHADE_LENS = "1b2432"

PREVIEW_PAL = {
    SKIN: "edb18c",
    HAIR: "462e27",
    COAT: PD_NAVY,
    PANTS: PD_NAVY,
    TRIM: PD_GOLD,
    IRIS: "5684b5",
    KNIT: GANG_CRIMSON,
    WHISKERS: "462e27",
    BLUSH: "d88269",
}


class MeshBuilder:
    """Accumulates faceted low-poly geometry with Wardrobe vertex colors."""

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


def build_base_face(mb, jaw_w=0.150, smile=False, mustache=False, stubble=False, glasses=None, mask_col=None, balaclava=None):
    """WorldBuilder expressive face with optional glasses/aviators, bandana mask, or balaclava."""
    head_base_col = balaclava if balaclava else SKIN
    mb.lathe([
        (0.000, 0.064, 0.067, 0.035),
        (0.026, jaw_w, 0.132, 0.033),
        (0.088, 0.222, 0.181, 0.023),
        (0.150, 0.254, 0.210, 0.012),
        (0.238, 0.260, 0.218, 0.003),
        (0.337, 0.248, 0.210, 0.000),
        (0.433, 0.208, 0.178, 0.000),
        (0.483, 0.140, 0.120, 0.000),
        (0.506, 0.080, 0.074, 0.000),
    ], head_base_col, 24)

    if balaclava:
        # Skin cutout across the eyes only!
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

    if not balaclava:
        mb.oval(0.0, 0.219, 0.146, 0.031, 0.030, 0.023, SKIN)
        if smile:
            mb.strand([(-0.044, 0.206, 0.098, 0.004), (-0.018, 0.213, 0.084, 0.006),
                       (0.018, 0.213, 0.084, 0.006), (0.044, 0.206, 0.098, 0.004)], LIP, 6)
            mb.oval(0.0, 0.214, 0.092, 0.029, 0.004, 0.009, TEETH)
        else:
            mb.strand([(-0.040, 0.208, 0.089, 0.004), (-0.010, 0.213, 0.087, 0.006),
                       (0.020, 0.212, 0.090, 0.006), (0.042, 0.206, 0.098, 0.004)], LIP, 6)
        if stubble:
            mb.lathe([(-0.006, 0.068, 0.070, 0.036), (0.024, 0.168, 0.134, 0.033), (0.064, 0.208, 0.162, 0.024)], mb.shade(WHISKERS, 0.86), 20)
        if mustache or stubble:
            for s in (-1, 1):
                mb.strand([(0.0, 0.224, 0.114, 0.011), (0.046 * s, 0.233, 0.110, 0.014), (0.078 * s, 0.218, 0.096, 0.007)], WHISKERS, 6)

    if mask_col:
        # Street bandana mask covering nose bridge, cheeks & jaw with back knot!
        mb.lathe([
            (0.008, 0.115, 0.112, 0.035),
            (0.055, 0.205, 0.168, 0.028),
            (0.115, 0.242, 0.198, 0.018),
            (0.155, 0.235, 0.208, 0.010),
        ], mask_col, 22)
        mb.oval(0.0, 0.222, 0.132, 0.062, 0.035, 0.048, mask_col, n=10, m=5)
        mb.oval(0.0, -0.215, 0.140, 0.038, 0.025, 0.028, mask_col)
        for s in (-1, 1):
            mb.strand([(0.0, -0.225, 0.138, 0.012), (s * 0.065, -0.245, 0.095, 0.009)], mask_col, 5)

    if glasses in ("shades", "aviator", "wire"):
        frame_c = STEEL_GREY if glasses in ("aviator", "wire") else INK
        for s in (-1, 1):
            path = []
            for j in range(19):
                a = j * tau / 18
                rx_g = 0.078 if glasses == "wire" else 0.084
                rz_g = 0.060 if glasses == "wire" else 0.068
                x = s * 0.106 + rx_g * cos(a)
                path.append((x, 0.264 - 0.05 * abs(x), 0.202 + rz_g * sin(a), 0.008))
            mb.strand(path, frame_c, 6)
            mb.rod((s * 0.186, 0.252, 0.214), (s * 0.255, 0.02, 0.205), 0.007, frame_c, 6)
            if glasses in ("shades", "aviator"):
                mb.oval(s * 0.106, 0.250, 0.202, 0.076, 0.015, 0.062, SHADE_LENS, n=14, m=5)
        mb.rod((-0.028, 0.265, 0.218), (0.028, 0.265, 0.218), 0.007, frame_c, 6)


def add_hair(mb, style="crop"):
    mb.oval(0.0, -0.070, 0.275, 0.272, 0.194, 0.248, HAIR, n=16, m=9)
    for s in (-1, 1):
        mb.oval(s * 0.240, 0.064, 0.290, 0.038, 0.062, 0.105, HAIR, tilt_y=0.14 * s)
    if style == "slick":
        mb.lathe([(0.320, 0.276, 0.236, 0.0), (0.415, 0.264, 0.226, 0.0), (0.505, 0.195, 0.165, 0.0)], HAIR, 20)
        for i in range(7):
            x = (i - 3) * 0.058
            mb.strand([(x, 0.205, 0.365, 0.032), (x * 0.9, 0.02, 0.495, 0.045), (x * 0.85, -0.175, 0.445, 0.034)], mb.shade(HAIR, 0.92 + 0.04 * (i % 2)), 7)
    elif style == "beanie":
        mb.lathe([(0.312, 0.282, 0.244, 0.0), (0.418, 0.308, 0.270, 0.0), (0.535, 0.258, 0.220, 0.0), (0.615, 0.145, 0.125, -0.04)], KNIT, 24)
        mb.band(0.312, 0.306, 0.268, 0.092, mb.shade(KNIT, 0.84) if isinstance(KNIT, int) else KNIT, n=24)
    elif style == "hood":
        # Hair bangs peeking cleanly under front of hood
        mb.lathe([(0.320, 0.268, 0.230, 0.0), (0.410, 0.258, 0.220, 0.0)], HAIR, 18)
        for i in range(5):
            mb.oval(-0.12 + i * 0.06, 0.195, 0.345, 0.048, 0.042, 0.062, HAIR, tilt_y=0.25)
        # Open-front pulled-up street hoodie enveloping sides & crown without blocking face!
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
        mb.surface(rows_o, GANG_HOODIE, closed=False, caps=False)
        mb.surface([list(reversed(r)) for r in rows_i], INK, closed=False, caps=False)
        mb.surface([[rows_o[k][0], rows_i[k][0]] for k in range(len(hood_rings))], GANG_HOODIE, closed=False, caps=False)
        mb.surface([[rows_i[k][-1], rows_o[k][-1]] for k in range(len(hood_rings))], GANG_HOODIE, closed=False, caps=False)
        mb.oval(0.0, -0.022, 0.548, 0.195, 0.175, 0.042, GANG_HOODIE, n=16, m=5)
    else:
        mb.lathe([(0.325, 0.274, 0.234, 0.0), (0.415, 0.264, 0.224, 0.0), (0.505, 0.195, 0.165, 0.0)], HAIR, 20)
        for i in range(6):
            mb.oval(-0.14 + i * 0.056, 0.185, 0.388, 0.052, 0.052, 0.082, HAIR, tilt_y=0.25)


def build_gang_member(coll, role="enforcer"):
    """Builds 3 Gang archetypes: 'enforcer' (hoodie+bandana), 'lookout' (moto+beanie+bat), 'boss' (fur coat+briefcase)."""
    parts = {}
    mb = MeshBuilder()
    tag = f"Gang_{role.capitalize()}"

    if role == "enforcer":
        # Heavy hoodie + puffer vest + gold chain
        mb.lathe([(-0.035, 0.206, 0.154, 0.0), (0.065, 0.212, 0.158, 0.0), (0.255, 0.216, 0.162, 0.0),
                  (0.390, 0.236, 0.158, 0.0), (0.465, 0.210, 0.140, 0.0), (0.510, 0.130, 0.120, 0.0)], GANG_HOODIE, 20)
        mb.lathe([(0.462, 0.088, 0.082, 0.0), (0.567, 0.075, 0.073, 0.0)], SKIN, 16)
        # Crimson puffer vest over hoodie
        mb.lathe([(0.025, 0.218, 0.164, 0.0), (0.140, 0.224, 0.170, 0.0), (0.260, 0.226, 0.172, 0.0),
                  (0.385, 0.238, 0.166, 0.0), (0.455, 0.212, 0.148, 0.0)], GANG_CRIMSON, 20)
        mb.band(0.475, 0.158, 0.142, 0.048, GANG_HOODIE, n=20)
        # Gold chain!
        mb.strand([(-0.085, 0.095, 0.465, 0.012), (0.0, 0.178, 0.315, 0.012), (0.085, 0.095, 0.465, 0.012)], PD_GOLD, 6)
        mb.oval(0.0, 0.184, 0.295, 0.028, 0.012, 0.028, PD_GOLD)
        parts["Chest"] = mb.build_mesh(f"{tag}_Chest", coll)

        build_base_face(mb, smile=False, glasses="shades", mask_col=GANG_CRIMSON)
        add_hair(mb, "hood")
        parts["Head"] = mb.build_mesh(f"{tag}_Head", coll)
        arm_col, leg_col, shoe_col = GANG_HOODIE, DENIM_BLUE, GANG_CRIMSON
    elif role == "lookout":
        # Open black leather moto jacket over graphic tee
        mb.lathe([(-0.035, 0.194, 0.142, 0.0), (0.065, 0.198, 0.146, 0.0), (0.255, 0.200, 0.148, 0.0),
                  (0.390, 0.218, 0.142, 0.0), (0.458, 0.190, 0.122, 0.0), (0.498, 0.100, 0.092, 0.0)], PD_IVORY, 20)
        mb.lathe([(0.462, 0.088, 0.082, 0.0), (0.567, 0.075, 0.073, 0.0)], SKIN, 16)
        # Jacket sides + lapels + diagonal silver zip
        for s in (-1, 1):
            mb.box(s * 0.135, 0.010, 0.235, 0.135, 0.305, 0.44, LEATHER_DARK)
            mb.strand([(s * 0.072, 0.165, 0.455, 0.018), (s * 0.115, 0.168, 0.365, 0.018), (s * 0.068, 0.165, 0.285, 0.012)], LEATHER_DARK, 6)
        mb.rod((0.105, 0.168, 0.410), (0.105, 0.168, 0.045), 0.008, STEEL_GREY, 6)
        mb.oval(0.0, 0.155, 0.300, 0.055, 0.010, 0.055, GANG_CRIMSON)
        parts["Chest"] = mb.build_mesh(f"{tag}_Chest", coll)

        build_base_face(mb, jaw_w=0.160, smile=False, stubble=True, glasses="aviator")
        add_hair(mb, "beanie")
        parts["Head"] = mb.build_mesh(f"{tag}_Head", coll)
        arm_col, leg_col, shoe_col = LEATHER_DARK, INK, INK
    else:
        # Gang Boss: Long fur-collar coat, dark shirt, gold chain & medallion, slick hair!
        mb.lathe([(-0.040, 0.205, 0.150, 0.0), (0.065, 0.208, 0.154, 0.0), (0.255, 0.206, 0.152, 0.0),
                  (0.390, 0.226, 0.146, 0.0), (0.458, 0.198, 0.126, 0.0), (0.498, 0.104, 0.095, 0.0)], INK, 20)
        mb.lathe([(0.462, 0.088, 0.082, 0.0), (0.567, 0.075, 0.073, 0.0)], SKIN, 16)
        # Long dark-crimson mob coat + plush collar
        for s in (-1, 1):
            mb.box(s * 0.145, -0.015, 0.160, 0.135, 0.315, 0.58, GANG_CRIMSON)
        mb.box(0.0, -0.145, 0.160, 0.38, 0.06, 0.58, GANG_CRIMSON)
        mb.lathe([(0.440, 0.225, 0.165, -0.02), (0.515, 0.235, 0.172, -0.02), (0.545, 0.165, 0.135, -0.02)], TRENCH_TAN, 20)
        mb.strand([(-0.082, 0.085, 0.455, 0.010), (0.0, 0.168, 0.320, 0.010), (0.082, 0.085, 0.455, 0.010)], PD_GOLD, 6)
        parts["Chest"] = mb.build_mesh(f"{tag}_Chest", coll)

        build_base_face(mb, jaw_w=0.158, smile=False, mustache=True, stubble=True, glasses="shades")
        add_hair(mb, "slick")
        parts["Head"] = mb.build_mesh(f"{tag}_Head", coll)
        arm_col, leg_col, shoe_col = GANG_CRIMSON, INK, LEATHER_DARK

    # Arms & Hands (+ Bat for Lookout, Cash Briefcase for Boss)
    for s in (-1, 1):
        side = "Arm_L" if s > 0 else "Arm_R"
        mb.lathe([(0.054, 0.044, 0.050, 0.0), (0.036, 0.070, 0.078, 0.0), (-0.030, 0.088, 0.094, 0.0),
                  (-0.185, 0.076, 0.082, 0.0), (-0.280, 0.072, 0.076, 0.0)], arm_col, 16)
        parts[side] = mb.build_mesh(f"{tag}_{side}", coll)

        side_h = "Hand_L" if s > 0 else "Hand_R"
        mb.lathe([(0.015, 0.066, 0.070, 0.0), (-0.105, 0.068, 0.072, 0.0), (-0.205, 0.056, 0.060, 0.0)], arm_col, 14)
        mb.band(-0.228, 0.058, 0.062, 0.028, INK if role == "lookout" else PD_GOLD, n=14)
        hand_c = INK if role == "lookout" else SKIN
        mb.oval(0.0, 0.0, -0.281, 0.050, 0.059, 0.080, hand_c, n=10, m=6)
        mb.oval(-s * 0.032, 0.043, -0.267, 0.026, 0.032, 0.046, SKIN, n=8, m=5)

        if role == "lookout" and s < 0:
            # Wooden Baseball Bat held at right hand!
            mb.lathe([(0.04, 0.018, 0.018), (0.30, 0.022, 0.022), (0.68, 0.046, 0.046), (0.76, 0.042, 0.042)], WOOD_CRATE, 10)
            mb.band(0.03, 0.024, 0.024, 0.22, INK, n=10)
        if role == "boss" and s < 0:
            # Silver/Metal Cash Briefcase in right hand!
            mb.box(-0.04, 0.0, -0.46, 0.11, 0.42, 0.30, STEEL_GREY)
            mb.box(-0.04, 0.0, -0.30, 0.04, 0.12, 0.04, INK)
            for ly in (-0.12, 0.12):
                mb.box(-0.04, ly, -0.31, 0.12, 0.03, 0.03, PD_GOLD)
        parts[side_h] = mb.build_mesh(f"{tag}_{side_h}", coll)

    # Legs & Shoes (Cargo pockets for Enforcer, Kneepad patches for Lookout)
    for s in (-1, 1):
        side = "Thigh_L" if s > 0 else "Thigh_R"
        mb.lathe([(0.072, 0.108, 0.126, 0.0), (-0.055, 0.108, 0.122, 0.0), (-0.220, 0.100, 0.110, 0.0), (-0.376, 0.094, 0.098, 0.0)], leg_col, 16)
        if role == "enforcer":
            mb.oval(s * 0.105, 0.0, -0.175, 0.024, 0.075, 0.078, mb.shade(DENIM_BLUE, 0.85) if isinstance(DENIM_BLUE, int) else "28364a", n=10, m=5)
        parts[side] = mb.build_mesh(f"{tag}_{side}", coll)

        side_c = "Calf_L" if s > 0 else "Calf_R"
        mb.lathe([(0.036, 0.094, 0.098, 0.0), (-0.140, 0.088, 0.090, 0.0), (-0.335, 0.082, 0.084, 0.0)], leg_col, 16)
        mb.oval(0.0, 0.060, -0.368, 0.090, 0.156, 0.058, shoe_col, n=14, m=8)
        mb.oval(0.0, 0.062, -0.405, 0.094, 0.160, 0.022, PD_IVORY if role == "enforcer" else INK, n=14, m=5)
        for j in range(3):
            mb.strand([(-0.042, 0.084 + j * 0.022, -0.315 - j * 0.010, 0.005), (0.042, 0.084 + j * 0.022, -0.315 - j * 0.010, 0.005)], PD_IVORY, 5)
        parts[side_c] = mb.build_mesh(f"{tag}_{side_c}", coll)

    return parts


def build_detective(coll, role="lead"):
    """Builds 2 Detectives: 'lead' (Trenchcoat + Fedora + Notebook) and 'forensic' (Holster Blazer + Gloves + Camera)."""
    parts = {}
    mb = MeshBuilder()
    tag = f"Det_{role.capitalize()}"
    is_lead = (role == "lead")

    # 1. Chest
    mb.lathe([(-0.035, 0.194, 0.142, 0.0), (0.065, 0.198, 0.146, 0.0), (0.255, 0.200, 0.148, 0.0),
              (0.390, 0.218, 0.142, 0.0), (0.458, 0.190, 0.122, 0.0), (0.498, 0.100, 0.092, 0.0)], PD_IVORY, 20)
    mb.lathe([(0.462, 0.088, 0.082, 0.0), (0.567, 0.075, 0.073, 0.0)], SKIN, 16)

    if is_lead:
        # Classic dark tie + open belted khaki trench coat
        mb.strand([(0.0, 0.142, 0.465, 0.022), (0.0, 0.160, 0.340, 0.014), (0.0, 0.162, 0.165, 0.026)], INK, 6)
        for s in (-1, 1):
            mb.box(s * 0.142, -0.015, 0.155, 0.135, 0.315, 0.59, TRENCH_TAN)
            mb.strand([(s * 0.075, 0.165, 0.460, 0.020), (s * 0.115, 0.168, 0.365, 0.020), (s * 0.075, 0.165, 0.275, 0.014)], "9a7d52", 6)
        mb.box(0.0, -0.145, 0.155, 0.38, 0.06, 0.59, TRENCH_TAN)
        mb.band(0.115, 0.212, 0.168, 0.042, "8a6d45", n=20)
        mb.oval(0.0, 0.175, 0.135, 0.026, 0.012, 0.022, PD_GOLD)
        # Gold detective shield badge on left hip/belt!
        mb.oval(0.115, 0.168, 0.090, 0.024, 0.010, 0.030, PD_GOLD)
    else:
        # Forensic Plainclothes: Open navy blazer + leather shoulder holster + lanyard badge!
        mb.strand([(0.0, 0.142, 0.465, 0.018), (0.0, 0.160, 0.220, 0.018)], PD_NAVY, 6)
        # Leather shoulder holster strap across chest
        mb.strand([(-0.115, 0.125, 0.450, 0.016), (-0.165, 0.085, 0.240, 0.016), (-0.170, 0.0, 0.120, 0.016)], LEATHER_BROWN, 6)
        mb.box(-0.165, 0.04, 0.165, 0.06, 0.09, 0.14, LEATHER_BROWN, tilt_x=radians(15))
        for s in (-1, 1):
            mb.box(s * 0.148, -0.010, 0.210, 0.115, 0.305, 0.48, PD_NAVY)
        mb.box(0.0, -0.145, 0.210, 0.36, 0.06, 0.48, PD_NAVY)
        # Gold detective shield badge on neck lanyard!
        mb.strand([(-0.075, 0.080, 0.480, 0.006), (0.0, 0.165, 0.320, 0.006), (0.075, 0.080, 0.480, 0.006)], INK, 5)
        mb.oval(0.0, 0.172, 0.295, 0.028, 0.010, 0.034, PD_GOLD)
    parts["Chest"] = mb.build_mesh(f"{tag}_Chest", coll)

    # 2. Head + Fedora (Lead) / Wire Specs (Forensic)
    build_base_face(mb, smile=False, stubble=is_lead, glasses=("wire" if not is_lead else None))
    add_hair(mb, "slick" if is_lead else "crop")
    if is_lead:
        # Classic Detective Fedora (higher brim clearance over hair)!
        mb.lathe([(0.345, 0.302, 0.264, 0.0), (0.455, 0.278, 0.246, 0.0), (0.555, 0.210, 0.185, 0.0)], TRENCH_TAN, 22)
        mb.band(0.358, 0.306, 0.268, 0.042, INK, n=22)
        mb.oval(0.0, 0.0, 0.355, 0.415, 0.375, 0.022, TRENCH_TAN, n=24)
    parts["Head"] = mb.build_mesh(f"{tag}_Head", coll)

    # 3. Arms & Hands (Notebook in Lead's left hand, Nitrile gloves + Evidence Camera in Forensic's!)
    arm_c = TRENCH_TAN if is_lead else PD_NAVY
    hand_c = SKIN if is_lead else NITRILE_BLUE
    for s in (-1, 1):
        side = "Arm_L" if s > 0 else "Arm_R"
        mb.lathe([(0.054, 0.042, 0.048, 0.0), (0.036, 0.068, 0.074, 0.0), (-0.030, 0.084, 0.090, 0.0),
                  (-0.185, 0.072, 0.078, 0.0), (-0.280, 0.068, 0.072, 0.0)], arm_c, 16)
        parts[side] = mb.build_mesh(f"{tag}_{side}", coll)

        side_h = "Hand_L" if s > 0 else "Hand_R"
        mb.lathe([(0.015, 0.062, 0.066, 0.0), (-0.105, 0.064, 0.068, 0.0), (-0.205, 0.054, 0.058, 0.0)], arm_c, 14)
        mb.band(-0.228, 0.056, 0.060, 0.028, hand_c, n=14)
        mb.oval(0.0, 0.0, -0.281, 0.050, 0.059, 0.080, hand_c, n=10, m=6)
        mb.oval(-s * 0.032, 0.043, -0.267, 0.026, 0.032, 0.046, hand_c, n=8, m=5)
        if is_lead and s > 0:
            # Detective Notebook
            mb.box(0.0, 0.082, -0.295, 0.14, 0.022, 0.19, LEATHER_BROWN, tilt_x=radians(68))
            mb.box(0.0, 0.094, -0.295, 0.11, 0.010, 0.16, PD_IVORY, tilt_x=radians(68))
        if not is_lead and s < 0:
            # Evidence DSLR Camera
            mb.box(0.0, 0.085, -0.290, 0.14, 0.085, 0.095, INK)
            mb.lathe([(0.0, 0.038, 0.038), (0.06, 0.038, 0.038)], STEEL_GREY, 12)
            mb.box(0.0, 0.135, -0.290, 0.06, 0.06, 0.06, STEEL_DARK)
        parts[side_h] = mb.build_mesh(f"{tag}_{side_h}", coll)

    # 4. Slacks & Oxfords
    leg_c = "544a42" if is_lead else STEEL_DARK
    for s in (-1, 1):
        side = "Thigh_L" if s > 0 else "Thigh_R"
        mb.lathe([(0.072, 0.102, 0.122, 0.0), (-0.055, 0.102, 0.118, 0.0), (-0.220, 0.094, 0.104, 0.0), (-0.376, 0.088, 0.092, 0.0)], leg_c, 16)
        parts[side] = mb.build_mesh(f"{tag}_{side}", coll)
        side_c = "Calf_L" if s > 0 else "Calf_R"
        mb.lathe([(0.036, 0.088, 0.092, 0.0), (-0.140, 0.084, 0.086, 0.0), (-0.335, 0.078, 0.080, 0.0)], leg_c, 16)
        mb.oval(0.0, 0.060, -0.368, 0.088, 0.152, 0.056, LEATHER_BROWN if is_lead else INK, n=14, m=8)
        mb.oval(0.0, 0.062, -0.405, 0.092, 0.156, 0.020, INK, n=14, m=5)
        parts[side_c] = mb.build_mesh(f"{tag}_{side_c}", coll)

    return parts


def build_police(coll, role="patrol"):
    """Builds 3 New Avalon PD Officers: 'patrol', 'traffic' (hi-vis + moto helmet), 'swat' (NVG + shield)."""
    parts = {}
    mb = MeshBuilder()
    tag = f"Police_{role.capitalize()}"
    is_swat = (role == "swat")
    is_traffic = (role == "traffic")

    # 1. Chest (Uniform / Hi-Vis Vest / SWAT Plate Carrier)
    shirt_c = SWAT_CHARCOAL if is_swat else PD_NAVY
    mb.lathe([
        (-0.030, 0.198 if is_swat else 0.192, 0.148 if is_swat else 0.142, 0.0),
        (0.065, 0.204 if is_swat else 0.196, 0.152 if is_swat else 0.146, 0.0),
        (0.255, 0.214 if is_swat else 0.200, 0.158 if is_swat else 0.148, 0.0),
        (0.390, 0.232 if is_swat else 0.218, 0.152 if is_swat else 0.142, 0.0),
        (0.458, 0.202 if is_swat else 0.190, 0.130 if is_swat else 0.122, 0.0),
        (0.498, 0.108, 0.098, 0.0),
    ], shirt_c, 20)
    mb.lathe([(0.462, 0.088, 0.082, 0.0), (0.567, 0.075, 0.073, 0.0)], SWAT_CHARCOAL if is_swat else SKIN, 16)

    if is_traffic:
        # Bright Hi-Vis Lime Traffic Safety Vest with reflective silver stripes!
        mb.lathe([(0.04, 0.204, 0.152), (0.38, 0.222, 0.148), (0.45, 0.192, 0.126)], HIVIS_LIME, 20)
        for zv in (0.14, 0.28):
            mb.band(zv, 0.225, 0.154, 0.030, PD_IVORY, n=20)
        for s in (-1, 1):
            mb.strand([(s * 0.09, 0.145, 0.44, 0.012), (s * 0.09, 0.156, 0.06, 0.012)], PD_IVORY, 6)
    elif is_swat:
        # MOLLE Ballistic Plate Carrier + Mag Pouches + Shoulder Pads + "POLICE" patch!
        mb.box(0.0, 0.152, 0.245, 0.30, 0.05, 0.34, INK)
        mb.box(0.0, -0.152, 0.245, 0.30, 0.05, 0.34, INK)
        for px in (-0.085, 0.0, 0.085):
            mb.box(px, 0.184, 0.145, 0.068, 0.038, 0.11, STEEL_DARK)
        mb.box(0.0, 0.182, 0.345, 0.18, 0.02, 0.055, PD_GOLD)  # Chest POLICE patch
        for s in (-1, 1):
            mb.oval(s * 0.205, 0.0, 0.420, 0.052, 0.105, 0.068, INK, tilt_y=-0.16 * s)
    else:
        # Beat Patrol Officer: Tie, Epaulettes, Gold Badge, Shoulder Radio Mic!
        mb.band(0.474, 0.118, 0.106, 0.026, PD_BLUE, n=20)
        mb.strand([(0.0, 0.142, 0.465, 0.018), (0.0, 0.154, 0.220, 0.018)], INK, 6)
        mb.oval(0.092, 0.148, 0.355, 0.028, 0.010, 0.035, PD_GOLD)  # Shield badge
        mb.box(-0.088, 0.148, 0.355, 0.065, 0.014, 0.022, PD_GOLD)  # Nameplate
        for s in (-1, 1):
            mb.box(s * 0.145, 0.0, 0.468, 0.095, 0.036, 0.018, PD_BLUE, tilt_y=s * radians(18))
        # Shoulder radio mic on left (+X) shoulder
        mb.box(0.115, 0.135, 0.435, 0.038, 0.028, 0.052, INK)

    # Heavy Duty Utility Belt (Radio, Handcuffs, Holster)
    mb.lathe([(-0.062, 0.190, 0.138, 0.0), (-0.018, 0.202, 0.150, 0.0), (0.035, 0.200, 0.152, 0.0)], shirt_c, 20)
    mb.band(0.012, 0.208, 0.158, 0.044, INK, n=20)
    mb.oval(0.0, 0.164, 0.034, 0.024, 0.010, 0.020, STEEL_GREY)
    mb.box(-0.195, 0.02, 0.015, 0.055, 0.085, 0.125, INK)  # Holster
    mb.box(0.195, 0.02, 0.035, 0.045, 0.065, 0.095, INK)   # Radio pouch
    mb.rod((0.195, 0.02, 0.08), (0.195, 0.02, 0.165), 0.008, INK, 5)  # Radio antenna
    parts["Chest"] = mb.build_mesh(f"{tag}_Chest", coll)

    # 2. Head + Police Cap / Motorcycle Helmet / SWAT NVG Helmet
    build_base_face(
        mb,
        smile=False,
        mustache=(role == "patrol"),
        glasses=("aviator" if is_traffic else None),
        balaclava=(SWAT_CHARCOAL if is_swat else None),
    )
    if role == "patrol":
        add_hair(mb, "crop")
        # Iconic Peaked Officer Cap with Gold Shield!
        mb.lathe([(0.325, 0.305, 0.265, 0.0), (0.435, 0.318, 0.278, 0.0), (0.555, 0.330, 0.288, 0.0), (0.585, 0.180, 0.160, 0.0)], PD_NAVY, 22)
        mb.band(0.325, 0.308, 0.268, 0.042, PD_BLUE, n=22)
        mb.oval(0.0, 0.228, 0.325, 0.242, 0.185, 0.022, INK, n=20)
        mb.oval(0.0, 0.282, 0.455, 0.042, 0.016, 0.052, PD_GOLD)
    elif is_traffic:
        # White & Navy Motorcycle Cop Helmet (clears hair/brows cleanly)!
        mb.oval(0.0, -0.070, 0.265, 0.262, 0.186, 0.236, HAIR, n=16, m=8)
        mb.lathe([(0.295, 0.306, 0.266, -0.01), (0.425, 0.314, 0.274, -0.01), (0.535, 0.248, 0.218, -0.01), (0.575, 0.115, 0.105, -0.01)], PD_IVORY, 22)
        mb.band(0.300, 0.312, 0.272, 0.042, PD_NAVY, y_off=-0.01, n=22)
        mb.oval(0.0, 0.225, 0.305, 0.228, 0.155, 0.020, INK, n=18)
    else:
        # SWAT Tactical Helmet + Flip-up NVG Goggles Mount!
        mb.lathe([(0.285, 0.310, 0.270, -0.01), (0.425, 0.316, 0.276, -0.01), (0.540, 0.252, 0.222, -0.01), (0.580, 0.120, 0.110, -0.01)], SWAT_CHARCOAL, 22)
        mb.box(0.0, 0.275, 0.355, 0.08, 0.05, 0.07, STEEL_GREY)  # NVG mount
        for nx in (-0.065, 0.065):
            mb.oval(nx, 0.305, 0.385, 0.042, 0.065, 0.042, INK, n=10, m=5)
            mb.oval(nx, 0.365, 0.385, 0.030, 0.012, 0.030, PD_BLUE, n=10, m=4)
    parts["Head"] = mb.build_mesh(f"{tag}_Head", coll)

    # 3. Arms & Hands (+ Riot Shield for SWAT, Radar Gun for Traffic!)
    arm_c = SWAT_CHARCOAL if is_swat else PD_NAVY
    for s in (-1, 1):
        side = "Arm_L" if s > 0 else "Arm_R"
        short = (role == "patrol")
        if short:
            mb.lathe([(0.054, 0.044, 0.050, 0.0), (0.036, 0.070, 0.078, 0.0), (-0.030, 0.088, 0.094, 0.0), (-0.175, 0.076, 0.082, 0.0)], arm_c, 16)
            mb.band(-0.180, 0.078, 0.084, 0.020, PD_BLUE, n=16)
            mb.lathe([(-0.172, 0.064, 0.068, 0.0), (-0.282, 0.062, 0.066, 0.0)], SKIN, 14)
        else:
            mb.lathe([(0.054, 0.044, 0.050, 0.0), (0.036, 0.070, 0.078, 0.0), (-0.030, 0.088, 0.094, 0.0),
                      (-0.185, 0.076, 0.082, 0.0), (-0.280, 0.072, 0.076, 0.0)], arm_c, 16)
            if is_swat:
                mb.oval(s * 0.025, -0.052, -0.258, 0.040, 0.030, 0.036, INK, n=10, m=5)  # Elbow pad
        parts[side] = mb.build_mesh(f"{tag}_{side}", coll)

        side_h = "Hand_L" if s > 0 else "Hand_R"
        fore_c = SKIN if short else arm_c
        mb.lathe([(0.015, 0.062, 0.066, 0.0), (-0.105, 0.064, 0.068, 0.0), (-0.220, 0.052, 0.056, 0.0)], fore_c, 14)
        hand_c = PD_IVORY if is_traffic else (INK if is_swat else SKIN)
        mb.oval(0.0, 0.0, -0.281, 0.050, 0.059, 0.080, hand_c, n=10, m=6)
        mb.oval(-s * 0.032, 0.043, -0.267, 0.026, 0.032, 0.046, hand_c, n=8, m=5)

        if is_swat and s > 0:
            # Handheld Ballistic Riot Shield (upright forward protection)
            mb.box(0.08, 0.18, -0.14, 0.54, 0.05, 0.94, SWAT_CHARCOAL, tilt_x=radians(-32))
            mb.box(0.08, 0.28, 0.08, 0.40, 0.02, 0.16, GLASS_CLEAR, tilt_x=radians(-32))
            mb.box(0.08, 0.20, -0.09, 0.34, 0.02, 0.08, PD_GOLD, tilt_x=radians(-32))
        if is_traffic and s < 0:
            # Handheld Speed Radar Gun
            mb.box(0.0, 0.08, -0.28, 0.05, 0.12, 0.07, INK)
            mb.box(0.0, 0.14, -0.28, 0.07, 0.04, 0.09, SAFETY_ORANGE)
        parts[side_h] = mb.build_mesh(f"{tag}_{side_h}", coll)

    # 4. Trousers & Patrol/Combat Boots
    for s in (-1, 1):
        side = "Thigh_L" if s > 0 else "Thigh_R"
        mb.lathe([(0.072, 0.104, 0.122, 0.0), (-0.055, 0.104, 0.118, 0.0), (-0.220, 0.096, 0.106, 0.0), (-0.376, 0.090, 0.094, 0.0)], shirt_c, 16)
        if not is_swat:
            mb.strand([(s * 0.104, 0.0, 0.055, 0.008), (s * 0.092, 0.0, -0.365, 0.008)], PD_BLUE, 6)
        parts[side] = mb.build_mesh(f"{tag}_{side}", coll)

        side_c = "Calf_L" if s > 0 else "Calf_R"
        mb.lathe([(0.036, 0.090, 0.094, 0.0), (-0.140, 0.086, 0.088, 0.0), (-0.335, 0.080, 0.082, 0.0)], shirt_c, 16)
        if is_swat or is_traffic:
            mb.band(-0.345, 0.088, 0.090, 0.24, INK, n=14)
            if is_swat:
                mb.oval(0.0, 0.085, 0.0, 0.056, 0.025, 0.052, INK, n=10, m=5)  # Knee pad
        mb.oval(0.0, 0.060, -0.368, 0.088, 0.154, 0.056, INK, n=14, m=8)
        mb.oval(0.0, 0.062, -0.405, 0.092, 0.158, 0.022, STEEL_DARK, n=14, m=5)
        parts[side_c] = mb.build_mesh(f"{tag}_{side_c}", coll)

    return parts


def build_equipment(coll):
    """Builds Criminal & Law Enforcement Scene Props & Equipment."""
    props = {}
    mb = MeshBuilder()

    # 1. Cracked Safe + Cash Duffel Bag + Wooden Crate (Gang Loot Stash!)
    # Open Steel Safe
    mb.box(0.0, 0.0, 0.42, 0.72, 0.62, 0.84, STEEL_DARK)
    mb.box(0.0, 0.06, 0.42, 0.58, 0.54, 0.68, INK)
    # Swung-open heavy safe door on left hinge!
    mb.box(-0.38, 0.56, 0.42, 0.08, 0.56, 0.74, STEEL_GREY, tilt_z=radians(22))
    mb.oval(-0.44, 0.58, 0.44, 0.02, 0.08, 0.08, PD_GOLD, n=10, m=5)
    # Cash bundles & gold bars inside safe!
    for gx in (-0.12, 0.08):
        mb.box(gx, 0.06, 0.18, 0.12, 0.22, 0.07, PD_GOLD)
        mb.box(gx, 0.06, 0.44, 0.16, 0.24, 0.07, CASH_GREEN)
        mb.band(0.41, 0.09, 0.06, 0.07, PD_IVORY, y_off=0.06, x_off=gx, n=8)
    # Open Canvas Duffel overflowing with cash!
    mb.oval(0.75, 0.15, 0.22, 0.34, 0.22, 0.20, INK, n=12, m=7)
    for cx_b in (0.65, 0.76, 0.86):
        mb.box(cx_b, 0.15, 0.40, 0.12, 0.08, 0.06, CASH_GREEN, tilt_z=radians(25 * (cx_b - 0.75)))
    # Wooden Smuggling Crate
    mb.box(-0.78, -0.05, 0.28, 0.56, 0.56, 0.56, WOOD_CRATE)
    for bz in (0.06, 0.28, 0.50):
        mb.box(-0.78, 0.24, bz, 0.58, 0.03, 0.08, "784f30")
    props["LootStash"] = mb.build_mesh("Prop_LootStash", coll)

    # 2. Crime Scene Barricades + Yellow Tape + Evidence Tent Markers!
    for bx in (-1.05, 1.05):
        # Sawhorse barricade
        for leg_y in (-0.30, 0.30):
            mb.rod((bx - 0.28, leg_y * 0.8, 0.0), (bx - 0.28, 0.0, 0.92), 0.028, STEEL_GREY, 6)
            mb.rod((bx + 0.28, leg_y * 0.8, 0.0), (bx + 0.28, 0.0, 0.92), 0.028, STEEL_GREY, 6)
        mb.box(bx, 0.0, 0.82, 0.76, 0.06, 0.18, TAPE_YELLOW)
        for sx in (-0.22, 0.0, 0.22):
            mb.box(bx + sx, 0.035, 0.82, 0.08, 0.015, 0.18, INK, tilt_y=radians(18))
    # Yellow Crime Scene Tape stretched between barricades!
    mb.box(0.0, 0.0, 0.84, 1.55, 0.015, 0.075, TAPE_YELLOW)
    # 4 Numbered Evidence Tent Markers on the ground in front!
    for idx, (ex, ey) in enumerate([(-0.45, 0.45), (0.05, 0.62), (0.48, 0.38), (-0.15, 0.25)]):
        mb.box(ex, ey - 0.02, 0.05, 0.09, 0.015, 0.11, TAPE_YELLOW, tilt_x=radians(20))
        mb.box(ex, ey + 0.02, 0.05, 0.09, 0.015, 0.11, TAPE_YELLOW, tilt_x=radians(-20))
    props["CrimeScene"] = mb.build_mesh("Prop_CrimeSceneTape", coll)

    # 3. Forensics Evidence Table (Cash, Crowbar, Evidence Bags, Magnifying Glass, Radios)
    mb.box(0.0, 0.0, 0.72, 1.55, 0.62, 0.05, STEEL_GREY)
    for lx in (-0.68, 0.68):
        for ly in (-0.24, 0.24):
            mb.rod((lx, ly, 0.0), (lx, ly, 0.70), 0.028, STEEL_DARK, 8)
    # Crowbar
    mb.rod((-0.55, 0.0, 0.77), (-0.12, 0.0, 0.77), 0.015, GANG_CRIMSON, 6)
    mb.strand([(-0.12, 0.0, 0.77, 0.015), (-0.04, 0.06, 0.77, 0.015)], GANG_CRIMSON, 6)
    # Cash stack & Evidence Bag
    mb.box(0.12, 0.05, 0.77, 0.18, 0.10, 0.05, CASH_GREEN)
    mb.box(0.12, 0.05, 0.77, 0.04, 0.105, 0.055, PD_IVORY)
    mb.box(0.42, -0.02, 0.76, 0.22, 0.28, 0.02, GLASS_CLEAR)
    mb.box(0.42, -0.02, 0.78, 0.08, 0.12, 0.015, PD_GOLD)
    # Magnifying Glass
    mb.oval(-0.35, -0.15, 0.76, 0.065, 0.065, 0.012, INK, n=12, m=4)
    mb.oval(-0.35, -0.15, 0.76, 0.052, 0.052, 0.008, GLASS_CLEAR, n=12, m=4)
    mb.rod((-0.35, -0.21, 0.76), (-0.35, -0.34, 0.76), 0.012, WOOD_CRATE, 6)
    # Two-way Radio
    mb.box(0.62, 0.08, 0.78, 0.06, 0.12, 0.04, INK)
    mb.rod((0.64, 0.14, 0.78), (0.64, 0.24, 0.78), 0.007, INK, 5)
    props["EvidenceTable"] = mb.build_mesh("Prop_EvidenceTable", coll)

    # 4. Precinct Mugshot Height Chart + Tripod Camera!
    mb.box(0.0, -0.15, 1.05, 1.25, 0.06, 2.10, PD_IVORY)
    for hz in range(1, 9):
        z_line = 0.35 + hz * 0.20
        mb.box(0.0, -0.115, z_line, 1.15, 0.012, 0.022 if hz % 2 == 0 else 0.010, INK)
    mb.box(0.0, -0.11, 2.02, 0.72, 0.02, 0.12, PD_NAVY)
    # Camera on Tripod in front
    for a in (0, 120, 240):
        ar = radians(a)
        mb.rod((0.35 * cos(ar), 0.95 + 0.35 * sin(ar), 0.0), (0.0, 0.95, 1.05), 0.020, STEEL_DARK, 6)
    mb.box(0.0, 0.95, 1.12, 0.16, 0.14, 0.12, INK)
    mb.lathe([(1.06, 0.042, 0.042, 0.85), (1.14, 0.042, 0.042, 0.85)], STEEL_GREY, 10)
    props["MugshotBoard"] = mb.build_mesh("Prop_MugshotBoard", coll)

    # 5. Police Tactical Gear (Battering Ram, Spike Strip, Traffic Cones, Megaphone)
    # Two-handed Battering Ram
    mb.rod((-0.35, 0.0, 0.12), (0.35, 0.0, 0.12), 0.075, SWAT_CHARCOAL, 12)
    mb.band(-0.28, 0.080, 0.080, 0.08, PD_GOLD, n=12)  # Ramming head collar
    for hx in (-0.12, 0.14):
        mb.strand([(hx, -0.05, 0.16, 0.014), (hx, 0.0, 0.24, 0.014), (hx, 0.05, 0.16, 0.014)], INK, 6)
    # Road Spike Strip (Stinger mat!)
    mb.box(0.0, 0.45, 0.02, 1.35, 0.22, 0.03, INK)
    for sx in range(-6, 7):
        mb.cone(sx * 0.10, 0.45, 0.035, 0.014, 0.002, 0.065, STEEL_GREY, n=6)
    # Traffic Cones
    for cx in (-0.55, 0.55):
        mb.box(cx, -0.35, 0.02, 0.26, 0.26, 0.04, SAFETY_ORANGE)
        mb.cone(cx, -0.35, 0.04, 0.10, 0.024, 0.38, SAFETY_ORANGE, n=10)
        mb.cone(cx, -0.35, 0.18, 0.074, 0.056, 0.08, PD_IVORY, n=10)
    # Police Megaphone
    mb.cone(0.0, -0.35, 0.14, 0.045, 0.115, 0.24, PD_BLUE, tilt_x=radians(90), n=12)
    mb.box(0.0, -0.35, 0.06, 0.04, 0.04, 0.10, INK)
    props["PoliceGear"] = mb.build_mesh("Prop_PoliceGear", coll)

    return props


def assemble_character(name, parts, pos, rot_z, coll, build_scale=1.0, height_scale=1.0, pose_fn=None):
    hips = bpy.data.objects.new(f"{name}_Hips", None)
    coll.objects.link(hips)
    hips.location = (pos[0], pos[1], 0.798 * height_scale)
    hips.rotation_euler = (0.0, 0.0, rot_z)
    hips.scale = (build_scale, build_scale, height_scale)

    chest = parts["Chest"]
    chest.parent = hips
    chest.location = (0.0, 0.0, 0.0)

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


def pose_swat_shield(hips, p):
    p["Arm_L"].rotation_euler = (radians(28), radians(-12), 0.0)
    p["Hand_L"].rotation_euler = (radians(42), 0.0, 0.0)


def pose_clipboard_or_camera(hips, p):
    p["Arm_L"].rotation_euler = (radians(34), radians(-12), 0.0)
    p["Hand_L"].rotation_euler = (radians(58), 0.0, 0.0)


def pose_camera_hold(hips, p):
    p["Arm_R"].rotation_euler = (radians(42), radians(10), 0.0)
    p["Hand_R"].rotation_euler = (radians(58), 0.0, 0.0)


def pose_bat_shoulder(hips, p):
    p["Arm_R"].rotation_euler = (radians(28), radians(22), 0.0)
    p["Hand_R"].rotation_euler = (radians(48), 0.0, radians(-12))


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene

    gang_coll = bpy.data.collections.new("Gang")
    det_coll = bpy.data.collections.new("Detectives")
    pol_coll = bpy.data.collections.new("Police")
    prop_coll = bpy.data.collections.new("Equipment")
    for c in (gang_coll, det_coll, pol_coll, prop_coll):
        scene.collection.children.link(c)

    batches = []

    # 1. Gang Members (Left Zone: X = -5.2 .. -2.6)
    gang_specs = [
        ("enforcer", (-4.95, 0.45), -0.14, 1.08, 1.02, "935940", "241f28", None),
        ("lookout",  (-3.90, 0.55), -0.06, 0.98, 0.99, "d88e61", "302428", pose_bat_shoulder),
        ("boss",     (-2.85, 0.40), -0.02, 1.06, 1.04, "edb18c", "462e27", None),
    ]
    for role, pos, rot, bs, hs, sk, hr, pfn in gang_specs:
        parts = build_gang_member(gang_coll, role)
        assemble_character(f"Gang_{role.capitalize()}", parts, pos, rot, gang_coll, bs, hs, pose_fn=pfn)
        batches.append((list(parts.values()), {**PREVIEW_PAL, SKIN: sk, HAIR: hr, WHISKERS: hr}, f"Gang_{role}"))

    # 2. Detectives (Center Zone: X = -1.2 .. +1.2)
    det_specs = [
        ("lead",     (-0.75, 0.55), -0.04, 1.02, 1.02, "f2b98f", "61372b", pose_clipboard_or_camera),
        ("forensic", (0.45, 0.55),   0.04, 0.98, 1.00, "bf7651", "241f28", pose_camera_hold),
    ]
    for role, pos, rot, bs, hs, sk, hr, pfn in det_specs:
        parts = build_detective(det_coll, role)
        assemble_character(f"Det_{role.capitalize()}", parts, pos, rot, det_coll, bs, hs, pose_fn=pfn)
        batches.append((list(parts.values()), {**PREVIEW_PAL, SKIN: sk, HAIR: hr, WHISKERS: hr}, f"Det_{role}"))

    # 3. Police Officers (Right Zone: X = +2.4 .. +5.2)
    pol_specs = [
        ("patrol",  (2.45, 0.50),  0.04, 1.02, 1.02, "e7a777", "462e27", None),
        ("traffic", (3.50, 0.55),  0.08, 1.00, 1.01, "935940", "241f28", pose_camera_hold),
        ("swat",    (4.65, 0.45),  0.14, 1.12, 1.04, "d88e61", "241f28", pose_swat_shield),
    ]
    for role, pos, rot, bs, hs, sk, hr, pfn in pol_specs:
        parts = build_police(pol_coll, role)
        assemble_character(f"Police_{role.capitalize()}", parts, pos, rot, pol_coll, bs, hs, pose_fn=pfn)
        batches.append((list(parts.values()), {**PREVIEW_PAL, SKIN: sk, HAIR: hr, WHISKERS: hr}, f"Pol_{role}"))

    # 4. Props & Equipment placed cleanly behind/between zones
    props = build_equipment(prop_coll)
    props["LootStash"].location = (-3.95, -0.95, 0.0)
    props["LootStash"].rotation_euler = (0.0, 0.0, radians(-14))
    props["MugshotBoard"].location = (-1.65, -1.25, 0.0)
    props["CrimeScene"].location = (0.05, -0.95, 0.0)
    props["EvidenceTable"].location = (1.65, -1.05, 0.0)
    props["PoliceGear"].location = (3.85, -0.95, 0.0)
    props["PoliceGear"].rotation_euler = (0.0, 0.0, radians(12))
    batches.append((list(props.values()), PREVIEW_PAL, "Equipment"))

    bpy.ops.export_scene.gltf(
        filepath=str(HERE / "CriminalEcosystem.glb"),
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
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "CriminalEcosystem.blend"), compress=True)
    print("Saved CriminalEcosystem.blend and CriminalEcosystem.glb")


if __name__ == "__main__":
    main()
