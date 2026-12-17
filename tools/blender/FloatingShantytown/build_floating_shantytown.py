"""High-detail low-poly Floating Shantytown district builder (Blender 5.3).

Outputs:
  FloatingShantytown_District.blend
  FloatingShantytown_District.glb

Collections:
  - Shantytown_WaterAndWalkways
  - Shantytown_ConnectedHouseboats
  - Shantytown_FloatingShops
"""

import math
import os
import random
import bpy
import bmesh
from mathutils import Matrix, Vector

OUT_DIR = r"f:\dev\lowpoly world\WorldBuilder\tools\blender\FloatingShantytown"
BLEND_PATH = os.path.join(OUT_DIR, "FloatingShantytown_District.blend")
GLB_PATH = os.path.join(OUT_DIR, "FloatingShantytown_District.glb")

# ---------------------------------------------------------------------------
# Color helpers & palette
# ---------------------------------------------------------------------------

def hex_lin(h: str):
    h = h.lstrip("#")
    srgb = [int(h[i:i+2], 16) / 255.0 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in srgb]
    return (lin[0], lin[1], lin[2], 1.0)


PAL = {
    "WATER_DEEP":   hex_lin("#13506E"),
    "WATER_MID":    hex_lin("#1E7593"),
    "WATER_FOAM":   hex_lin("#7ECAD8"),
    "DRIFTWOOD":    hex_lin("#8C6F52"),
    "PLANK_LIGHT":  hex_lin("#B58E65"),
    "PLANK_DARK":   hex_lin("#5E442F"),
    "TEAK":         hex_lin("#73492D"),
    "ROPE":         hex_lin("#C8AD7F"),
    "HULL_TEAL":    hex_lin("#2A6F7B"),
    "HULL_BLUE":    hex_lin("#294F75"),
    "HULL_RED":     hex_lin("#8E3B33"),
    "HULL_OCHRE":   hex_lin("#B87D34"),
    "HULL_RUST":    hex_lin("#7A3E2B"),
    "HULL_CREAM":   hex_lin("#DDD1BA"),
    "TIN_SILVER":   hex_lin("#95A0A6"),
    "TIN_RUST":     hex_lin("#9E5438"),
    "TIN_TEAL":     hex_lin("#4F8B89"),
    "TIN_OCHRE":    hex_lin("#C7963E"),
    "WALL_SAGE":    hex_lin("#7C9C86"),
    "WALL_MUSTARD": hex_lin("#D09D3B"),
    "WALL_CORAL":   hex_lin("#C45B4D"),
    "WALL_WHITE":   hex_lin("#E8E1D3"),
    "WALL_NAVY":    hex_lin("#2C4563"),
    "IRON_DARK":    hex_lin("#2C3238"),
    "STEEL_GREY":   hex_lin("#606B73"),
    "BRASS":        hex_lin("#C89B3C"),
    "COPPER":       hex_lin("#B86643"),
    "TIRE_BLACK":   hex_lin("#1D2024"),
    "BARREL_BLUE":  hex_lin("#2468A8"),
    "BARREL_ORANGE":hex_lin("#D86327"),
    "CANVAS_RED":   hex_lin("#B93B35"),
    "CANVAS_CREAM": hex_lin("#EFE6D2"),
    "CANVAS_GREEN": hex_lin("#3E7B5A"),
    "LEAF_GREEN":   hex_lin("#4C8E46"),
    "LEAF_BRIGHT":  hex_lin("#69AC51"),
    "SOLAR_BLUE":   hex_lin("#1B3668"),
    "GLASS_DARK":   hex_lin("#2B475C"),
    "FISH_SILVER":  hex_lin("#A7BDC8"),
    "FISH_SALMON":  hex_lin("#DE7A62"),
    "CLOTH_1":      hex_lin("#D95B5B"),
    "CLOTH_2":      hex_lin("#E8B94B"),
    "CLOTH_3":      hex_lin("#498FBE"),
    "BAMBOO":       hex_lin("#B39B56"),
}

EMIT_WARM = hex_lin("#FFB85C")
EMIT_RED  = hex_lin("#FF5840")
EMIT_CYAN = hex_lin("#4DE6D8")


# ---------------------------------------------------------------------------
# Material cache
# ---------------------------------------------------------------------------

def get_vc_material(name="Shantytown_Mat"):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.83
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.25
    vcol = nt.nodes.new("ShaderNodeVertexColor")
    vcol.layer_name = "Col"
    nt.links.new(vcol.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def get_emit_material(name, rgba, strength=3.2):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = rgba
    bsdf.inputs["Roughness"].default_value = 0.45
    bsdf.inputs["Emission Color"].default_value = rgba
    bsdf.inputs["Emission Strength"].default_value = strength
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


# ---------------------------------------------------------------------------
# Low-Poly MeshBuilder with oriented primitives, lofts & rich architectural trim
# ---------------------------------------------------------------------------

class MeshBuilder:
    def __init__(self):
        self.verts = []
        self.faces = []
        self.fcols = []  # one RGBA tuple per face (copied per corner)

    def _add_v(self, p):
        idx = len(self.verts)
        self.verts.append((float(p[0]), float(p[1]), float(p[2])))
        return idx

    def add_face(self, idxs, col):
        if len(idxs) >= 3:
            self.faces.append(tuple(idxs))
            self.fcols.append(col)

    def box(self, cx, cy, cz, sx, sy, sz, col, rx=0.0, ry=0.0, rz=0.0):
        hx, hy, hz = sx * 0.5, sy * 0.5, sz * 0.5
        raw = [
            (-hx, -hy, -hz), ( hx, -hy, -hz), ( hx,  hy, -hz), (-hx,  hy, -hz),
            (-hx, -hy,  hz), ( hx, -hy,  hz), ( hx,  hy,  hz), (-hx,  hy,  hz),
        ]
        rot = Matrix.Identity(3)
        if rx or ry or rz:
            rot = (Matrix.Rotation(rz, 3, 'Z') @ Matrix.Rotation(ry, 3, 'Y') @ Matrix.Rotation(rx, 3, 'X'))
        c = Vector((cx, cy, cz))
        vi = [self._add_v(c + rot @ Vector(p)) for p in raw]
        quads = [
            (0, 3, 2, 1), (4, 5, 6, 7),
            (0, 1, 5, 4), (1, 2, 6, 5),
            (2, 3, 7, 6), (3, 0, 4, 7),
        ]
        for q in quads:
            self.add_face([vi[k] for k in q], col)

    def prism(self, p0, p1, w, h, col):
        v0, v1 = Vector(p0), Vector(p1)
        d = v1 - v0
        L = d.length
        if L < 1e-5:
            return
        dn = d / L
        up = Vector((0, 0, 1)) if abs(dn.z) < 0.95 else Vector((1, 0, 0))
        side = dn.cross(up).normalized()
        up2 = side.cross(dn).normalized()
        hw, hh = w * 0.5, h * 0.5
        ring = [
            (-hw, -hh), ( hw, -hh), ( hw,  hh), (-hw,  hh)
        ]
        vi0 = [self._add_v(v0 + side * sx + up2 * sy) for sx, sy in ring]
        vi1 = [self._add_v(v1 + side * sx + up2 * sy) for sx, sy in ring]
        self.add_face([vi0[3], vi0[2], vi0[1], vi0[0]], col)
        self.add_face([vi1[0], vi1[1], vi1[2], vi1[3]], col)
        for k in range(4):
            kn = (k + 1) % 4
            self.add_face([vi0[k], vi0[kn], vi1[kn], vi1[k]], col)

    def cyl(self, p0, p1, r0, r1, col, segs=8, cap0=True, cap1=True):
        v0, v1 = Vector(p0), Vector(p1)
        d = v1 - v0
        L = d.length
        if L < 1e-5:
            return
        dn = d / L
        up = Vector((0, 0, 1)) if abs(dn.z) < 0.95 else Vector((1, 0, 0))
        ax = dn.cross(up).normalized()
        ay = dn.cross(ax).normalized()
        r0v, r1v = [], []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            ca, sa = math.cos(a), math.sin(a)
            off = ax * ca + ay * sa
            r0v.append(self._add_v(v0 + off * r0))
            r1v.append(self._add_v(v1 + off * r1))
        for i in range(segs):
            inxt = (i + 1) % segs
            self.add_face([r0v[i], r0v[inxt], r1v[inxt], r1v[i]], col)
        if cap0 and r0 > 1e-4:
            self.add_face(list(reversed(r0v)), col)
        if cap1 and r1 > 1e-4:
            self.add_face(r1v, col)

    def surface(self, rows, col, close_u=False, cap_ends=True):
        """Loft a quad strip across rings/rows of 3D points."""
        if len(rows) < 2:
            return
        n = len(rows[0])
        grid = [[self._add_v(p) for p in row] for row in rows]
        for r in range(len(rows) - 1):
            count = n if close_u else n - 1
            for j in range(count):
                jn = (j + 1) % n
                self.add_face([grid[r][j], grid[r][jn], grid[r+1][jn], grid[r+1][j]], col)
        if cap_ends and close_u:
            self.add_face(list(reversed(grid[0])), col)
            self.add_face(grid[-1], col)

    def torus_ring(self, cx, cy, cz, R, r, col, axis='X', segs_maj=10, segs_min=6):
        rot = Matrix.Identity(3)
        if axis == 'X':
            rot = Matrix.Rotation(math.pi * 0.5, 3, 'Y')
        elif axis == 'Y':
            rot = Matrix.Rotation(math.pi * 0.5, 3, 'X')
        c = Vector((cx, cy, cz))
        rings = []
        for i in range(segs_maj):
            u = 2.0 * math.pi * i / segs_maj
            cu, su = math.cos(u), math.sin(u)
            ring = []
            for j in range(segs_min):
                v = 2.0 * math.pi * j / segs_min
                cv, sv = math.cos(v), math.sin(v)
                rr = R + r * cv
                pt = Vector((rr * cu, rr * su, r * sv))
                ring.append(c + rot @ pt)
            rings.append(ring)
        for i in range(segs_maj):
            inxt = (i + 1) % segs_maj
            for j in range(segs_min):
                jnxt = (j + 1) % segs_min
                a = self._add_v(rings[i][j])
                b = self._add_v(rings[inxt][j])
                c2 = self._add_v(rings[inxt][jnxt])
                d = self._add_v(rings[i][jnxt])
                self.add_face([a, b, c2, d], col)

    def strand(self, pts, r, col, segs=6):
        for i in range(len(pts) - 1):
            self.cyl(pts[i], pts[i+1], r, r, col, segs=segs)

    def catenary(self, p0, p1, sag, r, col, steps=7):
        v0, v1 = Vector(p0), Vector(p1)
        pts = []
        for i in range(steps + 1):
            t = i / steps
            p = v0.lerp(v1, t)
            p.z -= sag * 4.0 * t * (1.0 - t)
            pts.append(p)
        self.strand(pts, r, col, segs=5)

    def build_object(self, name, collection, mat=None):
        me = bpy.data.meshes.new(name + "_Mesh")
        me.from_pydata(self.verts, [], self.faces)
        me.update()
        # Corner vertex colors
        col_attr = me.color_attributes.new(name="Col", type="FLOAT_COLOR", domain="CORNER")
        corner_floats = []
        for f, col in zip(me.polygons, self.fcols):
            for _ in range(len(f.vertices)):
                corner_floats.extend(col)
        if corner_floats:
            col_attr.data.foreach_set("color", corner_floats)
        me.polygons.foreach_set("use_smooth", [False] * len(me.polygons))
        obj = bpy.data.objects.new(name, me)
        collection.objects.link(obj)
        obj.data.materials.append(mat if mat else get_vc_material())
        return obj


def emit_orb(name, col_collection, pos, r, mat, z_squash=1.0):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r)
    for v in bm.verts:
        v.co.z *= z_squash
    me = bpy.data.meshes.new(name + "_M")
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(name, me)
    obj.location = pos
    col_collection.objects.link(obj)
    obj.data.materials.append(mat)
    return obj


