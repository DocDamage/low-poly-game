"""
WorldBuilder Working Asset: Animated Multi-Stage NASA Artemis SLS Rocket + Mobile Launcher (ML-1)
Exports NASA_WorkingRocket_And_LaunchPad.blend and .glb with:
- Cleanly parented separable stages:
    ML1_PlatformAndTower -> ML1_CrewAccessArm, ML1_CoreUmbilical_Upper, ML1_CoreUmbilical_Lower
    SLS_Vehicle_Root     -> SLS_CoreStage -> SLS_ExhaustPlume
                         -> SLS_SRB_Left, SLS_SRB_Right
                         -> SLS_ICPS_UpperStage -> SLS_Orion_Spacecraft -> (SLS_LaunchAbortTower, Orion_Solar_0..3)
    Pad_IgnitionSteamCloud
- Full keyframed animation (Frames 1..200 @ 24fps):
    f 1..24   : T-Minus Pre-Launch on ML-1 (Crew Access Arm & Umbilicals locked, Plume hidden)
    f 24..46  : Umbilical Swing-Arms & Crew Arm retract -78 deg; Pad Water Deluge Steam blooms; RS-25/SRB Ignition!
    f 46..135 : Liftoff & Tower Clear (accelerating climb along +Z)
    f 135..175: SRB Booster Separation (boosters pitch & fall outward) + Launch Abort Tower jettison
    f 175..200: Core Stage MECO / ICPS Separation + Orion Solar Wing Deployment!
"""
from math import cos, sin, pi, tau, radians
from pathlib import Path
import bpy
import bmesh
from mathutils import Vector, Euler

OUT_DIR = Path(r"f:\dev\lowpoly world\WorldBuilder\tools\blender\NASASpaceCenter")

STEEL_DARK = "2b333d"
STEEL_GREY = "586675"
STEEL_LIGHT = "8895a3"
ML_RED = "c83b2b"
CONCRETE = "cfd6dc"
CORE_ORANGE = "df6b22"
SRB_WHITE = "f0f3f7"
STRIPE_BLACK = "1d2128"
NOZZLE_DARK = "2a2e36"
SOLAR_BLUE = "204894"
STEAM_WHITE = "e4eaf0"

FLAME_CORE = "fff099"
FLAME_OUTER = "ff7b1c"
BEACON_RED = "ff3b30"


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

    def build_mesh(self, name, collection, parent=None, loc=(0.0, 0.0, 0.0)):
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
        obj.location = loc
        if parent is not None:
            obj.parent = parent
        self.verts.clear()
        self.faces.clear()
        self.colors.clear()
        return obj


