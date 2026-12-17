"""
WorldBuilder Asset Generator: NASA Kennedy Space Center Launch Complex 39 (KSC / LC-39B)
Complete spaceport infrastructure matching KSC architectural proportions:
  1. KSC_Pad39B_FlameTrench       - Pad 39B concrete mound, 58-deg heat-brick flame deflector trench, LH2/LOX cryo spheres, 400k-gal water tower
  2. KSC_LightningTowers_3        - Three tall 600-ft-proportion lattice lightning towers w/ fiberglass masts & beacon lights
  3. KSC_Crawlerway_And_Transporter - Dual-lane Alabama river-rock Crawlerway + pad incline + NASA Crawler-Transporter
  4. KSC_VehicleAssemblyBuilding  - Iconic VAB (525-ft proportion) w/ open High Bay 1 crane/doors, NASA meatball & US flag
  5. KSC_LaunchControlCenter      - 4-story Firing Room LCC w/ angled pad-view windows, telemetry dishes & press Countdown Clock
"""
from math import cos, sin, pi, tau, radians
from pathlib import Path
import bpy
import bmesh
from mathutils import Vector, Euler

OUT_DIR = Path(r"f:\dev\lowpoly world\WorldBuilder\tools\blender\NASASpaceCenter")

# KSC / NASA Palette (0.83 matte WorldBuilder PBR)
COAST_TURF = "4a7c4e"
ASPHALT = "333a42"
RIVER_ROCK = "9b8f82"
CONCRETE = "c8ced4"
CONCRETE_DARK = "747c85"
VAB_WHITE = "e6ebf0"
VAB_DARK = "2b333d"
STEEL_GREY = "586675"
STEEL_DARK = "323d4a"
STEEL_LIGHT = "8895a3"
STEEL_RED = "c83b2b"
NASA_BLUE = "1c4da1"
NASA_RED = "cf2f29"
NASA_ORANGE = "e67324"
BRICK_HEAT = "8a412d"
CRYO_WHITE = "f2f5f8"
GLASS_DARK = "284666"
CRANE_YELLOW = "e8b824"

BEACON_RED = "ff3b30"
CLOCK_GLOW = "ff9e2c"
WINDOW_GLOW = "5ed4ff"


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

    def oval(self, cx, cy, cz, rx, ry, rz, col, n=12, m=6):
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


# Layout coordinates (Pad 39B sits at Y=+14.0, X=0.0; VAB at Y=-28.0, X=-6.5; LCC at Y=-24.0, X=+12.5)
PAD_X, PAD_Y = 0.0, 14.0