# ---------------------------------------------------------------------------
# Architectural & Nautical Sub-Assemblies
# ---------------------------------------------------------------------------

def add_boat_hull(mb: MeshBuilder, cx, cy, z_water, length, beam, freeboard,
                  col_hull, col_trim, col_deck, rot_z=0.0, pointed_bow=True, flat_deck=True):
    """Lofted multi-station tapered barge or skiff hull with bilge flare, gunwale rail, deck planks, & tire fenders."""
    rot = Matrix.Rotation(rot_z, 3, 'Z')
    c = Vector((cx, cy, z_water))
    def W(x, y, z):
        return c + rot @ Vector((x, y, z))

    hl = length * 0.5
    hb = beam * 0.5
    z_keel = -0.55
    z_chine = -0.10
    z_gun = freeboard

    # Stations along X: stern (-hl) to bow (+hl)
    if pointed_bow:
        stations = [
            (-hl,        0.58, 0.72, 0.06),
            (-hl * 0.65, 0.90, 0.96, 0.00),
            ( 0.0,       0.98, 1.00, 0.00),
            ( hl * 0.55, 0.85, 0.92, 0.04),
            ( hl * 0.85, 0.42, 0.56, 0.14),
            ( hl,        0.04, 0.08, 0.24),
        ]
    else:
        # Scow / work barge with raked bow & stern
        stations = [
            (-hl,        0.82, 0.90, 0.10),
            (-hl * 0.72, 0.96, 1.00, 0.00),
            ( 0.0,       0.98, 1.00, 0.00),
            ( hl * 0.72, 0.96, 1.00, 0.00),
            ( hl,        0.80, 0.88, 0.14),
        ]

    # Hull outer shell loft (keel centerline -> port chine -> port gunwale -> stbd gunwale -> stbd chine)
    hull_rows = []
    for sx, w_chine, w_gun, rake in stations:
        zb = z_keel + rake * 0.45
        zc = z_chine + rake * 0.55
        zg = z_gun + rake
        ring = [
            W(sx, -hb * w_gun,   zg),
            W(sx, -hb * w_chine, zc),
            W(sx,  0.0,          zb),
            W(sx,  hb * w_chine, zc),
            W(sx,  hb * w_gun,   zg),
        ]
        hull_rows.append(ring)

    mb.surface(hull_rows, col_hull, close_u=False, cap_ends=False)
    # Transom stern cap + raked bow cap if needed
    for s_idx, rev in ((0, True), (-1, False)):
        ring = hull_rows[s_idx]
        pts = list(reversed(ring)) if rev else ring
        vis = [mb._add_v(p) for p in pts]
        mb.add_face(vis, col_hull)

    # Thick overhanging gunwale rub-rails along port and starboard sheer
    for side in (-1.0, 1.0):
        pts = []
        for sx, _, w_gun, rake in stations:
            pts.append(W(sx, side * (hb * w_gun + 0.05), z_gun + rake + 0.03))
        for i in range(len(pts) - 1):
            mb.prism(pts[i], pts[i+1], 0.13, 0.11, col_trim)

    # Planked wooden deck inset slightly inside gunwale
    deck_z = z_gun - 0.04
    if flat_deck:
        n_planks = max(6, int(length / 0.36))
        for i in range(n_planks):
            t = (i + 0.5) / n_planks
            px = -hl * 0.90 + t * (hl * 1.80)
            # compute interpolated beam factor
            if pointed_bow and px > hl * 0.52:
                bf = max(0.15, 1.0 - (px - hl * 0.52) / (hl * 0.50))
            elif not pointed_bow and abs(px) > hl * 0.72:
                bf = 0.88
            else:
                bf = 0.96
            pw = (hl * 1.80 / n_planks) * 0.86
            pcol = col_deck if i % 2 == 0 else PAL["PLANK_DARK"]
            p0 = W(px, -hb * bf * 0.94, deck_z)
            p1 = W(px,  hb * bf * 0.94, deck_z)
            mb.prism(p0, p1, pw, 0.07, pcol)

    # Tire fenders along both sides
    for fx in (-hl * 0.48, 0.0, hl * 0.42):
        for side in (-1.0, 1.0):
            tp = W(fx, side * (hb + 0.10), z_gun * 0.55)
            # orient tire ring perpendicular to hull Y normal
            mb.torus_ring(tp.x, tp.y, tp.z, 0.22, 0.09, PAL["TIRE_BLACK"], axis='Y' if abs(math.cos(rot_z)) > 0.5 else 'X', segs_maj=9, segs_min=5)

    # Corner mooring bollards on deck
    for bx in (-hl * 0.74, hl * 0.68):
        for side in (-0.75, 0.75):
            bp = W(bx, side * hb, deck_z + 0.03)
            mb.cyl(bp, bp + Vector((0, 0, 0.34)), 0.08, 0.09, PAL["IRON_DARK"], segs=7)
            mb.cyl(bp + Vector((0, 0, 0.32)), bp + Vector((0, 0, 0.38)), 0.12, 0.11, PAL["IRON_DARK"], segs=7)


