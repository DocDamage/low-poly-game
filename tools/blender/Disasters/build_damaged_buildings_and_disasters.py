"""Build WorldBuilder Disasters & Damaged Buildings Pack:
  Damaged Buildings (4):
    - Bldg_CollapsedApartment (3-story brick/chalk corner ruin with caved floor, rebar & rubble)
    - Bldg_BurnedWarehouse (charred industrial bay with collapsed roof truss, flames & smoke)
    - Bldg_SunkenCrackedHouse (suburban 2-story tilted & cracked along fault/sinkhole)
    - Bldg_Storefront_TowerRuin (corner shop + snapped rooftop billboard/radio mast)
  Active Disasters & Hazards (7):
    - Disaster_TornadoFunnel (swirling multi-ring funnel cloud + kicking debris vortex)
    - Disaster_EarthquakeCrack (split road chasm, buckled asphalt, magma seam, tilted lamp)
    - Disaster_VolcanicLava (basalt fissure mound + glowing stepped lava flow + ash plumes)
    - Disaster_InfernoPlume (roaring low-poly blaze + thick rising smoke column)
    - Disaster_FloodSinkhole (collapsed flooded street crater, swirl cone & floating planks)
    - Disaster_HazmatSpill (ruptured hazard drums + glowing acid puddle + green vapor clouds)
    - Disaster_DownedPowerPole (snapped utility pole, transformer & crackling electric sparks)

Outputs Disasters_Buildings_Hazards.blend and Disasters_Buildings_Hazards.glb.
Run with:
  blender --background --factory-startup --python-exit-code 1 --python tools/blender/Disasters/build_damaged_buildings_and_disasters.py
"""
from pathlib import Path
from math import sin, cos, pi, tau, radians
import bpy
import bmesh
from mathutils import Vector

HERE = Path(__file__).resolve().parent

SKIN, HAIR, COAT, PANTS, TRIM, IRIS, KNIT, WHISKERS, BLUSH = range(1, 10)
INK = "221d28"
CHAR_DARK = "2b272c"
CHAR_MID = "453f46"
WB_BRICK = "935348"
WB_TEAL_WALL = "447873"
WB_SAND = "955841"
WB_SLATE_WALL = "536663"
WB_CREAM = "f7f1dc"
WB_TEAK = "b37a43"
WB_NAVY = "1a3958"
WB_GLASS = "538597"
WB_CANOPY_RED = "bd3f2d"
WB_ROOF_SLATE = "314551"
AGGREGATE = "827c72"
BROKEN_FACE = "aaa093"
OXIDE = "734737"
BRICK_RED = "bd3f2d"
BRICK_SCORCH = "5c302b"
CHALK_WALL = "f7f1dc"
CONCRETE = "aaa093"
CONCRETE_DARK = "5d626a"
ASPHALT = "393f49"
STEEL_GREY = "576875"
STEEL_RUST = "734737"
WOOD_WARM = "b37a43"
WOOD_CHAR = "3a2b25"
ROOF_BLUE = "1a3958"
ROOF_TEAL = "447873"
WINDOW_DARK = "202b38"
FUNNEL_DARK = "565e6b"
FUNNEL_LIGHT = "7d8594"
DUST_BROWN = "7d6854"
WATER_FLOOD = "357f8a"
WATER_FOAM = "b6e4eb"
SMOKE_DARK = "4a4d54"
SMOKE_LIGHT = "7d828c"

# Emissive accents
FIRE_CORE = "fff099"
FIRE_MID = "ff9e2c"
FIRE_OUT = "f25224"
LAVA_BRIGHT = "ff731c"
TOXIC_GLOW = "8ce832"
SPARK_CYAN = "5cf2ff"
SPARK_GOLD = "ffe45c"
WARNING_YEL = "e6b42c"

