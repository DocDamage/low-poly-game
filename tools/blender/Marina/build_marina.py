"""Build a complete WorldBuilder-style Marina in Blender.

Includes:
  - Docks: Waterfront boardwalk with pilings, cleats, lamps, life-rings; 3 floating
    finger piers with bumpers & power pedestals; sloped gangway ramp; boat launch ramp.
  - Boats (5): Coastal Sailboat, Fishing Trawler/Lobster Boat, Lagoon Sport Cruiser,
    Wooden Rowboat Skiff, and Personal Watercraft (Jet Ski).
  - Fishing Equipment: Rod Rack, Bait & Tackle Station, Fish Cleaning Table,
    Crab/Lobster Traps with Buoys, Ice Coolers & Fish Crates.
  - Interactive Facilities: Harbormaster Office, Bait & Tackle Shop (with Ice Box),
    Marine Fuel Pump Station, Harbor Davit Hoist Crane, and Pier Seafood Shack.
  - Harbor Characters (2): Harbormaster & Dockside Angler (HarborCast proportions).

Outputs Marina.blend and Marina.glb (Wardrobe vertex-color encoded).
Run with:
  blender --background --factory-startup --python-exit-code 1 --python tools/blender/Marina/build_marina.py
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

# WorldBuilder maritime palette (matching flight_marina.py & landmarks.py)
LAGOON = "10bbab"
NAVY = "1d2d44"
BRICK = "b84234"
AMBER = "e39e38"
PAPER = "f0ece1"
CREAM = "e8dec8"
TEAK = "96633b"
WOOD_DARK = "5e3e27"
WOOD_DECK = "ab7b52"
STEEL_GREY = "7c8594"
STEEL_DARK = "393f4d"
GLASS_TINT = "95c4d6"
ROPE_TAN = "cbb384"
SAFETY_ORANGE = "ea5c22"
GOLD = "e5b85c"
FISH_SILVER = "7ea2b8"
RUBBER_BLACK = "23252f"
CRANE_YELLOW = "eab832"

PREVIEW_PAL = {
    SKIN: "edb18c",
    HAIR: "462e27",
    COAT: NAVY,
    PANTS: "334257",
    TRIM: GOLD,
    IRIS: "5684b5",
    KNIT: BRICK,
    WHISKERS: "b0a69b",
    BLUSH: "d88269",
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

    def loft(self, sections, col, caps=True):
        self.surface(sections, col, closed=True, caps=caps)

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

    def torus_ring(self, cx, cy, cz, major_r, minor_r, col, axis="y", segs=16):
        pts = []
        for i in range(segs + 1):
            a = i * tau / segs
            if axis == "y":
                pts.append((cx + major_r * cos(a), cy, cz + major_r * sin(a), minor_r))
            elif axis == "z":
                pts.append((cx + major_r * cos(a), cy + major_r * sin(a), cz, minor_r))
            else:
                pts.append((cx, cy + major_r * cos(a), cz + major_r * sin(a), minor_r))
        self.strand(pts, col, 6)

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
# 1. DOCKS & MOORING INFRASTRUCTURE
# =========================================================================
def build_docks(coll):
    docks = {}
    mb = MeshBuilder()

    # Main Waterfront Promenade Boardwalk (16m wide x 3.4m deep, deck Z=0.68m)
    mb.box(0.0, 0.0, 0.62, 16.4, 3.4, 0.14, WOOD_DECK)
    mb.box(0.0, 1.66, 0.64, 16.4, 0.16, 0.18, WOOD_DARK)
    mb.box(0.0, -1.66, 0.64, 16.4, 0.16, 0.18, WOOD_DARK)
    # Plank seams
    for px in range(-16, 17):
        mb.box(px * 0.48, 0.0, 0.695, 0.03, 3.15, 0.01, WOOD_DARK)
    # Support pilings + rope wraps along front & back
    for px in (-7.5, -4.5, -1.5, 1.5, 4.5, 7.5):
        for py in (-1.50, 1.50):
            mb.rod((px, py, -0.80), (px, py, 1.25 if py > 0 else 0.70), 0.13, WOOD_DARK, 10)
            if py > 0:
                mb.band(0.95, 0.15, 0.15, 0.14, ROPE_TAN, y_off=py, x_off=px, n=10)
        # Cast-iron mooring cleats on dock edge
        mb.box(px + 0.55, 1.48, 0.74, 0.22, 0.08, 0.05, STEEL_DARK)
        mb.rod((px + 0.45, 1.48, 0.79), (px + 0.65, 1.48, 0.79), 0.025, STEEL_GREY, 6)

    # Dockside Lamp Posts + Life-Ring Buoys
    for lx in (-5.5, 0.0, 5.5):
        mb.rod((lx, 1.38, 0.68), (lx, 1.38, 3.25), 0.055, STEEL_DARK, 10)
        mb.cone(lx, 1.38, 3.22, 0.12, 0.18, 0.28, GOLD, n=8)
        mb.cone(lx, 1.38, 3.50, 0.22, 0.04, 0.12, STEEL_DARK, n=8)
    for rx in (-3.0, 3.0):
        mb.torus_ring(rx, 1.50, 1.05, 0.24, 0.065, SAFETY_ORANGE, axis="y", segs=16)
        for bx_o, bz_o in ((0.24, 0.0), (-0.24, 0.0), (0.0, 0.24), (0.0, -0.24)):
            mb.box(rx + bx_o, 1.50, 1.05 + bz_o, 0.14 if bz_o != 0 else 0.15, 0.14, 0.15 if bx_o != 0 else 0.14, PAPER)
    docks["Boardwalk"] = mb.build_mesh("Dock_Boardwalk", coll)

    # Finger Piers (3 piers extending +Y over water, deck Z=0.44m)
    for idx, name in enumerate(("Pier_L", "Pier_C", "Pier_R")):
        length = 6.8 if idx != 1 else 7.4
        width = 1.65
        mb.box(0.0, length * 0.5, 0.38, width, length, 0.14, WOOD_DECK)
        for s in (-1, 1):
            mb.box(s * (width * 0.5 - 0.04), length * 0.5, 0.40, 0.10, length, 0.18, NAVY)  # Dock bumpers
        for py in (1.2, 3.6, length - 0.4):
            for s in (-1, 1):
                mb.rod((s * (width * 0.5 - 0.12), py, -0.80), (s * (width * 0.5 - 0.12), py, 1.15), 0.11, WOOD_DARK, 10)
                mb.band(0.88, 0.13, 0.13, 0.12, ROPE_TAN, y_off=py, x_off=s * (width * 0.5 - 0.12), n=10)
            mb.box(0.55, py + 0.4, 0.49, 0.18, 0.07, 0.05, STEEL_DARK)
        # Shore power & fresh water pedestal
        mb.box(-0.45, length * 0.55, 0.85, 0.24, 0.24, 0.82, PAPER)
        mb.box(-0.45, length * 0.55, 1.28, 0.26, 0.26, 0.10, LAGOON)
        mb.torus_ring(-0.30, length * 0.55, 0.65, 0.14, 0.024, SAFETY_ORANGE, axis="x", segs=12)
        docks[name] = mb.build_mesh(f"Dock_{name}", coll)

    # Sloped Boarding Gangways + Boat Launch Ramp
    mb.box(0.0, 0.0, 0.0, 1.35, 1.85, 0.08, STEEL_GREY, tilt_x=radians(-10))
    for s in (-1, 1):
        mb.rod((s * 0.64, -0.85, 0.18), (s * 0.64, 0.85, -0.14), 0.032, STEEL_DARK, 8)
        mb.rod((s * 0.64, -0.85, 0.92), (s * 0.64, 0.85, 0.60), 0.032, STEEL_DARK, 8)
    docks["Gangway"] = mb.build_mesh("Dock_Gangway", coll)

    # Boat Launch Concrete Ramp
    mb.box(0.0, 2.4, -0.12, 3.6, 5.2, 0.28, STEEL_GREY, tilt_x=radians(-11))
    for rz in range(10):
        ry = 0.2 + rz * 0.48
        mb.box(0.0, ry, 0.36 - ry * 0.19, 3.4, 0.08, 0.04, STEEL_DARK)
    docks["LaunchRamp"] = mb.build_mesh("Dock_LaunchRamp", coll)
    return docks


# =========================================================================
# 2. BOATS & WATERCRAFT (Waterline at Z = 0.0)
# =========================================================================
def hull_loft(mb, stations, col, deck_col=PAPER):
    def ring(y, w, keel_z, gunwale_z):
        return [
            (-w, y, gunwale_z), (-0.78 * w, y, keel_z + 0.38 * (gunwale_z - keel_z)),
            (-0.18 * w, y, keel_z), (0.18 * w, y, keel_z),
            (0.78 * w, y, keel_z + 0.38 * (gunwale_z - keel_z)), (w, y, gunwale_z),
        ]
    mb.loft([ring(*s) for s in stations], col)
    # Top deck inlay
    deck_rows = [[(-0.85 * w, y, gz + 0.02), (0.85 * w, y, gz + 0.02)] for y, w, _, gz in stations]
    mb.surface(deck_rows, deck_col, closed=False, caps=False)
    for s in (-1, 1):
        for a, b in zip(stations, stations[1:]):
            mb.rod((s * a[1], a[0], a[3]), (s * b[1], b[0], b[3]), 0.055, RUBBER_BLACK, 7)


def build_boats(coll):
    boats = {}
    mb = MeshBuilder()

    # 1. Coastal Sailboat (6.8m long)
    st_sail = [(-3.1, 0.88, -0.45, 0.65), (-1.2, 1.18, -0.58, 0.68), (1.1, 1.05, -0.42, 0.75), (2.4, 0.58, -0.10, 0.84), (3.4, 0.05, 0.45, 0.94)]
    hull_loft(mb, st_sail, NAVY, TEAK)
    # Cabin trunk & portholes
    mb.box(0.0, 0.35, 0.88, 1.32, 2.15, 0.42, PAPER)
    mb.box(0.0, 0.35, 1.10, 1.24, 2.02, 0.06, NAVY)
    for py in (-0.25, 0.45):
        for s in (-1, 1):
            mb.oval(s * 0.67, py, 0.92, 0.02, 0.14, 0.08, GLASS_TINT)
    # Cockpit wheel
    mb.torus_ring(0.0, -1.75, 1.15, 0.28, 0.032, TEAK, axis="y", segs=14)
    mb.rod((0.0, -1.85, 0.68), (0.0, -1.75, 1.15), 0.045, STEEL_GREY, 8)
    # Tall Mast, Boom & Crisp Sails!
    mb.rod((0.0, 0.45, 0.72), (0.0, 0.45, 5.95), 0.075, STEEL_GREY, 10)
    mb.rod((0.0, 0.45, 1.55), (0.0, -2.25, 1.58), 0.055, STEEL_GREY, 8)
    # Mainsail (3D thin wedge)
    mb.surface([
        [(0.0, 0.38, 1.62), (0.0, -2.18, 1.62)],
        [(0.04, 0.38, 3.65), (0.04, -0.95, 3.65)],
        [(0.0, 0.42, 5.65), (0.0, 0.32, 5.65)],
    ], PAPER, closed=False, caps=False)
    # Jib foresail
    mb.surface([
        [(0.0, 3.22, 1.05), (0.0, 0.55, 1.62)],
        [(0.03, 1.85, 3.25), (0.03, 0.55, 3.45)],
        [(0.0, 0.52, 5.45), (0.0, 0.48, 5.45)],
    ], LAGOON, closed=False, caps=False)
    # Bow pulpit rails
    for s in (-1, 1):
        mb.rod((s * 0.55, 2.35, 0.85), (s * 0.55, 2.35, 1.25), 0.025, STEEL_GREY, 6)
        mb.rod((s * 0.55, 2.35, 1.25), (0.0, 3.35, 1.30), 0.025, STEEL_GREY, 6)
    boats["Sailboat"] = mb.build_mesh("Boat_Sailboat", coll)

    # 2. Working Fishing Trawler / Lobster Boat (6.2m long)
    st_trawl = [(-2.8, 1.15, -0.45, 0.62), (-0.8, 1.25, -0.52, 0.66), (1.2, 1.12, -0.35, 0.76), (2.3, 0.68, 0.05, 0.88), (3.1, 0.06, 0.52, 0.98)]
    hull_loft(mb, st_trawl, BRICK, WOOD_DECK)
    # Forward wheelhouse cabin
    mb.box(0.0, 0.95, 1.35, 1.55, 1.45, 1.28, PAPER)
    mb.box(0.0, 0.95, 2.02, 1.72, 1.62, 0.12, BRICK)
    mb.box(0.0, 1.68, 1.52, 1.28, 0.04, 0.48, GLASS_TINT)
    # Radar dome & stack on cabin roof
    mb.oval(0.0, 0.95, 2.24, 0.24, 0.24, 0.12, PAPER, n=12, m=5)
    mb.rod((-0.45, 0.45, 2.02), (-0.45, 0.45, 2.65), 0.08, STEEL_DARK, 8)
    # Aft A-frame gantry + crab pots & fish crates on deck!
    for s in (-1, 1):
        mb.rod((s * 0.92, -1.85, 0.68), (s * 0.65, -1.85, 2.35), 0.05, STEEL_GREY, 8)
        mb.oval(s * 1.25, -0.5, 0.45, 0.12, 0.18, 0.18, RUBBER_BLACK, n=10, m=5)  # Tire fenders
    mb.rod((-0.68, -1.85, 2.35), (0.68, -1.85, 2.35), 0.05, STEEL_GREY, 8)
    mb.box(-0.45, -1.10, 0.90, 0.58, 0.52, 0.36, SAFETY_ORANGE)  # Lobster trap
    mb.box(0.45, -1.05, 0.88, 0.62, 0.45, 0.32, TEAK)            # Fish crate
    boats["Trawler"] = mb.build_mesh("Boat_Trawler", coll)

    # 3. Lagoon Sport Cruiser (5.4m long, T-top + twin outboards)
    st_sport = [(-2.5, 1.05, -0.40, 0.58), (-0.4, 1.15, -0.48, 0.62), (1.3, 1.00, -0.28, 0.68), (2.2, 0.58, 0.12, 0.74), (2.8, 0.06, 0.45, 0.82)]
    hull_loft(mb, st_sport, LAGOON, PAPER)
    mb.box(0.0, 0.15, 0.92, 0.88, 0.62, 0.62, PAPER)  # Center console
    mb.box(0.0, 0.45, 1.32, 0.84, 0.08, 0.36, GLASS_TINT, tilt_x=radians(-22))
    # T-top frame & canopy
    for s in (-1, 1):
        for ty in (-0.35, 0.45):
            mb.rod((s * 0.58, ty, 0.62), (s * 0.58, ty, 2.15), 0.036, STEEL_GREY, 8)
    mb.box(0.0, 0.05, 2.18, 1.48, 1.75, 0.09, LAGOON)
    # Twin Outboards
    for ox in (-0.36, 0.36):
        mb.box(ox, -2.72, 0.45, 0.32, 0.38, 0.92, RUBBER_BLACK)
        mb.box(ox, -2.75, 0.78, 0.34, 0.40, 0.18, LAGOON)
    boats["SportCruiser"] = mb.build_mesh("Boat_SportCruiser", coll)

    # 4. Wooden Rowboat Skiff (3.2m long)
    st_row = [(-1.45, 0.58, -0.18, 0.36), (-0.4, 0.72, -0.22, 0.38), (0.7, 0.62, -0.15, 0.42), (1.55, 0.05, 0.22, 0.48)]
    hull_loft(mb, st_row, TEAK, WOOD_DECK)
    for by in (-0.65, 0.10, 0.85):
        mb.box(0.0, by, 0.34, 1.10 if by < 0.5 else 0.72, 0.26, 0.05, WOOD_DARK)
    for s in (-1, 1):
        mb.rod((s * 0.38, -0.25, 0.42), (s * 0.82, -1.25, 0.38), 0.025, PAPER, 6)
        mb.box(s * 0.86, -1.35, 0.38, 0.12, 0.34, 0.02, TEAK, tilt_z=s * radians(22))
    boats["Rowboat"] = mb.build_mesh("Boat_Rowboat", coll)

    # 5. Jet Ski / Personal Watercraft (2.5m long)
    st_ski = [(-1.25, 0.52, -0.20, 0.28), (0.1, 0.56, -0.24, 0.32), (0.85, 0.38, 0.08, 0.38), (1.28, 0.05, 0.28, 0.44)]
    hull_loft(mb, st_ski, NAVY, AMBER)
    mb.box(0.0, -0.25, 0.52, 0.42, 0.98, 0.28, RUBBER_BLACK)  # Seat
    mb.box(0.0, 0.42, 0.58, 0.48, 0.45, 0.32, AMBER, tilt_x=radians(20))
    mb.rod((-0.38, 0.32, 0.78), (0.38, 0.32, 0.78), 0.028, RUBBER_BLACK, 6)
    boats["JetSki"] = mb.build_mesh("Boat_JetSki", coll)

    return boats


# =========================================================================
# 3. FISHING EQUIPMENT
# =========================================================================
def add_fish(mb, x, y, z, scale=1.0, tilt_z=0.0):
    mb.oval(x, y, z, 0.14 * scale, 0.045 * scale, 0.055 * scale, FISH_SILVER, n=10, m=5)
    mb.cone(x - 0.14 * scale, y, z, 0.015 * scale, 0.048 * scale, 0.08 * scale, FISH_SILVER, tilt_y=radians(-90), n=6)


def build_fishing_equipment(coll):
    eq = {}
    mb = MeshBuilder()

    # 1. Dockside Fishing Rod Rack (5 rods + reels + hanging bobbers)
    mb.box(0.0, 0.0, 0.05, 1.35, 0.42, 0.08, WOOD_DARK)
    for sx in (-0.58, 0.58):
        mb.rod((sx, 0.0, 0.08), (sx, 0.0, 0.95), 0.032, WOOD_DARK, 8)
    mb.box(0.0, 0.0, 0.88, 1.30, 0.10, 0.08, TEAK)
    for i in range(5):
        rx = -0.44 + i * 0.22
        rc = [BRICK, LAGOON, AMBER, NAVY, BRICK][i]
        mb.rod((rx, 0.0, 0.10), (rx, 0.05, 0.36), 0.024, TEAK, 8)        # Cork handle
        mb.oval(rx, 0.09, 0.38, 0.032, 0.032, 0.032, STEEL_GREY, n=8, m=5) # Spinning reel
        mb.rod((rx, 0.05, 0.36), (rx, 0.14, 1.75), 0.012, rc, 6)           # Tapered rod blank
        mb.oval(rx, 0.14, 1.25 - i * 0.06, 0.022, 0.022, 0.026, SAFETY_ORANGE if i % 2 == 0 else PAPER, n=8, m=4)
    eq["RodRack"] = mb.build_mesh("Equip_RodRack", coll)

    # 2. Bait & Tackle Bench (Open Tackle Box, Coolers, Bait Bucket, Fish Crate)
    mb.box(0.0, 0.0, 0.72, 1.65, 0.65, 0.06, TEAK)
    for lx in (-0.72, 0.72):
        for ly in (-0.24, 0.24):
            mb.rod((lx, ly, 0.0), (lx, ly, 0.70), 0.032, WOOD_DARK, 8)
    # Open Tackle Box
    mb.box(-0.45, 0.0, 0.84, 0.42, 0.24, 0.18, BRICK)
    mb.box(-0.45, -0.14, 0.96, 0.42, 0.22, 0.06, PAPER, tilt_x=radians(-65))
    for lx_l in (-0.54, -0.45, -0.36):
        mb.oval(lx_l, 0.0, 0.94, 0.03, 0.02, 0.015, AMBER if lx_l < -0.4 else LAGOON)
    # Bait Bucket + Net
    mb.lathe([(0.75, 0.13, 0.13, 0.0, 0.05), (1.03, 0.15, 0.15, 0.0, 0.05)], PAPER, 12)
    mb.band(0.98, 0.155, 0.155, 0.04, LAGOON, x_off=0.05, n=12)
    # Ice Cooler on floor beside bench + Wooden Fish Crate filled with fish!
    mb.box(0.55, 0.0, 0.88, 0.42, 0.30, 0.24, LAGOON)
    mb.box(0.55, 0.0, 1.02, 0.44, 0.32, 0.05, PAPER)
    mb.box(-0.55, 0.0, 0.16, 0.56, 0.40, 0.32, WOOD_DECK)
    for fx in (-0.65, -0.45):
        add_fish(mb, fx, 0.0, 0.34, scale=1.2)
    eq["TackleStation"] = mb.build_mesh("Equip_TackleStation", coll)

    # 3. Fish Cleaning Station (Cutting board, faucet, fillet knife, bucket)
    mb.box(0.0, 0.0, 0.78, 1.25, 0.58, 0.06, STEEL_GREY)
    for lx in (-0.54, 0.54):
        for ly in (-0.22, 0.22):
            mb.rod((lx, ly, 0.0), (lx, ly, 0.76), 0.030, STEEL_DARK, 8)
    mb.box(0.0, -0.26, 0.96, 1.25, 0.04, 0.32, STEEL_GREY)
    mb.strand([(-0.35, -0.22, 0.82, 0.018), (-0.35, -0.22, 1.15, 0.018), (-0.35, -0.04, 1.18, 0.016), (-0.35, -0.04, 1.05, 0.014)], STEEL_GREY, 8)
    mb.box(0.05, 0.04, 0.82, 0.52, 0.34, 0.03, PAPER)  # Cutting board
    add_fish(mb, 0.05, 0.04, 0.87, scale=1.35)
    eq["CleaningTable"] = mb.build_mesh("Equip_FishCleaningTable", coll)

    # 4. Crab & Lobster Traps + Buoys
    for idx, (cx, cy, cz, col) in enumerate([(0.0, 0.0, 0.22, SAFETY_ORANGE), (0.04, -0.02, 0.66, BRICK), (0.72, 0.10, 0.22, NAVY)]):
        mb.box(cx, cy, cz, 0.62, 0.52, 0.40, col)
        mb.box(cx, cy, cz, 0.56, 0.54, 0.34, STEEL_DARK)
    # Floating lobster buoys!
    for bx, col in [(-0.55, SAFETY_ORANGE), (-0.75, AMBER)]:
        mb.oval(bx, 0.15, 0.16, 0.11, 0.11, 0.16, col, n=10, m=6)
        mb.rod((bx, 0.15, 0.0), (bx, 0.15, 0.42), 0.014, WOOD_DARK, 6)
    eq["CrabTraps"] = mb.build_mesh("Equip_CrabTraps", coll)

    return eq


# =========================================================================
# 4. INTERACTIVE MARINA FACILITIES
# =========================================================================
def build_facilities(coll):
    fac = {}
    mb = MeshBuilder()

    # 1. Harbormaster Office Kiosk (Service counter, striped awning, ship's wheel sign, antenna)
    mb.box(0.0, 0.0, 1.15, 2.75, 2.15, 2.30, PAPER)
    mb.box(0.0, 0.0, 0.48, 2.82, 2.22, 0.96, LAGOON)
    mb.box(0.0, 1.18, 0.98, 2.85, 0.48, 0.08, TEAK)  # Serving counter ledge
    # Open service window frame
    mb.box(0.0, 1.09, 1.52, 1.75, 0.04, 0.88, INK)
    # Striped canopy awning
    for i in range(9):
        ax = -1.28 + i * 0.32
        col = NAVY if i % 2 == 0 else PAPER
        mb.box(ax, 1.25, 2.02, 0.32, 0.82, 0.06, col, tilt_x=radians(18))
    # Peaked gable roof (^ shape!) + gable end fill + ship's wheel sign!
    mb.box(-0.72, 0.0, 2.62, 1.68, 2.45, 0.16, NAVY, tilt_y=radians(24))
    mb.box(0.72, 0.0, 2.62, 1.68, 2.45, 0.16, NAVY, tilt_y=radians(-24))
    mb.surface([[(-1.35, -1.07, 2.30), (1.35, -1.07, 2.30)], [(0.0, -1.07, 2.95), (0.0, -1.07, 2.95)]], PAPER, closed=False, caps=False)
    mb.surface([[(-1.35, 1.07, 2.30), (1.35, 1.07, 2.30)], [(0.0, 1.07, 2.95), (0.0, 1.07, 2.95)]], PAPER, closed=False, caps=False)
    mb.torus_ring(0.0, 1.13, 2.58, 0.24, 0.042, GOLD, axis="y", segs=12)
    mb.rod((0.85, -0.55, 2.65), (0.85, -0.55, 4.15), 0.032, STEEL_GREY, 8)
    fac["HarborMaster"] = mb.build_mesh("Facility_HarborMaster", coll)

    # 2. Bait & Tackle Shop + Ice Machine ("ICE")
    mb.box(0.0, 0.0, 1.15, 2.95, 2.15, 2.30, WOOD_DECK)
    for bz in (0.35, 0.85, 1.35, 1.85):
        mb.box(0.0, 1.09, bz, 2.98, 0.03, 0.08, WOOD_DARK)
    mb.box(0.0, 1.09, 1.05, 0.92, 0.05, 1.95, WOOD_DARK)  # Door
    mb.box(-0.92, 1.09, 1.35, 0.72, 0.05, 0.68, GLASS_TINT)
    mb.box(-0.75, 0.0, 2.62, 1.78, 2.45, 0.14, LAGOON, tilt_y=radians(22))
    mb.box(0.75, 0.0, 2.62, 1.78, 2.45, 0.14, LAGOON, tilt_y=radians(-22))
    mb.surface([[(-1.45, -1.07, 2.30), (1.45, -1.07, 2.30)], [(0.0, -1.07, 2.92), (0.0, -1.07, 2.92)]], WOOD_DECK, closed=False, caps=False)
    mb.surface([[(-1.45, 1.07, 2.30), (1.45, 1.07, 2.30)], [(0.0, 1.07, 2.92), (0.0, 1.07, 2.92)]], WOOD_DECK, closed=False, caps=False)
    # Hanging Fish Signboard over porch!
    mb.box(0.0, 1.24, 2.42, 1.35, 0.08, 0.36, NAVY)
    add_fish(mb, 0.0, 1.30, 2.42, scale=1.45)
    # Outdoor Ice Machine Chest beside shop!
    mb.box(1.95, 0.45, 0.72, 0.95, 0.82, 1.42, PAPER)
    mb.box(1.95, 0.88, 1.12, 0.78, 0.04, 0.32, LAGOON)
    fac["BaitShop"] = mb.build_mesh("Facility_BaitShop", coll)

    # 3. Marine Fuel Pump Station
    mb.box(0.0, 0.0, 0.06, 1.15, 0.75, 0.12, STEEL_GREY)
    mb.box(-0.22, 0.0, 0.78, 0.52, 0.42, 1.35, BRICK)
    mb.box(-0.22, 0.22, 1.12, 0.38, 0.03, 0.34, PAPER)
    mb.box(-0.22, 0.0, 1.52, 0.58, 0.48, 0.16, PAPER)
    # Coiled fuel hose & nozzle
    mb.strand([(0.05, 0.10, 1.05, 0.020), (0.16, 0.18, 0.65, 0.020), (0.06, 0.20, 0.95, 0.020)], RUBBER_BLACK, 6)
    # Yellow spill drum + fire box
    mb.lathe([(0.12, 0.22, 0.22, 0.0, 0.32), (0.82, 0.22, 0.22, 0.0, 0.32)], CRANE_YELLOW, 14)
    fac["FuelDock"] = mb.build_mesh("Facility_FuelDock", coll)

    # 4. Harbor Davit Hoist Crane
    mb.box(0.0, 0.0, 0.12, 0.75, 0.75, 0.24, STEEL_DARK)
    mb.rod((0.0, 0.0, 0.24), (0.0, 0.0, 2.55), 0.12, CRANE_YELLOW, 12)
    mb.rod((0.0, 0.0, 2.45), (0.0, 2.15, 3.35), 0.09, CRANE_YELLOW, 10)
    mb.rod((0.0, 0.0, 1.55), (0.0, 1.35, 3.00), 0.055, STEEL_DARK, 8)
    mb.rod((0.0, 2.10, 3.32), (0.0, 2.10, 1.65), 0.018, STEEL_GREY, 6)
    mb.oval(0.0, 2.10, 1.60, 0.08, 0.08, 0.10, STEEL_DARK)
    fac["HoistCrane"] = mb.build_mesh("Facility_HoistCrane", coll)

    # 5. Pier Seafood Shack + Picnic Table
    mb.box(0.0, 0.0, 0.48, 2.45, 1.05, 0.96, LAGOON)
    mb.box(0.0, 0.04, 0.99, 2.58, 1.20, 0.06, TEAK)
    for sx in (-1.12, 1.12):
        for sy in (-0.42, 0.42):
            mb.rod((sx, sy, 0.99), (sx, sy, 2.35), 0.045, WOOD_DARK, 8)
    mb.box(0.0, -0.45, 1.65, 2.40, 0.08, 1.32, CREAM)
    mb.box(0.0, -0.40, 1.82, 1.55, 0.03, 0.54, INK)
    for my, mc in ((1.96, GOLD), (1.82, PAPER), (1.68, SAFETY_ORANGE)):
        mb.box(0.0, -0.38, my, 1.25, 0.02, 0.05, mc)
    for i in range(8):
        mb.box(-1.12 + i * 0.32, 0.08, 2.45, 0.32, 1.42, 0.08, BRICK if i % 2 == 0 else PAPER, tilt_x=radians(16))
    # Picnic Table in front with food baskets & drinks
    mb.box(0.0, 1.65, 0.72, 1.45, 0.68, 0.06, TEAK)
    for fx in (-0.32, 0.32):
        mb.box(fx, 1.65, 0.78, 0.24, 0.18, 0.06, BRICK)
        mb.cone(fx + 0.18, 1.55, 0.75, 0.038, 0.050, 0.14, LAGOON, n=10)
    for bs in (-0.58, 0.58):
        mb.box(0.0, 1.65 + bs, 0.44, 1.45, 0.28, 0.05, TEAK)
        mb.rod((0.55, 1.65 + bs * 0.8, 0.0), (0.55, 1.65, 0.70), 0.03, WOOD_DARK, 6)
        mb.rod((-0.55, 1.65 + bs * 0.8, 0.0), (-0.55, 1.65, 0.70), 0.03, WOOD_DARK, 6)
    fac["SeafoodGrill"] = mb.build_mesh("Facility_SeafoodGrill", coll)

    return fac


# =========================================================================
# 5. HARBOR CREW CHARACTERS (HarborCast proportions)
# =========================================================================
def build_harbor_character(coll, role="master"):
    parts = {}
    mb = MeshBuilder()
    is_master = (role == "master")
    tag = "Harbor_Master" if is_master else "Harbor_Angler"

    # Chest
    coat_c = NAVY if is_master else TEAK
    mb.lathe([(-0.035, 0.194, 0.142), (0.065, 0.198, 0.146), (0.255, 0.200, 0.148),
              (0.390, 0.218, 0.142), (0.458, 0.190, 0.122), (0.498, 0.100, 0.092)], coat_c, 20)
    mb.lathe([(0.462, 0.088, 0.082), (0.567, 0.075, 0.073)], SKIN, 16)
    if is_master:
        for s in (-1, 1):
            mb.box(s * 0.145, 0.0, 0.465, 0.095, 0.036, 0.018, GOLD, tilt_y=s * radians(18))
            for pz in (0.14, 0.26, 0.38):
                mb.oval(s * 0.055, 0.148, pz, 0.012, 0.008, 0.012, GOLD)
    else:
        for s in (-1, 1):
            mb.oval(s * 0.095, 0.135, 0.22, 0.058, 0.020, 0.075, LAGOON)
    parts["Chest"] = mb.build_mesh(f"{tag}_Chest", coll)

    # Head
    mb.lathe([(0.000, 0.064, 0.067, 0.035), (0.026, 0.155, 0.132, 0.033), (0.088, 0.224, 0.181, 0.023),
              (0.150, 0.254, 0.210, 0.012), (0.238, 0.260, 0.218, 0.003), (0.337, 0.248, 0.210, 0.0),
              (0.433, 0.208, 0.178, 0.0), (0.483, 0.140, 0.120, 0.0), (0.506, 0.080, 0.074, 0.0)], SKIN, 24)
    for s in (-1, 1):
        mb.oval(s * 0.254, 0.0, 0.160, 0.046, 0.034, 0.064, SKIN)
        mb.oval(s * 0.152, 0.182, 0.126, 0.038, 0.009, 0.017, BLUSH, tilt_y=0.12 * s)
        x = s * 0.102
        mb.oval(x, 0.206, 0.202, 0.046, 0.024, 0.066, INK, tilt_y=s * 0.04, n=14, m=8)
        mb.oval(x, 0.226, 0.195, 0.033, 0.008, 0.048, IRIS, tilt_y=s * 0.04, n=12)
        mb.oval(x, 0.234, 0.203, 0.021, 0.005, 0.036, INK)
        mb.oval(x - 0.012, 0.241, 0.226, 0.012, 0.003, 0.013, EYE_WHITE)
        mb.strand([(s * 0.048, 0.216, 0.278, 0.008), (s * 0.090, 0.211, 0.294, 0.014), (s * 0.138, 0.188, 0.289, 0.011)], WHISKERS if is_master else HAIR, 6)
    mb.oval(0.0, 0.219, 0.146, 0.031, 0.030, 0.023, SKIN)
    mb.strand([(-0.044, 0.206, 0.098, 0.004), (-0.018, 0.213, 0.084, 0.006), (0.018, 0.213, 0.084, 0.006), (0.044, 0.206, 0.098, 0.004)], LIP, 6)
    if is_master:
        mb.lathe([(-0.006, 0.068, 0.070, 0.036), (0.024, 0.168, 0.134, 0.033), (0.064, 0.208, 0.162, 0.024)], WHISKERS, 20)
        for s in (-1, 1):
            mb.strand([(0.0, 0.224, 0.114, 0.011), (0.046 * s, 0.233, 0.110, 0.014), (0.078 * s, 0.218, 0.096, 0.007)], WHISKERS, 6)
        mb.lathe([(0.325, 0.305, 0.265), (0.435, 0.318, 0.278), (0.555, 0.330, 0.288), (0.585, 0.180, 0.160)], PAPER, 22)
        mb.band(0.325, 0.308, 0.268, 0.042, NAVY, n=22)
        mb.oval(0.0, 0.228, 0.325, 0.242, 0.185, 0.022, INK, n=20)
        mb.oval(0.0, 0.282, 0.455, 0.040, 0.016, 0.048, GOLD)
    else:
        mb.oval(0.0, -0.070, 0.275, 0.272, 0.194, 0.248, HAIR, n=16, m=9)
        mb.lathe([(0.335, 0.295, 0.258), (0.505, 0.265, 0.230), (0.565, 0.155, 0.135)], CREAM, 22)
        mb.oval(0.0, 0.0, 0.345, 0.420, 0.380, 0.022, CREAM, n=24)  # Fisherman bucket hat!
        mb.band(0.355, 0.300, 0.262, 0.036, LAGOON, n=22)
    parts["Head"] = mb.build_mesh(f"{tag}_Head", coll)

    # Arms & Hands (+ Fishing Rod for Angler!)
    for s in (-1, 1):
        side = "Arm_L" if s > 0 else "Arm_R"
        mb.lathe([(0.054, 0.042, 0.048), (0.036, 0.068, 0.074), (-0.030, 0.084, 0.090), (-0.185, 0.072, 0.078), (-0.280, 0.068, 0.072)], coat_c, 16)
        parts[side] = mb.build_mesh(f"{tag}_{side}", coll)
        side_h = "Hand_L" if s > 0 else "Hand_R"
        mb.lathe([(0.015, 0.062, 0.066), (-0.105, 0.064, 0.068), (-0.205, 0.054, 0.058)], coat_c, 14)
        mb.oval(0.0, 0.0, -0.281, 0.050, 0.059, 0.080, SKIN, n=10, m=6)
        if not is_master and s < 0:
            # Long fishing rod held out over water!
            mb.rod((0.0, 0.04, -0.28), (0.0, 0.26, -0.14), 0.022, TEAK, 8)
            mb.rod((0.0, 0.26, -0.14), (0.0, 2.05, 0.85), 0.014, LAGOON, 6)
            mb.rod((0.0, 2.05, 0.85), (0.0, 2.05, -0.75), 0.005, PAPER, 5)
            mb.oval(0.0, 2.05, -0.68, 0.035, 0.035, 0.045, SAFETY_ORANGE, n=8, m=4)
        parts[side_h] = mb.build_mesh(f"{tag}_{side_h}", coll)

    # Legs & Boots
    for s in (-1, 1):
        side = "Thigh_L" if s > 0 else "Thigh_R"
        mb.lathe([(0.072, 0.102, 0.122), (-0.055, 0.102, 0.118), (-0.376, 0.088, 0.092)], PANTS, 16)
        parts[side] = mb.build_mesh(f"{tag}_{side}", coll)
        side_c = "Calf_L" if s > 0 else "Calf_R"
        mb.lathe([(0.036, 0.088, 0.092), (-0.335, 0.078, 0.080)], PANTS, 16)
        mb.oval(0.0, 0.060, -0.368, 0.088, 0.152, 0.056, INK, n=14, m=8)
        parts[side_c] = mb.build_mesh(f"{tag}_{side_c}", coll)

    return parts


def assemble_character(name, parts, pos, rot_z, coll, pose_fn=None):
    hips = bpy.data.objects.new(f"{name}_Hips", None)
    coll.objects.link(hips)
    hips.location = (pos[0], pos[1], pos[2] + 0.798)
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


def pose_angler(hips, p):
    p["Arm_R"].rotation_euler = (radians(34), radians(8), 0.0)
    p["Hand_R"].rotation_euler = (radians(42), 0.0, 0.0)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene

    dock_coll = bpy.data.collections.new("Docks")
    boat_coll = bpy.data.collections.new("Boats")
    fish_coll = bpy.data.collections.new("FishingEquipment")
    fac_coll = bpy.data.collections.new("Facilities")
    crew_coll = bpy.data.collections.new("HarborCrew")
    for c in (dock_coll, boat_coll, fish_coll, fac_coll, crew_coll):
        scene.collection.children.link(c)

    batches = []

    # 1. Layout Docks (Boardwalk along Y=0, Piers extending toward +Y)
    docks = build_docks(dock_coll)
    docks["Boardwalk"].location = (0.0, 0.0, 0.0)
    docks["Pier_L"].location = (-4.5, 2.55, 0.0)
    docks["Pier_C"].location = (0.0, 2.55, 0.0)
    docks["Pier_R"].location = (4.5, 2.55, 0.0)
    docks["Gangway"].location = (0.0, 2.10, 0.56)
    docks["LaunchRamp"].location = (8.6, 1.0, 0.0)
    batches.append((list(docks.values()), PREVIEW_PAL, "Docks"))

    # 2. Layout Boats in their Slips
    boats = build_boats(boat_coll)
    boats["Sailboat"].location = (-6.4, 5.8, 0.0)
    boats["Trawler"].location = (-2.2, 6.2, 0.0)
    boats["SportCruiser"].location = (2.2, 6.0, 0.0)
    boats["Rowboat"].location = (6.3, 4.8, 0.0)
    boats["Rowboat"].rotation_euler = (0.0, 0.0, radians(14))
    boats["JetSki"].location = (6.3, 8.0, 0.0)
    boats["JetSki"].rotation_euler = (0.0, 0.0, radians(-18))
    batches.append((list(boats.values()), PREVIEW_PAL, "Boats"))

    # 3. Layout Interactive Facilities along the Boardwalk & Pier Heads
    fac = build_facilities(fac_coll)
    fac["HarborMaster"].location = (-5.8, -0.35, 0.69)
    fac["BaitShop"].location = (-1.8, -0.35, 0.69)
    fac["SeafoodGrill"].location = (2.6, -0.35, 0.69)
    fac["FuelDock"].location = (0.0, 8.8, 0.45)
    fac["HoistCrane"].location = (4.5, 8.4, 0.45)
    fac["HoistCrane"].rotation_euler = (0.0, 0.0, radians(-25))
    batches.append((list(fac.values()), PREVIEW_PAL, "Facilities"))

    # 4. Layout Fishing Equipment on Piers & Boardwalk
    eq = build_fishing_equipment(fish_coll)
    eq["RodRack"].location = (-0.35, 1.15, 0.69)
    eq["TackleStation"].location = (0.0, 4.5, 0.45)
    eq["CleaningTable"].location = (-4.5, 4.5, 0.45)
    eq["CrabTraps"].location = (-4.5, 7.6, 0.45)
    batches.append((list(eq.values()), PREVIEW_PAL, "FishingEq"))

    # 5. Harbor Crew Characters
    master = build_harbor_character(crew_coll, "master")
    assemble_character("Harbor_Master", master, (-5.5, 1.10, 0.69), radians(-15), crew_coll)
    batches.append((list(master.values()), PREVIEW_PAL, "Master"))

    angler = build_harbor_character(crew_coll, "angler")
    assemble_character("Harbor_Angler", angler, (4.5, 9.1, 0.45), radians(-18), crew_coll, pose_fn=pose_angler)
    batches.append((list(angler.values()), {**PREVIEW_PAL, SKIN: "d88e61", HAIR: "241f28"}, "Angler"))

    # Export clean GLB
    bpy.ops.export_scene.gltf(
        filepath=str(HERE / "Marina.glb"),
        export_format="GLB",
        export_yup=True,
        export_vertex_color="ACTIVE",
        export_apply=False,
    )

    for objs, pal, prefix in batches:
        apply_preview_materials(objs, pal, prefix)

    # Add a clean Water plane in a separate collection for the .blend preview
    water_coll = bpy.data.collections.new("Water")
    scene.collection.children.link(water_coll)
    bpy.ops.mesh.primitive_plane_add(size=60, location=(0.0, 8.0, 0.0))
    water = bpy.context.object
    water.name = "HarborWater"
    for c in list(water.users_collection):
        c.objects.unlink(water)
    water_coll.objects.link(water)
    wm = bpy.data.materials.new("WaterMat")
    if not wm.node_tree:
        wm.use_nodes = True
    bsdf = wm.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (0.04, 0.28, 0.38, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.22
    water.data.materials.append(wm)

    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            space = area.spaces.active
            space.shading.color_type = "MATERIAL"
            space.overlay.show_overlays = False

    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "Marina.blend"), compress=True)
    print("Saved Marina.blend and Marina.glb")


if __name__ == "__main__":
    main()