def add_gable_roof(mb: MeshBuilder, cx, cy, z_eave, length, width, peak_h,
                   col_roof, col_beam, rot_z=0.0, overhang=0.28, axis='X', tin_ribs=True):
    """Pitched gable roof with thick eave overhang, ridge cap, gable walls, exposed rafters, & metal ribs."""
    rot = Matrix.Rotation(rot_z, 3, 'Z')
    c = Vector((cx, cy, z_eave))
    def W(x, y, z):
        p = Vector((x, y, z)) if axis == 'X' else Vector((-y, x, z))
        return c + rot @ p

    hl = length * 0.5 + overhang
    hw = width * 0.5 + overhang

    # Exposed timber rafters underneath eaves
    n_raf = max(4, int(length / 0.85) + 1)
    for i in range(n_raf):
        rx = -hl + 0.12 + i * ((2 * hl - 0.24) / max(1, n_raf - 1))
        mb.prism(W(rx, -hw * 0.96, -0.02), W(rx, 0.0, peak_h - 0.04), 0.09, 0.11, col_beam)
        mb.prism(W(rx,  hw * 0.96, -0.02), W(rx, 0.0, peak_h - 0.04), 0.09, 0.11, col_beam)

    # Roof slopes (thick wedge slabs on both sides)
    t_slab = 0.09
    slope_len = math.hypot(hw, peak_h)
    # Use surface rows for clean thick overhanging pitched panels
    for side in (-1.0, 1.0):
        outer_top = [
            W(-hl, side * hw, 0.04),
            W( hl, side * hw, 0.04),
            W( hl, 0.0,       peak_h + 0.06),
            W(-hl, 0.0,       peak_h + 0.06),
        ]
        outer_bot = [
            W(-hl, side * hw, -0.04),
            W( hl, side * hw, -0.04),
            W( hl, 0.0,       peak_h - 0.04),
            W(-hl, 0.0,       peak_h - 0.04),
        ]
        mb.surface([outer_bot, outer_top], col_roof, close_u=True, cap_ends=True)

    # Corrugated tin seam ribs running from ridge to eave
    if tin_ribs:
        n_ribs = max(5, int(length / 0.42))
        for i in range(n_ribs):
            rx = -hl + 0.16 + i * ((2 * hl - 0.32) / max(1, n_ribs - 1))
            rcol = PAL["TIN_RUST"] if i % 4 == 2 else col_roof
            mb.prism(W(rx, -hw * 0.98, 0.06), W(rx, 0.0, peak_h + 0.08), 0.06, 0.05, rcol)
            mb.prism(W(rx,  hw * 0.98, 0.06), W(rx, 0.0, peak_h + 0.08), 0.06, 0.05, rcol)

    # Metal ridge cap beam
    mb.prism(W(-hl - 0.04, 0.0, peak_h + 0.08), W(hl + 0.04, 0.0, peak_h + 0.08), 0.16, 0.10, col_beam)

    # Gable triangle end walls
    for gx in (-length * 0.5, length * 0.5):
        v0 = mb._add_v(W(gx, -width * 0.5, -0.02))
        v1 = mb._add_v(W(gx,  width * 0.5, -0.02))
        v2 = mb._add_v(W(gx,  0.0,         peak_h - 0.02))
        if gx < 0:
            mb.add_face([v1, v0, v2], col_beam)
        else:
            mb.add_face([v0, v1, v2], col_beam)


def add_shuttered_window(mb: MeshBuilder, cx, cy, cz, w, h, rot_z, col_frame, col_glass, col_shutter=None):
    """Framed window centered at (cx, cy, cz) facing +Y before rot_z."""
    rot = Matrix.Rotation(rot_z, 3, 'Z')
    c = Vector((cx, cy, cz))
    def W(x, y, z):
        return c + rot @ Vector((x, y, z))

    # Recessed glass pane
    mb.box(c.x, c.y, c.z, w - 0.10, 0.06, h - 0.10, col_glass, rz=rot_z)
    # Four perimeter trim bars protruding cleanly (+0.04 Y)
    p_bot = W(0, 0.05, -h * 0.5)
    p_top = W(0, 0.04,  h * 0.5)
    mb.box(p_bot.x, p_bot.y, p_bot.z, w + 0.14, 0.12, 0.08, col_frame, rz=rot_z)
    mb.box(p_top.x, p_top.y, p_top.z, w + 0.08, 0.09, 0.07, col_frame, rz=rot_z)
    for sx in (-w * 0.5, w * 0.5):
        ps = W(sx, 0.04, 0.0)
        mb.box(ps.x, ps.y, ps.z, 0.07, 0.09, h, col_frame, rz=rot_z)
    # Center cross mullions
    pmv = W(0, 0.03, 0)
    mb.box(pmv.x, pmv.y, pmv.z, 0.04, 0.05, h - 0.08, col_frame, rz=rot_z)
    mb.box(pmv.x, pmv.y, pmv.z, w - 0.08, 0.05, 0.04, col_frame, rz=rot_z)
    # Optional open louvered shutters flanking window
    if col_shutter:
        sw = w * 0.44
        for side in (-1.0, 1.0):
            sp = W(side * (w * 0.5 + sw * 0.5 + 0.04), 0.06, 0.0)
            mb.box(sp.x, sp.y, sp.z, sw, 0.05, h - 0.04, col_shutter, rz=rot_z - side * 0.22)


def add_framed_door(mb: MeshBuilder, cx, cy, z_base, w, h, rot_z, col_frame, col_door, col_handle):
    rot = Matrix.Rotation(rot_z, 3, 'Z')
    c = Vector((cx, cy, z_base + h * 0.5))
    def W(x, y, z):
        return c + rot @ Vector((x, y, z))

    mb.box(c.x, c.y, c.z, w - 0.08, 0.08, h - 0.05, col_door, rz=rot_z)
    ptop = W(0, 0.04, h * 0.5)
    mb.box(ptop.x, ptop.y, ptop.z, w + 0.12, 0.10, 0.09, col_frame, rz=rot_z)
    for sx in (-w * 0.5, w * 0.5):
        ps = W(sx, 0.04, 0.0)
        mb.box(ps.x, ps.y, ps.z, 0.08, 0.10, h, col_frame, rz=rot_z)
    # Upper small porthole/pane in door
    pw = W(0, 0.05, h * 0.22)
    mb.box(pw.x, pw.y, pw.z, w * 0.45, 0.04, h * 0.22, PAL["GLASS_DARK"], rz=rot_z)
    # Brass doorknob
    ph = W(w * 0.32, 0.07, -0.06)
    mb.box(ph.x, ph.y, ph.z, 0.06, 0.07, 0.06, col_handle, rz=rot_z)


def add_railing(mb: MeshBuilder, p0, p1, height, col_post, col_rail, n_posts=4):
    v0, v1 = Vector(p0), Vector(p1)
    for i in range(n_posts):
        t = i / max(1, n_posts - 1)
        bp = v0.lerp(v1, t)
        mb.cyl(bp, bp + Vector((0, 0, height)), 0.035, 0.035, col_post, segs=6)
    mb.prism(v0 + Vector((0, 0, height)), v1 + Vector((0, 0, height)), 0.06, 0.05, col_rail)
    mb.prism(v0 + Vector((0, 0, height * 0.52)), v1 + Vector((0, 0, height * 0.52)), 0.035, 0.035, col_rail)


