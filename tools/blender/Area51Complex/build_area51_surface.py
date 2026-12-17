"""
WorldBuilder Asset Generator: Area 51 Desert Surface Base + Animated Underground Elevator Shaft
Exports Area51_SurfaceComplex_And_Elevator.blend and .glb with:
  1. Area51_DesertPerimeter     - Mojave sand apron, perimeter fence, Guard Checkpoint Gate, Watchtowers, Radar Dome, Barracks
  2. Area51_HangarsAndRunway    - Groom Lake 88m runway, Hangar 18 (TR-3B Stealth Triangle inside), Hangar 19, Janet 737, Humvees
  3. Area51_ElevatorHeadhouse   - Concrete Bunker Portal & Cutaway Vertical Blast Shaft descending Z=0 -> Z=-18.0m!
  4. Area51_WorkingElevatorCar  - Animated Industrial Heavy Lift Cage riding Z=0.1 -> -9.0 -> -17.85 -> 0.1 (Frames 1..160)
"""
from math import cos, sin, pi, tau, radians
from pathlib import Path
import bpy
import bmesh
from mathutils import Vector, Euler

OUT_DIR = Path(r"f:\dev\lowpoly world\WorldBuilder\tools\blender\Area51Complex")

DESERT_SAND = "d4b483"
DESERT_DARK = "b59362"
ASPHALT = "2c3138"
CONCRETE = "b8bec4"
CONCRETE_DARK = "6e7782"
BUNKER_DARK = "555d66"
HANGAR_TAN = "c7ba9f"
STEEL_DARK = "2b323b"
STEEL_GREY = "586573"
JET_WHITE = "f0f3f7"
JANET_RED = "cc2e28"
STEALTH_BLK = "181b21"
CAMO_HUMVEE = "b59f75"
HAZARD_YEL = "eba823"
WARN_RED = "d92f29"

GLOW_CYAN = "4ef0ff"
GLOW_AMBER = "ffaa2e"
GLOW_RED = "ff3838"
GLOW_SEARCH = "fff0b3"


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

    def wedge_prism(self, cx, cy, cz, rx, ry, h, col, tilt_z=0.0):
        """Sleek triangular stealth fuselage wedge."""
        rot = Euler((0.0, 0.0, tilt_z), 'XYZ').to_matrix()
        c_v = Vector((cx, cy, cz))
        p_raw = [
            Vector((0.0, ry, -h * 0.5)), Vector((-rx, -ry * 0.65, -h * 0.5)), Vector((rx, -ry * 0.65, -h * 0.5)),
            Vector((0.0, ry, h * 0.5)), Vector((-rx, -ry * 0.65, h * 0.5)), Vector((rx, -ry * 0.65, h * 0.5)),
        ]
        off = len(self.verts)
        for p in p_raw:
            self.verts.append(tuple(c_v + rot @ p))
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


