"""Build a complete WorldBuilder-style American Football team, coaching staff, and mascots.

Generates:
  - 11 distinct players (Offense, Defense, Special Teams) with position-accurate
    builds, facemasks, visors, neck rolls, pads, gloves, spats, and numbers 0-9.
  - 2 sideline coaches (Head Coach + Coordinator) with caps/visors, headsets,
    whistles, and playbooks/clipboards.
  - 2 oversized-head team mascots (Bulldog #00 & Eagle #01) inspired by Dizzy.blend.
  - Team props (footballs, kicking tee, sideline cooler).

Matches WorldBuilder's resident.gd pivot hierarchy and Wardrobe vertex-color shader.
Run with:
  blender --background --factory-startup --python-exit-code 1 --python tools/blender/FootballPlayers/build_football_team.py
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
VISOR_TINT = "192434"
LEATHER = "7d4226"
LACE_WHITE = "f4efe4"
COACH_KHAKI = "c8b288"
BULLDOG_FUR = "9d6b47"
BULLDOG_MUZZLE = "e9dccb"
EAGLE_FEATHER = "4a3428"
EAGLE_GOLD = "eab342"
COOLER_ORANGE = "dc5d2a"

# Unified New Avalon Crimson / Ivory / Gold / Navy team palette
TEAM_BASE = {
    COAT: "b8352e",      # Crimson jersey
    PANTS: "eae4d7",     # Ivory helmet & game pants
    TRIM: "e5b85c",      # Gold accents & numbers
    KNIT: "1d2638",      # Deep navy accents / gloves / caps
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

    def box(self, cx, cy, cz, sx, sy, sz, col, tilt_x=0.0, tilt_y=0.0):
        hx, hy, hz = sx * 0.5, sy * 0.5, sz * 0.5
        corners = [
            (-hx, -hy, -hz), (hx, -hy, -hz), (hx, hy, -hz), (-hx, hy, -hz),
            (-hx, -hy, hz), (hx, -hy, hz), (hx, hy, hz), (-hx, hy, hz),
        ]
        cx_r, sx_r = cos(tilt_x), sin(tilt_x)
        cy_r, sy_r = cos(tilt_y), sin(tilt_y)
        pts = []
        for x, y, z in corners:
            ax = x * cy_r - z * sy_r
            az = z * cy_r + x * sy_r
            ay = y * cx_r - az * sx_r
            az2 = az * cx_r + y * sx_r
            pts.append((cx + ax, cy + ay, cz + az2))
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

    def thick_arc_shell(self, rings_spec, angle_start, angle_end, steps, thickness, col, y_off=-0.012):
        outer_rows, inner_rows = [], []
        for z, rx, ry in rings_spec:
            o_row, i_row = [], []
            for j in range(steps + 1):
                a = angle_start + (angle_end - angle_start) * (j / steps)
                ca, sa = cos(a), sin(a)
                o_row.append((rx * ca, y_off + ry * sa, z))
                i_row.append((max(0.02, rx - thickness) * ca, y_off + max(0.02, ry - thickness) * sa, z))
            outer_rows.append(o_row)
            inner_rows.append(i_row)
        self.surface(outer_rows, col, closed=False, caps=False)
        self.surface([list(reversed(r)) for r in inner_rows],
                     self.shade(col, 0.72) if isinstance(col, int) else col, closed=False, caps=False)
        self.surface([[outer_rows[k][0], inner_rows[k][0]] for k in range(len(rings_spec))], col, closed=False, caps=False)
        self.surface([[inner_rows[k][-1], outer_rows[k][-1]] for k in range(len(rings_spec))], col, closed=False, caps=False)
        self.surface([inner_rows[0], outer_rows[0]], col, closed=False, caps=False)
        self.surface([outer_rows[-1], inner_rows[-1]], col, closed=False, caps=False)

    def draw_number_text(self, text, side_sign, z_mid, scale, col, w_waist=0.188, w_shldr=0.256, d_waist=0.140, d_chest=0.172):
        """Crisp 0-9 athletic numerals hugging front (+Y) or back (-Y) chest."""
        r = 0.0092 * scale
        h = 0.062 * scale
        w = 0.031 * scale

        def surf_y(x, z):
            # Piece-wise linear match to the torso lathe profile
            if z <= 0.240:
                t = max(0.0, min(1.0, (z - 0.065) / (0.240 - 0.065)))
                rx = (w_waist + 0.006) + 0.020 * t
                ry = (d_waist + 0.004) + 0.012 * t
            else:
                t = max(0.0, min(1.0, (z - 0.240) / (0.375 - 0.240)))
                rx = (w_waist + 0.026) + (w_shldr - (w_waist + 0.026)) * t
                ry = (d_waist + 0.016) + (d_chest - (d_waist + 0.016)) * t
            u = min(0.92, abs(x) / rx)
            return side_sign * (ry * math.sqrt(max(0.0, 1.0 - u * u)) + 0.009)

        def stroke(pts, x_cx, x_dir):
            path = []
            for px, pz in pts:
                wx = x_cx + x_dir * px * w
                wz = z_mid + pz * h
                path.append((wx, surf_y(wx, wz), wz, r))
            self.strand(path, col, 6)

        GLYPHS = {
            "0": [[(-0.55, 1.0), (0.55, 1.0), (0.80, 0.65), (0.80, -0.65), (0.55, -1.0), (-0.55, -1.0), (-0.80, -0.65), (-0.80, 0.65), (-0.55, 1.0)]],
            "1": [[(0.10, 1.0), (0.10, -1.0)], [(-0.55, 0.65), (0.10, 1.0)], [(-0.60, -1.0), (0.70, -1.0)]],
            "2": [[(-0.75, 0.65), (-0.35, 1.0), (0.45, 1.0), (0.80, 0.60), (0.75, 0.15), (-0.75, -0.95), (0.82, -0.95)]],
            "4": [[(-0.65, 1.0), (-0.65, 0.0), (0.75, 0.0)], [(0.55, 1.0), (0.55, -1.0)]],
            "5": [[(0.75, 1.0), (-0.70, 1.0), (-0.75, 0.10), (0.40, 0.15), (0.80, -0.15), (0.80, -0.68), (0.35, -1.0), (-0.50, -1.0), (-0.80, -0.72)]],
            "6": [[(0.65, 0.78), (0.25, 1.0), (-0.45, 1.0), (-0.80, 0.55), (-0.80, -0.65), (-0.40, -1.0), (0.45, -1.0), (0.80, -0.65), (0.80, -0.10), (0.40, 0.15), (-0.75, 0.15)]],
            "7": [[(-0.80, 1.0), (0.80, 1.0), (-0.30, -1.0)]],
            "8": [[(0.0, 0.08), (-0.68, 0.25), (-0.68, 0.75), (-0.30, 1.0), (0.30, 1.0), (0.68, 0.75), (0.68, 0.25), (0.0, 0.08), (0.75, -0.18), (0.75, -0.72), (0.35, -1.0), (-0.35, -1.0), (-0.75, -0.72), (-0.75, -0.18), (0.0, 0.08)]],
            "9": [[(0.75, 0.10), (-0.40, 0.10), (-0.78, 0.35), (-0.78, 0.72), (-0.38, 1.0), (0.42, 1.0), (0.78, 0.70), (0.78, -0.62), (0.38, -1.0), (-0.45, -1.0), (-0.72, -0.75)]],
        }

        x_dir = -1.0 if side_sign > 0 else 1.0
        if len(text) == 1:
            for seg in GLYPHS[text[0]]:
                stroke(seg, 0.0, x_dir)
        else:
            spacing = 0.056 * scale
            for seg in GLYPHS[text[0]]:
                stroke(seg, -x_dir * spacing, x_dir)
            for seg in GLYPHS[text[1]]:
                stroke(seg, x_dir * spacing, x_dir)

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


def build_base_face(mb, jaw_width=0.150, cheek_width=0.222, smile=True, eye_black=False, stubble=False, mustache=False):
    """Shared WorldBuilder head geometry."""
    mb.lathe([
        (0.000, 0.064, 0.067, 0.035),
        (0.026, jaw_width, 0.132, 0.033),
        (0.088, cheek_width, 0.181, 0.023),
        (0.150, 0.254, 0.210, 0.012),
        (0.238, 0.260, 0.218, 0.003),
        (0.337, 0.248, 0.210, 0.000),
        (0.433, 0.208, 0.178, 0.000),
        (0.483, 0.140, 0.120, 0.000),
        (0.506, 0.080, 0.074, 0.000),
    ], SKIN, 24)

    for s in (-1, 1):
        mb.oval(s * 0.152, 0.182, 0.126, 0.038, 0.009, 0.017, BLUSH, tilt_y=0.12 * s)
        if eye_black:
            mb.strand([(s * 0.072, 0.212, 0.142, 0.009), (s * 0.138, 0.194, 0.144, 0.009)], INK, 6)

        x = s * 0.102
        mb.oval(x, 0.206, 0.202, 0.046, 0.024, 0.066, INK, tilt_y=s * 0.04, n=14, m=8)
        mb.oval(x, 0.226, 0.195, 0.033, 0.008, 0.048, IRIS, tilt_y=s * 0.04, n=12)
        mb.oval(x, 0.234, 0.203, 0.021, 0.005, 0.036, INK)
        mb.oval(x - 0.012, 0.241, 0.226, 0.012, 0.003, 0.013, EYE_WHITE)
        mb.oval(x + 0.015, 0.236, 0.177, 0.006, 0.003, 0.006, EYE_GLINT, n=6, m=4)
        mb.strand([
            (s * 0.048, 0.216, 0.278, 0.008),
            (s * 0.090, 0.211, 0.294, 0.014),
            (s * 0.138, 0.188, 0.289, 0.011),
        ], mb.shade(HAIR, 0.74), 6)

    mb.oval(0.0, 0.219, 0.146, 0.031, 0.030, 0.023, SKIN)
    if smile:
        mb.strand([(-0.044, 0.206, 0.098, 0.004), (-0.018, 0.213, 0.084, 0.006),
                   (0.018, 0.213, 0.084, 0.006), (0.044, 0.206, 0.098, 0.004)], LIP, 6)
        mb.oval(0.0, 0.214, 0.092, 0.029, 0.004, 0.009, TEETH)
    else:
        mb.strand([(-0.040, 0.208, 0.089, 0.004), (-0.010, 0.213, 0.087, 0.006),
                   (0.020, 0.212, 0.090, 0.006), (0.042, 0.206, 0.098, 0.004)], LIP, 6)

    if stubble:
        mb.lathe([
            (-0.006, 0.068, 0.070, 0.036),
            (0.024, 0.168, 0.134, 0.033),
            (0.064, 0.208, 0.162, 0.024),
        ], mb.shade(WHISKERS, 0.86), 20)
    if mustache or stubble:
        for s in (-1, 1):
            mb.strand([(0.0, 0.224, 0.114, 0.011), (0.046 * s, 0.233, 0.110, 0.014), (0.078 * s, 0.218, 0.096, 0.007)], WHISKERS, 6)


def add_helmet(mb, helmet_col=PANTS, stripe_col=COAT, mask_col=KNIT, mask_style="qb", visor=False):
    """Fits an American football helmet with continuous crown stripe and position facemask."""
    mb.oval(0.0, -0.145, 0.115, 0.220, 0.090, 0.085, HAIR, n=14, m=6)
    for s in (-1, 1):
        mb.oval(s * 0.232, 0.055, 0.220, 0.028, 0.045, 0.075, HAIR)

    ang0 = pi * 0.5 + 0.72
    ang1 = pi * 0.5 + tau - 0.72
    helmet_rings = [
        (0.085, 0.275, 0.235),
        (0.155, 0.308, 0.268),
        (0.255, 0.318, 0.276),
        (0.355, 0.312, 0.272),
        (0.445, 0.282, 0.246),
        (0.515, 0.215, 0.188),
        (0.558, 0.110, 0.098),
    ]
    mb.thick_arc_shell(helmet_rings, ang0, ang1, steps=20, thickness=0.022, col=helmet_col, y_off=-0.012)
    mb.oval(0.0, -0.012, 0.542, 0.180, 0.160, 0.042, helmet_col, n=16, m=5)

    brow_rings = [
        (0.305, 0.315, 0.276),
        (0.375, 0.308, 0.270),
        (0.455, 0.276, 0.242),
        (0.520, 0.210, 0.184),
    ]
    mb.thick_arc_shell(brow_rings, pi * 0.5 - 0.85, pi * 0.5 + 0.85, steps=10, thickness=0.022, col=helmet_col, y_off=-0.012)

    # Continuous proud center stripe + flanking stripes (clears crown Z=0.584 and back y=-0.288!)
    stripe_pts = [
        (0.0, 0.264, 0.318),
        (0.0, 0.232, 0.430),
        (0.0, 0.145, 0.535),
        (0.0, -0.012, 0.585),
        (0.0, -0.175, 0.545),
        (0.0, -0.272, 0.430),
        (0.0, -0.296, 0.295),
        (0.0, -0.288, 0.180),
        (0.0, -0.248, 0.095),
    ]
    mb.strand([(x, y, z, 0.028) for x, y, z in stripe_pts], stripe_col, 6)
    for s in (-1, 1):
        mb.strand([(s * 0.036, y * 0.992, z * 0.995, 0.009) for x, y, z in stripe_pts], mask_col, 5)
        mb.oval(s * 0.312, -0.015, 0.195, 0.012, 0.028, 0.028, INK, n=10, m=5)
        mb.oval(s * 0.312, -0.035, 0.310, 0.012, 0.062, 0.044, stripe_col, n=10, m=5)
        mb.oval(s * 0.318, -0.035, 0.310, 0.009, 0.042, 0.028, mask_col, n=10, m=5)

    # Full-eye tinted polycarbonate shield visor
    if visor:
        v_rows = []
        for z, rx, ry in [(0.140, 0.242, 0.262), (0.288, 0.246, 0.266)]:
            row = []
            for j in range(11):
                a = pi * 0.5 - 0.68 + 1.36 * (j / 10)
                row.append((rx * cos(a), ry * sin(a), z))
            v_rows.append(row)
        mb.surface(v_rows, VISOR_TINT, closed=False, caps=False)

    # Facemask cage variants: "kicker" (single bar), "qb" (2-bar), "rb" (3-bar), "line" (heavy full cage)
    r_bar = 0.0105
    mb.strand([(-0.242, 0.175, 0.295, r_bar), (-0.185, 0.268, 0.288, r_bar), (0.0, 0.295, 0.286, r_bar),
               (0.185, 0.268, 0.288, r_bar), (0.242, 0.175, 0.295, r_bar)], mask_col, 7)

    if mask_style == "kicker":
        # Classic single-bar kicker facemask
        mb.strand([(-0.250, 0.145, 0.135, r_bar), (-0.165, 0.268, 0.105, r_bar), (0.0, 0.298, 0.098, r_bar),
                   (0.165, 0.268, 0.105, r_bar), (0.250, 0.145, 0.135, r_bar)], mask_col, 7)
        for s in (-1, 1):
            mb.strand([(s * 0.242, 0.175, 0.295, r_bar), (s * 0.250, 0.145, 0.135, r_bar)], mask_col, 6)
    else:
        mb.strand([(-0.255, 0.145, 0.148, r_bar), (-0.175, 0.275, 0.132, r_bar), (0.0, 0.308, 0.128, r_bar),
                   (0.175, 0.275, 0.132, r_bar), (0.255, 0.145, 0.148, r_bar)], mask_col, 7)
        mb.strand([(-0.220, 0.135, 0.088, r_bar), (-0.145, 0.255, 0.052, r_bar), (0.0, 0.292, 0.045, r_bar),
                   (0.145, 0.255, 0.052, r_bar), (0.220, 0.135, 0.088, r_bar)], mask_col, 7)
        for s in (-1, 1):
            mb.strand([(s * 0.242, 0.175, 0.295, r_bar), (s * 0.255, 0.145, 0.148, r_bar), (s * 0.220, 0.135, 0.088, r_bar)], mask_col, 6)
            mb.strand([(s * 0.095, 0.285, 0.130, r_bar * 0.9), (s * 0.085, 0.272, 0.050, r_bar * 0.9)], mask_col, 6)
            if mask_style in ("rb", "line"):
                mb.strand([(s * 0.185, 0.268, 0.288, r_bar * 0.9), (s * 0.175, 0.275, 0.132, r_bar * 0.9)], mask_col, 6)
                mb.strand([(s * 0.145, 0.268, 0.132, r_bar * 0.85), (s * 0.135, 0.258, 0.052, r_bar * 0.85)], mask_col, 6)
        if mask_style in ("rb", "line"):
            mb.strand([(0.0, 0.308, 0.128, r_bar * 0.9), (0.0, 0.292, 0.045, r_bar * 0.9)], mask_col, 6)
        if mask_style == "line":
            # Extra center upper-cage bar for heavy linemen/LB
            mb.strand([(0.0, 0.295, 0.286, r_bar * 0.85), (0.0, 0.308, 0.128, r_bar * 0.85)], mask_col, 6)

    # Chinstrap + Chin Cup
    mb.oval(0.0, 0.165, 0.012, 0.062, 0.036, 0.026, LACE_WHITE, n=10, m=5)
    for s in (-1, 1):
        mb.strand([(s * 0.285, 0.045, 0.175, 0.008), (s * 0.205, 0.120, 0.075, 0.008), (s * 0.052, 0.165, 0.012, 0.008)], LACE_WHITE, 5)
        mb.oval(s * 0.288, 0.045, 0.175, 0.010, 0.014, 0.014, mask_col)


def build_football_player(coll, cfg):
    """Builds a player from the unified team roster."""
    parts = {}
    mb = MeshBuilder()
    tag = cfg["id"]
    heavy = cfg.get("heavy", False)

    # 1. Chest with shoulder pads & crisp V-collar
    w_waist = 0.212 if heavy else 0.188
    w_shldr = 0.278 if heavy else 0.256
    d_waist = 0.152 if heavy else 0.140
    d_chest = 0.192 if heavy else 0.172
    mb.lathe([
        (-0.020, w_waist, d_waist, 0.0),
        (0.065, w_waist + 0.006, d_waist + 0.004, 0.0),
        (0.240, w_waist + 0.026, d_waist + 0.016, 0.0),
        (0.375, w_shldr, d_chest, 0.0),
        (0.455, w_shldr - 0.008, d_chest - 0.014, 0.0),
        (0.502, 0.126, 0.116, 0.0),
    ], COAT, 22)
    for s in (-1, 1):
        mb.oval(s * (0.232 if heavy else 0.215), 0.0, 0.415, 0.068 if heavy else 0.062,
                0.124 if heavy else 0.118, 0.078, COAT, tilt_y=-0.16 * s, n=12, m=7)
    mb.lathe([(0.470, 0.090, 0.084, 0.0), (0.568, 0.076, 0.074, 0.0)], SKIN, 16)
    mb.band(0.482, 0.132, 0.120, 0.026, TRIM, n=22)
    # Proud V-neck collar that clears the chest surface
    v_y = 0.182 if heavy else 0.168
    for s in (-1, 1):
        mb.strand([(s * 0.105, 0.108, 0.494, 0.015), (s * 0.062, 0.150, 0.454, 0.015), (0.0, v_y, 0.414, 0.015)], TRIM, 6)

    if cfg.get("neck_roll"):
        mb.lathe([
            (0.488, 0.148, 0.134, -0.022),
            (0.540, 0.154, 0.138, -0.025),
            (0.564, 0.132, 0.118, -0.022),
        ], KNIT, 20)

    # Pelvis bridge + belt
    mb.lathe([
        (-0.062, w_waist - 0.004, 0.142 if heavy else 0.132, 0.0),
        (-0.018, w_waist + 0.010, 0.156 if heavy else 0.146, 0.0),
        (0.035, w_waist + 0.008, 0.158 if heavy else 0.148, 0.0),
    ], PANTS, 22)
    mb.band(0.012, w_waist + 0.013, 0.162 if heavy else 0.152, 0.028, TRIM, n=22)
    mb.oval(0.0, 0.164 if heavy else 0.154, 0.026, 0.024, 0.010, 0.018, KNIT)

    if cfg.get("towel"):
        tx = 0.0 if cfg["towel"] == "center" else -0.192
        ty = (0.165 if heavy else 0.155) if cfg["towel"] == "center" else 0.038
        mb.strand([(tx, ty, 0.016, 0.022), (tx * 1.06, ty + 0.010, -0.095, 0.028), (tx * 1.08, ty + 0.016, -0.210, 0.024)], LACE_WHITE, 7)

    num_scale = 1.06 if heavy else 1.0
    mb.draw_number_text(cfg["number"], +1, 0.248, num_scale, TRIM, w_waist, w_shldr, d_waist, d_chest)
    mb.draw_number_text(cfg["number"], -1, 0.260, num_scale * 1.1, TRIM, w_waist, w_shldr, d_waist, d_chest)
    parts["Chest"] = mb.build_mesh(f"{tag}_Chest", coll)

    # 2. Head + Helmet
    build_base_face(mb, jaw_width=cfg.get("jaw", 0.152), cheek_width=cfg.get("cheek", 0.222),
                    smile=cfg.get("smile", True), eye_black=cfg.get("eye_black", False),
                    stubble=cfg.get("stubble", False), mustache=cfg.get("mustache", False))
    add_helmet(mb, helmet_col=PANTS, stripe_col=COAT, mask_col=KNIT,
               mask_style=cfg.get("mask", "qb"), visor=cfg.get("visor", False))
    parts["Head"] = mb.build_mesh(f"{tag}_Head", coll)

    # 3. Upper Arms
    for s in (-1, 1):
        side = "Arm_L" if s > 0 else "Arm_R"
        mb.lathe([
            (0.056, 0.048, 0.054, 0.0),
            (0.034, 0.074, 0.082, 0.0),
            (-0.030, 0.090, 0.096, 0.0),
            (-0.115, 0.080, 0.086, 0.0),
            (-0.168, 0.076, 0.080, 0.0),
        ], COAT, 16)
        mb.band(-0.172, 0.078, 0.082, 0.024, TRIM, n=16)
        mb.band(-0.142, 0.079, 0.083, 0.016, KNIT, n=16)
        arm_col = KNIT if (cfg.get("sleeve") == "both" or (cfg.get("sleeve") == "left" and s > 0)) else SKIN
        mb.lathe([(-0.165, 0.065, 0.070, 0.0), (-0.282, 0.063, 0.067, 0.0)], arm_col, 14)
        if cfg.get("elbow_pad"):
            mb.band(-0.278, 0.069, 0.073, 0.065, KNIT, n=14)
            mb.oval(s * 0.025, -0.052, -0.258, 0.038, 0.028, 0.034, mb.shade(PANTS, 0.7), n=10, m=5)
        parts[side] = mb.build_mesh(f"{tag}_{side}", coll)

    # 4. Forearms & Hands
    for s in (-1, 1):
        side = "Hand_L" if s > 0 else "Hand_R"
        fore_col = KNIT if (cfg.get("sleeve") == "both" or (cfg.get("sleeve") == "left" and s > 0)) else SKIN
        mb.lathe([(0.015, 0.058, 0.063, 0.0), (-0.098, 0.064, 0.072, 0.0), (-0.233, 0.045, 0.052, 0.0)], fore_col, 14)
        if cfg.get("play_wrist") and s > 0:
            mb.band(-0.175, 0.058, 0.064, 0.078, KNIT, n=14)
            mb.oval(0.052, 0.015, -0.136, 0.014, 0.036, 0.030, LACE_WHITE, n=8, m=5)
        elif cfg.get("gloves"):
            mb.band(-0.232, 0.050, 0.056, 0.038, TRIM, n=14)
        else:
            mb.band(-0.235, 0.049, 0.055, 0.034, TRIM, n=14)
        hand_col = KNIT if cfg.get("gloves") else SKIN
        palm_col = TRIM if cfg.get("gloves") else SKIN
        mb.oval(0.0, 0.0, -0.281, 0.051, 0.060, 0.081, hand_col, n=10, m=6)
        if cfg.get("gloves"):
            mb.oval(-s * 0.012, 0.014, -0.283, 0.044, 0.048, 0.072, palm_col, n=10, m=6)
        mb.oval(-s * 0.032, 0.043, -0.267, 0.026, 0.032, 0.046, palm_col, n=8, m=5)
        parts[side] = mb.build_mesh(f"{tag}_{side}", coll)

    # 5. Thighs
    for s in (-1, 1):
        side = "Thigh_L" if s > 0 else "Thigh_R"
        mb.lathe([
            (0.072, 0.112 if heavy else 0.106, 0.132 if heavy else 0.128, 0.0),
            (-0.055, 0.114 if heavy else 0.108, 0.130 if heavy else 0.126, 0.0),
            (-0.230, 0.112 if heavy else 0.106, 0.122 if heavy else 0.118, 0.0),
            (-0.376, 0.098 if heavy else 0.094, 0.104 if heavy else 0.100, 0.0),
        ], PANTS, 18)
        mb.oval(0.0, 0.099, -0.175, 0.064, 0.024, 0.086, mb.shade(PANTS, 1.05), n=10, m=6)
        sx_t = 0.112 if heavy else 0.106
        mb.strand([(s * sx_t, 0.014, 0.055, 0.009), (s * sx_t, 0.014, -0.145, 0.009), (s * (sx_t - 0.010), 0.014, -0.365, 0.009)], COAT, 6)
        mb.strand([(s * sx_t, -0.014, 0.055, 0.009), (s * sx_t, -0.014, -0.145, 0.009), (s * (sx_t - 0.010), -0.014, -0.365, 0.009)], KNIT, 6)
        parts[side] = mb.build_mesh(f"{tag}_{side}", coll)

    # 6. Calves
    for s in (-1, 1):
        side = "Calf_L" if s > 0 else "Calf_R"
        mb.lathe([(0.036, 0.096, 0.100, 0.0), (-0.075, 0.098, 0.098, 0.0)], PANTS, 18)
        mb.oval(0.0, 0.086, -0.022, 0.054, 0.022, 0.046, mb.shade(PANTS, 1.06), n=10, m=5)
        mb.strand([(s * 0.096, 0.012, 0.028, 0.008), (s * 0.098, 0.012, -0.068, 0.008)], COAT, 6)
        mb.lathe([
            (-0.068, 0.094, 0.094, 0.0),
            (-0.145, 0.098, 0.096, 0.0),
            (-0.310, 0.086, 0.084, 0.0),
            (-0.365, 0.084, 0.082, 0.0),
        ], COAT, 18)
        mb.band(-0.105, 0.099, 0.097, 0.022, TRIM, n=18)
        boot_col = LACE_WHITE if cfg.get("spats") else KNIT
        if cfg.get("spats"):
            mb.band(-0.348, 0.095, 0.093, 0.074, LACE_WHITE, n=16)
        mb.oval(0.0, 0.062, -0.366, 0.088, 0.156, 0.058, boot_col, n=14, m=8)
        mb.oval(0.0, -0.048, -0.360, 0.084, 0.052, 0.054, COAT, n=12, m=6)
        for sb in (-1, 1):
            mb.strand([(sb * 0.084, 0.005, -0.346, 0.008), (sb * 0.086, 0.065, -0.374, 0.008)], TRIM, 6)
        for j in range(3):
            mb.strand([(-0.042, 0.082 + j * 0.024, -0.310 - j * 0.011, 0.006),
                       (0.042, 0.082 + j * 0.024, -0.310 - j * 0.011, 0.006)], TRIM if cfg.get("spats") else LACE_WHITE, 5)
        mb.oval(0.0, 0.064, -0.405, 0.093, 0.162, 0.018, TRIM, n=14, m=5)
        for sx in (-0.046, 0.046):
            for sy in (-0.035, 0.075, 0.145):
                mb.lathe([(-0.412, 0.016, 0.016, sy, sx), (-0.432, 0.011, 0.011, sy, sx)], INK, 6)
        parts[side] = mb.build_mesh(f"{tag}_{side}", coll)

    return parts


def build_coach(coll, cfg):
    """Builds a sideline Coach (Head Coach or Coordinator) with headset, cap/visor, whistle & playbook."""
    parts = {}
    mb = MeshBuilder()
    tag = cfg["id"]
    is_head = cfg["head_coach"]

    # 1. Chest (Coach windbreaker/polo or hoodie vest + whistle lanyard)
    mb.lathe([
        (-0.035, 0.206 if is_head else 0.194, 0.152 if is_head else 0.144, 0.0),
        (0.065, 0.208 if is_head else 0.196, 0.154 if is_head else 0.146, 0.0),
        (0.255, 0.202, 0.150, 0.0),
        (0.390, 0.220, 0.142, 0.0),
        (0.458, 0.192, 0.124, 0.0),
        (0.498, 0.102, 0.094, 0.0),
    ], COAT if is_head else KNIT, 20)
    mb.lathe([(0.462, 0.088, 0.082, 0.0), (0.567, 0.075, 0.073, 0.0)], SKIN, 16)
    # Quarter-zip collar & trim stripe
    mb.band(0.472, 0.122, 0.110, 0.030, TRIM if is_head else COAT, n=20)
    mb.strand([(0.0, 0.150, 0.465, 0.008), (0.0, 0.154, 0.310, 0.008)], TRIM, 6)
    # Chest horizontal team stripe & crest
    mb.band(0.310, 0.214, 0.152, 0.024, KNIT if is_head else COAT, n=20)
    mb.oval(0.092, 0.148, 0.365, 0.030, 0.012, 0.036, TRIM)
    mb.oval(0.092, 0.153, 0.365, 0.020, 0.009, 0.024, COAT if is_head else TRIM)
    # Whistle lanyard around neck!
    mb.strand([(-0.082, 0.075, 0.485, 0.006), (-0.055, 0.155, 0.340, 0.006), (0.0, 0.165, 0.235, 0.006),
               (0.055, 0.155, 0.340, 0.006), (0.082, 0.075, 0.485, 0.006)], TRIM, 5)
    mb.oval(0.0, 0.172, 0.220, 0.016, 0.020, 0.014, LACE_WHITE, n=8, m=5)
    # Belt-pack radio on back hip
    mb.box(-0.14, -0.152, 0.04, 0.055, 0.032, 0.072, INK)
    parts["Chest"] = mb.build_mesh(f"{tag}_Chest", coll)

    # 2. Head + Hair + Cap/Visor + Coaching Headset!
    build_base_face(mb, jaw_width=0.162, cheek_width=0.226, smile=False, eye_black=False,
                    stubble=not is_head, mustache=is_head)
    # Hair base
    mb.oval(0.0, -0.070, 0.275, 0.272, 0.194, 0.248, HAIR, n=16, m=9)
    for s in (-1, 1):
        mb.oval(s * 0.240, 0.064, 0.290, 0.038, 0.062, 0.105, HAIR, tilt_y=0.14 * s)

    if is_head:
        # Team coaching baseball cap
        mb.lathe([(0.320, 0.298, 0.258, 0.0), (0.455, 0.278, 0.248, 0.0), (0.562, 0.205, 0.175, 0.0), (0.578, 0.140, 0.125, 0.0)], COAT, 22)
        mb.band(0.325, 0.302, 0.262, 0.032, TRIM, n=22)
        mb.oval(0.0, 0.228, 0.326, 0.236, 0.175, 0.022, KNIT, n=20)
        mb.oval(0.0, 0.272, 0.425, 0.044, 0.015, 0.044, TRIM)
    else:
        # Coordinator's hair crown + coaching visor!
        mb.lathe([(0.325, 0.274, 0.234, 0.0), (0.415, 0.264, 0.224, 0.0), (0.505, 0.195, 0.165, 0.0)], HAIR, 20)
        mb.band(0.318, 0.295, 0.262, 0.058, KNIT, n=22)
        mb.band(0.318, 0.298, 0.265, 0.016, TRIM, n=22)
        mb.oval(0.0, 0.234, 0.325, 0.240, 0.178, 0.022, COAT, n=20)

    # Coaching Headset (smooth curved overhead band + padded earcups + boom mic!)
    peak_z = 0.595 if is_head else 0.532
    mb.strand([
        (-0.305, 0.0, 0.210, 0.015),
        (-0.298, 0.0, 0.370, 0.015),
        (-0.235, 0.0, 0.495 if is_head else 0.455, 0.015),
        (0.0, 0.0, peak_z, 0.017),
        (0.235, 0.0, 0.495 if is_head else 0.455, 0.015),
        (0.298, 0.0, 0.370, 0.015),
        (0.305, 0.0, 0.210, 0.015),
    ], INK, 7)
    for s in (-1, 1):
        if is_head or s > 0:
            mb.oval(s * 0.306, 0.0, 0.185, 0.042, 0.072, 0.082, INK, n=12, m=6)
            mb.oval(s * 0.335, 0.0, 0.185, 0.016, 0.046, 0.054, TRIM, n=10, m=5)
    # Boom microphone curving from left earcup (+X) to mouth
    mb.strand([(0.308, 0.025, 0.155, 0.009), (0.265, 0.165, 0.118, 0.008), (0.145, 0.242, 0.095, 0.008), (0.068, 0.248, 0.092, 0.013)], INK, 6)
    parts["Head"] = mb.build_mesh(f"{tag}_Head", coll)

    # 3. Arms & Hands (Playbook/Clipboard in left hand of Head Coach, Play Sheet in Coordinator's!)
    arm_col = COAT if is_head else KNIT
    for s in (-1, 1):
        side = "Arm_L" if s > 0 else "Arm_R"
        mb.lathe([
            (0.054, 0.042, 0.048, 0.0), (0.036, 0.068, 0.074, 0.0),
            (-0.030, 0.084, 0.090, 0.0), (-0.185, 0.072, 0.078, 0.0), (-0.280, 0.068, 0.072, 0.0),
        ], arm_col, 16)
        parts[side] = mb.build_mesh(f"{tag}_{side}", coll)

    for s in (-1, 1):
        side = "Hand_L" if s > 0 else "Hand_R"
        mb.lathe([(0.015, 0.062, 0.066, 0.0), (-0.105, 0.064, 0.068, 0.0), (-0.205, 0.054, 0.058, 0.0)], arm_col, 14)
        mb.band(-0.228, 0.056, 0.060, 0.030, TRIM, n=14)
        mb.oval(0.0, 0.0, -0.281, 0.050, 0.059, 0.080, SKIN, n=10, m=6)
        mb.oval(-s * 0.032, 0.043, -0.267, 0.026, 0.032, 0.046, SKIN, n=8, m=5)
        if s > 0:
            # Playbook clipboard held at hand
            mb.box(0.0, 0.085, -0.295, 0.21, 0.020, 0.27, INK, tilt_x=radians(68))
            mb.box(0.0, 0.098, -0.290, 0.17, 0.008, 0.22, LACE_WHITE, tilt_x=radians(68))
            mb.box(0.0, 0.105, -0.195, 0.07, 0.012, 0.025, TRIM, tilt_x=radians(68))
        parts[side] = mb.build_mesh(f"{tag}_{side}", coll)

    # 4. Khaki Coaching Slacks + Team Trainers
    for s in (-1, 1):
        side = "Thigh_L" if s > 0 else "Thigh_R"
        mb.lathe([(0.072, 0.102, 0.122, 0.0), (-0.055, 0.102, 0.118, 0.0), (-0.220, 0.094, 0.104, 0.0), (-0.376, 0.088, 0.092, 0.0)], COACH_KHAKI, 16)
        parts[side] = mb.build_mesh(f"{tag}_{side}", coll)

        side_c = "Calf_L" if s > 0 else "Calf_R"
        mb.lathe([(0.036, 0.088, 0.092, 0.0), (-0.140, 0.084, 0.086, 0.0), (-0.335, 0.078, 0.080, 0.0)], COACH_KHAKI, 16)
        mb.oval(0.0, 0.060, -0.368, 0.088, 0.152, 0.056, KNIT, n=14, m=8)
        mb.oval(0.0, 0.062, -0.405, 0.092, 0.156, 0.022, LACE_WHITE, n=14, m=5)
        for j in range(3):
            mb.strand([(-0.040, 0.084 + j * 0.022, -0.315 - j * 0.010, 0.005), (0.040, 0.084 + j * 0.022, -0.315 - j * 0.010, 0.005)], TRIM, 5)
        parts[side_c] = mb.build_mesh(f"{tag}_{side_c}", coll)

    return parts


def build_mascot(coll, kind="bulldog"):
    """Builds an oversized-head WorldBuilder mascot (inspired by Dizzy.blend Pip/Moxie)."""
    parts = {}
    mb = MeshBuilder()
    tag = "Mascot_Bulldog" if kind == "bulldog" else "Mascot_Eagle"
    num_str = "00" if kind == "bulldog" else "01"

    # 1. Mascot Jersey Chest (padded football jersey #00 / #01)
    mb.lathe([
        (-0.025, 0.210, 0.155, 0.0),
        (0.070, 0.218, 0.160, 0.0),
        (0.250, 0.228, 0.168, 0.0),
        (0.385, 0.265, 0.180, 0.0),
        (0.460, 0.250, 0.162, 0.0),
        (0.505, 0.130, 0.120, 0.0),
    ], COAT, 22)
    for s in (-1, 1):
        mb.oval(s * 0.225, 0.0, 0.418, 0.066, 0.122, 0.080, COAT, tilt_y=-0.15 * s, n=12, m=7)
    neck_col = BULLDOG_FUR if kind == "bulldog" else EAGLE_FEATHER
    mb.lathe([(0.470, 0.105, 0.098, 0.0), (0.575, 0.095, 0.090, 0.0)], neck_col, 16)
    mb.band(0.482, 0.138, 0.126, 0.028, TRIM, n=22)
    for s in (-1, 1):
        mb.strand([(s * 0.110, 0.112, 0.496, 0.016), (s * 0.065, 0.155, 0.454, 0.016), (0.0, 0.178, 0.414, 0.016)], TRIM, 6)
    mb.lathe([(-0.065, 0.205, 0.145, 0.0), (-0.018, 0.220, 0.160, 0.0), (0.035, 0.218, 0.162, 0.0)], PANTS, 22)
    mb.band(0.012, 0.224, 0.166, 0.028, TRIM, n=22)
    mb.draw_number_text(num_str, +1, 0.250, 1.08, TRIM, 0.210, 0.265, 0.155, 0.180)
    mb.draw_number_text(num_str, -1, 0.262, 1.12, TRIM, 0.210, 0.265, 0.155, 0.180)
    parts["Chest"] = mb.build_mesh(f"{tag}_Chest", coll)

    # 2. Oversized Sculpted Mascot Head!
    if kind == "bulldog":
        # Broad blocky bulldog cranium + jowls
        mb.oval(0.0, -0.010, 0.295, 0.345, 0.285, 0.285, BULLDOG_FUR, n=18, m=10)
        # Broad cream muzzle & puffed jowls
        mb.oval(0.0, 0.245, 0.155, 0.220, 0.135, 0.125, BULLDOG_MUZZLE, n=16, m=8)
        for s in (-1, 1):
            mb.oval(s * 0.135, 0.235, 0.125, 0.115, 0.095, 0.090, BULLDOG_MUZZLE, n=12, m=6)
            # Floppy bulldog ears
            mb.oval(s * 0.315, -0.020, 0.345, 0.065, 0.115, 0.125, mb.shade(BULLDOG_FUR, 0.72) if isinstance(BULLDOG_FUR, int) else "6b442a", tilt_y=0.35 * s, n=10, m=6)
            # Cheek blush
            mb.oval(s * 0.225, 0.195, 0.195, 0.055, 0.016, 0.032, BLUSH, tilt_y=0.14 * s)
            # Expressive big WorldBuilder mascot eyes
            x = s * 0.132
            mb.oval(x, 0.245, 0.285, 0.062, 0.032, 0.085, INK, tilt_y=s * 0.06, n=14, m=8)
            mb.oval(x, 0.272, 0.280, 0.042, 0.012, 0.060, EAGLE_GOLD, n=12)
            mb.oval(x, 0.280, 0.288, 0.026, 0.008, 0.042, INK)
            mb.oval(x - 0.015, 0.288, 0.318, 0.016, 0.005, 0.018, EYE_WHITE)
            # Angled tough-cute brow ridges
            mb.strand([(s * 0.055, 0.258, 0.365, 0.016), (s * 0.145, 0.245, 0.392, 0.020), (s * 0.215, 0.205, 0.378, 0.014)], "543622", 6)
            # Bulldog underbite tusks!
            mb.cone(s * 0.088, 0.345, 0.088, 0.026, 0.005, 0.065, TEETH, tilt_x=radians(-12), n=6)
        # Big bulldog nose & wide grin
        mb.oval(0.0, 0.365, 0.225, 0.068, 0.052, 0.046, INK, n=12, m=6)
        mb.strand([(-0.145, 0.315, 0.092, 0.012), (0.0, 0.345, 0.068, 0.014), (0.145, 0.315, 0.092, 0.012)], INK, 6)
        # Spiked leather bulldog collar!
        mb.band(0.015, 0.210, 0.180, 0.055, KNIT, n=18)
        for i in range(8):
            a = i * tau / 8
            mb.cone(0.212 * cos(a), 0.182 * sin(a), 0.042, 0.020, 0.004, 0.045, TRIM,
                    tilt_y=radians(90) * cos(a), tilt_x=radians(-90) * sin(a), n=5)
        # Miniature tilted team helmet perched jaunty on top!
        mb.oval(0.045, -0.020, 0.565, 0.185, 0.175, 0.135, PANTS, tilt_y=-0.18, n=14, m=7)
        mb.strand([(0.045, 0.145, 0.560, 0.022), (0.045, 0.0, 0.695, 0.024), (0.045, -0.175, 0.585, 0.022)], COAT, 6)
    else:
        # Eagle/Hawk Mascot Head: swept feather crest + hooked gold beak!
        mb.oval(0.0, -0.020, 0.295, 0.315, 0.275, 0.285, EAGLE_FEATHER, n=18, m=10)
        # White/ivory face mask feathers (positioned behind eyes so eyes sit cleanly proud!)
        mb.oval(0.0, 0.140, 0.260, 0.240, 0.120, 0.205, LACE_WHITE, n=16, m=8)
        # Swept back crest plumes!
        for i in range(5):
            ang = (i - 2) * 0.28
            mb.cone(0.11 * sin(ang), -0.12, 0.495 - 0.03 * abs(i - 2), 0.068, 0.012, 0.22,
                    EAGLE_GOLD if i % 2 else LACE_WHITE, tilt_x=radians(-52), tilt_y=ang * 0.4, n=7)
        for s in (-1, 1):
            # Cheek tufts
            mb.cone(s * 0.275, 0.05, 0.195, 0.075, 0.012, 0.16, LACE_WHITE, tilt_y=s * radians(68), n=6)
            # Expressive eagle eyes (proud of face feathers!)
            x = s * 0.126
            mb.oval(x, 0.256, 0.305, 0.058, 0.032, 0.080, INK, tilt_y=s * 0.08, n=14, m=8)
            mb.oval(x, 0.284, 0.300, 0.040, 0.012, 0.056, EAGLE_GOLD, n=12)
            mb.oval(x, 0.292, 0.306, 0.025, 0.008, 0.039, INK)
            mb.oval(x - 0.014, 0.300, 0.332, 0.015, 0.005, 0.016, EYE_WHITE)
            # Bold fierce-friendly brows
            mb.strand([(s * 0.045, 0.278, 0.365, 0.018), (s * 0.135, 0.264, 0.402, 0.022), (s * 0.215, 0.215, 0.388, 0.015)], EAGLE_GOLD, 6)
        # Iconic curved gold hooked beak!
        mb.oval(0.0, 0.335, 0.195, 0.098, 0.135, 0.074, EAGLE_GOLD, tilt_x=radians(12), n=12, m=7)
        mb.cone(0.0, 0.438, 0.185, 0.040, 0.008, 0.092, EAGLE_GOLD, tilt_x=radians(155), n=8)
        mb.oval(0.0, 0.308, 0.125, 0.074, 0.100, 0.040, "c88a22", n=10, m=5)

    parts["Head"] = mb.build_mesh(f"{tag}_Head", coll)

    # 3. Mascot Arms & Oversized Paws/Gloves
    for s in (-1, 1):
        side = "Arm_L" if s > 0 else "Arm_R"
        mb.lathe([
            (0.056, 0.048, 0.054, 0.0), (0.034, 0.076, 0.084, 0.0),
            (-0.030, 0.092, 0.098, 0.0), (-0.175, 0.078, 0.082, 0.0),
        ], COAT, 16)
        mb.band(-0.180, 0.080, 0.084, 0.024, TRIM, n=16)
        mb.lathe([(-0.172, 0.070, 0.074, 0.0), (-0.282, 0.068, 0.072, 0.0)], neck_col, 14)
        parts[side] = mb.build_mesh(f"{tag}_{side}", coll)

        side_h = "Hand_L" if s > 0 else "Hand_R"
        mb.lathe([(0.015, 0.064, 0.068, 0.0), (-0.105, 0.068, 0.074, 0.0), (-0.230, 0.058, 0.064, 0.0)], neck_col, 14)
        mb.band(-0.232, 0.064, 0.070, 0.036, TRIM, n=14)
        # Big fluffy/feathered mascot hands!
        paw_col = BULLDOG_MUZZLE if kind == "bulldog" else LACE_WHITE
        mb.oval(0.0, 0.0, -0.290, 0.072, 0.078, 0.095, paw_col, n=12, m=7)
        mb.oval(-s * 0.045, 0.052, -0.272, 0.036, 0.042, 0.056, paw_col, n=10, m=5)
        parts[side_h] = mb.build_mesh(f"{tag}_{side_h}", coll)

    # 4. Mascot Legs & Chunky Mascot Cleats
    for s in (-1, 1):
        side = "Thigh_L" if s > 0 else "Thigh_R"
        mb.lathe([
            (0.072, 0.114, 0.134, 0.0), (-0.055, 0.116, 0.132, 0.0),
            (-0.230, 0.110, 0.120, 0.0), (-0.376, 0.098, 0.102, 0.0),
        ], PANTS, 18)
        mb.strand([(s * 0.112, 0.0, 0.055, 0.011), (s * 0.102, 0.0, -0.365, 0.011)], COAT, 6)
        parts[side] = mb.build_mesh(f"{tag}_{side}", coll)

        side_c = "Calf_L" if s > 0 else "Calf_R"
        mb.lathe([(0.036, 0.098, 0.102, 0.0), (-0.075, 0.098, 0.100, 0.0)], PANTS, 18)
        mb.lathe([(-0.068, 0.098, 0.098, 0.0), (-0.355, 0.092, 0.090, 0.0)], COAT, 18)
        mb.band(-0.105, 0.102, 0.100, 0.025, TRIM, n=18)
        # Oversized mascot cleats
        shoe_col = KNIT if kind == "bulldog" else EAGLE_GOLD
        mb.oval(0.0, 0.072, -0.365, 0.106, 0.178, 0.068, shoe_col, n=14, m=8)
        mb.oval(0.0, 0.074, -0.408, 0.110, 0.184, 0.022, TRIM, n=14, m=5)
        parts[side_c] = mb.build_mesh(f"{tag}_{side_c}", coll)

    return parts


def build_props(coll):
    """Builds American footballs, kicking tee, and sideline Gatorade-style water cooler."""
    props = {}
    mb = MeshBuilder()

    # Football on kicking tee
    half_l, half_w, steps, n = 0.142, 0.082, 16, 16
    for k in range(steps):
        u0 = (k / steps) * 2.0 - 1.0
        u1 = ((k + 1) / steps) * 2.0 - 1.0
        r0 = max(0.004, half_w * math.sqrt(max(0.0, 1.0 - u0 * u0)) * (1.0 - 0.14 * abs(u0) ** 1.5))
        r1 = max(0.004, half_w * math.sqrt(max(0.0, 1.0 - u1 * u1)) * (1.0 - 0.14 * abs(u1) ** 1.5))
        col = LACE_WHITE if 0.56 < abs((u0 + u1) * 0.5) < 0.70 else LEATHER
        mb.surface([[(u0 * half_l, r0 * cos(t * tau / n), r0 * sin(t * tau / n)) for t in range(n)],
                    [(u1 * half_l, r1 * cos(t * tau / n), r1 * sin(t * tau / n)) for t in range(n)]],
                   col, closed=True, caps=(k == 0 or k == steps - 1))
    mb.strand([(-0.068, 0.0, half_w * 0.96, 0.006), (0.068, 0.0, half_w * 0.96, 0.006)], LACE_WHITE, 5)
    for i in range(6):
        lx = -0.050 + i * 0.020
        lz = half_w * math.sqrt(max(0.0, 1.0 - (lx / half_l) ** 2)) * 0.98
        mb.strand([(lx, -0.022, lz, 0.0045), (lx, 0.0, lz + 0.005, 0.0045), (lx, 0.022, lz, 0.0045)], LACE_WHITE, 5)
    props["Football"] = mb.build_mesh("Prop_Football", coll)

    # Kicking tee
    mb.lathe([(0.0, 0.095, 0.095, 0.0), (0.042, 0.072, 0.072, 0.0), (0.058, 0.055, 0.055, 0.0)], TRIM, 12)
    props["Tee"] = mb.build_mesh("Prop_KickingTee", coll)

    # Sideline water cooler jug!
    mb.lathe([(0.0, 0.22, 0.22, 0.0), (0.48, 0.23, 0.23, 0.0), (0.52, 0.24, 0.24, 0.0)], COOLER_ORANGE, 18)
    mb.band(0.51, 0.248, 0.248, 0.075, LACE_WHITE, n=18)
    mb.oval(0.0, 0.228, 0.11, 0.028, 0.028, 0.022, LACE_WHITE)
    mb.oval(0.0, 0.255, 0.11, 0.014, 0.018, 0.014, INK)
    for s in (-1, 1):
        mb.box(s * 0.24, 0.0, 0.40, 0.03, 0.09, 0.03, LACE_WHITE)
    props["Cooler"] = mb.build_mesh("Prop_WaterCooler", coll)
    return props


def assemble_character(name, parts, pos, rot_z, coll, build_scale=1.0, height_scale=1.0, arm_x=0.232, head_scale=1.13, pose_fn=None):
    """Parents modular parts to Hips using resident.gd's anatomical pivot offsets."""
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
    # Compensate slightly for wide torso scale so heads remain cohesive across linemen & skill players
    head.scale = (head_scale / build_scale * (0.94 + 0.06 * build_scale),
                  head_scale / build_scale * (0.94 + 0.06 * build_scale),
                  head_scale / height_scale)

    for s, suffix in ((1, "L"), (-1, "R")):
        arm = parts[f"Arm_{suffix}"]
        arm.parent = chest
        arm.location = (arm_x * s, 0.0, 0.415)
        arm.rotation_euler = (0.0, -0.14 * s, 0.0)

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


