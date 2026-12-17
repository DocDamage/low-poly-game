"""
WorldBuilder Prop Kit: Area 51 Secret Science Equipment, Alien Artifacts & Future Tech (12 Props)
  Row 1 (Secret Science & Bio-Containment Equipment):
    1. Prop_StasisPod_Alien           - Cryo-containment tube w/ Alien Grey subject & glowing diagnostic terminal
    2. Prop_QuantumPortalRing         - Miniature wormhole/Stargate dual-ring collider on anchored pedestal
    3. Prop_ElectronMicroscopeBench   - Science lab bench w/ microscopes, centrifuge, pipettes, beakers & monitor
    4. Prop_AutoDocBioBed             - Surgical scanner pod w/ articulated laser hoop & telemetry console
    5. Prop_QuantumServerRack         - Cryo-cooled AI Quantum Supercomputer rack w/ glowing core blades
    6. Prop_HologramStarMapTable      - Circular briefing table projecting laser-beam star-system planets
  Row 2 (Alien & Future Hardware Unknown to the Public):
    7. Prop_GravityReactorCore        - Triple-ring gimbaled Zero-Point Anti-Gravity sphere reactor
    8. Prop_RecoveredUFO_Disk         - Sleek chrome Roswell Scout Saucer w/ tripod landing legs & plasma belly
    9. Prop_TR3B_BlackTriangle        - Obsidian TR-3B stealth triangle craft w/ 3 corner cyan drives
   10. Prop_PrototypeExoMech          - Heavy Armored Military Exo-Suit docked in yellow hydraulic charging rig
   11. Prop_PlasmaWeaponRack          - Classified armory locker w/ glowing blue Railgun & Plasma Carbine
   12. Prop_ContainmentArtifactCase   - Armored glass & lead vault displaying glowing green Alien Meteor Crystal
"""
from math import cos, sin, pi, tau, radians
from pathlib import Path
import bpy
import bmesh
from mathutils import Vector, Euler

OUT_DIR = Path(r"f:\dev\lowpoly world\WorldBuilder\tools\blender\Area51Complex")

CONCRETE_DARK = "555d66"
CLEAN_WHITE = "edf2f7"
STEEL_DARK = "242933"
STEEL_GREY = "586573"
STEEL_LIGHT = "94a0ad"
UFO_CHROME = "c2ccd6"
STEALTH_BLK = "181b21"
HAZARD_YEL = "eba823"
MECH_OLIVE = "4a593d"
LAB_TEAL = "2f6e78"
ALIEN_GREY = "9aa4aa"
CRYSTAL_GREEN = "42e35a"

GLOW_CYAN = "4ef0ff"
GLOW_VIOLET = "b25eff"
GLOW_LIME = "6eff6e"
GLOW_AMBER = "ffaa2e"
GLOW_BLUE = "3c9eff"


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

    def oval(self, cx, cy, cz, rx, ry, rz, col, n=12, m=5):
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

    def torus_ring(self, cx, cy, cz, R, r, col, maj=18, min_s=6, tilt_x=0.0, tilt_z=0.0):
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

    def wedge_prism(self, cx, cy, cz, rx, ry, h, col):
        p_raw = [
            (cx, cy + ry, cz - h * 0.5), (cx - rx, cy - ry * 0.65, cz - h * 0.5), (cx + rx, cy - ry * 0.65, cz - h * 0.5),
            (cx, cy + ry, cz + h * 0.5), (cx - rx, cy - ry * 0.65, cz + h * 0.5), (cx + rx, cy - ry * 0.65, cz + h * 0.5),
        ]
        off = len(self.verts)
        self.verts.extend(p_raw)
        self.faces.extend([
            (off + 2, off + 1, off + 0),
            (off + 3, off + 4, off + 5),
            (off + 0, off + 1, off + 4, off + 3),
            (off + 1, off + 2, off + 5, off + 4),
            (off + 2, off + 0, off + 3, off + 5),
        ])
        self.colors.extend([col] * 5)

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


