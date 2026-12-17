"""
WorldBuilder Asset Generator: Gillette Stadium (Foxborough, Massachusetts)
Full exterior + interior bowl model matching blueprint elevations/plan, aerial imagery, and 2023 Lighthouse upgrades:
  1. Gillette_FieldAndSidelines         - Alternating turf strips, yard lines, Navy PATRIOTS end zones, red dasher wall, goalposts, benches
  2. Gillette_LowerAndClubBowl          - Tri-level 100 Navy Lower Bowl (w/ vomitories) & 200 Club Level (iconic Red East seats!)
  3. Gillette_UpperDecksAndCanopies     - Soaring 300 Upper East/West grandstands, glass Press/Suite tier & cantilevered white steel canopies
  4. Gillette_NorthEndZone_Lighthouse   - 22-story Foxborough Lighthouse w/ beacon, 360 deck, G-P Atrium bridge, curved HD Jumbotron & Enel Plaza
  5. Gillette_ExteriorFacades_And_Ramps - Patriot Place West glass/brick facade, 4 Corner steel ramp towers w/ banners & South Plaza
"""
from math import cos, sin, pi, tau, radians
from pathlib import Path
import bpy
import bmesh
from mathutils import Vector, Euler

OUT_DIR = Path(r"f:\dev\lowpoly world\WorldBuilder\tools\blender\GilletteStadium")

# Gillette Stadium / Patriots Palette (0.83 matte WorldBuilder PBR)
TURF_GREEN = "3d8c47"
TURF_DARK = "32753b"
LINE_WHITE = "f0f3f7"
PATRIOTS_NAVY = "162642"
CLUB_RED = "b82530"
DASHER_RED = "c42832"
SEAT_NAVY = "273b59"
BRICK_RED = "8f3c33"
CONCRETE = "c8ced4"
CONCRETE_DARK = "7c858f"
STEEL_DARK = "323d4a"
STEEL_GREY = "586675"
CANOPY_WHITE = "edf2f7"
GLASS_BLUE = "6088a8"
LIGHTHOUSE_WHITE = "f2f4f7"
PLAZA_PAVE = "8f979e"
LOT_ASPHALT = "3b434d"
GOAL_YELLOW = "f2c22e"
GOLD_TRIM = "d9a938"

# Emissive accents (HD Jumbotron, Lighthouse Beacon, Suite Glow)
SCREEN_GLOW = "5ad2ff"
BEACON_GLOW = "ffdf70"
RIBBON_RED = "ff4450"


