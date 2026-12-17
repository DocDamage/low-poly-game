"""
WorldBuilder Asset Generator: The Meadows Music Theatre Interior & Facility Modules
Human-scale cutaway rooms and venue modules built from Hartford amphitheater interior architecture:
  Row 1 (Interior Hospitality & Production):
    1. Interior_VIPClubLounge      - Private bar, granite top, leather sofa/armchairs, live stage TV
    2. Interior_MainLobbyConcourse - Brick & steel concourse hall, ticket windows, merch counter, Cash/Card kiosk
    3. Interior_FOH_MixBooth       - Railed FOH audio/lighting compound w/ dual consoles, rack & stools
    4. Module_StageProsceniumRig   - Timber stage bay, truss rig, wash lights, PA line array, wedges & mic
  Row 2 (Seating Tiers & Site Concourse Modules):
    5. Module_VIPBoxLoge           - Elevated burgundy/gold VIP box suite w/ drink table & limestone parapet
    6. Module_UpperPavilionBay     - Raked Sec 500/600/700 tiers, steel support column & open-web roof truss
    7. Module_RedRoofPlazaBooth    - Signature brick + bright red pitched roof plaza concession stand
    8. Module_LawnConcessionKiosk  - White peaked lawn drink kiosk + blue water refill station
"""
from math import cos, sin, pi, tau, radians
from pathlib import Path
import bpy
import bmesh
from mathutils import Vector, Euler

OUT_DIR = Path(r"f:\dev\lowpoly world\WorldBuilder\tools\blender\MeadowsMusicTheatre")

CONCRETE = "cfd6dc"
CONCRETE_DARK = "7f8b96"
COLONNADE_TAN = "ddd0bd"
BRICK_RED = "9a3b2e"
ROOF_RED = "c8392b"
ROOF_WHITE = "edf2f7"
TENT_WHITE = "f5f7fa"
STEEL_TRUSS = "637383"
STEEL_DARK = "374352"
STAGE_TIMBER = "22262d"
SEAT_LOWER = "c74036"
SEAT_UPPER = "496885"
VIP_GOLD = "f0b938"
ADA_CYAN = "3fc2e6"
WOOD_DARK = "5a3b2a"
WOOD_WARM = "7e5238"
LEATHER_DARK = "3a251e"
GRANITE_TOP = "b8c0c8"
GRASS_LAWN = "479d58"

SCREEN_GLOW = "64dcff"
LIGHT_PINK = "ff5ed2"
LIGHT_AMBER = "ffae38"
LIGHT_CYAN = "4ef0ff"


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
        offset = len(self.verts)
        for p in corners:
            self.verts.append(tuple(c_vec + rot @ p))
        self.faces.extend([
            (offset + 3, offset + 2, offset + 1, offset + 0),
            (offset + 4, offset + 5, offset + 6, offset + 7),
            (offset + 0, offset + 1, offset + 5, offset + 4),
            (offset + 1, offset + 2, offset + 6, offset + 5),
            (offset + 2, offset + 3, offset + 7, offset + 6),
            (offset + 3, offset + 0, offset + 4, offset + 7),
        ])
        self.colors.extend([col] * 6)

    def gable_roof(self, cx, cy, z_eave, sx, sy, h_peak, col, along_x=True):
        hx, hy = sx * 0.5, sy * 0.5
        rx, ry = (hx * 0.65, 0.0) if along_x else (0.0, hy * 0.65)
        pts = [
            (cx - hx, cy - hy, z_eave), (cx + hx, cy - hy, z_eave),
            (cx + hx, cy + hy, z_eave), (cx - hx, cy + hy, z_eave),
            (cx - rx, cy - ry, z_eave + h_peak), (cx + rx, cy + ry, z_eave + h_peak),
        ]
        off = len(self.verts)
        self.verts.extend(pts)
        self.faces.extend([
            (off + 3, off + 2, off + 1, off + 0),
            (off + 0, off + 1, off + 5, off + 4),
            (off + 2, off + 3, off + 4, off + 5),
            (off + 1, off + 2, off + 5),
            (off + 3, off + 0, off + 4),
        ])
        self.colors.extend([col] * 5)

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
        for center in (va, vb):
            for i in range(segs):
                th = tau * i / segs
                pts.append(tuple(center + (u * cos(th) + v * sin(th)) * radius))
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
        c_vec = Vector((cx, cy, cz))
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

    def chair(self, cx, cy, z_floor, col, dir_y=-1.0):
        """Low-poly stadium/lounge chair grounded at z_floor."""
        self.box(cx, cy, z_floor + 0.16, 0.44, 0.08, 0.32, STEEL_DARK)
        self.box(cx, cy, z_floor + 0.34, 0.48, 0.44, 0.08, col)
        self.box(cx, cy - dir_y * 0.19, z_floor + 0.56, 0.48, 0.09, 0.44, col)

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


