"""Build WorldBuilder-style Music Industry Venues, Stages, Studios, Effects & Instruments.

Includes:
  - Main Arena Concert Stage: Overhead box truss, LED EQ backdrop wall, amp stacks,
    wedge monitors, drum riser + 5-piece kit, 4 Pyro Flame Jets, 2 Smoke Machines + fog
    plumes, and 8 multi-color Laser Light Beams.
  - Club / Acoustic Stage: Warm wood stage, velvet backdrop, Grand Piano, mic & sax stands.
  - Recording Studio Complex: Cutaway Control Room (mixing console, dual monitors,
    rack gear, producer chair, gold/platinum records) + Glass-windowed Tracking Room
    (vocal booth with condenser mic + pop filter, studio headphones, acoustic panels).
  - Standalone Instrument Showcase: Strat Guitar, Flying V, Acoustic, Bass, Keytar,
    Synthesizer, Drum Kit, Saxophone, Trumpet, DJ Turntable Deck, Chrome Mic, Boombox.

Outputs MusicVenues_Stages_Studios.blend and MusicVenues_Stages_Studios.glb.
Run with:
  blender --background --factory-startup --python-exit-code 1 --python tools/blender/MusicIndustry/build_venues_and_gear.py
"""
from pathlib import Path
import math
from math import sin, cos, pi, tau, radians
import bpy
import bmesh
from mathutils import Vector

HERE = Path(__file__).resolve().parent

SKIN, HAIR, COAT, PANTS, TRIM, IRIS, KNIT, WHISKERS, BLUSH = range(1, 10)
INK = "201e2b"
STEEL_GREY = "7c8594"
STEEL_DARK = "363c4a"
CHROME = "cfd7e3"
WOOD_WARM = "9c6438"
WOOD_DARK = "5a3822"
GOLD = "ebb944"
RED = "c43832"
BLUE = "296ce8"
TEAL = "14c4b2"
PURPLE = "7c42c4"
IVORY = "f0ece1"
PYRO_OUT = "eb4c1e"
PYRO_MID = "f59e24"
PYRO_CORE = "fff099"
SMOKE_COL = "cfdbe6"
LASER_CYAN = "18f0e8"
LASER_MAGENTA = "f028b8"
LASER_LIME = "6cf028"
LASER_GOLD = "ffd838"
GLASS_CLEAR = "9bc7d9"
FOAM_DARK = "2f3442"
VELVET_RED = "7a222b"