class MeshBuilder:
    def __init__(self):
        self.verts = []
        self.faces = []
        self.colors = []
        self._hex_cache = {}

    def rgba(self, hex_str):
        if hex_str not in self._hex_cache:
            h = hex_str.lstrip("#")
            self._hex_cache[hex_str] = (
                int(h[0:2], 16) / 255.0,
                int(h[2:4], 16) / 255.0,
                int(h[4:6], 16) / 255.0,
                1.0,
            )
        return self._hex_cache[hex_str]

    def box(self, cx, cy, cz, sx, sy, sz, col, tilt_x=0.0, tilt_y=0.0, tilt_z=0.0):
        hx, hy, hz = sx * 0.5, sy * 0.5, sz * 0.5
        corners = [
            Vector((-hx, -hy, -hz)), Vector((hx, -hy, -hz)), Vector((hx, hy, -hz)), Vector((-hx, hy, -hz)),
            Vector((-hx, -hy, hz)), Vector((hx, -hy, hz)), Vector((hx, hy, hz)), Vector((-hx, hy, hz)),
        ]
        rot = Euler((tilt_x, tilt_y, tilt_z), 'XYZ').to_matrix()
        c_vec = Vector((cx, cy, cz))
        off = len(self.verts)
        for p in corners:
            self.verts.append(tuple(c_vec + rot @ p))
        self.faces.extend([
            (off + 3, off + 2, off + 1, off + 0),
            (off + 4, off + 5, off + 6, off + 7),
            (off + 0, off + 1, off + 5, off + 4),
            (off + 1, off + 2, off + 6, off + 5),
            (off + 2, off + 3, off + 7, off + 6),
            (off + 3, off + 0, off + 4, off + 7),
        ])
        self.colors.extend([col] * 6)

    def rod(self, a, b, radius, col, segs=8):
        va, vb = Vector(a), Vector(b)
        d = vb - va
        if d.length < 1e-6:
            return
        dn = d.normalized()
        up = Vector((0.0, 0.0, 1.0)) if abs(dn.z) < 0.9 else Vector((1.0, 0.0, 0.0))
        u = dn.cross(up).normalized()
        v = dn.cross(u).normalized()
        pts = []
        for c in (va, vb):
            for i in range(segs):
                th = tau * i / segs
                pts.append(tuple(c + (u * cos(th) + v * sin(th)) * radius))
        off = len(self.verts)
        self.verts.extend(pts)
        for i in range(segs):
            inext = (i + 1) % segs
            self.faces.append((off + i, off + inext, off + segs + inext, off + segs + i))
            self.colors.append(col)
        self.faces.append(tuple(off + i for i in range(segs - 1, -1, -1)))
        self.faces.append(tuple(off + segs + i for i in range(segs)))
        self.colors.extend([col, col])

    def tapered_cyl(self, cx, cy, z0, z1, r0, r1, col, segs=12):
        pts = []
        for z, r in ((z0, r0), (z1, r1)):
            for i in range(segs):
                th = tau * i / segs
                pts.append((cx + r * cos(th), cy + r * sin(th), z))
        off = len(self.verts)
        self.verts.extend(pts)
        for i in range(segs):
            inext = (i + 1) % segs
            self.faces.append((off + i, off + inext, off + segs + inext, off + segs + i))
            self.colors.append(col)
        self.faces.append(tuple(off + i for i in range(segs - 1, -1, -1)))
        self.faces.append(tuple(off + segs + i for i in range(segs)))
        self.colors.extend([col, col])

    def oval(self, cx, cy, cz, rx, ry, rz, col, n=10, m=4):
        rings = []
        for j in range(1, m):
            ph = pi * j / m
            sp, cp = sin(ph), cos(ph)
            ring = []
            for i in range(n):
                th = tau * i / n
                ring.append(len(self.verts))
                self.verts.append((cx + rx * sp * cos(th), cy + ry * sp * sin(th), cz + rz * cp))
            rings.append(ring)
        top_idx = len(self.verts)
        self.verts.append((cx, cy, cz + rz))
        bot_idx = len(self.verts)
        self.verts.append((cx, cy, cz - rz))
        for i in range(n):
            inext = (i + 1) % n
            self.faces.append((top_idx, rings[0][i], rings[0][inext]))
            self.faces.append((bot_idx, rings[-1][inext], rings[-1][i]))
            self.colors.extend([col, col])
        for j in range(len(rings) - 1):
            r0, r1 = rings[j], rings[j + 1]
            for i in range(n):
                inext = (i + 1) % n
                self.faces.append((r0[i], r1[i], r1[inext], r0[inext]))
                self.colors.append(col)

    def super_arc(self, x_in, y_in, x_out, y_out, z0_in, z1_in, z0_out, z1_out, a0, a1, col, segs=12):
        """Extruded superellipse stadium arc band (p=2.6 matches rounded-rectangle Gillette bowl!)."""
        def spt(a, rx, ry):
            ca, sa = cos(a), sin(a)
            sx = 1.0 if ca >= 0 else -1.0
            sy = 1.0 if sa >= 0 else -1.0
            return sx * (abs(ca) ** 0.72) * rx, sy * (abs(sa) ** 0.72) * ry

        pts = []
        for i in range(segs + 1):
            a = a0 + (a1 - a0) * (i / segs)
            xi, yi = spt(a, x_in, y_in)
            xo, yo = spt(a, x_out, y_out)
            pts.extend([
                (xi, yi, z0_in),
                (xo, yo, z0_out),
                (xo, yo, z1_out),
                (xi, yi, z1_in),
            ])
        off = len(self.verts)
        self.verts.extend(pts)
        for i in range(segs):
            b0 = off + i * 4
            b1 = off + (i + 1) * 4
            for k in range(4):
                kn = (k + 1) % 4
                self.faces.append((b0 + k, b1 + k, b1 + kn, b0 + kn))
                self.colors.append(col)
        e0 = off + segs * 4
        self.faces.append((off + 3, off + 2, off + 1, off + 0))
        self.faces.append((e0 + 0, e0 + 1, e0 + 2, e0 + 3))
        self.colors.extend([col, col])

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


