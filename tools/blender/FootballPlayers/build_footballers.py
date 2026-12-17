"""Build two WorldBuilder-compatible football (soccer) player models in Blender.

Matches the exact anatomical pivot hierarchy, proportions, faceted low-poly
aesthetic, and Wardrobe vertex-color shader encoding used by HarborCast and
scripts/world/resident.gd.

Run with:
  blender --background --factory-startup --python-exit-code 1 --python tools/blender/FootballPlayers/build_footballers.py
"""
from pathlib import Path
import math
from math import sin, cos, pi, tau, radians
import bpy
import bmesh
from mathutils import Vector

HERE = Path(__file__).resolve().parent

# Palette slot codes matching scripts/world/wardrobe.gdshader
SKIN, HAIR, COAT, PANTS, TRIM, IRIS, KNIT, WHISKERS, BLUSH = range(1, 10)
INK = "241d2b"
EYE_WHITE = "fffaf2"
EYE_GLINT = "e6f6ff"
TEETH = "fff8e4"
LIP = "8e4538"
BALL_WHITE = "f3efe4"
BALL_DARK = "242230"

# Default preview palettes (linearized when creating Blender preview materials)
PALETTES = {
    "Striker": {
        SKIN: "d88e61",
        HAIR: "2b2129",
        COAT: "c84936",      # Crimson jersey
        PANTS: "242d40",     # Deep navy shorts
        TRIM: "f4eee1",      # Crisp ivory trim & numbers
        IRIS: "6d8f8b",
        KNIT: "e5b85c",      # Gold captain armband & crest accent
        WHISKERS: "2b2129",
        BLUSH: "d88269",
    },
    "Keeper": {
        SKIN: "f0b98e",
        HAIR: "5a3b2c",
        COAT: "1d7b74",      # Avalon teal keeper jersey
        PANTS: "222735",     # Charcoal-ink shorts
        TRIM: "f2c663",      # Gold trim & number
        IRIS: "5684b5",
        KNIT: "f3ede0",      # Ivory glove palms & sock cuffs
        WHISKERS: "4a3126",
        BLUSH: "d88269",
    },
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

    def band(self, z, rx, ry, h, col, y_off=0.0, n=20):
        self.lathe([(z, rx, ry, y_off), (z + h, rx, ry, y_off)], col, n)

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
                # tilt around Y then X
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

    def seam(self, a, b, col, r=0.006, n=6):
        self.strand([(*a, r), (*b, r)], col, n)

    def quad_plate(self, corners_front, depth_vec, col):
        """Extruded 4-corner plate from front quad + depth offset."""
        offset = len(self.verts)
        back = [tuple(Vector(p) + Vector(depth_vec)) for p in corners_front]
        self.verts.extend(corners_front)
        self.verts.extend(back)
        self.faces.append((offset + 0, offset + 1, offset + 2, offset + 3))
        self.faces.append((offset + 7, offset + 6, offset + 5, offset + 4))
        for i in range(4):
            j = (i + 1) % 4
            self.faces.append((offset + i, offset + j, offset + j + 4, offset + i + 4))
        self.colors.extend([col] * 6)

    def draw_number(self, digit, z_mid, scale, col):
        """Crisp faceted jersey numeral hugging the back (-Y)."""
        r = 0.010 * scale
        def back_y(x, z):
            # Approximate torso back surface y at (x, z)
            t = max(0.0, min(1.0, (z - 0.055) / (0.390 - 0.055)))
            rx = 0.186 + (0.215 - 0.186) * t
            ry = 0.141 + (0.139 - 0.141) * t
            u = min(0.95, abs(x) / rx)
            return -ry * math.sqrt(max(0.0, 1.0 - u * u)) - 0.005

        if digit == "9":
            pts_loop = [
                (0.036, z_mid + 0.055),
                (0.012, z_mid + 0.075),
                (-0.024, z_mid + 0.075),
                (-0.042, z_mid + 0.048),
                (-0.042, z_mid + 0.015),
                (-0.020, z_mid - 0.004),
                (0.024, z_mid - 0.004),
                (0.040, z_mid + 0.020),
                (0.040, z_mid + 0.052),
            ]
            self.strand([(x * scale, back_y(x * scale, zz), zz, r) for x, zz in pts_loop], col, 6)
            spine = [
                (0.040 * scale, z_mid + 0.048),
                (0.040 * scale, z_mid - 0.045),
                (0.018 * scale, z_mid - 0.074),
                (-0.026 * scale, z_mid - 0.074),
                (-0.040 * scale, z_mid - 0.056),
            ]
            self.strand([(xx, back_y(xx, zz), zz, r) for xx, zz in spine], col, 6)
        elif digit == "1":
            self.strand([
                (-0.002 * scale, back_y(-0.002 * scale, z_mid + 0.075), z_mid + 0.075, r * 1.15),
                (-0.002 * scale, back_y(-0.002 * scale, z_mid - 0.072), z_mid - 0.072, r * 1.15),
            ], col, 6)
            self.strand([
                (-0.034 * scale, back_y(-0.034 * scale, z_mid + 0.048), z_mid + 0.048, r),
                (-0.002 * scale, back_y(-0.002 * scale, z_mid + 0.074), z_mid + 0.074, r * 1.1),
            ], col, 6)
            self.strand([
                (-0.038 * scale, back_y(-0.038 * scale, z_mid - 0.072), z_mid - 0.072, r),
                (0.036 * scale, back_y(0.036 * scale, z_mid - 0.072), z_mid - 0.072, r),
            ], col, 6)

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


def build_head_base(mb, jaw_width=0.145, cheek_width=0.220, brow_tilt=-0.10, smile=True, stubble=False):
    """Builds the signature WorldBuilder big expressive head."""
    # Skull + cheeks + jaw
    mb.lathe([
        (0.000, 0.064, 0.067, 0.035),
        (0.026, jaw_width, 0.132, 0.033),
        (0.088, cheek_width, 0.181, 0.023),
        (0.150, 0.258, 0.212, 0.012),
        (0.238, 0.266, 0.223, 0.003),
        (0.337, 0.254, 0.215, 0.000),
        (0.433, 0.212, 0.182, 0.000),
        (0.483, 0.143, 0.124, 0.000),
        (0.506, 0.081, 0.076, 0.000),
    ], SKIN, 24)

    for s in (-1, 1):
        # Ears + inner ear blush
        mb.oval(s * 0.256, 0.000, 0.160, 0.048, 0.035, 0.066, SKIN)
        mb.oval(s * 0.267, 0.029, 0.160, 0.022, 0.009, 0.036, BLUSH)
        # Warm cheek blush
        mb.oval(s * 0.156, 0.182, 0.129, 0.040, 0.009, 0.018, BLUSH, tilt_y=0.12 * s)

        # Big expressive layered WorldBuilder eye
        x = s * 0.105
        mb.oval(x, 0.206, 0.201, 0.047, 0.024, 0.068, INK, tilt_y=s * 0.04, n=14, m=8)
        mb.oval(x, 0.226, 0.194, 0.034, 0.008, 0.049, IRIS, tilt_y=s * 0.04, n=12)
        mb.oval(x, 0.234, 0.202, 0.022, 0.005, 0.037, INK)
        mb.oval(x - 0.012, 0.241, 0.226, 0.012, 0.003, 0.013, EYE_WHITE)
        mb.oval(x + 0.015, 0.236, 0.176, 0.006, 0.003, 0.006, EYE_GLINT, n=6, m=4)

        # Expressive brows
        mb.strand([
            (s * 0.049, 0.217, 0.282 + brow_tilt * 0.08, 0.008),
            (s * 0.092, 0.212, 0.296, 0.015),
            (s * 0.141, 0.188, 0.293 - brow_tilt * 0.08, 0.012),
            (s * 0.173, 0.168, 0.278, 0.004),
        ], mb.shade(HAIR, 0.74), 7)

    # Button nose
    mb.oval(0.0, 0.220, 0.145, 0.031, 0.031, 0.024, SKIN)

    # Mouth
    if smile:
        mb.strand([
            (-0.046, 0.206, 0.099, 0.004),
            (-0.018, 0.213, 0.083, 0.006),
            (0.018, 0.213, 0.083, 0.006),
            (0.046, 0.206, 0.099, 0.004),
        ], LIP, 6)
        mb.oval(0.0, 0.214, 0.091, 0.031, 0.004, 0.009, TEETH)
    else:
        # Confident focused smirk
        mb.strand([
            (-0.041, 0.208, 0.089, 0.004),
            (-0.010, 0.213, 0.086, 0.006),
            (0.020, 0.212, 0.090, 0.006),
            (0.045, 0.206, 0.102, 0.004),
        ], LIP, 6)

    if stubble:
        # Smooth jaw-hugging scruff beard (matching HarborCast Scruff style, zero comb gaps)
        mb.lathe([
            (-0.008, 0.068, 0.070, 0.036),
            (0.024, 0.168, 0.134, 0.033),
            (0.068, 0.214, 0.166, 0.024),
        ], mb.shade(WHISKERS, 0.86), 24)
        mb.oval(0.0, 0.162, 0.034, 0.072, 0.044, 0.036, WHISKERS, n=12, m=6)
        for s in (-1, 1):
            mb.strand([
                (0.0, 0.224, 0.114, 0.011),
                (0.044 * s, 0.233, 0.110, 0.015),
                (0.076 * s, 0.220, 0.095, 0.008),
            ], WHISKERS, 6)


def add_striker_hair(mb):
    """Dynamic swept athletic hair + sports headband."""
    # Skullcap base
    mb.oval(0.0, -0.070, 0.276, 0.276, 0.196, 0.252, mb.shade(HAIR, 0.84), n=16, m=9)
    mb.lathe([
        (0.325, 0.276, 0.236, 0.0),
        (0.405, 0.268, 0.230, 0.0),
        (0.480, 0.222, 0.189, 0.0),
        (0.532, 0.124, 0.102, 0.0),
    ], HAIR, 20)
    for s in (-1, 1):
        mb.oval(0.244 * s, 0.064, 0.304, 0.042, 0.066, 0.115, HAIR, tilt_y=0.14 * s)

    # Sports headband wrapped cleanly 360° around forehead & back skullcap
    mb.lathe([
        (0.308, 0.286, 0.264, -0.014),
        (0.352, 0.287, 0.267, -0.014),
    ], TRIM, 24)
    mb.lathe([
        (0.326, 0.290, 0.270, -0.014),
        (0.335, 0.290, 0.270, -0.014),
    ], KNIT, 24)

    # Swept spiky/layered athletic hair emerging above headband + back fade locks
    for i in range(9):
        x = (i - 4) * 0.052
        y = 0.215 - 1.15 * x * x
        mb.oval(x, y - 0.03, 0.425 + 0.014 * sin(i * 1.3), 0.064, 0.060, 0.115, HAIR, tilt_y=0.32 + 0.05 * (i % 2))
    for i in range(7):
        a = -0.7 + i * 0.23
        mb.strand([
            (0.18 * sin(a), 0.15 * cos(a), 0.41, 0.048),
            (0.14 * sin(a) + 0.03, 0.02 * cos(a), 0.515, 0.058),
            (0.08 * sin(a) + 0.04, -0.14, 0.495, 0.042),
        ], mb.shade(HAIR, 0.90 + 0.04 * (i % 3)), 7)
    for j in range(9):
        t = (j - 4) * 0.28
        mb.oval(0.245 * sin(t), -0.225 * cos(t), 0.235, 0.048, 0.046, 0.075, mb.shade(HAIR, 0.88 + 0.03 * (j % 3)), n=8, m=5)
    mb.oval(0.02, -0.02, 0.515, 0.18, 0.17, 0.085, HAIR)


def add_keeper_hair(mb):
    """Short textured curly athletic fade."""
    mb.oval(0.0, -0.072, 0.278, 0.274, 0.195, 0.248, mb.shade(HAIR, 0.85), n=16, m=9)
    mb.lathe([
        (0.332, 0.272, 0.232, 0.0),
        (0.412, 0.264, 0.226, 0.0),
        (0.486, 0.215, 0.182, 0.0),
        (0.532, 0.116, 0.098, 0.0),
    ], HAIR, 20)
    for s in (-1, 1):
        # Tapered fade sideburns
        mb.oval(0.240 * s, 0.070, 0.292, 0.036, 0.058, 0.102, mb.shade(HAIR, 0.82), tilt_y=0.14 * s)
    # Crown curl clusters
    for i in range(16):
        a = tau * i / 16
        r_x = 0.215 * cos(a)
        r_y = 0.175 * sin(a)
        mb.oval(r_x, r_y, 0.410 + 0.015 * sin(i * 5), 0.072, 0.068, 0.065, mb.shade(HAIR, 0.92 + 0.05 * cos(i * 3)), n=8, m=5)
    for i in range(10):
        a = tau * i / 10
        mb.oval(0.115 * cos(a), 0.095 * sin(a), 0.495, 0.076, 0.072, 0.062, HAIR, n=8, m=5)
    mb.oval(0.0, 0.0, 0.525, 0.135, 0.125, 0.055, mb.shade(HAIR, 1.03))


def build_striker_parts(coll):
    """Creates all modular parts for the Outfield Footballer (#9)."""
    parts = {}
    mb = MeshBuilder()

    # 1. Chest (Jersey #9)
    mb.lathe([
        (-0.032, 0.184, 0.138, 0.0),
        (0.055, 0.186, 0.141, 0.0),
        (0.255, 0.193, 0.146, 0.0),
        (0.390, 0.215, 0.139, 0.0),
        (0.458, 0.189, 0.121, 0.0),
        (0.498, 0.098, 0.092, 0.0),
    ], COAT, 20)
    # Neck
    mb.lathe([
        (0.462, 0.085, 0.080, 0.0),
        (0.567, 0.074, 0.073, 0.0),
    ], SKIN, 16)
    # Tucked waist band + cohesive shorts pelvis bridge
    mb.lathe([
        (-0.062, 0.178, 0.128, 0.0),
        (-0.015, 0.194, 0.142, 0.0),
        (0.032, 0.192, 0.144, 0.0),
    ], PANTS, 20)
    mb.band(0.024, 0.193, 0.145, 0.012, mb.shade(PANTS, 0.85), n=20)
    # Shorts drawstring accent
    for s in (-1, 1):
        mb.strand([
            (s * 0.010, 0.148, 0.016, 0.004),
            (s * 0.016, 0.150, -0.018, 0.004),
        ], TRIM, 5)
    # Crisp V-neck collar
    mb.band(0.472, 0.116, 0.105, 0.022, TRIM, n=20)
    for s in (-1, 1):
        mb.strand([
            (s * 0.092, 0.082, 0.486, 0.014),
            (s * 0.064, 0.118, 0.448, 0.014),
            (0.0, 0.142, 0.396, 0.014),
        ], TRIM, 6)
        # Shoulder-to-hem athletic side piping
        mb.strand([
            (s * 0.172, 0.010, 0.455, 0.012),
            (s * 0.195, 0.010, 0.320, 0.012),
            (s * 0.182, 0.010, 0.025, 0.012),
        ], TRIM, 6)
    # Chest sash / twin subtle front stripe + club crest shield
    mb.strand([
        (-0.132, 0.112, 0.405, 0.016),
        (-0.026, 0.146, 0.255, 0.016),
        (0.095, 0.123, 0.055, 0.016),
    ], mb.shade(COAT, 0.80), 6)
    # Club crest badge on left chest (+X is character's left)
    mb.oval(0.088, 0.133, 0.335, 0.034, 0.013, 0.040, TRIM)
    mb.oval(0.088, 0.139, 0.335, 0.024, 0.010, 0.029, KNIT)
    # Back jersey number "9"
    mb.draw_number("9", 0.255, 1.05, TRIM)
    parts["Chest"] = mb.build_mesh("Striker_Chest", coll)

    # 2. Head
    build_head_base(mb, jaw_width=0.142, cheek_width=0.218, brow_tilt=-0.12, smile=True, stubble=False)
    add_striker_hair(mb)
    parts["Head"] = mb.build_mesh("Striker_Head", coll)

    # 3. Upper Arms (short jersey sleeves + shoulder stripes + captain's armband on left)
    for s in (-1, 1):
        side_name = "Arm_L" if s > 0 else "Arm_R"
        mb.lathe([
            (0.054, 0.040, 0.046, 0.0),
            (0.036, 0.064, 0.072, 0.0),
            (-0.030, 0.082, 0.088, 0.0),
            (-0.110, 0.074, 0.083, 0.0),
            (-0.185, 0.071, 0.076, 0.0),
        ], COAT, 16)
        # Sleeve cuff trim
        mb.band(-0.190, 0.073, 0.078, 0.024, TRIM, n=16)
        # Shoulder twin stripe (tucked cleanly inside shoulder cap)
        mb.strand([
            (s * 0.024, 0.016, 0.032, 0.006),
            (s * 0.064, 0.016, -0.005, 0.006),
            (s * 0.072, 0.016, -0.165, 0.006),
        ], TRIM, 6)
        mb.strand([
            (s * 0.024, -0.016, 0.032, 0.006),
            (s * 0.064, -0.016, -0.005, 0.006),
            (s * 0.072, -0.016, -0.165, 0.006),
        ], TRIM, 6)
        # Exposed bicep down to elbow
        mb.lathe([
            (-0.182, 0.063, 0.068, 0.0),
            (-0.282, 0.060, 0.065, 0.0),
        ], SKIN, 14)
        # Captain's armband on left arm (s > 0)
        if s > 0:
            mb.band(-0.252, 0.066, 0.071, 0.045, KNIT, n=16)
            mb.band(-0.233, 0.068, 0.073, 0.010, TRIM, n=16)
        parts[side_name] = mb.build_mesh(f"Striker_{side_name}", coll)

    # 4. Forearms + Athletic Wristbands + Hands
    for s in (-1, 1):
        side_name = "Hand_L" if s > 0 else "Hand_R"
        mb.lathe([
            (0.015, 0.056, 0.061, 0.0),
            (-0.098, 0.062, 0.071, 0.0),
            (-0.233, 0.044, 0.051, 0.0),
        ], SKIN, 14)
        # Athletic wrist sweatband
        mb.band(-0.236, 0.049, 0.055, 0.042, TRIM if s > 0 else KNIT, n=14)
        # Palm & thumb (thumb on forward +Y, inner -s side)
        mb.oval(0.0, 0.0, -0.281, 0.050, 0.059, 0.080, SKIN, n=10, m=6)
        mb.oval(-s * 0.032, 0.043, -0.267, 0.026, 0.032, 0.046, SKIN, n=8, m=5)
        parts[side_name] = mb.build_mesh(f"Striker_{side_name}", coll)

    # 5. Thighs (Football shorts with side stripe + bare athletic thighs)
    for s in (-1, 1):
        side_name = "Thigh_L" if s > 0 else "Thigh_R"
        mb.lathe([
            (0.072, 0.106, 0.128, 0.0),
            (-0.055, 0.106, 0.124, 0.0),
            (-0.228, 0.108, 0.122, 0.0),
        ], PANTS, 18)
        # Shorts hem trim
        mb.band(-0.232, 0.110, 0.124, 0.024, TRIM, n=18)
        # Outer side stripe on shorts
        mb.strand([
            (s * 0.105, 0.0, 0.055, 0.011),
            (s * 0.106, 0.0, -0.090, 0.011),
            (s * 0.108, 0.0, -0.215, 0.011),
        ], TRIM, 6)
        # Bare thigh + knee
        mb.lathe([
            (-0.210, 0.092, 0.098, 0.0),
            (-0.378, 0.088, 0.089, 0.0),
        ], SKIN, 16)
        parts[side_name] = mb.build_mesh(f"Striker_{side_name}", coll)

    # 6. Calves (Hooped football socks + shin guards + studded cleats)
    for s in (-1, 1):
        side_name = "Calf_L" if s > 0 else "Calf_R"
        # Upper knee skin
        mb.lathe([
            (0.036, 0.086, 0.086, 0.0),
            (-0.045, 0.090, 0.086, 0.0),
        ], SKIN, 16)
        # Knee-high football sock (cleanly wraps calf with zero skin clipping!)
        mb.lathe([
            (-0.022, 0.098, 0.096, 0.0),
            (-0.120, 0.102, 0.096, 0.0),
            (-0.315, 0.088, 0.086, 0.0),
            (-0.365, 0.084, 0.082, 0.0),
        ], COAT, 18)
        # Folded sock cuff + double hoop bands
        mb.band(-0.052, 0.104, 0.102, 0.032, TRIM, n=18)
        mb.band(-0.084, 0.103, 0.101, 0.015, TRIM, n=18)
        mb.band(-0.112, 0.105, 0.101, 0.015, TRIM, n=18)
        # Subtle shin-guard ridge under front of sock (+Y)
        mb.oval(0.0, 0.078, -0.175, 0.054, 0.024, 0.095, mb.shade(COAT, 1.04), n=10, m=6)
        # Sleek football cleat (boot)
        mb.oval(0.0, 0.062, -0.368, 0.088, 0.156, 0.058, INK, n=14, m=8)
        # Contrasting heel counter
        mb.oval(0.0, -0.048, -0.362, 0.082, 0.052, 0.054, TRIM, n=12, m=6)
        # Side boot stripes
        for side_boot in (-1, 1):
            mb.strand([
                (side_boot * 0.082, 0.005, -0.348, 0.008),
                (side_boot * 0.084, 0.065, -0.376, 0.008),
            ], TRIM, 6)
        # Laces across instep
        for j in range(3):
            mb.strand([
                (-0.042, 0.082 + j * 0.024, -0.312 - j * 0.011, 0.006),
                (0.042, 0.082 + j * 0.024, -0.312 - j * 0.011, 0.006),
            ], TRIM, 5)
        # Cleat sole plate
        mb.oval(0.0, 0.064, -0.405, 0.091, 0.160, 0.018, TRIM, n=14, m=5)
        # Molded cleat studs on sole
        for sx in (-0.046, 0.046):
            for sy in (-0.035, 0.075, 0.145):
                mb.lathe([
                    (-0.412, 0.016, 0.016, sy, sx),
                    (-0.432, 0.011, 0.011, sy, sx),
                ], INK, 6)
        parts[side_name] = mb.build_mesh(f"Striker_{side_name}", coll)

    return parts


def build_keeper_parts(coll):
    """Creates all modular parts for the Goalkeeper (#1)."""
    parts = {}
    mb = MeshBuilder()

    # 1. Chest (Padded Goalkeeper Jersey #1)
    mb.lathe([
        (-0.032, 0.192, 0.142, 0.0),
        (0.055, 0.196, 0.144, 0.0),
        (0.255, 0.200, 0.148, 0.0),
        (0.390, 0.222, 0.142, 0.0),
        (0.458, 0.194, 0.124, 0.0),
        (0.498, 0.104, 0.096, 0.0),
    ], COAT, 20)
    # Neck + high mock-neck collar
    mb.lathe([
        (0.462, 0.088, 0.082, 0.0),
        (0.567, 0.076, 0.074, 0.0),
    ], SKIN, 16)
    mb.band(0.474, 0.114, 0.104, 0.042, mb.shade(COAT, 0.78), n=20)
    mb.band(0.506, 0.112, 0.102, 0.012, TRIM, n=20)
    # Tucked waist band + cohesive shorts pelvis bridge
    mb.lathe([
        (-0.062, 0.184, 0.132, 0.0),
        (-0.015, 0.200, 0.146, 0.0),
        (0.032, 0.198, 0.147, 0.0),
    ], PANTS, 20)
    mb.band(0.024, 0.199, 0.148, 0.012, mb.shade(PANTS, 0.85), n=20)
    # Geometric chevron pattern on front chest
    for z_ch, col in [(0.345, mb.shade(COAT, 0.78)), (0.285, TRIM), (0.225, mb.shade(COAT, 0.78))]:
        mb.strand([
            (-0.145, 0.108, z_ch + 0.045, 0.013),
            (0.0, 0.148, z_ch - 0.030, 0.014),
            (0.145, 0.108, z_ch + 0.045, 0.013),
        ], col, 6)
    # Club crest on left chest
    mb.oval(0.094, 0.135, 0.365, 0.032, 0.012, 0.038, TRIM)
    mb.oval(0.094, 0.140, 0.365, 0.022, 0.009, 0.027, PANTS)
    # Back jersey number "1"
    mb.draw_number("1", 0.255, 1.05, TRIM)
    parts["Chest"] = mb.build_mesh("Keeper_Chest", coll)

    # 2. Head
    build_head_base(mb, jaw_width=0.168, cheek_width=0.232, brow_tilt=-0.16, smile=False, stubble=True)
    add_keeper_hair(mb)
    parts["Head"] = mb.build_mesh("Keeper_Head", coll)

    # 3. Long-Sleeve Padded Upper Arms
    for s in (-1, 1):
        side_name = "Arm_L" if s > 0 else "Arm_R"
        mb.lathe([
            (0.054, 0.042, 0.048, 0.0),
            (0.036, 0.068, 0.075, 0.0),
            (-0.030, 0.088, 0.092, 0.0),
            (-0.120, 0.080, 0.086, 0.0),
            (-0.280, 0.072, 0.076, 0.0),
        ], COAT, 16)
        # Shoulder pad contour + trim piping
        mb.oval(s * 0.062, 0.0, -0.025, 0.036, 0.066, 0.068, mb.shade(COAT, 0.80), n=10, m=6)
        mb.strand([
            (s * 0.012, 0.0, 0.055, 0.009),
            (s * 0.068, 0.0, -0.005, 0.009),
            (s * 0.076, 0.0, -0.265, 0.009),
        ], TRIM, 6)
        # Quilted elbow pads
        for z_pad in (-0.210, -0.250):
            mb.oval(s * 0.045, -0.045, z_pad, 0.042, 0.038, 0.024, mb.shade(COAT, 0.72), n=10, m=5)
        parts[side_name] = mb.build_mesh(f"Keeper_{side_name}", coll)

    # 4. Padded Forearms + Chunky Goalkeeper Gloves!
    for s in (-1, 1):
        side_name = "Hand_L" if s > 0 else "Hand_R"
        # Long sleeve forearm
        mb.lathe([
            (0.015, 0.066, 0.070, 0.0),
            (-0.095, 0.068, 0.074, 0.0),
            (-0.185, 0.056, 0.060, 0.0),
        ], COAT, 14)
        # Ribbed forearm pads on outer (-Y / side) face
        for k in range(3):
            mb.oval(s * 0.052, -0.015, -0.035 - k * 0.045, 0.026, 0.046, 0.018, mb.shade(COAT, 0.72), n=8, m=5)
        # Wide Velcro wrist cuff strap of goalkeeper glove
        mb.band(-0.228, 0.062, 0.066, 0.056, TRIM, n=16)
        mb.band(-0.208, 0.065, 0.069, 0.018, PANTS, n=16)
        # Chunky padded goalkeeper glove backhand (COAT) + thick latex palm (KNIT)
        mb.oval(s * 0.008, -0.008, -0.285, 0.058, 0.058, 0.088, COAT, n=12, m=7)
        mb.oval(-s * 0.008, 0.018, -0.285, 0.056, 0.054, 0.086, KNIT, n=12, m=7)
        # Knuckle flex bar across glove back
        mb.strand([
            (-0.042, -0.060, -0.268, 0.011),
            (0.042, -0.060, -0.268, 0.011),
        ], TRIM, 6)
        # Finger ridge cuff at fingertips
        mb.oval(0.0, 0.006, -0.354, 0.044, 0.040, 0.020, KNIT, n=10, m=5)
        # Padded keeper thumb
        mb.oval(-s * 0.042, 0.046, -0.266, 0.032, 0.036, 0.052, KNIT, n=10, m=6)
        parts[side_name] = mb.build_mesh(f"Keeper_{side_name}", coll)

    # 5. Thighs (Padded Keeper Shorts + legs)
    for s in (-1, 1):
        side_name = "Thigh_L" if s > 0 else "Thigh_R"
        mb.lathe([
            (0.072, 0.108, 0.130, 0.0),
            (-0.055, 0.108, 0.126, 0.0),
            (-0.232, 0.110, 0.124, 0.0),
        ], PANTS, 18)
        # Hip padding panels on outer shorts
        for k in range(3):
            mb.oval(s * 0.102, 0.0, -0.025 - k * 0.055, 0.022, 0.072, 0.022, mb.shade(PANTS, 0.74), n=10, m=5)
        mb.band(-0.236, 0.112, 0.126, 0.024, TRIM, n=18)
        mb.lathe([
            (-0.212, 0.094, 0.100, 0.0),
            (-0.378, 0.090, 0.091, 0.0),
        ], SKIN, 16)
        parts[side_name] = mb.build_mesh(f"Keeper_{side_name}", coll)

    # 6. Calves (Keeper knee-high socks + cleats)
    for s in (-1, 1):
        side_name = "Calf_L" if s > 0 else "Calf_R"
        mb.lathe([
            (0.036, 0.088, 0.088, 0.0),
            (-0.045, 0.092, 0.088, 0.0),
        ], SKIN, 16)
        mb.lathe([
            (-0.022, 0.100, 0.098, 0.0),
            (-0.120, 0.104, 0.098, 0.0),
            (-0.315, 0.090, 0.088, 0.0),
            (-0.365, 0.086, 0.084, 0.0),
        ], PANTS, 18)
        mb.band(-0.054, 0.106, 0.104, 0.034, COAT, n=18)
        mb.band(-0.068, 0.108, 0.106, 0.012, TRIM, n=18)
        mb.oval(0.0, 0.080, -0.175, 0.055, 0.024, 0.095, mb.shade(PANTS, 1.05), n=10, m=6)
        # Keeper cleats
        mb.oval(0.0, 0.062, -0.368, 0.090, 0.158, 0.058, COAT, n=14, m=8)
        mb.oval(0.0, -0.048, -0.362, 0.084, 0.052, 0.054, INK, n=12, m=6)
        for j in range(3):
            mb.strand([
                (-0.042, 0.082 + j * 0.024, -0.312 - j * 0.011, 0.006),
                (0.042, 0.082 + j * 0.024, -0.312 - j * 0.011, 0.006),
            ], TRIM, 5)
        mb.oval(0.0, 0.064, -0.405, 0.093, 0.162, 0.018, INK, n=14, m=5)
        for sx in (-0.046, 0.046):
            for sy in (-0.035, 0.075, 0.145):
                mb.lathe([
                    (-0.412, 0.016, 0.016, sy, sx),
                    (-0.432, 0.011, 0.011, sy, sx),
                ], TRIM, 6)
        parts[side_name] = mb.build_mesh(f"Keeper_{side_name}", coll)

    return parts


def build_football_prop(coll, radius=0.13):
    """Truncated-icosahedron soccer ball matching WorldBuilder's Football.res style."""
    mb = MeshBuilder()
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=radius)

    def split(a, b):
        return tuple(a.co.lerp(b.co, 1.0 / 3.0))

    for face in bm.faces:
        ring = []
        for edge in face.loops:
            a = edge.vert
            b = edge.link_loop_next.vert
            ring.extend([split(a, b), split(b, a)])
        offset = len(mb.verts)
        mb.verts.extend(ring)
        mb.faces.append(tuple(offset + i for i in range(6)))
        mb.colors.append(BALL_WHITE)
    for v in bm.verts:
        axis = v.co.normalized()
        u = axis.orthogonal().normalized()
        w = axis.cross(u)
        ring = [split(v, e.other_vert(v)) for e in v.link_edges]
        ring.sort(key=lambda p: math.atan2(w.dot(Vector(p)), u.dot(Vector(p))))
        offset = len(mb.verts)
        mb.verts.extend(ring)
        mb.faces.append(tuple(offset + i for i in range(5)))
        mb.colors.append(BALL_DARK)
    bm.free()
    return mb.build_mesh("MatchFootball", coll)


