"""
WorldBuilder Asset Generator: Area 51 Huge Underground Top-Secret Bunker (Sector-4 / Level B2 at Z=-18.0)
Cutaway multi-wing subterranean complex aligned directly to Area51_WorkingElevatorCar at (0, 0, -18.0):
  1. Bunker_CentralHub_And_Airlock - Elevator landing bay, decon arches, retinal gates, hazard corridors & blast doors
  2. Bunker_WingNW_SaucerBay       - Hangar S-4 vaulted chamber w/ suspended Alien Flying Saucer, cradles, gantries & pulled reactor
  3. Bunker_WingNE_XenobiologyLab  - Cleanroom bio-lab w/ 6 glowing Cryo-Specimen Stasis Pods, autopsy rig & DNA workbenches
  4. Bunker_WingSW_QuantumPortal   - Giant Concentric Wormhole/Stargate Collider, Anti-Matter Pylons & laser optical benches
  5. Bunker_WingSE_FutureTechVault - AI Quantum Supercomputer racks, 2 Exo-Mech bays, Anti-Grav Speeder, Holo War-Table & Plasma Range
"""
from math import cos, sin, pi, tau, radians
from pathlib import Path
import bpy
import bmesh
from mathutils import Vector, Euler

OUT_DIR = Path(r"f:\dev\lowpoly world\WorldBuilder\tools\blender\Area51Complex")

BASE_Z = -18.0  # Aligned identically with bottom of Area51_ElevatorHeadhouse!

ROCK_DARK = "383d45"
FLOOR_CONCRETE = "7e8791"
CLEANROOM_WHITE = "e8edf2"
LAB_TEAL = "2f6e78"
STEEL_DARK = "232830"
STEEL_GREY = "586573"
UFO_CHROME = "b8c4d0"
ALIEN_GREY = "9aa4aa"
HAZARD_YEL = "ebb024"
CRANE_ORANGE = "e66a1e"
MECH_OLIVE = "4d5c40"
BIO_DRUM = "d9c62b"

GLOW_CYAN = "4ef0ff"
GLOW_VIOLET = "b25eff"
GLOW_LIME = "6eff6e"
GLOW_AMBER = "ffaa2e"
GLOW_RED = "ff3d3d"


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

    def tapered_cyl(self, cx, cy, z0, z1, r0, r1, col, segs=14):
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

    def oval(self, cx, cy, cz, rx, ry, rz, col, n=12, m=5, tilt_z=0.0):
        rot = Euler((0.0, 0.0, tilt_z), 'XYZ').to_matrix()
        c_vec = Vector((cx, cy, cz))
        rings = []
        for j in range(1, m):
            ph = pi * j / m
            sp, cp = sin(ph), cos(ph)
            ring = []
            for i in range(n):
                th = tau * i / n
                p = Vector((rx * sp * cos(th), ry * sp * sin(th), rz * cp))
                ring.append(len(self.verts))
                self.verts.append(tuple(c_vec + rot @ p))
            rings.append(ring)
        top_idx = len(self.verts)
        self.verts.append(tuple(c_vec + rot @ Vector((0.0, 0.0, rz))))
        bot_idx = len(self.verts)
        self.verts.append(tuple(c_vec + rot @ Vector((0.0, 0.0, -rz))))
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

    def torus_ring(self, cx, cy, cz, R, r, col, maj=18, min_s=6, tilt_x=0.0, tilt_z=0.0):
        """Standing vertical ring around Y axis when tilt=0."""
        rot = Euler((tilt_x, 0.0, tilt_z), 'XYZ').to_matrix()
        c_v = Vector((cx, cy, cz))
        off = len(self.verts)
        for i in range(maj):
            th = tau * i / maj
            ct, st = cos(th), sin(th)
            for j in range(min_s):
                ph = tau * j / min_s
                cp, sp = cos(ph), sin(ph)
                rr = R + r * cp
                p = Vector((rr * ct, r * sp, rr * st))
                self.verts.append(tuple(c_v + rot @ p))
        for i in range(maj):
            inext = (i + 1) % maj
            for j in range(min_s):
                jnext = (j + 1) % min_s
                a = off + i * min_s + j
                b = off + inext * min_s + j
                c = off + inext * min_s + jnext
                d = off + i * min_s + jnext
                self.faces.append((a, b, c, d))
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