# Gillette coordinate convention (matching blueprint North=up +Y, South=-Y, West=-X, East=+X):
# Field length runs North-South along Y (-13.5..+13.5m scaled ~1:4.2), East/West sidelines along X (-7.5..+7.5m).


def build_field_and_sidelines(coll):
    mb = MeshBuilder()

    # Exterior paved plaza apron & dark parking surround
    mb.box(0.0, 2.0, -0.35, 58.0, 74.0, 0.50, LOT_ASPHALT)
    mb.box(0.0, 2.5, -0.04, 42.0, 56.0, 0.12, PLAZA_PAVE)

    # Playing Field Concrete Sub-apron + Red Padded Sideline/Endzone Perimeter Dasher Wall
    mb.box(0.0, 0.0, 0.04, 17.5, 29.8, 0.12, CONCRETE)
    for sx in (-8.5, 8.5):
        mb.box(sx, 0.0, 0.36, 0.45, 29.4, 0.55, DASHER_RED)
    for sy in (-14.5, 14.5):
        mb.box(0.0, sy, 0.36, 17.4, 0.45, 0.55, DASHER_RED)

    # Alternating Turf Bands (10 bands between -10..+10 = 100 yds + two Navy PATRIOTS End Zones!)
    for i in range(10):
        y_c = -9.0 + i * 2.0
        mb.box(0.0, y_c, 0.12, 13.8, 2.0, 0.06, TURF_GREEN if i % 2 == 0 else TURF_DARK)
    # Navy PATRIOTS End Zones (North & South, 2.2m deep)
    for sy in (-11.1, 11.1):
        mb.box(0.0, sy, 0.12, 13.8, 2.2, 0.06, PATRIOTS_NAVY)
        # Wordmark bar accents inside end zone
        mb.box(0.0, sy, 0.155, 6.4, 0.55, 0.02, LINE_WHITE)
        mb.box(0.0, sy, 0.165, 5.8, 0.35, 0.02, CLUB_RED)
    # White Yard Lines & Sideline Borders
    for wx in (-6.95, 6.95):
        mb.box(wx, 0.0, 0.16, 0.22, 24.4, 0.03, LINE_WHITE)
    for i in range(11):
        mb.box(0.0, -10.0 + i * 2.0, 0.16, 13.8, 0.12, 0.03, LINE_WHITE)
    # Midfield Flying Elvis triangular crest accent
    mb.box(0.0, 0.0, 0.165, 1.5, 1.1, 0.025, PATRIOTS_NAVY)
    mb.box(0.0, 0.0, 0.175, 1.1, 0.45, 0.025, CLUB_RED)

    # Yellow NFL Goalposts (North Y=+12.2, South Y=-12.2)
    for gy, gdir in ((12.25, 1.0), (-12.25, -1.0)):
        mb.rod((0.0, gy + gdir * 0.4, 0.12), (0.0, gy, 1.25), 0.08, GOAL_YELLOW, 7)
        mb.rod((-1.25, gy, 1.25), (1.25, gy, 1.25), 0.06, GOAL_YELLOW, 7)
        for ux in (-1.25, 1.25):
            mb.rod((ux, gy, 1.25), (ux, gy, 3.25), 0.05, GOAL_YELLOW, 7)

    # Sideline Team Benches (East & West)
    for bx in (-7.65, 7.65):
        for by in (-3.2, 0.0, 3.2):
            mb.box(bx, by, 0.28, 0.48, 2.2, 0.24, STEEL_DARK)

    return mb.build_mesh("Gillette_FieldAndSidelines", coll)


