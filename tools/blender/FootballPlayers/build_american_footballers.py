"""Build two WorldBuilder-compatible American Football player models in Blender.

Matches the exact anatomical pivot hierarchy, big-head proportions, faceted
low-poly aesthetic, and Wardrobe vertex-color shader encoding used by HarborCast
and scripts/world/resident.gd.

Run with:
  blender --background --factory-startup --python-exit-code 1 --python tools/blender/FootballPlayers/build_american_footballers.py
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
VISOR_TINT = "1e2b3c"
LEATHER = "7d4226"
LACE_WHITE = "f4efe4"

PALETTES = {
    "QB": {
        SKIN: "edb18c",
        HAIR: "462e27",
        COAT: "b8352e",      # Crimson home jersey
        PANTS: "eae4d7",     # Crisp game-day ivory pants & helmet
        TRIM: "e5b85c",      # Gold stripes & numbers
        IRIS: "5684b5",
        KNIT: "1d2638",      # Deep navy helmet/jersey/sock accents
        WHISKERS: "462e27",
        BLUSH: "d88269",
    },
    "LB": {
        SKIN: "935940",
        HAIR: "241f28",
        COAT: "1b5b6b",      # Avalon deep teal/slate jersey & helmet
        PANTS: "242938",     # Dark charcoal pants
        TRIM: "f4eee1",      # Crisp white numbers & stripes
        IRIS: "779997",
        KNIT: "e39632",      # Amber gold accents & gloves
        WHISKERS: "241f28",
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

    def thick_arc_shell(self, rings_spec, angle_start, angle_end, steps, thickness, col, y_off=-0.006):
        """Builds a solid open-front shell (for American football helmet)."""
        outer_rows = []
        inner_rows = []
        for z, rx, ry in rings_spec:
            o_row = []
            i_row = []
            for j in range(steps + 1):
                a = angle_start + (angle_end - angle_start) * (j / steps)
                ca, sa = cos(a), sin(a)
                o_row.append((rx * ca, y_off + ry * sa, z))
                i_row.append((max(0.02, rx - thickness) * ca, y_off + max(0.02, ry - thickness) * sa, z))
            outer_rows.append(o_row)
            inner_rows.append(i_row)

        # Stitch outer surface, inner surface, and perimeter caps
        self.surface(outer_rows, col, closed=False, caps=False)
        self.surface([list(reversed(r)) for r in inner_rows], self.shade(col, 0.72) if isinstance(col, int) else col, closed=False, caps=False)
        # Side edges (j = 0 and j = steps)
        side_l = [[outer_rows[k][0], inner_rows[k][0]] for k in range(len(rings_spec))]
        side_r = [[inner_rows[k][-1], outer_rows[k][-1]] for k in range(len(rings_spec))]
        self.surface(side_l, col, closed=False, caps=False)
        self.surface(side_r, col, closed=False, caps=False)
        # Bottom and top rims
        self.surface([inner_rows[0], outer_rows[0]], col, closed=False, caps=False)
        self.surface([outer_rows[-1], inner_rows[-1]], col, closed=False, caps=False)

    def draw_number_text(self, text, side_sign, z_mid, scale, col):
        """Draws crisp 1- or 2-digit athletic numbers on chest (+Y) or back (-Y).

        side_sign = +1 for front (+Y), -1 for back (-Y).
        Note: looking at +Y front, viewer left is +X, viewer right is -X, so
        left-to-right reading order has decreasing X! On the back (-Y), viewer
        left is -X, viewer right is +X, so reading order has increasing X.
        """
        r = 0.0095 * scale
        h = 0.064 * scale
        w = 0.032 * scale

        def surf_y(x, z):
            t = max(0.0, min(1.0, (z - 0.06) / (0.39 - 0.06)))
            rx = 0.190 + (0.245 - 0.190) * t
            ry = 0.144 + (0.168 - 0.144) * t
            u = min(0.92, abs(x) / rx)
            return side_sign * (ry * math.sqrt(max(0.0, 1.0 - u * u)) + 0.006)

        def stroke(pts, x_cx, x_dir):
            path = []
            for px, pz in pts:
                wx = x_cx + x_dir * px * w
                wz = z_mid + pz * h
                path.append((wx, surf_y(wx, wz), wz, r))
            self.strand(path, col, 6)

        def draw_digit(d, x_cx, x_dir):
            if d == "1":
                stroke([(0.1, 1.0), (0.1, -1.0)], x_cx, x_dir)
                stroke([(-0.55, 0.65), (0.1, 1.0)], x_cx, x_dir)
                stroke([(-0.6, -1.0), (0.7, -1.0)], x_cx, x_dir)
            elif d == "2":
                stroke([
                    (-0.75, 0.65), (-0.35, 1.0), (0.45, 1.0), (0.80, 0.60),
                    (0.75, 0.15), (-0.75, -0.95), (0.82, -0.95),
                ], x_cx, x_dir)
            elif d == "5":
                stroke([
                    (0.75, 1.0), (-0.70, 1.0), (-0.75, 0.10), (0.40, 0.15),
                    (0.80, -0.15), (0.80, -0.68), (0.35, -1.0), (-0.50, -1.0), (-0.80, -0.72),
                ], x_cx, x_dir)

        # Facing +Y: left-to-right on chest is +X -> -X (x_dir = -1)
        # Facing -Y: left-to-right on back is -X -> +X (x_dir = +1)
        x_dir = -1.0 if side_sign > 0 else 1.0
        if len(text) == 1:
            draw_digit(text[0], 0.0, x_dir)
        else:
            spacing = 0.056 * scale
            draw_digit(text[0], -x_dir * spacing, x_dir)
            draw_digit(text[1], x_dir * spacing, x_dir)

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


def build_head_with_helmet(mb, helmet_col, stripe_col, mask_col, jaw_width=0.152, cheek_width=0.224,
                           smile=True, eye_black=False, visor=False, full_cage=False, stubble=False):
    """Builds the WorldBuilder big expressive head fitted with an American football helmet."""
    # 1. Expressive WorldBuilder face/head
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
        # Cheek blush
        mb.oval(s * 0.152, 0.182, 0.126, 0.038, 0.009, 0.017, BLUSH, tilt_y=0.12 * s)
        if eye_black:
            # Classic athletic eye-black paint strips under eyes
            mb.strand([
                (s * 0.072, 0.212, 0.142, 0.009),
                (s * 0.138, 0.194, 0.144, 0.009),
            ], INK, 6)

        # Big expressive WorldBuilder eyes
        x = s * 0.102
        mb.oval(x, 0.206, 0.202, 0.046, 0.024, 0.066, INK, tilt_y=s * 0.04, n=14, m=8)
        mb.oval(x, 0.226, 0.195, 0.033, 0.008, 0.048, IRIS, tilt_y=s * 0.04, n=12)
        mb.oval(x, 0.234, 0.203, 0.021, 0.005, 0.036, INK)
        mb.oval(x - 0.012, 0.241, 0.226, 0.012, 0.003, 0.013, EYE_WHITE)
        mb.oval(x + 0.015, 0.236, 0.177, 0.006, 0.003, 0.006, EYE_GLINT, n=6, m=4)

        # Confident brows
        mb.strand([
            (s * 0.048, 0.216, 0.278, 0.008),
            (s * 0.090, 0.211, 0.294, 0.014),
            (s * 0.138, 0.188, 0.289, 0.011),
        ], mb.shade(HAIR, 0.74), 6)

    # Nose
    mb.oval(0.0, 0.219, 0.146, 0.031, 0.030, 0.023, SKIN)

    # Mouth
    if smile:
        mb.strand([
            (-0.044, 0.206, 0.098, 0.004),
            (-0.018, 0.213, 0.084, 0.006),
            (0.018, 0.213, 0.084, 0.006),
            (0.044, 0.206, 0.098, 0.004),
        ], LIP, 6)
        mb.oval(0.0, 0.214, 0.092, 0.029, 0.004, 0.009, TEETH)
    else:
        mb.strand([
            (-0.040, 0.208, 0.089, 0.004),
            (-0.010, 0.213, 0.087, 0.006),
            (0.020, 0.212, 0.090, 0.006),
            (0.042, 0.206, 0.098, 0.004),
        ], LIP, 6)

    if stubble:
        mb.lathe([
            (-0.006, 0.068, 0.070, 0.036),
            (0.024, 0.168, 0.134, 0.033),
            (0.064, 0.208, 0.162, 0.024),
        ], mb.shade(WHISKERS, 0.86), 20)

    # Short hair peeking below helmet back & sideburns
    mb.oval(0.0, -0.145, 0.115, 0.220, 0.090, 0.085, HAIR, n=14, m=6)
    for s in (-1, 1):
        mb.oval(s * 0.232, 0.055, 0.220, 0.028, 0.045, 0.075, HAIR)

    # 2. Football Helmet Shell (open front around +Y: angle pi/2 is +Y, so wrap pi/2 + 0.68 -> pi/2 + tau - 0.68)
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

    # Top dome cap so crown is completely solid
    mb.oval(0.0, -0.012, 0.542, 0.180, 0.160, 0.042, helmet_col, n=16, m=5)

    # Front brow bridge (joins left/right shell above eyes at Z=0.315..0.46)
    brow_rings = [
        (0.305, 0.315, 0.276),
        (0.375, 0.308, 0.270),
        (0.455, 0.276, 0.242),
        (0.520, 0.210, 0.184),
    ]
    mb.thick_arc_shell(brow_rings, pi * 0.5 - 0.85, pi * 0.5 + 0.85, steps=10, thickness=0.022, col=helmet_col, y_off=-0.012)

    # Center helmet stripe + side trim stripes (front brow over crown to back neck)
    mb.strand([
        (0.0, 0.252, 0.320, 0.026),
        (0.0, 0.205, 0.450, 0.028),
        (0.0, 0.060, 0.562, 0.030),
        (0.0, -0.145, 0.538, 0.030),
        (0.0, -0.268, 0.385, 0.028),
        (0.0, -0.278, 0.220, 0.026),
        (0.0, -0.242, 0.105, 0.024),
    ], stripe_col, 6)
    for s in (-1, 1):
        mb.strand([
            (s * 0.036, 0.248, 0.320, 0.008),
            (s * 0.036, 0.202, 0.448, 0.008),
            (s * 0.036, 0.060, 0.558, 0.008),
            (s * 0.036, -0.145, 0.534, 0.008),
            (s * 0.036, -0.264, 0.385, 0.008),
            (s * 0.036, -0.274, 0.220, 0.008),
        ], mask_col, 5)

        # Side ear hole vent + team decal oval
        mb.oval(s * 0.312, -0.015, 0.195, 0.012, 0.028, 0.028, INK, n=10, m=5)
        mb.oval(s * 0.312, -0.035, 0.310, 0.012, 0.062, 0.044, stripe_col, n=10, m=5)
        mb.oval(s * 0.318, -0.035, 0.310, 0.009, 0.042, 0.028, mask_col, n=10, m=5)

    # Optional tinted polycarbonate visor inside upper facemask
    if visor:
        v_rows = []
        for z, rx, ry in [(0.175, 0.238, 0.258), (0.285, 0.242, 0.262)]:
            row = []
            for j in range(11):
                a = pi * 0.5 - 0.65 + 1.30 * (j / 10)
                row.append((rx * cos(a), ry * sin(a), z))
            v_rows.append(row)
        mb.surface(v_rows, VISOR_TINT, closed=False, caps=False)

    # 3. Tubular Facemask Cage (clear of nose & eyes so face reads cleanly!)
    r_bar = 0.0105
    # Top brow attachment bar
    mb.strand([
        (-0.242, 0.175, 0.295, r_bar),
        (-0.185, 0.268, 0.288, r_bar),
        (0.0, 0.295, 0.286, r_bar),
        (0.185, 0.268, 0.288, r_bar),
        (0.242, 0.175, 0.295, r_bar),
    ], mask_col, 7)
    # Main mid horizontal bar (below eyes, across upper nose/cheek)
    mb.strand([
        (-0.255, 0.145, 0.148, r_bar),
        (-0.175, 0.275, 0.132, r_bar),
        (0.0, 0.308, 0.128, r_bar),
        (0.175, 0.275, 0.132, r_bar),
        (0.255, 0.145, 0.148, r_bar),
    ], mask_col, 7)
    # Lower jaw guard bar
    mb.strand([
        (-0.220, 0.135, 0.088, r_bar),
        (-0.145, 0.255, 0.052, r_bar),
        (0.0, 0.292, 0.045, r_bar),
        (0.145, 0.255, 0.052, r_bar),
        (0.220, 0.135, 0.088, r_bar),
    ], mask_col, 7)
    # Side clips & vertical nose/chin bars
    for s in (-1, 1):
        mb.strand([
            (s * 0.242, 0.175, 0.295, r_bar),
            (s * 0.255, 0.145, 0.148, r_bar),
            (s * 0.220, 0.135, 0.088, r_bar),
        ], mask_col, 6)
        mb.strand([
            (s * 0.095, 0.285, 0.130, r_bar * 0.9),
            (s * 0.085, 0.272, 0.050, r_bar * 0.9),
        ], mask_col, 6)
        if full_cage:
            # Extra outer cage vertical & eyebrow drop struts for linebacker
            mb.strand([
                (s * 0.185, 0.268, 0.288, r_bar * 0.9),
                (s * 0.175, 0.275, 0.132, r_bar * 0.9),
            ], mask_col, 6)
            mb.strand([
                (s * 0.145, 0.268, 0.132, r_bar * 0.85),
                (s * 0.135, 0.258, 0.052, r_bar * 0.85),
            ], mask_col, 6)
    if full_cage:
        # Center vertical nose/chin bar on full linebacker cage
        mb.strand([
            (0.0, 0.308, 0.128, r_bar * 0.9),
            (0.0, 0.292, 0.045, r_bar * 0.9),
        ], mask_col, 6)

    # 4. Chinstrap + Padded Chin Cup
    mb.oval(0.0, 0.165, 0.012, 0.062, 0.036, 0.026, LACE_WHITE, n=10, m=5)
    for s in (-1, 1):
        mb.strand([
            (s * 0.285, 0.045, 0.175, 0.008),
            (s * 0.205, 0.120, 0.075, 0.008),
            (s * 0.052, 0.165, 0.012, 0.008),
        ], LACE_WHITE, 5)
        mb.oval(s * 0.288, 0.045, 0.175, 0.010, 0.014, 0.014, mask_col)


def build_football_chest(mb, number_str, neck_roll=False, belt_towel=False):
    """Broad shoulder-pad American football jersey torso with front/back numerals."""
    # Padded torso shell (athletic waist -> broad shoulder pads)
    mb.lathe([
        (-0.020, 0.188, 0.140, 0.0),
        (0.065, 0.194, 0.144, 0.0),
        (0.240, 0.214, 0.156, 0.0),
        (0.375, 0.256, 0.172, 0.0),
        (0.455, 0.248, 0.158, 0.0),
        (0.502, 0.126, 0.116, 0.0),
    ], COAT, 22)

    # Sculpted shoulder pad pauldrons under the jersey
    for s in (-1, 1):
        mb.oval(s * 0.215, 0.0, 0.415, 0.062, 0.118, 0.076, COAT, tilt_y=-0.16 * s, n=12, m=7)

    # Neck
    mb.lathe([
        (0.470, 0.090, 0.084, 0.0),
        (0.568, 0.076, 0.074, 0.0),
    ], SKIN, 16)

    # Thick athletic V-neck jersey collar
    mb.band(0.482, 0.132, 0.120, 0.026, TRIM, n=22)
    for s in (-1, 1):
        mb.strand([
            (s * 0.105, 0.096, 0.494, 0.015),
            (s * 0.062, 0.138, 0.452, 0.015),
            (0.0, 0.168, 0.410, 0.015),
        ], TRIM, 6)

    if neck_roll:
        # Linebacker padded cowboy neck roll behind collar
        mb.lathe([
            (0.488, 0.146, 0.132, -0.022),
            (0.538, 0.152, 0.136, -0.025),
            (0.562, 0.130, 0.116, -0.022),
        ], mb.shade(PANTS, 0.85), 20)

    # Pelvis bridge + football belt with D-ring buckle
    mb.lathe([
        (-0.062, 0.184, 0.132, 0.0),
        (-0.018, 0.198, 0.146, 0.0),
        (0.035, 0.196, 0.148, 0.0),
    ], PANTS, 22)
    mb.band(0.012, 0.201, 0.152, 0.028, TRIM, n=22)
    mb.oval(0.0, 0.154, 0.026, 0.024, 0.010, 0.018, KNIT)

    if belt_towel:
        # QB sideline towel hanging on right hip (-X)
        mb.strand([
            (-0.192, 0.038, 0.018, 0.024),
            (-0.208, 0.045, -0.095, 0.030),
            (-0.214, 0.052, -0.215, 0.026),
        ], LACE_WHITE, 7)

    # Front & Back Jersey Numerals!
    mb.draw_number_text(number_str, +1, 0.255, 1.0, TRIM)
    mb.draw_number_text(number_str, -1, 0.265, 1.12, TRIM)


def build_player_parts(coll, config):
    """Builds all modular parts for an American Football player."""
    parts = {}
    mb = MeshBuilder()
    prefix = config["name"]

    # 1. Chest
    build_football_chest(mb, config["number"], neck_roll=config["neck_roll"], belt_towel=config["towel"])
    parts["Chest"] = mb.build_mesh(f"{prefix}_Chest", coll)

    # 2. Head + Helmet
    build_head_with_helmet(
        mb,
        helmet_col=config["helmet_col"],
        stripe_col=config["stripe_col"],
        mask_col=config["mask_col"],
        jaw_width=config["jaw"],
        cheek_width=config["cheek"],
        smile=config["smile"],
        eye_black=config["eye_black"],
        visor=config["visor"],
        full_cage=config["full_cage"],
        stubble=config["stubble"],
    )
    parts["Head"] = mb.build_mesh(f"{prefix}_Head", coll)

    # 3. Upper Arms (short football jersey sleeves with elastic cuff bands & stripes)
    for s in (-1, 1):
        side = "Arm_L" if s > 0 else "Arm_R"
        mb.lathe([
            (0.056, 0.046, 0.052, 0.0),
            (0.034, 0.072, 0.080, 0.0),
            (-0.030, 0.088, 0.094, 0.0),
            (-0.115, 0.078, 0.085, 0.0),
            (-0.168, 0.074, 0.079, 0.0),
        ], COAT, 16)
        # Elastic jersey sleeve stripes
        mb.band(-0.172, 0.076, 0.081, 0.024, TRIM, n=16)
        mb.band(-0.142, 0.077, 0.082, 0.016, KNIT, n=16)
        # Exposed athletic bicep
        mb.lathe([
            (-0.165, 0.064, 0.069, 0.0),
            (-0.282, 0.062, 0.066, 0.0),
        ], SKIN, 14)
        # Bicep / elbow compression band for LB
        if config["elbow_pad"]:
            mb.band(-0.278, 0.068, 0.072, 0.065, KNIT, n=14)
            mb.oval(s * 0.025, -0.052, -0.258, 0.038, 0.028, 0.034, mb.shade(PANTS, 0.8), n=10, m=5)
        parts[side] = mb.build_mesh(f"{prefix}_{side}", coll)

    # 4. Forearms + Hands (Play-caller wristband for QB / Padded Gloves for LB)
    for s in (-1, 1):
        side = "Hand_L" if s > 0 else "Hand_R"
        mb.lathe([
            (0.015, 0.058, 0.063, 0.0),
            (-0.098, 0.064, 0.072, 0.0),
            (-0.233, 0.045, 0.052, 0.0),
        ], SKIN, 14)

        if config["play_wrist"] and s > 0:
            # QB wrist play-caller sleeve on left forearm
            mb.band(-0.175, 0.058, 0.064, 0.078, KNIT, n=14)
            mb.oval(0.052, 0.015, -0.136, 0.014, 0.036, 0.030, LACE_WHITE, n=8, m=5)
        elif config["gloves"]:
            # Sticky receiver/linebacker cuff
            mb.band(-0.232, 0.050, 0.056, 0.038, TRIM, n=14)
        else:
            mb.band(-0.235, 0.049, 0.055, 0.034, TRIM, n=14)

        hand_col = KNIT if config["gloves"] else SKIN
        palm_col = TRIM if config["gloves"] else SKIN
        mb.oval(0.0, 0.0, -0.281, 0.051, 0.060, 0.081, hand_col, n=10, m=6)
        if config["gloves"]:
            mb.oval(-s * 0.012, 0.014, -0.283, 0.044, 0.048, 0.072, palm_col, n=10, m=6)
        mb.oval(-s * 0.032, 0.043, -0.267, 0.026, 0.032, 0.046, palm_col, n=8, m=5)
        parts[side] = mb.build_mesh(f"{prefix}_{side}", coll)

    # 5. Thighs (Football pants with thigh pads & twin side stripes)
    for s in (-1, 1):
        side = "Thigh_L" if s > 0 else "Thigh_R"
        mb.lathe([
            (0.072, 0.106, 0.128, 0.0),
            (-0.055, 0.108, 0.126, 0.0),
            (-0.230, 0.106, 0.118, 0.0),
            (-0.376, 0.094, 0.100, 0.0),
        ], PANTS, 18)
        # Integrated thigh pad contour on front thigh
        mb.oval(0.0, 0.098, -0.175, 0.062, 0.024, 0.086, mb.shade(PANTS, 1.05), n=10, m=6)
        # Outer twin side stripes down thigh
        mb.strand([
            (s * 0.105, 0.014, 0.055, 0.009),
            (s * 0.106, 0.014, -0.145, 0.009),
            (s * 0.096, 0.014, -0.365, 0.009),
        ], TRIM, 6)
        mb.strand([
            (s * 0.105, -0.014, 0.055, 0.009),
            (s * 0.106, -0.014, -0.145, 0.009),
            (s * 0.096, -0.014, -0.365, 0.009),
        ], KNIT, 6)
        parts[side] = mb.build_mesh(f"{prefix}_{side}", coll)

    # 6. Calves (Pants to below knee + knee pad + high socks + spatted football cleats)
    for s in (-1, 1):
        side = "Calf_L" if s > 0 else "Calf_R"
        # Pants down to just below knee
        mb.lathe([
            (0.036, 0.094, 0.098, 0.0),
            (-0.075, 0.096, 0.096, 0.0),
        ], PANTS, 18)
        # Knee pad contour
        mb.oval(0.0, 0.085, -0.022, 0.054, 0.022, 0.046, mb.shade(PANTS, 1.06), n=10, m=5)
        # Side stripe continuation on knee
        mb.strand([
            (s * 0.094, 0.012, 0.028, 0.008),
            (s * 0.096, 0.012, -0.068, 0.008),
        ], TRIM, 6)
        # High athletic football socks
        mb.lathe([
            (-0.068, 0.092, 0.092, 0.0),
            (-0.145, 0.096, 0.094, 0.0),
            (-0.310, 0.084, 0.082, 0.0),
            (-0.365, 0.082, 0.080, 0.0),
        ], COAT, 18)
        mb.band(-0.105, 0.097, 0.095, 0.022, TRIM, n=18)

        # Mid-cut American football cleats (with optional white ankle spat tape)
        boot_col = LACE_WHITE if config["spats"] else INK
        if config["spats"]:
            mb.band(-0.340, 0.088, 0.086, 0.072, LACE_WHITE, n=16)
        mb.oval(0.0, 0.062, -0.366, 0.090, 0.158, 0.060, boot_col, n=14, m=8)
        mb.oval(0.0, -0.048, -0.360, 0.084, 0.052, 0.054, COAT, n=12, m=6)
        for sb in (-1, 1):
            mb.strand([
                (sb * 0.084, 0.005, -0.346, 0.008),
                (sb * 0.086, 0.065, -0.374, 0.008),
            ], TRIM, 6)
        for j in range(3):
            mb.strand([
                (-0.042, 0.082 + j * 0.024, -0.310 - j * 0.011, 0.006),
                (0.042, 0.082 + j * 0.024, -0.310 - j * 0.011, 0.006),
            ], TRIM if config["spats"] else LACE_WHITE, 5)
        mb.oval(0.0, 0.064, -0.405, 0.093, 0.162, 0.018, TRIM, n=14, m=5)
        # Molded cleat studs
        for sx in (-0.046, 0.046):
            for sy in (-0.035, 0.075, 0.145):
                mb.lathe([
                    (-0.412, 0.016, 0.016, sy, sx),
                    (-0.432, 0.011, 0.011, sy, sx),
                ], INK, 6)
        parts[side] = mb.build_mesh(f"{prefix}_{side}", coll)

    return parts


def build_american_football(coll, length=0.285, width=0.165):
    """Prolate spheroid American football with white tip stripes & raised laces."""
    mb = MeshBuilder()
    half_l = length * 0.5
    half_w = width * 0.5
    rings = []
    steps = 16
    for k in range(steps + 1):
        u = (k / steps) * 2.0 - 1.0  # -1..+1 along X
        r = max(0.004, half_w * math.sqrt(max(0.0, 1.0 - u * u)) * (1.0 - 0.14 * abs(u) ** 1.5))
        rings.append((u * half_l, r))

    # Build horizontal lathe along X
    n = 16
    rows = []
    for k in range(steps):
        x0, r0 = rings[k]
        x1, r1 = rings[k + 1]
        u_mid = abs((x0 + x1) * 0.5 / half_l)
        col = LACE_WHITE if 0.56 < u_mid < 0.70 else LEATHER
        r_row0 = [(x0, r0 * cos(t * tau / n), r0 * sin(t * tau / n)) for t in range(n)]
        r_row1 = [(x1, r1 * cos(t * tau / n), r1 * sin(t * tau / n)) for t in range(n)]
        mb.surface([r_row0, r_row1], col, closed=True, caps=(k == 0 or k == steps - 1))

    # Top spine + 6 cross-laces
    mb.strand([(-0.068, 0.0, half_w * 0.96, 0.006), (0.068, 0.0, half_w * 0.96, 0.006)], LACE_WHITE, 5)
    for i in range(6):
        lx = -0.050 + i * 0.020
        lz = half_w * math.sqrt(max(0.0, 1.0 - (lx / half_l) ** 2)) * 0.98
        mb.strand([(lx, -0.022, lz, 0.0045), (lx, 0.0, lz + 0.005, 0.0045), (lx, 0.022, lz, 0.0045)], LACE_WHITE, 5)

    return mb.build_mesh("AmericanFootball", coll)


def assemble_rig(name, parts, x_offset, coll):
    """Parents parts using exact resident.gd pivot offsets (slight wider arm X for shoulder pads)."""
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
        arm.location = (0.232 * s, 0.0, 0.415)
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


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene

    qb_coll = bpy.data.collections.new("QB")
    lb_coll = bpy.data.collections.new("LB")
    props_coll = bpy.data.collections.new("Props")
    for c in (qb_coll, lb_coll, props_coll):
        scene.collection.children.link(c)

    qb_parts = build_player_parts(qb_coll, {
        "name": "QB",
        "number": "12",
        "helmet_col": PANTS,
        "stripe_col": COAT,
        "mask_col": KNIT,
        "jaw": 0.146,
        "cheek": 0.220,
        "smile": True,
        "eye_black": False,
        "visor": False,
        "full_cage": False,
        "stubble": False,
        "neck_roll": False,
        "towel": True,
        "elbow_pad": False,
        "play_wrist": True,
        "gloves": False,
        "spats": False,
    })

    lb_parts = build_player_parts(lb_coll, {
        "name": "LB",
        "number": "55",
        "helmet_col": COAT,
        "stripe_col": TRIM,
        "mask_col": KNIT,
        "jaw": 0.166,
        "cheek": 0.230,
        "smile": False,
        "eye_black": True,
        "visor": True,
        "full_cage": True,
        "stubble": True,
        "neck_roll": True,
        "towel": False,
        "elbow_pad": True,
        "play_wrist": False,
        "gloves": True,
        "spats": True,
    })

    ball = build_american_football(props_coll)
    ball.location = (-0.28, 0.24, 0.085)
    ball.rotation_euler = (0.0, 0.0, radians(35))

    assemble_rig("QB", qb_parts, -0.48, qb_coll)
    assemble_rig("LB", lb_parts, 0.48, lb_coll)

    bpy.ops.export_scene.gltf(
        filepath=str(HERE / "AmericanFootballPlayers.glb"),
        export_format="GLB",
        export_yup=True,
        export_vertex_color="ACTIVE",
        export_apply=False,
    )

    apply_preview_materials(list(qb_parts.values()), PALETTES["QB"], "QB")
    apply_preview_materials(list(lb_parts.values()), PALETTES["LB"], "LB")
    apply_preview_materials([ball], PALETTES["QB"], "Ball")

    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            space = area.spaces.active
            space.shading.color_type = "MATERIAL"
            space.overlay.show_overlays = False

    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "AmericanFootballPlayers.blend"), compress=True)
    print("Saved AmericanFootballPlayers.blend and AmericanFootballPlayers.glb")


if __name__ == "__main__":
    main()