def build_mobile_launcher(coll):
    """Build ML-1 Platform + Lattice Tower + 3 Hinge-Pivoted Swing Arms."""
    mb = MeshBuilder()

    # Ground Support Pedestals & ML-1 Blast Deck (open central flame exhaust hole!)
    mb.box(0.0, 0.0, 0.12, 14.0, 14.0, 0.24, CONCRETE)
    for px in (-4.4, 4.4):
        for py in (-4.2, 4.2):
            mb.box(px, py, 0.85, 1.35, 1.35, 1.25, STEEL_DARK)
    # 4 Blast Deck Slabs enclosing central 3.8 x 2.8 exhaust opening at X=0, Y=0!
    mb.box(-3.6, 0.0, 1.85, 3.8, 10.2, 0.82, STEEL_GREY)       # West Deck (supports Tower!)
    mb.box(3.8, 0.0, 1.85, 3.4, 10.2, 0.82, STEEL_GREY)        # East Deck
    mb.box(0.1, 3.2, 1.85, 4.0, 3.8, 0.82, STEEL_GREY)         # North Deck
    mb.box(0.1, -3.2, 1.85, 4.0, 3.8, 0.82, STEEL_GREY)        # South Deck

    # Hold-Down Clamps bracketing SRBs at Z = 2.26
    for hx in (-1.42, 1.42):
        mb.box(hx, 0.85, 2.48, 0.45, 0.55, 0.52, ML_RED)
        mb.box(hx, -0.85, 2.48, 0.45, 0.55, 0.52, ML_RED)

    # Tall 380-ft-proportion Lattice Umbilical Tower on West Deck (X = -4.0, Y = 0.0, Z = 2.26..24.2)
    tx, ty = -4.0, 0.0
    corners = [(-1.0, -1.1), (1.0, -1.1), (1.0, 1.1), (-1.0, 1.1)]
    for cx_o, cy_o in corners:
        mb.rod((tx + cx_o, ty + cy_o, 2.2), (tx + cx_o, ty + cy_o, 23.6), 0.14, STEEL_GREY, 6)
    # Central Elevator Core + Red & Grey Cross Bracing Bays
    mb.box(tx - 0.35, ty, 12.6, 0.75, 0.85, 20.8, STEEL_DARK)
    levels = 9
    for lv in range(levels):
        z0 = 2.4 + lv * 2.35
        z1 = z0 + 2.35
        bcol = ML_RED if lv % 2 == 0 else STEEL_GREY
        for k in range(4):
            ax, ay = corners[k]
            bx, by = corners[(k + 1) % 4]
            mb.rod((tx + ax, ty + ay, z1), (tx + bx, ty + by, z1), 0.08, bcol, 5)
            mb.rod((tx + ax, ty + ay, z0), (tx + bx, ty + by, z1), 0.06, bcol, 5)
    # Top Lightning Mast + Glowing Red Aviation Beacon on ML-1 Tower!
    mb.tapered_cyl(tx, ty, 23.6, 26.8, 0.22, 0.05, SRB_WHITE, segs=8)
    mb.oval(tx, ty, 26.95, 0.20, 0.20, 0.20, BEACON_RED, n=8, m=4)

    ml_tower = mb.build_mesh("ML1_PlatformAndTower", coll)

    # Swing Arm 1: Crew Access Arm + White Room (hinge at X=-3.0, Z=19.2 -> reaches Orion hatch at X=-0.55!)
    mb_arm = MeshBuilder()
    mb_arm.box(1.15, 0.0, 0.0, 2.35, 0.52, 0.62, SRB_WHITE)
    mb_arm.box(2.38, 0.0, 0.0, 0.58, 0.78, 0.84, SRB_WHITE)   # Pad White Room Docking Collar!
    crew_arm = mb_arm.build_mesh("ML1_CrewAccessArm", coll, parent=ml_tower, loc=(-3.0, 0.0, 19.2))

    # Swing Arm 2: Upper Cryogenic ICPS Umbilical (hinge at X=-3.0, Z=15.6)
    mb_u = MeshBuilder()
    mb_u.box(1.10, 0.0, 0.0, 2.25, 0.32, 0.28, ML_RED)
    umb_upper = mb_u.build_mesh("ML1_CoreUmbilical_Upper", coll, parent=ml_tower, loc=(-3.0, 0.0, 15.6))

    # Swing Arm 3: Lower Core Stage Umbilical (hinge at X=-3.0, Z=10.2)
    mb_l = MeshBuilder()
    mb_l.box(1.05, 0.0, 0.0, 2.15, 0.34, 0.30, ML_RED)
    umb_lower = mb_l.build_mesh("ML1_CoreUmbilical_Lower", coll, parent=ml_tower, loc=(-3.0, 0.0, 10.2))

    return ml_tower, [crew_arm, umb_upper, umb_lower]


