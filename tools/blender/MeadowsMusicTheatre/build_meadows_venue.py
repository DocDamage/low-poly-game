"""
WorldBuilder Asset Generator: The Meadows Music Theatre (Xfinity Theatre, Hartford CT)
Faithful low-poly indoor-outdoor amphitheater model based on site map & interior architectural study:
- Modular glTF/blend objects:
  1. Meadows_SitePlazaAndGates (Main/Upper Plaza brick + red-roof pavilions, Gates C/E, VIP tents, Savitt Way rail train)
  2. Meadows_StageAndBackstage (Proscenium stage house, timber deck, lighting rig truss, PA line arrays, LED video screens, Main Lobby / Lobby B + VIP Club wing)
  3. Meadows_SeatingBowl_And_VIP (GA Pit, Sections 100/200/300, VIP Box loges, FOH Sound/Light Mix Booth, Sections 400-800, ADA pads)
  4. Meadows_ColonnadeAndSteelTrusses (Structural rear columns, iconic arched rear colonnade arcade, radial curved overhead steel trusses, 2 lawn delay Jumbotrons)
  5. Meadows_PavilionRoofCanopy (Iconic white corrugated shed roof shell as a standalone toggleable/cutaway layer!)
  6. Meadows_LawnAndConcourseKiosks (Rising sloped green lawn, center walkway, ADA lawn deck, L/R concrete access stairs, curved lawn white concessions, perimeter trees)
"""
from math import cos, sin, pi, tau, radians, atan2, sqrt
from pathlib import Path
import sys
import bpy
import bmesh
from mathutils import Vector, Euler

OUT_DIR = Path(r"f:\dev\lowpoly world\WorldBuilder\tools\blender\MeadowsMusicTheatre")

# Hartford / Meadows Palette (matte 0.83 WorldBuilder PBR)
GRASS_LAWN = "479d58"
GRASS_DARK = "367c46"
PLAZA_BLUE = "4b88b8"
PLAZA_DEEP = "2d5a82"
ROAD_DARK = "2b394a"
CONCRETE = "cfd6dc"
COLONNADE_TAN = "ddd0bd"
LOBBY_WALL = "c8b8a2"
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
RED_ACCENT = "df342a"
ADA_CYAN = "3fc2e6"
WOOD_DARK = "5a3b2a"
TREE_TRUNK = "5c4330"
TREE_CANOPY = "327a45"
TRAIN_DARK = "2b333c"
TRAIN_TEAL = "4d827e"
STEAM_GREY = "dde4eb"

# Emissive accents (stage lights & screens)
SCREEN_GLOW = "64dcff"
LIGHT_PINK = "ff5ed2"
LIGHT_AMBER = "ffae38"
LIGHT_CYAN = "4ef0ff"