def build_desert_perimeter(coll):
    """Huge 92x92m Mojave desert terrain with open elevator pit hole at (0, 0), perimeter fence, gate & watchtowers."""
    mb = MeshBuilder()

    # Desert Basin Terrain split neatly around central 6.4 x 6.4 Elevator Shaft Opening at (0, 0)!
    # Thickness 0.6m top at Z=0.0
    mb.box(-24.6, 0.0, -0.30, 42.8, 92.0, 0.60, DESERT_SAND)    # West desert
    mb.box(24.6, 0.0, -0.30, 42.8, 92.0, 0.60, DESERT_SAND)     # East desert
    mb.box(0.0, 24.6, -0.30, 6.4, 42.8, 0.60, DESERT_SAND)      # North middle strip
    mb.box(0.0, -24.6, -0.30, 6.4, 42.8, 0.60, DESERT_SAND)     # South middle strip
    # Desert mesa backdrop mounds strictly outside Runway [-44..+44] & perimeter!
    for mx, my, mw, md, mh in [(-42, 41, 14, 10, 4.2), (42, 41, 14, 10, 4.8), (-42, -39, 14, 12, 3.8)]:
        mb.oval(mx, my, 0.4, mw * 0.5, md * 0.5, mh, DESERT_DARK, n=10, m=4)

    # Single clean non-overlapping Central Tarmac Apron around Headhouse & Barracks
    mb.box(-18.0, -15.5, 0.04, 24.0, 18.0, 0.08, CONCRETE)
    mb.box(18.0, -15.5, 0.04, 24.0, 18.0, 0.08, CONCRETE)
    mb.box(0.0, -24.5, 0.045, 58.0, 12.0, 0.09, CONCRETE)

    # South-West Surface Science Admin & Barracks Compound + Rotating Golf-Ball Radar Dome!
    mb.box(-22.0, -14.0, 2.2, 15.0, 9.5, 4.4, CONCRETE)
    mb.box(-22.0, -14.0, 4.65, 15.4, 9.9, 0.45, BUNKER_DARK)
    mb.box(-26.0, -12.0, 5.4, 2.2, 2.2, 1.2, STEEL_GREY)       # Rooftop HVAC chiller
    # Radar Radome Tower (-33, -15)
    mb.rod((-33.0, -15.0, 0.0), (-33.0, -15.0, 6.5), 0.65, CONCRETE, 8)
    mb.oval(-33.0, -15.0, 7.6, 1.65, 1.65, 1.65, JET_WHITE, n=12, m=6)

    # South Entrance Guard Gate Checkpoint + Boom Barrier + "RESTRICTED" Warning Sign
    gx, gy = 14.0, -34.0
    mb.box(gx, gy, 0.10, 12.0, 14.0, 0.06, ASPHALT)             # Checkpoint road raised cleanly above apron!
    mb.box(gx - 3.6, gy, 1.45, 2.6, 2.8, 2.8, CONCRETE)         # Guard booth
    mb.box(gx - 3.6, gy, 2.95, 3.0, 3.2, 0.35, HAZARD_YEL)      # Caution roof fascia
    mb.box(gx - 2.3, gy - 0.5, 1.25, 0.55, 0.55, 2.4, STEEL_DARK)
    mb.rod((gx - 2.2, gy - 0.5, 1.35), (gx + 3.2, gy - 0.5, 1.35), 0.09, WARN_RED, 6)  # Gate Barrier
    # Iconic "RESTRICTED AREA" Highway Sign
    mb.rod((gx - 6.8, gy - 3.5, 0.0), (gx - 6.8, gy - 3.5, 2.4), 0.08, STEEL_GREY, 6)
    mb.box(gx - 6.8, gy - 3.5, 2.15, 2.4, 0.12, 1.2, WARN_RED)

    # Perimeter Fence Line & Twin Tall Security Spotlight Watchtowers!
    for tx, ty in [(-32.0, -32.0), (32.0, -32.0)]:
        mb.box(tx, ty, 0.25, 3.2, 3.2, 0.5, CONCRETE)
        for lx in (-1.0, 1.0):
            for ly in (-1.0, 1.0):
                mb.rod((tx + lx, ty + ly, 0.45), (tx + lx * 0.72, ty + ly * 0.72, 8.6), 0.12, STEEL_GREY, 6)
        mb.box(tx, ty, 9.6, 2.6, 2.6, 2.0, BUNKER_DARK)
        mb.box(tx, ty, 10.8, 3.0, 3.0, 0.35, HAZARD_YEL)
        mb.oval(tx, ty - 1.35, 9.6, 0.35, 0.22, 0.35, GLOW_SEARCH, n=8, m=4)  # Searchlight!
    # Perimeter Fence segments along front Y=-34
    for fx in range(-30, 32, 6):
        if abs(fx - gx) > 5:
            mb.box(fx, -34.0, 1.15, 5.6, 0.12, 2.2, STEEL_GREY)
            mb.box(fx, -34.0, 2.35, 5.6, 0.22, 0.20, WARN_RED)

    return mb.build_mesh("Area51_DesertPerimeter", coll)