def build_lower_and_club_bowl(coll):
    mb = MeshBuilder()

    # 1) Continuous Lower Bowl (100-Level Navy seats wrapping all 4 quadrants around the field!)
    # Broken into clean sections with subtle stair vomitories & 4 corner curves
    # East & West Sidelines (straight + subtle curve): superellipse rx=9.4..13.8, ry=15.4..19.8
    for tier in range(7):
        t0 = tier / 7.0
        rx0, ry0 = 9.2 + tier * 0.65, 15.2 + tier * 0.65
        rx1, ry1 = rx0 + 0.58, ry0 + 0.58
        z_t = 0.72 + tier * 0.42
        # West (100s) + East (100s) + South End Zone (100s) — North stays open/terrace under Lighthouse!
        mb.super_arc(rx0, ry0, rx1, ry1, 0.12, z_t, 0.12, z_t, radians(112), radians(428), SEAT_NAVY, segs=22)

    # North End Zone Lower Terrace / Optum Field Lounge Pavilion (directly behind North End Zone!)
    mb.box(0.0, 16.5, 1.15, 13.5, 3.2, 2.1, BRICK_RED)
    mb.box(0.0, 14.95, 1.15, 11.5, 0.25, 1.65, GLASS_BLUE)  # Optum Field Lounge field-level glass!

    # 2) Club Level (200-Level EL. 107'): Bright RED signature East Club Seats + West Club Glass Atrium!
    # Notice in Photo #3: East Side (top right) has bright RED 200-level club seats spanning the whole sideline!
    for tier in range(5):
        rx0, ry0 = 14.0 + tier * 0.58, 20.0 + tier * 0.58
        rx1, ry1 = rx0 + 0.52, ry0 + 0.52
        z_t = 4.15 + tier * 0.46
        # East Sideline = iconic Red Seats (-52 to +52 deg)
        mb.super_arc(rx0, ry0, rx1, ry1, 3.6, z_t, 3.6, z_t, radians(-52), radians(52), CLUB_RED, segs=10)
        # West Sideline = Navy/Club Seats (128 to 232 deg) + South Horseshoe Connect
        mb.super_arc(rx0, ry0, rx1, ry1, 3.6, z_t, 3.6, z_t, radians(128), radians(308), SEAT_NAVY, segs=14)

    # Putnam Club Glass Atrium Curtain Wall Ribbon behind 200-level East & West
    for a0, a1 in [(radians(-50), radians(50)), (radians(130), radians(230))]:
        mb.super_arc(17.1, 23.1, 17.5, 23.5, 3.6, 6.45, 3.6, 6.45, a0, a1, GLASS_BLUE, segs=10)
    # Red LED Fascia Ribbon wrapping front edge of Club Deck
    mb.super_arc(13.8, 19.8, 14.1, 20.1, 3.45, 3.85, 3.45, 3.85, radians(115), radians(425), RIBBON_RED, segs=22)

    return mb.build_mesh("Gillette_LowerAndClubBowl", coll)


