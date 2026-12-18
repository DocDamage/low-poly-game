"""Rigged Low-Poly Medieval Knight in WorldBuilder Character Style (Blender 5.3).

Features:
  - Authentic WorldBuilder proportions & expressive face (open-faced sculpted helm,
    NO bucket cylinder or boxy torso blocks like legacy placeholder knights).
  - Contoured articulated steel/gold plate armor, pauldrons, gauntlets, tassets,
    greaves, sabatons, and crimson cape weighted cleanly to an 11-bone skeleton.
  - Strict 11-bone humanoid armature matching the game's standard rig:
      Hips, Chest, Head, Arm_L, Hand_L, Arm_R, Hand_R, Thigh_L, Calf_L, Thigh_R, Calf_R
  - Live 2-bone IK constraints on all 4 limbs (Hand_L, Hand_R, Calf_L, Calf_R) driven
    by external Empty IK & pole targets so Blender IK works while bone count stays 11.
  - Separate Sword (Knight_Sword -> Hand_R) & Curved Heater Shield (Knight_Shield -> Hand_L)
    bone-parented cleanly to the gauntlet fists.

Outputs:
  tools/blender/KnightRig/Knight_Rigged_IK.blend
  tools/blender/KnightRig/Knight_Rigged_IK.glb
  tools/blender/KnightRig/knight_hero_front.png
  tools/blender/KnightRig/knight_profile_back.png
  tools/blender/KnightRig/knight_props_closeup.png
  tools/blender/KnightRig/knight_ik_pose_test.png

Run with:
  blender --background --factory-startup --python-exit-code 1 --python tools/blender/KnightRig/build_knight.py
"""

from math import cos, pi, radians, sin, tau
from pathlib import Path
import bpy
import bmesh
from mathutils import Euler, Matrix, Vector

HERE = Path(__file__).resolve().parent

# --- Authentic WorldBuilder Palette (Hex + Finish prefix: m=metal, s=satin, d=matte) ---
INK = "s:221d28"
SKIN = "d:edb18c"
BLUSH = "d:d88269"
HAIR = "d:4c3224"
IRIS = "s:4482b8"
EYE_WHITE = "s:fffaf2"
EYE_GLINT = "s:e6f6ff"
MOUTH_COL = "d:884637"

STEEL = "m:cfd6e2"
STEEL_MID = "m:9aa4b4"
STEEL_DARK = "m:4b5362"
GOLD = "m:ebb84d"
GOLD_DEEP = "m:b8832c"

CRIMSON = "d:a8262e"
CRIMSON_DARK = "d:7a1b22"
NAVY = "d:1e3554"
NAVY_SATIN = "s:23426b"
CRIMSON_SATIN = "s:b52b34"
LEATHER = "s:5e3824"
LEATHER_DARK = "s:3a2217"
OAK = "d:855836"


def hex_lin(h):
    code = h.split(":", 1)[1] if ":" in h else h
    return tuple((int(code[k:k + 2], 16) / 255.0) ** 2.2 for k in (0, 2, 4))


def split_col(spec):
    if isinstance(spec, tuple):
        col_str, shade = spec
    else:
        col_str, shade = spec, 1.0
    fin, code = col_str.split(":", 1) if ":" in col_str else ("d", col_str)
    return fin, code, shade


def get_material(finish):
    names = {"d": "Knight_Matte", "s": "Knight_Satin", "m": "Knight_Metal"}
    name = names[finish]
    mat = bpy.data.materials.get(name)
    if mat:
        return mat
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    tree = mat.node_tree
    bsdf = tree.nodes["Principled BSDF"]
    vcol = tree.nodes.new("ShaderNodeVertexColor")
    vcol.layer_name = "Color"
    tree.links.new(vcol.outputs[0], bsdf.inputs["Base Color"])
    cfg = {
        "d": (0.84, 0.00, 0.25),
        "s": (0.36, 0.08, 0.35),
        "m": (0.24, 0.80, 0.55),
    }[finish]
    bsdf.inputs["Roughness"].default_value = cfg[0]
    bsdf.inputs["Metallic"].default_value = cfg[1]
    bsdf.inputs["Specular IOR Level"].default_value = cfg[2]
    return mat


