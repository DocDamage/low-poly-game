"""
WorldBuilder Asset Generator: NASA Launch Control Center Interiors & Ground Support Kit
8 human-scale interior rooms, spacecraft hardware, & pad ground support props:
  Row 1 (Interiors & Spacecraft):
    1. Interior_FiringRoom1_Control     - Tiered Young-Crippen Firing Room 1 w/ Launch Director console, LCS stations & clock wall
    2. Interior_VAB_HighBay_Platform    - VAB vertical truss bay, orange work platform ring & yellow bridge crane
    3. Interior_CrewSuitingAndWhiteRoom - Cleanroom suit-up bay, orange Artemis suits & Pad White Room hatch collar
    4. Payload_OrionServiceAndSolar     - Orion Crew Module + European Service Module w/ 4 deployed X-wing solar arrays
  Row 2 (Ground Support Hardware):
    5. GS_LiquidCryoStorageFarm         - Braced LH2 cryo sphere + LOX tank + insulated transfer manifold
    6. GS_SoundSuppressionWaterSkid     - Deluge manifold pump skid & suppression nozzle ring
    7. GS_CountdownClock_Monument       - Press-site glowing T-Minus Countdown Clock + US/NASA flagpoles
    8. GS_AstroVan_CrewTransport        - Classic silver/white NASA Astronaut Crew Transport Van
"""
from math import cos, sin, pi, tau, radians
from pathlib import Path
import bpy
import bmesh
from mathutils import Vector, Euler

OUT_DIR = Path(r"f:\dev\lowpoly world\WorldBuilder\tools\blender\NASASpaceCenter")

CONCRETE = "cfd6dc"
CONCRETE_DARK = "6e7782"
VAB_WHITE = "e8edf2"
VAB_DARK = "2b333d"
STEEL_GREY = "586675"
STEEL_DARK = "323d4a"
STEEL_LIGHT = "8b97a4"
NASA_BLUE = "1c4da1"
NASA_RED = "cf2f29"
NASA_ORANGE = "eb681e"
CRANE_YELLOW = "eab824"
SOLAR_BLUE = "22468a"
GOLD_FOIL = "e0ae2b"
SUIT_ORANGE = "f26619"
SILVER_VAN = "d7dee6"
GLASS_DARK = "36587a"
RUBBER_TIRE = "1c1f24"

