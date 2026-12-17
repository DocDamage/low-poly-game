"""
WorldBuilder Asset Generator: Gillette Stadium Interior Rooms & Field Modules
8 human-scale cutaway interiors & modules built from Foxborough architectural & 2023 renovation study:
  Row 1 (Team & Luxury Hospitality Interiors):
    1. Interior_PatriotsLockerRoom      - Oak ventilated "Longhorn" lockers, digital IDs, benches & hydrotherapy tub
    2. Interior_CelebrationBeerHall     - Central oval sports bar, tap tower, stools & player-tunnel viewing glass
    3. Interior_PutnamClubLounge        - Granite sports bar, leather booths, video wall & red club seat view
    4. Interior_GPAtrium_ClubBridge     - 2023 G-P Atrium steel arches, panoramic glass, Grab-and-Go market & high-tops
  Row 2 (Suites, Field Clubs, Lighthouse & Gridiron):
    5. Interior_LuxurySuite_And_PressBox - Owner suite lounge, wet bar, 4 balcony suite seats & broadcast booth
    6. Interior_OptumFieldLounge        - Field-level end-zone patio bar, cocktail rail & red dasher wall edge
    7. Module_LighthouseBeaconDeck      - 22-story Lighthouse 360 observation gallery, glowing beacon & navy cupola
    8. Module_SidelineAndEndZoneBay     - PATRIOTS navy end-zone turf corner, yellow goalpost, heated bench & coolers
"""
from math import cos, sin, pi, tau, radians
from pathlib import Path
import bpy
import bmesh
from mathutils import Vector, Euler

OUT_DIR = Path(r"f:\dev\lowpoly world\WorldBuilder\tools\blender\GilletteStadium")

TURF_GREEN = "3d8c47"
PATRIOTS_NAVY = "162642"
CLUB_RED = "b82530"
DASHER_RED = "c42832"
LINE_WHITE = "f0f3f7"
BRICK_RED = "8f3c33"
CONCRETE = "cfd6dc"
CONCRETE_DARK = "6e7782"
STEEL_DARK = "323d4a"
STEEL_GREY = "586675"
GLASS_BLUE = "6088a8"
LIGHTHOUSE_WHITE = "f2f4f7"
OAK_WARM = "8a5e3b"
WALNUT_DARK = "4a3122"
LEATHER_NAVY = "1f304d"
GRANITE_TOP = "b8c0c8"
WATER_POOL = "3abce0"
GOAL_YELLOW = "f2c22e"
ORANGE_COOLER = "e86420"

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

    def chair(self, cx, cy, z_floor, col, dir_y=1.0):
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