def build_upper_decks_and_canopies(coll):
    mb = MeshBuilder()

    # 1) Luxury Suite & Media Press Box Double-Tier Band below East/West Upper Decks
    for a0, a1 in [(radians(-46), radians(46)), (radians(134), radians(226))]:
        mb.super_arc(14.6, 20.6, 17.4, 23.4, 6.45, 8.35, 6.45, 8.35, a0, a1, STEEL_DARK, segs=10)
        mb.super_arc(14.4, 20.4, 14.7, 20.7, 6.65, 8.15, 6.65, 8.15, a0, a1, GLASS_BLUE, segs=10)

    # 2) Soaring 300-Level Upper Decks (East & West Grandstands, 8 steep raked tiers EL. 208'!)
    # Notice in blueprint & Photo #3: East/West sides soar high while North & South remain lower/open!
    for a0, a1 in [(radians(-48), radians(48)), (radians(132), radians(228))]:
        for tier in range(8):
            rx0 = 15.2 + tier * 0.62
            ry0 = 21.2 + tier * 0.62
            z_t = 8.75 + tier * 0.62
            mb.super_arc(rx0, ry0, rx0 + 0.56, ry0 + 0.56, 8.2, z_t, 8.2, z_t, a0, a1, SEAT_NAVY, segs=10)

    # Upper Deck Perimeter Concrete Back Wall
    for a0, a1 in [(radians(-48), radians(48)), (radians(132), radians(228))]:
        mb.super_arc(20.1, 26.1, 20.6, 26.6, 8.2, 14.4, 8.2, 14.4, a0, a1, CONCRETE_DARK, segs=10)

    # 3) Iconic Cantilevered White Tubular Steel Roof Canopies (East & West Upper Deck crowns!)
    for a0, a1, sgn in [(radians(-48), radians(48), 1.0), (radians(132), radians(228), -1.0)]:
        # White canopy roof plane sloping slightly upward toward field (exact blueprint profile!)
        mb.super_arc(15.4, 21.4, 20.8, 26.8, 15.65, 16.05, 14.55, 14.95, a0, a1, CANOPY_WHITE, segs=12)
        # Exposed Steel Cantilever Roof Truss Arms supporting canopy from rear wall columns
        for k in range(7):
            ang = a0 + (a1 - a0) * (k / 6.0)
            ca, sa = cos(ang), sin(ang)
            sx = 1.0 if ca >= 0 else -1.0
            sy = 1.0 if sa >= 0 else -1.0
            xi = sx * (abs(ca) ** 0.72) * 15.8
            yi = sy * (abs(sa) ** 0.72) * 21.8
            xo = sx * (abs(ca) ** 0.72) * 20.4
            yo = sy * (abs(sa) ** 0.72) * 26.4
            mb.rod((xo, yo, 13.6), (xo, yo, 14.7), 0.18, STEEL_GREY, 6)
            mb.rod((xo, yo, 14.6), (xi, yi, 15.7), 0.16, STEEL_GREY, 6)
            mb.rod((xo, yo, 13.4), (xi, yi, 15.7), 0.12, STEEL_DARK, 6)

    return mb.build_mesh("Gillette_UpperDecksAndCanopies", coll)


