"""Build 21 Distinct WorldBuilder Boston Aquarium Marine Animals (matching wildlife.py charm):
  Penguins (3): AfricanPenguin, RockhopperPenguin, LittleBluePenguin
  Sharks & Rays (3): ReefShark, HammerheadShark, MantaRay
  Reef & Cold-Water Fish / Inverts (9): GreenSeaTurtle, Clownfish, BlueTang,
    MorayEel, Pufferfish, Seahorse, BostonLobster, SeaStar_Urchin, Octopus
  Jellies & Mammals (6): MoonJelly, SeaNettle, HarborSeal, SeaLion, Dolphin, HumpbackWhale

Outputs BostonAquarium_MarineAnimals.blend and .glb.
Run with:
  blender --background --factory-startup --python-exit-code 1 --python tools/blender/BostonAquarium/build_marine_animals.py
"""
from pathlib import Path
from math import sin, cos, pi, tau, radians
import bpy
import bmesh
from mathutils import Vector

HERE = Path(__file__).resolve().parent

SKIN, HAIR, COAT, PANTS, TRIM, IRIS, KNIT, WHISKERS, BLUSH = range(1, 10)
INK = "1b1e26"
IVORY = "f8f2e4"
PENGUIN_BLUE = "355b8a"
ORANGE = "ee7822"
YELLOW = "f2c432"
SHARK_GREY = "667584"
SHARK_BELLY = "dfe6ee"
MANTA_DARK = "2a3c4e"
TURTLE_SHELL = "4d6b3c"
TURTLE_SKIN = "728f4b"
NEMO_ORG = "f06224"
TANG_BLUE = "205cc4"
EEL_GREEN = "427a44"
LOBSTER_RED = "c82b24"
OCTO_CORAL = "d44252"
SEAL_GREY = "7c828a"
SEALION_TAN = "7a5036"
DOLPHIN_BLUE = "4684b4"
WHALE_NAVY = "26425e"
PUFFER_TAN = "dfb868"
JELLY_CYAN = "62f2ff"
JELLY_MAG = "ef62cc"
PURPLE_URCH = "6e368c"
STAR_CORAL = "e85c48"