def build_pad_and_flame_trench(coll):
    mb = MeshBuilder()

    # Florida Space Coast site base & blast apron
    mb.box(0.0, -4.0, -0.35, 68.0, 86.0, 0.70, COAST_TURF)
    mb.box(PAD_X, PAD_Y, 0.08, 34.0, 32.0, 0.20, ASPHALT)

    # Elevated Launch Complex 39B Concrete Mound split cleanly by central North-South Flame Trench!
    # Left mound block (X=-6.8..-2.2), Right mound block (X=+2.2..+6.8), leaving open 4.4m-wide Flame Trench down center!
    for sx in (-1, 1):
        mb.box(sx * 5.8, PAD_Y, 1.35, 6.8, 15.0, 2.55, CONCRETE)
        mb.box(sx * 9.8, PAD_Y, 0.95, 2.2, 13.5, 1.75, CONCRETE_DARK, tilt_y=radians(-14 * sx))
        # Blast perimeter barrier wall
        mb.box(sx * 8.6, PAD_Y, 2.95, 0.45, 14.0, 0.75, CONCRETE_DARK)

    # Flame Trench Floor & Double-Sided 58-degree Heat-Brick Flame Deflector Wedge!
    mb.box(PAD_X, PAD_Y, 0.16, 4.8, 19.5, 0.18, BRICK_HEAT)
    mb.box(PAD_X, PAD_Y - 1.2, 1.05, 3.8, 3.4, 1.55, BRICK_HEAT, tilt_x=radians(36))
    mb.box(PAD_X, PAD_Y + 1.2, 1.05, 3.8, 3.4, 1.55, BRICK_HEAT, tilt_x=radians(-36))
    # Bridge Pad Deck Girder Slab spanning across trench around exhaust opening (for ML-1 pedestals!)
    mb.box(PAD_X, PAD_Y - 4.8, 2.45, 5.2, 4.4, 0.45, CONCRETE)
    mb.box(PAD_X, PAD_Y + 4.8, 2.45, 5.2, 4.4, 0.45, CONCRETE)

    # Monumental 400,000-gallon IOP/SS Sound Suppression Water Tower (Pad Left Wing, X=-12.8, Y=19.5)
    wt_x, wt_y = -12.8, PAD_Y + 5.5
    for ax, ay in [(-1.3, -1.3), (1.3, -1.3), (1.3, 1.3), (-1.3, 1.3)]:
        mb.rod((wt_x + ax, wt_y + ay, 0.15), (wt_x + ax * 0.68, wt_y + ay * 0.68, 9.8), 0.18, STEEL_GREY, 7)
    mb.tapered_cyl(wt_x, wt_y, 9.5, 14.8, 2.35, 2.35, CRYO_WHITE, segs=14)
    mb.tapered_cyl(wt_x, wt_y, 14.8, 16.2, 2.35, 0.15, NASA_RED, segs=14)
    # Sound Suppression Pipe Line running from Water Tower into Pad Mound!
    mb.rod((wt_x, wt_y, 9.6), (wt_x, wt_y, 1.4), 0.35, STEEL_LIGHT, 8)
    mb.rod((wt_x, wt_y, 1.4), (-3.2, PAD_Y + 2.0, 1.4), 0.28, STEEL_LIGHT, 8)

    # Cryogenic Liquid Hydrogen (LH2) & Liquid Oxygen (LOX) Giant White Spheres on opposite pad flanks!
    for sp_x, sp_y, r_s in [(13.5, PAD_Y + 6.5, 2.35), (-13.5, PAD_Y - 6.5, 2.10)]:
        mb.box(sp_x, sp_y, 0.22, r_s * 2.2, r_s * 2.2, 0.24, CONCRETE_DARK)
        for k in range(4):
            a = k * tau / 4 + pi * 0.25
            mb.rod((sp_x + r_s * 0.72 * cos(a), sp_y + r_s * 0.72 * sin(a), 0.25),
                   (sp_x + r_s * 0.72 * cos(a), sp_y + r_s * 0.72 * sin(a), r_s + 1.2), 0.14, STEEL_GREY, 6)
        mb.oval(sp_x, sp_y, r_s + 1.2, r_s, r_s, r_s, CRYO_WHITE, n=14, m=7)
        mb.rod((sp_x, sp_y, 0.85), (sp_x * 0.55, PAD_Y, 0.85), 0.18, STEEL_LIGHT, 6)

    return mb.build_mesh("KSC_Pad39B_FlameTrench", coll)


