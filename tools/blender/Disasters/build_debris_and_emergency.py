"""Build WorldBuilder Debris & Emergency Equipment Pack:
  Debris & Rubble (8):
    - Debris_ConcreteRubble, Debris_CharredTimbers, Debris_ShatteredCarWreck,
      Debris_FallenTree, Debris_RoadCrater, Debris_TwistedTruss,
      Debris_HydrantGeyser, Debris_SandbagWall
  Emergency Vehicles & Gear (11):
    - Emerg_FireTruck, Emerg_Ambulance, Emerg_RescueHeli,
      Emerg_CommandTent, Emerg_FloodlightTower, Emerg_HoseCart_Nozzle,
      Emerg_Stretcher, Emerg_JawsOfLife, Emerg_Barricades,
      Emerg_WaterPump, Emerg_DeconShower

Outputs Disasters_Debris_Emergency.blend and Disasters_Debris_Emergency.glb.
Run with:
  blender --background --factory-startup --python-exit-code 1 --python tools/blender/Disasters/build_debris_and_emergency.py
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
ASPHALT = "343840"
CONCRETE = "8e9298"
CONCRETE_DARK = "5d626a"
BRICK_RED = "9e4234"
STEEL_GREY = "86909e"
STEEL_RUST = "7b4b38"
CHROME = "dce2ec"
WOOD_WARM = "99673e"
WOOD_CHAR = "3a2b25"
LEAF_GREEN = "426634"
SANDBAG = "c8b288"
FIRE_RED = "cc2929"
RESCUE_ORG = "ee6820"
SAFETY_YEL = "f0be28"
MED_WHITE = "f3f1ec"
NAVY = "1f3654"
GLASS_DARK = "243547"
WATER_FOAM = "d6f6ff"
WATER_JET = "5ec6dc"

# Emissive accents
EMBER_GLOW = "ff6e1c"
SIREN_RED = "ff2b2b"
SIREN_BLUE = "2e96ff"
FLOOD_GLOW = "fff5c4"

PREVIEW_PAL = {
    1: "f2b98f",
    2: "462e27",
    3: FIRE_RED,
    4: ASPHALT,
    5: SAFETY_YEL,
    6: SIREN_BLUE,
    7: MED_WHITE,
    8: CHAR_DARK,
    9: RESCUE_ORG,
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

    def lathe(self, spec, col, n=14):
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

    def wheel(self, cx, cy, cz, rad=0.34, width=0.22):
        # Axle along X
        self.strand([(cx - width * 0.5, cy, cz, rad), (cx + width * 0.5, cy, cz, rad)], INK, 12)
        self.strand([(cx - width * 0.56, cy, cz, rad * 0.55), (cx + width * 0.56, cy, cz, rad * 0.55)], CHROME, 10)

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
# 1. DEBRIS & RUBBLE PROPS (8 distinct props)
# =========================================================================
def build_debris(coll):
    out = {}

    # 1) Concrete Rubble Pile + Rebar + Bricks
    mb = MeshBuilder()
    for cx, cy, cz, sx, sy, sz, tx, ty, col in [
        (0.0, 0.0, 0.22, 1.55, 1.35, 0.42, 0.12, -0.15, CONCRETE),
        (-0.35, 0.35, 0.45, 0.95, 0.72, 0.32, 0.28, 0.20, CONCRETE_DARK),
        (0.45, -0.25, 0.38, 0.85, 0.65, 0.28, -0.22, 0.18, CONCRETE),
        (0.15, 0.55, 0.20, 0.45, 0.35, 0.22, 0.15, -0.35, BRICK_RED),
        (-0.65, -0.35, 0.18, 0.42, 0.32, 0.18, -0.30, 0.10, BRICK_RED),
    ]:
        mb.box(cx, cy, cz, sx, sy, sz, col, tilt_x=tx, tilt_y=ty)
    for rx in (-0.25, 0.10, 0.40):
        mb.rod((rx, -0.15, 0.42), (rx + 0.35, 0.45, 0.85), 0.018, STEEL_RUST, 5)
    out["ConcreteRubble"] = mb.build_mesh("Debris_ConcreteRubble", coll)

    # 2) Charred Timbers & Ash Embers
    mb = MeshBuilder()
    mb.oval(0.0, 0.0, 0.14, 1.25, 1.05, 0.18, CHAR_DARK, n=12, m=4)
    mb.box(-0.15, 0.05, 0.28, 1.85, 0.16, 0.16, WOOD_CHAR, tilt_z=radians(24), tilt_y=radians(10))
    mb.box(0.20, -0.10, 0.36, 1.65, 0.15, 0.15, WOOD_CHAR, tilt_z=radians(-32), tilt_x=radians(14))
    mb.box(-0.05, 0.25, 0.24, 1.35, 0.24, 0.08, WOOD_WARM, tilt_z=radians(65), tilt_y=radians(-12))
    for ex, ey, ez in [(-0.22, 0.15, 0.26), (0.35, -0.12, 0.28), (0.05, -0.32, 0.22)]:
        mb.oval(ex, ey, ez, 0.14, 0.12, 0.07, EMBER_GLOW, n=8, m=4)
    out["CharredTimbers"] = mb.build_mesh("Debris_CharredTimbers", coll)

    # 3) Shattered / Crumpled Car Wreck (rusted body + dented roof + hubcap fallen wheel)
    mb = MeshBuilder()
    mb.box(0.0, 0.0, 0.42, 1.55, 3.25, 0.58, STEEL_RUST, tilt_z=radians(8), tilt_y=radians(-5))
    mb.box(0.0, -0.15, 0.88, 1.38, 1.45, 0.48, GLASS_DARK, tilt_z=radians(8), tilt_y=radians(-5))
    mb.box(0.0, -0.15, 1.14, 1.38, 1.38, 0.10, STEEL_RUST, tilt_z=radians(8), tilt_y=radians(-5))
    mb.box(0.0, 1.05, 0.78, 1.36, 0.92, 0.08, CHAR_DARK, tilt_x=radians(28), tilt_z=radians(8))  # Buckled hood
    mb.wheel(-0.76, -0.95, 0.28, 0.28, 0.16)
    mb.wheel(0.76, -0.95, 0.28, 0.28, 0.16)
    mb.wheel(0.76, 0.95, 0.28, 0.28, 0.16)
    mb.oval(-1.15, 1.15, 0.10, 0.28, 0.28, 0.09, INK, n=12, m=4)
    mb.oval(-1.15, 1.15, 0.16, 0.15, 0.15, 0.04, CHROME, n=10, m=4)
    out["CarWreck"] = mb.build_mesh("Debris_ShatteredCarWreck", coll)

    # 4) Fallen Uprooted Tree + Smashed Fence
    mb = MeshBuilder()
    mb.oval(-1.15, 0.0, 0.48, 0.52, 0.65, 0.55, WOOD_WARM, n=10, m=5)  # Rootball
    mb.rod((-1.05, 0.0, 0.42), (1.35, 0.15, 0.28), 0.20, WOOD_WARM, 9)
    for cx_f, cy_f, r_f in [(0.45, 0.35, 0.55), (0.95, -0.22, 0.62), (1.35, 0.25, 0.48)]:
        mb.oval(cx_f, cy_f, 0.58, r_f, r_f * 0.9, r_f * 0.78, LEAF_GREEN, n=9, m=5)
    # Broken white fence rail crushed underneath
    mb.box(0.25, -0.45, 0.18, 0.12, 1.35, 0.10, MED_WHITE, tilt_z=radians(22))
    mb.box(0.35, 0.55, 0.32, 0.10, 0.10, 0.65, MED_WHITE, tilt_x=radians(38))
    out["FallenTree"] = mb.build_mesh("Debris_FallenTree", coll)

    # 5) Road Impact Crater & Chunks
    mb = MeshBuilder()
    mb.oval(0.0, 0.0, 0.04, 1.35, 1.25, 0.05, CHAR_DARK, n=14, m=4)
    for k in range(8):
        a = k * tau / 8
        mb.box(1.18 * cos(a), 1.08 * sin(a), 0.18, 0.52, 0.36, 0.20, ASPHALT, tilt_z=a, tilt_x=radians(24))
    out["RoadCrater"] = mb.build_mesh("Debris_RoadCrater", coll)

    # 6) Twisted Steel Truss & Corrugated Sheets
    mb = MeshBuilder()
    mb.rod((-1.2, -0.4, 0.15), (1.2, 0.4, 0.55), 0.075, STEEL_GREY, 6)
    mb.rod((-1.0, 0.5, 0.20), (1.0, -0.3, 0.15), 0.075, STEEL_RUST, 6)
    mb.box(0.0, 0.0, 0.32, 1.45, 0.95, 0.05, CONCRETE, tilt_x=radians(22), tilt_y=radians(-15))
    out["TwistedTruss"] = mb.build_mesh("Debris_TwistedTruss", coll)

    # 7) Sheared Fire Hydrant + Water Geyser Jet
    mb = MeshBuilder()
    mb.lathe([(0.0, 0.18, 0.18), (0.36, 0.14, 0.14), (0.44, 0.18, 0.18)], FIRE_RED, 12)
    mb.box(0.20, 0.0, 0.36, 0.14, 0.12, 0.12, CHROME, tilt_y=radians(32))
    # Tall multi-tiered geyser spray column!
    mb.lathe([(0.44, 0.10, 0.10), (1.25, 0.22, 0.22), (2.15, 0.42, 0.42), (2.45, 0.18, 0.18)], WATER_JET, 12)
    for dx, dy, dz, r in [(-0.35, 0.15, 2.35, 0.28), (0.38, -0.20, 2.45, 0.26), (0.0, 0.0, 2.68, 0.34)]:
        mb.oval(dx, dy, dz, r, r, r * 0.78, WATER_FOAM, n=8, m=4)
    mb.oval(0.0, 0.0, 0.04, 1.05, 0.98, 0.04, WATER_JET, n=12, m=4)
    out["HydrantGeyser"] = mb.build_mesh("Debris_HydrantGeyser", coll)

    # 8) Stacked Flood-Control Sandbag Wall
    mb = MeshBuilder()
    for row_z, cnt in [(0.12, 5), (0.32, 4), (0.52, 3)]:
        start_x = -(cnt - 1) * 0.30
        for idx in range(cnt):
            sx = start_x + idx * 0.60
            sy = 0.22 * sin(sx * 0.7)
            mb.oval(sx, sy, row_z, 0.32, 0.22, 0.12, SANDBAG, tilt_z=radians(-15 * cos(sx)), n=8, m=4)
    out["SandbagWall"] = mb.build_mesh("Debris_SandbagWall", coll)

    return out


# =========================================================================
# 2. EMERGENCY VEHICLES & RESPONSE EQUIPMENT (11 distinct pieces)
# =========================================================================
def build_emergency(coll):
    out = {}

    # 1) FIRE TRUCK (Ladder Pumper Engine ~5.6m long)
    mb = MeshBuilder()
    # Main body & Cab (oriented along +Y forward)
    mb.box(0.0, 1.65, 1.15, 1.95, 1.65, 1.45, FIRE_RED)     # Front Cab
    mb.box(0.0, 2.48, 0.48, 2.05, 0.25, 0.28, CHROME)       # Front Bumper
    mb.box(0.0, 2.48, 1.32, 1.72, 0.06, 0.62, GLASS_DARK)   # Windshield
    for s in (-1, 1):
        mb.box(s * 0.99, 1.68, 1.34, 0.04, 0.82, 0.56, GLASS_DARK)
    mb.box(0.0, -0.75, 1.20, 2.02, 3.35, 1.55, FIRE_RED)    # Equipment body
    mb.box(0.0, 0.94, 1.45, 2.06, 3.40, 0.14, MED_WHITE)    # White stripe trim? Center back
    mb.box(0.0, -0.75, 1.98, 2.06, 3.35, 0.12, MED_WHITE)   # Roof white trim
    # Side roll-up compartment shutters
    for s in (-1, 1):
        for ry in (-1.75, -0.75, 0.25):
            mb.box(s * 1.03, ry, 1.15, 0.04, 0.82, 1.05, STEEL_GREY)
    # Extending Aerial Turntable Ladder!
    mb.oval(0.0, -1.65, 2.15, 0.55, 0.55, 0.18, STEEL_GREY, n=12, m=4)
    lad_ang = radians(26)
    for lx in (-0.32, 0.32):
        mb.rod((lx, -1.65, 2.30), (lx, 1.55, 3.95), 0.045, CHROME, 6)
    for k in range(10):
        t = k / 9.0
        ly = -1.55 + t * 3.05
        lz = 2.35 + t * 1.58
        mb.rod((-0.32, ly, lz), (0.32, ly, lz), 0.025, CHROME, 5)
    # Red & White Cab Lightbar
    mb.box(-0.48, 1.85, 1.96, 0.52, 0.24, 0.16, SIREN_RED)
    mb.box(0.0, 1.85, 1.96, 0.42, 0.24, 0.16, FLOOD_GLOW)
    mb.box(0.48, 1.85, 1.96, 0.52, 0.24, 0.16, SIREN_RED)
    # 6 Wheels
    for wy in (-1.85, -1.05, 1.65):
        mb.wheel(-0.98, wy, 0.36, 0.38, 0.24)
        mb.wheel(0.98, wy, 0.36, 0.38, 0.24)
    out["FireTruck"] = mb.build_mesh("Emerg_FireTruck", coll)

    # 2) AMBULANCE (White/Orange-Red rescue van with medical crosses & lightbar)
    mb = MeshBuilder()
    mb.box(0.0, 1.35, 0.98, 1.78, 1.35, 1.18, MED_WHITE)
    mb.box(0.0, 2.04, 0.44, 1.82, 0.18, 0.24, STEEL_GREY)
    mb.box(0.0, 1.96, 1.18, 1.58, 0.18, 0.52, GLASS_DARK, tilt_x=radians(-14))
    mb.box(0.0, -0.65, 1.15, 1.88, 2.85, 1.55, MED_WHITE)
    # Bright rescue stripe + Medical Crosses on both sides & top
    mb.box(0.0, -0.65, 0.72, 1.92, 2.88, 0.22, RESCUE_ORG)
    for s in (-1, 1):
        mb.box(s * 0.96, -0.65, 1.28, 0.04, 0.65, 0.22, FIRE_RED)
        mb.box(s * 0.96, -0.65, 1.28, 0.04, 0.22, 0.65, FIRE_RED)
    # Rear double door seam
    mb.box(0.0, -2.09, 1.15, 0.04, 0.04, 1.35, INK)
    # Red/Blue Lightbar on cab roof & box front
    mb.box(-0.42, 0.68, 2.02, 0.48, 0.22, 0.15, SIREN_RED)
    mb.box(0.42, 0.68, 2.02, 0.48, 0.22, 0.15, SIREN_BLUE)
    for wy in (-1.35, 1.35):
        mb.wheel(-0.90, wy, 0.32, 0.34, 0.22)
        mb.wheel(0.90, wy, 0.32, 0.34, 0.22)
    out["Ambulance"] = mb.build_mesh("Emerg_Ambulance", coll)

    # 3) RESCUE HELICOPTER (Medevac Orange & White twin-skid chopper with 4-blade rotor + winch)
    mb = MeshBuilder()
    # Fuselage oval body (+Y nose)
    mb.oval(0.0, 0.25, 1.15, 0.85, 1.85, 0.78, RESCUE_ORG, n=14, m=7)
    mb.oval(0.0, 0.15, 0.82, 0.87, 1.65, 0.24, MED_WHITE, n=14, m=5)
    mb.oval(0.0, 1.35, 1.22, 0.72, 0.78, 0.55, GLASS_DARK, n=12, m=5)  # Canopy nose
    # Skids
    for sx in (-0.75, 0.75):
        mb.rod((sx, -0.85, 0.08), (sx, 1.45, 0.08), 0.05, STEEL_GREY, 7)
        for sy_s in (-0.55, 0.65):
            mb.rod((sx * 0.72, sy_s, 0.58), (sx, sy_s, 0.08), 0.04, STEEL_GREY, 6)
    # Tail boom + stabilizer + tail rotor
    mb.rod((0.0, -1.25, 1.32), (0.0, -3.35, 1.52), 0.16, RESCUE_ORG, 8)
    mb.box(0.0, -3.35, 1.82, 0.12, 0.55, 0.85, MED_WHITE, tilt_x=radians(-22))
    mb.box(0.14, -3.45, 1.85, 0.04, 0.85, 0.10, INK, tilt_x=radians(35))
    mb.box(0.14, -3.45, 1.85, 0.04, 0.10, 0.85, INK, tilt_x=radians(35))
    # Main rotor mast + 4 spinning rotor blades (clean 4.2m diameter)
    mb.rod((0.0, 0.10, 1.85), (0.0, 0.10, 2.25), 0.11, STEEL_GREY, 8)
    for k in range(4):
        ang = k * pi * 0.5 + 0.35
        mb.box(1.05 * cos(ang), 0.10 + 1.05 * sin(ang), 2.26, 2.05, 0.16, 0.04, CHAR_DARK, tilt_z=ang)
    # Side hoist rescue winch arm + beacon
    mb.rod((0.80, 0.45, 1.52), (1.32, 0.45, 1.52), 0.045, CHROME, 6)
    mb.rod((1.32, 0.45, 1.52), (1.32, 0.45, 0.65), 0.015, STEEL_GREY, 5)
    mb.oval(0.0, 0.10, 2.34, 0.09, 0.09, 0.09, SIREN_RED, n=8, m=4)
    out["Helicopter"] = mb.build_mesh("Emerg_RescueHeli", coll)

    # 4) EMERGENCY TRIAGE & COMMAND TENT (Open-front yellow & navy canopy + cot & comms)
    mb = MeshBuilder()
    for sx in (-1.65, 1.65):
        for sy in (-1.45, 1.45):
            mb.rod((sx, sy, 0.0), (sx, sy, 2.05), 0.055, CHROME, 6)
    # Pitched canopy roof
    mb.box(0.0, 0.0, 2.15, 3.6, 3.2, 0.16, SAFETY_YEL)
    mb.cone(0.0, 0.0, 2.23, 2.35, 0.15, 0.65, SAFETY_YEL, n=4)
    mb.box(0.0, 1.58, 1.98, 3.55, 0.08, 0.32, NAVY)
    mb.box(0.0, 1.64, 1.98, 0.42, 0.04, 0.14, FIRE_RED)
    mb.box(0.0, 1.64, 1.98, 0.14, 0.04, 0.28, FIRE_RED)
    # Folding triage table + Cot stretcher + Radio mast inside!
    mb.box(-0.95, 0.0, 0.42, 0.85, 1.85, 0.10, RESCUE_ORG)
    for cx in (-1.25, -0.65):
        mb.rod((cx, -0.75, 0.0), (cx, -0.75, 0.38), 0.03, CHROME, 5)
        mb.rod((cx, 0.75, 0.0), (cx, 0.75, 0.38), 0.03, CHROME, 5)
    mb.box(0.95, -0.45, 0.32, 0.95, 0.65, 0.58, NAVY)  # Radio desk crate
    mb.rod((1.65, -1.45, 2.15), (1.65, -1.45, 3.45), 0.025, CHROME, 6)
    out["CommandTent"] = mb.build_mesh("Emerg_CommandTent", coll)

    # 5) PORTABLE FLOODLIGHT TOWER (Wheeled generator trailer + tall mast + twin lights)
    mb = MeshBuilder()
    mb.box(0.0, 0.0, 0.48, 0.85, 1.15, 0.52, SAFETY_YEL)
    mb.wheel(-0.48, 0.0, 0.22, 0.22, 0.12)
    mb.wheel(0.48, 0.0, 0.22, 0.22, 0.12)
    mb.rod((0.0, 0.60, 0.32), (0.0, 0.95, 0.25), 0.04, STEEL_GREY, 5)
    mb.rod((0.0, 0.0, 0.74), (0.0, 0.0, 2.95), 0.045, CHROME, 7)
    mb.box(0.0, 0.0, 2.95, 0.95, 0.10, 0.10, CHROME)
    for lx in (-0.36, 0.36):
        mb.box(lx, 0.08, 3.05, 0.32, 0.18, 0.24, INK, tilt_x=radians(18))
        mb.box(lx, 0.18, 3.02, 0.26, 0.04, 0.18, FLOOD_GLOW, tilt_x=radians(18))
    out["Floodlight"] = mb.build_mesh("Emerg_FloodlightTower", coll)

    # 6) FIRE HOSE REEL CART & SNAKING HOSE WITH NOZZLE
    mb = MeshBuilder()
    mb.wheel(-0.34, 0.0, 0.22, 0.22, 0.10)
    mb.wheel(0.34, 0.0, 0.22, 0.22, 0.10)
    mb.rod((-0.26, 0.0, 0.22), (-0.26, -0.42, 0.88), 0.03, FIRE_RED, 6)
    mb.rod((0.26, 0.0, 0.22), (0.26, -0.42, 0.88), 0.03, FIRE_RED, 6)
    mb.rod((-0.26, -0.42, 0.88), (0.26, -0.42, 0.88), 0.03, INK, 6)
    mb.strand([(-0.22, 0.0, 0.36, 0.22), (0.22, 0.0, 0.36, 0.22)], SAFETY_YEL, 12)
    mb.strand([(0.0, 0.22, 0.20, 0.045), (0.18, 0.65, 0.06, 0.045), (-0.25, 1.15, 0.06, 0.045), (0.05, 1.55, 0.08, 0.045)], SAFETY_YEL, 8)
    mb.rod((0.05, 1.55, 0.08), (0.15, 1.82, 0.14), 0.048, CHROME, 7)
    out["HoseCart"] = mb.build_mesh("Emerg_HoseCart_Nozzle", coll)

    # 7) WHEELED EMT STRETCHER / GURNEY
    mb = MeshBuilder()
    for sx in (-0.30, 0.30):
        for sy in (-0.65, 0.65):
            mb.rod((sx, sy, 0.08), (sx, sy, 0.68), 0.028, CHROME, 6)
            mb.oval(sx, sy, 0.07, 0.05, 0.07, 0.07, INK, n=8, m=4)
    mb.box(0.0, 0.0, 0.72, 0.72, 1.85, 0.08, RESCUE_ORG)
    mb.box(0.0, 0.0, 0.80, 0.66, 1.75, 0.12, SIREN_BLUE)
    mb.box(0.0, 0.65, 0.88, 0.54, 0.38, 0.10, MED_WHITE)  # Pillow
    mb.rod((0.32, 0.82, 0.72), (0.32, 0.82, 1.52), 0.018, CHROME, 5)  # IV pole
    out["Stretcher"] = mb.build_mesh("Emerg_Stretcher", coll)

    # 8) JAWS OF LIFE HYDRAULIC SPREADER & TRAUMA KIT
    mb = MeshBuilder()
    mb.box(-0.32, 0.0, 0.22, 0.48, 0.42, 0.36, FIRE_RED)
    mb.strand([(-0.10, 0.0, 0.22, 0.02), (0.25, 0.12, 0.10, 0.02), (0.55, 0.05, 0.16, 0.02)], INK, 6)
    mb.box(0.65, 0.05, 0.16, 0.32, 0.22, 0.18, FIRE_RED)
    mb.box(0.88, 0.12, 0.16, 0.28, 0.06, 0.06, CHROME, tilt_z=radians(20))
    mb.box(0.88, -0.02, 0.16, 0.28, 0.06, 0.06, CHROME, tilt_z=radians(-20))
    # Trauma Medkit beside it
    mb.box(-0.35, 0.55, 0.18, 0.42, 0.28, 0.24, RESCUE_ORG)
    mb.box(-0.35, 0.55, 0.31, 0.18, 0.06, 0.03, MED_WHITE)
    mb.box(-0.35, 0.55, 0.31, 0.06, 0.18, 0.03, MED_WHITE)
    out["JawsOfLife"] = mb.build_mesh("Emerg_JawsOfLife", coll)

    # 9) ROAD BARRICADES & TRAFFIC CONES
    mb = MeshBuilder()
    for bx in (-0.85, 0.85):
        for lx in (-0.42, 0.42):
            mb.rod((bx + lx, -0.26, 0.0), (bx + lx, 0.0, 0.88), 0.032, MED_WHITE, 6)
            mb.rod((bx + lx, 0.26, 0.0), (bx + lx, 0.0, 0.88), 0.032, MED_WHITE, 6)
        mb.box(bx, 0.0, 0.78, 1.15, 0.08, 0.22, RESCUE_ORG)
        mb.box(bx, 0.0, 0.78, 0.35, 0.09, 0.22, MED_WHITE)
    mb.box(0.0, 0.0, 0.78, 1.45, 0.03, 0.08, SAFETY_YEL)  # Connecting caution tape
    for cx in (-1.55, 0.0, 1.55):
        mb.box(cx, 0.45, 0.03, 0.34, 0.34, 0.06, RESCUE_ORG)
        mb.cone(cx, 0.45, 0.05, 0.14, 0.04, 0.46, RESCUE_ORG, n=8)
        mb.cone(cx, 0.45, 0.22, 0.105, 0.075, 0.12, MED_WHITE, n=8)
    out["Barricades"] = mb.build_mesh("Emerg_Barricades", coll)

    # 10) PORTABLE DEWATERING PUMP / GENERATOR
    mb = MeshBuilder()
    mb.box(0.0, 0.0, 0.32, 0.78, 0.56, 0.48, RESCUE_ORG)
    mb.box(0.0, 0.0, 0.05, 0.86, 0.64, 0.08, INK)
    mb.rod((-0.42, -0.30, 0.05), (-0.42, -0.30, 0.62), 0.025, INK, 6)
    mb.rod((0.42, -0.30, 0.05), (0.42, -0.30, 0.62), 0.025, INK, 6)
    mb.rod((-0.42, 0.30, 0.05), (-0.42, 0.30, 0.62), 0.025, INK, 6)
    mb.rod((0.42, 0.30, 0.05), (0.42, 0.30, 0.62), 0.025, INK, 6)
    mb.strand([(0.38, 0.0, 0.28, 0.065), (0.85, 0.25, 0.12, 0.065), (1.35, -0.15, 0.08, 0.065)], INK, 8)
    out["WaterPump"] = mb.build_mesh("Emerg_WaterPump", coll)

    # 11) HAZMAT DECONTAMINATION SHOWER ARCH
    mb = MeshBuilder()
    mb.box(0.0, 0.0, 0.06, 1.85, 1.45, 0.12, SAFETY_YEL)  # Containment tray
    mb.box(0.0, 0.0, 0.10, 1.65, 1.25, 0.06, STEEL_GREY)
    for sx in (-0.82, 0.82):
        for sy in (-0.55, 0.55):
            mb.rod((sx, sy, 0.12), (sx, sy, 2.25), 0.045, SAFETY_YEL, 7)
    mb.rod((-0.82, -0.55, 2.25), (0.82, -0.55, 2.25), 0.045, SAFETY_YEL, 7)
    mb.rod((-0.82, 0.55, 2.25), (0.82, 0.55, 2.25), 0.045, SAFETY_YEL, 7)
    mb.cone(0.0, 0.0, 2.18, 0.06, 0.16, 0.14, CHROME, n=10)
    out["DeconShower"] = mb.build_mesh("Emerg_DeconShower", coll)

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

    deb_coll = bpy.data.collections.new("Debris")
    veh_coll = bpy.data.collections.new("EmergencyVehicles")
    gear_coll = bpy.data.collections.new("EmergencyGear")
    for c in (deb_coll, veh_coll, gear_coll):
        scene.collection.children.link(c)

    debris = build_debris(deb_coll)
    deb_pos = {
        "ConcreteRubble": (-10.5, 4.5, 0.0),
        "CharredTimbers": (-7.5, 4.5, 0.0),
        "CarWreck": (-4.2, 4.5, 0.0),
        "FallenTree": (-0.6, 4.5, 0.0),
        "RoadCrater": (2.8, 4.5, 0.0),
        "TwistedTruss": (5.8, 4.5, 0.0),
        "HydrantGeyser": (8.8, 4.5, 0.0),
        "SandbagWall": (11.8, 4.5, 0.0),
    }
    for k, ob in debris.items():
        ob.location = deb_pos[k]

    emerg = build_emergency(veh_coll)
    # Move small gear objects cleanly into EmergencyGear collection so vehicles & gear can be grouped/hidden cleanly!
    for gk in ("Floodlight", "HoseCart", "Stretcher", "JawsOfLife", "Barricades", "WaterPump", "DeconShower"):
        gob = emerg[gk]
        veh_coll.objects.unlink(gob)
        gear_coll.objects.link(gob)
    em_pos = {
        "FireTruck": (-9.5, -2.5, 0.0),
        "Ambulance": (-4.2, -2.5, 0.0),
        "Helicopter": (1.2, -2.5, 0.0),
        "CommandTent": (6.8, -2.5, 0.0),
        "Floodlight": (-9.5, -7.8, 0.0),
        "HoseCart": (-6.5, -7.8, 0.0),
        "Stretcher": (-3.5, -7.8, 0.0),
        "JawsOfLife": (-0.5, -7.8, 0.0),
        "Barricades": (2.8, -7.8, 0.0),
        "WaterPump": (6.2, -7.8, 0.0),
        "DeconShower": (9.8, -7.8, 0.0),
    }
    for k, ob in emerg.items():
        ob.location = em_pos[k]

    bpy.ops.export_scene.gltf(
        filepath=str(HERE / "Disasters_Debris_Emergency.glb"),
        export_format="GLB",
        export_yup=True,
        export_vertex_color="ACTIVE",
        export_apply=False,
    )

    all_objs = list(debris.values()) + list(emerg.values())
    apply_preview_materials(
        all_objs, PREVIEW_PAL, "Emerg",
        emissive_hexes=(EMBER_GLOW, SIREN_RED, SIREN_BLUE, FLOOD_GLOW),
    )

    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            space = area.spaces.active
            space.shading.color_type = "MATERIAL"
            space.overlay.show_overlays = False

    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "Disasters_Debris_Emergency.blend"), compress=True)
    print("Saved Disasters_Debris_Emergency.blend and .glb")


if __name__ == "__main__":
    main()