def build_sls_working_rocket(coll):
    """Build multi-stage separable Artemis SLS Block 1 Rocket seated cleanly on ML-1 at Z=2.26."""
    root = bpy.data.objects.new("SLS_Vehicle_Root", None)
    coll.objects.link(root)
    root.location = (0.0, 0.0, 2.26)

    # 1) Stage 1: Orange Cryogenic Core Stage + Intertank Stripes + 4 RS-25 Engines (Z_local = 0.0..12.2)
    mb = MeshBuilder()
    mb.tapered_cyl(0.0, 0.0, 0.95, 11.9, 0.85, 0.85, CORE_ORANGE, segs=14)   # Main LH2/LOX Orange Tank
    mb.tapered_cyl(0.0, 0.0, 10.6, 11.2, 0.87, 0.87, STRIPE_BLACK, segs=14)  # Intertank Roll Band
    mb.tapered_cyl(0.0, 0.0, 11.9, 12.6, 0.85, 0.62, SRB_WHITE, segs=14)     # Launch Vehicle Stage Adapter
    mb.tapered_cyl(0.0, 0.0, 0.55, 0.95, 0.88, 0.85, SRB_WHITE, segs=14)     # White Engine Boat-tail
    # 4 RS-25 Engine Bells cleanly recessed/suspended at Z_local = 0.0..0.55!
    for ex, ey in [(-0.34, -0.34), (0.34, -0.34), (0.34, 0.34), (-0.34, 0.34)]:
        mb.tapered_cyl(ex, ey, 0.05, 0.55, 0.24, 0.12, NOZZLE_DARK, segs=10)
        mb.oval(ex, ey, 0.08, 0.16, 0.16, 0.05, FLAME_CORE, n=8, m=3)
    core = mb.build_mesh("SLS_CoreStage", coll, parent=root)

    # 2) Twin 5-Segment White Solid Rocket Boosters (SRB_Left / SRB_Right at X = ±1.42)
    srbs = []
    for side, sx in (("Left", -1.42), ("Right", 1.42)):
        mb_s = MeshBuilder()
        mb_s.tapered_cyl(0.0, 0.0, 0.0, 0.72, 0.52, 0.38, SRB_WHITE, segs=12)      # Aft flared booster skirt
        mb_s.tapered_cyl(0.0, 0.0, 0.72, 8.65, 0.42, 0.42, SRB_WHITE, segs=12)     # 5-segment white stack
        for bz in (2.2, 4.1, 6.0, 7.9):
            mb_s.tapered_cyl(0.0, 0.0, bz, bz + 0.18, 0.43, 0.43, STRIPE_BLACK, segs=12)
        mb_s.tapered_cyl(0.0, 0.0, 8.65, 9.85, 0.42, 0.05, SRB_WHITE, segs=12)     # Pointed nose cone!
        # Attachment struts bridging cleanly into Core Stage center!
        strap_x = 0.56 if sx < 0 else -0.56
        mb_s.rod((strap_x * 0.65, 0.0, 1.5), (strap_x, 0.0, 1.5), 0.10, STEEL_GREY, 6)
        mb_s.rod((strap_x * 0.65, 0.0, 8.0), (strap_x, 0.0, 8.0), 0.10, STEEL_GREY, 6)
        srbs.append(mb_s.build_mesh(f"SLS_SRB_{side}", coll, parent=root, loc=(sx, 0.0, 0.0)))

    # 3) ICPS Upper Cryogenic Stage (Z_local = 12.6..15.2)
    mb_u = MeshBuilder()
    mb_u.tapered_cyl(0.0, 0.0, 0.0, 0.35, 0.30, 0.15, NOZZLE_DARK, segs=10)        # RL10 Nozzle
    mb_u.tapered_cyl(0.0, 0.0, 0.35, 1.85, 0.62, 0.62, SRB_WHITE, segs=12)
    mb_u.tapered_cyl(0.0, 0.0, 1.20, 1.45, 0.63, 0.63, STRIPE_BLACK, segs=12)
    mb_u.tapered_cyl(0.0, 0.0, 1.85, 2.55, 0.62, 0.55, CORE_ORANGE, segs=12)
    icps = mb_u.build_mesh("SLS_ICPS_UpperStage", coll, parent=root, loc=(0.0, 0.0, 12.6))

    # 4) Orion Spacecraft (ESM + Crew Module at Z_local = 15.15) + 4 Hinged Solar Wings!
    mb_o = MeshBuilder()
    mb_o.tapered_cyl(0.0, 0.0, 0.0, 0.85, 0.55, 0.55, SRB_WHITE, segs=12)          # European Service Module
    mb_o.tapered_cyl(0.0, 0.0, 0.85, 1.65, 0.62, 0.25, STEEL_LIGHT, segs=12)       # Orion Crew Capsule
    mb_o.box(0.0, 0.42, 1.18, 0.24, 0.10, 0.18, STRIPE_BLACK)                      # Capsule windows
    orion = mb_o.build_mesh("SLS_Orion_Spacecraft", coll, parent=icps, loc=(0.0, 0.0, 2.55))

    # 4 Hinged Solar Panels anchored at Orion ESM perimeter (Z=0.45, R=0.56 -> unfold downward/outward!)
    solar_wings = []
    for k in range(4):
        ang = k * tau / 4 + pi * 0.25
        mb_w = MeshBuilder()
        mb_w.box(0.0, 0.0, -0.58, 0.34, 0.05, 1.12, SOLAR_BLUE)  # Extends downward along ESM when folded!
        wing = mb_w.build_mesh(
            f"Orion_SolarWing_{k}",
            coll,
            parent=orion,
            loc=(0.56 * cos(ang), 0.56 * sin(ang), 0.68),
        )
        wing.rotation_euler = (0.0, 0.0, ang)
        solar_wings.append((wing, ang))

    # 5) Launch Abort System (LAS) Escape Tower above Orion!
    mb_t = MeshBuilder()
    mb_t.tapered_cyl(0.0, 0.0, 0.0, 0.72, 0.60, 0.22, SRB_WHITE, segs=12)          # Boost Protective Cover
    mb_t.tapered_cyl(0.0, 0.0, 0.72, 2.25, 0.18, 0.04, SRB_WHITE, segs=10)         # Escape Solid Motor Spire
    las = mb_t.build_mesh("SLS_LaunchAbortTower", coll, parent=orion, loc=(0.0, 0.0, 1.15))

    # 6) Modular Exhaust Plumes (Center RS-25 plume on CoreStage; Side Plumes on each SRB so they extinguish at sep!)
    mb_pc = MeshBuilder()
    mb_pc.tapered_cyl(0.0, 0.0, -7.8 * 0.55, 0.0, 1.35, 0.62, FLAME_OUTER, segs=10)
    mb_pc.tapered_cyl(0.0, 0.0, -7.8, -7.8 * 0.35, 0.22, 1.05, FLAME_CORE, segs=10)
    mb_pc.oval(0.0, 0.0, -0.35, 0.58, 0.58, 0.42, FLAME_CORE, n=8, m=3)
    core_plume = mb_pc.build_mesh("SLS_CorePlume", coll, parent=core, loc=(0.0, 0.0, 0.0))

    srb_plumes = []
    for side, srb_obj in (("Left", srbs[0]), ("Right", srbs[1])):
        mb_ps = MeshBuilder()
        mb_ps.tapered_cyl(0.0, 0.0, -6.8 * 0.55, 0.0, 1.15, 0.48, FLAME_OUTER, segs=10)
        mb_ps.tapered_cyl(0.0, 0.0, -6.8, -6.8 * 0.35, 0.20, 0.90, FLAME_CORE, segs=10)
        mb_ps.oval(0.0, 0.0, -0.30, 0.46, 0.46, 0.38, FLAME_CORE, n=8, m=3)
        srb_plumes.append(mb_ps.build_mesh(f"SLS_SRBPlume_{side}", coll, parent=srb_obj, loc=(0.0, 0.0, 0.0)))

    # 7) Pad Deluge Steam Cloud Ring (erupts from Flame Trench opening at Z=1.5 during Ignition/Liftoff!)
    mb_st = MeshBuilder()
    for i in range(10):
        a = i * tau / 10
        r = 2.6 + (i % 2) * 1.1
        rad = 1.25 + (i % 3) * 0.35
        mb_st.oval(r * cos(a), r * sin(a) * 1.35, 0.45 + (i % 2) * 0.3, rad * 1.2, rad, rad * 0.72, STEAM_WHITE, n=8, m=4)
    steam = mb_st.build_mesh("Pad_IgnitionSteamCloud", coll, parent=None, loc=(0.0, 0.0, 1.25))

    return root, core, srbs[0], srbs[1], icps, orion, solar_wings, las, core_plume, srb_plumes, steam