def assemble_rig(name, parts, x_offset, coll, pose_kind="idle"):
    """Parents parts using exact resident.gd anatomical pivot offsets."""
    hips = bpy.data.objects.new(f"{name}_Hips", None)
    coll.objects.link(hips)
    hips.location = (x_offset, 0.0, 0.798)

    chest = parts["Chest"]
    chest.parent = hips
    chest.location = (0.0, 0.0, 0.0)

    head = parts["Head"]
    head.parent = chest
    head.location = (0.0, 0.0, 0.542)
    head.scale = (1.13, 1.13, 1.13)

    for s, suffix in ((1, "L"), (-1, "R")):
        arm = parts[f"Arm_{suffix}"]
        arm.parent = chest
        arm.location = (0.212 * s, 0.0, 0.424)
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

    if pose_kind == "striker_action":
        # Dynamic ready-to-kick / ball-control pose
        chest.rotation_euler = (radians(-6), radians(4), radians(-10))
        head.rotation_euler = (radians(4), 0.0, radians(10))
        parts["Thigh_L"].rotation_euler = (radians(20), 0.0, 0.0)
        parts["Calf_L"].rotation_euler = (radians(-18), 0.0, 0.0)
        parts["Thigh_R"].rotation_euler = (radians(-22), 0.0, radians(-4))
        parts["Calf_R"].rotation_euler = (radians(-38), 0.0, 0.0)
        parts["Arm_L"].rotation_euler = (radians(-18), radians(-18), 0.0)
        parts["Hand_L"].rotation_euler = (radians(28), 0.0, 0.0)
        parts["Arm_R"].rotation_euler = (radians(24), radians(16), 0.0)
        parts["Hand_R"].rotation_euler = (radians(34), 0.0, 0.0)
        hips.location.z = 0.785
    elif pose_kind == "keeper_ready":
        # Athletic crouched goalkeeper ready stance
        hips.location.z = 0.735
        chest.rotation_euler = (radians(14), 0.0, 0.0)
        head.rotation_euler = (radians(-10), 0.0, 0.0)
        parts["Thigh_L"].rotation_euler = (radians(28), radians(-8), radians(8))
        parts["Calf_L"].rotation_euler = (radians(-48), 0.0, 0.0)
        parts["Thigh_R"].rotation_euler = (radians(28), radians(8), radians(-8))
        parts["Calf_R"].rotation_euler = (radians(-48), 0.0, 0.0)
        parts["Arm_L"].rotation_euler = (radians(32), radians(-26), radians(12))
        parts["Hand_L"].rotation_euler = (radians(52), 0.0, radians(-14))
        parts["Arm_R"].rotation_euler = (radians(32), radians(26), radians(-12))
        parts["Hand_R"].rotation_euler = (radians(52), 0.0, radians(14))

    return hips