def build_north_endzone_lighthouse(coll):
    """2023 Signature 22-story Gillette Lighthouse Tower + Observation Deck + G-P Atrium Bridge + Curved HD Jumbotron."""
    mb = MeshBuilder()

    # 1) Massive Curved North End Zone 370x60 HD Videoboard + Steel Bridge Supports (around Y=+19.8)
    mb.super_arc(14.0, 19.8, 14.5, 20.3, 6.2, 11.4, 6.2, 11.4, radians(68), radians(112), STEEL_DARK, segs=12)
    mb.super_arc(13.85, 19.65, 14.1, 19.9, 6.5, 11.1, 6.5, 11.1, radians(70), radians(110), SCREEN_GLOW, segs=12)

    # 2) Global Partners (G-P) Glass Atrium & Skybridge linking East & West upper concourses!
    mb.box(0.0, 22.8, 4.6, 20.0, 4.6, 4.8, CONCRETE_DARK)
    mb.box(0.0, 20.45, 4.8, 18.6, 0.28, 3.6, GLASS_BLUE)  # Panoramic field-view atrium glass!
    mb.box(0.0, 25.12, 4.8, 18.2, 0.16, 3.4, GLASS_BLUE)  # Exterior North Elevation curtain wall glass!
    mb.box(0.0, 25.22, 6.25, 8.8, 0.14, 0.65, RIBBON_RED) # North Entrance Patriots signage band!
    # Diagonal Steel Bridge Columns anchoring North Skybridge down to Enel Plaza
    for bx in (-7.2, 7.2):
        mb.box(bx, 22.0, 3.4, 1.8, 2.2, 6.8, BRICK_RED)

    # 3) Iconic 22-story Gillette Lighthouse Tower (shifted slightly right/west of screen like real venue & Photo #3!)
    lh_x, lh_y = -6.8, 23.6
    # Masonry base pedestal
    mb.box(lh_x, lh_y, 2.5, 3.8, 3.8, 5.0, BRICK_RED)
    # Tall soaring tapered white Lighthouse shaft (rising well above the 16m upper canopies -> 22.5m!)
    mb.tapered_cyl(lh_x, lh_y, 4.8, 17.8, 1.75, 1.05, LIGHTHOUSE_WHITE, segs=12)
    # 360-Degree Observation Deck Gallery Rim + Railing + Lantern Room
    mb.tapered_cyl(lh_x, lh_y, 17.6, 18.4, 1.48, 1.62, PATRIOTS_NAVY, segs=12)
    mb.tapered_cyl(lh_x, lh_y, 18.4, 19.1, 1.60, 1.60, CLUB_RED, segs=12)
    mb.tapered_cyl(lh_x, lh_y, 19.1, 20.6, 1.05, 1.05, BEACON_GLOW, segs=10)  # Glowing lighthouse lantern!
    mb.tapered_cyl(lh_x, lh_y, 20.6, 22.2, 1.25, 0.08, PATRIOTS_NAVY, segs=12)  # Navy pointed cupola cap

    # 4) Enel Plaza Grand Entrance Stairs + Navy-Roofed Gate Pavilions behind North End Zone (matching Photo #3 top-left!)
    for st in range(5):
        mb.box(0.0, 26.2 + st * 0.75, 0.25 + (4 - st) * 0.35, 11.5, 0.85, 0.45, CONCRETE)
    for gx, gy, sx, sy, rz in [(-9.5, 29.5, 5.5, 3.8, 18.0), (8.2, 29.8, 5.2, 3.6, -15.0)]:
        mb.box(gx, gy, 1.0, sx, sy, 1.8, BRICK_RED, tilt_z=radians(rz))
        mb.box(gx, gy, 2.05, sx + 0.6, sy + 0.6, 0.35, PATRIOTS_NAVY, tilt_z=radians(rz))  # Navy gate canopy roof

    return mb.build_mesh("Gillette_NorthEndZone_Lighthouse", coll)