SCREEN_GLOW = "5ed4ff"
CLOCK_GLOW = "ff9e2c"
STATUS_GREEN = "44e67a"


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

    # 1) Interior_FiringRoom1_Control (Tiered consoles + Trajectory wall screen + T-Minus clock)
    mb = MeshBuilder()
    mb.box(0.0, 0.0, 0.08, 4.6, 3.6, 0.16, CONCRETE_DARK)
    mb.box(0.0, -1.68, 1.45, 4.6, 0.24, 2.75, CONCRETE)           # Back Firing Room status wall
    mb.box(-2.18, 0.0, 1.45, 0.24, 3.6, 2.75, STEEL_DARK)
    # Huge Trajectory Screen + T-Minus Clock + Go/No-Go Matrix on back wall
    mb.box(-0.75, -1.52, 1.85, 2.1, 0.10, 1.15, SCREEN_GLOW)
    mb.box(1.15, -1.52, 2.10, 1.35, 0.10, 0.45, CLOCK_GLOW)
    mb.box(1.15, -1.52, 1.48, 1.35, 0.10, 0.55, STATUS_GREEN)
    # Tiered LCS Console Rows (front lower tier + raised Launch Director rear tier!)
    mb.box(0.0, 0.95, 0.48, 3.8, 0.72, 0.65, STEEL_DARK)         # Front specialist tier
    for mx in (-1.3, -0.45, 0.45, 1.3):
        mb.box(mx, 0.95, 0.98, 0.52, 0.06, 0.34, SCREEN_GLOW, tilt_x=radians(12))
    mb.box(0.0, -0.35, 0.25, 4.0, 1.15, 0.20, CONCRETE)           # Upper Launch Director podium!
    mb.box(0.0, -0.15, 0.68, 2.8, 0.65, 0.65, VAB_DARK)           # Director Console
    for mx in (-0.85, 0.0, 0.85):
        mb.box(mx, -0.15, 1.15, 0.55, 0.06, 0.34, SCREEN_GLOW, tilt_x=radians(12))
    objs.append(mb.build_mesh("Interior_FiringRoom1_Control", coll))

    # 2) Interior_VAB_HighBay_Platform (Truss bay, orange work platforms & yellow hoist crane)
    mb = MeshBuilder()
    mb.box(0.0, 0.0, 0.08, 4.4, 3.4, 0.16, CONCRETE_DARK)
    mb.box(0.0, -1.58, 1.68, 4.4, 0.24, 3.2, VAB_WHITE)
    for rx in (-1.95, 0.0, 1.95):
        mb.rod((rx, -1.42, 0.16), (rx, -1.42, 3.25), 0.10, STEEL_GREY, 6)
        mb.rod((rx, 1.42, 0.16), (rx, 1.42, 3.25), 0.10, STEEL_GREY, 6)
        mb.rod((rx, -1.42, 3.25), (rx, 1.42, 3.25), 0.10, STEEL_GREY, 6)
    mb.box(0.0, 0.25, 3.15, 4.2, 0.55, 0.38, CRANE_YELLOW)       # Yellow VAB Bridge Crane!
    mb.rod((0.0, 0.25, 2.95), (0.0, 0.25, 2.15), 0.04, STEEL_DARK, 6)
    mb.box(0.0, 0.25, 2.05, 0.45, 0.45, 0.22, CRANE_YELLOW)       # Crane hook block
    # Retracted Orange Maintenance Platforms flanking rocket stack slot
    for pz in (0.95, 1.85):
        mb.box(-1.05, -0.35, pz, 1.45, 1.4, 0.18, NASA_ORANGE)
        mb.box(1.05, -0.35, pz, 1.45, 1.4, 0.18, NASA_ORANGE)
    objs.append(mb.build_mesh("Interior_VAB_HighBay_Platform", coll))

    # 3) Interior_CrewSuitingAndWhiteRoom (Artemis survival suits + White Room docked hatch)
    mb = MeshBuilder()
    mb.box(0.0, 0.0, 0.08, 4.4, 3.4, 0.16, VAB_WHITE)
    mb.box(0.0, -1.58, 1.38, 4.4, 0.24, 2.6, VAB_WHITE)          # Cleanroom back wall
    mb.box(-2.08, 0.0, 1.38, 0.24, 3.4, 2.6, VAB_WHITE)
    # 2 Bright Orange Artemis Orion Survival Suits racked inside cleanroom alcoves!
    for sx in (-1.25, -0.35):
        mb.box(sx, -1.25, 1.15, 0.68, 0.45, 1.95, STEEL_LIGHT)
        mb.oval(sx, -1.10, 1.25, 0.22, 0.14, 0.42, SUIT_ORANGE, n=8, m=4)
        mb.oval(sx, -1.10, 1.78, 0.14, 0.14, 0.14, VAB_WHITE, n=8, m=4)  # Helmet
    mb.box(-0.80, -0.25, 0.36, 1.55, 0.55, 0.40, NASA_BLUE)      # Crew Suit-up Bench
    # White Room Pad Hatch Tunnel Collar (right side leading to spacecraft hatch!)
    mb.tapered_cyl(1.15, 0.15, 0.16, 1.85, 0.92, 0.92, VAB_WHITE, segs=12)
    mb.box(1.15, 0.98, 1.05, 0.95, 0.24, 1.35, NASA_RED)         # Hatched capsule seal cushion
    objs.append(mb.build_mesh("Interior_CrewSuitingAndWhiteRoom", coll))

    # 4) Payload_OrionServiceAndSolar (Orion Capsule + ESM + 4 X-wing Solar Arrays on dolly!)
    mb = MeshBuilder()
    mb.box(0.0, 0.0, 0.22, 2.6, 2.6, 0.28, STEEL_DARK)           # Cleanroom integration dolly
    mb.tapered_cyl(0.0, 0.0, 0.36, 1.15, 0.65, 0.65, VAB_WHITE, segs=12)  # European Service Module
    mb.tapered_cyl(0.0, 0.0, 1.15, 1.88, 0.78, 0.28, SILVER_VAN, segs=12) # Orion Crew Capsule
    mb.tapered_cyl(0.0, 0.0, 1.88, 2.15, 0.28, 0.12, NASA_ORANGE, segs=10)
    # 4 Fold-out X-Wing Solar Array Wings anchored firmly into ESM struts!
    for i in range(4):
        a = i * tau / 4 + pi * 0.25
        dx, dy = cos(a), sin(a)
        mb.rod((dx * 0.55, dy * 0.55, 0.78), (dx * 1.65, dy * 1.65, 0.78), 0.06, STEEL_GREY, 6)
        mb.box(dx * 1.55, dy * 1.55, 0.78, 1.45, 0.52, 0.06, SOLAR_BLUE, tilt_z=a)
    objs.append(mb.build_mesh("Payload_OrionServiceAndSolar", coll))

    # 5) GS_LiquidCryoStorageFarm (LH2 White Sphere + LOX horizontal bullet + pipe manifold)
    mb = MeshBuilder()
    mb.box(0.0, 0.0, 0.10, 4.4, 3.0, 0.20, CONCRETE_DARK)
    # Left: Braced LH2 Sphere on 4 legs
    for k in range(4):
        a = k * tau / 4 + pi * 0.25
        mb.rod((-1.05 + 0.72 * cos(a), 0.72 * sin(a), 0.20), (-1.05 + 0.55 * cos(a), 0.55 * sin(a), 1.45), 0.07, STEEL_GREY, 6)
    mb.oval(-1.05, 0.0, 1.45, 0.98, 0.98, 0.98, CRANE_YELLOW if False else VAB_WHITE, n=12, m=6)
    # Right: LOX Horizontal Storage Tank on twin concrete saddles + Manifold pipes
    for sx in (0.65, 1.55):
        mb.box(sx, 0.0, 0.42, 0.28, 0.95, 0.48, CONCRETE)
    mb.box(1.10, 0.0, 0.95, 1.45, 0.78, 0.78, VAB_WHITE)
    mb.rod((-0.25, 0.0, 0.55), (0.65, 0.0, 0.55), 0.08, STEEL_LIGHT, 7)
    objs.append(mb.build_mesh("GS_LiquidCryoStorageFarm", coll))

    # 6) GS_SoundSuppressionWaterSkid (Pump house + twin deluge pipe manifold + nozzle ring)
    mb = MeshBuilder()
    mb.box(0.0, 0.0, 0.12, 3.6, 2.6, 0.24, CONCRETE_DARK)
    mb.box(-0.75, 0.0, 0.75, 1.35, 1.55, 1.05, STEEL_GREY)       # Pump enclosure
    for px in (0.35, 0.95):
        mb.rod((px, -0.55, 0.24), (px, -0.55, 1.35), 0.12, NASA_RED, 8)
        mb.rod((px, -0.55, 1.35), (px, 0.85, 1.35), 0.12, NASA_RED, 8)
        mb.rod((px, 0.85, 1.35), (px, 0.85, 0.24), 0.12, STEEL_LIGHT, 8)
    objs.append(mb.build_mesh("GS_SoundSuppressionWaterSkid", coll))

    # 7) GS_CountdownClock_Monument (Iconic digital T-Minus display + twin flagpoles)
    mb = MeshBuilder()
    mb.box(0.0, 0.0, 0.14, 4.0, 2.2, 0.28, "4a7c4e")
    mb.box(0.0, 0.0, 1.35, 3.2, 0.42, 1.75, CONCRETE)
    mb.box(0.0, 0.22, 1.48, 2.75, 0.08, 0.72, VAB_DARK)
    mb.box(0.0, 0.25, 1.48, 2.35, 0.06, 0.46, CLOCK_GLOW)
    for fx, fc in [(-1.55, NASA_RED), (1.55, NASA_BLUE)]:
        mb.rod((fx, -0.45, 0.28), (fx, -0.45, 3.25), 0.045, VAB_WHITE, 6)
        mb.box(fx + 0.36, -0.45, 2.95, 0.68, 0.04, 0.42, fc)
    objs.append(mb.build_mesh("GS_CountdownClock_Monument", coll))

    # 8) GS_AstroVan_CrewTransport (Classic NASA silver/white Astrovan carrying astronauts to pad!)
    mb = MeshBuilder()
    mb.box(0.0, 0.0, 0.06, 4.2, 2.6, 0.12, VAB_DARK)
    mb.box(0.0, 0.0, 0.85, 3.35, 1.42, 1.15, SILVER_VAN)
    mb.box(0.0, 0.0, 0.75, 3.40, 1.46, 0.22, NASA_BLUE)         # Iconic blue NASA stripe!
    mb.box(-1.35, 0.0, 1.05, 0.72, 1.36, 0.48, GLASS_DARK)       # Panoramic front windshield
    mb.box(0.35, 0.0, 1.05, 2.15, 1.45, 0.42, GLASS_DARK)        # Side crew windows
    mb.box(0.0, 0.0, 1.50, 0.45, 0.32, 0.16, CLOCK_GLOW)         # Roof warning beacon
    for wx in (-1.05, 1.05):
        for wy in (-0.68, 0.68):
            mb.oval(wx, wy, 0.26, 0.26, 0.12, 0.26, RUBBER_TIRE, n=10, m=4)
    objs.append(mb.build_mesh("GS_AstroVan_CrewTransport", coll))

    # Arrange 8 modules cleanly into 2 showcase rows (4 per row)
    for idx, ob in enumerate(objs):
        row = idx // 4
        col = idx % 4
        ob.location = (-8.55 + col * 5.7, 3.5 - row * 6.6, 0.0)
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
                mat = bpy.data.materials.new(f"NASAProp_Mat_{len(mats)}")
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
    coll = bpy.data.collections.new("NASAPropsAndInteriors")
    bpy.context.scene.collection.children.link(coll)

    objs = build_all_props(coll)
    apply_preview_materials(objs, emissive_hexes=(SCREEN_GLOW, CLOCK_GLOW, STATUS_GREEN))

    bpy.ops.export_scene.gltf(
        filepath=str(OUT_DIR / "NASA_MissionControl_And_Props.glb"),
        export_format='GLB',
        export_apply=True,
        export_attributes=True,
    )
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_DIR / "NASA_MissionControl_And_Props.blend"))
    print("Saved NASA_MissionControl_And_Props.blend and .glb cleanly.")


if __name__ == "__main__":
    main()