def build_hangars_and_runway(coll):
    """88m Groom Lake Runway, Hangar 18 w/ parked TR-3B Stealth Triangle, Hangar 19, Janet 737 & Humvees."""
    mb = MeshBuilder()

    # 1) Massive Groom Lake Desert Runway at Y = +28.0 (X = -44..+44)
    mb.box(0.0, 28.0, 0.08, 88.0, 10.5, 0.18, ASPHALT)
    for rx in range(-38, 40, 6):
        mb.box(rx, 28.0, 0.18, 2.8, 0.28, 0.04, JET_WHITE)
    for sx in (-41.0, 41.0):
        for sy in (-3.2, -1.6, 0.0, 1.6, 3.2):
            mb.box(sx, 28.0 + sy, 0.18, 3.2, 0.45, 0.04, JET_WHITE)
        mb.oval(sx, 22.8, 0.35, 0.22, 0.22, 0.22, GLOW_AMBER, n=6, m=3)

    # 2) HANGAR 18 (North-West Open Stealth Hangar, X=-24, Y=11.0, opening toward +Y / tarmac!)
    hx, hy = -24.0, 11.0
    mb.box(hx, hy, 0.10, 18.0, 16.0, 0.20, CONCRETE)
    mb.box(hx - 8.2, hy, 3.8, 1.2, 15.0, 7.6, HANGAR_TAN)       # West Hangar wall
    mb.box(hx + 8.2, hy, 3.8, 1.2, 15.0, 7.6, HANGAR_TAN)       # East Hangar wall
    mb.box(hx, hy - 7.0, 3.8, 17.6, 1.2, 7.6, HANGAR_TAN)       # Back Hangar wall
    mb.box(hx, hy, 7.9, 18.2, 15.6, 0.85, STEEL_GREY)           # Hangar arched steel roof
    mb.box(hx, hy + 7.2, 6.9, 15.6, 0.65, 1.6, HAZARD_YEL)      # "HANGAR 18" lintel
    # Giant Open Clamshell Doors + Parked TR-3B ASTRA BLACK TRIANGLE STEALTH CRAFT INSIDE!
    mb.wedge_prism(hx, hy + 0.5, 1.45, 5.2, 5.8, 0.85, STEALTH_BLK)
    mb.oval(hx, hy + 0.5, 2.05, 1.2, 1.2, 0.45, GLOW_CYAN, n=10, m=4)  # Central ZPE reactor dome!
    for gx, gy in [(0.0, 5.4), (-4.2, -2.5), (4.2, -2.5)]:
        mb.oval(hx + gx, hy + 0.5 + gy, 0.95, 0.55, 0.55, 0.25, GLOW_CYAN, n=8, m=3)

    # 3) HANGAR 19 + Classified Terminal (North-East, X=+28, Y=9.5 -> leaves Runway & Janet 737 wide open!)
    hx2, hy2 = 28.0, 9.5
    mb.box(hx2, hy2, 0.08, 18.0, 15.0, 0.16, CONCRETE)
    mb.box(hx2, hy2, 4.0, 17.0, 14.0, 8.0, HANGAR_TAN)
    mb.box(hx2, hy2 + 7.1, 3.5, 11.5, 0.35, 5.8, STEEL_DARK)    # Giant Hangar Door closed
    mb.box(hx2, hy2 + 7.2, 6.9, 12.2, 0.25, 0.75, WARN_RED)

    # 4) JANET AIRLINES 737 (Unmarked White Jet w/ Red Racing Stripe clearly on East Runway X=+10, Y=+28)
    jx, jy = 10.0, 28.0
    mb.oval(jx, jy, 1.65, 5.8, 0.95, 0.95, JET_WHITE, n=10, m=5)
    mb.box(jx, jy, 1.65, 9.2, 1.05, 0.16, JANET_RED)            # Iconic Red JANET stripe!
    mb.box(jx + 0.5, jy, 1.35, 2.2, 10.2, 0.16, JET_WHITE, tilt_z=radians(-14))  # Swept wings!
    mb.box(jx - 4.6, jy, 3.1, 1.8, 0.22, 2.4, JANET_RED, tilt_y=radians(-18))    # Red vertical tail fin!

    # 5) Obsidian Stealth Recon Jet on West Runway (X=-20, Y=28) + Desert Humvees along Gate/Perimeter Road
    mb.wedge_prism(-20.0, 28.0, 1.25, 4.4, 3.6, 0.65, STEALTH_BLK, tilt_z=radians(-90))
    for vx, vy, rz in [(14.0, -24.0, 90.0), (20.0, -16.0, 25.0), (-11.0, 4.0, 45.0)]:
        mb.box(vx, vy, 0.66, 2.2, 4.2, 1.15, CAMO_HUMVEE, tilt_z=radians(rz))
        mb.box(vx, vy - 0.2, 1.40, 2.0, 2.2, 0.65, CAMO_HUMVEE, tilt_z=radians(rz))

    return mb.build_mesh("Area51_HangarsAndRunway", coll)