def add_cabin_walls(mb: MeshBuilder, cx, cy, z_base, L, Wd, H, col_wall, col_trim, rot_z=0.0, clapboard=True):
    """Cabin body with corner trim posts and horizontal clapboard bevel ribs."""
    mb.box(cx, cy, z_base + H * 0.5, L, Wd, H, col_wall, rz=rot_z)
    rot = Matrix.Rotation(rot_z, 3, 'Z')
    c = Vector((cx, cy, z_base))
    # Corner timber posts
    for sx in (-L * 0.5, L * 0.5):
        for sy in (-Wd * 0.5, Wd * 0.5):
            cp = c + rot @ Vector((sx, sy, H * 0.5))
            mb.box(cp.x, cp.y, cp.z, 0.14, 0.14, H + 0.04, col_trim, rz=rot_z)
    # Clapboard horizontal slat ribs
    if clapboard:
        n_ribs = max(3, int(H / 0.36))
        for k in range(1, n_ribs):
            rz_off = k * (H / n_ribs)
            cp = c + rot @ Vector((0, 0, rz_off))
            mb.box(cp.x, cp.y, cp.z, L + 0.05, Wd + 0.05, 0.045, col_trim if k % 3 == 0 else col_wall, rz=rot_z)


def add_clutter_props(mb: MeshBuilder, pos, rot_z, props=("barrel", "crate", "planter")):
    rot = Matrix.Rotation(rot_z, 3, 'Z')
    c = Vector(pos)
    off = 0.0
    for kind in props:
        p = c + rot @ Vector((off, 0.0, 0.0))
        if kind == "barrel":
            mb.cyl(p, p + Vector((0, 0, 0.72)), 0.24, 0.24, PAL["BARREL_BLUE"], segs=9)
            mb.cyl(p + Vector((0, 0, 0.22)), p + Vector((0, 0, 0.27)), 0.26, 0.26, PAL["IRON_DARK"], segs=9)
            mb.cyl(p + Vector((0, 0, 0.50)), p + Vector((0, 0, 0.55)), 0.26, 0.26, PAL["IRON_DARK"], segs=9)
            off += 0.60
        elif kind == "crate":
            mb.box(p.x, p.y, p.z + 0.24, 0.52, 0.44, 0.48, PAL["PLANK_LIGHT"], rz=rot_z + 0.15)
            mb.box(p.x, p.y, p.z + 0.24, 0.55, 0.10, 0.50, PAL["PLANK_DARK"], rz=rot_z + 0.15)
            off += 0.65
        elif kind == "planter":
            mb.box(p.x, p.y, p.z + 0.18, 0.66, 0.36, 0.34, PAL["TEAK"], rz=rot_z)
            mb.box(p.x, p.y, p.z + 0.35, 0.58, 0.28, 0.05, PAL["PLANK_DARK"], rz=rot_z)
            for bx in (-0.18, 0.0, 0.18):
                sp = p + rot @ Vector((bx, 0, 0.37))
                mb.cyl(sp, sp + Vector((0, 0, 0.26)), 0.025, 0.015, PAL["LEAF_GREEN"], segs=5)
                mb.cyl(sp + Vector((0, 0, 0.22)), sp + Vector((0, 0, 0.42)), 0.13, 0.02, PAL["LEAF_BRIGHT"], segs=6)
            off += 0.78


def add_stovepipe(mb: MeshBuilder, cx, cy, z_start, height, col_pipe):
    mb.cyl((cx, cy, z_start), (cx, cy, z_start + height), 0.11, 0.10, col_pipe, segs=8)
    mb.cyl((cx, cy, z_start + height + 0.06), (cx, cy, z_start + height + 0.14), 0.18, 0.06, col_pipe, segs=8)


def add_clothesline(mb: MeshBuilder, p0, p1, cols):
    v0, v1 = Vector(p0), Vector(p1)
    mb.catenary(v0, v1, 0.18, 0.015, PAL["ROPE"], steps=6)
    n = len(cols)
    for i, ccol in enumerate(cols):
        t = (i + 0.6) / (n + 0.4)
        hp = v0.lerp(v1, t)
        hp.z -= 0.18 * 4.0 * t * (1.0 - t)
        ang = math.atan2(v1.y - v0.y, v1.x - v0.x)
        mb.box(hp.x, hp.y, hp.z - 0.22, 0.30, 0.04, 0.38, ccol, rx=0.14, rz=ang)


# ---------------------------------------------------------------------------
# 1. Water Lagoon, Foam Rings, Pontoon Walkways & Suspension Bridges
# ---------------------------------------------------------------------------

def build_water_and_walkways(col):
    mb = MeshBuilder()
    rng = random.Random(42)

    # Multi-faceted stylized lagoon water plane (Z = 0)
    gx, gy = 18, 14
    x0, x1 = -24.0, 24.0
    y0, y1 = -18.0, 18.0
    pts = []
    for iy in range(gy + 1):
        row = []
        ty = iy / gy
        for ix in range(gx + 1):
            tx = ix / gx
            wx = x0 + tx * (x1 - x0)
            wy = y0 + ty * (y1 - y0)
            wz = 0.04 * math.sin(wx * 0.45) * math.cos(wy * 0.5) + rng.uniform(-0.02, 0.02)
            row.append((wx, wy, wz))
        pts.append(row)
    for iy in range(gy):
        for ix in range(gx):
            p00 = mb._add_v(pts[iy][ix])
            p10 = mb._add_v(pts[iy][ix+1])
            p11 = mb._add_v(pts[iy+1][ix+1])
            p01 = mb._add_v(pts[iy+1][ix])
            dist = math.hypot((pts[iy][ix][0]), (pts[iy][ix][1]))
            wcol = PAL["WATER_MID"] if (dist < 13.0 and (ix + iy) % 2 == 0) else PAL["WATER_DEEP"]
            mb.add_face([p00, p10, p11, p01], wcol)

    # Floating boardwalk segments with blue/orange barrel pontoons & spaced deck planks
    walk_segs = [
        ((-10.5, -1.8), ( 9.5, -1.8), 2.1),   # Main central spine boardwalk
        (( -7.0, -1.8), (-7.0,  5.5), 1.7),   # North-west spur
        ((  2.5, -1.8), ( 2.5,  5.8), 1.7),   # North-east spur
        (( -2.5, -1.8), (-2.5, -7.8), 1.7),   # South market plaza pier
    ]
    lantern_posts = []
    for a, b, width in walk_segs:
        va = Vector((a[0], a[1], 0.24))
        vb = Vector((b[0], b[1], 0.24))
        d = vb - va
        L = d.length
        dn = d / L
        ang = math.atan2(dn.y, dn.x)
        side_v = Vector((-dn.y, dn.x, 0.0))

        # Two continuous stringer beams under planks
        for s in (-width * 0.38, width * 0.38):
            mb.prism(va + side_v * s - Vector((0, 0, 0.07)),
                     vb + side_v * s - Vector((0, 0, 0.07)), 0.14, 0.14, PAL["PLANK_DARK"])

        # Drum pontoons every ~2.2m
        n_drums = max(2, int(L / 2.1))
        for k in range(n_drums):
            t = (k + 0.5) / n_drums
            dp = va.lerp(vb, t)
            dcol = PAL["BARREL_BLUE"] if k % 2 == 0 else PAL["BARREL_ORANGE"]
            for s in (-width * 0.36, width * 0.36):
                cp = dp + side_v * s - Vector((0, 0, 0.20))
                mb.cyl(cp - dn * 0.38, cp + dn * 0.38, 0.22, 0.22, dcol, segs=8)

        # Individual spaced timber planks
        n_planks = int(L / 0.32)
        for k in range(n_planks):
            t = (k + 0.5) / n_planks
            pp = va.lerp(vb, t)
            pcol = PAL["PLANK_LIGHT"] if k % 3 != 0 else PAL["DRIFTWOOD"]
            mb.box(pp.x, pp.y, pp.z + 0.03, 0.24, width, 0.06, pcol, rz=ang)

        # Mooring pilings & lantern posts at ends + midpoint
        for t in (0.04, 0.50, 0.96):
            pp = va.lerp(vb, t) + side_v * (width * 0.48)
            mb.cyl(pp - Vector((0, 0, 1.0)), pp + Vector((0, 0, 0.95)), 0.11, 0.10, PAL["TEAK"], segs=7)
            if t in (0.04, 0.96):
                # tall lamp post with cross-arm lantern
                mb.cyl(pp, pp + Vector((0, 0, 2.7)), 0.06, 0.045, PAL["DRIFTWOOD"], segs=6)
                arm_end = pp + Vector((0, 0, 2.55)) - side_v * 0.42
                mb.prism(pp + Vector((0, 0, 2.55)), arm_end, 0.05, 0.05, PAL["IRON_DARK"])
                mb.box(arm_end.x, arm_end.y, arm_end.z - 0.08, 0.18, 0.18, 0.05, PAL["IRON_DARK"])
                lantern_posts.append(arm_end - Vector((0, 0, 0.22)))

    # Two arched rope & bamboo suspension footbridges spanning gaps
    bridges = [
        ((-11.2, 4.5, 0.28), (-7.7, 4.5, 0.28)),   # Link west houseboat to NW spur
        (( -1.8, -6.5, 0.28), ( 3.2, -6.5, 0.28)), # Link south pier to fishmonger barge
    ]
    for p0, p1 in bridges:
        v0, v1 = Vector(p0), Vector(p1)
        d = v1 - v0
        L = d.length
        dn = d / L
        side_v = Vector((-dn.y, dn.x, 0.0))
        ang = math.atan2(dn.y, dn.x)
        # End A-frame gate posts
        for end_p in (v0, v1):
            for s in (-0.65, 0.65):
                post_b = end_p + side_v * s
                mb.cyl(post_b - Vector((0, 0, 0.4)), post_b + Vector((0, 0, 1.35)), 0.07, 0.06, PAL["BAMBOO"], segs=6)
            mb.prism(end_p + side_v * -0.68 + Vector((0, 0, 1.32)),
                     end_p + side_v *  0.68 + Vector((0, 0, 1.32)), 0.08, 0.08, PAL["BAMBOO"])
        # Arched slat walkway + sagging rope railings + vertical dropper ropes
        n_slats = 10
        rail_L, rail_R = [], []
        for i in range(n_slats):
            t = (i + 0.5) / n_slats
            arch_z = 0.42 * 4.0 * t * (1.0 - t)
            sp = v0.lerp(v1, t) + Vector((0, 0, arch_z))
            mb.box(sp.x, sp.y, sp.z, 0.26, 1.25, 0.06, PAL["BAMBOO"], rz=ang)
            r_z = 0.92 - 0.25 * 4.0 * t * (1.0 - t)
            lp = sp - side_v * 0.60 + Vector((0, 0, r_z))
            rp = sp + side_v * 0.60 + Vector((0, 0, r_z))
            rail_L.append(lp)
            rail_R.append(rp)
            if i % 2 == 0:
                mb.cyl(sp - side_v * 0.60, lp, 0.018, 0.018, PAL["ROPE"], segs=4)
                mb.cyl(sp + side_v * 0.60, rp, 0.018, 0.018, PAL["ROPE"], segs=4)
        mb.strand(rail_L, 0.032, PAL["ROPE"], segs=5)
        mb.strand(rail_R, 0.032, PAL["ROPE"], segs=5)

    mb.build_object("Shantytown_WaterAndWalkways_Mesh", col)
    emit_w = get_emit_material("Emit_WarmLantern", EMIT_WARM, 3.2)
    for idx, lp in enumerate(lantern_posts):
        emit_orb(f"Walkway_Lantern_{idx}", col, lp, 0.12, emit_w)