def build_central_hub(coll):
    """Huge 62x56m subterranean bedrock floor, perimeter blast walls & Elevator Arrival Airlock."""
    mb = MeshBuilder()
    z = BASE_Z

    # Subterranean Foundation Slab + Perimeter Cutaway Bedrock Blast Walls (4.8m high cutaway)
    mb.box(0.0, 0.0, z - 0.35, 62.0, 56.0, 0.70, ROCK_DARK)
    mb.box(0.0, 27.6, z + 2.4, 62.0, 1.0, 4.8, STEEL_DARK)
    mb.box(0.0, -27.6, z + 2.4, 62.0, 1.0, 4.8, STEEL_DARK)
    mb.box(-30.6, 0.0, z + 2.4, 1.0, 56.0, 4.8, STEEL_DARK)
    mb.box(30.6, 0.0, z + 2.4, 1.0, 56.0, 4.8, STEEL_DARK)

    # Interior Division Walls separating the 4 Top-Secret Quadrants cleanly with open Blast Portals!
    for sx in (-1, 1):
        mb.box(sx * 16.5, 0.0, z + 2.2, 26.0, 0.65, 4.4, STEEL_GREY)   # East-West Spine divider
    for sy in (-1, 1):
        mb.box(0.0, sy * 15.5, z + 2.2, 0.65, 22.0, 4.4, STEEL_GREY)   # North-South Spine divider
    # Wide Blast Door Headers into all 4 Wings (at +/-7.5, +/-7.5)
    for px, py in [(-6.8, 12.0), (6.8, 12.0), (-6.8, -12.0), (6.8, -12.0)]:
        mb.box(px, py, z + 3.6, 1.2, 4.8, 1.1, HAZARD_YEL)

    # Central Elevator Arrival Plaza & Decontamination Airlock around (0, 0, Z=-18.0)
    mb.box(0.0, -5.5, z + 0.04, 11.5, 16.5, 0.08, FLOOR_CONCRETE)
    mb.box(0.0, -3.5, z + 0.06, 6.2, 0.45, 0.08, HAZARD_YEL)
    # Decon Archway + Biometric Scanner Terminals greeting Elevator exit at Y=-5.2!
    for ax in (-2.4, 2.4):
        mb.box(ax, -5.2, z + 1.45, 0.45, 0.65, 2.9, HAZARD_YEL)
        mb.box(ax * 0.72, -8.5, z + 0.75, 0.45, 0.45, 1.4, STEEL_DARK)
        mb.box(ax * 0.72, -8.25, z + 1.25, 0.32, 0.06, 0.28, GLOW_CYAN)
    mb.box(0.0, -5.2, z + 2.85, 5.4, 0.75, 0.45, GLOW_CYAN)

    return mb.build_mesh("Bunker_CentralHub_And_Airlock", coll)


def build_wing_nw_saucer_bay(coll):
    """Hangar S-4: Giant Damaged Roswell Flying Saucer in hydraulic repair cradles + overhead crane + removed reactor!"""
    mb = MeshBuilder()
    z = BASE_Z
    cx, cy = -18.0, 14.0

    mb.box(cx, cy, z + 0.04, 23.0, 22.0, 0.08, FLOOR_CONCRETE)
    # Heavy Hydraulic Saucer Cradle Support Towers holding UFO aloft (Z = +1.5m!)
    for a in (0.0, tau / 3, 2 * tau / 3):
        mb.box(cx + 4.4 * cos(a), cy + 4.4 * sin(a), z + 1.15, 0.95, 0.95, 2.3, HAZARD_YEL)
    # THE ROSWELL FLYING SAUCER (Diameter 13.0m chrome flattened disc + cockpit blister + glowing under-ring!)
    mb.oval(cx, cy, z + 2.85, 6.4, 6.4, 1.05, UFO_CHROME, n=18, m=6, tilt_z=radians(12))
    mb.oval(cx, cy, z + 3.65, 2.5, 2.5, 1.10, STEEL_DARK, n=14, m=5)
    mb.tapered_cyl(cx, cy, z + 1.80, z + 2.05, 3.2, 3.6, GLOW_CYAN, segs=16)  # Plasma anti-grav belly ring!
    # Repair Scaffolding Work Gantries + Extracted Glowing Saucer Core on Diagnostic Dolly!
    mb.box(cx + 6.8, cy + 3.5, z + 1.8, 2.8, 6.5, 3.6, STEEL_GREY)
    mb.box(cx + 6.8, cy + 3.5, z + 3.65, 3.2, 6.8, 0.25, CRANE_ORANGE)
    mb.box(cx + 4.2, cy - 6.8, z + 0.45, 2.4, 1.8, 0.65, STEEL_DARK)
    mb.oval(cx + 4.2, cy - 6.8, z + 1.25, 0.72, 0.72, 0.72, GLOW_CYAN, n=10, m=5)  # Pulled UFO reactor!
    # Twin Articulated Robotic Welder Arms + Overhead Bridge Crane
    mb.rod((cx - 7.8, cy + 6.5, z + 0.1), (cx - 4.8, cy + 3.2, z + 3.2), 0.18, CRANE_ORANGE, 7)
    mb.box(cx, cy, z + 5.2, 22.0, 1.2, 0.75, HAZARD_YEL)

    return mb.build_mesh("Bunker_WingNW_SaucerBay", coll)