def build_all_interiors(coll):
    objs = []

    # 1) Interior_PatriotsLockerRoom (Oak & Navy Longhorn Lockers, digital IDs, benches & hydrotherapy tub)
    mb = MeshBuilder()
    mb.box(0.0, 0.0, 0.08, 4.6, 3.6, 0.16, PATRIOTS_NAVY)         # Navy carpeted locker floor
    mb.box(0.0, -1.68, 1.38, 4.6, 0.24, 2.55, WALNUT_DARK)        # Back wall
    mb.box(-2.18, 0.0, 1.38, 0.24, 3.6, 2.55, WALNUT_DARK)        # Left wall
    for lx in (-1.55, -0.80, -0.05, 0.70):
        mb.box(lx, -1.20, 1.15, 0.65, 0.68, 2.0, OAK_WARM)        # Ventilated oak locker stalls
        mb.box(lx, -1.16, 0.42, 0.60, 0.72, 0.12, LEATHER_NAVY)   # Locker bench flap
        mb.box(lx, -0.84, 1.92, 0.48, 0.06, 0.22, SCREEN_GLOW)    # Digital player ID nameplates
    # Hydrotherapy Cold Recovery Alcove (right side)
    mb.box(1.55, -0.25, 0.45, 1.15, 1.65, 0.72, CONCRETE)
    mb.box(1.55, -0.25, 0.78, 0.92, 1.40, 0.10, WATER_POOL)
    # Central Player Rest Island Bench + Overhead Halo Frame anchored on walls
    mb.box(-0.45, 0.55, 0.36, 1.85, 0.58, 0.42, LEATHER_NAVY)
    mb.box(0.0, -1.52, 2.48, 3.4, 0.35, 0.12, RIBBON_RED)         # Patriots wall accent light strip
    objs.append(mb.build_mesh("Interior_PatriotsLockerRoom", coll))

    # 2) Interior_CelebrationBeerHall (Oval bar, tap tower, stools & player-tunnel viewing glass!)
    mb = MeshBuilder()
    mb.box(0.0, 0.0, 0.08, 4.6, 3.6, 0.16, CONCRETE_DARK)
    mb.box(0.0, -1.68, 1.42, 4.6, 0.24, 2.65, BRICK_RED)          # Red brick Celebration Hall back wall
    mb.box(0.0, -1.48, 1.38, 2.4, 0.16, 1.75, GLASS_BLUE)         # Player-Tunnel Glass Viewing Window!
    mb.box(0.0, -1.38, 2.38, 2.6, 0.14, 0.22, RIBBON_RED)         # Illuminated Tunnel Banner
    # Signature 375 sq-ft Central Oval Sports Bar + Tap Tower + Stools
    mb.oval(0.0, 0.15, 0.58, 1.45, 0.88, 0.46, WALNUT_DARK, n=14, m=3)
    mb.oval(0.0, 0.15, 1.05, 1.52, 0.94, 0.06, GRANITE_TOP, n=14, m=3)
    mb.rod((0.0, 0.15, 1.08), (0.0, 0.15, 1.75), 0.12, STEEL_GREY, 8)
    mb.oval(0.0, 0.15, 1.78, 0.65, 0.42, 0.12, PATRIOTS_NAVY, n=12, m=3)
    for sx, sy in [(-1.35, 1.15), (-0.45, 1.25), (0.45, 1.25), (1.35, 1.15)]:
        mb.rod((sx, sy, 0.16), (sx, sy, 0.68), 0.045, STEEL_DARK, 7)
        mb.oval(sx, sy, 0.72, 0.18, 0.18, 0.05, CLUB_RED, n=8, m=3)
    objs.append(mb.build_mesh("Interior_CelebrationBeerHall", coll))

    # 3) Interior_PutnamClubLounge (Multi-story glass lounge overlooking 200-level Red Club Seats!)
    mb = MeshBuilder()
    mb.box(0.0, 0.0, 0.08, 4.6, 3.6, 0.16, OAK_WARM)
    mb.box(0.0, -1.68, 1.45, 4.6, 0.24, 2.75, WALNUT_DARK)        # Back club wall anchoring video TVs!
    mb.box(-2.18, 0.0, 1.45, 0.24, 3.6, 2.75, STEEL_DARK)         # Structural side pier
    # Back Lounge Granite Bar + Twin Live Video Wall TVs
    mb.box(-0.75, -1.15, 0.58, 2.35, 0.68, 0.85, WALNUT_DARK)
    mb.box(-0.75, -1.15, 1.03, 2.45, 0.76, 0.08, GRANITE_TOP)
    for tx in (-1.2, -0.25):
        mb.box(tx, -1.52, 1.95, 0.82, 0.10, 0.48, SCREEN_GLOW)
    # Red-Navy Booth Seating (right lounge side) + Panoramic Front Glass Railing onto Red Club Seats!
    mb.box(1.35, -0.85, 0.44, 1.25, 0.85, 0.55, CLUB_RED)
    mb.box(1.35, -1.22, 0.82, 1.25, 0.18, 0.52, CLUB_RED)
    mb.box(0.0, 0.85, 0.65, 4.2, 0.12, 0.98, GLASS_BLUE)          # Club glass balcony barrier
    for cx in (-1.2, -0.4, 0.4, 1.2):
        mb.chair(cx, 1.42, 0.16, CLUB_RED, dir_y=1.0)             # Iconic Red 200-Level Club Seats!
    objs.append(mb.build_mesh("Interior_PutnamClubLounge", coll))

    # 4) Interior_GPAtrium_ClubBridge (2023 G-P Glass Atrium connecting East & West Club Concourses)
    mb = MeshBuilder()
    mb.box(0.0, 0.0, 0.08, 4.6, 3.6, 0.16, CONCRETE)
    # Arched Steel Roof Ribs spanning across the glass Atrium Bridge!
    for rx in (-1.85, 0.0, 1.85):
        mb.rod((rx, -1.58, 0.16), (rx, -1.58, 2.75), 0.10, STEEL_GREY, 6)
        mb.rod((rx, 1.58, 0.16), (rx, 1.58, 2.75), 0.10, STEEL_GREY, 6)
        mb.rod((rx, -1.58, 2.75), (rx, 1.58, 2.75), 0.10, STEEL_GREY, 6)
    mb.box(0.0, -1.58, 1.45, 4.4, 0.14, 2.5, GLASS_BLUE)          # Panoramic glass back curtain wall
    # Grab-and-Go Foxborough Market Counter (left) + High-Top Cocktail Tables (right)
    mb.box(-1.05, -0.65, 0.65, 1.75, 0.72, 0.98, PATRIOTS_NAVY)
    mb.box(-1.05, -0.65, 1.18, 1.82, 0.78, 0.08, GRANITE_TOP)
    mb.box(-1.05, -1.25, 2.05, 1.65, 0.12, 0.42, SCREEN_GLOW)
    for tx in (0.65, 1.55):
        mb.rod((tx, 0.25, 0.16), (tx, 0.25, 0.96), 0.045, STEEL_DARK, 7)
        mb.oval(tx, 0.25, 0.98, 0.36, 0.36, 0.04, GRANITE_TOP, n=10, m=3)
    objs.append(mb.build_mesh("Interior_GPAtrium_ClubBridge", coll))

    # 5) Interior_LuxurySuite_And_PressBox (Indoor Owner Suite + 4 Balcony Seats + Broadcast Desk)
    mb = MeshBuilder()
    mb.box(0.0, 0.0, 0.10, 4.6, 3.6, 0.20, CONCRETE_DARK)
    mb.box(0.0, -1.68, 1.35, 4.6, 0.22, 2.5, WALNUT_DARK)         # Suite dark paneling
    # Left Suite Zone: Wet Bar + Indoor Couch + Low Framed Balcony Mullion Rail
    mb.box(-1.15, -1.15, 0.56, 1.75, 0.62, 0.80, OAK_WARM)
    mb.box(-1.15, -0.25, 0.45, 1.45, 0.65, 0.52, LEATHER_NAVY)
    mb.box(-1.15, 0.45, 0.62, 1.95, 0.10, 0.84, GLASS_BLUE)       # Low Suite Glass Partition (keeps couch visible!)
    mb.rod((-2.10, 0.45, 0.20), (-2.10, 0.45, 2.50), 0.06, STEEL_DARK, 6)
    mb.rod((-0.20, 0.45, 0.20), (-0.20, 0.45, 2.50), 0.06, STEEL_DARK, 6)
    mb.rod((-2.10, 0.45, 2.48), (-0.20, 0.45, 2.48), 0.06, STEEL_DARK, 6)
    for cx in (-1.65, -0.95):
        mb.chair(cx, 1.15, 0.20, CLUB_RED, dir_y=1.0)             # Front padded suite seats
    # Right Broadcast Press Box Desk + Camera Rig + Dual Monitors
    mb.box(1.15, 0.25, 0.58, 1.75, 0.72, 0.78, STEEL_DARK)
    mb.box(0.75, 0.42, 1.12, 0.62, 0.08, 0.32, SCREEN_GLOW)
    mb.rod((1.65, 0.95, 0.20), (1.65, 0.95, 1.25), 0.05, STEEL_GREY, 7)
    mb.box(1.65, 1.05, 1.35, 0.28, 0.48, 0.24, STEEL_DARK)        # Broadcast camera housing!
    objs.append(mb.build_mesh("Interior_LuxurySuite_And_PressBox", coll))

    # 6) Interior_OptumFieldLounge (Field-level end-zone patio bar behind red dasher wall!)
    mb = MeshBuilder()
    mb.box(0.0, 0.0, 0.08, 4.6, 3.4, 0.16, CONCRETE)
    mb.box(0.0, 1.52, 0.62, 4.6, 0.32, 0.98, DASHER_RED)          # Red End-Zone Padded Field Wall
    mb.box(0.0, -1.58, 1.42, 4.6, 0.24, 2.65, BRICK_RED)          # North Brick Field Portal Wall
    mb.box(-0.75, -0.65, 0.58, 2.2, 0.72, 0.85, PATRIOTS_NAVY)    # Field Lounge Bar
    mb.box(-0.75, -0.65, 1.04, 2.3, 0.80, 0.08, GRANITE_TOP)
    for tx in (0.95, 1.75):
        mb.rod((tx, 0.55, 0.16), (tx, 0.55, 0.96), 0.045, STEEL_DARK, 7)
        mb.oval(tx, 0.55, 0.98, 0.34, 0.34, 0.04, GRANITE_TOP, n=10, m=3)
    objs.append(mb.build_mesh("Interior_OptumFieldLounge", coll))

    # 7) Module_LighthouseBeaconDeck (Top 360 Observation Gallery & Lantern of the 22-story Lighthouse!)
    mb = MeshBuilder()
    mb.box(0.0, 0.0, 0.12, 3.6, 3.6, 0.24, CONCRETE_DARK)
    mb.tapered_cyl(0.0, 0.0, 0.24, 1.15, 1.55, 1.65, PATRIOTS_NAVY, segs=14)
    mb.tapered_cyl(0.0, 0.0, 1.15, 1.65, 1.64, 1.64, CLUB_RED, segs=14)
    mb.tapered_cyl(0.0, 0.0, 1.65, 2.45, 1.48, 1.48, GLASS_BLUE, segs=14)    # 360 Observation Glass Gallery!
    mb.tapered_cyl(0.0, 0.0, 2.45, 3.65, 1.05, 1.05, BEACON_GLOW, segs=12)   # Glowing Amber/Gold Beacon!
    mb.tapered_cyl(0.0, 0.0, 3.65, 4.95, 1.25, 0.08, PATRIOTS_NAVY, segs=14) # Navy Spire Cupola
    objs.append(mb.build_mesh("Module_LighthouseBeaconDeck", coll))

    # 8) Module_SidelineAndEndZoneBay (Foxborough End-Zone Corner, Yellow Goalpost, Red Wall & Heated Bench)
    mb = MeshBuilder()
    mb.box(0.0, 0.0, 0.08, 4.2, 3.6, 0.16, TURF_GREEN)
    mb.box(0.0, -0.85, 0.165, 4.0, 1.6, 0.02, PATRIOTS_NAVY)      # Navy PATRIOTS End-Zone band
    mb.box(0.0, 0.0, 0.17, 4.0, 0.14, 0.025, LINE_WHITE)          # Crisp White Goal Line
    mb.box(0.0, -1.58, 0.58, 4.2, 0.34, 0.96, DASHER_RED)         # Red End-Zone Padded Wall
    # Yellow NFL H-Frame Goalpost anchored directly into concrete base at -1.25
    mb.rod((0.0, -1.35, 0.16), (0.0, -0.95, 1.28), 0.08, GOAL_YELLOW, 7)
    mb.rod((-1.05, -0.95, 1.28), (1.05, -0.95, 1.28), 0.06, GOAL_YELLOW, 7)
    for ux in (-1.05, 1.05):
        mb.rod((ux, -0.95, 1.28), (ux, -0.95, 3.15), 0.05, GOAL_YELLOW, 7)
    # Patriots Heated Sideline Bench + Orange Gatorade Cooler Cart
    mb.box(-1.05, 1.05, 0.42, 1.85, 0.55, 0.48, STEEL_DARK)
    mb.box(1.35, 1.05, 0.42, 0.65, 0.55, 0.52, CONCRETE)
    mb.tapered_cyl(1.35, 1.05, 0.68, 1.18, 0.22, 0.22, ORANGE_COOLER, segs=10)
    objs.append(mb.build_mesh("Module_SidelineAndEndZoneBay", coll))

    # Arrange 8 modules into 2 clean spacious showcase rows
    for idx, ob in enumerate(objs):
        row = idx // 4
        col = idx % 4
        ob.location = (-8.55 + col * 5.7, 3.5 - row * 6.8, 0.0)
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
                mat = bpy.data.materials.new(f"GilletteInt_Mat_{len(mats)}")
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
    coll = bpy.data.collections.new("GilletteInteriors")
    bpy.context.scene.collection.children.link(coll)

    objs = build_all_interiors(coll)
    apply_preview_materials(objs, emissive_hexes=(SCREEN_GLOW, BEACON_GLOW, RIBBON_RED))

    bpy.ops.export_scene.gltf(
        filepath=str(OUT_DIR / "GilletteStadium_Interiors.glb"),
        export_format='GLB',
        export_apply=True,
        export_attributes=True,
    )
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_DIR / "GilletteStadium_Interiors.blend"))
    print("Saved GilletteStadium_Interiors.blend and .glb cleanly.")


if __name__ == "__main__":
    main()