# ---------------------------------------------------------------------------
# 2. Six Distinct Connected Houseboats
# ---------------------------------------------------------------------------

def build_houseboats(col):
    mb = MeshBuilder()
    emit_bulbs = []

    # ---- Boat 1: "The Rusty Pelikan" (2-Story Tug-Barge) at (-14.5, 4.5) ----
    bx, by, br = -14.5, 4.5, 0.10
    add_boat_hull(mb, bx, by, 0.0, 8.2, 3.7, 0.56, PAL["HULL_TEAL"], PAL["TIN_RUST"], PAL["PLANK_LIGHT"], rot_z=br, pointed_bow=True)
    # Main lower cabin
    add_cabin_walls(mb, bx - 0.6, by, 0.52, 4.5, 2.7, 2.15, PAL["WALL_CREAM"] if "WALL_CREAM" in PAL else PAL["WALL_WHITE"], PAL["TEAK"], rot_z=br)
    add_gable_roof(mb, bx - 0.6, by, 2.67, 4.7, 2.9, 0.68, PAL["TIN_RUST"], PAL["DRIFTWOOD"], rot_z=br)
    # Upper sunroom / wheelhouse
    add_cabin_walls(mb, bx - 1.1, by, 3.10, 2.5, 2.0, 1.55, PAL["WALL_SAGE"], PAL["TEAK"], rot_z=br)
    add_gable_roof(mb, bx - 1.1, by, 4.65, 2.7, 2.2, 0.48, PAL["TIN_TEAL"], PAL["DRIFTWOOD"], rot_z=br)
    add_stovepipe(mb, bx - 1.8, by + 0.5, 4.65, 0.95, PAL["IRON_DARK"])
    # Windows, shutters & foredeck railing
    rot1 = Matrix.Rotation(br, 3, 'Z')
    wpos = Vector((bx - 0.6, by, 1.65)) + rot1 @ Vector((0, 1.38, 0))
    add_shuttered_window(mb, wpos.x, wpos.y, wpos.z, 0.95, 0.85, br, PAL["TEAK"], PAL["GLASS_DARK"], PAL["HULL_RED"])
    dpos = Vector((bx - 0.6, by, 0.55)) + rot1 @ Vector((2.28, 0.0, 0))
    add_framed_door(mb, dpos.x, dpos.y, dpos.z, 0.80, 1.75, br - math.pi * 0.5, PAL["TEAK"], PAL["DRIFTWOOD"], PAL["BRASS"])
    # Upper wheelhouse windows + solar panel on roof
    uw = Vector((bx - 1.1, by, 3.92)) + rot1 @ Vector((1.27, 0.0, 0))
    add_shuttered_window(mb, uw.x, uw.y, uw.z, 1.25, 0.70, br - math.pi * 0.5, PAL["TEAK"], PAL["GLASS_DARK"])
    # Foredeck railing & exterior ladder
    fp0 = Vector((bx, by, 0.54)) + rot1 @ Vector((1.7, -1.45, 0))
    fp1 = Vector((bx, by, 0.54)) + rot1 @ Vector((3.3, -0.70, 0))
    add_railing(mb, fp0, fp1, 0.72, PAL["DRIFTWOOD"], PAL["PLANK_LIGHT"], n_posts=4)
    add_clutter_props(mb, Vector((bx, by, 0.54)) + rot1 @ Vector((2.0, 0.55, 0)), br, ("barrel", "planter"))
    # Solar panel angled on lower forward roof
    sp_c = Vector((bx - 0.6, by, 3.25)) + rot1 @ Vector((1.2, 0.0, 0))
    mb.box(sp_c.x, sp_c.y, sp_c.z, 1.25, 1.65, 0.07, PAL["SOLAR_BLUE"], ry=0.35, rz=br)
    # Clothesline across bow
    cl0 = Vector((bx, by, 2.3)) + rot1 @ Vector((1.4, -1.1, 0))
    cl1 = Vector((bx, by, 2.1)) + rot1 @ Vector((3.2, 0.9, 0))
    mb.cyl(cl1 - Vector((0, 0, 1.6)), cl1, 0.04, 0.04, PAL["BAMBOO"], segs=5)
    add_clothesline(mb, cl0, cl1, [PAL["CLOTH_1"], PAL["CLOTH_2"], PAL["CLOTH_3"]])
    emit_bulbs.append((Vector((bx - 0.6, by, 2.35)) + rot1 @ Vector((2.4, -0.4, 0)), 0.10))

    # ---- Boat 2: "Driftwood Garden House" (Catamaran Eco-Barge) at (-7.0, 8.8) ----
    bx, by, br = -7.0, 8.8, -0.18
    rot2 = Matrix.Rotation(br, 3, 'Z')
    for sy in (-1.35, 1.35):
        hp = Vector((bx, by, 0.0)) + rot2 @ Vector((0, sy, 0))
        add_boat_hull(mb, hp.x, hp.y, 0.0, 7.6, 1.25, 0.48, PAL["HULL_OCHRE"], PAL["TEAK"], PAL["PLANK_LIGHT"], rot_z=br, pointed_bow=True, flat_deck=False)
    # Slatted catamaran cross-deck
    for ix in range(-9, 10):
        px = ix * 0.36
        dp = Vector((bx, by, 0.52)) + rot2 @ Vector((px, 0, 0))
        mb.box(dp.x, dp.y, dp.z, 0.28, 3.85, 0.08, PAL["PLANK_LIGHT"] if ix % 2 == 0 else PAL["DRIFTWOOD"], rz=br)
    # A-Frame Eco Cabin + Greenhouse annex
    add_cabin_walls(mb, bx - 0.4, by, 0.56, 4.0, 2.6, 2.05, PAL["DRIFTWOOD"], PAL["BAMBOO"], rot_z=br)
    add_gable_roof(mb, bx - 0.4, by, 2.61, 4.4, 3.0, 1.15, PAL["CANVAS_GREEN"], PAL["TEAK"], rot_z=br)
    # Planter garden beds + wind turbine on stern
    add_clutter_props(mb, Vector((bx, by, 0.56)) + rot2 @ Vector((2.1, -0.9, 0)), br, ("planter", "planter"))
    add_clutter_props(mb, Vector((bx, by, 0.56)) + rot2 @ Vector((-2.6, 0.8, 0)), br, ("barrel", "crate"))
    wt_base = Vector((bx, by, 0.56)) + rot2 @ Vector((-3.2, -1.2, 0))
    wt_top = wt_base + Vector((0, 0, 3.6))
    mb.cyl(wt_base, wt_top, 0.07, 0.04, PAL["TIN_SILVER"], segs=7)
    for b_i in range(3):
        ang_b = b_i * 2.094 + 0.4
        b_tip = wt_top + rot2 @ Vector((0.25, math.cos(ang_b) * 0.85, math.sin(ang_b) * 0.85))
        mb.prism(wt_top + rot2 @ Vector((0.18, 0, 0)), b_tip, 0.10, 0.03, PAL["WALL_WHITE"])
    gw = Vector((bx - 0.4, by, 1.55)) + rot2 @ Vector((0, -1.32, 0))
    add_shuttered_window(mb, gw.x, gw.y, gw.z, 1.35, 0.90, br + math.pi, PAL["BAMBOO"], PAL["GLASS_DARK"], PAL["CANVAS_GREEN"])

    # ---- Boat 3: "Tin-Can Alley" (Junk-Rigged Shanty Boat) at (2.5, 9.2) ----
    bx, by, br = 2.5, 9.2, 0.25
    rot3 = Matrix.Rotation(br, 3, 'Z')
    add_boat_hull(mb, bx, by, 0.0, 8.0, 3.6, 0.58, PAL["HULL_RED"], PAL["BAMBOO"], PAL["PLANK_DARK"], rot_z=br, pointed_bow=True)
    # Multi-patched lower cabin & tilted lean-to roof
    add_cabin_walls(mb, bx - 0.4, by, 0.54, 4.4, 2.5, 2.05, PAL["WALL_MUSTARD"], PAL["TEAK"], rot_z=br)
    add_gable_roof(mb, bx - 0.4, by, 2.59, 4.8, 2.8, 0.72, PAL["TIN_TEAL"], PAL["BAMBOO"], rot_z=br)
    # Attached bamboo veranda awning on port side
    ver_c = Vector((bx - 0.4, by, 2.25)) + rot3 @ Vector((0, -1.75, 0))
    mb.box(ver_c.x, ver_c.y, ver_c.z, 3.6, 1.25, 0.07, PAL["CANVAS_RED"], rx=-0.28, rz=br)
    for px in (-1.6, 0.0, 1.6):
        bp = Vector((bx - 0.4, by, 0.54)) + rot3 @ Vector((px, -2.25, 0))
        mb.cyl(bp, bp + Vector((0, 0, 1.6)), 0.04, 0.04, PAL["BAMBOO"], segs=5)
    # Junk-sail mast + battened crimson furled sail
    m_base = Vector((bx, by, 0.54)) + rot3 @ Vector((2.3, 0.0, 0))
    m_top = m_base + Vector((0, 0, 4.8))
    mb.cyl(m_base, m_top, 0.11, 0.06, PAL["TEAK"], segs=8)
    for sz in (2.3, 3.1, 3.9, 4.5):
        s_p = m_base + Vector((0, 0, sz))
        mb.prism(s_p - rot3 @ Vector((1.1, 0, 0.1)), s_p + rot3 @ Vector((0.8, 0, 0.2)), 0.06, 0.06, PAL["BAMBOO"])
    mb.box(m_top.x - 0.15, m_top.y, m_base.z + 3.4, 1.55, 0.16, 1.9, PAL["CANVAS_RED"], rz=br)
    add_stovepipe(mb, bx - 1.6, by - 0.5, 2.6, 1.3, PAL["TIN_RUST"])
    sw3 = Vector((bx - 0.4, by, 1.55)) + rot3 @ Vector((0, -1.28, 0))
    add_shuttered_window(mb, sw3.x, sw3.y, sw3.z, 0.90, 0.80, br + math.pi, PAL["BAMBOO"], PAL["GLASS_DARK"])
    emit_bulbs.append((Vector((bx - 0.4, by, 2.05)) + rot3 @ Vector((0.8, -2.15, 0)), 0.11))

    # ---- Boat 4: "The Buoyant Boathouse" (Workshop & Bow Gantry Crane) at (10.5, 3.8) ----
    bx, by, br = 10.5, 3.8, -1.38
    rot4 = Matrix.Rotation(br, 3, 'Z')
    add_boat_hull(mb, bx, by, 0.0, 8.6, 4.0, 0.55, PAL["HULL_BLUE"], PAL["IRON_DARK"], PAL["PLANK_DARK"], rot_z=br, pointed_bow=False)
    add_cabin_walls(mb, bx, by, 0.50, 4.6, 3.0, 2.35, PAL["TIN_SILVER"], PAL["STEEL_GREY"], rot_z=br)
    # Sawtooth skylight roof
    add_gable_roof(mb, bx, by, 2.85, 4.8, 3.2, 0.78, PAL["TIN_OCHRE"], PAL["IRON_DARK"], rot_z=br)
    add_stovepipe(mb, bx - 1.2, by, 3.0, 1.1, PAL["IRON_DARK"])
    # Bow A-frame gantry crane holding a hanging salvage crate
    cr_L = Vector((bx, by, 0.52)) + rot4 @ Vector((2.6, -1.25, 0))
    cr_R = Vector((bx, by, 0.52)) + rot4 @ Vector((2.6,  1.25, 0))
    cr_Tip = Vector((bx, by, 3.65)) + rot4 @ Vector((4.2, 0.0, 0))
    mb.prism(cr_L, cr_Tip, 0.12, 0.12, PAL["HULL_OCHRE"])
    mb.prism(cr_R, cr_Tip, 0.12, 0.12, PAL["HULL_OCHRE"])
    mb.prism(cr_Tip, Vector((bx, by, 3.0)) + rot4 @ Vector((1.5, 0.0, 0)), 0.05, 0.05, PAL["IRON_DARK"])
    mb.cyl(cr_Tip, cr_Tip - Vector((0, 0, 1.35)), 0.025, 0.025, PAL["IRON_DARK"], segs=5)
    load_p = cr_Tip - Vector((0, 0, 1.55))
    mb.box(load_p.x, load_p.y, load_p.z, 0.78, 0.65, 0.58, PAL["PLANK_LIGHT"], rz=br + 0.3)
    add_clutter_props(mb, Vector((bx, by, 0.52)) + rot4 @ Vector((-3.2, -0.7, 0)), br, ("barrel", "crate"))
    ww4 = Vector((bx, by, 1.70)) + rot4 @ Vector((0, 1.53, 0))
    add_shuttered_window(mb, ww4.x, ww4.y, ww4.z, 1.2, 0.85, br, PAL["IRON_DARK"], PAL["GLASS_DARK"])

    # ---- Boat 5: "Lantern Pagoda Barge" (Two-Tier Canal Tea/Bunk Boat) at (-11.2, -7.8) ----
    bx, by, br = -11.2, -7.8, 0.42
    rot5 = Matrix.Rotation(br, 3, 'Z')
    add_boat_hull(mb, bx, by, 0.0, 8.2, 3.9, 0.54, PAL["TEAK"], PAL["HULL_RED"], PAL["PLANK_LIGHT"], rot_z=br, pointed_bow=True)
    # Tier 1 + wrap porch columns
    add_cabin_walls(mb, bx - 0.3, by, 0.50, 4.4, 2.5, 2.1, PAL["WALL_CORAL"], PAL["TEAK"], rot_z=br)
    add_gable_roof(mb, bx - 0.3, by, 2.60, 5.1, 3.3, 0.58, PAL["WALL_NAVY"], PAL["TEAK"], rot_z=br, tin_ribs=False)
    # Tier 2 upper bunk pavilion
    add_cabin_walls(mb, bx - 0.4, by, 3.02, 2.9, 1.85, 1.45, PAL["WALL_WHITE"], PAL["HULL_RED"], rot_z=br)
    add_gable_roof(mb, bx - 0.4, by, 4.47, 3.5, 2.4, 0.72, PAL["HULL_RED"], PAL["TEAK"], rot_z=br, tin_ribs=False)
    # Porch railings & glowing corner lanterns
    for s in (-1.0, 1.0):
        rp0 = Vector((bx - 0.3, by, 0.52)) + rot5 @ Vector((-2.3, s * 1.55, 0))
        rp1 = Vector((bx - 0.3, by, 0.52)) + rot5 @ Vector(( 2.3, s * 1.55, 0))
        add_railing(mb, rp0, rp1, 0.72, PAL["TEAK"], PAL["BAMBOO"], n_posts=5)
        for lx in (-2.2, 2.2):
            emit_bulbs.append((Vector((bx - 0.3, by, 2.25)) + rot5 @ Vector((lx, s * 1.52, 0)), 0.13))
    w5 = Vector((bx - 0.3, by, 1.58)) + rot5 @ Vector((0, 1.28, 0))
    add_shuttered_window(mb, w5.x, w5.y, w5.z, 1.15, 0.85, br, PAL["TEAK"], PAL["GLASS_DARK"], PAL["BAMBOO"])

    # ---- Boat 6: "Scrap-Iron Lighthouse Barge" at (10.8, -6.5) ----
    bx, by, br = 10.8, -6.5, -2.55
    rot6 = Matrix.Rotation(br, 3, 'Z')
    add_boat_hull(mb, bx, by, 0.0, 7.8, 3.7, 0.55, PAL["HULL_RUST"], PAL["STEEL_GREY"], PAL["PLANK_DARK"], rot_z=br, pointed_bow=False)
    add_cabin_walls(mb, bx - 0.5, by, 0.52, 3.8, 2.5, 2.0, PAL["WALL_NAVY"], PAL["STEEL_GREY"], rot_z=br)
    add_gable_roof(mb, bx - 0.5, by, 2.52, 4.0, 2.7, 0.55, PAL["TIN_SILVER"], PAL["IRON_DARK"], rot_z=br)
    # Octagonal beacon tower rising from stern cabin
    tb = Vector((bx - 1.4, by, 2.9))
    mb.cyl(tb, tb + Vector((0, 0, 2.2)), 0.72, 0.56, PAL["WALL_WHITE"], segs=8)
    mb.cyl(tb + Vector((0, 0, 1.1)), tb + Vector((0, 0, 1.35)), 0.68, 0.66, PAL["HULL_RED"], segs=8)
    mb.cyl(tb + Vector((0, 0, 2.2)), tb + Vector((0, 0, 2.32)), 0.76, 0.76, PAL["IRON_DARK"], segs=8)
    # Beacon lantern struts + cap cone
    for k in range(4):
        a = k * math.pi * 0.5 + 0.4
        sp = tb + Vector((math.cos(a) * 0.45, math.sin(a) * 0.45, 2.32))
        mb.cyl(sp, sp + Vector((0, 0, 0.65)), 0.03, 0.03, PAL["IRON_DARK"], segs=4)
    mb.cyl(tb + Vector((0, 0, 2.96)), tb + Vector((0, 0, 3.45)), 0.62, 0.04, PAL["HULL_RED"], segs=8)
    emit_bulbs.append((tb + Vector((0, 0, 2.64)), 0.30))
    add_clutter_props(mb, Vector((bx, by, 0.52)) + rot6 @ Vector((2.5, 0.4, 0)), br, ("barrel", "crate"))

    mb.build_object("Shantytown_ConnectedHouseboats_Mesh", col)
    emit_w = get_emit_material("Emit_WarmLantern", EMIT_WARM, 3.2)
    for idx, (pos, r) in enumerate(emit_bulbs):
        emit_orb(f"Houseboat_Lantern_{idx}", col, pos, r, emit_w)