def build_lightning_towers(coll):
    """Three 600-ft-proportion KSC Lattice Lightning Protection Towers ringing Pad 39B + fiberglass masts."""
    mb = MeshBuilder()
    towers = [
        (PAD_X - 16.5, PAD_Y + 12.5),
        (PAD_X + 16.5, PAD_Y + 12.5),
        (PAD_X + 14.5, PAD_Y - 11.5),
    ]
    for tx, ty in towers:
        mb.box(tx, ty, 0.35, 3.8, 3.8, 0.70, CONCRETE)
        # 4 tapering lattice steel legs (height 21.5m + 5.5m white fiberglass lightning mast!)
        h_steel = 21.5
        r_b, r_t = 1.45, 0.45
        corners = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
        for sx, sy in corners:
            mb.rod((tx + sx * r_b, ty + sy * r_b, 0.65), (tx + sx * r_t, ty + sy * r_t, h_steel), 0.11, STEEL_GREY, 6)
        # Horizontal & X-brace truss tiers
        for tier in range(6):
            t0 = tier / 6.0
            t1 = (tier + 1) / 6.0
            z0 = 0.65 + t0 * (h_steel - 0.65)
            z1 = 0.65 + t1 * (h_steel - 0.65)
            w0 = r_b + (r_t - r_b) * t0
            w1 = r_b + (r_t - r_b) * t1
            for k in range(4):
                ax, ay = corners[k]
                bx, by = corners[(k + 1) % 4]
                mb.rod((tx + ax * w1, ty + ay * w1, z1), (tx + bx * w1, ty + by * w1, z1), 0.06, STEEL_GREY, 5)
                mb.rod((tx + ax * w0, ty + ay * w0, z0), (tx + bx * w1, ty + by * w1, z1), 0.05, STEEL_DARK, 5)
        # Tall White Fiberglass Top Mast + Red Aviation Beacon!
        mb.tapered_cyl(tx, ty, h_steel, h_steel + 6.5, 0.24, 0.06, CRYO_WHITE, segs=8)
        mb.oval(tx, ty, h_steel + 6.65, 0.22, 0.22, 0.22, BEACON_RED, n=8, m=4)

    # Overhead Catenary Wire Mesh lines linking tower tips
    for i in range(3):
        ta = towers[i]
        tb = towers[(i + 1) % 3]
        mb.rod((ta[0], ta[1], 24.5), (tb[0], tb[1], 24.5), 0.04, STEEL_LIGHT, 4)

    return mb.build_mesh("KSC_LightningTowers_3", coll)


def build_crawlerway_and_transporter(coll):
    mb = MeshBuilder()

    # Twin-lane Alabama River-Rock Crawlerway from VAB (-6.5, -20) angled into Pad 39B (0.0, 2.0)!
    # Spine points along road from VAB front apron up to Pad ramp
    p_vab = Vector((-6.5, -18.0, 0.12))
    p_turn = Vector((-6.5, -4.5, 0.12))
    p_pad_base = Vector((0.0, 1.5, 0.12))
    p_pad_top = Vector((0.0, 6.8, 2.55))

    def road_seg(a, b, lane_w=2.4, gap=3.2):
        d = Vector((b.x - a.x, b.y - a.y, 0.0))
        length = d.length + 1.8
        yaw = atan2_angle(d.y, d.x)
        side = Vector((-d.y, d.x, 0.0)).normalized()
        mid = (a + b) * 0.5
        pitch = -radians(0.0) if abs(b.z - a.z) < 0.01 else -radians(21.0)
        # Sub-grade road median + twin rock tracks
        for s in (-1, 1):
            c = mid + side * (gap * 0.5 * s)
            mb.box(c.x, c.y, c.z - 0.02, length, lane_w, 0.18, RIVER_ROCK, tilt_y=pitch, tilt_z=yaw)

    def atan2_angle(dy, dx):
        from math import atan2
        return atan2(dy, dx)

    road_seg(p_vab, p_turn)
    road_seg(p_turn, p_pad_base)
    road_seg(p_pad_base, p_pad_top)

    # NASA CRAWLER-TRANSPORTER parked along Crawlerway at (-6.5, -11.5) heading +Y!
    ct_x, ct_y, ct_z = -6.5, -11.5, 0.14
    # 4 massive corner caterpillar tread trucks (each double-track!)
    for tx in (-2.45, 2.45):
        for ty in (-2.15, 2.15):
            mb.box(ct_x + tx, ct_y + ty, ct_z + 0.45, 1.35, 2.15, 0.78, VAB_DARK)
            mb.box(ct_x + tx, ct_y + ty, ct_z + 0.45, 1.42, 1.85, 0.36, STEEL_GREY)
    # Giant flat steel transporter platform chassis + corner hydraulic cylinders
    mb.box(ct_x, ct_y, ct_z + 1.25, 6.2, 6.6, 0.85, STEEL_LIGHT)
    mb.box(ct_x, ct_y + 3.45, ct_z + 1.45, 1.85, 0.95, 0.95, CRYO_WHITE)  # Forward Driver Cab
    mb.box(ct_x, ct_y + 3.94, ct_z + 1.55, 1.55, 0.06, 0.45, GLASS_DARK)

    return mb.build_mesh("KSC_Crawlerway_And_Transporter", coll)