def animate_launch_sequence(swing_arms, rocket_parts):
    """Bake a crisp 200-frame RocketLaunchSequence animation across Swing Arms, Stages, Plumes & Steam."""
    root, core, srb_l, srb_r, icps, orion, solar_wings, las, core_plume, srb_plumes, steam = rocket_parts
    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = 200
    scene.render.fps = 24

    def kf(ob, prop, frame, val):
        setattr(ob, prop, val)
        ob.keyframe_insert(data_path=prop, frame=frame)

    # 1) Crew Access Arm & Cryo Umbilicals retract cleanly away (-78 deg around Z) before liftoff!
    for idx, arm in enumerate(swing_arms):
        delay = idx * 4
        kf(arm, "rotation_euler", 1, (0.0, 0.0, 0.0))
        kf(arm, "rotation_euler", 20 + delay, (0.0, 0.0, 0.0))
        kf(arm, "rotation_euler", 42 + delay, (0.0, 0.0, radians(-78.0)))
        kf(arm, "rotation_euler", 200, (0.0, 0.0, radians(-78.0)))

    # 2) Pad Water Deluge Steam blooms at ignition (f 30..105) then dissipates!
    kf(steam, "scale", 1, (0.001, 0.001, 0.001))
    kf(steam, "scale", 28, (0.001, 0.001, 0.001))
    kf(steam, "scale", 48, (1.15, 1.15, 0.95))
    kf(steam, "scale", 88, (1.45, 1.45, 1.15))
    kf(steam, "scale", 130, (0.001, 0.001, 0.001))

    # 3) Engine Ignition Exhaust Plumes: Core stays lit to MECO; Twin SRB plumes cut off cleanly at f 136 separation!
    kf(core_plume, "scale", 1, (0.001, 0.001, 0.001))
    kf(core_plume, "scale", 32, (0.001, 0.001, 0.001))
    kf(core_plume, "scale", 46, (1.0, 1.0, 1.0))
    kf(core_plume, "scale", 90, (1.15, 1.15, 1.25))
    kf(core_plume, "scale", 168, (1.0, 1.0, 1.0))
    kf(core_plume, "scale", 174, (0.001, 0.001, 0.001))

    for sp in srb_plumes:
        kf(sp, "scale", 1, (0.001, 0.001, 0.001))
        kf(sp, "scale", 32, (0.001, 0.001, 0.001))
        kf(sp, "scale", 46, (1.0, 1.0, 1.0))
        kf(sp, "scale", 90, (1.10, 1.10, 1.20))
        kf(sp, "scale", 132, (1.0, 1.0, 1.0))
        kf(sp, "scale", 137, (0.001, 0.001, 0.001))

    # 4) Main Stack Liftoff along +Z (accelerating smooth ascent f 48..200!)
    climb = [
        (1, 2.26), (48, 2.26), (62, 5.2), (85, 16.5), (110, 34.0), (135, 56.0), (165, 84.0), (200, 118.0)
    ]
    for fr, z_val in climb:
        kf(root, "location", fr, (0.0, 0.0, z_val))

    # 5) Twin SRB Booster Separation (detach cleanly outward + tilt back starting frame 135!)
    for srb, dir_x in ((srb_l, -1.0), (srb_r, 1.0)):
        base_x = dir_x * 1.42
        kf(srb, "location", 1, (base_x, 0.0, 0.0))
        kf(srb, "rotation_euler", 1, (0.0, 0.0, 0.0))
        kf(srb, "location", 135, (base_x, 0.0, 0.0))
        kf(srb, "rotation_euler", 135, (0.0, 0.0, 0.0))
        kf(srb, "location", 165, (base_x + dir_x * 3.8, 0.0, -5.5))
        kf(srb, "rotation_euler", 165, (0.0, radians(-22.0 * dir_x), 0.0))
        kf(srb, "location", 200, (base_x + dir_x * 9.5, 0.0, -24.0))
        kf(srb, "rotation_euler", 200, (0.0, radians(-48.0 * dir_x), 0.0))

    # 6) Launch Abort System Jettison + ICPS/Orion Upper Stage Separation + Solar Deploy!
    kf(las, "location", 1, (0.0, 0.0, 1.15))
    kf(las, "location", 142, (0.0, 0.0, 1.15))
    kf(las, "location", 175, (1.8, 0.0, 12.5))
    kf(las, "rotation_euler", 142, (0.0, 0.0, 0.0))
    kf(las, "rotation_euler", 175, (0.0, radians(28.0), 0.0))

    kf(icps, "location", 1, (0.0, 0.0, 12.6))
    kf(icps, "location", 165, (0.0, 0.0, 12.6))
    kf(icps, "location", 200, (0.0, 0.0, 22.0))  # Separates cleanly ahead of Core Stage!

    # Orion Solar Wings unfold 90 deg outward from body during Trans-Lunar Injection!
    for wing, ang in solar_wings:
        kf(wing, "rotation_euler", 1, (0.0, 0.0, ang))
        kf(wing, "rotation_euler", 170, (0.0, 0.0, ang))
        # Hinge outward perpendicular to ESM cylinder along radial direction!
        eul_open = Euler((0.0, 0.0, ang), 'XYZ').to_matrix() @ Euler((0.0, radians(-88.0), 0.0), 'XYZ').to_matrix()
        kf(wing, "rotation_euler", 195, eul_open.to_euler())

    scene.frame_set(1)