# ---------------------------------------------------------------------------
# 3. Four Bustling Floating Shops
# ---------------------------------------------------------------------------

def build_floating_shops(col):
    mb = MeshBuilder()
    emit_lanterns = []
    emit_cyan = []

    # ---- Shop 1: "Wok & Tide" Floating Noodle Bar at (-4.2, -9.2) ----
    bx, by, br = -4.2, -9.2, 0.06
    rot1 = Matrix.Rotation(br, 3, 'Z')
    add_boat_hull(mb, bx, by, 0.0, 6.8, 3.3, 0.50, PAL["HULL_RED"], PAL["BAMBOO"], PAL["PLANK_LIGHT"], rot_z=br, pointed_bow=False)
    # Open kitchen pavilion + rear wall + steaming wok bar counter
    add_cabin_walls(mb, bx - 0.8, by - 0.6, 0.48, 3.4, 1.4, 2.05, PAL["WALL_MUSTARD"], PAL["TEAK"], rot_z=br)
    add_gable_roof(mb, bx - 0.2, by, 2.55, 4.4, 3.0, 0.72, PAL["CANVAS_RED"], PAL["BAMBOO"], rot_z=br)
    # Front bar counter + 4 round wooden stools
    cnt = Vector((bx, by, 0.98)) + rot1 @ Vector((0.3, 0.85, 0))
    mb.box(cnt.x, cnt.y, cnt.z, 3.2, 0.68, 0.10, PAL["PLANK_LIGHT"], rz=br)
    mb.box(cnt.x, cnt.y, cnt.z - 0.28, 3.0, 0.52, 0.46, PAL["TEAK"], rz=br)
    # Wok stove + copper pot
    wk = Vector((bx, by, 1.06)) + rot1 @ Vector((-0.2, 0.82, 0))
    mb.cyl(wk, wk + Vector((0, 0, 0.20)), 0.34, 0.26, PAL["COPPER"], segs=8)
    for sx in (-1.1, -0.35, 0.4, 1.15):
        stp = Vector((bx, by, 0.48)) + rot1 @ Vector((sx, 1.38, 0))
        mb.cyl(stp, stp + Vector((0, 0, 0.52)), 0.06, 0.06, PAL["TEAK"], segs=6)
        mb.cyl(stp + Vector((0, 0, 0.52)), stp + Vector((0, 0, 0.58)), 0.20, 0.20, PAL["PLANK_LIGHT"], segs=8)
    # Hanging signboard + glowing paper lanterns along eaves
    sb = Vector((bx - 0.2, by, 2.45)) + rot1 @ Vector((0.2, 1.55, 0))
    mb.box(sb.x, sb.y, sb.z, 1.9, 0.09, 0.45, PAL["IRON_DARK"], rz=br)
    emit_cyan.append((sb + rot1 @ Vector((0, 0.06, 0)), 0.14))
    for lx in (-1.4, 0.0, 1.4):
        emit_lanterns.append((Vector((bx - 0.2, by, 2.28)) + rot1 @ Vector((lx, 1.42, 0)), 0.16))

    # ---- Shop 2: "Flotsam & Salvage" Marine Hardware Barge at (4.5, -7.8) ----
    bx, by, br = 4.5, -7.8, -0.22
    rot2 = Matrix.Rotation(br, 3, 'Z')
    add_boat_hull(mb, bx, by, 0.0, 7.2, 3.5, 0.52, PAL["HULL_OCHRE"], PAL["IRON_DARK"], PAL["PLANK_DARK"], rot_z=br, pointed_bow=False)
    add_cabin_walls(mb, bx - 0.5, by + 0.3, 0.48, 3.8, 1.9, 2.15, PAL["TIN_TEAL"], PAL["IRON_DARK"], rot_z=br)
    add_gable_roof(mb, bx - 0.5, by + 0.3, 2.63, 4.2, 2.4, 0.65, PAL["TIN_RUST"], PAL["IRON_DARK"], rot_z=br)
    # Folded awning awning over display deck
    aw = Vector((bx - 0.4, by, 2.25)) + rot2 @ Vector((0, -1.25, 0))
    mb.box(aw.x, aw.y, aw.z, 3.6, 1.35, 0.07, PAL["CANVAS_CREAM"], rx=0.25, rz=br)
    # Salvaged ship propeller & anchors mounted on display rack
    prp = Vector((bx + 1.8, by, 1.15)) + rot2 @ Vector((0, -0.7, 0))
    mb.cyl(prp - Vector((0, 0, 0.65)), prp + Vector((0, 0, 0.5)), 0.07, 0.07, PAL["TEAK"], segs=6)
    for k in range(3):
        a = k * 2.094
        mb.box(prp.x + math.cos(a) * 0.25, prp.y + math.sin(a) * 0.25, prp.z, 0.42, 0.14, 0.04, PAL["BRASS"], rz=a)
    add_clutter_props(mb, Vector((bx, by, 0.50)) + rot2 @ Vector((1.6, 0.6, 0)), br, ("barrel", "crate"))
    # Hanging buoys on stern pole
    mp = Vector((bx, by, 0.50)) + rot2 @ Vector((-2.7, -0.9, 0))
    mb.cyl(mp, mp + Vector((0, 0, 2.8)), 0.06, 0.04, PAL["DRIFTWOOD"], segs=6)
    emit_lanterns.append((mp + Vector((0, 0, 2.75)), 0.15))

    # ---- Shop 3: "Salty Dog" Floating Fishmonger & Bait Skiff at (6.5, 9.2) ----
    bx, by, br = 6.5, 9.2, -0.15
    rot3 = Matrix.Rotation(br, 3, 'Z')
    add_boat_hull(mb, bx, by, 0.0, 6.8, 3.1, 0.48, PAL["HULL_BLUE"], PAL["WALL_WHITE"], PAL["PLANK_LIGHT"], rot_z=br, pointed_bow=True)
    add_cabin_walls(mb, bx - 0.9, by, 0.46, 2.6, 2.1, 1.9, PAL["WALL_WHITE"], PAL["HULL_BLUE"], rot_z=br)
    add_gable_roof(mb, bx - 0.9, by, 2.36, 3.0, 2.4, 0.55, PAL["HULL_BLUE"], PAL["WALL_WHITE"], rot_z=br)
    # Tilted crushed-ice fish display trough in front of cabin
    trp = Vector((bx + 1.2, by, 0.90)) + rot3 @ Vector((0, 0, 0))
    mb.box(trp.x, trp.y, trp.z, 1.4, 1.9, 0.25, PAL["PLANK_LIGHT"], ry=0.22, rz=br)
    mb.box(trp.x, trp.y, trp.z + 0.08, 1.2, 1.7, 0.14, PAL["WATER_FOAM"], ry=0.22, rz=br)
    # Sculpted fish lined up on the ice
    for fi in range(-2, 3):
        fp = trp + rot3 @ Vector((0.05, fi * 0.34, 0.18))
        fcol = PAL["FISH_SILVER"] if fi % 2 == 0 else PAL["FISH_SALMON"]
        mb.cyl(fp - rot3 @ Vector((0.30, 0, 0)), fp + rot3 @ Vector((0.28, 0, 0)), 0.02, 0.08, fcol, segs=6)
    # Fishing rods in stern rack + wooden barrels
    for ri in range(3):
        rp = Vector((bx - 2.3, by, 0.48)) + rot3 @ Vector((0, -0.5 + ri * 0.5, 0))
        mb.cyl(rp, rp + rot3 @ Vector((-0.6, 0, 2.2)), 0.025, 0.01, PAL["BAMBOO"], segs=4)
    emit_lanterns.append((Vector((bx - 0.9, by, 2.15)) + rot3 @ Vector((1.4, 0, 0)), 0.13))

    # ---- Shop 4: "Tidepool Tonic" Apothecary & Radio Shack at (-2.0, 9.6) ----
    bx, by, br = -2.0, 9.6, 0.12
    rot4 = Matrix.Rotation(br, 3, 'Z')
    add_boat_hull(mb, bx, by, 0.0, 6.4, 3.2, 0.50, PAL["WALL_SAGE"], PAL["TEAK"], PAL["PLANK_LIGHT"], rot_z=br, pointed_bow=True)
    add_cabin_walls(mb, bx - 0.3, by, 0.48, 3.5, 2.3, 2.05, PAL["WALL_WHITE"], PAL["TEAK"], rot_z=br)
    add_gable_roof(mb, bx - 0.3, by, 2.53, 3.9, 2.6, 0.65, PAL["CANVAS_GREEN"], PAL["TEAK"], rot_z=br)
    # Bay window shelf with glowing tonic bottles + rooftop ham-radio antenna
    bw = Vector((bx - 0.3, by, 1.48)) + rot4 @ Vector((0, -1.20, 0))
    add_shuttered_window(mb, bw.x, bw.y, bw.z, 1.45, 0.88, br + math.pi, PAL["TEAK"], PAL["GLASS_DARK"], PAL["WALL_SAGE"])
    # Rooftop radio mast + dish
    rm = Vector((bx - 0.8, by, 3.05))
    mb.cyl(rm, rm + Vector((0, 0, 1.6)), 0.04, 0.02, PAL["TIN_SILVER"], segs=6)
    mb.cyl(rm + Vector((0, 0, 0.8)), rm + Vector((0.35, 0.2, 1.05)), 0.05, 0.42, PAL["WALL_WHITE"], segs=8)
    add_clutter_props(mb, Vector((bx + 1.8, by, 0.48)) + rot4 @ Vector((0, 0, 0)), br, ("planter", "crate"))
    emit_cyan.append((bw + rot4 @ Vector((0, -0.10, -0.18)), 0.11))

    mb.build_object("Shantytown_FloatingShops_Mesh", col)
    emit_w = get_emit_material("Emit_WarmLantern", EMIT_WARM, 3.2)
    emit_c = get_emit_material("Emit_CyanNeon", EMIT_CYAN, 3.2)
    for idx, (pos, r) in enumerate(emit_lanterns):
        emit_orb(f"Shop_Lantern_{idx}", col, pos, r, emit_w)
    for idx, (pos, r) in enumerate(emit_cyan):
        emit_orb(f"Shop_Glow_{idx}", col, pos, r, emit_c)


# ---------------------------------------------------------------------------
# Scene assembly & export
# ---------------------------------------------------------------------------

def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"

    c_water = bpy.data.collections.new("Shantytown_WaterAndWalkways")
    c_boats = bpy.data.collections.new("Shantytown_ConnectedHouseboats")
    c_shops = bpy.data.collections.new("Shantytown_FloatingShops")
    for c in (c_water, c_boats, c_shops):
        scene.collection.children.link(c)

    build_water_and_walkways(c_water)
    build_houseboats(c_boats)
    build_floating_shops(c_shops)

    bpy.ops.wm.save_as_mainfile(filepath=BLEND_PATH)
    bpy.ops.export_scene.gltf(filepath=GLB_PATH, export_format="GLB", use_selection=False)
    print(f"Exported {BLEND_PATH} and {GLB_PATH}")


if __name__ == "__main__":
    main()