def build_vab(coll):
    """Iconic 525-ft-proportion NASA Vehicle Assembly Building w/ High Bay 1 open & NASA emblem/US Flag."""
    mb = MeshBuilder()
    vx, vy = -6.5, -28.5

    # Ground paved assembly apron around VAB
    mb.box(vx, vy + 2.0, 0.08, 28.0, 24.0, 0.20, CONCRETE_DARK)

    # Low Bay Transfer Aisle (Rear/Side annex)
    mb.box(vx, vy - 7.5, 4.8, 17.5, 6.5, 9.6, VAB_WHITE)

    # Main High Bay Block (525-ft tall proportions -> ~26m high x 20m wide x 14m deep!)
    # Split High Bay 1 center front opening so you see inside the VAB truss & yellow crane!!
    mb.box(vx - 5.2, vy, 13.0, 7.6, 12.5, 26.0, VAB_WHITE)   # Left High Bay Block
    mb.box(vx + 5.2, vy, 13.0, 7.6, 12.5, 26.0, VAB_WHITE)   # Right High Bay Block
    mb.box(vx, vy - 2.6, 13.0, 3.2, 7.2, 26.0, VAB_WHITE)    # Center High Bay Spine
    mb.box(vx, vy + 2.2, 24.2, 3.2, 8.2, 3.6, VAB_WHITE)     # Top Bay 1 Overhang Roof + Header

    # Vertical Dark Metallic High-Bay Roll-Up Door Columns & Recessed Bay 1 Interior
    for bx in (-1.65, 1.65):
        mb.box(vx + bx, vy + 6.1, 12.8, 0.45, 0.55, 25.2, VAB_DARK)
    # Recessed yellow overhead VAB Bridge Crane + Orange Work Platforms inside Open Bay 1!
    mb.box(vx, vy + 3.2, 21.8, 3.2, 1.15, 0.85, CRANE_YELLOW)
    for pz in (8.5, 14.5):
        mb.box(vx - 0.9, vy + 3.6, pz, 1.2, 2.2, 0.35, NASA_ORANGE)
        mb.box(vx + 0.9, vy + 3.6, pz, 1.2, 2.2, 0.35, NASA_ORANGE)

    # Iconic Vertical Blue/Red Stripes, US Flag Motif & Circular NASA Meatball on +Y Facade!
    mb.box(vx, vy + 6.26, 13.0, 18.0, 0.12, 0.45, VAB_DARK)  # Mid architectural band
    # Vertical dark louver bays (East & West flanks)
    for lx in (-7.2, -5.2, 5.2, 7.2):
        mb.box(vx + lx, vy + 6.28, 13.0, 0.55, 0.14, 24.0, CONCRETE_DARK)
    # American Flag motif (Upper-right bay!)
    fx, fy, fz = vx + 5.2, vy + 6.32, 18.5
    mb.box(fx, fy, fz, 4.6, 0.12, 6.2, CRYO_WHITE)
    for k in range(4):
        mb.box(fx - 1.65 + k * 1.1, fy + 0.04, fz, 0.42, 0.08, 6.0, NASA_RED)
    mb.box(fx - 1.1, fy + 0.08, fz + 1.55, 2.2, 0.08, 2.8, NASA_BLUE)
    # Giant NASA Blue Meatball Disc + Red Vector Chevron (Upper-left bay!)
    nx, ny, nz = vx - 5.2, vy + 6.32, 18.5
    mb.oval(nx, ny, nz, 2.1, 0.14, 2.1, NASA_BLUE, n=14, m=4)
    mb.box(nx, ny + 0.10, nz, 3.4, 0.10, 0.36, NASA_RED, tilt_y=radians(26))

    return mb.build_mesh("KSC_VehicleAssemblyBuilding", coll)