def build_exterior_facades_and_ramps(coll):
    """West Patriot Place Brick & Glass Atrium Building, South Horseshoe Plaza & 4 Corner Steel Ramp Towers."""
    mb = MeshBuilder()

    # 1) West Side Exterior Complex ("Patriot Place" Red Brick Podium + White-Roofed Glass Club Atrium, left in Photo #3)
    mb.box(-20.5, 0.0, 4.4, 4.2, 28.5, 8.8, GLASS_BLUE)       # Multi-story West Club glass facade
    mb.box(-21.2, 0.0, 8.95, 4.6, 29.2, 0.45, CANOPY_WHITE)    # Crisp white modern atrium roof
    mb.box(-22.2, -9.5, 3.6, 3.2, 9.2, 7.2, BRICK_RED)         # Brick stair & entry wings
    mb.box(-22.2, 9.5, 3.6, 3.2, 9.2, 7.2, BRICK_RED)
    # Center Atrium Entry Canopy projecting onto West Patriot Place plaza
    mb.box(-23.2, 0.0, 2.8, 3.2, 10.5, 5.6, CONCRETE)
    mb.box(-23.6, 0.0, 5.7, 3.8, 11.2, 0.35, CANOPY_WHITE)

    # 2) East Side Exterior Brick & Concrete Atrium Curtain (matching blueprint & aerial right edge)
    mb.box(20.6, 0.0, 4.2, 3.4, 27.0, 8.4, CONCRETE_DARK)
    mb.box(21.4, 0.0, 4.2, 2.0, 22.0, 7.6, BRICK_RED)
    mb.box(21.4, 0.0, 8.15, 3.2, 23.5, 0.40, CANOPY_WHITE)

    # 3) South End Zone Concourse Plaza + Supported Secondary Jumbotron!
    mb.box(0.0, -24.5, 1.8, 16.5, 3.6, 3.6, BRICK_RED)
    for sx_p in (-4.2, 4.2):
        mb.rod((sx_p, -20.5, 0.10), (sx_p, -20.5, 6.2), 0.24, STEEL_DARK, 8)
    mb.box(0.0, -20.5, 7.2, 10.5, 0.45, 2.6, STEEL_DARK)
    mb.box(0.0, -20.2, 7.2, 9.8, 0.14, 2.2, SCREEN_GLOW)       # South End Zone Scoreboard!

    # 4) FOUR ICONIC CORNER EXTERNAL STEEL SWITCHBACK RAMP TOWERS (NW, NE, SW, SE — unmistakable silhouette!)
    corners = [
        (-16.8, 22.5, radians(38)),   # North-West Gate Ramp Tower
        (16.8, 22.5, radians(-38)),   # North-East Gate Ramp Tower
        (-16.8, -22.5, radians(-38)), # South-West Gate Ramp Tower
        (16.8, -22.5, radians(38)),   # South-East Gate Ramp Tower
    ]
    for tx, ty, tz in corners:
        rot = Euler((0.0, 0.0, tz), 'XYZ').to_matrix()
        c_v = Vector((tx, ty, 0.0))
        # Structural steel frame box columns + concrete ramp deck tiers + vertical Championship Banners!
        for lx in (-2.4, 2.4):
            for ly in (-1.4, 1.4):
                p0 = c_v + rot @ Vector((lx, ly, 0.0))
                p1 = c_v + rot @ Vector((lx, ly, 12.6))
                mb.rod(tuple(p0), tuple(p1), 0.18, STEEL_DARK, 6)
        # 4 stacked ramp deck slabs inside tower
        for lv in range(4):
            mb.box(tx, ty, 1.8 + lv * 2.8, 4.9, 2.8, 0.24, CONCRETE, tilt_x=radians(4 if lv % 2 == 0 else -4), tilt_z=tz)
        # Vertical Patriots Banner Panels hanging on exterior steel grid!
        b_col = CLUB_RED if tx < 0 else PATRIOTS_NAVY
        bp = c_v + rot @ Vector((0.0, 1.55 if ty > 0 else -1.55, 6.8))
        mb.box(bp.x, bp.y, bp.z, 3.2, 0.18, 6.2, b_col, tilt_z=tz)

    return mb.build_mesh("Gillette_ExteriorFacades_And_Ramps", coll)


def hex_to_linear(h):
    return tuple((int(h[k:k + 2], 16) / 255.0) ** 2.2 for k in (0, 2, 4))


def apply_preview_materials(objs, emissive_hexes=()):
    emissive_lin = {tuple(round(c, 3) for c in hex_to_linear(h)) for h in emissive_hexes}
    mats = {}
    for obj in objs:
        me = obj.data
        ca = me.color_attributes.active_color
        for poly in me.polygons:
            r, g, b, _ = ca.data[poly.loop_start].color
            rgb = (r ** 2.2, g ** 2.2, b ** 2.2)
            key = tuple(round(c, 4) for c in rgb)
            if key not in mats:
                mat = bpy.data.materials.new(f"Gillette_Mat_{len(mats)}")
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
            if mat.name not in [m.name for m in me.materials]:
                me.materials.append(mat)
            poly.material_index = me.materials.find(mat.name)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    coll = bpy.data.collections.new("GilletteStadium")
    bpy.context.scene.collection.children.link(coll)

    objs = [
        build_field_and_sidelines(coll),
        build_lower_and_club_bowl(coll),
        build_upper_decks_and_canopies(coll),
        build_north_endzone_lighthouse(coll),
        build_exterior_facades_and_ramps(coll),
    ]
    apply_preview_materials(objs, emissive_hexes=(SCREEN_GLOW, BEACON_GLOW, RIBBON_RED))

    bpy.ops.export_scene.gltf(
        filepath=str(OUT_DIR / "GilletteStadium_Venue.glb"),
        export_format='GLB',
        export_apply=True,
        export_attributes=True,
    )
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_DIR / "GilletteStadium_Venue.blend"))
    print("Saved GilletteStadium_Venue.blend and .glb cleanly.")


if __name__ == "__main__":
    main()