class MeshRigBuilder:
    """Low-poly surface/lathe/box builder tracking per-vertex bone weights & material finish."""

    def __init__(self):
        self.verts = []
        self.v_weights = []
        self.faces = []
        self.face_cols = []
        self._active_w = {"Hips": 1.0}

    def set_weights(self, w_dict):
        total = sum(w_dict.values()) or 1.0
        self._active_w = {k: v / total for k, v in w_dict.items() if v > 0.0}

    def add_vert(self, co, w_override=None):
        idx = len(self.verts)
        self.verts.append(tuple(co))
        self.v_weights.append(dict(w_override if w_override is not None else self._active_w))
        return idx

    def quad(self, pts, col):
        idx = [self.add_vert(p) for p in pts]
        self.faces.append(tuple(idx))
        self.face_cols.append(col)

    def surface(self, rows, col, closed=True, caps=True, row_weights=None):
        n = len(rows[0])
        base = len(self.verts)
        for k, row in enumerate(rows):
            rw = row_weights[k] if row_weights else None
            for pt in row:
                self.add_vert(pt, rw)
        for k in range(len(rows) - 1):
            for j in range(n if closed else n - 1):
                i = base + n * k
                a = i + j
                b = i + (j + 1) % n
                self.faces.append((a, b, b + n, a + n))
                self.face_cols.append(col)
        if caps and closed:
            self.faces.append(tuple(base + i for i in reversed(range(n))))
            self.faces.append(tuple(base + (len(rows) - 1) * n + i for i in range(n)))
            self.face_cols.extend([col, col])

    def lathe(self, rings, col, n=16, caps=True, row_weights=None):
        """rings: [(x, y, z, rx, ry), ...] or [(z, rx, ry, y_off, x_off), ...]."""
        rows = []
        for entry in rings:
            z, rx, ry = entry[0], entry[1], entry[2]
            yo = entry[3] if len(entry) > 3 else 0.0
            xo = entry[4] if len(entry) > 4 else 0.0
            rows.append([
                (xo + rx * cos(t * tau / n), yo + ry * sin(t * tau / n), z)
                for t in range(n)
            ])
        self.surface(rows, col, closed=True, caps=caps, row_weights=row_weights)

    def oval(self, x, y, z, rx, ry, rz, col, tilt=(0.0, 0.0, 0.0), n=12, m=6):
        rot = Euler(tilt, "XYZ").to_matrix()
        rows = []
        for j in range(m + 1):
            phi = (j / m - 0.5) * 3.04
            row = []
            for i in range(n):
                a = i * tau / n
                v = rot @ Vector((rx * cos(phi) * cos(a), ry * cos(phi) * sin(a), rz * sin(phi)))
                row.append((x + v.x, y + v.y, z + v.z))
            rows.append(row)
        self.surface(rows, col, closed=True, caps=True)

    def strand(self, path, col, n=6):
        rows = []
        for i, pt in enumerate(path):
            x, y, z, r = pt
            p_next = Vector(path[min(i + 1, len(path) - 1)][:3])
            p_prev = Vector(path[max(i - 1, 0)][:3])
            tan = (p_next - p_prev)
            if tan.length < 1e-6:
                tan = Vector((0, 0, 1))
            tan.normalize()
            u = tan.cross(Vector((0, 1, 0)))
            if u.length < 0.05:
                u = tan.cross(Vector((1, 0, 0)))
            u.normalize()
            v = tan.cross(u)
            rows.append([
                tuple(Vector((x, y, z)) + r * (u * cos(tau * j / n) + v * sin(tau * j / n)))
                for j in range(n)
            ])
        self.surface(rows, col, closed=True, caps=True)

    def rbox(self, x, y, z, sx, sy, sz, col, bevel=0.0, rot=(0.0, 0.0, 0.0)):
        r = Euler(rot, "XYZ").to_matrix()
        hx, hy, hz = sx * 0.5, sy * 0.5, sz * 0.5
        if bevel > 0.0:
            b = min(bevel, hx * 0.45, hy * 0.45, hz * 0.45)
            rings = [
                (-hz, hx - b, hy - b),
                (-hz + b, hx, hy),
                (hz - b, hx, hy),
                (hz, hx - b, hy - b),
            ]
            rows = []
            for rz, rx, ry in rings:
                pts = [(-rx, -ry, rz), (rx, -ry, rz), (rx, ry, rz), (-rx, ry, rz)]
                rows.append([tuple(Vector((x, y, z)) + r @ Vector(p)) for p in pts])
            self.surface(rows, col, closed=True, caps=True)
        else:
            corners = [
                (-hx, -hy, -hz), (hx, -hy, -hz), (hx, hy, -hz), (-hx, hy, -hz),
                (-hx, -hy,  hz), (hx, -hy,  hz), (hx, hy,  hz), (-hx, hy,  hz),
            ]
            pts = [tuple(Vector((x, y, z)) + r @ Vector(p)) for p in corners]
            base = len(self.verts)
            for p in pts:
                self.add_vert(p)
            for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4),
                      (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
                self.faces.append(tuple(base + k for k in f))
                self.face_cols.append(col)

    def build_object(self, name, coll, bone_names=()):
        me = bpy.data.meshes.new(name)
        me.from_pydata(self.verts, [], self.faces)

        fin_slots = {}
        mat_indices = []
        for c in self.face_cols:
            fin, _, _ = split_col(c)
            if fin not in fin_slots:
                fin_slots[fin] = len(me.materials)
                me.materials.append(get_material(fin))
            mat_indices.append(fin_slots[fin])
        me.polygons.foreach_set("material_index", mat_indices)
        me.polygons.foreach_set("use_smooth", [False] * len(me.polygons))

        cattr = me.color_attributes.new(name="Color", type="FLOAT_COLOR", domain="CORNER")
        me.color_attributes.active_color = cattr
        loop_cols = []
        for f, c in zip(self.faces, self.face_cols):
            _, hex_c, shade = split_col(c)
            lin = hex_lin(hex_c)
            rgba = (lin[0] * shade, lin[1] * shade, lin[2] * shade, 1.0)
            loop_cols.extend(rgba * len(f))
        cattr.data.foreach_set("color", loop_cols)

        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
        bm.to_mesh(me)
        bm.free()
        me.update()

        obj = bpy.data.objects.new(name, me)
        coll.objects.link(obj)

        if bone_names:
            vgroups = {bn: obj.vertex_groups.new(name=bn) for bn in bone_names}
            buckets = {}
            for vi, wdict in enumerate(self.v_weights):
                for bn, w in wdict.items():
                    if bn in vgroups and w > 0.001:
                        buckets.setdefault((bn, round(w, 4)), []).append(vi)
            for (bn, w), vis in buckets.items():
                vgroups[bn].add(vis, w, "REPLACE")
        return obj


def _head_pt(local_pt):
    """Map harbor_cast Head-local coord (scale 1.13 around (0,0,1.340)) to world."""
    return (
        local_pt[0] * 1.13,
        local_pt[1] * 1.13,
        1.340 + local_pt[2] * 1.13,
    )


def build_knight_body(m):
    """Build articulated WorldBuilder-style knight armor + expressive face across 11 bone regions."""
    # --- 1. EXPRESSIVE WORLDBUILDER FACE + OPEN-VISOR SALLET/BARBUTE HELM (Head) ---
    m.set_weights({"Head": 1.0})
    s_lathe = [
        (0.000, 0.063, 0.066, 0.035), (0.026, 0.143, 0.131, 0.033),
        (0.088, 0.219, 0.180, 0.023), (0.150, 0.258, 0.212, 0.012),
        (0.238, 0.266, 0.223, 0.003), (0.337, 0.254, 0.215, 0.000),
        (0.433, 0.212, 0.182, 0.000), (0.483, 0.143, 0.124, 0.000),
        (0.506, 0.081, 0.076, 0.000),
    ]
    m.lathe([(1.340 + z * 1.13, rx * 1.13, ry * 1.13, yo * 1.13, 0.0) for z, rx, ry, yo in s_lathe], SKIN, n=22)

    for s in (-1, 1):
        # Ears + blush
        ex, ey, ez = _head_pt((s * 0.256, 0.0, 0.16))
        m.oval(ex, ey, ez, 0.054, 0.040, 0.074, SKIN, n=10, m=5)
        bx, by, bz = _head_pt((s * 0.156, 0.182, 0.129))
        m.oval(bx, by, bz, 0.046, 0.011, 0.020, BLUSH, tilt=(0.0, 0.12 * s, 0.0), n=10, m=4)
        # Signature large glistening eyes
        ix, iy, iz = _head_pt((s * 0.105, 0.206, 0.201))
        m.oval(ix, iy, iz, 0.053, 0.027, 0.080, INK, n=14, m=7)
        m.oval(ix, iy + 0.022, iz - 0.012, 0.037, 0.009, 0.056, IRIS, n=12, m=5)
        m.oval(ix, iy + 0.031, iz + 0.002, 0.025, 0.006, 0.045, INK, n=10, m=5)
        m.oval(ix - 0.014, iy + 0.039, iz + 0.035, 0.015, 0.004, 0.016, EYE_WHITE, n=8, m=4)
        m.oval(ix + 0.017, iy + 0.033, iz - 0.031, 0.007, 0.004, 0.007, EYE_GLINT, n=6, m=4)
        # Expressive brow
        m.strand([
            (*_head_pt((s * 0.050, 0.213, 0.278)), 0.007),
            (*_head_pt((s * 0.093, 0.207, 0.295)), 0.017),
            (*_head_pt((s * 0.141, 0.186, 0.293)), 0.014),
            (*_head_pt((s * 0.170, 0.166, 0.280)), 0.004),
        ], (HAIR, 0.85), n=6)

    # Nose + warm determined smile
    nx, ny, nz = _head_pt((0.0, 0.219, 0.145))
    m.oval(nx, ny, nz, 0.036, 0.034, 0.027, SKIN, n=10, m=5)
    m.strand([
        (*_head_pt((-0.042, 0.205, 0.092)), 0.004),
        (*_head_pt((-0.017, 0.210, 0.085)), 0.006),
        (*_head_pt(( 0.017, 0.210, 0.085)), 0.006),
        (*_head_pt(( 0.042, 0.205, 0.094)), 0.004),
    ], MOUTH_COL, n=6)

    # Neat sculpted fringe hair curving cleanly across forehead under helm rim + sideburns
    for k in range(-3, 4):
        a = k * 0.16
        m.oval(sin(a) * 0.175, 0.228 - 0.042 * abs(k), 1.665 - 0.008 * abs(k), 0.056, 0.036, 0.044, HAIR,
               tilt=(0.15, a * 0.35, 0.0), n=8, m=4)
    for s in (-1, 1):
        m.oval(s * 0.280, 0.06, 1.59, 0.042, 0.068, 0.105, HAIR, tilt=(0.0, 0.14 * s, 0.0), n=8, m=4)

    # Sculpted Open-Visor Gothic Sallet / Barbute Helm (leaves face crisp & open!)
    # Sweeping crown shell covering upper forehead, sides, and dipping at rear neck
    helm_cols = 20
    helm_rings = [
        (0.275, 0.312, 0.268, 0.000, 0.040, 0.155, -0.04),   # brow edge / rear neck dip
        (0.355, 0.316, 0.274, -0.006, 0.018, 0.040, 0.00),   # mid temple
        (0.455, 0.288, 0.248, -0.008, 0.000, 0.000, 0.00),   # upper dome
        (0.528, 0.210, 0.180, -0.012, 0.000, 0.000, 0.00),   # dome crown
        (0.565, 0.085, 0.075, -0.015, 0.000, 0.000, 0.00),   # apex ridge
    ]
    rows = []
    for rz, rx, ry, yo, brow_v, rear_drop, tilt_x in helm_rings:
        row = []
        for i in range(helm_cols):
            ang = i * tau / helm_cols
            ca, sa = cos(ang), sin(ang)
            front = max(0.0, sa)
            back = max(0.0, -sa)
            z_off = brow_v * (front ** 1.4) * (1.0 - 0.65 * abs(ca)) - rear_drop * (back ** 1.3)
            px = rx * ca * (1.04 if sa < 0 else 0.99)
            py = yo + ry * sa * (1.08 if sa < 0 else 0.98)
            pz = 1.340 + (rz + z_off) * 1.13
            row.append((px, py, pz))
        rows.append(row)
    m.surface(rows, STEEL, closed=True, caps=True)

    # Raised gold Gothic brow trim & articulated peaked open visor brow!
    visor_arc = []
    for k in range(-6, 7):
        u = k / 6.0
        ang = pi * 0.5 + u * 1.25
        vx = 0.345 * cos(ang)
        vy = 0.02 + 0.305 * sin(ang) + 0.055 * (1.0 - abs(u))
        vz = 1.340 + (0.315 + 0.095 * (1.0 - abs(u))) * 1.13
        visor_arc.append((vx, vy, vz, 0.020))
    m.strand(visor_arc, GOLD, n=8)
    # Hinged upper visor wings flared backward at temples with gold boss rivets
    for s in (-1, 1):
        m.rbox(s * 0.318, 0.02, 1.67, 0.045, 0.14, 0.095, STEEL_MID, bevel=0.012,
               rot=(radians(22), radians(-10 * s), radians(-12 * s)))
        m.oval(s * 0.342, 0.01, 1.65, 0.022, 0.026, 0.026, GOLD, n=8, m=4)
        # Contoured beveled cheek-guards framing jawline cleanly (face wide open!)
        m.rbox(s * 0.275, 0.08, 1.50, 0.042, 0.16, 0.18, STEEL, bevel=0.012,
               rot=(radians(14), radians(10 * s), radians(-22 * s)))
        m.rbox(s * 0.258, 0.14, 1.49, 0.020, 0.04, 0.15, GOLD, bevel=0.004,
               rot=(radians(14), radians(10 * s), radians(-22 * s)))
    # Contoured single Gothic sallet lobster-tail sweeping cleanly behind the neck
    tail_rows = []
    for k, (ty, tz, tw, tx_off) in enumerate((
        (-0.225, 1.545, 0.255, 0.00),
        (-0.265, 1.485, 0.275, 0.00),
        (-0.310, 1.425, 0.290, 0.00),
    )):
        pts_out = [
            (tw * cos(pi * 1.15 + u * pi * 0.70), ty - 0.04 * (1.0 - abs(2 * u - 1)), tz)
            for u in (k2 / 6.0 for k2 in range(7))
        ]
        tail_rows.append(pts_out)
    m.surface(tail_rows, STEEL_MID, closed=False, caps=False)
    # Gold border along sallet tail hem
    m.strand([(p[0], p[1] - 0.006, p[2], 0.012) for p in tail_rows[-1]], GOLD, n=6)
    # Central steel helm comb & golden plume ferrule + sweeping crimson plume!
    crest_pts = []
    for k in range(8):
        u = k / 7.0
        crest_pts.append((
            0.0,
            0.22 - u * 0.56,
            1.80 + 0.21 * sin(u * pi * 0.85) - u * 0.14,
            0.022 + 0.010 * sin(u * pi),
        ))
    m.strand(crest_pts, GOLD, n=8)
    plume_pts = []
    for k in range(10):
        u = k / 9.0
        plume_pts.append((
            0.0,
            0.12 - u * 0.62,
            1.96 + 0.14 * sin(u * pi * 0.9) - u * 0.28,
            0.040 + 0.048 * sin(u * pi * 0.78),
        ))
    m.strand(plume_pts, CRIMSON, n=10)

    # --- 2. CONTOURED CUIRASS, GORGET, HERALDIC TRIM & CAPE (Chest + Hips blend) ---
    # Quilted navy gambeson torso base (Chest)
    m.set_weights({"Chest": 1.0})
    m.lathe([
        (0.798, 0.210, 0.162, 0.0), (0.875, 0.198, 0.155, 0.008),
        (1.045, 0.232, 0.184, 0.012), (1.205, 0.254, 0.192, 0.010),
        (1.295, 0.222, 0.168, 0.0), (1.355, 0.128, 0.118, 0.0),
    ], NAVY, n=18)

    # Sculpted steel cuirass with angled pectoral facet & cinched wasp waist (NOT a box!)
    cuirass_rings = [
        (0.840, 0.208, 0.158, 0.005, 0.020),
        (0.945, 0.202, 0.154, 0.012, 0.025),
        (1.105, 0.252, 0.196, 0.024, 0.048),
        (1.225, 0.262, 0.198, 0.018, 0.036),
        (1.300, 0.215, 0.165, 0.000, 0.010),
    ]
    c_rows = []
    for rz, rx, ry, yo, ridge in cuirass_rings:
        row = []
        for i in range(18):
            a = i * tau / 18
            ca, sa = cos(a), sin(a)
            # Subtle peaked breastbone crest along center-front (+Y)
            prow = ridge * (max(0.0, sa) ** 3)
            row.append((rx * ca, yo + ry * sa + prow, rz))
        c_rows.append(row)
    m.surface(c_rows, STEEL, closed=True, caps=True)

    # Gold trim piping along cuirass lower waist + flush engraved royal chevron/cross crest!
    m.lathe([(0.835, 0.214, 0.164, 0.005), (0.865, 0.214, 0.164, 0.005)], GOLD, n=18)
    # Flush heraldic V-chevron crest hugging cuirass front prow (prow Y ~ 0.268)
    m.strand([
        (-0.135, 0.205, 1.155, 0.014),
        (-0.068, 0.246, 1.105, 0.015),
        ( 0.000, 0.268, 1.060, 0.018),
        ( 0.068, 0.246, 1.105, 0.015),
        ( 0.135, 0.205, 1.155, 0.014),
    ], GOLD, n=6)
    m.strand([
        (0.000, 0.252, 1.195, 0.014),
        (0.000, 0.268, 1.115, 0.016),
        (0.000, 0.252, 1.005, 0.014),
    ], GOLD, n=6)
    m.oval(0.0, 0.272, 1.120, 0.034, 0.016, 0.038, CRIMSON_SATIN, n=8, m=4)
    # Beveled steel gorget collar + shoulder cape clasps
    m.lathe([(1.280, 0.185, 0.155, 0.0), (1.335, 0.152, 0.135, 0.0), (1.365, 0.136, 0.126, 0.0)], STEEL_MID, n=16)
    m.lathe([(1.325, 0.158, 0.140, 0.0), (1.352, 0.152, 0.135, 0.0)], GOLD, n=16)
    for s in (-1, 1):
        m.oval(s * 0.145, 0.155, 1.285, 0.034, 0.024, 0.034, GOLD, n=8, m=4)

    # Softly weighted draped crimson cape (sweeps cleanly behind torso & shield clear!)
    cape_specs = [
        (1.295, 0.15, -0.175, 0.016, {"Chest": 1.0}),
        (1.120, 0.22, -0.240, 0.016, {"Chest": 0.90, "Hips": 0.10}),
        (0.880, 0.28, -0.295, 0.016, {"Chest": 0.70, "Hips": 0.30}),
        (0.640, 0.34, -0.345, 0.015, {"Chest": 0.45, "Hips": 0.55}),
        (0.420, 0.39, -0.395, 0.014, {"Chest": 0.30, "Hips": 0.70}),
    ]
    cape_rows = []
    cape_rw = []
    for cz, cw, cy, thick, cw_dict in cape_specs:
        # 5 across front surface + 5 across back surface for thick closed cloth ribbon
        front_pts = [
            (-cw + (2 * cw) * (k / 4.0), cy - 0.04 * (abs(k - 2) / 2.0), cz)
            for k in range(5)
        ]
        back_pts = [
            (cw - (2 * cw) * (k / 4.0), cy - thick - 0.04 * (abs(2 - k) / 2.0), cz)
            for k in range(5)
        ]
        cape_rows.append(front_pts + back_pts)
        cape_rw.append(cw_dict)
    m.surface(cape_rows, CRIMSON, closed=True, caps=True, row_weights=cape_rw)

    # --- 3. BELT, HIP GUARD & LAYERED TASSETS (Hips) ---
    m.set_weights({"Hips": 1.0})
    m.lathe([(0.715, 0.218, 0.170, 0.002), (0.818, 0.212, 0.165, 0.004)], NAVY, n=18)
    m.lathe([(0.778, 0.228, 0.178, 0.004), (0.836, 0.228, 0.178, 0.004)], LEATHER, n=18)
    m.rbox(0.0, 0.184, 0.808, 0.088, 0.032, 0.072, GOLD, bevel=0.008)
    # Contoured thigh tasset armor flaps + center crimson surcoat apron
    for s in (-1, 1):
        for tier, tz, tw, th in ((0, 0.725, 0.165, 0.105), (1, 0.640, 0.150, 0.095)):
            m.rbox(s * (0.145 + tier * 0.008), 0.105 - tier * 0.005, tz, tw, 0.13, th,
                   STEEL if tier == 0 else STEEL_MID, bevel=0.015,
                   rot=(radians(-8), radians(16 * s), radians(24 * s)))
        m.rbox(s * 0.158, 0.158, 0.596, 0.145, 0.022, 0.020, GOLD, bevel=0.005,
               rot=(radians(-8), radians(16 * s), radians(24 * s)))
    # Front split surcoat tabard apron
    m.rbox(0.0, 0.168, 0.665, 0.155, 0.032, 0.24, CRIMSON, bevel=0.008, rot=(radians(-6), 0.0, 0.0))
    m.rbox(0.0, 0.182, 0.665, 0.032, 0.016, 0.21, GOLD, bevel=0.004, rot=(radians(-6), 0.0, 0.0))

    # --- 4. UPPER ARMS & LAYERED PAULDRONS (Arm_L / Arm_R) ---
    for s, tag in ((1, "L"), (-1, "R")):
        m.set_weights({f"Arm_{tag}": 1.0})
        sx, sy, sz = 0.214 * s, 0.0, 1.222
        # Tapered inner sleeve + steel rerebrace tube down to elbow
        m.lathe([
            (sz + 0.035, 0.052, 0.056, 0.0, sx),
            (sz - 0.040, 0.088, 0.092, 0.0, sx),
            (sz - 0.160, 0.080, 0.084, -0.006, sx),
            (0.952, 0.072, 0.076, -0.012, sx),
        ], STEEL_DARK, n=14)
        # Upper-arm steel rerebrace plate collar
        m.lathe([
            (sz - 0.105, 0.086, 0.088, -0.005, sx),
            (sz - 0.205, 0.082, 0.084, -0.008, sx),
        ], STEEL_MID, n=14)
        # 3-Tier sculpted spherical-arch Pauldron + brass piping + stud
        for tier, (dz, rx, ry, rz, col) in enumerate((
            (0.020, 0.118, 0.132, 0.078, STEEL),
            (-0.042, 0.108, 0.118, 0.052, STEEL_MID),
            (-0.092, 0.098, 0.106, 0.040, STEEL),
        )):
            m.oval(sx + s * 0.038, sy, sz + dz, rx, ry, rz, col, tilt=(0.0, radians(14 * s), 0.0), n=12, m=6)
        m.oval(sx + s * 0.045, sy, sz + 0.035, 0.028, 0.028, 0.028, GOLD, n=8, m=4)
        m.lathe([(sz - 0.105, 0.102, 0.110, 0.0, sx + s * 0.030),
                 (sz - 0.085, 0.106, 0.114, 0.0, sx + s * 0.030)], GOLD, n=14)

        # --- 5. ELBOW COUTER, VAMBRACE & C-GRIP GAUNTLET FIST (Hand_L / Hand_R) ---
        m.set_weights({f"Hand_{tag}": 1.0})
        ex, ey, ez = 0.214 * s, -0.012, 0.952
        # Flared elbow couter cop cupping -Y (back of elbow)
        m.oval(ex + s * 0.020, ey - 0.028, ez, 0.084, 0.078, 0.072, STEEL, n=12, m=6)
        m.oval(ex + s * 0.078, ey - 0.022, ez, 0.024, 0.052, 0.052, GOLD, n=10, m=5)
        # Tapered fluted steel vambrace forearm down to wrist
        m.lathe([
            (ez + 0.012, 0.074, 0.076, ey, ex),
            (0.840, 0.072, 0.074, ey * 0.5, ex),
            (0.745, 0.064, 0.066, 0.0, ex),
        ], STEEL, n=14)
        # Flared gold-trimmed gauntlet cuff + armor plate guard
        m.lathe([(0.735, 0.066, 0.068, 0.0, ex), (0.768, 0.084, 0.086, 0.0, ex)], STEEL_MID, n=14)
        m.lathe([(0.758, 0.086, 0.088, 0.0, ex), (0.775, 0.088, 0.090, 0.0, ex)], GOLD, n=14)
        # Sculpted C-grip gauntlet fist centered at fist pivot (fx, 0.0, 0.702)
        fx, fy, fz = ex, 0.0, 0.702
        # Back-of-hand armored metacarpal plate (outer +/-X) & leather palm core
        m.oval(fx, fy, fz, 0.054, 0.056, 0.068, LEATHER_DARK, n=10, m=5)
        m.rbox(fx + s * 0.024, fy + 0.005, fz + 0.006, 0.036, 0.074, 0.082, STEEL, bevel=0.008)
        m.rbox(fx + s * 0.028, fy + 0.036, fz + 0.010, 0.028, 0.022, 0.068, GOLD, bevel=0.004)
        # Curled armored fingers wrapping around grip axis + opposing armored thumb
        m.oval(fx + s * 0.005, fy + 0.044, fz - 0.008, 0.044, 0.026, 0.052, STEEL_MID, n=8, m=4)
        m.oval(fx - s * 0.038, fy + 0.032, fz + 0.026, 0.024, 0.032, 0.036, STEEL,
               tilt=(radians(20), radians(-25 * s), 0.0), n=8, m=4)

        # --- 6. THIGHS & CUISSE PLATES (Thigh_L / Thigh_R) ---
        m.set_weights({f"Thigh_{tag}": 1.0})
        tx = 0.094 * s
        m.lathe([
            (0.840, 0.106, 0.122, 0.0, tx),
            (0.680, 0.104, 0.116, 0.004, tx),
            (0.550, 0.096, 0.104, 0.008, tx),
            (0.438, 0.088, 0.094, 0.012, tx),
        ], STEEL_DARK, n=14)
        # Contoured curved front thigh cuisse + gold knee border
        m.rbox(tx + s * 0.012, 0.036, 0.610, 0.158, 0.125, 0.275, STEEL, bevel=0.026,
               rot=(radians(-3), 0.0, radians(-8 * s)))
        m.rbox(tx + s * 0.012, 0.086, 0.485, 0.145, 0.028, 0.024, GOLD, bevel=0.004)

        # --- 7. POLEYN KNEE COP, GREAVE & SABATON BOOT (Calf_L / Calf_R) ---
        m.set_weights({f"Calf_{tag}": 1.0})
        kx, ky, kz = tx, 0.012, 0.438
        # Sculpted winged poleyn knee armor cupping +Y front of knee
        m.oval(kx, ky + 0.068, kz, 0.084, 0.072, 0.086, STEEL, n=12, m=6)
        m.oval(kx + s * 0.076, ky + 0.026, kz, 0.026, 0.056, 0.056, GOLD, n=10, m=4)
        # Tapered faceted steel greave shin guard over dark boot shaft
        m.lathe([
            (0.455, 0.092, 0.096, ky, kx),
            (0.285, 0.088, 0.092, ky * 0.5, kx),
            (0.115, 0.080, 0.084, 0.0, kx),
        ], STEEL_MID, n=14)
        m.rbox(kx, 0.052, 0.275, 0.124, 0.076, 0.265, STEEL, bevel=0.022)
        # Articulated multi-lame sabaton foot armor resting firmly on Z = 0.0!
        m.lathe([
            (0.000, 0.094, 0.150, 0.048, kx),
            (0.032, 0.098, 0.156, 0.050, kx),
            (0.092, 0.084, 0.122, 0.038, kx),
        ], STEEL_DARK, n=14)
        for seg, (sy_p, sz_p, sw, sl, sh) in enumerate((
            (0.055, 0.078, 0.155, 0.105, 0.060),
            (0.115, 0.058, 0.140, 0.090, 0.054),
            (0.172, 0.042, 0.112, 0.072, 0.044),
        )):
            m.rbox(kx, sy_p, sz_p, sw, sl, sh, STEEL if seg % 2 == 0 else STEEL_MID, bevel=0.014,
                   rot=(radians(12 + seg * 5), 0.0, 0.0))


def build_sword_prop(coll):
    """Build Knight_Sword centered at grip origin (0,0,0), blade along +Y (forward from grip!).
    Wait: Blender BONE parent puts child origin at Hand_R TAIL (fist center), with:
      Bone +X = World +X
      Bone +Y = Down the forearm (Shoulder -> Wrist -> Ground = -Z world!)
      Bone +Z = Back of forearm (+Y or -Y world depending on roll).
    Keeping Sword blade along local +Y (or +Z/-Z?) -> let's build sword cleanly along **local +Z**
    and rotate the parented sword cleanly so the pommel points toward wrist and blade points forward (+Y world)!
    """
    m = MeshRigBuilder()
    m.set_weights({})
    # Grip centered at (0, 0, 0): -Z = pommel end, +Z = crossguard & blade tip
    # Ribbed dark leather grip (-0.115 .. +0.105)
    m.lathe([
        (-0.115, 0.022, 0.026), (-0.065, 0.024, 0.028), (0.000, 0.027, 0.031),
        (0.065, 0.025, 0.029), (0.105, 0.024, 0.028),
    ], LEATHER_DARK, n=10)
    m.lathe([(-0.008, 0.030, 0.034), (0.008, 0.030, 0.034)], GOLD_DEEP, n=10)
    # Octangular chamfered wheel pommel
    m.lathe([
        (-0.180, 0.015, 0.012), (-0.162, 0.052, 0.028),
        (-0.135, 0.056, 0.030), (-0.115, 0.032, 0.026),
    ], GOLD, n=10)
    # Swept arched gold crossguard with ecusson & flared finial tips
    m.rbox(0.0, 0.0, 0.122, 0.250, 0.044, 0.036, GOLD, bevel=0.008)
    m.rbox(0.0, 0.0, 0.122, 0.088, 0.056, 0.048, GOLD_DEEP, bevel=0.008)
    for sx in (-1, 1):
        m.rbox(sx * 0.125, 0.0, 0.134, 0.056, 0.036, 0.028, GOLD, bevel=0.006, rot=(0.0, radians(-22 * sx), 0.0))
        m.oval(sx * 0.155, 0.0, 0.144, 0.024, 0.024, 0.024, GOLD, n=8, m=4)
    # Beveled diamond-section steel blade with central recessed fuller & sharp tapered tip
    blade_rings = [
        (0.140, [(0.0, -0.022), (0.044, 0.0), (0.0, 0.022), (-0.044, 0.0)]),
        (0.450, [(0.0, -0.020), (0.040, 0.0), (0.0, 0.020), (-0.040, 0.0)]),
        (0.860, [(0.0, -0.016), (0.031, 0.0), (0.0, 0.016), (-0.031, 0.0)]),
        (1.015, [(0.0, -0.008), (0.014, 0.0), (0.0, 0.008), (-0.014, 0.0)]),
        (1.065, [(0.0, -0.001), (0.002, 0.0), (0.0, 0.001), (-0.002, 0.0)]),
    ]
    rows = [[(px, py, z) for px, py in profile] for z, profile in blade_rings]
    m.surface(rows, STEEL, closed=True, caps=True)
    # Central darker fuller ridge running up lower 2/3 of blade
    m.rbox(0.0, 0.0, 0.48, 0.018, 0.026, 0.62, STEEL_MID, bevel=0.002)
    return m.build_object("Knight_Sword", coll)


def build_shield_prop(coll):
    """Build curved low-poly Heater Knight_Shield centered at forearm grip bar (0,0,0).
    Inside Shield local space:
      +X = outward shield face (away from arm toward world +X/outer flank)
      +Y = forward edge, -Y = rear edge, +Z = top rim, -Z = bottom point.
    """
    m = MeshRigBuilder()
    m.set_weights({})

    # Curved 5-col x 6-row heater shield slab (gentle curve around forearm, tapering to point at bottom)
    z_specs = [
        (0.320, 0.250, 0.065),
        (0.200, 0.248, 0.064),
        (0.040, 0.232, 0.058),
        (-0.120, 0.192, 0.045),
        (-0.260, 0.115, 0.024),
        (-0.365, 0.022, 0.006),
    ]
    front_rows = []
    back_rows = []
    for sz, hw, curve_d in z_specs:
        frow, brow = [], []
        for c in range(7):
            u = (c / 6.0) * 2.0 - 1.0
            sy = u * hw
            sx_out = 0.095 + curve_d * (1.0 - u * u)
            sx_in = sx_out - 0.028
            frow.append((sx_out, sy, sz))
            brow.append((sx_in, sy, sz))
        front_rows.append(frow)
        back_rows.append(brow)

    # Outer royal navy shield field, inner oak backing, and edge cap loops
    m.surface(front_rows, NAVY_SATIN, closed=False, caps=False)
    m.surface([list(reversed(r)) for r in back_rows], OAK, closed=False, caps=False)
    # Build perimeter bevel rim + brass studs cleanly around heater outline!
    outline = []
    for r in range(len(z_specs)):
        outline.append((front_rows[r][-1], back_rows[r][-1]))
    for r in reversed(range(len(z_specs))):
        outline.append((front_rows[r][0], back_rows[r][0]))
    for k in range(len(z_specs) - 1):
        # Right edge face
        m.quad((front_rows[k][-1], front_rows[k + 1][-1], back_rows[k + 1][-1], back_rows[k][-1]), STEEL)
        # Left edge face
        m.quad((front_rows[k + 1][0], front_rows[k][0], back_rows[k][0], back_rows[k + 1][0]), STEEL)
    # Top rim face
    for c in range(6):
        m.quad((front_rows[0][c], front_rows[0][c + 1], back_rows[0][c + 1], back_rows[0][c]), STEEL)
    # Bottom tip cap
    m.quad((front_rows[-1][0], front_rows[-1][-1], back_rows[-1][-1], back_rows[-1][0]), STEEL)

    # Raised steel border trim & brass rivets along left/right/top shield contour
    for s_side in (-1, 1):
        rim_path = []
        for sz, hw, curve_d in z_specs:
            u = 0.94 * s_side
            sy = u * hw
            sx = 0.104 + curve_d * (1.0 - u * u)
            rim_path.append((sx, sy, sz, 0.016))
        m.strand(rim_path, STEEL, n=6)
        for sz, hw, curve_d in z_specs[1:-1]:
            u = 0.86 * s_side
            m.oval(0.108 + curve_d * (1.0 - u * u), u * hw, sz, 0.014, 0.016, 0.016, GOLD, n=6, m=4)
    # Top gold border bar + heraldic crimson quarter & gold cross/chevron emblem on face!
    top_path = [
        (0.104 + 0.065 * (1.0 - ((c / 6.0) * 2.0 - 1.0) ** 2), ((c / 6.0) * 2.0 - 1.0) * 0.245, 0.312, 0.017)
        for c in range(7)
    ]
    m.strand(top_path, STEEL, n=6)
    m.rbox(0.156, 0.0, 0.015, 0.016, 0.050, 0.56, GOLD, bevel=0.004)
    m.rbox(0.156, 0.0, 0.100, 0.016, 0.38, 0.050, GOLD, bevel=0.004)
    # Conical gold central shield boss pointing along +X
    bx0, bx1, by0, bz0 = 0.158, 0.205, 0.0, 0.040
    r_boss = 0.068
    ring_b0 = [(bx0, by0 + r_boss * cos(k * tau / 10), bz0 + r_boss * sin(k * tau / 10)) for k in range(10)]
    ring_b1 = [(bx1, by0 + 0.012 * cos(k * tau / 10), bz0 + 0.012 * sin(k * tau / 10)) for k in range(10)]
    m.surface([ring_b0, ring_b1], GOLD, closed=True, caps=True)

    # Back face: forearm cradle straps at upper forearm (z=+0.15) & hand grip bar right at (0, 0, 0)!
    m.rbox(0.055, -0.02, 0.15, 0.028, 0.065, 0.040, LEATHER, bevel=0.005)
    m.rbox(0.055,  0.02, 0.15, 0.028, 0.065, 0.040, LEATHER, bevel=0.005)
    m.rbox(0.015,  0.00, 0.00, 0.026, 0.140, 0.028, LEATHER_DARK, bevel=0.005)
    # Struts connecting grip bar (x=0.015) cleanly to inner oak backing (x=0.115)
    for gy in (-0.062, 0.062):
        m.rbox(0.065, gy, 0.00, 0.105, 0.022, 0.024, STEEL_DARK, bevel=0.004)

    return m.build_object("Knight_Shield", coll)


def build_11bone_ik_armature(coll):
    """Build strict 11-bone humanoid armature matching WorldBuilder rig + live 4-limb IK."""
    arm_data = bpy.data.armatures.new("Knight_Rig_Data")
    arm_data.display_type = "STICK"
    arm_obj = bpy.data.objects.new("Knight_Rig", arm_data)
    coll.objects.link(arm_obj)
    arm_obj.show_in_front = True

    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm_data.edit_bones

    def add_bone(name, head, tail, parent=None, connected=False):
        b = eb.new(name)
        b.head = head
        b.tail = tail
        if parent:
            b.parent = eb[parent]
            b.use_connect = connected
        return b

    # Exact 11 bones: Hips, Chest, Head, Arm_L, Hand_L, Arm_R, Hand_R, Thigh_L, Calf_L, Thigh_R, Calf_R
    # Micro pre-bend (0.012m) at elbows (-Y) & knees (+Y) guarantees deterministic 2-bone IK bend!
    add_bone("Hips",    (0.000, 0.000, 0.798), (0.000, 0.000, 0.960))
    add_bone("Chest",   (0.000, 0.000, 0.798), (0.000, 0.000, 1.340), parent="Hips")
    add_bone("Head",    (0.000, 0.000, 1.340), (0.000, 0.000, 1.840), parent="Chest", connected=True)

    for s, tag in ((1, "L"), (-1, "R")):
        add_bone(f"Arm_{tag}",   (0.214 * s,  0.000, 1.222), (0.214 * s, -0.012, 0.952), parent="Chest")
        add_bone(f"Hand_{tag}",  (0.214 * s, -0.012, 0.952), (0.214 * s,  0.000, 0.702), parent=f"Arm_{tag}", connected=True)
        add_bone(f"Thigh_{tag}", (0.094 * s,  0.000, 0.798), (0.094 * s,  0.012, 0.438), parent="Hips")
        add_bone(f"Calf_{tag}",  (0.094 * s,  0.012, 0.438), (0.094 * s,  0.000, 0.078), parent=f"Thigh_{tag}", connected=True)

    bpy.ops.object.mode_set(mode="OBJECT")
    assert len(arm_data.bones) == 11, f"Expected 11 bones, got {len(arm_data.bones)}"

    # Create external Empty IK targets & poles so bone count stays strictly 11!
    ik_root = bpy.data.objects.new("Knight_IK_Controls", None)
    coll.objects.link(ik_root)

    def make_empty(ename, loc, size=0.08, shape="PLAIN_AXES"):
        e = bpy.data.objects.new(ename, None)
        e.empty_display_type = shape
        e.empty_display_size = size
        e.location = loc
        e.parent = ik_root
        coll.objects.link(e)
        return e

    targets = {}
    for s, tag in ((1, "L"), (-1, "R")):
        targets[f"IK_Hand_{tag}"] = make_empty(f"IK_Hand_{tag}", (0.214 * s, 0.000, 0.702), 0.11, "SPHERE")
        targets[f"Pole_Elbow_{tag}"] = make_empty(f"Pole_Elbow_{tag}", (0.340 * s, -0.450, 0.952), 0.07, "SINGLE_ARROW")
        targets[f"IK_Foot_{tag}"] = make_empty(f"IK_Foot_{tag}", (0.094 * s, 0.000, 0.078), 0.11, "CUBE")
        targets[f"Pole_Knee_{tag}"] = make_empty(f"Pole_Knee_{tag}", (0.140 * s, 0.500, 0.438), 0.07, "SINGLE_ARROW")

    bpy.ops.object.mode_set(mode="POSE")
    pb = arm_obj.pose.bones

    def add_ik(bone_name, target_empty, pole_empty, pole_deg):
        con = pb[bone_name].constraints.new("IK")
        con.name = f"IK_{bone_name}"
        con.target = target_empty
        con.pole_target = pole_empty
        con.pole_angle = radians(pole_deg)
        con.chain_count = 2
        con.use_stretch = False
        return con

    # Calibrated pole angles matching Blender's IK solver so elbows point back (-Y) and knees forward (+Y)
    arm_ik_L = add_ik("Hand_L", targets["IK_Hand_L"], targets["Pole_Elbow_L"], 0.0)
    arm_ik_R = add_ik("Hand_R", targets["IK_Hand_R"], targets["Pole_Elbow_R"], 180.0)
    leg_ik_L = add_ik("Calf_L", targets["IK_Foot_L"], targets["Pole_Knee_L"], 90.0)
    leg_ik_R = add_ik("Calf_R", targets["IK_Foot_R"], targets["Pole_Knee_R"], 90.0)

    # Auto-calibrate each pole_angle at neutral rest so rest joint drift is < 0.002 m!
    bpy.context.view_layer.update()
    for bname, con, expect_sign_y in (
        ("Hand_L", arm_ik_L, -1.0),
        ("Hand_R", arm_ik_R, -1.0),
        ("Calf_L", leg_ik_L, +1.0),
        ("Calf_R", leg_ik_R, +1.0),
    ):
        best_deg, best_score = 0.0, 999.0
        parent_b = pb[bname].parent.name
        rest_head = Vector(arm_data.bones[bname].head_local)
        for deg in range(-180, 180, 5):
            con.pole_angle = radians(deg)
            bpy.context.view_layer.update()
            cur_head = (arm_obj.matrix_world @ pb[bname].matrix) @ Vector((0, 0, 0))
            err = (cur_head - rest_head).length
            if err < best_score:
                best_score = err
                best_deg = deg
        con.pole_angle = radians(best_deg)
        bpy.context.view_layer.update()
        cur_head = (arm_obj.matrix_world @ pb[bname].matrix) @ Vector((0, 0, 0))
        print(f"Calibrated {con.name}: pole_angle={best_deg} deg (rest elbow/knee drift={(cur_head - rest_head).length:.5f}m, y={cur_head.y:.4f})")

    bpy.ops.object.mode_set(mode="OBJECT")
    return arm_obj, targets


def attach_prop_to_bone(prop_obj, arm_obj, bone_name, local_offset, local_euler):
    """Properly bone-parent separate prop mesh to a deform bone (tail = fist center)."""
    prop_obj.parent = arm_obj
    prop_obj.parent_type = "BONE"
    prop_obj.parent_bone = bone_name
    prop_obj.matrix_parent_inverse = Matrix.Identity(4)
    # In Blender parent_type='BONE' (with use_relative_parent=False default), child origin is at bone TAIL!
    # Bone +Y runs from head to tail (down forearm). When bone is vertical (-Z world), Bone +Y aligns with -Z world!
    prop_obj.location = local_offset
    prop_obj.rotation_euler = local_euler


def setup_rest_and_ik_test_poses(arm_obj, targets):
    """Keyframe Frame 1 (Neutral Rest/Ready Pose) & Frame 24 (Heroic IK Guard Stance)."""
    scene = bpy.context.scene
    pb = arm_obj.pose.bones

    # Frame 1: Clean neutral A/Rest pose
    scene.frame_set(1)
    for b in pb:
        b.location = (0, 0, 0)
        b.rotation_mode = "XYZ"
        b.rotation_euler = (0, 0, 0)
        b.keyframe_insert(data_path="location", frame=1)
        b.keyframe_insert(data_path="rotation_euler", frame=1)
    targets["IK_Hand_R"].location = (-0.255, 0.035, 0.708)
    targets["IK_Hand_L"].location = ( 0.250, 0.020, 0.705)
    targets["IK_Foot_R"].location = (-0.094, 0.000, 0.078)
    targets["IK_Foot_L"].location = ( 0.094, 0.000, 0.078)
    for t in targets.values():
        t.keyframe_insert(data_path="location", frame=1)

    # Frame 24: Heroic Combat Guard driven via IK targets + Hips/Chest!
    scene.frame_set(24)
    pb["Hips"].location = (0.0, 0.0, -0.055)
    pb["Hips"].rotation_euler = (radians(5), radians(-4), radians(-12))
    pb["Chest"].rotation_euler = (radians(6), radians(3), radians(8))
    pb["Head"].rotation_euler = (radians(-6), 0.0, radians(6))
    for bname in ("Hips", "Chest", "Head"):
        pb[bname].keyframe_insert(data_path="location", frame=24)
        pb[bname].keyframe_insert(data_path="rotation_euler", frame=24)

    # Move Right Sword Hand IK forward & up into high ready guard; Left Shield Hand sweeping across chest!
    targets["IK_Hand_R"].location = (-0.34, 0.34, 1.02)
    targets["IK_Hand_L"].location = ( 0.20, 0.36, 0.92)
    targets["Pole_Elbow_R"].location = (-0.54, -0.28, 0.92)
    targets["Pole_Elbow_L"].location = ( 0.56, -0.25, 0.88)
    targets["IK_Foot_R"].location = (-0.15, -0.14, 0.085)
    targets["IK_Foot_L"].location = ( 0.14,  0.16, 0.085)
    targets["Pole_Knee_R"].location = (-0.18, 0.45, 0.42)
    targets["Pole_Knee_L"].location = ( 0.18, 0.65, 0.42)
    # Give sword fist dynamic guard pitch & roll left forearm so right-side-up shield faces front!
    pb["Hand_R"].rotation_mode = "XYZ"
    pb["Hand_R"].rotation_euler = (radians(-15), radians(-12), radians(-12))
    pb["Hand_R"].keyframe_insert(data_path="rotation_euler", frame=24)
    pb["Hand_L"].rotation_mode = "XYZ"
    pb["Hand_L"].rotation_euler = (0.0, radians(36), 0.0)
    pb["Hand_L"].keyframe_insert(data_path="rotation_euler", frame=24)
    for t in targets.values():
        t.keyframe_insert(data_path="location", frame=24)

    scene.frame_set(1)


def stage_scene():
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 64
    scene.cycles.use_denoising = True
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"

    world = bpy.data.worlds.new("Knight_World")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (*hex_lin("b5c8d8"), 1.0)
    bg.inputs[1].default_value = 0.85

    sun = bpy.data.lights.new("Sun", type="SUN")
    sun.energy = 3.2
    sun.angle = 0.03
    sun.color = hex_lin("fff5e4")
    so = bpy.data.objects.new("Sun", sun)
    scene.collection.objects.link(so)
    so.location = (6.0, -8.0, 12.0)
    so.rotation_euler = Euler((radians(52), radians(10), radians(25)), "XYZ")

    # Subtle matte floor disc (hidden during GLB export)
    fm = MeshRigBuilder()
    fm.lathe([(-0.02, 1.4, 1.4), (0.00, 1.4, 1.4)], "d:9ba6b2", n=28)
    floor = fm.build_object("Preview_Plinth", scene.collection)
    return so, floor


def shoot(fname, loc, target, lens=42, res=(1400, 1000)):
    scene = bpy.context.scene
    cam_d = bpy.data.cameras.new("Cam")
    cam_d.lens = lens
    cam_o = bpy.data.objects.new("Cam", cam_d)
    scene.collection.objects.link(cam_o)
    cam_o.location = loc
    d = Vector(target) - Vector(loc)
    cam_o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam_o
    scene.render.resolution_x, scene.render.resolution_y = res
    scene.render.filepath = str(HERE / fname)
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam_o, do_unlink=True)
    bpy.data.cameras.remove(cam_d)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    coll = bpy.data.collections.new("Knight_Rigged_Pack")
    bpy.context.scene.collection.children.link(coll)

    bone_names = (
        "Hips", "Chest", "Head",
        "Arm_L", "Hand_L", "Arm_R", "Hand_R",
        "Thigh_L", "Calf_L", "Thigh_R", "Calf_R",
    )

    arm_obj, targets = build_11bone_ik_armature(coll)

    body_b = MeshRigBuilder()
    build_knight_body(body_b)
    body_obj = body_b.build_object("Knight_Body", coll, bone_names=bone_names)
    mod = body_obj.modifiers.new("Armature", "ARMATURE")
    mod.object = arm_obj
    body_obj.parent = arm_obj

    sword_obj = build_sword_prop(coll)
    # Bone Hand_R ends at (-0.214, 0, 0.702); Bone +Y = -Z world (down forearm), Bone +Z = forward!
    # Slight outward angle clears hip tasset cleanly at rest while blade points forward-down.
    attach_prop_to_bone(sword_obj, arm_obj, "Hand_R", (-0.015, 0.0, 0.0), (radians(-16), radians(-12), 0.0))

    shield_obj = build_shield_prop(coll)
    # Rotate +90 deg around X so Shield +Z (wide top rim) maps to Bone -Y (up toward elbow),
    # Shield -Z (pointed tip) maps to Bone +Y (downward), and Shield +X faces outward (+X)!
    attach_prop_to_bone(shield_obj, arm_obj, "Hand_L", (0.032, -0.02, 0.0), (radians(90), 0.0, 0.0))

    setup_rest_and_ik_test_poses(arm_obj, targets)

    # Export clean GLB containing ONLY Armature (11 deform bones) + Skinned Body + Attached Sword + Shield
    bpy.ops.object.select_all(action="DESELECT")
    for ob in (arm_obj, body_obj, sword_obj, shield_obj):
        ob.select_set(True)
    bpy.context.view_layer.objects.active = arm_obj
    glb_path = HERE / "Knight_Rigged_IK.glb"
    bpy.ops.export_scene.gltf(
        filepath=str(glb_path),
        export_format="GLB",
        use_selection=True,
        export_yup=True,
        export_apply=False,
        export_def_bones=True,
        export_animations=True,
    )

    _, floor = stage_scene()

    if "--no-renders" not in sys.argv if "sys" in globals() else True:
        bpy.context.scene.frame_set(1)
        bpy.context.view_layer.update()
        shoot("knight_hero_front.png", (1.20, 3.35, 1.42), (0.0, 0.0, 0.96), 40)
        shoot("knight_profile_back.png", (-2.25, -2.55, 1.48), (0.0, 0.0, 0.96), 40)
        shoot("knight_props_closeup.png", (1.35, 1.85, 0.95), (0.0, 0.08, 0.78), 44)

        bpy.context.scene.frame_set(24)
        bpy.context.view_layer.update()
        shoot("knight_ik_pose_test.png", (1.25, 3.25, 1.38), (0.0, 0.10, 0.95), 40)

    bpy.context.scene.frame_set(24)
    bpy.context.preferences.filepaths.save_version = 0
    blend_path = HERE / "Knight_Rigged_IK.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path), compress=True)
    print(f"Exported {blend_path} and {glb_path} (bones={len(arm_obj.data.bones)})")


if __name__ == "__main__":
    import sys
    main()