PREVIEW_PAL = {
    1: "f2b98f",
    2: "462e27",
    3: BRICK_RED,
    4: ASPHALT,
    5: WARNING_YEL,
    6: "5684b5",
    7: CHALK_WALL,
    8: CHAR_DARK,
    9: FIRE_MID,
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

    def lathe(self, spec, col, n=16):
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

    def oval(self, x, y, z, rx, ry, rz, col, tilt_y=0.0, tilt_x=0.0, tilt_z=0.0, n=10, m=5):
        rows = []
        cy, sy = cos(tilt_y), sin(tilt_y)
        cx, sx = cos(tilt_x), sin(tilt_x)
        cz, sz = cos(tilt_z), sin(tilt_z)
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
                fx = ax * cz - ay * sz
                fy = ay * cz + ax * sz
                row.append((x + fx, y + fy, z + az2))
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

    def rod(self, a, b, r, col, n=7):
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

    def add_flame_cluster(self, ox, oy, oz, scale=1.0):
        self.cone(ox, oy, oz, 0.24 * scale, 0.04 * scale, 0.95 * scale, FIRE_OUT, n=7)
        self.cone(ox + 0.08 * scale, oy + 0.05 * scale, oz, 0.16 * scale, 0.03 * scale, 0.72 * scale, FIRE_MID, tilt_y=0.14, n=7)
        self.cone(ox - 0.07 * scale, oy - 0.04 * scale, oz, 0.13 * scale, 0.02 * scale, 0.50 * scale, FIRE_CORE, tilt_y=-0.12, n=6)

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


def add_wb_quoins(mb, x_side, y_front, count=14):
    """Alternating cream/teak corner quoins matching heritage.py Front buildings."""
    for k in range(count):
        mb.box(x_side, y_front, 0.28 + k * 0.50, 0.37, 0.28, 0.47, WB_CREAM if k % 2 else WB_TEAK)


def add_wb_window(mb, x, y, z, broken=False, board=False, rot_z=0.0):
    """Signature heritage.py recessed cream frame + teak mullion + teal glass window."""
    mb.box(x, y, z, 1.92, 0.22, 2.38, WB_CREAM)
    mb.box(x, y + 0.04, z, 1.68, 0.20, 2.08, WINDOW_DARK if broken else WB_GLASS)
    if not broken:
        mb.box(x, y + 0.14, z, 0.09, 0.07, 2.08, WB_TEAK)
        mb.box(x, y + 0.14, z + 0.28, 1.68, 0.07, 0.09, WB_TEAK)
    mb.box(x, y + 0.11, z - 1.16, 2.08, 0.40, 0.13, WB_CREAM)
    if board:
        mb.box(x, y + 0.18, z + 0.22, 1.85, 0.06, 0.18, WOOD_WARM, tilt_y=radians(11))
        mb.box(x, y + 0.18, z - 0.28, 1.85, 0.06, 0.18, WOOD_WARM, tilt_y=radians(-14))


def add_wb_door(mb, x, y, z=1.42):
    mb.box(x, y, z, 1.56, 0.14, 2.78, WB_SAN if 'WB_SAN' in globals() else "81513c")
    for s in (-1, 1):
        mb.box(x + s * 0.36, y + 0.08, z + 0.38, 0.58, 0.04, 1.50, WB_GLASS)
        mb.rod((x + s * 0.11, y + 0.12, z - 0.42), (x + s * 0.11, y + 0.12, z + 0.04), 0.032, WARNING_YEL, 6)


# =========================================================================
# 1. DAMAGED WORLDBUILDER BUILDINGS (heritage.py / high_street.py scale & trim)
# =========================================================================
def build_buildings(coll):
    out = {}

    # A) COLLAPSED HERITAGE ROWHOUSE / APARTMENT (7.6m x 4.8m x 7.5m, WB_BRICK "935348")
    # Upper-right corner collapsed: shows heritage quoins, teal windows, navy frieze & broken spall/girder deck!
    mb = MeshBuilder()
    mb.box(0.0, 0.0, 0.08, 8.2, 5.4, 0.16, AGGREGATE)
    # Left & back full 2-story walls (7.4m tall)
    mb.box(-3.65, 0.0, 3.85, 0.36, 4.8, 7.4, WB_BRICK)
    mb.box(-0.85, -2.25, 3.85, 5.8, 0.36, 7.4, WB_BRICK)
    # Right side wall broken down to 1st floor (~3.6m tall)
    mb.box(3.65, -0.55, 1.95, 0.36, 3.6, 3.6, BRICK_SCORCH)
    mb.box(2.75, -2.25, 1.95, 2.0, 0.36, 3.6, BRICK_SCORCH)
    # Front wall intact on left & center, jagged broken upper right
    mb.box(-1.10, 2.25, 3.85, 5.3, 0.36, 7.4, WB_BRICK)
    mb.box(2.60, 2.25, 1.75, 2.2, 0.36, 3.2, BRICK_SCORCH, tilt_z=radians(-2))
    # Corner Quoins matching heritage.py!
    add_wb_quoins(mb, -3.72, 2.38, count=14)
    add_wb_quoins(mb, 3.72, 2.38, count=6)
    # Navy signboard band + partial striped brick/cream canopy (sagging on right!)
    mb.box(-1.10, 2.40, 3.92, 5.4, 0.32, 0.88, WB_NAVY)
    for k in range(10):
        kx = -3.45 + k * 0.50
        sag = radians(18) if k >= 7 else 0.0
        mb.box(kx, 2.95, 3.10 - (0.35 if k >= 7 else 0.0), 0.48, 1.05, 0.12,
               WB_CANOPY_RED if k % 2 else WB_CREAM, tilt_x=radians(20) + sag)
    # Intact & boarded heritage windows + shop entrance door
    add_wb_door(mb, 0.0, 2.38, 1.48)
    add_wb_window(mb, -2.45, 2.38, 1.62, broken=False)
    add_wb_window(mb, -2.45, 2.38, 5.82, broken=False)
    add_wb_window(mb, 0.0, 2.38, 5.82, broken=True, board=True)
    # Interior concrete floor slabs (collapse.gd Spall + Girder language!) + protruding Oxide rebar
    mb.box(-1.05, 0.0, 3.85, 5.1, 4.4, 0.24, AGGREGATE)
    mb.box(2.15, 0.25, 2.75, 2.4, 3.2, 0.22, BROKEN_FACE, tilt_y=radians(24), tilt_x=radians(-10))
    for rx_k in range(6):
        ry_p = -1.5 + rx_k * 0.60
        mb.rod((1.45, ry_p, 3.85), (2.25, ry_p + 0.08 * sin(rx_k), 3.68), 0.028, OXIDE, 5)
    # Partial flat slate roof coping on left
    mb.box(-1.15, 0.0, 7.65, 5.5, 5.15, 0.34, INK)
    # Rubble heap + rebar on sidewalk at collapsed corner
    for rx, ry, rz, sx, sy, sz, tilt in [
        (2.45, 1.15, 0.55, 1.45, 1.05, 0.68, 0.35), (3.05, 1.75, 0.42, 0.95, 0.85, 0.52, -0.45),
        (1.65, 1.85, 0.35, 1.15, 0.72, 0.42, 0.22), (3.25, 0.45, 0.38, 0.88, 0.92, 0.48, -0.25),
    ]:
        mb.box(rx, ry, rz, sx, sy, sz, BROKEN_FACE if int(rx * 10) % 2 else BRICK_SCORCH, tilt_x=tilt, tilt_y=tilt * 0.6)
    mb.add_flame_cluster(2.15, -0.15, 3.45, scale=1.15)
    out["Apartment"] = mb.build_mesh("Bldg_CollapsedApartment", coll)

    # B) BURNED HERITAGE BISTRO / WAREHOUSE (7.6m x 4.8m x 5.2m, WB_TEAL_WALL "447873")
    mb = MeshBuilder()
    mb.box(0.0, 0.0, 0.08, 8.2, 5.4, 0.16, ASPHALT)
    for sx_pos in (-3.65, 3.65):
        mb.box(sx_pos, 0.0, 2.55, 0.36, 4.8, 4.8, WB_TEAL_WALL if sx_pos < 0 else CHAR_MID)
    mb.box(0.0, -2.25, 2.55, 7.6, 0.36, 4.8, CHAR_MID)
    mb.box(-1.65, 2.25, 2.55, 4.1, 0.36, 4.8, WB_TEAL_WALL)
    mb.box(2.15, 2.25, 2.25, 2.8, 0.36, 4.2, CHAR_DARK)
    add_wb_quoins(mb, -3.72, 2.38, count=9)
    # Navy signboard band sagging slightly on burned right end + partial striped canopy
    mb.box(-1.05, 2.40, 3.90, 5.5, 0.32, 0.82, WB_NAVY, tilt_y=radians(4))
    for k in range(8):
        mb.box(-3.35 + k * 0.55, 2.95, 3.12, 0.52, 1.05, 0.12,
               WB_CANOPY_RED if k % 2 else WB_CREAM, tilt_x=radians(20))
    add_wb_door(mb, -0.35, 2.38, 1.48)
    add_wb_window(mb, -2.35, 2.38, 1.62, broken=False)
    add_wb_window(mb, 2.15, 2.38, 1.62, broken=True, board=True)
    # Intact left roof pitch + caved right roof with exposed charred timber rafters + inferno!
    mb.box(-1.85, 0.0, 5.25, 4.0, 5.1, 0.18, WB_ROOF_SLATE, tilt_y=radians(-16))
    for ty in (-1.8, -0.6, 0.6, 1.8):
        mb.rod((0.1, ty, 5.65), (3.55, ty, 4.45), 0.085, WOOD_CHAR, 6)
    mb.box(1.75, -0.45, 3.35, 2.65, 3.2, 0.18, CHAR_DARK, tilt_y=radians(36), tilt_x=radians(12))
    mb.add_flame_cluster(1.55, 0.25, 3.65, scale=1.75)
    mb.add_flame_cluster(2.35, -0.65, 3.35, scale=1.35)
    for sz_i, sr, sx_s, sy_s in [(5.5, 0.78, 1.65, 0.0), (6.4, 1.05, 1.95, -0.2), (7.4, 1.25, 2.15, -0.35)]:
        mb.oval(sx_s, sy_s, sz_i, sr, sr * 0.9, sr * 0.65, SMOKE_DARK, n=10, m=5)
    out["Warehouse"] = mb.build_mesh("Bldg_BurnedWarehouse", coll)

    # C) SUNKEN CRACKED SANDSTONE TOWNHOUSE (7.2m x 4.8m x 7.4m, WB_SAND "955841")
    mb = MeshBuilder()
    mb.box(0.0, 0.0, 0.06, 7.8, 5.4, 0.12, DUST_BROWN)
    mb.oval(1.65, 0.15, 0.10, 1.85, 1.65, 0.08, INK, n=14, m=4)  # Sinkhole pit
    # Upright Left Half (3.5m wide x 6.8m high + pitched slate roof)
    mb.box(-1.65, 0.0, 3.45, 3.4, 4.4, 6.6, WB_SAND)
    mb.box(-1.65, 0.0, 7.05, 3.7, 4.8, 1.15, WB_ROOF_SLATE, tilt_y=radians(-14))
    add_wb_quoins(mb, -3.28, 2.15, count=13)
    add_wb_door(mb, -1.65, 2.24, 1.48)
    add_wb_window(mb, -1.65, 2.24, 5.25, broken=False)
    # Cracked, sunken & tilted Right Half dipping into sinkhole (base shifted +0.35m so it never pokes under floor!)
    tilt_h = radians(11)
    mb.box(1.55, 0.08, 3.30, 3.2, 4.3, 6.1, WB_SAND, tilt_y=tilt_h, tilt_x=radians(-4))
    mb.box(1.95, 0.08, 6.72, 3.5, 4.7, 1.05, WB_ROOF_SLATE, tilt_y=tilt_h + radians(15))
    add_wb_window(mb, 1.55, 2.24, 1.85, broken=True, board=True)
    add_wb_window(mb, 1.65, 2.24, 4.75, broken=True, board=False)
    # Toppled brick chimney leaning on roof edge!
    mb.box(-2.25, -0.85, 7.75, 0.68, 0.68, 1.45, WB_CANOPY_RED, tilt_y=radians(22))
    out["House"] = mb.build_mesh("Bldg_SunkenCrackedHouse", coll)

    # D) CORNER SHOP + SNAPPED ROOFTOP RADIO TOWER (7.0m x 4.8m x 5.2m, WB_SLATE_WALL "536663")
    mb = MeshBuilder()
    mb.box(0.0, 0.0, 0.08, 7.6, 5.2, 0.16, CONCRETE)
    mb.box(0.0, 0.0, 2.55, 6.8, 4.4, 4.8, WB_SLATE_WALL)
    add_wb_quoins(mb, -3.32, 2.15, count=9)
    add_wb_quoins(mb, 3.32, 2.15, count=9)
    mb.box(0.0, 2.25, 3.92, 6.95, 0.30, 0.78, WB_NAVY)
    for k in range(12):
        mb.box(-2.95 + k * 0.54, 2.80, 3.12, 0.52, 1.02, 0.12,
               WB_TEAL_WALL if k % 2 else WB_CREAM, tilt_x=radians(22))
    add_wb_door(mb, 0.0, 2.24, 1.48)
    add_wb_window(mb, -2.05, 2.24, 1.65, broken=False)
    add_wb_window(mb, 2.05, 2.24, 1.65, broken=True, board=True)
    mb.box(0.0, 0.0, 5.05, 7.1, 4.75, 0.32, INK)  # Roof slab
    # Rooftop lattice radio tower upright base + snapped upper section draped over corner!
    for tx, ty in [(-0.65, -0.65), (0.65, -0.65), (-0.65, 0.65), (0.65, 0.65)]:
        mb.rod((tx, ty, 5.15), (tx * 0.65, ty * 0.65, 7.65), 0.065, STEEL_RUST, 6)
    mb.box(0.0, 0.0, 6.45, 1.15, 1.15, 0.14, STEEL_GREY)
    for tx_o, ty_o in [(-0.42, -0.42), (0.42, 0.42)]:
        mb.rod((tx_o, ty_o, 7.65), (tx_o + 2.45, ty_o + 1.05, 5.15), 0.060, STEEL_GREY, 6)
    mb.box(2.25, 0.95, 5.45, 1.85, 0.22, 0.92, WARNING_YEL, tilt_z=radians(-32), tilt_x=radians(24))
    mb.oval(0.0, 0.0, 7.65, 0.32, 0.32, 0.32, SPARK_GOLD, n=8, m=4)
    out["Storefront"] = mb.build_mesh("Bldg_Storefront_TowerRuin", coll)

    return out


# =========================================================================
# 2. ACTIVE DISASTERS & HAZARDS (7 distinct low-poly dramatic disasters)
# =========================================================================
def build_disasters(coll):
    out = {}

    # 1) TORNADO FUNNEL CLOUD + SWIRLING DEBRIS VORTEX
    mb = MeshBuilder()
    funnel_rings = [
        (0.15, 0.48, 0.48, 0.0, 0.0),
        (1.05, 0.62, 0.62, 0.18, -0.10),
        (2.15, 0.88, 0.88, 0.35, 0.12),
        (3.35, 1.25, 1.25, 0.10, 0.28),
        (4.65, 1.75, 1.75, -0.22, 0.10),
        (5.95, 2.55, 2.55, -0.12, -0.15),
        (6.75, 3.15, 3.15, 0.0, 0.0),
    ]
    mb.lathe(funnel_rings, FUNNEL_DARK, 14)
    # Tight inner dust/wind swirl collars + airborne spinning planks/slabs!
    for kz in range(6):
        ang = kz * 1.15
        rad = 0.75 + kz * 0.32
        z_p = 0.45 + kz * 0.72
        mb.oval(rad * cos(ang), rad * sin(ang), z_p, 0.38, 0.24, 0.18, FUNNEL_LIGHT if kz > 1 else DUST_BROWN, tilt_z=ang, n=8, m=4)
        mb.box(-rad * cos(ang), -rad * sin(ang), z_p + 0.18, 0.55, 0.16, 0.08, WOOD_WARM if kz % 2 else CONCRETE, tilt_x=ang, tilt_y=ang * 0.7)
    # Ground dust cloud skirt
    for j in range(8):
        a = j * tau / 8
        mb.oval(0.95 * cos(a), 0.95 * sin(a), 0.32, 0.58, 0.52, 0.32, DUST_BROWN, n=8, m=4)
    out["Tornado"] = mb.build_mesh("Disaster_TornadoFunnel", coll)

    # 2) EARTHQUAKE FAULT CRACK ROADWAY (heaved asphalt slabs, deep chasm + magma seam + tilted lamp)
    mb = MeshBuilder()
    # Left & Right buckled roadway halves split by jagged central fault
    mb.box(-1.35, 0.0, 0.24, 2.35, 3.6, 0.28, ASPHALT, tilt_y=radians(-14))
    mb.box(1.35, 0.0, 0.24, 2.35, 3.6, 0.28, ASPHALT, tilt_y=radians(14))
    mb.box(-1.85, 0.0, 0.42, 0.55, 3.6, 0.22, CONCRETE, tilt_y=radians(-12))
    mb.box(1.85, 0.0, 0.42, 0.55, 3.6, 0.22, CONCRETE, tilt_y=radians(12))
    # Chasm floor & glowing crack seam below!
    mb.box(0.0, 0.0, 0.05, 1.35, 3.5, 0.08, INK)
    mb.box(0.0, 0.0, 0.10, 0.32, 3.3, 0.05, LAVA_BRIGHT)
    # Buckled dashed yellow center lines + snapped tilting streetlamp on right curb
    for ly in (-1.2, 0.0, 1.2):
        mb.box(-0.62, ly, 0.46, 0.16, 0.65, 0.04, WARNING_YEL, tilt_y=radians(-14))
    mb.rod((1.85, 0.65, 0.48), (2.45, 0.85, 3.15), 0.065, STEEL_GREY, 7)
    mb.rod((2.45, 0.85, 3.15), (1.75, 0.85, 3.25), 0.055, STEEL_GREY, 6)
    mb.oval(1.68, 0.85, 3.18, 0.14, 0.10, 0.08, SPARK_GOLD, n=8, m=4)
    out["Earthquake"] = mb.build_mesh("Disaster_EarthquakeCrack", coll)

    # 3) VOLCANIC FISSURE & STEPPED LAVA FLOW
    mb = MeshBuilder()
    # Basalt cone crater mound
    mb.lathe([(0.0, 2.35, 2.25), (0.65, 1.85, 1.75), (1.25, 1.25, 1.20), (1.55, 0.95, 0.92)], CHAR_DARK, 12)
    mb.oval(0.0, 0.0, 1.48, 0.78, 0.75, 0.14, FIRE_OUT, n=12, m=4)
    # Flowing molten river spilling down front (+Y) slope onto flat base!
    mb.strand([(0.0, 0.55, 1.45, 0.24), (0.15, 1.25, 0.95, 0.30), (-0.10, 1.95, 0.35, 0.38), (0.12, 2.65, 0.10, 0.45)], LAVA_BRIGHT, 8)
    mb.strand([(0.0, 0.65, 1.48, 0.14), (0.15, 1.30, 0.98, 0.18), (-0.08, 1.98, 0.38, 0.22)], FIRE_CORE, 7)
    # Basalt rocks & erupting smoke puff
    for bx, by, bz, br in [(-1.35, 1.45, 0.28, 0.36), (1.45, 1.15, 0.25, 0.32), (0.85, 2.25, 0.22, 0.28)]:
        mb.oval(bx, by, bz, br * 1.2, br, br * 0.8, CHAR_MID, n=7, m=4)
    for sz, sr, sx, sy in [(2.25, 0.55, 0.0, 0.0), (2.95, 0.75, -0.15, -0.1), (3.75, 0.95, -0.35, -0.25)]:
        mb.oval(sx, sy, sz, sr, sr, sr * 0.7, SMOKE_DARK, n=9, m=5)
    out["Volcano"] = mb.build_mesh("Disaster_VolcanicLava", coll)

    # 4) ROARING INFERNO FIRE & SMOKE PLUME
    mb = MeshBuilder()
    mb.oval(0.0, 0.0, 0.12, 1.35, 1.25, 0.14, CHAR_DARK, n=12, m=4)
    mb.add_flame_cluster(0.0, 0.0, 0.18, scale=2.1)
    mb.add_flame_cluster(-0.65, 0.45, 0.15, scale=1.45)
    mb.add_flame_cluster(0.68, -0.35, 0.15, scale=1.55)
    mb.add_flame_cluster(0.25, 0.72, 0.15, scale=1.25)
    for sz, sr, sx, sy in [(2.25, 0.75, 0.0, 0.0), (3.05, 0.95, 0.18, -0.12), (3.95, 1.15, 0.32, -0.28)]:
        mb.oval(sx, sy, sz, sr, sr, sr * 0.72, SMOKE_DARK if sz < 3.5 else SMOKE_LIGHT, n=10, m=5)
    out["Inferno"] = mb.build_mesh("Disaster_InfernoPlume", coll)

    # 5) FLOOD SURGE / STREET SINKHOLE WHIRLPOOL
    mb = MeshBuilder()
    mb.oval(0.0, 0.0, 0.08, 2.30, 2.20, 0.12, WATER_FLOOD, n=16, m=4)
    # Recessed swirl funnel steps & frothy rim rather than opaque cap!
    mb.lathe([(0.16, 1.65, 1.58), (0.12, 1.25, 1.20), (0.04, 0.45, 0.45)], WATER_FOAM, 14)
    mb.oval(0.0, 0.0, 0.05, 0.45, 0.42, 0.05, INK, n=12, m=4)
    # Surging flood wave crest + floating planks + half-submerged traffic barricade
    for px, py, pz, tz in [(-1.05, 0.85, 0.16, 0.45), (0.95, -0.75, 0.16, -0.35), (1.15, 0.95, 0.18, 1.1)]:
        mb.box(px, py, pz, 0.85, 0.22, 0.07, WOOD_WARM, tilt_z=tz, tilt_x=radians(8))
    mb.box(-0.75, -0.85, 0.24, 0.95, 0.16, 0.32, WARNING_YEL, tilt_y=radians(-18), tilt_z=radians(28))
    out["Flood"] = mb.build_mesh("Disaster_FloodSinkhole", coll)

    # 6) TOXIC HAZMAT SPILL (ruptured yellow hazard drums + glowing acid puddle + green gas puffs)
    mb = MeshBuilder()
    # Flat glowing spill puddle + outer pool
    mb.oval(0.15, 0.25, 0.04, 1.55, 1.25, 0.04, TOXIC_GLOW, n=14, m=4)
    mb.oval(-0.45, -0.35, 0.05, 0.85, 0.72, 0.04, TOXIC_GLOW, n=12, m=4)
    # Upright rusted hazard drum + tipped leaking drum
    mb.lathe([(0.04, 0.34, 0.34, -0.65, -0.65), (0.96, 0.34, 0.34, -0.65, -0.65)], WARNING_YEL, 14)
    mb.lathe([(0.32, 0.35, 0.35, -0.65, -0.65), (0.38, 0.35, 0.35, -0.65, -0.65)], INK, 14)
    mb.lathe([(0.64, 0.35, 0.35, -0.65, -0.65), (0.70, 0.35, 0.35, -0.65, -0.65)], INK, 14)
    # Tipped drum lying in spill
    mb.strand([(-0.15, -0.15, 0.36, 0.34), (0.65, 0.25, 0.36, 0.34)], WARNING_YEL, 14)
    # Toxic green vapor puffs rising
    for vx, vy, vz, vr in [(0.55, 0.35, 0.75, 0.35), (0.25, 0.55, 1.18, 0.44), (-0.15, 0.25, 1.58, 0.38)]:
        mb.oval(vx, vy, vz, vr, vr, vr * 0.75, TOXIC_GLOW, n=9, m=4)
    out["Hazmat"] = mb.build_mesh("Disaster_HazmatSpill", coll)

    # 7) DOWNED POWER POLE & SPARKING TRANSFORMER
    mb = MeshBuilder()
    mb.box(0.0, 0.0, 0.05, 1.2, 1.2, 0.10, ASPHALT)
    # Splintered lower stump in ground + toppled upper shaft resting diagonally
    mb.rod((0.0, 0.0, 0.08), (0.0, 0.0, 1.35), 0.14, WOOD_WARM, 8)
    mb.rod((0.0, 0.0, 1.30), (2.45, 0.65, 0.22), 0.13, WOOD_WARM, 8)
    # Crossarm + Ceramic insulators + fallen transformer can
    mb.box(2.15, 0.55, 0.45, 0.12, 1.55, 0.12, WOOD_DARK if 'WOOD_DARK' in globals() else WOOD_CHAR, tilt_y=radians(-15))
    mb.lathe([(0.12, 0.22, 0.22, 0.85, 1.65), (0.68, 0.22, 0.22, 0.85, 1.65)], STEEL_GREY, 12)
    # Looping downed cables on pavement + glowing electric spark flashes!
    mb.strand([(2.15, 1.25, 0.42, 0.020), (1.35, 1.45, 0.08, 0.020), (0.45, 1.05, 0.08, 0.020)], INK, 6)
    mb.strand([(2.15, -0.15, 0.42, 0.020), (1.45, -0.55, 0.08, 0.020), (0.75, -0.25, 0.08, 0.020)], INK, 6)
    for sx, sy, sz, sc in [(0.45, 1.05, 0.16, SPARK_CYAN), (0.75, -0.25, 0.16, SPARK_GOLD), (1.65, 0.85, 0.72, SPARK_CYAN)]:
        mb.oval(sx, sy, sz, 0.18, 0.18, 0.18, sc, n=7, m=4)
    out["PowerPole"] = mb.build_mesh("Disaster_DownedPowerPole", coll)

    return out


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

    b_coll = bpy.data.collections.new("DamagedBuildings")
    d_coll = bpy.data.collections.new("Disasters")
    for c in (b_coll, d_coll):
        scene.collection.children.link(c)

    bldgs = build_buildings(b_coll)
    bldg_pos = {
        "Apartment": (-15.0, 7.5, 0.0),
        "Warehouse": (-5.0, 7.5, 0.0),
        "House": (5.0, 7.5, 0.0),
        "Storefront": (15.0, 7.5, 0.0),
    }
    for k, ob in bldgs.items():
        ob.location = bldg_pos[k]

    hazards = build_disasters(d_coll)
    haz_pos = {
        "Tornado": (-12.0, -4.5, 0.0),
        "Earthquake": (-7.2, -4.5, 0.0),
        "Volcano": (-2.4, -4.5, 0.0),
        "Inferno": (2.4, -4.5, 0.0),
        "Flood": (7.0, -4.5, 0.0),
        "Hazmat": (11.5, -4.5, 0.0),
        "PowerPole": (0.0, -9.8, 0.0),
    }
    for k, ob in hazards.items():
        ob.location = haz_pos[k]

    bpy.ops.export_scene.gltf(
        filepath=str(HERE / "Disasters_Buildings_Hazards.glb"),
        export_format="GLB",
        export_yup=True,
        export_vertex_color="ACTIVE",
        export_apply=False,
    )

    all_objs = list(bldgs.values()) + list(hazards.values())
    apply_preview_materials(
        all_objs, PREVIEW_PAL, "Disaster",
        emissive_hexes=(FIRE_CORE, FIRE_MID, FIRE_OUT, LAVA_BRIGHT, TOXIC_GLOW, SPARK_CYAN, SPARK_GOLD),
    )

    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            space = area.spaces.active
            space.shading.color_type = "MATERIAL"
            space.overlay.show_overlays = False

    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "Disasters_Buildings_Hazards.blend"), compress=True)
    print("Saved Disasters_Buildings_Hazards.blend and .glb")


if __name__ == "__main__":
    main()
