"""Build the WorldBuilder Boston Aquarium (New England Aquarium) Cutaway Main Building:
Matches user's reference cutaway diagram:
  - Central 3-story Giant Ocean Tank (cylindrical tank + central coral reef pinnacle + underwater residents + Top of the GOT deck)
  - Multi-turn Helical Spiral Viewing Ramp wrapping around the Giant Ocean Tank (Levels 1-3)
  - Level 1 Main Lobby: Entrance, U-shaped Penguin Pool (rock islands & pool), Orange Info Desk,
    Member Services Desk, Lockers, Elevators, Restrooms, ATM, Gift Shop (front right), Amazing Jellies (front left)
  - Crossed Diagonal Atrium Bridges/Escalators connecting Level 1 -> Level 2 -> Level 3
  - Level 2: Cafe balcony overhang, Medical Center (left), Discovery Center & Tropical/Thinking Galleries (right)
  - Level 3: Freshwater Gallery & Edge of the Sea touch-pool (left), Gulf of Maine & Northern Waters Gallery (right)

Outputs BostonAquarium_MainBuilding.blend and .glb.
Run with:
  blender --background --factory-startup --python-exit-code 1 --python tools/blender/BostonAquarium/build_aquarium_building.py
"""
from pathlib import Path
from math import sin, cos, pi, tau, radians
import bpy
import bmesh
from mathutils import Vector

HERE = Path(__file__).resolve().parent

SKIN, HAIR, COAT, PANTS, TRIM, IRIS, KNIT, WHISKERS, BLUSH = range(1, 10)
INK = "221d28"
CONCRETE_DECK = "c6cdd8"
FLOOR_BLUE = "93a6c8"
WALL_SLATE = "384862"
WALL_DARK = "243044"
WATER_TURQ = "38b5d0"
WATER_DEEP = "1d7b9e"
GLASS_RIB = "8bbcd0"
ORANGE_KIOSK = "f08c24"
RED_STAR = "d62828"
CORAL_PINK = "ea687c"
CORAL_GOLD = "eba946"
CORAL_PURP = "8e5ec4"
KELP_GREEN = "3e7c44"
ROCK_GREY = "646e78"
SAND_BEIGE = "d8c49a"
JELLY_CYAN = "52f0ff"
JELLY_MAG = "eb58c2"
TURTLE_GRN = "4d7c42"
SHARK_SLATE = "5d6c7c"
WOOD_TEAK = "a87240"