def pose_qb_ready(hips, p):
    p["Chest"].rotation_euler = (radians(8), 0.0, radians(-8))
    p["Arm_R"].rotation_euler = (radians(38), radians(16), radians(-8))
    p["Hand_R"].rotation_euler = (radians(58), 0.0, radians(14))
    p["Arm_L"].rotation_euler = (radians(26), radians(-14), 0.0)
    p["Hand_L"].rotation_euler = (radians(42), 0.0, 0.0)


def pose_lineman_stance(hips, p):
    hips.location.z *= 0.90
    p["Chest"].rotation_euler = (radians(18), 0.0, 0.0)
    p["Head"].rotation_euler = (radians(-14), 0.0, 0.0)
    for s, k in ((1, "L"), (-1, "R")):
        p[f"Thigh_{k}"].rotation_euler = (radians(32), radians(-8 * s), radians(6 * s))
        p[f"Calf_{k}"].rotation_euler = (radians(-48), 0.0, 0.0)
        p[f"Arm_{k}"].rotation_euler = (radians(22), radians(-18 * s), 0.0)
        p[f"Hand_{k}"].rotation_euler = (radians(44), 0.0, 0.0)


def pose_mascot_cheer(hips, p):
    p["Arm_L"].rotation_euler = (radians(20), radians(-148), 0.0)
    p["Hand_L"].rotation_euler = (radians(18), 0.0, 0.0)
    p["Arm_R"].rotation_euler = (radians(20), radians(148), 0.0)
    p["Hand_R"].rotation_euler = (radians(18), 0.0, 0.0)