def build_all_modules(coll):
    objs = []

    # 1) Interior_VIPClubLounge (Cutaway front toward +Y!)
    mb = MeshBuilder()
    mb.box(0.0, 0.0, 0.08, 4.4, 3.4, 0.16, WOOD_WARM)          # Rustic wood lounge floor
    mb.box(0.0, -1.58, 1.35, 4.4, 0.24, 2.5, WOOD_DARK)         # Back wood wall
    mb.box(-2.08, 0.0, 1.35, 0.24, 3.4, 2.5, WOOD_DARK)         # Left wall
    # Private Full-Service Bar (left-rear) w/ granite counter + backlit bottle rack + 3 barstools
    mb.box(-0.75, -0.85, 0.58, 2.2, 0.65, 0.84, WOOD_DARK)
    mb.box(-0.75, -0.85, 1.03, 2.35, 0.75, 0.08, GRANITE_TOP)
    mb.box(-0.75, -1.40, 1.48, 2.1, 0.18, 0.75, STEEL_DARK)     # Back bar shelves
    for bx in (-1.35, -0.75, -0.15):
        mb.rod((bx, -0.25, 0.16), (bx, -0.25, 0.68), 0.05, STEEL_DARK, 7)
        mb.oval(bx, -0.25, 0.72, 0.18, 0.18, 0.05, LEATHER_DARK, n=8, m=3)
    # Leather sofa & high-top cocktail table (right half) + Live Stage Monitor TV
    mb.box(1.15, -0.85, 0.42, 1.45, 0.72, 0.52, LEATHER_DARK)   # Lounge couch
    mb.box(1.15, -1.12, 0.75, 1.45, 0.18, 0.48, LEATHER_DARK)
    mb.rod((1.15, 0.35, 0.16), (1.15, 0.35, 0.96), 0.045, STEEL_DARK, 7)
    mb.oval(1.15, 0.35, 0.98, 0.42, 0.42, 0.04, GRANITE_TOP, n=10, m=3)
    mb.box(1.15, -1.42, 1.85, 1.35, 0.08, 0.78, STEEL_DARK)     # Stage TV frame
    mb.box(1.15, -1.36, 1.85, 1.22, 0.04, 0.66, SCREEN_GLOW)    # Live show screen
    objs.append(("Interior_VIPClubLounge", mb.build_mesh("Interior_VIPClubLounge", coll)))

    # 2) Interior_MainLobbyConcourse (Brick + exposed steel I-beams + Ticket windows + Merch + Cash/Card)
    mb = MeshBuilder()
    mb.box(0.0, 0.0, 0.08, 4.4, 3.2, 0.16, CONCRETE_DARK)
    mb.box(0.0, -1.48, 1.45, 4.4, 0.24, 2.75, BRICK_RED)        # Masonry brick rear wall
    for bx in (-1.8, 0.0, 1.8):
        mb.rod((bx, -1.32, 0.16), (bx, -1.32, 2.75), 0.09, STEEL_TRUSS, 6)  # Steel columns
        mb.rod((bx, 1.32, 0.16), (bx, 1.32, 2.75), 0.09, STEEL_TRUSS, 6)
        mb.rod((bx, -1.32, 2.75), (bx, 1.32, 2.75), 0.09, STEEL_TRUSS, 6)  # Overhead beam
    # Ticketing & Guest Services Desk + Illuminated Header
    mb.box(-0.75, -0.75, 0.58, 2.2, 0.68, 0.85, COLONNADE_TAN)
    mb.box(-0.75, -0.75, 1.04, 2.3, 0.74, 0.08, CONCRETE)
    mb.box(-0.75, -1.32, 2.05, 2.2, 0.12, 0.42, SCREEN_GLOW)    # Illuminated Box Office Header
    # Merchandise Counter & folded Tees + Cash/Card Kiosk (right)
    mb.box(1.35, -0.65, 0.65, 1.35, 0.60, 0.98, WOOD_DARK)
    for mx, mc in [(1.05, SEAT_LOWER), (1.35, SEAT_UPPER), (1.65, VIP_GOLD)]:
        mb.box(mx, -0.62, 1.24, 0.24, 0.28, 0.12, mc)           # Folded tour merch stacks
    mb.box(1.55, 0.65, 0.78, 0.62, 0.55, 1.25, STEEL_DARK)      # Cash-to-Card Exchange Kiosk
    mb.box(1.55, 0.94, 0.96, 0.42, 0.05, 0.34, SCREEN_GLOW)
    objs.append(("Interior_MainLobbyConcourse", mb.build_mesh("Interior_MainLobbyConcourse", coll)))

    # 3) Interior_FOH_MixBooth (Dead-center Sound & Lighting Compound behind Sec 200)
    mb = MeshBuilder()
    mb.box(0.0, 0.0, 0.10, 3.6, 2.4, 0.20, CONCRETE_DARK)
    # Perimeter barrier rails (left, right, back, open-front view or low rail on front)
    for rx, ry, sx, sy in [(0.0, 1.12, 3.5, 0.10), (-1.72, 0.0, 0.10, 2.3), (1.72, 0.0, 0.10, 2.3)]:
        mb.box(rx, ry, 0.62, sx, sy, 0.88, STEEL_DARK)
    # Main Avid/DiGiCo Audio Console Desk + Dual Glowing Meters + Light Desk
    mb.box(-0.55, 0.15, 0.56, 1.85, 0.82, 0.72, WOOD_DARK)
    mb.box(-0.55, 0.15, 0.96, 1.92, 0.88, 0.12, STAGE_TIMBER, tilt_x=radians(-12))
    mb.box(-0.55, 0.42, 1.18, 1.65, 0.08, 0.28, SCREEN_GLOW)    # Audio Meter Bridge
    mb.box(1.05, 0.15, 0.56, 0.95, 0.76, 0.72, STEEL_DARK)      # Lighting Desk + Touchscreens
    mb.box(1.05, 0.36, 1.12, 0.82, 0.08, 0.26, LIGHT_PINK)
    # Sidecar DSP Rack + Two Engineer Stools
    mb.box(-1.35, -0.55, 0.68, 0.55, 0.55, 0.95, STEEL_DARK)
    for sx in (-0.55, 1.05):
        mb.rod((sx, -0.58, 0.20), (sx, -0.58, 0.72), 0.05, STEEL_DARK, 7)
        mb.oval(sx, -0.58, 0.76, 0.20, 0.20, 0.05, LEATHER_DARK, n=8, m=3)
    objs.append(("Interior_FOH_MixBooth", mb.build_mesh("Interior_FOH_MixBooth", coll)))

    # 4) Module_StageProsceniumRig (Timber deck, truss bay, moving lights, PA line array, wedges & mic)
    mb = MeshBuilder()
    mb.box(0.0, 0.0, 0.22, 4.2, 3.0, 0.44, STAGE_TIMBER)        # Heavy matte timber stage bay
    for px in (-1.85, 1.85):
        mb.rod((px, -1.25, 0.44), (px, -1.25, 3.25), 0.10, STEEL_TRUSS, 6)
        mb.rod((px, 1.25, 0.44), (px, 1.25, 3.25), 0.10, STEEL_TRUSS, 6)
        mb.rod((px, -1.25, 3.25), (px, 1.25, 3.25), 0.10, STEEL_TRUSS, 6)
    mb.box(0.0, 0.45, 3.25, 3.9, 0.35, 0.35, STEEL_TRUSS)       # Overhead lighting box truss
    for lx, lc in [(-1.2, LIGHT_PINK), (-0.4, LIGHT_CYAN), (0.4, LIGHT_AMBER), (1.2, LIGHT_PINK)]:
        mb.oval(lx, 0.45, 2.92, 0.14, 0.14, 0.16, lc, n=8, m=4)  # Automated wash fixtures
    # Flown Line-Array Speaker Cluster (left) + Stage Monitor Wedges + Vocal Mic Stand
    mb.box(-1.65, 1.10, 2.15, 0.48, 0.42, 1.15, STAGE_TIMBER)   # PA hang
    for wx in (-0.75, 0.75):
        mb.box(wx, 1.05, 0.56, 0.55, 0.38, 0.22, STEEL_DARK, tilt_x=radians(28))
    mb.rod((0.0, 0.85, 0.44), (0.0, 0.85, 1.72), 0.03, STEEL_TRUSS, 6)
    mb.oval(0.0, 0.88, 1.76, 0.06, 0.09, 0.06, CONCRETE, n=6, m=3)
    objs.append(("Module_StageProsceniumRig", mb.build_mesh("Module_StageProsceniumRig", coll)))

    # 5) Module_VIPBoxLoge (Elevated limestone/brick box pod + burgundy/gold chairs + cupholder table)
    mb = MeshBuilder()
    mb.box(0.0, 0.0, 0.28, 3.4, 2.4, 0.56, CONCRETE_DARK)       # Riser box platform
    mb.box(0.0, 1.12, 0.78, 3.4, 0.18, 0.48, COLONNADE_TAN)     # Limestone front parapet
    for px in (-1.62, 1.62):
        mb.box(px, 0.0, 0.82, 0.14, 2.2, 0.55, BRICK_RED)       # Side box dividers
    for cx in (-1.05, -0.35, 0.35, 1.05):
        mb.chair(cx, -0.35, 0.56, VIP_GOLD, dir_y=1.0)          # Gold/amber padded VIP chairs
    for tx in (-0.70, 0.70):
        mb.rod((tx, 0.42, 0.56), (tx, 0.42, 0.96), 0.035, STEEL_DARK, 6)
        mb.oval(tx, 0.42, 0.98, 0.24, 0.24, 0.03, WOOD_WARM, n=8, m=3)
    objs.append(("Module_VIPBoxLoge", mb.build_mesh("Module_VIPBoxLoge", coll)))

    # 6) Module_UpperPavilionBay (Signature Sec 500/600/700 tiered seats + Roof Support Column + Steel Truss!)
    mb = MeshBuilder()
    for step in range(3):
        mb.box(0.0, 0.95 - step * 0.92, 0.16 + step * 0.18, 3.6, 0.92, 0.32 + step * 0.36, CONCRETE)
        for cx in (-1.15, -0.40, 0.40, 1.15):
            mb.chair(cx, 0.95 - step * 0.92, 0.32 + step * 0.36, SEAT_UPPER, dir_y=1.0)
    # Iconic Rear Pavilion Structural Steel Column rising from middle row up to arched Steel Roof Truss!
    mb.rod((0.0, -0.05, 0.68), (0.0, -0.05, 3.45), 0.14, STEEL_TRUSS, 8)
    mb.rod((0.0, -1.65, 3.25), (0.0, 1.65, 3.75), 0.12, STEEL_TRUSS, 6)   # Upper truss chord
    mb.rod((0.0, -1.65, 2.75), (0.0, 1.65, 3.25), 0.09, STEEL_DARK, 6)    # Lower truss chord
    mb.rod((0.0, -1.45, 2.78), (0.0, 0.0, 3.48), 0.07, STEEL_TRUSS, 5)
    mb.rod((0.0, 0.0, 3.48), (0.0, 1.45, 3.28), 0.07, STEEL_TRUSS, 5)
    mb.box(0.0, 0.0, 3.62, 3.6, 3.4, 0.14, ROOF_WHITE, tilt_x=radians(8.5))  # White metal canopy roof!
    objs.append(("Module_UpperPavilionBay", mb.build_mesh("Module_UpperPavilionBay", coll)))

    # 7) Module_RedRoofPlazaBooth (Main Plaza signature red-hip-roof brick concession pavilion)
    mb = MeshBuilder()
    mb.box(0.0, 0.0, 0.08, 3.4, 2.8, 0.16, CONCRETE_DARK)
    mb.box(0.0, 0.0, 1.05, 2.6, 1.85, 1.80, BRICK_RED)
    mb.box(0.0, 0.96, 0.96, 1.95, 0.16, 0.10, CONCRETE)         # Serving ledge
    mb.box(0.0, 0.96, 1.55, 1.85, 0.10, 0.45, STAGE_TIMBER)     # Digital menu awning
    mb.gable_roof(0.0, 0.0, 1.95, 2.95, 2.20, 0.95, ROOF_RED, along_x=True)
    objs.append(("Module_RedRoofPlazaBooth", mb.build_mesh("Module_RedRoofPlazaBooth", coll)))

    # 8) Module_LawnConcessionKiosk (Crest white peaked concession booth + Blue Water Refill Station)
    mb = MeshBuilder()
    mb.box(0.0, 0.0, 0.08, 3.4, 2.6, 0.16, GRASS_LAWN)
    mb.box(-0.35, 0.0, 0.56, 2.1, 1.35, 0.85, CONCRETE)         # White kiosk counter
    for cx in (-1.25, 0.55):
        mb.rod((cx, -0.55, 0.95), (cx, -0.55, 1.85), 0.06, STEEL_TRUSS, 6)
        mb.rod((cx, 0.55, 0.95), (cx, 0.55, 1.85), 0.06, STEEL_TRUSS, 6)
    mb.gable_roof(-0.35, 0.0, 1.85, 2.35, 1.55, 0.72, TENT_WHITE, along_x=True)
    # Blue Water Refill Station alongside kiosk!
    mb.box(1.18, 0.15, 0.72, 0.52, 0.46, 1.15, ADA_CYAN)
    mb.box(1.18, 0.40, 0.86, 0.34, 0.08, 0.38, STEEL_DARK)
    objs.append(("Module_LawnConcessionKiosk", mb.build_mesh("Module_LawnConcessionKiosk", coll)))

    # Arrange 8 modules into 2 spacious human-scale showcase rows (4 per row)
    for idx, (_, ob) in enumerate(objs):
        row = idx // 4
        col = idx % 4
        ob.location = (-8.25 + col * 5.5, 3.2 - row * 6.4, 0.0)
    return [ob for _, ob in objs]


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
                mat = bpy.data.materials.new(f"MeadowsInt_Mat_{len(mats)}")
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
    coll = bpy.data.collections.new("MeadowsInteriors")
    bpy.context.scene.collection.children.link(coll)

    objs = build_all_modules(coll)
    apply_preview_materials(objs, emissive_hexes=(SCREEN_GLOW, LIGHT_PINK, LIGHT_AMBER, LIGHT_CYAN))

    bpy.ops.export_scene.gltf(
        filepath=str(OUT_DIR / "MeadowsMusicTheatre_Interiors_Props.glb"),
        export_format='GLB',
        export_apply=True,
        export_attributes=True,
    )
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_DIR / "MeadowsMusicTheatre_Interiors_Props.blend"))
    print("Saved MeadowsMusicTheatre_Interiors_Props.blend and .glb cleanly.")


if __name__ == "__main__":
    main()