PREVIEW_PAL = {
    1: "f2b98f",
    2: "462e27",
    3: SHARK_GREY,
    4: INK,
    5: ORANGE,
    6: DOLPHIN_BLUE,
    7: IVORY,
    8: MANTA_DARK,
    9: LOBSTER_RED,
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

    def strand(self, path, col, n=8):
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

    def cone(self, cx, cy, cz, r_bot, r_top, h, col, tilt_y=0.0, tilt_x=0.0, tilt_z=0.0, n=7):
        cy_r, sy_r, cx_r, sx_r, cz_r, sz_r = cos(tilt_y), sin(tilt_y), cos(tilt_x), sin(tilt_x), cos(tilt_z), sin(tilt_z)
        rows = []
        for z_local, rad in [(0.0, r_bot), (h, r_top)]:
            row = []
            for i in range(n):
                lx, ly, lz = rad * cos(i * tau / n), rad * sin(i * tau / n), z_local
                ax, az = lx * cy_r - lz * sy_r, lz * cy_r + lx * sy_r
                ay, az2 = ly * cx_r - az * sx_r, az * cx_r + ly * sx_r
                fx, fy = ax * cz_r - ay * sz_r, ay * cz_r + ax * sz_r
                row.append((cx + fx, cy + fy, cz + az2))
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


def add_eyes(mb, x_off, y_pos, z_pos, r=0.035, col=INK):
    for s in (-1, 1):
        mb.oval(s * x_off, y_pos, z_pos, r, r, r, col, n=8, m=4)


def add_penguin(mb, scale=1.0, body_col=INK, crest=False):
    mb.oval(0.0, 0.0, 0.36 * scale, 0.19 * scale, 0.18 * scale, 0.30 * scale, body_col, n=12, m=6)
    mb.oval(0.0, 0.09 * scale, 0.35 * scale, 0.14 * scale, 0.11 * scale, 0.24 * scale, IVORY, n=10, m=5)
    mb.oval(0.0, 0.02 * scale, 0.72 * scale, 0.15 * scale, 0.15 * scale, 0.15 * scale, body_col, n=10, m=5)
    mb.cone(0.0, 0.15 * scale, 0.70 * scale, 0.05 * scale, 0.008 * scale, 0.14 * scale, ORANGE, tilt_x=radians(90), n=7)
    add_eyes(mb, 0.08 * scale, 0.14 * scale, 0.76 * scale, 0.026 * scale, IVORY)
    add_eyes(mb, 0.09 * scale, 0.155 * scale, 0.76 * scale, 0.015 * scale, INK)
    for s in (-1, 1):
        mb.oval(s * 0.21 * scale, 0.0, 0.38 * scale, 0.04 * scale, 0.08 * scale, 0.20 * scale, body_col, tilt_y=s * radians(-18), n=8, m=4)
        mb.oval(s * 0.09 * scale, 0.06 * scale, 0.04 * scale, 0.06 * scale, 0.11 * scale, 0.03 * scale, ORANGE, n=8, m=4)
        if crest:
            mb.cone(s * 0.12 * scale, 0.02 * scale, 0.84 * scale, 0.04 * scale, 0.008 * scale, 0.14 * scale, YELLOW, tilt_y=s * radians(-25), n=6)


def add_shark(mb, scale=1.0, col=SHARK_GREY, hammer=False):
    mb.oval(0.0, 0.0, 0.52 * scale, 0.28 * scale, 1.05 * scale, 0.26 * scale, col, n=12, m=6)
    mb.oval(0.0, 0.05 * scale, 0.44 * scale, 0.24 * scale, 0.85 * scale, 0.18 * scale, SHARK_BELLY, n=10, m=5)
    # Tall Dorsal Fin + Side Pectorals + Split Tail Fluke
    mb.box(0.0, 0.05 * scale, 0.88 * scale, 0.05 * scale, 0.36 * scale, 0.42 * scale, col, tilt_x=radians(-20))
    for s in (-1, 1):
        mb.box(s * 0.42 * scale, 0.22 * scale, 0.42 * scale, 0.52 * scale, 0.24 * scale, 0.04 * scale, col, tilt_z=s * radians(-25))
    mb.box(0.0, -1.15 * scale, 0.62 * scale, 0.05 * scale, 0.32 * scale, 0.52 * scale, col, tilt_x=radians(-25))
    if hammer:
        mb.box(0.0, 0.92 * scale, 0.52 * scale, 0.72 * scale, 0.18 * scale, 0.10 * scale, col)
        add_eyes(mb, 0.34 * scale, 0.94 * scale, 0.54 * scale, 0.032 * scale, INK)
    else:
        add_eyes(mb, 0.19 * scale, 0.68 * scale, 0.56 * scale, 0.030 * scale, INK)


def build_animals(coll):
    out = {}
    specs = []

    # 1-3: 3 Boston Aquarium Penguin Species
    mb = MeshBuilder(); add_penguin(mb, 1.0, INK, False)
    out["AfricanPenguin"] = mb.build_mesh("Animal_AfricanPenguin", coll)
    mb = MeshBuilder(); add_penguin(mb, 0.95, INK, True)
    out["RockhopperPenguin"] = mb.build_mesh("Animal_RockhopperPenguin", coll)
    mb = MeshBuilder(); add_penguin(mb, 0.72, PENGUIN_BLUE, False)
    out["LittleBluePenguin"] = mb.build_mesh("Animal_LittleBluePenguin", coll)

    # 4-6: Sharks & Manta Ray
    mb = MeshBuilder(); add_shark(mb, 1.05, SHARK_GREY, False)
    out["ReefShark"] = mb.build_mesh("Animal_ReefShark", coll)
    mb = MeshBuilder(); add_shark(mb, 1.10, SHARK_GREY, True)
    out["HammerheadShark"] = mb.build_mesh("Animal_HammerheadShark", coll)

    mb = MeshBuilder()
    mb.box(0.0, 0.0, 0.45, 1.45, 1.15, 0.12, MANTA_DARK, tilt_z=radians(45))
    mb.oval(0.0, 0.05, 0.46, 0.55, 0.62, 0.14, MANTA_DARK, n=10, m=5)
    for s in (-1, 1):
        mb.box(s * 0.22, 0.78, 0.45, 0.08, 0.24, 0.08, MANTA_DARK)
    mb.rod((0.0, -0.65, 0.45), (0.0, -1.65, 0.42), 0.025, MANTA_DARK, 6)
    out["MantaRay"] = mb.build_mesh("Animal_MantaRay", coll)

    # 7: Green Sea Turtle ("Myrtle")
    mb = MeshBuilder()
    mb.oval(0.0, 0.0, 0.34, 0.44, 0.56, 0.22, TURTLE_SHELL, n=10, m=5)
    mb.oval(0.0, 0.0, 0.25, 0.38, 0.50, 0.12, YELLOW, n=10, m=4)
    mb.oval(0.0, 0.64, 0.34, 0.14, 0.18, 0.12, TURTLE_SKIN, n=8, m=4)
    add_eyes(mb, 0.10, 0.70, 0.38, 0.024, INK)
    for s in (-1, 1):
        mb.oval(s * 0.48, 0.26, 0.28, 0.34, 0.14, 0.04, TURTLE_SKIN, tilt_z=s * radians(-25), n=8, m=4)
        mb.oval(s * 0.32, -0.44, 0.24, 0.18, 0.12, 0.03, TURTLE_SKIN, tilt_z=s * radians(25), n=7, m=4)
    out["GreenSeaTurtle"] = mb.build_mesh("Animal_GreenSeaTurtle", coll)

    # 8-12: Clownfish, BlueTang, MorayEel, Pufferfish, Seahorse
    mb = MeshBuilder()
    mb.oval(0.0, 0.0, 0.42, 0.16, 0.36, 0.20, NEMO_ORG, n=10, m=5)
    mb.oval(0.0, 0.08, 0.42, 0.165, 0.08, 0.205, IVORY, n=10, m=4)
    mb.cone(0.0, -0.34, 0.42, 0.04, 0.16, 0.18, NEMO_ORG, tilt_x=radians(-90), n=6)
    add_eyes(mb, 0.12, 0.22, 0.46, 0.025, INK)
    out["Clownfish"] = mb.build_mesh("Animal_Clownfish", coll)

    mb = MeshBuilder()
    mb.oval(0.0, 0.0, 0.42, 0.13, 0.34, 0.24, TANG_BLUE, n=10, m=5)
    mb.cone(0.0, -0.32, 0.42, 0.04, 0.15, 0.16, YELLOW, tilt_x=radians(-90), n=6)
    add_eyes(mb, 0.10, 0.22, 0.46, 0.024, INK)
    out["BlueTang"] = mb.build_mesh("Animal_BlueTang", coll)

    mb = MeshBuilder()
    mb.strand([(0.0, -0.5, 0.12, 0.10), (-0.25, -0.1, 0.16, 0.11), (0.20, 0.25, 0.28, 0.11), (0.0, 0.55, 0.48, 0.12)], EEL_GREEN, 10)
    add_eyes(mb, 0.07, 0.62, 0.52, 0.025, YELLOW)
    out["MorayEel"] = mb.build_mesh("Animal_MorayEel", coll)

    mb = MeshBuilder()
    mb.oval(0.0, 0.0, 0.44, 0.30, 0.30, 0.28, PUFFER_TAN, n=12, m=6)
    for j in range(10):
        a = j * tau / 10
        mb.cone(0.28 * cos(a), 0.28 * sin(a), 0.44, 0.03, 0.005, 0.10, IVORY, tilt_z=a, tilt_x=radians(90), n=5)
    add_eyes(mb, 0.14, 0.25, 0.50, 0.035, INK)
    out["Pufferfish"] = mb.build_mesh("Animal_Pufferfish", coll)

    mb = MeshBuilder()
    mb.strand([(0.0, 0.0, 0.12, 0.04), (0.0, -0.06, 0.22, 0.05), (0.0, 0.05, 0.44, 0.09), (0.0, 0.02, 0.68, 0.07), (0.0, 0.16, 0.72, 0.03)], YELLOW, 8)
    add_eyes(mb, 0.06, 0.06, 0.74, 0.020, INK)
    out["Seahorse"] = mb.build_mesh("Animal_Seahorse", coll)

    # 13-15: Boston Lobster, Sea Star & Urchin, Octopus
    mb = MeshBuilder()
    mb.oval(0.0, -0.10, 0.18, 0.18, 0.38, 0.12, LOBSTER_RED, n=10, m=5)
    for s in (-1, 1):
        mb.rod((s * 0.16, 0.20, 0.18), (s * 0.32, 0.45, 0.18), 0.04, LOBSTER_RED, 6)
        mb.oval(s * 0.36, 0.56, 0.20, 0.12, 0.18, 0.09, LOBSTER_RED, n=8, m=4)  # Big Claws!
        mb.rod((s * 0.06, 0.28, 0.22), (s * 0.22, 0.72, 0.34), 0.012, ORANGE, 5)
    out["BostonLobster"] = mb.build_mesh("Animal_BostonLobster", coll)

    mb = MeshBuilder()
    for k in range(5):
        a = k * tau / 5
        mb.cone(-0.35 + 0.08 * cos(a), 0.08 * sin(a), 0.06, 0.08, 0.015, 0.28, STAR_CORAL, tilt_x=radians(90), tilt_z=a - pi * 0.5, n=6)
    mb.oval(0.45, 0.0, 0.18, 0.18, 0.18, 0.16, PURPLE_URCH, n=10, m=5)
    for k in range(8):
        a = k * tau / 8
        mb.cone(0.45 + 0.14 * cos(a), 0.14 * sin(a), 0.22, 0.025, 0.004, 0.16, PURPLE_URCH, tilt_y=radians(45) * cos(a), tilt_x=radians(-45) * sin(a), n=5)
    out["SeaStarUrchin"] = mb.build_mesh("Animal_SeaStar_Urchin", coll)

    mb = MeshBuilder()
    mb.oval(0.0, 0.0, 0.48, 0.26, 0.28, 0.28, OCTO_CORAL, n=12, m=6)
    add_eyes(mb, 0.14, 0.22, 0.38, 0.032, IVORY)
    for k in range(8):
        a = k * tau / 8
        mb.strand([(0.16 * cos(a), 0.16 * sin(a), 0.24, 0.055),
                   (0.36 * cos(a), 0.36 * sin(a), 0.10, 0.042),
                   (0.54 * cos(a), 0.54 * sin(a), 0.06, 0.022)], OCTO_CORAL, 7)
    out["Octopus"] = mb.build_mesh("Animal_Octopus", coll)

    # 16-17: Glowing Bioluminescent Jellies
    mb = MeshBuilder()
    mb.oval(0.0, 0.0, 0.72, 0.34, 0.34, 0.20, JELLY_CYAN, n=14, m=5)
    for k in range(6):
        a = k * tau / 6
        mb.strand([(0.20 * cos(a), 0.20 * sin(a), 0.62, 0.018),
                   (0.24 * cos(a + 0.3), 0.24 * sin(a + 0.3), 0.38, 0.015),
                   (0.18 * cos(a), 0.18 * sin(a), 0.12, 0.010)], JELLY_CYAN, 5)
    out["MoonJelly"] = mb.build_mesh("Animal_MoonJellyfish", coll)

    mb = MeshBuilder()
    mb.oval(0.0, 0.0, 0.74, 0.28, 0.28, 0.22, JELLY_MAG, n=12, m=5)
    for k in range(6):
        a = k * tau / 6
        mb.strand([(0.15 * cos(a), 0.15 * sin(a), 0.60, 0.022), (0.12 * cos(a), 0.12 * sin(a), 0.14, 0.012)], ORANGE, 5)
    out["SeaNettle"] = mb.build_mesh("Animal_SeaNettleJelly", coll)

    # 18-21: Harbor Seal, Sea Lion w/ Beach Ball, Dolphin, Humpback Whale
    mb = MeshBuilder()
    mb.oval(0.0, 0.0, 0.24, 0.26, 0.62, 0.22, SEAL_GREY, n=12, m=5)
    mb.oval(0.0, 0.54, 0.42, 0.18, 0.20, 0.16, SEAL_GREY, n=10, m=5)
    add_eyes(mb, 0.09, 0.68, 0.46, 0.028, INK)
    for s in (-1, 1):
        mb.oval(s * 0.28, 0.22, 0.14, 0.18, 0.12, 0.04, SEAL_GREY, n=8, m=4)
    out["HarborSeal"] = mb.build_mesh("Animal_HarborSeal", coll)

    mb = MeshBuilder()
    mb.oval(0.0, -0.05, 0.34, 0.24, 0.44, 0.32, SEALION_TAN, tilt_x=radians(32), n=12, m=5)
    mb.oval(0.0, 0.22, 0.72, 0.15, 0.18, 0.16, SEALION_TAN, n=10, m=5)
    add_eyes(mb, 0.08, 0.35, 0.76, 0.025, INK)
    mb.oval(0.0, 0.32, 0.98, 0.16, 0.16, 0.16, ORANGE, n=10, m=5)  # Balancing beach ball!
    out["SeaLion"] = mb.build_mesh("Animal_SeaLion", coll)

    mb = MeshBuilder()
    mb.oval(0.0, 0.0, 0.55, 0.24, 0.85, 0.24, DOLPHIN_BLUE, tilt_x=radians(18), n=12, m=6)
    mb.cone(0.0, 0.78, 0.72, 0.10, 0.03, 0.22, DOLPHIN_BLUE, tilt_x=radians(-75), n=8)
    mb.box(0.0, -0.05, 0.84, 0.05, 0.28, 0.26, DOLPHIN_BLUE, tilt_x=radians(-20))
    mb.box(0.0, -0.88, 0.32, 0.48, 0.22, 0.05, DOLPHIN_BLUE)
    add_eyes(mb, 0.16, 0.58, 0.72, 0.025, INK)
    out["Dolphin"] = mb.build_mesh("Animal_BottleDolphin", coll)

    mb = MeshBuilder()
    mb.oval(0.0, 0.0, 0.72, 0.55, 1.55, 0.48, WHALE_NAVY, n=14, m=6)
    mb.oval(0.0, 0.12, 0.42, 0.48, 1.25, 0.22, SHARK_BELLY, n=12, m=5)
    for s in (-1, 1):
        mb.box(s * 0.82, 0.25, 0.56, 0.95, 0.28, 0.06, WHALE_NAVY, tilt_z=s * radians(-20))
    mb.box(0.0, -1.62, 0.72, 1.05, 0.38, 0.08, WHALE_NAVY)
    add_eyes(mb, 0.46, 0.85, 0.72, 0.04, IVORY)
    out["HumpbackWhale"] = mb.build_mesh("Animal_HumpbackWhale", coll)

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
    coll = bpy.data.collections.new("MarineAnimals")
    scene.collection.children.link(coll)

    animals = build_animals(coll)
    for idx, (k, ob) in enumerate(animals.items()):
        row = idx // 7
        col = idx % 7
        ob.location = (-7.5 + col * 2.5, 4.0 - row * 4.0, 0.0)

    bpy.ops.export_scene.gltf(
        filepath=str(HERE / "BostonAquarium_MarineAnimals.glb"),
        export_format="GLB",
        export_yup=True,
        export_vertex_color="ACTIVE",
        export_apply=False,
    )

    apply_preview_materials(
        list(animals.values()), PREVIEW_PAL, "Marine",
        emissive_hexes=(JELLY_CYAN, JELLY_MAG),
    )

    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            space = area.spaces.active
            space.shading.color_type = "MATERIAL"
            space.overlay.show_overlays = False

    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "BostonAquarium_MarineAnimals.blend"), compress=True)
    print(f"Saved BostonAquarium_MarineAnimals.blend and .glb ({len(animals)} species)")


if __name__ == "__main__":
    main()
