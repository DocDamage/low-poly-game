"""Build WorldBuilder-compatible American Football Referees, Equipment, and Stadium Concessions.

Generates:
  - Referees (3): Head Referee (white cap, whistle, yellow flag), Line Judge
    (black cap, beanbag, throwing flag), Chain Crew Official (orange vest + down box).
  - Equipment: Goalpost, 2-pad Tackling Sled, Blocking Dummy + Cones, Sideline Bench,
    Helmet & Ball Rack, Kicking Net, Endzone Pylons & Down/Chain Markers.
  - Stadium Concessions: Main Snack Booth (popcorn popper, pretzel rack, hot dog roller,
    soda taps, striped awning), Mobile Hot Dog Umbrella Cart, Hawker Vendor with
    chest tray, plus standalone Foam Finger, Popcorn Tub, Hot Dog, Pretzel, Nachos & Cup.

Outputs:
  - StadiumExtras.glb (Wardrobe vertex-color encoded for Godot)
  - StadiumExtras.blend (with readable Blender preview materials)

Run with:
  blender --background --factory-startup --python-exit-code 1 --python tools/blender/FootballPlayers/build_stadium_extras.py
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
LACE_WHITE = "f4efe4"
LEATHER = "7d4226"

# Semantic hex colors (encoded as literal vertex colors or palette slots)
REF_WHITE = "f1eee6"
REF_BLACK = "21222e"
FLAG_YELLOW = "f2c438"
BEANBAG_BLUE = "2d64b8"
SAFETY_ORANGE = "ea5c22"
STEEL_GREY = "7c8594"
STEEL_DARK = "393f4d"
TEAM_RED = "b8352e"
TEAM_GOLD = "e5b85c"
TEAM_NAVY = "1d2638"
TEAM_IVORY = "eae4d7"
GOAL_YELLOW = "eebc34"
GLASS_TINT = "b9d8e4"
POPCORN_GOLD = "f3d67a"
PRETZEL_BROWN = "b56c33"
BUN_TAN = "dba15c"
SAUSAGE_RED = "a83e2b"
MUSTARD_YELLOW = "ecc236"
CHEESE_GOLD = "f2a92c"
CHIP_TAN = "e3ba64"
WOOD_WARM = "8a5938"

PREVIEW_PAL = {
    SKIN: "edb18c",
    HAIR: "462e27",
    COAT: TEAM_RED,
    PANTS: REF_BLACK,
    TRIM: TEAM_GOLD,
    IRIS: "5684b5",
    KNIT: TEAM_NAVY,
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


def build_base_face(mb, smile=True, mustache=False, stubble=False):
    mb.lathe([
        (0.000, 0.064, 0.067, 0.035),
        (0.026, 0.152, 0.132, 0.033),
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
        x = s * 0.102
        mb.oval(x, 0.206, 0.202, 0.046, 0.024, 0.066, INK, tilt_y=s * 0.04, n=14, m=8)
        mb.oval(x, 0.226, 0.195, 0.033, 0.008, 0.048, IRIS, tilt_y=s * 0.04, n=12)
        mb.oval(x, 0.234, 0.203, 0.021, 0.005, 0.036, INK)
        mb.oval(x - 0.012, 0.241, 0.226, 0.012, 0.003, 0.013, EYE_WHITE)
        mb.oval(x + 0.015, 0.236, 0.177, 0.006, 0.003, 0.006, EYE_GLINT, n=6, m=4)
        mb.strand([(s * 0.048, 0.216, 0.278, 0.008), (s * 0.090, 0.211, 0.294, 0.014), (s * 0.138, 0.188, 0.289, 0.011)], mb.shade(HAIR, 0.74), 6)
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


def add_cap(mb, cap_col, brim_col, band_col=None, emblem_col=None):
    mb.oval(0.0, -0.070, 0.275, 0.272, 0.194, 0.248, HAIR, n=16, m=9)
    for s in (-1, 1):
        mb.oval(s * 0.240, 0.064, 0.290, 0.038, 0.062, 0.105, HAIR, tilt_y=0.14 * s)
    mb.lathe([(0.320, 0.298, 0.258, 0.0), (0.455, 0.278, 0.248, 0.0), (0.562, 0.205, 0.175, 0.0), (0.578, 0.140, 0.125, 0.0)], cap_col, 22)
    if band_col:
        mb.band(0.325, 0.302, 0.262, 0.028, band_col, n=22)
    mb.oval(0.0, 0.228, 0.326, 0.236, 0.175, 0.022, brim_col, n=20)
    if emblem_col:
        mb.oval(0.0, 0.272, 0.425, 0.040, 0.015, 0.040, emblem_col)


def build_referee(coll, role="head"):
    """Builds a Referee: 'head' (White Cap), 'umpire' (Black Cap + Flag), or 'chain' (Orange Vest + Down Box)."""
    parts = {}
    mb = MeshBuilder()
    tag = f"Ref_{role.capitalize()}"
    is_chain = (role == "chain")

    # 1. Chest (Zebra striped shirt OR safety orange chain-crew vest!)
    base_col = SAFETY_ORANGE if is_chain else REF_WHITE
    mb.lathe([
        (-0.025, 0.190, 0.140, 0.0),
        (0.065, 0.194, 0.144, 0.0),
        (0.255, 0.198, 0.148, 0.0),
        (0.390, 0.218, 0.142, 0.0),
        (0.458, 0.190, 0.122, 0.0),
        (0.498, 0.100, 0.092, 0.0),
    ], base_col, 20)
    mb.lathe([(0.462, 0.088, 0.082, 0.0), (0.567, 0.075, 0.073, 0.0)], SKIN, 16)
    mb.band(0.474, 0.118, 0.108, 0.028, REF_BLACK, n=20)

    if is_chain:
        # Reflective yellow/silver safety stripes on orange chain-crew vest
        for z_v in (0.14, 0.28):
            mb.band(z_v, 0.204, 0.152, 0.028, FLAG_YELLOW, n=20)
        for s in (-1, 1):
            mb.strand([(s * 0.095, 0.138, 0.440, 0.012), (s * 0.095, 0.154, 0.060, 0.012)], FLAG_YELLOW, 6)
    else:
        # Crisp vertical black referee stripes hugging front (+Y) & back (-Y) torso!
        for side_y in (-1, 1):
            for x_s in (-0.125, -0.055, 0.0, 0.055, 0.125):
                pts = []
                for z in (0.04, 0.16, 0.28, 0.40):
                    t = (z - 0.04) / 0.36
                    rx = 0.192 + 0.024 * t
                    ry = 0.142 + 0.004 * sin(t * pi)
                    u = min(0.92, abs(x_s) / rx)
                    y = side_y * (ry * math.sqrt(max(0.0, 1.0 - u * u)) + 0.004)
                    pts.append((x_s, y, z, 0.013))
                mb.strand(pts, REF_BLACK, 6)
        # Whistle lanyard around neck!
        mb.strand([(-0.078, 0.075, 0.482, 0.006), (-0.048, 0.152, 0.340, 0.006), (0.0, 0.162, 0.240, 0.006),
                   (0.048, 0.152, 0.340, 0.006), (0.078, 0.075, 0.482, 0.006)], REF_BLACK, 5)
        mb.oval(0.0, 0.168, 0.228, 0.016, 0.020, 0.013, STEEL_GREY, n=8, m=5)

    # Belt + Penalty Flag / Beanbag
    mb.lathe([(-0.062, 0.184, 0.132, 0.0), (-0.018, 0.196, 0.145, 0.0), (0.035, 0.194, 0.147, 0.0)], REF_BLACK, 20)
    mb.band(0.012, 0.200, 0.151, 0.028, REF_BLACK, n=20)
    mb.oval(0.0, 0.155, 0.026, 0.022, 0.010, 0.017, STEEL_GREY)
    if not is_chain:
        # Yellow penalty flag tucked at right hip (-X)
        mb.strand([(-0.188, 0.032, 0.018, 0.020), (-0.202, 0.038, -0.075, 0.026), (-0.208, 0.044, -0.155, 0.020)], FLAG_YELLOW, 7)
        if role == "umpire":
            # Blue beanbag tucked at left hip (+X)
            mb.oval(0.192, 0.028, -0.028, 0.024, 0.026, 0.034, BEANBAG_BLUE)
    parts["Chest"] = mb.build_mesh(f"{tag}_Chest", coll)

    # 2. Head + Cap
    build_base_face(mb, smile=(role != "umpire"), mustache=(role == "head"), stubble=(role == "umpire"))
    if role == "head":
        add_cap(mb, REF_WHITE, REF_BLACK, band_col=REF_BLACK, emblem_col=REF_BLACK)
    elif role == "umpire":
        add_cap(mb, REF_BLACK, REF_BLACK, band_col=REF_WHITE, emblem_col=REF_WHITE)
    else:
        add_cap(mb, REF_BLACK, SAFETY_ORANGE, band_col=FLAG_YELLOW)
    parts["Head"] = mb.build_mesh(f"{tag}_Head", coll)

    # 3. Arms & Hands (Striped sleeves for refs; short sleeves for chain crew)
    for s in (-1, 1):
        side = "Arm_L" if s > 0 else "Arm_R"
        if is_chain:
            mb.lathe([(0.054, 0.042, 0.048, 0.0), (0.036, 0.068, 0.074, 0.0), (-0.030, 0.084, 0.090, 0.0), (-0.175, 0.072, 0.078, 0.0)], SAFETY_ORANGE, 16)
            mb.lathe([(-0.172, 0.064, 0.068, 0.0), (-0.282, 0.062, 0.066, 0.0)], SKIN, 14)
        else:
            mb.lathe([(0.054, 0.042, 0.048, 0.0), (0.036, 0.068, 0.074, 0.0), (-0.030, 0.084, 0.090, 0.0),
                      (-0.185, 0.072, 0.078, 0.0), (-0.280, 0.068, 0.072, 0.0)], REF_WHITE, 16)
            for a_deg in (0, 90, 180, 270):
                ar = radians(a_deg)
                mb.strand([(0.075 * cos(ar), 0.082 * sin(ar), -0.02, 0.011),
                           (0.068 * cos(ar), 0.072 * sin(ar), -0.27, 0.011)], REF_BLACK, 6)
        parts[side] = mb.build_mesh(f"{tag}_{side}", coll)

        side_h = "Hand_L" if s > 0 else "Hand_R"
        if is_chain:
            mb.lathe([(0.015, 0.058, 0.062, 0.0), (-0.105, 0.062, 0.068, 0.0), (-0.232, 0.046, 0.052, 0.0)], SKIN, 14)
        else:
            mb.lathe([(0.015, 0.062, 0.066, 0.0), (-0.105, 0.064, 0.068, 0.0), (-0.205, 0.054, 0.058, 0.0)], REF_WHITE, 14)
            for a_deg in (0, 90, 180, 270):
                ar = radians(a_deg)
                mb.strand([(0.062 * cos(ar), 0.066 * sin(ar), 0.005, 0.010),
                           (0.053 * cos(ar), 0.057 * sin(ar), -0.202, 0.010)], REF_BLACK, 6)
            mb.band(-0.228, 0.056, 0.060, 0.026, REF_BLACK, n=14)
            if role == "umpire" and s > 0:
                mb.band(-0.242, 0.057, 0.061, 0.026, REF_WHITE, n=14)  # Down indicator band
        mb.oval(0.0, 0.0, -0.281, 0.050, 0.059, 0.080, SKIN, n=10, m=6)
        mb.oval(-s * 0.032, 0.043, -0.267, 0.026, 0.032, 0.046, SKIN, n=8, m=5)

        if role == "umpire" and s < 0:
            # Penalty flag held in right hand ready to throw!
            mb.strand([(0.0, 0.04, -0.28, 0.020), (0.01, 0.08, -0.35, 0.032), (-0.01, 0.12, -0.43, 0.022)], FLAG_YELLOW, 7)
        if is_chain and s < 0:
            # Official Sideline Down-Marker Pole (held cleanly outside shoulder & cap brim)
            mb.rod((0.0, 0.08, -0.52), (0.0, 0.08, 1.40), 0.024, STEEL_GREY, 8)
            mb.box(0.0, 0.08, 1.44, 0.26, 0.08, 0.36, REF_BLACK)
            mb.box(0.0, 0.08, 1.44, 0.22, 0.09, 0.30, SAFETY_ORANGE)
            for fy, serif_dir in ((0.08 + 0.05, 1.0), (0.08 - 0.05, -1.0)):
                mb.strand([(0.0, fy, 1.53, 0.013), (0.0, fy, 1.35, 0.013)], REF_WHITE, 5)
                mb.strand([(0.04 * serif_dir, fy, 1.49, 0.011), (0.0, fy, 1.53, 0.011)], REF_WHITE, 5)
                mb.strand([(-0.045, fy, 1.35, 0.011), (0.045, fy, 1.35, 0.011)], REF_WHITE, 5)
        parts[side_h] = mb.build_mesh(f"{tag}_{side_h}", coll)

    # 4. Black Referee Pants with White Side Stripe + Black Turf Shoes
    for s in (-1, 1):
        side = "Thigh_L" if s > 0 else "Thigh_R"
        mb.lathe([(0.072, 0.104, 0.122, 0.0), (-0.055, 0.104, 0.118, 0.0), (-0.220, 0.096, 0.106, 0.0), (-0.376, 0.090, 0.094, 0.0)], REF_BLACK, 16)
        if not is_chain:
            mb.strand([(s * 0.104, 0.0, 0.055, 0.009), (s * 0.092, 0.0, -0.365, 0.009)], REF_WHITE, 6)
        parts[side] = mb.build_mesh(f"{tag}_{side}", coll)

        side_c = "Calf_L" if s > 0 else "Calf_R"
        mb.lathe([(0.036, 0.090, 0.094, 0.0), (-0.140, 0.086, 0.088, 0.0), (-0.335, 0.080, 0.082, 0.0)], REF_BLACK, 16)
        if not is_chain:
            mb.strand([(s * 0.090, 0.0, 0.025, 0.008), (s * 0.082, 0.0, -0.315, 0.008)], REF_WHITE, 6)
        mb.oval(0.0, 0.060, -0.368, 0.088, 0.154, 0.056, REF_BLACK, n=14, m=8)
        mb.oval(0.0, 0.062, -0.405, 0.092, 0.158, 0.020, STEEL_DARK, n=14, m=5)
        for j in range(3):
            mb.strand([(-0.040, 0.084 + j * 0.022, -0.315 - j * 0.010, 0.005), (0.040, 0.084 + j * 0.022, -0.315 - j * 0.010, 0.005)], REF_WHITE, 5)
        parts[side_c] = mb.build_mesh(f"{tag}_{side_c}", coll)

    return parts


def build_equipment(coll):
    """Builds American football field & training equipment."""
    items = {}
    mb = MeshBuilder()

    # 1. Field Goalpost (Y-style yellow upright with padded base)
    # Main post (shifted back -Y=0.95 behind crossbar so ball clears)
    mb.rod((0.0, -0.85, 0.0), (0.0, -0.85, 2.25), 0.10, GOAL_YELLOW, 12)
    mb.band(0.0, 0.18, 0.18, 1.55, TEAM_RED, y_off=-0.85, n=12)  # Safety post pad!
    mb.strand([(0.0, -0.85, 2.22, 0.095), (0.0, -0.45, 2.48, 0.090), (0.0, 0.0, 2.55, 0.088)], GOAL_YELLOW, 10)
    # Crossbar
    mb.rod((-1.85, 0.0, 2.55), (1.85, 0.0, 2.55), 0.075, GOAL_YELLOW, 10)
    for s in (-1, 1):
        mb.rod((s * 1.85, 0.0, 2.55), (s * 1.85, 0.0, 5.20), 0.060, GOAL_YELLOW, 10)
        mb.oval(s * 1.85, 0.0, 5.22, 0.072, 0.072, 0.045, GOAL_YELLOW, n=8, m=4)
        # Orange wind ribbons on top of uprights
        mb.strand([(s * 1.85, 0.0, 5.24, 0.018), (s * 1.85 + 0.12, -0.08, 5.02, 0.022), (s * 1.85 + 0.22, -0.14, 4.78, 0.014)], SAFETY_ORANGE, 6)
    items["Goalpost"] = mb.build_mesh("Equip_Goalpost", coll)

    # 2. 2-Pad Tackling / Blocking Sled
    for s in (-1, 1):
        sx = s * 0.62
        # Ground runner skis
        mb.rod((sx, -0.85, 0.04), (sx, 0.85, 0.04), 0.040, STEEL_GREY, 8)
        mb.strand([(sx, 0.85, 0.04, 0.040), (sx, 1.02, 0.16, 0.036)], STEEL_GREY, 8)
        # Angled upright strut & coiled spring neck
        mb.rod((sx, -0.25, 0.05), (sx, 0.25, 0.82), 0.038, STEEL_DARK, 8)
        mb.rod((sx, 0.25, 0.82), (sx, 0.38, 1.05), 0.058, TEAM_GOLD, 10)
        # Heavy padded blocking shield dummy
        mb.box(sx, 0.42, 1.18, 0.44, 0.28, 0.88, TEAM_RED, tilt_x=radians(-14))
        mb.box(sx, 0.56, 1.18, 0.36, 0.04, 0.72, TEAM_NAVY, tilt_x=radians(-14))
    mb.rod((-0.70, -0.55, 0.05), (0.70, -0.55, 0.05), 0.040, STEEL_GREY, 8)
    mb.rod((-0.70, 0.45, 0.05), (0.70, 0.45, 0.05), 0.040, STEEL_GREY, 8)
    mb.box(0.0, -0.52, 0.10, 0.95, 0.38, 0.08, STEEL_DARK)  # Coach stand platform
    items["TacklingSled"] = mb.build_mesh("Equip_TacklingSled", coll)

    # 3. Blocking Dummy + Agility Cones
    mb.lathe([(0.0, 0.22, 0.22), (0.12, 0.24, 0.24), (1.18, 0.24, 0.24), (1.28, 0.20, 0.20)], TEAM_NAVY, 14)
    mb.band(0.62, 0.245, 0.245, 0.22, TEAM_GOLD, n=14)
    for s in (-1, 1):
        mb.strand([(s * 0.24, -0.05, 0.88, 0.018), (s * 0.28, 0.0, 0.72, 0.018), (s * 0.24, 0.05, 0.56, 0.018)], TEAM_RED, 6)
    items["Dummy"] = mb.build_mesh("Equip_BlockingDummy", coll)

    for i, (cx, cy) in enumerate([(-0.45, -0.25), (0.45, -0.25), (-0.45, 0.25), (0.45, 0.25)]):
        mb.box(cx, cy, 0.02, 0.24, 0.24, 0.04, SAFETY_ORANGE)
        mb.cone(cx, cy, 0.04, 0.095, 0.022, 0.34, SAFETY_ORANGE, n=10)
        mb.cone(cx, cy, 0.16, 0.072, 0.055, 0.08, REF_WHITE, n=10)
    items["Cones"] = mb.build_mesh("Equip_AgilityCones", coll)

    # 4. Sideline Aluminum Bench
    mb.box(0.0, 0.0, 0.45, 2.35, 0.42, 0.07, STEEL_GREY)
    mb.box(0.0, 0.0, 0.45, 2.20, 0.43, 0.03, TEAM_RED)
    for sx in (-0.95, 0.0, 0.95):
        mb.box(sx, 0.0, 0.22, 0.08, 0.38, 0.42, STEEL_DARK)
    items["Bench"] = mb.build_mesh("Equip_SidelineBench", coll)

    # 5. Rolling Helmet & Ball Cart
    mb.box(0.0, 0.0, 0.14, 1.15, 0.55, 0.06, STEEL_DARK)
    for sx in (-0.48, 0.48):
        for sy in (-0.22, 0.22):
            mb.oval(sx, sy, 0.06, 0.05, 0.06, 0.06, INK, n=8, m=5)
            mb.rod((sx, sy, 0.14), (sx, sy, 1.12), 0.025, STEEL_GREY, 8)
    for z_shelf in (0.55, 1.05):
        mb.box(0.0, 0.0, z_shelf, 1.12, 0.52, 0.04, STEEL_GREY)
    # 3 Spare Team Helmets on top shelf!
    for hx in (-0.34, 0.0, 0.34):
        mb.oval(hx, 0.0, 1.21, 0.13, 0.15, 0.13, TEAM_IVORY, n=12, m=7)
        mb.strand([(hx, 0.12, 1.22, 0.015), (hx, 0.0, 1.35, 0.016), (hx, -0.12, 1.22, 0.015)], TEAM_RED, 5)
        mb.strand([(hx - 0.10, 0.12, 1.16, 0.008), (hx, 0.16, 1.16, 0.008), (hx + 0.10, 0.12, 1.16, 0.008)], TEAM_NAVY, 5)
    # 3 Footballs on middle shelf!
    for bx in (-0.32, 0.0, 0.32):
        mb.oval(bx, 0.0, 0.65, 0.13, 0.08, 0.08, LEATHER, n=10, m=6)
        mb.strand([(bx - 0.05, 0.0, 0.72, 0.006), (bx + 0.05, 0.0, 0.72, 0.006)], LACE_WHITE, 5)
    items["GearRack"] = mb.build_mesh("Equip_GearRack", coll)

    # 6. Endzone Corner Pylons (Pair) + First-Down Chain Stakes
    for px in (-0.28, 0.28):
        mb.box(px, 0.0, 0.24, 0.13, 0.13, 0.48, SAFETY_ORANGE)
    items["Pylons"] = mb.build_mesh("Equip_Pylons", coll)

    # 7. Kicking Practice Net
    for s in (-1, 1):
        mb.rod((s * 0.65, -0.45, 0.04), (s * 0.65, 0.45, 0.04), 0.030, INK, 8)
        mb.rod((s * 0.65, 0.0, 0.04), (s * 0.65, -0.18, 2.10), 0.030, INK, 8)
    mb.rod((-0.65, -0.18, 2.10), (0.65, -0.18, 2.10), 0.030, INK, 8)
    mb.rod((-0.65, 0.0, 0.10), (0.65, 0.0, 0.10), 0.025, INK, 8)
    # Crisp net mesh slats + target patch
    for nx in range(-4, 5):
        mb.rod((nx * 0.14, 0.0, 0.10), (nx * 0.14, -0.18, 2.10), 0.008, REF_WHITE, 5)
    for nz in range(1, 10):
        t = nz / 10.0
        mb.rod((-0.64, -0.18 * t, 0.10 + 2.0 * t), (0.64, -0.18 * t, 0.10 + 2.0 * t), 0.008, REF_WHITE, 5)
    mb.box(0.0, -0.10, 1.10, 0.55, 0.03, 0.72, TEAM_GOLD, tilt_x=radians(-5))
    items["KickingNet"] = mb.build_mesh("Equip_KickingNet", coll)

    return items


def build_food_props(mb, ox=0.0, oy=0.0, oz=0.0, include_foam_finger=True):
    """Adds detailed stadium snacks at offset (ox, oy, oz) or standalone."""
    # Hot dog in bun with wavy mustard
    mb.oval(ox, oy, oz + 0.032, 0.105, 0.046, 0.032, BUN_TAN, n=10, m=5)
    mb.oval(ox, oy, oz + 0.052, 0.118, 0.024, 0.022, SAUSAGE_RED, n=10, m=5)
    mb.strand([
        (ox - 0.085, oy - 0.01, oz + 0.072, 0.006), (ox - 0.04, oy + 0.012, oz + 0.074, 0.006),
        (ox, oy - 0.012, oz + 0.074, 0.006), (ox + 0.04, oy + 0.012, oz + 0.074, 0.006),
        (ox + 0.085, oy - 0.01, oz + 0.072, 0.006),
    ], MUSTARD_YELLOW, 5)


def build_concessions(coll):
    """Builds Stadium Snack Stand, Mobile Hot Dog Cart, Vendor Hawker, and Food Props."""
    out = {}
    mb = MeshBuilder()

    # ------------------------------------------------------------
    # 1. Main Stadium Concession Stand (Stand_Concessions)
    # ------------------------------------------------------------
    # Counter base (wooden/navy paneling + steel countertop)
    mb.box(0.0, 0.0, 0.48, 2.65, 1.05, 0.96, TEAM_NAVY)
    mb.box(0.0, 0.53, 0.48, 2.45, 0.03, 0.78, TEAM_RED)
    mb.box(0.0, 0.54, 0.88, 2.48, 0.04, 0.08, TEAM_GOLD)
    mb.box(0.0, 0.04, 0.99, 2.78, 1.22, 0.06, STEEL_GREY)  # Countertop + overhang
    # Corner support posts
    for sx in (-1.24, 1.24):
        for sy in (-0.44, 0.44):
            mb.rod((sx, sy, 0.99), (sx, sy, 2.38), 0.045, STEEL_DARK, 8)
    # Back wall & menu board
    mb.box(0.0, -0.45, 1.65, 2.56, 0.08, 1.35, TEAM_IVORY)
    mb.box(0.0, -0.39, 1.88, 1.85, 0.04, 0.52, INK)
    for my, mc in [(2.02, TEAM_GOLD), (1.88, REF_WHITE), (1.74, SAFETY_ORANGE)]:
        mb.box(-0.22, -0.36, my, 1.15, 0.02, 0.055, mc)
        mb.box(0.62, -0.36, my, 0.28, 0.02, 0.055, TEAM_GOLD)

    # Striped Stadium Canopy Awning!
    for i in range(9):
        ax = -1.28 + i * 0.32
        col = TEAM_RED if i % 2 == 0 else TEAM_IVORY
        mb.box(ax, 0.08, 2.48, 0.32, 1.48, 0.08, col, tilt_x=radians(16))
        mb.box(ax, 0.78, 2.26, 0.32, 0.05, 0.18, col)  # Scallop skirt
    # Top Marquee Header Sign
    mb.box(0.0, 0.62, 2.74, 2.15, 0.14, 0.36, TEAM_NAVY)
    mb.box(0.0, 0.68, 2.74, 2.02, 0.05, 0.26, TEAM_GOLD)
    mb.box(0.0, 0.71, 2.74, 1.86, 0.03, 0.18, TEAM_RED)

    # Counter Equipment (open-front display frames so popcorn, hot dogs & pretzels show clearly!):
    # Left: Popcorn Popper Machine (open-front red corner frame + glowing popcorn mound!)
    mb.box(-0.88, 0.12, 1.10, 0.44, 0.42, 0.16, TEAM_RED)
    for fx in (-1.07, -0.69):
        for fy in (-0.07, 0.31):
            mb.rod((fx, fy, 1.18), (fx, fy, 1.62), 0.016, TEAM_RED, 6)
    mb.box(-0.88, -0.07, 1.40, 0.38, 0.02, 0.42, GLASS_TINT)  # Back glass panel only
    mb.box(-0.88, 0.12, 1.65, 0.46, 0.44, 0.08, TEAM_RED)
    for px, py, pz in [(-0.95, 0.10, 1.24), (-0.81, 0.14, 1.25), (-0.88, 0.06, 1.28), (-0.88, 0.20, 1.23), (-0.88, 0.12, 1.32)]:
        mb.oval(px, py, pz, 0.095, 0.095, 0.075, POPCORN_GOLD, n=8, m=5)

    # Center: Hot Dog Roller Grill with 4 sizzling hot dogs & overhead sneeze hood!
    mb.box(-0.18, 0.18, 1.06, 0.56, 0.40, 0.08, STEEL_DARK)
    for hx in (-0.36, -0.24, -0.12, 0.0):
        mb.oval(hx, 0.18, 1.13, 0.036, 0.15, 0.036, SAUSAGE_RED, n=8, m=5)
    for fx in (-0.44, 0.08):
        mb.rod((fx, 0.02, 1.10), (fx, 0.02, 1.28), 0.012, STEEL_GREY, 6)
    mb.box(-0.18, 0.18, 1.29, 0.56, 0.38, 0.02, GLASS_TINT, tilt_x=radians(12))

    # Right-center: Open-front Pretzel Warmer + Golden Pretzels
    mb.box(0.42, -0.01, 1.18, 0.34, 0.04, 0.32, STEEL_GREY)
    mb.box(0.42, 0.14, 1.34, 0.34, 0.34, 0.03, STEEL_GREY)
    mb.rod((0.42, 0.04, 1.04), (0.42, 0.04, 1.32), 0.015, TEAM_GOLD, 6)
    for pz in (1.13, 1.25):
        mb.strand([(0.34, 0.14, pz, 0.018), (0.42, 0.18, pz + 0.045, 0.018), (0.50, 0.14, pz, 0.018),
                   (0.42, 0.10, pz - 0.035, 0.018), (0.34, 0.14, pz, 0.018)], PRETZEL_BROWN, 6)

    # Far Right: Soda Fountain Dispenser + Stacked Stadium Cups!
    mb.box(0.95, 0.04, 1.26, 0.46, 0.38, 0.48, STEEL_DARK)
    mb.box(0.95, 0.24, 1.38, 0.42, 0.04, 0.22, TEAM_RED)
    for tx in (0.82, 0.95, 1.08):
        mb.rod((tx, 0.26, 1.24), (tx, 0.26, 1.16), 0.016, STEEL_GREY, 6)
    for cx_cup in (0.68, 0.80):
        mb.cone(cx_cup, 0.46, 1.02, 0.035, 0.048, 0.15, TEAM_RED, n=10)
        mb.oval(cx_cup, 0.46, 1.17, 0.050, 0.050, 0.010, REF_WHITE, n=10, m=4)
    out["SnackStand"] = mb.build_mesh("Stand_Concessions", coll)

    # ------------------------------------------------------------
    # 2. Mobile Hot Dog Umbrella Cart (Stand_HotDogCart)
    # ------------------------------------------------------------
    mb.box(0.0, 0.0, 0.56, 1.35, 0.78, 0.68, STEEL_GREY)
    mb.box(0.0, 0.40, 0.56, 1.18, 0.03, 0.52, TEAM_RED)
    mb.box(0.0, 0.0, 0.92, 1.44, 0.86, 0.06, STEEL_DARK)
    for wx in (-0.52, 0.52):
        mb.oval(wx, 0.0, 0.22, 0.06, 0.22, 0.22, INK, n=14, m=6)
        mb.oval(wx, 0.0, 0.22, 0.07, 0.11, 0.11, STEEL_GREY, n=10, m=5)
    mb.rod((-0.82, -0.25, 0.85), (-0.82, 0.25, 0.85), 0.025, STEEL_DARK, 8)
    # Umbrella pole + striped dome
    mb.rod((0.0, -0.15, 0.92), (0.0, -0.15, 2.45), 0.030, STEEL_GREY, 8)
    for i in range(8):
        a0 = i * tau / 8
        a1 = (i + 1) * tau / 8
        col = TEAM_GOLD if i % 2 == 0 else TEAM_RED
        r_u = 1.05
        p0 = (0.0, -0.15, 2.52)
        p1 = (r_u * cos(a0), -0.15 + r_u * sin(a0), 2.15)
        p2 = (r_u * cos(a1), -0.15 + r_u * sin(a1), 2.15)
        mb.surface([[p0, p0], [p1, p2]], col, closed=False, caps=False)
    # Ketchup & Mustard squeeze bottles + giant display hot dog on cart!
    mb.cone(-0.42, 0.22, 0.95, 0.042, 0.042, 0.16, TEAM_RED, n=10)
    mb.cone(-0.42, 0.22, 1.11, 0.018, 0.005, 0.05, TEAM_RED, n=8)
    mb.cone(-0.30, 0.22, 0.95, 0.042, 0.042, 0.16, MUSTARD_YELLOW, n=10)
    mb.cone(-0.30, 0.22, 1.11, 0.018, 0.005, 0.05, MUSTARD_YELLOW, n=8)
    build_food_props(mb, ox=0.18, oy=0.12, oz=0.95)
    build_food_props(mb, ox=0.18, oy=-0.12, oz=0.95)
    out["HotDogCart"] = mb.build_mesh("Stand_HotDogCart", coll)

    # ------------------------------------------------------------
    # 3. Display Table with Close-up Concessions Props (Foam Finger, Popcorn, Pretzel, Nachos, Hot Dog, Cup)
    # ------------------------------------------------------------
    mb.box(0.0, 0.0, 0.72, 1.65, 0.65, 0.06, WOOD_WARM)
    for lx in (-0.72, 0.72):
        for ly in (-0.24, 0.24):
            mb.rod((lx, ly, 0.0), (lx, ly, 0.70), 0.032, STEEL_DARK, 8)
    # Giant Foam Finger (planted cleanly on tabletop Z=0.75!)
    mb.box(-0.56, 0.0, 0.86, 0.18, 0.06, 0.22, TEAM_RED)
    mb.box(-0.56, 0.0, 1.08, 0.07, 0.06, 0.24, TEAM_RED)
    mb.box(-0.44, 0.0, 0.90, 0.09, 0.06, 0.07, TEAM_RED, tilt_y=radians(-25))
    mb.strand([(-0.56, 0.038, 0.92, 0.012), (-0.56, 0.038, 0.80, 0.012)], TEAM_GOLD, 5)
    # Popcorn Bucket
    mb.cone(-0.26, 0.0, 0.75, 0.085, 0.115, 0.22, REF_WHITE, n=12)
    mb.cone(-0.26, 0.0, 0.80, 0.092, 0.105, 0.12, TEAM_RED, n=12)
    for px, py, pz in [(-0.30, 0.02, 0.98), (-0.22, -0.02, 0.99), (-0.26, 0.04, 1.01), (-0.26, -0.04, 0.97)]:
        mb.oval(px, py, pz, 0.048, 0.048, 0.042, POPCORN_GOLD, n=8, m=5)
    # Hot Dog
    build_food_props(mb, ox=0.02, oy=0.0, oz=0.75)
    # Soft Pretzel
    mb.strand([(0.24, -0.05, 0.77, 0.016), (0.30, 0.05, 0.78, 0.016), (0.36, -0.04, 0.77, 0.016),
               (0.30, -0.09, 0.77, 0.016), (0.24, -0.05, 0.77, 0.016)], PRETZEL_BROWN, 6)
    # Nachos Tray + Cheese + Chips
    mb.box(0.54, 0.0, 0.78, 0.20, 0.14, 0.05, REF_WHITE)
    mb.oval(0.54, 0.0, 0.81, 0.085, 0.055, 0.024, CHEESE_GOLD, n=10, m=5)
    for cx_n, cy_n, rot_n in [(0.50, 0.02, 0.4), (0.56, -0.02, -0.5), (0.58, 0.03, 0.8), (0.52, -0.03, -0.2)]:
        mb.box(cx_n, cy_n, 0.84, 0.055, 0.045, 0.010, CHIP_TAN, tilt_x=radians(28), tilt_z=rot_n)
    # Soda Cup + Straw
    mb.cone(0.74, 0.0, 0.75, 0.045, 0.060, 0.18, TEAM_RED, n=12)
    mb.oval(0.74, 0.0, 0.93, 0.064, 0.064, 0.012, REF_WHITE, n=12, m=4)
    mb.strand([(0.74, 0.0, 0.93, 0.007), (0.74, 0.0, 1.01, 0.007), (0.77, 0.03, 1.04, 0.007)], TEAM_GOLD, 5)
    out["SnackTable"] = mb.build_mesh("Stand_SnackDisplay", coll)

    return out


def build_vendor(coll):
    """Builds a cheerful Stadium Concession Hawker carrying a chest snack tray."""
    parts = {}
    mb = MeshBuilder()
    tag = "Vendor"

    # 1. Chest (White shirt + striped vendor apron + strapped chest tray!)
    mb.lathe([
        (-0.030, 0.194, 0.142, 0.0), (0.065, 0.198, 0.145, 0.0),
        (0.255, 0.196, 0.146, 0.0), (0.390, 0.214, 0.138, 0.0),
        (0.458, 0.188, 0.120, 0.0), (0.498, 0.098, 0.090, 0.0),
    ], REF_WHITE, 20)
    mb.lathe([(0.462, 0.088, 0.082, 0.0), (0.567, 0.075, 0.073, 0.0)], SKIN, 16)
    mb.band(0.474, 0.118, 0.106, 0.026, TEAM_RED, n=20)
    # Apron front panel + straps
    mb.box(0.0, 0.145, 0.175, 0.28, 0.035, 0.42, TEAM_RED)
    for sx in (-0.08, 0.0, 0.08):
        mb.box(sx, 0.162, 0.175, 0.024, 0.015, 0.40, REF_WHITE)
    # Neck straps for hawker tray
    for s in (-1, 1):
        mb.strand([(s * 0.11, 0.08, 0.47, 0.011), (s * 0.18, 0.18, 0.24, 0.011), (s * 0.22, 0.34, 0.05, 0.011)], TEAM_NAVY, 6)
    # Chest-mounted Stadium Hawker Tray with Hot Dogs, Popcorn & Soda!
    mb.box(0.0, 0.34, 0.04, 0.50, 0.28, 0.08, TEAM_GOLD)
    mb.box(0.0, 0.34, 0.08, 0.46, 0.24, 0.03, REF_WHITE)
    build_food_props(mb, ox=-0.12, oy=0.35, oz=0.09)
    mb.cone(0.06, 0.35, 0.09, 0.055, 0.072, 0.14, TEAM_RED, n=10)
    mb.oval(0.06, 0.35, 0.24, 0.062, 0.062, 0.040, POPCORN_GOLD, n=8, m=5)
    mb.cone(0.18, 0.33, 0.09, 0.038, 0.048, 0.14, TEAM_NAVY, n=10)
    parts["Chest"] = mb.build_mesh(f"{tag}_Chest", coll)

    # 2. Head + Classic Striped Vendor Cap!
    build_base_face(mb, smile=True)
    add_cap(mb, TEAM_RED, REF_WHITE, band_col=TEAM_GOLD, emblem_col=TEAM_GOLD)
    parts["Head"] = mb.build_mesh(f"{tag}_Head", coll)

    # 3. Arms & Hands
    for s in (-1, 1):
        side = "Arm_L" if s > 0 else "Arm_R"
        mb.lathe([(0.054, 0.042, 0.048, 0.0), (0.036, 0.068, 0.074, 0.0), (-0.030, 0.084, 0.090, 0.0), (-0.175, 0.072, 0.078, 0.0)], REF_WHITE, 16)
        mb.band(-0.178, 0.074, 0.080, 0.020, TEAM_RED, n=16)
        mb.lathe([(-0.172, 0.064, 0.068, 0.0), (-0.282, 0.062, 0.066, 0.0)], SKIN, 14)
        parts[side] = mb.build_mesh(f"{tag}_{side}", coll)

        side_h = "Hand_L" if s > 0 else "Hand_R"
        mb.lathe([(0.015, 0.058, 0.062, 0.0), (-0.105, 0.062, 0.068, 0.0), (-0.232, 0.046, 0.052, 0.0)], SKIN, 14)
        mb.oval(0.0, 0.0, -0.281, 0.050, 0.059, 0.080, SKIN, n=10, m=6)
        mb.oval(-s * 0.032, 0.043, -0.267, 0.026, 0.032, 0.046, SKIN, n=8, m=5)
        parts[side_h] = mb.build_mesh(f"{tag}_{side_h}", coll)

    # 4. Navy Slacks & Shoes
    for s in (-1, 1):
        side = "Thigh_L" if s > 0 else "Thigh_R"
        mb.lathe([(0.072, 0.102, 0.122, 0.0), (-0.055, 0.102, 0.118, 0.0), (-0.220, 0.094, 0.104, 0.0), (-0.376, 0.088, 0.092, 0.0)], TEAM_NAVY, 16)
        parts[side] = mb.build_mesh(f"{tag}_{side}", coll)
        side_c = "Calf_L" if s > 0 else "Calf_R"
        mb.lathe([(0.036, 0.088, 0.092, 0.0), (-0.140, 0.084, 0.086, 0.0), (-0.335, 0.078, 0.080, 0.0)], TEAM_NAVY, 16)
        mb.oval(0.0, 0.060, -0.368, 0.088, 0.152, 0.056, TEAM_RED, n=14, m=8)
        mb.oval(0.0, 0.062, -0.405, 0.092, 0.156, 0.020, REF_WHITE, n=14, m=5)
        parts[side_c] = mb.build_mesh(f"{tag}_{side_c}", coll)

    return parts


def assemble_character(name, parts, pos, rot_z, coll, pose_fn=None):
    hips = bpy.data.objects.new(f"{name}_Hips", None)
    coll.objects.link(hips)
    hips.location = (pos[0], pos[1], 0.798)
    hips.rotation_euler = (0.0, 0.0, rot_z)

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


def pose_touchdown(hips, p):
    # Classic arms-up Touchdown signal!
    p["Arm_L"].rotation_euler = (radians(8), radians(-158), 0.0)
    p["Hand_L"].rotation_euler = (radians(8), 0.0, 0.0)
    p["Arm_R"].rotation_euler = (radians(8), radians(158), 0.0)
    p["Hand_R"].rotation_euler = (radians(8), 0.0, 0.0)


def pose_chain_hold(hips, p):
    p["Arm_R"].rotation_euler = (radians(20), radians(28), 0.0)
    p["Hand_R"].rotation_euler = (radians(-20), radians(-28), 0.0)


def pose_vendor(hips, p):
    p["Arm_L"].rotation_euler = (radians(32), radians(-16), 0.0)
    p["Hand_L"].rotation_euler = (radians(52), 0.0, 0.0)
    p["Arm_R"].rotation_euler = (radians(32), radians(16), 0.0)
    p["Hand_R"].rotation_euler = (radians(52), 0.0, 0.0)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene

    ref_coll = bpy.data.collections.new("Referees")
    equip_coll = bpy.data.collections.new("Equipment")
    conc_coll = bpy.data.collections.new("Concessions")
    for c in (ref_coll, equip_coll, conc_coll):
        scene.collection.children.link(c)

    batches = []

    # 1. Referees (Left Zone: X = -4.5 .. -2.5)
    ref_head = build_referee(ref_coll, "head")
    assemble_character("Ref_Head", ref_head, (-4.4, 0.25), -0.12, ref_coll, pose_fn=pose_touchdown)
    batches.append((list(ref_head.values()), {**PREVIEW_PAL, SKIN: "f2b98f", HAIR: "ded2c4", WHISKERS: "ded2c4"}, "RefHead"))

    ref_ump = build_referee(ref_coll, "umpire")
    assemble_character("Ref_Umpire", ref_ump, (-3.45, 0.35), -0.05, ref_coll)
    batches.append((list(ref_ump.values()), {**PREVIEW_PAL, SKIN: "935940", HAIR: "241f28", WHISKERS: "241f28"}, "RefUmp"))

    ref_chain = build_referee(ref_coll, "chain")
    assemble_character("Ref_ChainCrew", ref_chain, (-2.55, 0.25), 0.04, ref_coll, pose_fn=pose_chain_hold)
    batches.append((list(ref_chain.values()), {**PREVIEW_PAL, SKIN: "d88e61", HAIR: "462e27", WHISKERS: "462e27"}, "RefChain"))

    # 2. Equipment (Center Zone: X = -1.6 .. +2.2)
    eq = build_equipment(equip_coll)
    eq["Goalpost"].location = (0.20, -2.10, 0.0)
    eq["TacklingSled"].location = (-1.15, -0.40, 0.0)
    eq["TacklingSled"].rotation_euler = (0.0, 0.0, radians(-22))
    eq["Dummy"].location = (0.15, 0.25, 0.0)
    eq["Cones"].location = (0.55, 1.45, 0.0)
    eq["Bench"].location = (-1.35, 1.65, 0.0)
    eq["GearRack"].location = (1.55, 0.65, 0.0)
    eq["GearRack"].rotation_euler = (0.0, 0.0, radians(18))
    eq["KickingNet"].location = (1.65, -0.85, 0.0)
    eq["KickingNet"].rotation_euler = (0.0, 0.0, radians(25))
    eq["Pylons"].location = (1.45, 1.55, 0.0)
    batches.append((list(eq.values()), PREVIEW_PAL, "Equip"))

    # 3. Stadium Concessions (Right Zone: X = +3.2 .. +7.0)
    conc = build_concessions(conc_coll)
    conc["SnackStand"].location = (4.20, -0.55, 0.0)
    conc["SnackStand"].rotation_euler = (0.0, 0.0, radians(10))
    conc["HotDogCart"].location = (6.30, 0.45, 0.0)
    conc["HotDogCart"].rotation_euler = (0.0, 0.0, radians(18))
    conc["SnackTable"].location = (4.45, 1.25, 0.0)
    conc["SnackTable"].rotation_euler = (0.0, 0.0, radians(10))

    vendor = build_vendor(conc_coll)
    assemble_character("Vendor_Hawker", vendor, (2.75, 0.55), 0.16, conc_coll, pose_fn=pose_vendor)
    batches.append((list(vendor.values()), {**PREVIEW_PAL, SKIN: "e7a777", HAIR: "61372b", WHISKERS: "61372b"}, "Vendor"))
    batches.append((list(conc.values()), PREVIEW_PAL, "Concessions"))

    # Export clean GLB
    bpy.ops.export_scene.gltf(
        filepath=str(HERE / "StadiumExtras.glb"),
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
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "StadiumExtras.blend"), compress=True)
    print("Saved StadiumExtras.blend and StadiumExtras.glb")


if __name__ == "__main__":
    main()