PREVIEW_PAL = {
    SKIN: "edb18c", HAIR: "462e27", COAT: TEAL, PANTS: INK,
    TRIM: GOLD, IRIS: "5684b5", KNIT: RED, WHISKERS: "462e27", BLUSH: "d88269",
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


# =========================================================================
# INSTRUMENT BUILDERS (reusable both standalone and inside stages/studios)
# =========================================================================
def add_guitar(mb, ox, oy, oz, kind="strat", col=RED, stand=True):
    """Adds Strat, Flying V, Bass, or Acoustic guitar at (ox, oy, oz)."""
    if stand:
        mb.rod((ox, oy, oz), (ox - 0.14, oy + 0.14, oz), 0.015, INK, 6)
        mb.rod((ox, oy, oz), (ox + 0.14, oy + 0.14, oz), 0.015, INK, 6)
        mb.rod((ox, oy, oz), (ox, oy - 0.16, oz), 0.015, INK, 6)
        mb.rod((ox, oy - 0.04, oz), (ox, oy - 0.04, oz + 0.72), 0.016, INK, 6)
    bz = oz + 0.34
    if kind == "flyingv":
        mb.box(ox - 0.10, oy, bz, 0.12, 0.05, 0.44, col, tilt_y=radians(-22))
        mb.box(ox + 0.10, oy, bz, 0.12, 0.05, 0.44, col, tilt_y=radians(22))
        mb.box(ox, oy + 0.03, bz + 0.12, 0.14, 0.02, 0.18, IVORY)
    elif kind == "acoustic":
        mb.oval(ox, oy, bz - 0.04, 0.21, 0.075, 0.18, WOOD_WARM, n=14, m=6)
        mb.oval(ox, oy, bz + 0.14, 0.16, 0.075, 0.14, WOOD_WARM, n=14, m=6)
        mb.oval(ox, oy + 0.075, bz + 0.09, 0.06, 0.012, 0.06, WOOD_DARK, n=12, m=4)
    else:
        mb.oval(ox, oy, bz + 0.02, 0.17, 0.045, 0.22, col, n=14, m=6)
        mb.oval(ox + 0.02, oy + 0.042, bz + 0.02, 0.11, 0.012, 0.14, IVORY, n=12, m=5)
        mb.box(ox, oy + 0.048, bz + 0.02, 0.07, 0.015, 0.025, CHROME)
    neck_len = 0.65 if kind == "bass" else 0.52
    mb.box(ox, oy, bz + 0.22 + neck_len * 0.5, 0.052, 0.032, neck_len, WOOD_WARM)
    mb.box(ox, oy, bz + 0.22 + neck_len + 0.06, 0.075, 0.030, 0.13, col if kind != "acoustic" else WOOD_DARK)


def add_drum_kit(mb, ox, oy, oz, shell_col=RED):
    # Bass kick drum
    mb.oval(ox, oy, oz + 0.34, 0.34, 0.26, 0.34, shell_col, n=16, m=6)
    mb.oval(ox, oy + 0.24, oz + 0.34, 0.30, 0.04, 0.30, IVORY, n=16, m=4)
    # Snare + Floor Tom + Rack Toms
    mb.lathe([(oz + 0.48, 0.19, 0.19, oy + 0.08, ox - 0.38), (oz + 0.64, 0.19, 0.19, oy + 0.08, ox - 0.38)], CHROME, 14)
    mb.rod((ox - 0.38, oy + 0.08, oz), (ox - 0.38, oy + 0.08, oz + 0.48), 0.016, STEEL_GREY, 6)
    mb.lathe([(oz + 0.28, 0.23, 0.23, oy - 0.08, ox + 0.44), (oz + 0.62, 0.23, 0.23, oy - 0.08, ox + 0.44)], shell_col, 14)
    for tx in (-0.16, 0.16):
        mb.lathe([(oz + 0.68, 0.15, 0.15, oy, ox + tx), (oz + 0.84, 0.15, 0.15, oy, ox + tx)], shell_col, 12)
    # Hi-hat + 2 Crash/Ride Cymbals!
    for cx, cy, ch, cr in [(-0.56, 0.22, 0.96, 0.22), (-0.42, -0.18, 1.18, 0.26), (0.48, -0.14, 1.15, 0.28)]:
        mb.rod((ox + cx, oy + cy, oz), (ox + cx, oy + cy, oz + ch), 0.014, CHROME, 6)
        mb.oval(ox + cx, oy + cy, oz + ch, cr, cr, 0.016, GOLD, tilt_x=radians(10), n=14, m=4)
    # Throne stool
    mb.rod((ox, oy - 0.55, oz), (ox, oy - 0.55, oz + 0.48), 0.022, STEEL_DARK, 8)
    mb.oval(ox, oy - 0.55, oz + 0.50, 0.18, 0.18, 0.05, INK, n=12, m=4)


def add_grand_piano(mb, ox, oy, oz):
    # Legs
    for lx, ly in [(-0.62, 0.42), (0.62, 0.42), (0.0, -0.68)]:
        mb.rod((ox + lx, oy + ly, oz), (ox + lx, oy + ly, oz + 0.72), 0.042, INK, 8)
    # Curved body + keybed
    mb.box(ox, oy + 0.28, oz + 0.82, 1.38, 0.55, 0.22, INK)
    mb.oval(ox, oy - 0.22, oz + 0.82, 0.66, 0.56, 0.11, INK, n=16, m=5)
    # Propped lid!
    mb.box(ox, oy - 0.08, oz + 1.15, 1.28, 1.05, 0.04, INK, tilt_x=radians(-24))
    mb.rod((ox + 0.52, oy - 0.35, oz + 0.90), (ox + 0.52, oy - 0.35, oz + 1.36), 0.016, GOLD, 6)
    # Keyboard + Music desk + Bench
    mb.box(ox, oy + 0.62, oz + 0.78, 1.22, 0.24, 0.06, IVORY)
    mb.box(ox, oy + 0.42, oz + 1.02, 0.62, 0.03, 0.24, IVORY)
    mb.box(ox, oy + 1.02, oz + 0.48, 0.82, 0.34, 0.06, INK)
    for bx in (-0.34, 0.34):
        mb.rod((ox + bx, oy + 1.02, oz), (ox + bx, oy + 1.02, oz + 0.46), 0.025, INK, 6)


def add_keyboard_stand(mb, ox, oy, oz, col=TEAL):
    for s in (-1, 1):
        mb.rod((ox + s * 0.42, oy - 0.22, oz), (ox + s * 0.42, oy + 0.22, oz + 0.76), 0.020, STEEL_DARK, 6)
        mb.rod((ox + s * 0.42, oy + 0.22, oz), (ox + s * 0.42, oy - 0.22, oz + 0.76), 0.020, STEEL_DARK, 6)
    mb.box(ox, oy, oz + 0.80, 1.15, 0.36, 0.08, col)
    mb.box(ox, oy + 0.08, oz + 0.84, 1.05, 0.16, 0.03, IVORY)
    mb.box(ox, oy - 0.10, oz + 0.85, 1.05, 0.10, 0.02, INK)


def add_mic_stand(mb, ox, oy, oz, vintage=False):
    mb.oval(ox, oy, oz + 0.02, 0.16, 0.16, 0.03, STEEL_DARK, n=12, m=4)
    mb.rod((ox, oy, oz + 0.02), (ox, oy, oz + 1.42), 0.016, CHROME, 8)
    if vintage:
        mb.oval(ox, oy, oz + 1.48, 0.048, 0.042, 0.068, CHROME, n=10, m=6)
    else:
        mb.rod((ox, oy - 0.18, oz + 1.38), (ox, oy + 0.24, oz + 1.48), 0.012, INK, 6)
        mb.oval(ox, oy + 0.26, oz + 1.49, 0.032, 0.032, 0.038, STEEL_GREY, n=8, m=5)


def add_pyro_jet(mb, ox, oy, oz, scale=1.0):
    """Stage pyrotechnic mortar canister + multi-layered faceted flame plume."""
    mb.lathe([(oz, 0.14 * scale, 0.14 * scale, oy, ox), (oz + 0.24 * scale, 0.14 * scale, 0.14 * scale, oy, ox)], STEEL_DARK, 10)
    mb.cone(ox, oy, oz + 0.22 * scale, 0.12 * scale, 0.36 * scale, 1.25 * scale, PYRO_OUT, n=10)
    mb.cone(ox, oy, oz + 0.22 * scale, 0.09 * scale, 0.24 * scale, 0.92 * scale, PYRO_MID, n=10)
    mb.cone(ox, oy, oz + 0.22 * scale, 0.06 * scale, 0.14 * scale, 0.58 * scale, PYRO_CORE, n=8)
    # Upper flame lick orbs
    for lz, lr, lc in [(1.55, 0.24, PYRO_OUT), (1.82, 0.16, PYRO_MID), (1.15, 0.18, PYRO_CORE)]:
        mb.oval(ox + 0.04 * scale, oy, oz + lz * scale, lr * scale, lr * scale, lr * 1.4 * scale, lc, n=8, m=5)


def add_smoke_machine(mb, ox, oy, oz, dir_y=1.0):
    """Wheeled stage fogger machine + billowing low-poly smoke clouds."""
    mb.box(ox, oy, oz + 0.16, 0.38, 0.52, 0.28, STEEL_DARK)
    mb.box(ox, oy + dir_y * 0.28, oz + 0.18, 0.16, 0.08, 0.14, STEEL_GREY)
    for k, (dx, dy, dz, r) in enumerate([
        (0.0, 0.55, 0.22, 0.18), (-0.15, 0.92, 0.26, 0.25), (0.18, 1.05, 0.24, 0.23),
        (0.0, 1.42, 0.28, 0.32), (-0.28, 1.65, 0.22, 0.26), (0.30, 1.75, 0.22, 0.28),
    ]):
        mb.oval(ox + dx, oy + dir_y * dy, oz + dz, r * 1.2, r * 1.1, r * 0.78, SMOKE_COL, n=10, m=5)


# =========================================================================
# 1. CONCERT STAGES (Main Arena Stage + Acoustic Club Stage)
# =========================================================================
def build_stages(coll):
    out = {}

    # A) MAIN ARENA STAGE (Geometry + separate Laser Beams object for cool translucent glow!)
    mb = MeshBuilder()
    # Stage deck (9.6m wide x 5.4m deep x 1.05m high) + front steps
    mb.box(0.0, 0.0, 0.52, 9.6, 5.4, 1.04, INK)
    mb.box(0.0, 0.0, 1.06, 9.4, 5.2, 0.06, STEEL_DARK)
    mb.box(0.0, 2.74, 0.55, 9.6, 0.08, 0.98, TEAL)  # Front stage trim fascia
    for sx in (-4.4, 4.4):
        for st in range(3):
            mb.box(sx, 2.95 + st * 0.32, 0.85 - st * 0.30, 1.0, 0.34, 0.28, STEEL_GREY)

    # Back LED Equalizer Wall!
    mb.box(0.0, -2.25, 3.25, 7.2, 0.24, 3.4, INK)
    eq_cols = [TEAL, BLUE, PURPLE, RED, GOLD, TEAL, PURPLE, BLUE, RED, GOLD]
    for i in range(10):
        bx = -2.9 + i * 0.64
        bh = 1.1 + 1.4 * abs(sin(i * 1.3))
        mb.box(bx, -2.08, 1.85 + bh * 0.5, 0.44, 0.06, bh, eq_cols[i])

    # Overhead Box Truss Rig (4 corner towers + spanning rafters)
    for tx in (-4.45, 4.45):
        for ty in (-2.35, 2.35):
            mb.rod((tx, ty, 1.08), (tx, ty, 5.55), 0.14, STEEL_GREY, 8)
    for ty in (-2.35, 2.35):
        mb.rod((-4.55, ty, 5.45), (4.55, ty, 5.45), 0.14, STEEL_GREY, 8)
    for tx in (-4.45, 0.0, 4.45):
        mb.rod((tx, -2.45, 5.45), (tx, 2.45, 5.45), 0.12, STEEL_GREY, 8)

    # Overhead Laser Projectors + Moving-Head Spot Cans
    for lx in (-3.2, -1.6, 0.0, 1.6, 3.2):
        mb.box(lx, 2.35, 5.15, 0.26, 0.26, 0.28, STEEL_DARK)
        mb.oval(lx, 2.35, 4.98, 0.10, 0.10, 0.06, [LASER_CYAN, LASER_MAGENTA, LASER_GOLD, LASER_LIME, LASER_CYAN][int((lx + 3.2) / 1.6) % 5])

    # Marshall-style Amp Stacks + Line-Array Speakers
    for s in (-1, 1):
        mb.box(s * 3.45, -1.45, 1.85, 1.15, 0.65, 1.55, INK)
        mb.box(s * 3.45, -1.10, 1.85, 1.02, 0.04, 1.42, STEEL_DARK)
        mb.box(s * 3.45, -1.45, 2.75, 1.12, 0.58, 0.38, GOLD)
        # Hanging Line-Array PA Speaker Clusters
        for sy_idx in range(3):
            mb.box(s * 4.45, 2.35, 4.65 - sy_idx * 0.42, 0.72, 0.52, 0.34, INK, tilt_x=radians(10 * sy_idx))

    # Drum Riser + 5-Piece Drum Kit + Floor Wedge Monitors + Mics + Guitars!
    mb.box(0.0, -0.55, 1.24, 2.6, 2.0, 0.36, STEEL_DARK)
    add_drum_kit(mb, 0.0, -0.55, 1.42, shell_col=TEAL)
    for mx in (-2.2, -0.8, 0.8, 2.2):
        mb.box(mx, 2.15, 1.22, 0.52, 0.38, 0.26, INK, tilt_x=radians(-32))
    add_mic_stand(mb, 0.0, 1.65, 1.09, vintage=True)
    add_guitar(mb, -2.55, 0.35, 1.09, kind="flyingv", col=RED)
    add_guitar(mb, 2.55, 0.35, 1.09, kind="bass", col=BLUE)

    # 4 PYRO FLAME JETS along front edge + 2 SMOKE MACHINES!
    for px in (-3.3, -1.4, 1.4, 3.3):
        add_pyro_jet(mb, px, 2.35, 1.09, scale=0.95)
    for sx in (-2.5, 2.5):
        add_smoke_machine(mb, sx, 2.15, 1.09, dir_y=-1.0)

    out["ArenaStage"] = mb.build_mesh("Stage_MainArena", coll)

    # Laser Light Beams (separate mesh so Blend preview can make them glowing/translucent!)
    mb_l = MeshBuilder()
    beam_specs = [
        (-3.2, 2.35, 5.05, -1.2, 0.2, 1.15, LASER_CYAN),
        (-3.2, 2.35, 5.05, -4.0, 1.5, 1.15, LASER_MAGENTA),
        (-1.6, 2.35, 5.05,  0.8, -0.8, 1.15, LASER_LIME),
        (-1.6, 2.35, 5.05, -2.8, -1.2, 1.15, LASER_CYAN),
        ( 0.0, 2.35, 5.05, -1.5, 1.2, 1.15, LASER_GOLD),
        ( 0.0, 2.35, 5.05,  1.5, 1.2, 1.15, LASER_MAGENTA),
        ( 1.6, 2.35, 5.05, -0.8, -0.8, 1.15, LASER_CYAN),
        ( 3.2, 2.35, 5.05,  4.0, 1.5, 1.15, LASER_LIME),
    ]
    for x0, y0, z0, x1, y1, z1, col in beam_specs:
        mb_l.strand([(x0, y0, z0, 0.028), (x1, y1, z1, 0.14)], col, 8)
    out["Lasers"] = mb_l.build_mesh("Stage_LaserBeams", coll)

    # B) ACOUSTIC / CLUB STAGE
    mb = MeshBuilder()
    mb.box(0.0, 0.0, 0.34, 5.2, 3.4, 0.68, WOOD_DARK)
    mb.box(0.0, 0.0, 0.70, 5.0, 3.2, 0.05, WOOD_WARM)
    mb.box(0.0, -1.55, 2.10, 5.0, 0.16, 2.75, VELVET_RED)
    for cx in (-2.2, -1.4, -0.6, 0.6, 1.4, 2.2):
        mb.rod((cx, -1.44, 0.72), (cx, -1.44, 3.42), 0.11, "621b22", 8)
    mb.oval(0.0, -1.38, 2.85, 0.42, 0.06, 0.42, GOLD, n=12, m=4)  # Club Emblem
    add_grand_piano(mb, -1.15, -0.15, 0.72)
    add_mic_stand(mb, 0.95, 0.75, 0.72, vintage=True)
    add_guitar(mb, 1.75, -0.35, 0.72, kind="acoustic", col=WOOD_WARM)
    out["ClubStage"] = mb.build_mesh("Stage_AcousticClub", coll)
    return out


# =========================================================================
# 2. RECORDING STUDIO COMPLEX (Control Room + Tracking Room)
# =========================================================================
def build_recording_studio(coll):
    mb = MeshBuilder()
    # Floor & Cutaway Acoustic Walls (8.4m wide x 4.6m deep)
    mb.box(0.0, 0.0, 0.06, 8.6, 4.8, 0.12, WOOD_WARM)
    mb.box(0.0, -2.35, 1.45, 8.6, 0.14, 2.80, FOAM_DARK)   # Back wall
    mb.box(-4.25, 0.0, 1.45, 0.14, 4.8, 2.80, FOAM_DARK)  # Left wall
    mb.box(4.25, 0.0, 1.45, 0.14, 4.8, 2.80, FOAM_DARK)   # Right wall
    # Partition wall between Control Room (X < 0) and Tracking Room (X > 0) with big Glass Window!
    mb.box(0.0, 0.0, 0.55, 0.18, 4.6, 1.0, WOOD_DARK)
    mb.box(0.0, 0.0, 2.35, 0.18, 4.6, 0.9, WOOD_DARK)
    mb.box(0.0, -1.65, 1.45, 0.18, 1.3, 1.1, WOOD_DARK)
    mb.box(0.0, 1.65, 1.45, 0.18, 1.3, 1.1, WOOD_DARK)
    mb.box(0.0, 0.0, 1.45, 0.05, 2.0, 1.0, GLASS_CLEAR)   # Observation window

    # Acoustic Foam Pyramid Panels + Gold/Platinum Records on Back Wall (non-overlapping Z)
    for ix in range(-3, 4):
        if ix != 0:
            mb.box(ix * 1.1, -2.24, 1.42, 0.65, 0.06, 0.72, STEEL_DARK)
    for rx in (-3.2, -2.4, -1.6):
        mb.box(rx, -2.24, 2.34, 0.48, 0.04, 0.48, INK)
        mb.oval(rx, -2.20, 2.34, 0.17, 0.02, 0.17, GOLD if rx < -2.3 else CHROME, n=14, m=4)

    # --- CONTROL ROOM (Left: X = -4.0 .. -0.3) ---
    # Mixing Console Desk + Fader Banks + Dual Studio Monitors + Rackmount Outboard Gear
    mb.box(-2.15, -0.55, 0.72, 2.45, 1.05, 0.12, WOOD_DARK)
    for lx in (-3.25, -1.05):
        mb.box(lx, -0.55, 0.36, 0.12, 0.92, 0.68, STEEL_DARK)
    mb.box(-2.15, -0.45, 0.84, 1.85, 0.72, 0.14, STEEL_GREY, tilt_x=radians(14))
    for fx in range(-6, 7):
        mb.box(-2.15 + fx * 0.12, -0.40, 0.92, 0.03, 0.42, 0.03, INK, tilt_x=radians(14))
        mb.box(-2.15 + fx * 0.12, -0.38 + (fx % 3) * 0.05, 0.95, 0.05, 0.04, 0.04, RED if fx % 4 == 0 else TEAL)
    # Meter Bridge + Studio Monitor Speakers + Dual DAW Screens
    for sx in (-3.05, -1.25):
        mb.box(sx, -0.92, 1.15, 0.34, 0.34, 0.48, INK)
        mb.oval(sx, -0.74, 1.06, 0.11, 0.02, 0.11, GOLD, n=12, m=4)
        mb.oval(sx, -0.74, 1.26, 0.06, 0.02, 0.06, STEEL_GREY, n=10, m=4)
    for dx in (-2.42, -1.88):
        mb.box(dx, -0.92, 1.12, 0.48, 0.04, 0.32, INK)
        mb.box(dx, -0.89, 1.12, 0.42, 0.02, 0.26, BLUE)
    # Producer Swivel Chair
    mb.rod((-2.15, 0.35, 0.12), (-2.15, 0.35, 0.52), 0.035, CHROME, 8)
    mb.box(-2.15, 0.35, 0.54, 0.52, 0.48, 0.08, INK)
    mb.box(-2.15, 0.58, 0.88, 0.48, 0.08, 0.62, INK)

    # --- TRACKING ROOM (Right: X = +0.3 .. +4.0) ---
    # Vocal Booth Corner + Condenser Mic + Pop Filter + Studio Headphones
    mb.box(1.15, -1.45, 0.14, 1.35, 1.35, 0.04, RED)  # Studio rug
    add_mic_stand(mb, 1.15, -1.45, 0.16, vintage=False)
    mb.oval(1.15, -1.25, 1.62, 0.075, 0.012, 0.075, INK, n=12, m=4)  # Pop filter!
    # Recording Drum Kit + Keyboard Workstation + Guitar Amp
    add_drum_kit(mb, 2.75, -0.95, 0.12, shell_col=GOLD)
    add_keyboard_stand(mb, 2.65, 1.15, 0.12, col=INK)
    mb.box(1.05, 1.25, 0.45, 0.68, 0.44, 0.68, INK)  # Studio amp
    mb.box(1.05, 1.02, 0.45, 0.58, 0.03, 0.58, WOOD_WARM)

    return mb.build_mesh("Studio_Complex", coll)


# =========================================================================
# 3. STANDALONE INSTRUMENT SHOWCASE
# =========================================================================
def build_instruments(coll):
    inst = {}
    configs = [
        ("Strat", lambda mb: add_guitar(mb, 0, 0, 0, "strat", RED)),
        ("FlyingV", lambda mb: add_guitar(mb, 0, 0, 0, "flyingv", PURPLE)),
        ("Acoustic", lambda mb: add_guitar(mb, 0, 0, 0, "acoustic", WOOD_WARM)),
        ("Bass", lambda mb: add_guitar(mb, 0, 0, 0, "bass", TEAL)),
        ("Keytar", lambda mb: (
            # Stand legs under keytar
            mb.rod((0, 0, 0), (-0.22, 0.16, 0), 0.015, INK, 6),
            mb.rod((0, 0, 0), (0.22, 0.16, 0), 0.015, INK, 6),
            mb.rod((0, 0, 0), (0, -0.18, 0), 0.015, INK, 6),
            mb.rod((0, -0.02, 0), (0, -0.02, 0.62), 0.018, INK, 6),
            # Angled body (+15° tilt_y raises +X end cleanly)
            mb.box(0, 0, 0.66, 0.82, 0.24, 0.07, RED, tilt_y=radians(15)),
            mb.box(-0.08, 0.04, 0.68, 0.56, 0.12, 0.03, IVORY, tilt_y=radians(15)),
            mb.box(0.50, 0, 0.79, 0.34, 0.08, 0.06, INK, tilt_y=radians(15)),
        )),
        ("Synth", lambda mb: add_keyboard_stand(mb, 0, 0, 0, BLUE)),
        ("DrumKit", lambda mb: add_drum_kit(mb, 0, 0, 0, RED)),
        ("GrandPiano", lambda mb: add_grand_piano(mb, 0, 0, 0)),
        ("Saxophone", lambda mb: (
            mb.rod((0, 0, 0), (-0.16, 0.14, 0), 0.013, INK, 6),
            mb.rod((0, 0, 0), (0.16, 0.14, 0), 0.013, INK, 6),
            mb.rod((0, 0, 0), (0, -0.16, 0), 0.013, INK, 6),
            mb.rod((0, 0, 0), (0, 0, 0.42), 0.014, INK, 6),
            mb.rod((0, 0, 0.42), (0, 0, 0.96), 0.024, GOLD, 8),
            mb.strand([(0, 0, 0.96, 0.020), (-0.08, 0, 1.04, 0.014)], INK, 6),
            mb.strand([(0, 0, 0.42, 0.026), (0.06, 0, 0.31, 0.030), (0.14, 0, 0.38, 0.044), (0.18, 0, 0.52, 0.068)], GOLD, 10),
        )),
        ("DJDeck", lambda mb: (
            mb.box(0, 0, 0.78, 1.35, 0.55, 0.10, INK),
            mb.rod((-0.55, -0.2, 0), (-0.55, -0.2, 0.75), 0.025, STEEL_GREY, 6),
            mb.rod((0.55, -0.2, 0), (0.55, -0.2, 0.75), 0.025, STEEL_GREY, 6),
            mb.rod((-0.55, 0.2, 0), (-0.55, 0.2, 0.75), 0.025, STEEL_GREY, 6),
            mb.rod((0.55, 0.2, 0), (0.55, 0.2, 0.75), 0.025, STEEL_GREY, 6),
            mb.oval(-0.38, 0, 0.85, 0.18, 0.18, 0.02, STEEL_DARK, n=14, m=4),
            mb.oval(0.38, 0, 0.85, 0.18, 0.18, 0.02, STEEL_DARK, n=14, m=4),
            mb.box(0, 0, 0.85, 0.26, 0.34, 0.03, STEEL_GREY),
        )),
        ("Boombox", lambda mb: (
            mb.box(0, 0, 0.22, 0.68, 0.22, 0.34, STEEL_DARK),
            mb.oval(-0.20, 0.12, 0.22, 0.11, 0.02, 0.11, INK, n=12, m=4),
            mb.oval(0.20, 0.12, 0.22, 0.11, 0.02, 0.11, INK, n=12, m=4),
            mb.box(0, 0.12, 0.22, 0.16, 0.02, 0.12, GOLD),
            mb.strand([(-0.22, 0, 0.39, 0.018), (-0.22, 0, 0.48, 0.018), (0.22, 0, 0.48, 0.018), (0.22, 0, 0.39, 0.018)], CHROME, 6),
        )),
    ]
    for name, fn in configs:
        mb = MeshBuilder()
        fn(mb)
        inst[name] = mb.build_mesh(f"Inst_{name}", coll)
    return inst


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

    stage_coll = bpy.data.collections.new("ConcertStages")
    studio_coll = bpy.data.collections.new("RecordingStudio")
    inst_coll = bpy.data.collections.new("Instruments")
    for c in (stage_coll, studio_coll, inst_coll):
        scene.collection.children.link(c)

    stages = build_stages(stage_coll)
    stages["ArenaStage"].location = (-5.5, -3.5, 0.0)
    stages["Lasers"].location = (-5.5, -3.5, 0.0)
    stages["ClubStage"].location = (5.5, -3.5, 0.0)

    studio = build_recording_studio(studio_coll)
    studio.location = (5.5, 5.2, 0.0)

    inst = build_instruments(inst_coll)
    # Two clean rows with generous spacing and shorter pieces in front
    inst_positions = {
        "Strat": (-9.2, 3.6, 0.0),
        "FlyingV": (-7.7, 3.6, 0.0),
        "Acoustic": (-6.2, 3.6, 0.0),
        "Bass": (-4.7, 3.6, 0.0),
        "DrumKit": (-2.9, 3.6, 0.0),
        "GrandPiano": (-0.6, 3.6, 0.0),
        "Keytar": (-8.4, 6.2, 0.0),
        "Synth": (-6.4, 6.2, 0.0),
        "Saxophone": (-4.6, 6.2, 0.0),
        "DJDeck": (-2.7, 6.2, 0.0),
        "Boombox": (-0.7, 6.2, 0.0),
    }
    for k, ob in inst.items():
        ob.location = inst_positions[k]

    bpy.ops.export_scene.gltf(
        filepath=str(HERE / "MusicVenues_Stages_Studios.glb"),
        export_format="GLB",
        export_yup=True,
        export_vertex_color="ACTIVE",
        export_apply=False,
    )

    all_objs = list(stages.values()) + [studio] + list(inst.values())
    apply_preview_materials(
        all_objs, PREVIEW_PAL, "Venue",
        emissive_hexes=(PYRO_OUT, PYRO_MID, PYRO_CORE, LASER_CYAN, LASER_MAGENTA, LASER_LIME, LASER_GOLD),
    )

    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            space = area.spaces.active
            space.shading.color_type = "MATERIAL"
            space.overlay.show_overlays = False

    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "MusicVenues_Stages_Studios.blend"), compress=True)
    print("Saved MusicVenues_Stages_Studios.blend and .glb")


if __name__ == "__main__":
    main()