def hex_to_linear(h):
    return tuple((int(h[k:k + 2], 16) / 255.0) ** 2.2 for k in (0, 2, 4))


def apply_preview_materials(parts, pal_hex, prefix):
    """Converts Wardrobe vertex-color codes into preview Principled materials for Blender viewing."""
    pal = {k: hex_to_linear(v) for k, v in pal_hex.items()}
    mats = {}
    for obj in parts.values():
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


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene

    # Build clean modular collections
    striker_coll = bpy.data.collections.new("Striker")
    keeper_coll = bpy.data.collections.new("Keeper")
    props_coll = bpy.data.collections.new("Props")
    for c in (striker_coll, keeper_coll, props_coll):
        scene.collection.children.link(c)

    striker_parts = build_striker_parts(striker_coll)
    keeper_parts = build_keeper_parts(keeper_coll)
    ball = build_football_prop(props_coll, radius=0.13)
    ball.location = (-0.28, 0.24, 0.13)

    # First export clean Wardrobe-vertex-color GLB at neutral idle (ready for Godot / wardrobe.gdshader)
    assemble_rig("Striker", striker_parts, -0.45, striker_coll, pose_kind="idle")
    assemble_rig("Keeper", keeper_parts, 0.45, keeper_coll, pose_kind="idle")

    bpy.ops.export_scene.gltf(
        filepath=str(HERE / "FootballPlayers.glb"),
        export_format="GLB",
        export_yup=True,
        export_vertex_color="ACTIVE",
        export_apply=False,
    )

    # Now apply readable Blender preview materials for saving the .blend
    apply_preview_materials(striker_parts, PALETTES["Striker"], "Striker")
    apply_preview_materials(keeper_parts, PALETTES["Keeper"], "Keeper")
    apply_preview_materials({"Ball": ball}, PALETTES["Striker"], "Ball")

    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            space = area.spaces.active
            space.shading.color_type = "MATERIAL"
            space.overlay.show_overlays = False

    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "FootballPlayers.blend"), compress=True)
    print("Saved FootballPlayers.blend and FootballPlayers.glb")


if __name__ == "__main__":
    main()