def build_lcc(coll):
    """4-story NASA Launch Control Center + Pad-view Firing Room Windows + Iconic Digital Countdown Clock."""
    mb = MeshBuilder()
    lx, ly = 13.5, -24.0

    # Launch Control Center (LCC) Building facing Pad 39B (+Y)
    mb.box(lx, ly, 3.6, 13.5, 8.2, 7.2, CONCRETE)
    # Cantilevered 3rd-Floor Firing Room Overhang Window Gallery angled toward Launch Pad!
    mb.box(lx, ly + 4.4, 4.95, 11.8, 1.4, 2.6, CONCRETE_DARK)
    mb.box(lx, ly + 5.05, 5.0, 10.8, 0.25, 2.1, GLASS_DARK, tilt_x=radians(-14))
    mb.box(lx, ly + 4.85, 5.0, 10.4, 0.12, 0.45, WINDOW_GLOW)  # Glowing Firing Room consoles visible inside!
    # Structural Exterior Louvers & Concrete Columns
    for cx in (-5.5, -2.75, 0.0, 2.75, 5.5):
        mb.box(lx + cx, ly + 4.25, 3.6, 0.55, 0.85, 7.2, VAB_WHITE)
    # Rooftop Telemetry Radome + S-Band Dish Array
    mb.oval(lx - 3.5, ly - 1.2, 8.2, 1.05, 1.05, 1.05, CRYO_WHITE, n=10, m=5)
    mb.rod((lx + 3.2, ly, 7.2), (lx + 3.2, ly, 8.8), 0.15, STEEL_GREY, 7)
    mb.oval(lx + 3.2, ly + 0.35, 9.0, 0.95, 0.25, 0.95, VAB_WHITE, n=10, m=4)

    # Press Viewing Grandstand & Iconic NASA COUNTDOWN CLOCK Pylon (between LCC & Pad!)
    clk_x, clk_y = 9.5, -14.5
    mb.box(clk_x, clk_y, 0.20, 4.8, 2.6, 0.40, COAST_TURF)
    mb.box(clk_x, clk_y, 1.45, 3.8, 0.45, 1.65, CONCRETE_DARK)
    mb.box(clk_x, clk_y + 0.25, 1.55, 3.3, 0.08, 0.65, VAB_DARK)
    mb.box(clk_x, clk_y + 0.28, 1.55, 2.8, 0.06, 0.42, CLOCK_GLOW)  # Iconic T-Minus Clock Digits!
    mb.rod((clk_x - 1.6, clk_y, 2.2), (clk_x - 1.6, clk_y, 3.8), 0.05, CRYO_WHITE, 6)  # Flagpole

    return mb.build_mesh("KSC_LaunchControlCenter", coll)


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
                mat = bpy.data.materials.new(f"KSC_Mat_{len(mats)}")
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
    coll = bpy.data.collections.new("KSCLaunchComplex")
    bpy.context.scene.collection.children.link(coll)

    objs = [
        build_pad_and_flame_trench(coll),
        build_lightning_towers(coll),
        build_crawlerway_and_transporter(coll),
        build_vab(coll),
        build_lcc(coll),
    ]
    apply_preview_materials(objs, emissive_hexes=(BEACON_RED, CLOCK_GLOW, WINDOW_GLOW))

    bpy.ops.export_scene.gltf(
        filepath=str(OUT_DIR / "NASA_LaunchComplex39_Venue.glb"),
        export_format='GLB',
        export_apply=True,
        export_attributes=True,
    )
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_DIR / "NASA_LaunchComplex39_Venue.blend"))
    print("Saved NASA_LaunchComplex39_Venue.blend and .glb cleanly.")


if __name__ == "__main__":
    main()