def build_wing_ne_xenobiology(coll):
    """Xenobiology Cleanroom: 6 glowing Alien Cryo Stasis Pods, surgical autopsy rig & DNA workstations."""
    mb = MeshBuilder()
    z = BASE_Z
    cx, cy = 18.0, 14.0

    mb.box(cx, cy, z + 0.04, 23.0, 22.0, 0.08, CLEANROOM_WHITE)
    mb.box(cx, cy, z + 0.07, 16.0, 14.0, 0.04, LAB_TEAL)

    # 6 Glowing Stasis Containment Pods arranged in 2 opposing cryo islands (holding Alien Grey & Crystal entities!)
    for idx, (px, py, glow_c, is_alien) in enumerate([
        (-5.5, 5.5, GLOW_CYAN, True), (-1.5, 5.5, GLOW_LIME, True), (2.5, 5.5, GLOW_CYAN, False),
        (-5.5, -5.5, GLOW_LIME, True), (-1.5, -5.5, GLOW_CYAN, False), (2.5, -5.5, GLOW_LIME, True),
    ]):
        bx, by = cx + px, cy + py
        mb.tapered_cyl(bx, by, z + 0.08, z + 0.65, 1.05, 1.05, STEEL_DARK, segs=12)
        for k in range(4):
            a = k * tau / 4 + pi * 0.25
            mb.rod((bx + 0.92 * cos(a), by + 0.92 * sin(a), z + 0.65),
                   (bx + 0.92 * cos(a), by + 0.92 * sin(a), z + 3.25), 0.08, STEEL_GREY, 6)
        mb.tapered_cyl(bx, by, z + 0.65, z + 3.25, 0.78, 0.78, glow_c, segs=12)
        mb.tapered_cyl(bx, by, z + 3.25, z + 3.75, 1.08, 0.92, STEEL_DARK, segs=12)
        # Floating Specimen silhouette inside!
        if is_alien:
            mb.oval(bx, by, z + 2.45, 0.24, 0.24, 0.30, ALIEN_GREY, n=8, m=4)
            mb.oval(bx, by, z + 1.85, 0.16, 0.14, 0.42, ALIEN_GREY, n=8, m=4)
        else:
            mb.oval(bx, by, z + 2.05, 0.32, 0.32, 0.55, GLOW_VIOLET, n=6, m=3)

    # Center Bio-Autopsy & Robotic Scanner Table + Overhead Surgical Lamp Rig
    mb.box(cx + 6.5, cy, z + 0.52, 2.2, 3.6, 0.88, STEEL_GREY)
    mb.box(cx + 6.5, cy, z + 1.02, 1.8, 3.2, 0.14, CLEANROOM_WHITE)
    mb.rod((cx + 8.2, cy, z + 0.1), (cx + 8.2, cy, z + 3.0), 0.12, STEEL_DARK, 7)
    mb.rod((cx + 8.2, cy, z + 3.0), (cx + 6.5, cy, z + 2.55), 0.10, STEEL_DARK, 7)
    mb.oval(cx + 6.5, cy, z + 2.45, 0.55, 0.55, 0.14, GLOW_CYAN, n=8, m=3)

    # Sealed Yellow Biohazard Drums + DNA Centrifuge Lab Benches
    for dx, dy in [(cx + 8.5, cy + 7.2), (cx + 7.2, cy + 7.2), (cx + 8.5, cy - 7.2)]:
        mb.tapered_cyl(dx, dy, z + 0.08, z + 1.15, 0.42, 0.42, BIO_DRUM, segs=10)
    mb.box(cx - 8.5, cy, z + 0.65, 1.8, 6.5, 1.15, CLEANROOM_WHITE)
    for my in (-2.0, 0.0, 2.0):
        mb.box(cx - 8.0, cy + my, z + 1.55, 0.12, 0.85, 0.55, GLOW_CYAN)

    return mb.build_mesh("Bunker_WingNE_XenobiologyLab", coll)