def build_elevator_headhouse_and_car(coll):
    """Sloped Concrete Bunker Portal + Cutaway -18m Shaft + Animated Freight/Personnel Elevator."""
    mb = MeshBuilder()

    # Sloped Concrete Bunker Headhouse straddling Shaft (0, 0) - Open front cutaway (+Y or -Y? Open toward -Y!)
    mb.box(-3.8, 0.0, 2.1, 1.8, 7.6, 4.2, BUNKER_DARK)         # West bunker buttress wall
    mb.box(3.8, 0.0, 2.1, 1.8, 7.6, 4.2, BUNKER_DARK)          # East bunker buttress wall
    mb.box(0.0, 3.2, 2.1, 6.4, 1.4, 4.2, BUNKER_DARK)          # Back wall
    mb.box(0.0, 0.0, 4.35, 9.4, 8.2, 0.65, CONCRETE)           # Reinforced Roof Slab
    mb.box(0.0, -3.95, 3.65, 6.2, 0.35, 0.85, HAZARD_YEL)      # "ELEVATOR SECTOR 0 -> B2" Header!

    # Vertical Underground Cutaway Blast Shaft Walls (Z = 0.0 down to -18.5m!)
    # Open on -Y so player/camera can watch the Elevator descend cleanly all the way down!
    mb.box(-3.2, 0.2, -9.2, 0.55, 6.2, 18.4, CONCRETE_DARK)    # West shaft rock-crete wall
    mb.box(3.2, 0.2, -9.2, 0.55, 6.2, 18.4, CONCRETE_DARK)     # East shaft rock-crete wall
    mb.box(0.0, 3.1, -9.2, 6.4, 0.55, 18.4, STEEL_DARK)        # North shaft back wall
    mb.box(0.0, 0.2, -18.45, 7.2, 6.8, 0.60, CONCRETE_DARK)    # Pit floor foundation
    # Twin Heavy Guide Rails + Depth Band Markers (Z=-6, Z=-12, Z=-18)
    for rx in (-2.55, 2.55):
        mb.rod((rx, 0.2, -18.1), (rx, 0.2, 3.9), 0.14, STEEL_GREY, 8)
    for lz, lcol in [(0.0, HAZARD_YEL), (-9.0, GLOW_AMBER), (-18.0, GLOW_CYAN)]:
        mb.box(0.0, 2.75, lz + 0.15, 5.4, 0.14, 0.35, lcol)     # Glowing Depth Level Indicators!

    headhouse = mb.build_mesh("Area51_ElevatorHeadhouse", coll)

    # WORKING ANIMATED ELEVATOR CAR (origin at its floor Z=0; climbs/descends inside (0, 0.2)!)
    mb_c = MeshBuilder()
    mb_c.box(0.0, 0.0, 0.14, 4.8, 4.8, 0.28, STEEL_DARK)       # Heavy Freight Cage Floor
    mb_c.box(0.0, 0.0, 0.29, 4.4, 4.4, 0.06, GLOW_CYAN)        # Glowing Sci-Fi Trim Ring
    for px in (-2.2, 2.2):
        for py in (-2.2, 2.2):
            mb_c.rod((px, py, 0.28), (px, py, 2.85), 0.09, HAZARD_YEL, 6)
    mb_c.box(0.0, 2.25, 1.55, 4.4, 0.14, 2.5, STEEL_GREY)      # Back steel wall
    mb_c.box(0.0, 0.0, 2.92, 4.7, 4.7, 0.18, STEEL_DARK)       # Cage Roof
    mb_c.box(-1.65, -1.55, 1.15, 0.45, 0.45, 1.45, STEEL_DARK) # Elevator Control Keypad Console
    mb_c.box(-1.65, -1.30, 1.52, 0.32, 0.08, 0.32, GLOW_CYAN)  # Floor Selector Screen!
    mb_c.oval(0.0, 0.0, 3.12, 0.22, 0.22, 0.20, GLOW_RED, n=8, m=4)

    car = mb_c.build_mesh("Area51_WorkingElevatorCar", coll)
    car.location = (0.0, 0.2, 0.05)

    # Bake full smooth round-trip ElevatorCycle animation (frames 1..160 @ 24fps)!
    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = 160
    scene.render.fps = 24
    keyframes = [
        (1, 0.05),      # Surface Ground Level (Headhouse Plaza)
        (20, 0.05),     # Hold on Surface
        (55, -9.0),     # Mid-Level Security Checkpoint Airlock
        (75, -9.0),     # Check hold
        (110, -17.95),  # Underground Top-Secret Bunker Arrival Level!
        (135, -17.95),  # Hold in Underground Bunker
        (160, 0.05),    # Return to Surface
    ]
    for fr, zv in keyframes:
        car.location = (0.0, 0.2, zv)
        car.keyframe_insert(data_path="location", frame=fr)
    scene.frame_set(1)

    return headhouse, car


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
                mat = bpy.data.materials.new(f"A51Surf_Mat_{len(mats)}")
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
    coll = bpy.data.collections.new("Area51Surface")
    bpy.context.scene.collection.children.link(coll)

    perim = build_desert_perimeter(coll)
    hangars = build_hangars_and_runway(coll)
    headhouse, car = build_elevator_headhouse_and_car(coll)
    apply_preview_materials([perim, hangars, headhouse, car],
                            emissive_hexes=(GLOW_CYAN, GLOW_AMBER, GLOW_RED, GLOW_SEARCH))

    bpy.ops.export_scene.gltf(
        filepath=str(OUT_DIR / "Area51_SurfaceComplex_And_Elevator.glb"),
        export_format='GLB',
        export_apply=False,
        export_attributes=True,
        export_animations=True,
    )
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_DIR / "Area51_SurfaceComplex_And_Elevator.blend"))
    print("Saved Area51_SurfaceComplex_And_Elevator.blend and .glb cleanly.")


if __name__ == "__main__":
    main()