def build_all_props(coll):
    objs = []

    # 1) Prop_StasisPod_Alien (Cryo containment chamber + Alien Grey silhouette inside + Console)
    mb = MeshBuilder()
    mb.tapered_cyl(0.0, 0.0, 0.0, 0.35, 0.78, 0.72, STEEL_DARK, segs=12)
    for k in range(4):
        a = k * tau / 4 + pi * 0.25
        mb.rod((0.64 * cos(a), 0.64 * sin(a), 0.32), (0.64 * cos(a), 0.64 * sin(a), 2.15), 0.055, STEEL_GREY, 6)
    mb.tapered_cyl(0.0, 0.0, 0.32, 2.15, 0.54, 0.54, GLOW_CYAN, segs=12)
    mb.tapered_cyl(0.0, 0.0, 2.15, 2.45, 0.76, 0.64, STEEL_DARK, segs=12)
    mb.oval(0.0, 0.0, 1.55, 0.19, 0.19, 0.24, ALIEN_GREY, n=8, m=4)
    mb.oval(0.0, 0.0, 1.05, 0.13, 0.11, 0.32, ALIEN_GREY, n=8, m=4)
    mb.box(0.0, 0.88, 0.62, 0.55, 0.38, 0.92, STEEL_GREY)
    mb.box(0.0, 0.98, 1.02, 0.42, 0.08, 0.26, GLOW_LIME, tilt_x=radians(20))
    objs.append(mb.build_mesh("Prop_StasisPod_Alien", coll))

    # 2) Prop_QuantumPortalRing (Miniature Stargate Wormhole Emitter)
    mb = MeshBuilder()
    mb.box(0.0, 0.0, 0.18, 2.4, 1.4, 0.36, STEEL_DARK)
    mb.torus_ring(0.0, 0.0, 1.55, 1.15, 0.18, STEEL_GREY, maj=18, min_s=6)
    mb.torus_ring(0.0, 0.0, 1.55, 0.88, 0.10, GLOW_VIOLET, maj=18, min_s=5)
    mb.box(0.0, 0.0, 0.42, 1.45, 0.85, 0.45, HAZARD_YEL)
    objs.append(mb.build_mesh("Prop_QuantumPortalRing", coll))

    # 3) Prop_ElectronMicroscopeBench (Detailed Lab Workbench w/ Microscope, Centrifuge & Monitor)
    mb = MeshBuilder()
    mb.box(0.0, 0.0, 0.44, 2.4, 1.05, 0.88, CLEAN_WHITE)
    mb.box(0.0, 0.0, 0.92, 2.5, 1.12, 0.08, STEEL_DARK)
    # Electron Microscope Column (left)
    mb.box(-0.65, 0.0, 1.22, 0.38, 0.42, 0.55, STEEL_LIGHT)
    mb.tapered_cyl(-0.65, 0.06, 1.48, 2.02, 0.12, 0.10, STEEL_DARK, segs=10)
    # Centrifuge + Glowing Test Tubes (center) & Dual Screens (right)
    mb.oval(0.05, 0.0, 1.12, 0.24, 0.24, 0.16, LAB_TEAL, n=10, m=4)
    for tx in (0.42, 0.56):
        mb.tapered_cyl(tx, 0.12, 0.96, 1.26, 0.04, 0.04, GLOW_LIME, segs=6)
    mb.box(0.85, -0.22, 1.28, 0.65, 0.08, 0.45, GLOW_CYAN)
    objs.append(mb.build_mesh("Prop_ElectronMicroscopeBench", coll))

    # 4) Prop_AutoDocBioBed (Surgical scanner pod w/ articulated laser scanner hoop)
    mb = MeshBuilder()
    mb.box(0.0, 0.0, 0.42, 1.35, 2.35, 0.84, STEEL_GREY)
    mb.box(0.0, 0.0, 0.90, 1.15, 2.15, 0.14, CLEAN_WHITE)
    mb.torus_ring(0.0, -0.25, 1.28, 0.72, 0.10, CLEAN_WHITE, maj=16, min_s=5, tilt_z=radians(90))
    mb.box(0.95, 0.35, 0.75, 0.45, 0.45, 1.35, STEEL_DARK)
    mb.box(0.95, 0.58, 1.25, 0.36, 0.06, 0.32, GLOW_LIME)
    objs.append(mb.build_mesh("Prop_AutoDocBioBed", coll))

    # 5) Prop_QuantumServerRack (Cryo-cooled Supercomputer Blade w/ cooling pipes)
    mb = MeshBuilder()
    mb.box(0.0, 0.0, 1.15, 1.35, 1.15, 2.30, STEEL_DARK)
    for rz in (0.45, 0.95, 1.45, 1.95):
        mb.box(0.0, 0.58, rz, 1.05, 0.06, 0.24, GLOW_CYAN)
    for cx in (-0.82, 0.82):
        mb.rod((cx, -0.2, 0.05), (cx, -0.2, 2.25), 0.09, STEEL_LIGHT, 7)
    objs.append(mb.build_mesh("Prop_QuantumServerRack", coll))

    # 6) Prop_HologramStarMapTable (Briefing War-Table w/ laser beam emitters & 3D star planets!)
    mb = MeshBuilder()
    mb.tapered_cyl(0.0, 0.0, 0.0, 0.85, 1.05, 1.22, STEEL_DARK, segs=12)
    mb.tapered_cyl(0.0, 0.0, 0.85, 0.92, 1.05, 1.05, GLOW_CYAN, segs=12)
    # Central Solar Sun + Orbiting Planets connected cleanly by thin projection rays!
    mb.rod((0.0, 0.0, 0.92), (0.0, 0.0, 1.65), 0.04, GLOW_AMBER, 6)
    mb.oval(0.0, 0.0, 1.68, 0.28, 0.28, 0.28, GLOW_AMBER, n=10, m=5)
    for px, py, pc in [(-0.62, 0.32, GLOW_BLUE), (0.58, -0.35, GLOW_LIME)]:
        mb.rod((0.0, 0.0, 0.92), (px, py, 1.55), 0.025, GLOW_CYAN, 5)
        mb.oval(px, py, 1.58, 0.14, 0.14, 0.14, pc, n=8, m=4)
    objs.append(mb.build_mesh("Prop_HologramStarMapTable", coll))

    # 7) Prop_GravityReactorCore (Triple-ring gimbaled Zero-Point Anti-Grav sphere!)
    mb = MeshBuilder()
    mb.tapered_cyl(0.0, 0.0, 0.0, 0.32, 1.15, 1.02, STEEL_DARK, segs=12)
    for rx in (-0.85, 0.85):
        mb.rod((rx, 0.0, 0.30), (rx, 0.0, 1.65), 0.10, STEEL_GREY, 7)
    mb.torus_ring(0.0, 0.0, 1.45, 0.85, 0.08, HAZARD_YEL, maj=16, min_s=5)
    mb.torus_ring(0.0, 0.0, 1.45, 0.65, 0.07, GLOW_CYAN, maj=16, min_s=5, tilt_z=radians(60))
    mb.oval(0.0, 0.0, 1.45, 0.34, 0.34, 0.34, GLOW_VIOLET, n=10, m=5)
    objs.append(mb.build_mesh("Prop_GravityReactorCore", coll))

    # 8) Prop_RecoveredUFO_Disk (Compact Scout Saucer on tripod landing legs)
    mb = MeshBuilder()
    for a in (0.0, tau / 3, 2 * tau / 3):
        mb.rod((0.95 * cos(a), 0.95 * sin(a), 0.0), (0.65 * cos(a), 0.65 * sin(a), 0.72), 0.06, STEEL_DARK, 6)
    mb.oval(0.0, 0.0, 0.85, 1.55, 1.55, 0.32, UFO_CHROME, n=16, m=5)
    mb.oval(0.0, 0.0, 1.12, 0.62, 0.62, 0.34, STEEL_DARK, n=12, m=4)
    mb.tapered_cyl(0.0, 0.0, 0.52, 0.64, 0.75, 0.85, GLOW_CYAN, segs=12)
    objs.append(mb.build_mesh("Prop_RecoveredUFO_Disk", coll))

    # 9) Prop_TR3B_BlackTriangle (Stealth Astra Triangle on cradle w/ 3 corner cyan drives)
    mb = MeshBuilder()
    mb.box(0.0, 0.0, 0.25, 0.85, 1.25, 0.50, HAZARD_YEL)
    mb.wedge_prism(0.0, 0.0, 0.68, 1.55, 1.65, 0.26, STEALTH_BLK)
    mb.oval(0.0, 0.0, 0.85, 0.38, 0.38, 0.16, GLOW_CYAN, n=10, m=4)
    for gx, gy in [(0.0, 1.45), (-1.25, -0.85), (1.25, -0.85)]:
        mb.oval(gx, gy, 0.52, 0.20, 0.20, 0.10, GLOW_CYAN, n=8, m=3)
    objs.append(mb.build_mesh("Prop_TR3B_BlackTriangle", coll))

    # 10) Prop_PrototypeExoMech (Armored Heavy Exo-Suit inside yellow charging gantry)
    mb = MeshBuilder()
    mb.box(0.0, 0.0, 0.12, 1.85, 1.85, 0.24, HAZARD_YEL)
    for ax in (-0.78, 0.78):
        mb.rod((ax, -0.68, 0.24), (ax, -0.68, 2.35), 0.08, HAZARD_YEL, 6)
    mb.rod((-0.78, -0.68, 2.35), (0.78, -0.68, 2.35), 0.08, HAZARD_YEL, 6)
    for lx in (-0.28, 0.28):
        mb.box(lx, 0.0, 0.72, 0.30, 0.38, 0.95, MECH_OLIVE)
    mb.box(0.0, 0.0, 1.52, 0.95, 0.65, 0.78, MECH_OLIVE)
    mb.box(0.0, 0.34, 1.68, 0.52, 0.12, 0.22, GLOW_AMBER)
    objs.append(mb.build_mesh("Prop_PrototypeExoMech", coll))

    # 11) Prop_PlasmaWeaponRack (High-security armory rack w/ Railgun & Plasma Rifle)
    mb = MeshBuilder()
    mb.box(0.0, -0.15, 1.05, 1.85, 0.32, 2.10, STEEL_DARK)
    mb.box(0.0, 0.15, 0.22, 1.85, 0.62, 0.44, STEEL_GREY)
    for wz, gc in [(0.88, GLOW_CYAN), (1.52, GLOW_BLUE)]:
        mb.box(0.0, 0.06, wz, 1.35, 0.14, 0.22, STEALTH_BLK)
        mb.box(0.18, 0.14, wz + 0.04, 0.72, 0.06, 0.08, gc)
    objs.append(mb.build_mesh("Prop_PlasmaWeaponRack", coll))

    # 12) Prop_ContainmentArtifactCase (Reinforced glass & lead case containing Glowing Green Meteorite Crystal!)
    mb = MeshBuilder()
    mb.box(0.0, 0.0, 0.45, 1.35, 1.35, 0.90, STEEL_DARK)
    for k in range(4):
        a = k * tau / 4 + pi * 0.25
        mb.rod((0.55 * cos(a), 0.55 * sin(a), 0.90), (0.55 * cos(a), 0.55 * sin(a), 1.95), 0.05, HAZARD_YEL, 6)
    mb.box(0.0, 0.0, 2.02, 1.15, 1.15, 0.16, STEEL_DARK)
    mb.tapered_cyl(0.0, 0.0, 0.90, 1.12, 0.28, 0.18, STEEL_GREY, segs=8)
    mb.oval(0.0, 0.0, 1.42, 0.26, 0.22, 0.38, CRYSTAL_GREEN, n=6, m=3)
    objs.append(mb.build_mesh("Prop_ContainmentArtifactCase", coll))

    # Arrange 12 props into 2 clean showcase rows (6 per row)
    for idx, ob in enumerate(objs):
        row = idx // 6
        col = idx % 6
        ob.location = (-8.75 + col * 3.5, 2.8 - row * 4.8, 0.0)
    return objs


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
                mat = bpy.data.materials.new(f"A51Prop_Mat_{len(mats)}")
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
    coll = bpy.data.collections.new("Area51Props")
    bpy.context.scene.collection.children.link(coll)

    objs = build_all_props(coll)
    apply_preview_materials(objs, emissive_hexes=(GLOW_CYAN, GLOW_VIOLET, GLOW_LIME, GLOW_AMBER, GLOW_BLUE, CRYSTAL_GREEN))

    bpy.ops.export_scene.gltf(
        filepath=str(OUT_DIR / "Area51_ScienceAndAlienProps.glb"),
        export_format='GLB',
        export_apply=True,
        export_attributes=True,
    )
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_DIR / "Area51_ScienceAndAlienProps.blend"))
    print("Saved Area51_ScienceAndAlienProps.blend and .glb cleanly.")


if __name__ == "__main__":
    main()