def build_wing_sw_quantum_portal(coll):
    """Quantum Gravity & Time-Portal Core Chamber: Giant Concentric Wormhole Ring Collider + Anti-Matter Pylons."""
    mb = MeshBuilder()
    z = BASE_Z
    cx, cy = -18.0, -14.0

    mb.box(cx, cy, z + 0.04, 23.0, 22.0, 0.08, FLOOR_CONCRETE)
    mb.box(cx, cy, z + 0.18, 9.5, 9.5, 0.28, STEEL_DARK)

    # GIANT CONCENTRIC WORMHOLE / STARGATE PORTAL COLLIDER RING (7.2m tall, facing +X/+Y oblique!)
    mb.torus_ring(cx - 1.5, cy, z + 3.9, 3.4, 0.42, STEEL_GREY, maj=20, min_s=8, tilt_z=radians(32))
    mb.torus_ring(cx - 1.5, cy, z + 3.9, 2.75, 0.22, GLOW_CYAN, maj=20, min_s=6, tilt_z=radians(32))
    mb.torus_ring(cx - 1.5, cy, z + 3.9, 2.1, 0.14, GLOW_VIOLET, maj=18, min_s=6, tilt_z=radians(32))
    # Heavy Base Anchor Struts clamping Collider Ring into Floor Pedestal
    mb.box(cx - 1.5, cy, z + 0.72, 4.8, 2.2, 0.95, HAZARD_YEL, tilt_z=radians(32))

    # Triple Anti-Matter Levitation Pylons hovering a Glowing Violet Core Sphere!
    ax, ay = cx + 6.5, cy + 4.5
    mb.tapered_cyl(ax, ay, z + 0.08, z + 0.35, 2.2, 2.0, STEEL_DARK, segs=12)
    for k in range(3):
        a = k * tau / 3
        px, py = ax + 1.65 * cos(a), ay + 1.65 * sin(a)
        mb.rod((px, py, z + 0.35), (ax + 1.15 * cos(a), ay + 1.15 * sin(a), z + 3.4), 0.16, STEEL_GREY, 7)
        mb.oval(ax + 1.15 * cos(a), ay + 1.15 * sin(a), z + 3.4, 0.22, 0.22, 0.22, GLOW_CYAN, n=6, m=3)
    mb.oval(ax, ay, z + 2.35, 0.85, 0.85, 0.85, GLOW_VIOLET, n=12, m=6)

    # Laser Interferometry Bench + Superconducting Pipe Conduits
    mb.box(cx + 5.8, cy - 6.2, z + 0.65, 5.2, 1.8, 1.15, STEEL_DARK)
    mb.box(cx + 5.8, cy - 6.2, z + 1.32, 4.6, 0.14, 0.14, GLOW_RED)

    return mb.build_mesh("Bunker_WingSW_QuantumPortal", coll)