def pose_coach_clipboard(hips, p):
    p["Arm_L"].rotation_euler = (radians(36), radians(-12), 0.0)
    p["Hand_L"].rotation_euler = (radians(62), 0.0, 0.0)
    p["Arm_R"].rotation_euler = (radians(12), radians(18), 0.0)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene

    players_coll = bpy.data.collections.new("Players")
    coaches_coll = bpy.data.collections.new("Coaches")
    mascots_coll = bpy.data.collections.new("Mascots")
    props_coll = bpy.data.collections.new("Props")
    for c in (players_coll, coaches_coll, mascots_coll, props_coll):
        scene.collection.children.link(c)

    roster = [
        # Front Row: Skill & Special Teams (placed slightly forward)
        {"id": "QB12", "number": "12", "pos": (-1.70, 0.55), "rot": -0.10, "build": 1.02, "height": 1.02, "skin": "edb18c", "hair": "462e27", "iris": "5684b5", "mask": "qb", "smile": True, "towel": "right", "play_wrist": True, "pose": pose_qb_ready},
        {"id": "RB24", "number": "24", "pos": (-0.85, 0.62), "rot": -0.05, "build": 1.08, "height": 0.96, "skin": "935940", "hair": "241f28", "iris": "779997", "mask": "rb", "visor": True, "eye_black": True, "sleeve": "left", "gloves": True, "spats": True},
        {"id": "WR81", "number": "81", "pos": (0.00, 0.65), "rot": 0.00, "build": 0.96, "height": 1.05, "skin": "73432f", "hair": "241f28", "iris": "75564b", "mask": "qb", "smile": True, "sleeve": "both", "gloves": True},
        {"id": "CB21", "number": "21", "pos": (0.85, 0.62), "rot": 0.05, "build": 0.95, "height": 0.98, "skin": "d88e61", "hair": "302428", "iris": "ae8050", "mask": "qb", "smile": True, "sleeve": "left", "gloves": True, "spats": True},
        {"id": "K04",  "number": "4",  "pos": (1.70, 0.55), "rot": 0.10, "build": 0.96, "height": 1.00, "skin": "f2b98f", "hair": "a34a28", "iris": "5f805c", "mask": "kicker", "smile": True},

        # Back Row: Linemen, Tight End & Linebackers (staggered behind with heavy builds!)
        {"id": "DE99", "number": "99", "pos": (-2.15, -0.45), "rot": -0.14, "build": 1.18, "height": 1.06, "heavy": True, "skin": "73432f", "hair": "241f28", "iris": "75564b", "mask": "line", "eye_black": True, "stubble": True, "elbow_pad": True, "gloves": True, "spats": True, "pose": pose_lineman_stance},
        {"id": "OT77", "number": "77", "pos": (-1.28, -0.52), "rot": -0.08, "build": 1.24, "height": 1.07, "heavy": True, "skin": "e7a777", "hair": "61372b", "iris": "7893b5", "mask": "line", "neck_roll": True, "elbow_pad": True, "gloves": True, "spats": True, "pose": pose_lineman_stance},
        {"id": "C52",  "number": "52", "pos": (-0.42, -0.56), "rot": -0.03, "build": 1.20, "height": 1.02, "heavy": True, "skin": "bf7651", "hair": "352c32", "iris": "967462", "mask": "line", "stubble": True, "towel": "center", "gloves": True, "spats": True, "pose": pose_lineman_stance},
        {"id": "OG64", "number": "64", "pos": (0.42, -0.56),  "rot": 0.03,  "build": 1.22, "height": 1.04, "heavy": True, "skin": "ffc99c", "hair": "a34a28", "iris": "5388bf", "mask": "line", "neck_roll": True, "elbow_pad": True, "gloves": True, "spats": True, "pose": pose_lineman_stance},
        {"id": "LB55", "number": "55", "pos": (1.28, -0.52),  "rot": 0.08,  "build": 1.15, "height": 1.04, "heavy": True, "skin": "935940", "hair": "241f28", "iris": "779997", "mask": "line", "visor": True, "eye_black": True, "stubble": True, "neck_roll": True, "elbow_pad": True, "gloves": True, "spats": True},
        {"id": "TE88", "number": "88", "pos": (2.15, -0.45),  "rot": 0.14,  "build": 1.13, "height": 1.07, "heavy": True, "skin": "d88e61", "hair": "462e27", "iris": "5684b5", "mask": "rb", "eye_black": True, "gloves": True},
    ]

    all_palette_batches = []

    for cfg in roster:
        parts = build_football_player(players_coll, cfg)
        assemble_character(
            cfg["id"], parts, cfg["pos"], cfg["rot"], players_coll,
            build_scale=cfg["build"], height_scale=cfg["height"],
            arm_x=0.252 if cfg.get("heavy") else 0.232,
            pose_fn=cfg.get("pose"),
        )
        pal = dict(TEAM_BASE)
        pal.update({SKIN: cfg["skin"], HAIR: cfg["hair"], WHISKERS: cfg["hair"], IRIS: cfg["iris"]})
        all_palette_batches.append((list(parts.values()), pal, cfg["id"]))

    # 2 Sideline Coaches on Left Wing
    coaches = [
        {"id": "Coach_Head", "head_coach": True, "pos": (-3.05, 0.12), "rot": -0.20, "build": 1.06, "height": 1.01, "skin": "f2b98f", "hair": "ded2c4", "iris": "5388bf"},
        {"id": "Coach_Coord", "head_coach": False, "pos": (-3.95, -0.15), "rot": -0.24, "build": 1.00, "height": 0.99, "skin": "ad6849", "hair": "241f28", "iris": "75564b"},
    ]
    for cfg in coaches:
        parts = build_coach(coaches_coll, cfg)
        assemble_character(cfg["id"], parts, cfg["pos"], cfg["rot"], coaches_coll,
                           build_scale=cfg["build"], height_scale=cfg["height"], arm_x=0.214,
                           pose_fn=pose_coach_clipboard)
        pal = dict(TEAM_BASE)
        pal.update({SKIN: cfg["skin"], HAIR: cfg["hair"], WHISKERS: cfg["hair"], IRIS: cfg["iris"]})
        all_palette_batches.append((list(parts.values()), pal, cfg["id"]))

    # 2 Team Mascots on Right Wing
    mascots = [
        ("Bulldog", "bulldog", (3.25, 0.12), 0.20, pose_mascot_cheer),
        ("Eagle", "eagle", (4.25, -0.15), 0.24, pose_mascot_cheer),
    ]
    for name, kind, pos, rot, pfn in mascots:
        parts = build_mascot(mascots_coll, kind)
        assemble_character(f"Mascot_{name}", parts, pos, rot, mascots_coll,
                           build_scale=1.12, height_scale=1.05, arm_x=0.242, head_scale=1.18, pose_fn=pfn)
        pal = dict(TEAM_BASE)
        pal.update({SKIN: BULLDOG_FUR, HAIR: EAGLE_FEATHER, WHISKERS: EAGLE_FEATHER, IRIS: EAGLE_GOLD})
        all_palette_batches.append((list(parts.values()), pal, name))

    # Team Props
    props = build_props(props_coll)
    props["Tee"].location = (1.36, 0.85, 0.0)
    props["Football"].location = (1.36, 0.85, 0.135)
    props["Football"].rotation_euler = (0.0, radians(-78), 0.0)
    props["Cooler"].location = (-3.45, -0.78, 0.0)

    # Extra football in QB's hand / at QB's feet
    qb_ball = props["Football"].copy()
    qb_ball.data = props["Football"].data
    qb_ball.name = "Prop_QBFootball"
    props_coll.objects.link(qb_ball)
    qb_ball.location = (-1.92, 0.72, 0.082)
    qb_ball.rotation_euler = (0.0, 0.0, radians(28))

    all_palette_batches.append(([props["Football"], qb_ball, props["Tee"], props["Cooler"]], TEAM_BASE, "Props"))

    # Export clean Godot Wardrobe-vertex-color GLB
    bpy.ops.export_scene.gltf(
        filepath=str(HERE / "AmericanFootballTeam.glb"),
        export_format="GLB",
        export_yup=True,
        export_vertex_color="ACTIVE",
        export_apply=False,
    )

    # Apply readable Blender preview materials before saving .blend
    for objs, pal, prefix in all_palette_batches:
        apply_preview_materials(objs, pal, prefix)

    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            space = area.spaces.active
            space.shading.color_type = "MATERIAL"
            space.overlay.show_overlays = False

    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "AmericanFootballTeam.blend"), compress=True)
    print("Saved AmericanFootballTeam.blend and AmericanFootballTeam.glb")


if __name__ == "__main__":
    main()