def hex_to_linear(h):
    return tuple((int(h[k:k + 2], 16) / 255.0) ** 2.2 for k in (0, 2, 4))


def apply_preview_materials(objs, emissive_hexes=()):
    emissive_lin = {tuple(round(c, 3) for c in hex_to_linear(h)) for h in emissive_hexes}
    mats = {}
    for obj in objs:
        if obj.type != 'MESH':
            continue
        me = obj.data
        ca = me.color_attributes.active_color
        for poly in me.polygons:
            r, g, b, _ = ca.data[poly.loop_start].color
            rgb = (r ** 2.2, g ** 2.2, b ** 2.2)
            key = tuple(round(c, 4) for c in rgb)
            if key not in mats:
                mat = bpy.data.materials.new(f"SLS_Mat_{len(mats)}")
                mat.diffuse_color = (*rgb, 1.0)
                if not mat.node_tree:
                    mat.use_nodes = True
                bsdf = mat.node_tree.nodes.get("Principled BSDF") if mat.node_tree else None
                if bsdf:
                    bsdf.inputs["Base Color"].default_value = (*rgb, 1.0)
                    bsdf.inputs["Roughness"].default_value = 0.83
                    if tuple(round(c, 3) for c in rgb) in emissive_lin:
                        bsdf.inputs["Emission Color"].default_value = (*rgb, 1.0)
                        bsdf.inputs["Emission Strength"].default_value = 4.2
                mats[key] = mat
            mat = mats[key]
            if mat.name not in [m.name for m in me.materials]:
                me.materials.append(mat)
            poly.material_index = me.materials.find(mat.name)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    coll = bpy.data.collections.new("SLSLaunchSystem")
    bpy.context.scene.collection.children.link(coll)

    ml_tower, swing_arms = build_mobile_launcher(coll)
    rocket_parts = build_sls_working_rocket(coll)
    animate_launch_sequence(swing_arms, rocket_parts)
    apply_preview_materials(list(bpy.data.objects), emissive_hexes=(FLAME_CORE, FLAME_OUTER, BEACON_RED))

    bpy.ops.export_scene.gltf(
        filepath=str(OUT_DIR / "NASA_WorkingRocket_And_LaunchPad.glb"),
        export_format='GLB',
        export_apply=False,
        export_attributes=True,
        export_animations=True,
    )
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_DIR / "NASA_WorkingRocket_And_LaunchPad.blend"))
    print("Saved animated NASA_WorkingRocket_And_LaunchPad.blend and .glb cleanly.")


if __name__ == "__main__":
    main()