def build_wing_se_future_vault(coll):
    """Future Tech Vault: Quantum Supercomputers, 2 Exo-Mech Bays, Anti-Grav Speeder, Holo Star-Table & Plasma Range."""
    mb = MeshBuilder()
    z = BASE_Z
    cx, cy = 18.0, -14.0

    mb.box(cx, cy, z + 0.04, 23.0, 22.0, 0.08, FLOOR_CONCRETE)

    # 1) 6 Cryogenic AI Quantum Server Racks (right wall cluster)
    for sy in (-5.5, -2.8, -0.1, 2.6):
        mb.box(cx + 8.5, cy + sy, z + 1.65, 1.8, 1.4, 3.2, STEEL_DARK)
        mb.box(cx + 7.55, cy + sy, z + 1.65, 0.10, 1.1, 2.6, GLOW_CYAN)

    # 2) TWO PROTOTYPE HEAVY ARMORED EXO-MECHS docked in Yellow Hydraulic Gantries!
    for mx in (-5.5, -1.2):
        bx, by = cx + mx, cy - 6.5
        mb.box(bx, by, z + 0.18, 2.8, 2.8, 0.28, HAZARD_YEL)
        for ax in (-1.15, 1.15):
            mb.rod((bx + ax, by - 1.1, z + 0.32), (bx + ax, by - 1.1, z + 3.45), 0.12, HAZARD_YEL, 6)
        mb.rod((bx - 1.15, by - 1.1, z + 3.45), (bx + 1.15, by - 1.1, z + 3.45), 0.12, HAZARD_YEL, 6)
        # Mech legs, armored chest & twin shoulder cannon pods
        for lx in (-0.42, 0.42):
            mb.box(bx + lx, by, z + 0.95, 0.42, 0.55, 1.3, MECH_OLIVE)
        mb.box(bx, by, z + 2.05, 1.35, 0.95, 1.15, MECH_OLIVE)
        mb.box(bx, by + 0.48, z + 2.25, 0.72, 0.16, 0.32, GLOW_AMBER)  # Mech visor!

    # 3) Sleek Anti-Gravity Hover Recon Speeder on magnetic test rails (center-right)
    mb.box(cx + 3.8, cy + 5.8, z + 0.28, 4.8, 2.0, 0.45, STEEL_GREY)
    mb.oval(cx + 3.8, cy + 5.8, z + 1.15, 2.2, 0.65, 0.42, UFO_CHROME, n=10, m=4)
    mb.oval(cx + 3.8, cy + 5.8, z + 0.85, 1.8, 0.52, 0.16, GLOW_CYAN, n=10, m=3)

    # 4) Circular Holographic Star-Map Tactical Briefing Table (center)
    mb.tapered_cyl(cx - 2.2, cy + 2.8, z + 0.08, z + 1.05, 2.1, 2.35, STEEL_DARK, segs=14)
    mb.tapered_cyl(cx - 2.2, cy + 2.8, z + 1.05, z + 1.14, 2.0, 2.0, GLOW_CYAN, segs=14)
    mb.oval(cx - 2.2, cy + 2.8, z + 2.15, 0.48, 0.48, 0.48, GLOW_AMBER, n=10, m=5)  # Central Hologram Star!
    for ox, oy, oc in [(-0.9, 0.4, GLOW_CYAN), (0.85, -0.65, GLOW_LIME), (0.4, 0.9, GLOW_VIOLET)]:
        mb.oval(cx - 2.2 + ox, cy + 2.8 + oy, z + 2.15, 0.22, 0.22, 0.22, oc, n=8, m=4)

    return mb.build_mesh("Bunker_WingSE_FutureTechVault", coll)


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
                mat = bpy.data.materials.new(f"A51Bunker_Mat_{len(mats)}")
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
    coll = bpy.data.collections.new("Area51UndergroundBunker")
    bpy.context.scene.collection.children.link(coll)

    objs = [
        build_central_hub(coll),
        build_wing_nw_saucer_bay(coll),
        build_wing_ne_xenobiology(coll),
        build_wing_sw_quantum_portal(coll),
        build_wing_se_future_vault(coll),
    ]
    apply_preview_materials(objs, emissive_hexes=(GLOW_CYAN, GLOW_VIOLET, GLOW_LIME, GLOW_AMBER, GLOW_RED))

    bpy.ops.export_scene.gltf(
        filepath=str(OUT_DIR / "Area51_UndergroundBunker.glb"),
        export_format='GLB',
        export_apply=True,
        export_attributes=True,
    )
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_DIR / "Area51_UndergroundBunker.blend"))
    print("Saved Area51_UndergroundBunker.blend and .glb cleanly.")


if __name__ == "__main__":
    main()