PAL_HEX = {
    0: CONCRETE,
    1: GRASS_LAWN,
    2: COLONNADE_TAN,
    3: ROOF_RED,
    4: STEEL_TRUSS,
    5: PLAZA_BLUE,
    6: STAGE_TIMBER,
}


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

    def gable_roof(self, cx, cy, z_eave, sx, sy, h_peak, col, tilt_z=0.0, along_x=True):
        """Classic low-poly pitched hip/gable roof resting flush at z_eave."""
        hx, hy = sx * 0.5, sy * 0.5
        rot = Euler((0.0, 0.0, tilt_z), 'XYZ').to_matrix()
        base = Vector((cx, cy, z_eave))
        if along_x:
            rx, ry = hx * 0.65, 0.0
        else:
            rx, ry = 0.0, hy * 0.65
        pts = [
            Vector((-hx, -hy, 0.0)), Vector((hx, -hy, 0.0)), Vector((hx, hy, 0.0)), Vector((-hx, hy, 0.0)),
            Vector((-rx, -ry, h_peak)), Vector((rx, ry, h_peak)),
        ]
        off = len(self.verts)
        for p in pts:
            self.verts.append(tuple(base + rot @ p))
        self.faces.extend([
            (off + 3, off + 2, off + 1, off + 0),
            (off + 0, off + 1, off + 5, off + 4),
            (off + 2, off + 3, off + 4, off + 5),
            (off + 1, off + 2, off + 5),
            (off + 3, off + 0, off + 4),
        ])
        self.colors.extend([col] * 5)

    def pyramid_tent(self, cx, cy, z_eave, sx, sy, h_peak, col, tilt_z=0.0):
        """Peaked white marquee / VIP tent roof resting at z_eave."""
        hx, hy = sx * 0.5, sy * 0.5
        rot = Euler((0.0, 0.0, tilt_z), 'XYZ').to_matrix()
        base = Vector((cx, cy, z_eave))
        pts = [
            Vector((-hx, -hy, 0.0)), Vector((hx, -hy, 0.0)), Vector((hx, hy, 0.0)), Vector((-hx, hy, 0.0)),
            Vector((0.0, 0.0, h_peak)),
        ]
        off = len(self.verts)
        for p in pts:
            self.verts.append(tuple(base + rot @ p))
        self.faces.extend([
            (off + 3, off + 2, off + 1, off + 0),
            (off + 0, off + 1, off + 4),
            (off + 1, off + 2, off + 4),
            (off + 2, off + 3, off + 4),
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

    def arc_wedge(self, cx, cy, z0, z1, r_in, r_out, a0, a1, col, segs=10, z_slope_out=None):
        """Extruded wedge slice in polar coordinates centered at (cx, cy); optional sloped outer z."""
        z_out_0 = z0 if z_slope_out is None else z_slope_out[0]
        z_out_1 = z1 if z_slope_out is None else z_slope_out[1]
        pts = []
        for i in range(segs + 1):
            a = a0 + (a1 - a0) * (i / segs)
            ca, sa = cos(a), sin(a)
            pts.extend([
                (cx + r_in * ca, cy + r_in * sa, z0),
                (cx + r_out * ca, cy + r_out * sa, z_out_0),
                (cx + r_out * ca, cy + r_out * sa, z_out_1),
                (cx + r_in * ca, cy + r_in * sa, z1),
            ])
        off = len(self.verts)
        self.verts.extend(pts)
        for i in range(segs):
            b0 = off + i * 4
            b1 = off + (i + 1) * 4
            for k in range(4):
                kn = (k + 1) % 4
                self.faces.append((b0 + k, b1 + k, b1 + kn, b0 + kn))
                self.colors.append(col)
        e0 = off + segs * 4
        self.faces.append((off + 3, off + 2, off + 1, off + 0))
        self.faces.append((e0 + 0, e0 + 1, e0 + 2, e0 + 3))
        self.colors.extend([col, col])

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


# Bowl polar origin (Stage sits near y = 0.0, fan opens toward +Y between angles a_min..a_max)
BOWL_CX, BOWL_CY = 0.0, -2.5
FAN_HALF_ANGLE = radians(58.0)  # Total 116-deg amphitheater sweep centered around +Y (90 deg)
A_START = pi * 0.5 - FAN_HALF_ANGLE  # ~32 deg (Right / Lobby B / 300/800)
A_END = pi * 0.5 + FAN_HALF_ANGLE    # ~148 deg (Left / Gate E / 100/400)


def roof_arch_z(r):
    """Smooth rising roof elevation from Stage proscenium (r=4) to Colonnade rim (r=18.2)."""
    t = max(0.0, min(1.0, (r - 4.0) / 14.5))
    return 6.2 + 2.4 * sin(t * pi * 0.72)


def lawn_slope_z(r):
    """Rising lawn grade starting cleanly from colonnade plaza height (z=1.75) up to crest (z=4.95)."""
    t = max(0.0, min(1.0, (r - 18.8) / 12.2))
    return 1.75 + t * 3.20


def build_site_plaza_and_gates(coll):
    """Savitt Way site concourse, Gate C/E, Main Entrance, red-roofed pavilions, VIP tents & train."""
    mb = MeshBuilder()

    # Main site base slab (deep dark road apron + blue-slate concourse plazas matching site map)
    mb.box(0.0, 4.0, -0.25, 48.0, 56.0, 0.50, PLAZA_DEEP)
    mb.box(0.0, -9.5, 0.05, 36.0, 18.5, 0.14, PLAZA_BLUE)      # Main Plaza & Entrances
    mb.box(-14.5, 2.5, 0.08, 12.0, 20.0, 0.16, PLAZA_BLUE)     # Upper Plaza (East/Left)
    mb.box(14.0, 3.0, 0.06, 9.5, 16.0, 0.14, PLAZA_BLUE)       # West Side Concourse / Lobby B patio

    # Angled Savitt Way perimeter road & parking apron along front-left (-X, -Y)
    mb.box(-15.5, -14.5, 0.02, 22.0, 5.5, 0.08, ROAD_DARK, tilt_z=radians(-38))
    for kx, ky in [(-18.5, -11.5), (-14.5, -15.0), (-9.5, -19.0)]:
        mb.box(kx, ky, 0.25, 1.4, 0.9, 0.5, STEEL_DARK, tilt_z=radians(-38))  # Parking pay kiosks / islands

    # Red-roofed brick buildings (signature Hartford Main Entrance, Box Office, Hotspot, First Aid, Merch, Restrooms)
    pavilions = [
        # (cx, cy, sx, sy, wall_h, peak_h, rot_deg, along_x)
        (-2.5, -14.8, 6.2, 2.4, 1.35, 0.85, -36.0, True),   # Main Entrance / Gate C Ticket Building
        (-10.5, -8.2, 5.2, 2.2, 1.30, 0.80, -38.0, True),   # Gate E Hotspot Bar & Grill Pavilion
        (-15.0, -2.5, 4.6, 2.0, 1.25, 0.78, -38.0, True),   # Gate E North Entry & Merch Wing
        (-12.5, 4.5, 3.6, 1.8, 1.15, 0.70, -14.0, True),    # Upper Plaza Bar / Restrooms
        (1.8, -11.2, 2.4, 1.6, 1.10, 0.65, -28.0, True),    # Main Plaza Food/Merch Pavilion
        (8.8, -12.6, 4.2, 1.8, 1.25, 0.75, 40.0, True),     # East-side Restroom / Merch Pavilion
        (-6.2, -11.8, 1.6, 1.2, 1.05, 0.55, -36.0, True),   # Red Box Office Kiosk
        (2.4, -14.4, 1.9, 1.4, 1.10, 0.60, -36.0, True),    # First Aid & Merch Desk
    ]
    for cx, cy, sx, sy, wh, ph, rdeg, ax in pavilions:
        tz = radians(rdeg)
        mb.box(cx, cy, 0.12 + wh * 0.5, sx, sy, wh, BRICK_RED, tilt_z=tz)
        mb.gable_roof(cx, cy, 0.12 + wh, sx + 0.35, sy + 0.35, ph, ROOF_RED, tilt_z=tz, along_x=ax)

    # First Aid cross accent on First Aid Pavilion + ADA Blue access strips & water refill station
    mb.box(2.4, -14.4, 1.88, 0.55, 0.22, 0.12, TENT_WHITE, tilt_z=radians(-36))
    mb.box(-10.8, -3.5, 0.28, 0.55, 0.55, 0.45, ADA_CYAN)  # Water Refill Station kiosk
    mb.box(4.8, -8.8, 0.28, 0.55, 0.55, 0.45, ADA_CYAN)    # Cash/Card + Water Station

    # White Peaked VIP Hospitality Tents (Premium VIP at bottom right & Upper Plaza VIP at left)
    vip_tents = [
        (4.8, -18.5, 3.4, 2.5, 1.25, 1.05, -36.0),   # Premium VIP Tent 1
        (1.6, -21.0, 3.4, 2.5, 1.25, 1.05, -36.0),   # Premium VIP Tent 2
        (-19.5, 1.5, 3.6, 2.6, 1.25, 1.05, -38.0),   # Upper Plaza VIP Pavilion Tent
    ]
    for tx, ty, sx, sy, wh, ph, rdeg in vip_tents:
        tz = radians(rdeg)
        mb.box(tx, ty, 0.12 + wh * 0.5, sx, sy, wh, CONCRETE, tilt_z=tz)
        mb.pyramid_tent(tx, ty, 0.12 + wh, sx + 0.3, sy + 0.3, ph, TENT_WHITE, tilt_z=tz)
        # Turf VIP hospitality carpet pad
        mb.box(tx + 0.6, ty + 0.6, 0.12, sx + 1.4, sy + 1.2, 0.08, GRASS_LAWN, tilt_z=tz)

    # Hartford Northeast Railroad Corridor & Steam Locomotive Train (bottom-right map signature!)
    rail_cx, rail_cy, rail_a = 14.5, -16.2, radians(42.0)
    mb.box(rail_cx, rail_cy, 0.04, 18.5, 1.45, 0.10, ROAD_DARK, tilt_z=rail_a)  # Gravel trackbed
    for s in (-0.36, 0.36):
        rx_o, ry_o = -s * sin(rail_a), s * cos(rail_a)
        mb.box(rail_cx + rx_o, rail_cy + ry_o, 0.12, 18.0, 0.08, 0.08, STEEL_TRUSS, tilt_z=rail_a)
    # Vintage Steam Locomotive + 2 Passenger Cars along tracks!
    ux, uy = cos(rail_a), sin(rail_a)
    loc_x, loc_y = rail_cx - ux * 2.2, rail_cy - uy * 2.2
    mb.box(loc_x, loc_y, 0.52, 2.1, 0.92, 0.68, TRAIN_DARK, tilt_z=rail_a)  # Boiler/cab
    mb.rod((loc_x - ux * 0.7, loc_y - uy * 0.7, 0.85), (loc_x - ux * 0.7, loc_y - uy * 0.7, 1.38), 0.14, TRAIN_DARK, 8)  # Smokestack
    for i, sp_r in enumerate((0.28, 0.42, 0.52)):
        mb.oval(loc_x - ux * (0.7 + i * 0.55), loc_y - uy * (0.7 + i * 0.55), 1.65 + i * 0.35, sp_r, sp_r * 0.85, sp_r * 0.75, STEAM_GREY, n=8, m=4)
    for k in (1, 2):
        cx_c, cy_c = loc_x + ux * (2.6 * k), loc_y + uy * (2.6 * k)
        mb.box(cx_c, cy_c, 0.52, 2.2, 0.88, 0.72, TRAIN_TEAL, tilt_z=rail_a)

    return mb.build_mesh("Meadows_SitePlazaAndGates", coll)


def build_stage_and_backstage(coll):
    """Proscenium stage house, touring truss lighting rig, LED screens, PA arrays, Main Lobby + VIP Lounge."""
    mb = MeshBuilder()

    # Stage House & Backstage Base (Main Lobby sits strictly BEHIND upstage screen Y=-7.9..-3.75!)
    mb.box(0.0, -5.85, 1.85, 13.5, 4.1, 3.6, LOBBY_WALL)  # Backstage & Main Lobby structural spine
    # Right wing: Lobby B extension matching site map
    mb.box(8.8, -4.6, 1.35, 5.2, 3.8, 2.6, COLONNADE_TAN)

    # Interior Cutaway Showcase: Illuminated MAIN LOBBY + VIP CLUB LOUNGE window/cutaway bays along -Y & -X
    mb.box(-2.4, -7.92, 0.95, 5.8, 0.32, 1.85, WOOD_DARK)      # Lobby glass/timber vestibule trim
    mb.box(-2.4, -8.00, 0.65, 4.6, 0.16, 0.55, SCREEN_GLOW)    # Lobby digital ticket signage
    # VIP Club Lounge interior side cutout
    mb.box(-6.9, -5.4, 0.95, 1.6, 3.4, 1.75, WOOD_DARK)        # VIP Lounge dark wood exterior alcove
    mb.box(-6.9, -5.4, 0.45, 1.1, 2.2, 0.58, CONCRETE)         # VIP Granite Lounge Bar

    # Proscenium Stage Deck & Side Wing Towers (open full depth -3.7 to +0.6!)
    mb.box(0.0, -1.6, 0.62, 10.6, 4.4, 1.24, STAGE_TIMBER)     # Main Stage Timber Deck
    mb.box(0.0, -0.4, 1.32, 1.6, 1.1, 0.22, STEEL_DARK)        # Drum riser on stage
    mb.box(0.0, -2.0, 5.85, 10.2, 3.2, 0.45, STEEL_DARK)       # Proscenium header steel lintel
    for wx in (-5.6, 5.6):
        mb.box(wx, -1.6, 2.95, 1.4, 4.2, 5.8, STEEL_DARK)      # Proscenium wing towers
        # Flown Line-Array Speaker Columns + Wing LED Video Screens!
        mb.box(wx * 0.86, 0.65, 3.9, 0.72, 0.55, 1.85, TRAIN_DARK)    # Flown PA line arrays
        mb.box(wx * 1.14, 0.58, 3.6, 1.95, 0.26, 1.35, STEEL_DARK)    # Video screen frame
        mb.box(wx * 1.14, 0.70, 3.6, 1.78, 0.10, 1.18, SCREEN_GLOW)   # Glowing stage side screens

    # Full-height Upstage LED Backdrop Wall + Overhead Touring Lighting Truss Rig
    mb.box(0.0, -3.55, 3.15, 7.8, 0.22, 3.6, STEEL_DARK)
    mb.box(0.0, -3.40, 3.15, 7.3, 0.12, 3.2, SCREEN_GLOW)
    # Suspended overhead steel box truss + moving-head concert wash lights!
    for tz_h, ty_p in [(5.25, -2.1), (5.55, -0.6)]:
        mb.box(0.0, ty_p, tz_h, 9.8, 0.42, 0.42, STEEL_TRUSS)
        for lx in (-3.6, -2.2, -0.8, 0.8, 2.2, 3.6):
            lcol = LIGHT_PINK if abs(lx) > 2.5 else (LIGHT_CYAN if abs(lx) > 1.2 else LIGHT_AMBER)
            mb.oval(lx, ty_p + 0.12, tz_h - 0.35, 0.16, 0.18, 0.18, lcol, n=8, m=4)
    # Hanging Vertical Side Rig Trusses down inside wings
    for wx in (-4.4, 4.4):
        mb.rod((wx, -0.6, 1.25), (wx, -0.6, 5.55), 0.14, STEEL_TRUSS, 6)

    return mb.build_mesh("Meadows_StageAndBackstage", coll)


def build_seating_bowl_and_vip(coll):
    """GA Pit, Sections 100-300, VIP Box loge tiers, FOH Mix Booth, Sections 400-800 & ADA pads."""
    mb = MeshBuilder()

    # 1) Bowl concrete sub-floor
    mb.arc_wedge(BOWL_CX, BOWL_CY, 0.0, 0.18, 3.5, 19.2, A_START - 0.05, A_END + 0.05, CONCRETE, segs=18)

    # 2) General Admission Standing Pit (directly in front of stage)
    mb.arc_wedge(BOWL_CX, BOWL_CY, 0.18, 0.24, 3.6, 5.4, A_START + 0.22, A_END - 0.22, STEEL_DARK, segs=10)

    # 3) Lower Pavilion: Sections 300 (Right), 200 (Center), 100 (Left) - 5 raked tiers!
    sec_lower = [
        (A_START + 0.04, pi * 0.5 - 0.34),  # Sec 300
        (pi * 0.5 - 0.30, pi * 0.5 + 0.30), # Sec 200
        (pi * 0.5 + 0.34, A_END - 0.04),    # Sec 100
    ]
    for sa0, sa1 in sec_lower:
        for tier in range(5):
            r0 = 5.6 + tier * 0.92
            r1 = r0 + 0.80
            z_top = 0.28 + tier * 0.18
            mb.arc_wedge(BOWL_CX, BOWL_CY, 0.18, z_top, r0, r1, sa0, sa1, SEAT_LOWER, segs=6)

    # 4) VIP Box Loge Band + Central FOH Soundboard / Lighting Mix Booth (behind Sec 200!)
    vip_wall_z = 1.45
    # Low curved red/terracotta VIP barrier + VIP Box Pods in Sections 500/600/700 front
    mb.arc_wedge(BOWL_CX, BOWL_CY, 0.18, vip_wall_z, 10.35, 11.45, A_START + 0.05, pi * 0.5 - 0.16, COLONNADE_TAN, segs=6)
    mb.arc_wedge(BOWL_CX, BOWL_CY, 0.18, vip_wall_z, 10.35, 11.45, pi * 0.5 + 0.16, A_END - 0.05, COLONNADE_TAN, segs=6)
    for va in [pi * 0.5 - 0.42, pi * 0.5 + 0.42]:
        vx = BOWL_CX + 10.9 * cos(va)
        vy = BOWL_CY + 10.9 * sin(va)
        mb.box(vx, vy, vip_wall_z + 0.22, 1.35, 0.72, 0.32, VIP_GOLD, tilt_z=va - pi * 0.5)

    # Dead-center FOH (Front of House) Mix Booth at r = 10.9, angle = pi/2!
    foh_x, foh_y = BOWL_CX, BOWL_CY + 10.95
    mb.box(foh_x, foh_y, 1.15, 2.5, 1.35, 1.35, STEEL_DARK)
    mb.box(foh_x, foh_y - 0.15, 1.92, 1.85, 0.55, 0.24, TRAIN_DARK)   # Digital Audio Mix Console
    mb.box(foh_x, foh_y - 0.25, 2.12, 1.55, 0.12, 0.22, SCREEN_GLOW)  # Illuminated FOH Displays!

    # 5) Upper Pavilion: Sections 800, 700, 600, 500, 400 (6 steeper raked tiers!)
    sec_upper = []
    span = (A_END - A_START - 0.16) / 5.0
    for k in range(5):
        u0 = A_START + 0.04 + k * (span + 0.03)
        u1 = u0 + span - 0.02
        sec_upper.append((u0, u1))
    for sa0, sa1 in sec_upper:
        for tier in range(6):
            r0 = 11.7 + tier * 0.96
            r1 = r0 + 0.84
            z_top = 1.25 + tier * 0.24
            mb.arc_wedge(BOWL_CX, BOWL_CY, 0.18, z_top, r0, r1, sa0, sa1, SEAT_UPPER, segs=5)

    # 6) ADA Viewing Pads flanking Sections 100/200 and 200/300 & Upper 400/700
    for aa, rr, zz in [(pi * 0.5 - 0.32, 9.8, 1.08), (pi * 0.5 + 0.32, 9.8, 1.08),
                       (pi * 0.5 - 0.56, 11.0, 1.32), (pi * 0.5 + 0.56, 11.0, 1.32)]:
        mb.box(BOWL_CX + rr * cos(aa), BOWL_CY + rr * sin(aa), zz, 0.95, 0.85, 0.16, ADA_CYAN, tilt_z=aa - pi * 0.5)

    return mb.build_mesh("Meadows_SeatingBowl_And_VIP", coll)


def build_colonnade_and_trusses(coll):
    """Structural rear steel columns (Xfinity back-row sightline pillars), curved colonnade & radial roof trusses."""
    mb = MeshBuilder()

    # 1) Famous Upper Pavilion Steel Support Columns (row around r=14.6 & perimeter colonnade r=18.0)
    for k in range(7):
        ang = A_START + 0.06 + (A_END - A_START - 0.12) * (k / 6.0)
        # Interior upper-pavilion columns (between 500/600/700 upper rows!)
        r_mid = 14.4
        mx, my = BOWL_CX + r_mid * cos(ang), BOWL_CY + r_mid * sin(ang)
        mb.rod((mx, my, 1.5), (mx, my, roof_arch_z(r_mid)), 0.14, STEEL_TRUSS, 8)
        # Exterior Rear Colonnade Masonry/Steel Arcade Pillars at r = 18.0!
        r_ext = 18.0
        ex, ey = BOWL_CX + r_ext * cos(ang), BOWL_CY + r_ext * sin(ang)
        mb.box(ex, ey, 3.6, 0.62, 0.62, 6.9, COLONNADE_TAN, tilt_z=ang - pi * 0.5)

    # 2) Curved Upper Colonnade Rim Arch Ring (the sweeping arc separating Pavilion from Lawn on user's map!)
    mb.arc_wedge(BOWL_CX, BOWL_CY, 6.55, 7.25, 17.55, 18.45, A_START - 0.02, A_END + 0.02, COLONNADE_TAN, segs=22)

    # 3) Dual Elevated Lawn Delay Video Screens mounted onto the Colonnade Rim facing the Lawn (+Y)!
    for sa in (pi * 0.5 - 0.36, pi * 0.5 + 0.36):
        sx = BOWL_CX + 18.35 * cos(sa)
        sy = BOWL_CY + 18.35 * sin(sa)
        tz = sa - pi * 0.5
        mb.box(sx, sy, 8.2, 2.8, 0.28, 1.65, STEEL_DARK, tilt_z=tz)
        mb.box(sx + 0.12 * cos(sa), sy + 0.12 * sin(sa), 8.2, 2.55, 0.10, 1.45, SCREEN_GLOW, tilt_z=tz)

    # 4) Overhead Structural Radial Steel Roof Trusses (anchored into Proscenium steel beam at r=2.3 -> Colonnade Ring!)
    for k in range(7):
        ang = A_START + 0.06 + (A_END - A_START - 0.12) * (k / 6.0)
        pts_r = [2.3, 6.2, 10.4, 14.4, 18.0]
        for idx in range(len(pts_r) - 1):
            ra, rb = pts_r[idx], pts_r[idx + 1]
            pa = (BOWL_CX + ra * cos(ang), BOWL_CY + ra * sin(ang), roof_arch_z(ra))
            pb = (BOWL_CX + rb * cos(ang), BOWL_CY + rb * sin(ang), roof_arch_z(rb))
            mb.rod(pa, pb, 0.16, STEEL_TRUSS, 6)
            # Lower chord beam + diagonal strut for authentic open truss look!
            mb.rod((pa[0], pa[1], pa[2] - 0.55), (pb[0], pb[1], pb[2] - 0.55), 0.11, STEEL_DARK, 6)
            mb.rod(pa, (pb[0], pb[1], pb[2] - 0.55), 0.08, STEEL_TRUSS, 5)
    # Cross Purlin Truss Rings connecting the radial trusses overhead
    for rp in (7.5, 11.5, 15.2):
        rz = roof_arch_z(rp)
        mb.arc_wedge(BOWL_CX, BOWL_CY, rz - 0.28, rz + 0.05, rp - 0.14, rp + 0.14, A_START, A_END, STEEL_TRUSS, segs=18)

    return mb.build_mesh("Meadows_ColonnadeAndSteelTrusses", coll)


def build_pavilion_roof_canopy(coll):
    """Signature white arched corrugated metal roof shell covering the 7,500-seat pavilion (cutaway-toggleable mesh!)."""
    mb = MeshBuilder()
    # Continuous smooth vaulted ribs from proscenium r=2.15 out to colonnade rim r=18.2
    strips = 7
    for s in range(strips):
        r0 = 2.15 + s * (16.05 / strips)
        r1 = 2.15 + (s + 1) * (16.05 / strips)
        z0 = roof_arch_z(r0) + 0.16
        z1 = roof_arch_z(r1) + 0.16
        mb.arc_wedge(BOWL_CX, BOWL_CY, z0, z0 + 0.22, r0, r1, A_START - 0.03, A_END + 0.03,
                     ROOF_WHITE, segs=22, z_slope_out=(z1, z1 + 0.22))
    # Clean front proscenium fascia lip
    z_f = roof_arch_z(2.15) + 0.16
    mb.arc_wedge(BOWL_CX, BOWL_CY, z_f - 0.28, z_f + 0.26, 2.05, 2.25, A_START - 0.03, A_END + 0.03, STEEL_DARK, segs=18)

    return mb.build_mesh("Meadows_PavilionRoofCanopy", coll)


def build_lawn_and_concourse_kiosks(coll):
    """Sloped green amphitheater Lawn, ADA Pad, Left/Right Access Stairs, White Crest Kiosks & Perimeter Trees."""
    mb = MeshBuilder()

    # 1) Massive Sloped General Admission Lawn Bowl (radial r = 18.6 -> 31.5)
    bands = 6
    for b in range(bands):
        r0 = 18.6 + b * (12.8 / bands)
        r1 = 18.6 + (b + 1) * (12.8 / bands)
        z0 = lawn_slope_z(r0)
        z1 = lawn_slope_z(r1)
        col = GRASS_LAWN if b % 2 == 0 else GRASS_DARK
        # Left & right halves divided by clean center concrete walkway
        mb.arc_wedge(BOWL_CX, BOWL_CY, 0.0, z0, r0, r1, A_START - 0.08, pi * 0.5 - 0.025, col, segs=10, z_slope_out=(0.0, z1))
        mb.arc_wedge(BOWL_CX, BOWL_CY, 0.0, z0, r0, r1, pi * 0.5 + 0.025, A_END + 0.08, col, segs=10, z_slope_out=(0.0, z1))
        # Center Walkway Path dividing the Lawn cleanly
        mb.arc_wedge(BOWL_CX, BOWL_CY, 0.0, z0 + 0.05, r0, r1, pi * 0.5 - 0.025, pi * 0.5 + 0.025, CONCRETE, segs=2, z_slope_out=(0.0, z1 + 0.05))

    # 2) Lawn ADA Viewing Platform + Left/Right Lawn Chair Rental & Concrete Access Staircases!
    ada_r, ada_a = 21.8, pi * 0.5 + 0.36
    ada_z = lawn_slope_z(ada_r) + 0.15
    mb.box(BOWL_CX + ada_r * cos(ada_a), BOWL_CY + ada_r * sin(ada_a), ada_z, 2.2, 1.8, 0.35, ADA_CYAN, tilt_z=ada_a - pi * 0.5)

    for sa, sx_dir in [(A_START - 0.12, 1.0), (A_END + 0.12, -1.0)]:
        # Concrete Stairway leading up to Lawn side wings (matching white stair icons on left/right of map!)
        for st in range(5):
            sr = 18.8 + st * 0.55
            sx = BOWL_CX + sr * cos(sa)
            sy = BOWL_CY + sr * sin(sa)
            mb.box(sx, sy, 0.25 + st * 0.35, 1.65, 0.55, 0.38, CONCRETE, tilt_z=sa - pi * 0.5)
    # Lawn Chair Rental red booth near left stair (matching site map!)
    mb.box(-14.2, 8.8, 1.35, 2.4, 1.35, 0.95, BRICK_RED, tilt_z=radians(-15))
    mb.gable_roof(-14.2, 8.8, 1.82, 2.6, 1.5, 0.55, ROOF_RED, tilt_z=radians(-15), along_x=True)

    # 3) Curved Row of White-Roofed Lawn Concession & Drink Kiosks along the upper crest (r = 31.6)
    kiosk_angles = [A_START + 0.05, A_START + 0.24, pi * 0.5 - 0.05, pi * 0.5 + 0.12, A_END - 0.24, A_END - 0.05]
    for ka in kiosk_angles:
        kr = 31.6
        kx, ky = BOWL_CX + kr * cos(ka), BOWL_CY + kr * sin(ka)
        kz = lawn_slope_z(kr)
        tz = ka - pi * 0.5
        mb.box(kx, ky, kz * 0.5 + 0.55, 2.6, 1.25, kz + 1.1, CONCRETE, tilt_z=tz)
        mb.gable_roof(kx, ky, kz + 1.1, 2.8, 1.45, 0.55, TENT_WHITE, tilt_z=tz, along_x=True)

    # 4) Perimeter Deciduous Trees framing the grassy amphitheater ridge (exact ring of green trees on site map!)
    for i in range(18):
        ta = (A_START - 0.16) + ((A_END + 0.16) - (A_START - 0.16)) * (i / 17.0)
        tr = 33.4 if i % 2 == 0 else 32.8
        tx, ty = BOWL_CX + tr * cos(ta), BOWL_CY + tr * sin(ta)
        tz = lawn_slope_z(tr)
        mb.rod((tx, ty, tz - 0.2), (tx, ty, tz + 1.4), 0.16, TREE_TRUNK, 6)
        mb.oval(tx, ty, tz + 2.1, 0.95, 0.95, 0.90, TREE_CANOPY, n=8, m=4)

    return mb.build_mesh("Meadows_LawnAndConcourseKiosks", coll)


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
                mat = bpy.data.materials.new(f"Meadows_Mat_{len(mats)}")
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
    coll = bpy.data.collections.new("MeadowsMusicTheatre")
    bpy.context.scene.collection.children.link(coll)

    objs = [
        build_site_plaza_and_gates(coll),
        build_stage_and_backstage(coll),
        build_seating_bowl_and_vip(coll),
        build_colonnade_and_trusses(coll),
        build_pavilion_roof_canopy(coll),
        build_lawn_and_concourse_kiosks(coll),
    ]
    apply_preview_materials(objs, emissive_hexes=(SCREEN_GLOW, LIGHT_PINK, LIGHT_AMBER, LIGHT_CYAN))

    bpy.ops.export_scene.gltf(
        filepath=str(OUT_DIR / "MeadowsMusicTheatre_Venue.glb"),
        export_format='GLB',
        export_apply=True,
        export_attributes=True,
    )
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_DIR / "MeadowsMusicTheatre_Venue.blend"))
    print("Saved MeadowsMusicTheatre_Venue.blend and .glb cleanly.")


if __name__ == "__main__":
    main()