PREVIEW_PAL = {
    1: "f2b98f",
    2: "462e27",
    3: FLOOR_BLUE,
    4: WALL_SLATE,
    5: ORANGE_KIOSK,
    6: WATER_TURQ,
    7: CONCRETE_DECK,
    8: WALL_DARK,
    9: RED_STAR,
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

    def oval(self, x, y, z, rx, ry, rz, col, tilt_y=0.0, tilt_x=0.0, tilt_z=0.0, n=10, m=5):
        rows = []
        cy, sy = cos(tilt_y), sin(tilt_y)
        cx, sx = cos(tilt_x), sin(tilt_x)
        cz, sz = cos(tilt_z), sin(tilt_z)
        for j in range(m + 1):
            phi = (j / m - 0.5) * 3.03
            row = []
            for i in range(n):
                lx, ly, lz = rx * cos(phi) * cos(i * tau / n), ry * cos(phi) * sin(i * tau / n), rz * sin(phi)
                ax, az = lx * cy - lz * sy, lz * cy + lx * sy
                ay, az2 = ly * cx - az * sx, az * cx + ly * sx
                fx, fy = ax * cz - ay * sz, ay * cz + ax * sz
                row.append((x + fx, y + fy, z + az2))
            rows.append(row)
        self.surface(rows, col)

    def strand(self, path, col, n=7):
        rows = []
        for i, (x, y, z, r) in enumerate(path):
            p_next, p_prev = Vector(path[min(i + 1, len(path) - 1)][:3]), Vector(path[max(i - 1, 0)][:3])
            tangent = p_next - p_prev
            if tangent.length < 1e-6:
                tangent = Vector((0, 0, 1))
            tangent.normalize()
            u = tangent.cross(Vector((0, 1, 0)))
            if u.length < 0.01:
                u = tangent.cross(Vector((1, 0, 0)))
            u.normalize()
            v = tangent.cross(u)
            rows.append([Vector((x, y, z)) + r * (u * cos(tau * j / n) + v * sin(tau * j / n)) for j in range(n)])
        self.surface(rows, col)

    def rod(self, a, b, r, col, n=7):
        self.strand([(*a, r), (*b, r)], col, n)

    def box(self, cx, cy, cz, sx, sy, sz, col, tilt_x=0.0, tilt_y=0.0, tilt_z=0.0):
        hx, hy, hz = sx * 0.5, sy * 0.5, sz * 0.5
        corners = [(-hx, -hy, -hz), (hx, -hy, -hz), (hx, hy, -hz), (-hx, hy, -hz),
                   (-hx, -hy, hz), (hx, -hy, hz), (hx, hy, hz), (-hx, hy, hz)]
        cx_r, sx_r, cy_r, sy_r, cz_r, sz_r = cos(tilt_x), sin(tilt_x), cos(tilt_y), sin(tilt_y), cos(tilt_z), sin(tilt_z)
        pts = []
        for x, y, z in corners:
            ax, az = x * cy_r - z * sy_r, z * cy_r + x * sy_r
            ay, az2 = y * cx_r - az * sx_r, az * cx_r + y * sx_r
            fx, fy = ax * cz_r - ay * sz_r, ay * cz_r + ax * sz_r
            pts.append((cx + fx, cy + fy, cz + az2))
        offset = len(self.verts)
        self.verts.extend(pts)
        self.faces.extend([(offset + 3, offset + 2, offset + 1, offset + 0), (offset + 4, offset + 5, offset + 6, offset + 7),
                           (offset + 0, offset + 1, offset + 5, offset + 4), (offset + 1, offset + 2, offset + 6, offset + 5),
                           (offset + 2, offset + 3, offset + 7, offset + 6), (offset + 3, offset + 0, offset + 4, offset + 7)])
        self.colors.extend([col] * 6)

    def ring_deck(self, cx, cy, z_bot, z_top, r_in, r_out, col, a0=0.0, a1=tau, segs=24):
        closed = abs((a1 - a0) - tau) < 1e-4
        pts = []
        faces = []
        for i in range(segs if closed else segs + 1):
            a = a0 + (a1 - a0) * (i / segs)
            ca, sa = cos(a), sin(a)
            pts.extend([
                (cx + r_in * ca, cy + r_in * sa, z_bot),
                (cx + r_out * ca, cy + r_out * sa, z_bot),
                (cx + r_out * ca, cy + r_out * sa, z_top),
                (cx + r_in * ca, cy + r_in * sa, z_top),
            ])
        offset = len(self.verts)
        self.verts.extend(pts)
        count = segs if closed else segs
        for i in range(count):
            b0 = offset + i * 4
            b1 = offset + ((i + 1) % segs) * 4 if closed else offset + (i + 1) * 4
            for k in range(4):
                kn = (k + 1) % 4
                self.faces.append((b0 + k, b1 + k, b1 + kn, b0 + kn))
                self.colors.append(col)
        if not closed:
            # Cap start and end cross sections
            e0 = offset + segs * 4
            self.faces.append((offset + 3, offset + 2, offset + 1, offset + 0))
            self.faces.append((e0 + 0, e0 + 1, e0 + 2, e0 + 3))
            self.colors.extend([col, col])

    def ramp(self, a, b, width, thick, col):
        d = Vector(b) - Vector(a)
        side = Vector((-d.y, d.x, 0.0))
        if side.length < 1e-6:
            side = Vector((1.0, 0.0, 0.0))
        side = side.normalized() * (width * 0.5)
        up = Vector((0.0, 0.0, thick * 0.5))
        va, vb = Vector(a), Vector(b)
        pts = [va - side - up, va + side - up, va + side + up, va - side + up,
               vb - side - up, vb + side - up, vb + side + up, vb - side + up]
        offset = len(self.verts)
        self.verts.extend(tuple(p) for p in pts)
        self.faces.extend([(offset + 3, offset + 2, offset + 1, offset + 0), (offset + 4, offset + 5, offset + 6, offset + 7),
                           (offset + 0, offset + 1, offset + 5, offset + 4), (offset + 1, offset + 2, offset + 6, offset + 5),
                           (offset + 2, offset + 3, offset + 7, offset + 6), (offset + 3, offset + 0, offset + 4, offset + 7)])
        self.colors.extend([col] * 6)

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


def build_giant_ocean_tank(coll):
    """Builds the 3-level Giant Ocean Tank + central coral reef + open-window spiral ramp!"""
    got_y = 4.2  # Anchored in rear-center of atrium (Y=+4.2), matching the reference cutaway!

    # 1. Main Cylindrical Tank Structure + Open Window Mullions + Top of GOT Rim
    mb = MeshBuilder()
    r_tank = 3.25
    # Solid lower pedestal collar + sandy/rock seabed inside base (`Z = 0.25..0.85`)
    mb.ring_deck(0.0, got_y, 0.0, 0.72, 0.0, r_tank + 0.18, WALL_SLATE, segs=24)
    mb.oval(0.0, got_y, 0.75, r_tank - 0.1, r_tank - 0.1, 0.22, SAND_BEIGE, n=20, m=4)
    # Vertical Structural Frame Mullions around cylinder (open windows between so interior reef is 100% visible!)
    for k in range(12):
        a = k * tau / 12
        px, py = (r_tank + 0.04) * cos(a), got_y + (r_tank + 0.04) * sin(a)
        mb.rod((px, py, 0.70), (px, py, 9.65), 0.11, GLASS_RIB, 6)
    # Horizontal Tank Hoops + Water Surface Disc at Z=9.35 ("Top of the GOT")
    for hz in (3.6, 6.6, 9.45):
        mb.ring_deck(0.0, got_y, hz - 0.10, hz + 0.10, r_tank - 0.02, r_tank + 0.16, WALL_SLATE, segs=24)
    mb.oval(0.0, got_y, 9.25, r_tank - 0.05, r_tank - 0.05, 0.08, WATER_TURQ, n=22, m=4)

    # 3 Distinct Concentric Spiral Viewing Ramp Rings (Level 1 -> Level 2 -> Top of the GOT, matching image!)
    for rz, rw_in, rw_out in [(2.6, 3.35, 4.65), (5.6, 3.35, 4.65), (8.7, 3.35, 4.65)]:
        mb.ring_deck(0.0, got_y, rz - 0.18, rz, rw_in, rw_out, CONCRETE_DECK, a0=-0.15, a1=tau - 0.35, segs=24)
        # Outer glass/railings parapet on each viewing ring
        mb.ring_deck(0.0, got_y, rz, rz + 0.92, rw_out - 0.10, rw_out, GLASS_RIB, a0=-0.15, a1=tau - 0.35, segs=24)
    # Sloping spiral connector segments climbing between rings!
    for seg_i in range(3):
        z0 = 0.25 + seg_i * 2.85
        z1 = z0 + 2.55
        steps = 10
        pts_ramp = []
        for s in range(steps):
            t = s / (steps - 1)
            ang = pi * 0.6 + t * pi * 0.85
            rr = 4.02
            px, py = rr * cos(ang), got_y + rr * sin(ang)
            mb.box(px, py, z0 + t * (z1 - z0), 1.15, 0.95, 0.18, CONCRETE_DECK, tilt_z=ang)
    out_tank = mb.build_mesh("Aquarium_GiantOceanTank_Ramp", coll)

    # 2. Central Caribbean Coral Reef Pinnacle + Sea Turtle & Sharks INSIDE Giant Ocean Tank!
    mb_r = MeshBuilder()
    # Layered stepped reef column (`Z = 0.9 .. 8.2`)
    for rz, rx, ry in [(1.5, 1.85, 1.75), (3.1, 1.55, 1.45), (4.9, 1.35, 1.28), (6.7, 1.05, 0.98), (8.0, 0.65, 0.62)]:
        mb_r.oval(0.0, got_y, rz, rx, ry, 0.85, ROCK_GREY, n=12, m=5)
    # Colorful Coral Heads & Tube Sponges along Reef
    coral_spots = [
        (1.4, -1.1, 2.2, CORAL_PINK, 0.42), (-1.3, -1.2, 3.0, CORAL_GOLD, 0.38),
        (1.1, -1.0, 4.8, CORAL_PURP, 0.36), (-1.0, -0.9, 5.6, CORAL_PINK, 0.34),
        (0.7, -0.8, 7.2, CORAL_GOLD, 0.30), (-0.6, 0.9, 4.2, CORAL_PURP, 0.38),
    ]
    for cx, cy_off, cz, cc, cr in coral_spots:
        mb_r.oval(cx, got_y + cy_off, cz, cr, cr, cr * 0.72, cc, n=8, m=4)
    # Miniature iconic Sea Turtle + Reef Shark circling inside tank!
    mb_r.oval(-1.85, got_y - 1.45, 5.2, 0.45, 0.62, 0.22, TURTLE_GRN, tilt_z=radians(-35), n=10, m=4)
    mb_r.oval(1.95, got_y - 1.25, 3.8, 0.28, 0.95, 0.24, SHARK_SLATE, tilt_z=radians(40), n=10, m=4)
    out_reef = mb_r.build_mesh("Aquarium_GOT_CoralReef", coll)

    return out_tank, out_reef


def build_level1_atrium(coll):
    """Ground Floor Main Lobby + U-Shaped Penguin Pool + Kiosks + Amazing Jellies + Gift Shop."""
    mb = MeshBuilder()
    got_y = 4.2

    # Base Ground Deck (Main trapezoidal/wide lobby matching reference diagram!)
    mb.box(0.0, -1.5, 0.12, 18.8, 17.5, 0.24, FLOOR_BLUE)
    # Side & back partial structural perimeter walls
    mb.box(0.0, 7.1, 1.85, 18.8, 0.28, 3.4, WALL_SLATE)
    for sx in (-9.25, 9.25):
        mb.box(sx, 1.0, 1.85, 0.28, 12.2, 3.4, WALL_SLATE)

    # U-SHAPED PENGUIN TRAY & ROCK ISLANDS (wrapping front-base of Giant Ocean Tank!)
    mb.ring_deck(0.0, got_y, 0.24, 0.78, 3.45, 6.25, CONCRETE_DECK, a0=pi - 0.1, a1=tau + 0.1, segs=22)
    mb.ring_deck(0.0, got_y, 0.28, 0.68, 3.55, 6.05, WATER_TURQ, a0=pi - 0.05, a1=tau + 0.05, segs=22)
    # 3 Rock Islands inside Penguin Pool ("African Penguins", "Little Blue", "Rockhopper")
    for ix, iy, ir in [(-3.6, 1.5, 0.95), (0.0, -0.65, 1.15), (3.8, 1.6, 0.92)]:
        mb.oval(ix, iy, 0.72, ir * 1.15, ir * 0.95, 0.35, ROCK_GREY, n=10, m=4)
        # Penguins perched upright on island!
        for px_o in (-0.35, 0.35):
            mb.oval(ix + px_o, iy, 1.24, 0.14, 0.14, 0.24, INK, n=8, m=4)
            mb.oval(ix + px_o, iy - 0.08, 1.22, 0.10, 0.06, 0.18, "fffaf2", n=8, m=4)

    # SIGNATURE ORANGE LOBBY KIOSKS (exact map placement!)
    # Center-front Information Desk + Member Services (front-left) + Lockers + Elevators + ATM
    mb.box(-0.5, -3.5, 0.72, 4.4, 1.05, 0.96, ORANGE_KIOSK)  # Information Desk
    mb.box(-5.2, -5.6, 0.72, 2.2, 0.95, 0.96, ORANGE_KIOSK, tilt_z=radians(-18))  # Member Services Desk
    mb.box(-7.8, -3.2, 0.92, 1.15, 2.15, 1.45, ORANGE_KIOSK)  # Lockers Bank
    mb.box(-7.8, -5.8, 1.35, 1.35, 1.35, 2.25, ORANGE_KIOSK)  # Left Elevator Tower
    mb.box(5.6, -2.5, 1.15, 0.95, 0.85, 1.85, ORANGE_KIOSK)   # ATM Kiosk
    mb.box(6.4, -0.8, 1.35, 1.35, 1.35, 2.25, ORANGE_KIOSK)   # Right Elevator Tower

    # FRONT-LEFT WING: "AMAZING JELLIES" OPEN CUTAWAY GALLERY BAY (open toward -Y)
    mb.box(-7.2, -7.8, 0.20, 3.8, 3.4, 0.24, WALL_DARK, tilt_z=radians(16))  # floor
    mb.box(-7.2, -7.8, 2.55, 3.8, 3.4, 0.22, WALL_DARK, tilt_z=radians(16))  # canopy roof
    mb.box(-7.55, -6.45, 1.38, 3.8, 0.28, 2.25, WALL_DARK, tilt_z=radians(16))  # rear wall
    mb.box(-9.05, -8.15, 1.38, 0.28, 3.2, 2.25, WALL_DARK, tilt_z=radians(16))  # left side wall
    for jx, jy, jz, jc in [
        (-8.05, -7.35, 1.35, JELLY_CYAN),
        (-7.10, -7.62, 1.48, JELLY_MAG),
        (-6.15, -7.90, 1.35, JELLY_CYAN),
    ]:
        mb.rod((jx, jy, 0.32), (jx, jy, 2.44), 0.26, jc, 10)
        mb.oval(jx, jy, jz + 0.12, 0.22, 0.22, 0.16, jc, n=10, m=4)
    mb.box(-7.2, -9.28, 2.56, 3.2, 0.14, 0.24, JELLY_CYAN, tilt_z=radians(16))  # glowing sign strip

    # FRONT-RIGHT WING: "GIFT SHOP" ANGLED RETAIL BAY + ENTRANCE MAT & RED STAR LANDMARK!
    mb.box(6.6, -7.6, 0.30, 4.4, 3.4, 0.28, CONCRETE_DECK, tilt_z=radians(-14))
    mb.box(7.8, -7.6, 1.05, 0.65, 2.6, 1.35, WOOD_TEAK, tilt_z=radians(-14))  # Merchandise shelves
    # Entrance Floor Strip + Cafe Reference Star Accent
    mb.box(-0.6, -9.2, 0.26, 4.8, 1.4, 0.08, WATER_DEEP)
    mb.oval(5.2, -5.4, 0.32, 0.65, 0.65, 0.08, RED_STAR, n=10, m=3)

    return mb.build_mesh("Aquarium_Level1_Atrium", coll)


def build_upper_galleries_bridges(coll):
    """Crossed Diagonal Atrium Ramps + Level 2 Cafe/Medical/Tropical + Level 3 Galleries."""
    mb = MeshBuilder()

    # CROSSED DIAGONAL ATRIUM BRIDGES / ESCALATOR RAMPS (flat crisp planks in front of GOT!)
    # Ramp A: climbs from Level 1 right front (X=+5.8, Y=-2.0, Z=0.4) -> Level 2 left (X=-5.8, Y=+1.4, Z=3.85)
    mb.ramp((5.8, -2.0, 0.42), (-5.8, 1.4, 3.85), 1.05, 0.24, FLOOR_BLUE)
    # Ramp B: climbs from Level 2 left (X=-5.8, Y=-1.6, Z=3.85) -> Level 3 right (X=+5.8, Y=+1.6, Z=7.02)
    mb.ramp((-5.8, -1.6, 3.85), (5.8, 1.6, 7.02), 1.05, 0.24, CONCRETE_DECK)

    # LEVEL 2 BALCONIES (Z = 3.85)
    # Front-right Cafe Overhang Balcony + Medical Center (Left rear) + Discovery/Tropical (Right rear)
    mb.box(6.6, -5.4, 3.85, 4.4, 3.2, 0.26, WATER_TURQ, tilt_z=radians(-12))  # Cafe Balcony
    mb.rod((8.35, -6.15, 0.24), (8.35, -6.15, 3.85), 0.14, WALL_SLATE, 8)    # Cafe balcony corner support
    for cx in (5.6, 7.2):
        mb.rod((cx, -5.2, 3.96), (cx, -5.2, 4.55), 0.05, INK, 7)            # Cafe table stems
        mb.oval(cx, -5.2, 4.55, 0.42, 0.42, 0.06, CONCRETE_DECK, n=10, m=4)  # Cafe bistro tables
    mb.box(-7.0, 2.2, 3.85, 4.6, 4.2, 0.28, FLOOR_BLUE)   # Medical Center Deck
    mb.box(7.0, 2.2, 3.85, 4.6, 4.2, 0.28, FLOOR_BLUE)    # Discovery Center & Tropical Gallery Deck

    # LEVEL 3 TOP GALLERIES (Z = 7.05): Freshwater / Edge of the Sea (Left) + Gulf of Maine / Northern Waters (Right)
    mb.box(-6.8, 2.4, 7.05, 5.2, 5.4, 0.30, FLOOR_BLUE)
    mb.box(-6.2, 2.8, 7.38, 2.2, 1.8, 0.42, WATER_TURQ)   # Edge of the Sea Touch Tank Pool!
    mb.box(6.8, 2.4, 7.05, 5.2, 5.4, 0.30, FLOOR_BLUE)
    mb.box(6.2, 2.8, 7.65, 2.4, 2.2, 0.95, WATER_DEEP)    # Gulf of Maine Tank!

    # Atrium Support Pillars & Safety Glass Balustrades
    for px, py in [(-8.8, 4.6), (8.8, 4.6), (-8.8, -0.4), (8.8, -0.4)]:
        mb.rod((px, py, 0.2), (px, py, 7.1), 0.16, WALL_SLATE, 8)

    return mb.build_mesh("Aquarium_Level2_Level3_Galleries", coll)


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
    coll = bpy.data.collections.new("BostonAquarium")
    scene.collection.children.link(coll)

    got, reef = build_giant_ocean_tank(coll)
    lvl1 = build_level1_atrium(coll)
    upper = build_upper_galleries_bridges(coll)

    bpy.ops.export_scene.gltf(
        filepath=str(HERE / "BostonAquarium_MainBuilding.glb"),
        export_format="GLB",
        export_yup=True,
        export_vertex_color="ACTIVE",
        export_apply=False,
    )

    apply_preview_materials(
        [got, reef, lvl1, upper], PREVIEW_PAL, "Aquarium",
        emissive_hexes=(JELLY_CYAN, JELLY_MAG),
    )

    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            space = area.spaces.active
            space.shading.color_type = "MATERIAL"
            space.overlay.show_overlays = False

    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "BostonAquarium_MainBuilding.blend"), compress=True)
    print("Saved BostonAquarium_MainBuilding.blend and .glb")


if __name__ == "__main__":
    main()
