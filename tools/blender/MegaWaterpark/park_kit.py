"""Helpers shared by the Mega Waterpark and the Candy Factory: tracks, planar ground, people, export.

1 unit = 1 m, +Y is north, Z = 0 is the ground.
"""
import json
import shutil
import sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "Avalon1928"))
import avalon1928_kit as kit
from avalon1928_kit import *
from mathutils import Matrix
from mathutils.geometry import delaunay_2d_cdt

UP = Vector((0, 0, 1))


# ---------------------------------------------------------------- tracks
def spline(points, step=.6, closed=False):
    """Centripetal-ish Catmull-Rom through the points, resampled to an even step."""
    p = [Vector(q) for q in points]
    n = len(p)
    raw = []
    for i in range(n if closed else n - 1):
        g = lambda k: p[k % n] if closed else p[max(0, min(n - 1, k))]
        a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2)
        m = max(4, int((c - b).length / .15))
        for k in range(m):
            t = k / m
            raw.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    raw.append(p[0].copy() if closed else p[-1].copy())
    total = sum((b - a).length for a, b in zip(raw, raw[1:]))
    count = max(2, round(total / step))
    out, want, gone = [raw[0]], total / count, 0.0
    for a, b in zip(raw, raw[1:]):
        seg = (b - a).length
        while seg > 1e-9 and gone + seg >= want * len(out) - 1e-6 and len(out) <= count:
            out.append(a.lerp(b, min(1, (want * len(out) - gone) / seg)))
        gone += seg
    if closed:
        out = out[:count]
    return out


def frames(pts, ups=None, closed=False):
    """(point, side, up) along the track. side is to the right of travel."""
    made, n = [], len(pts)
    for i, p in enumerate(pts):
        a = pts[(i - 1) % n] if closed else pts[max(0, i - 1)]
        b = pts[(i + 1) % n] if closed else pts[min(n - 1, i + 1)]
        t = (b - a).normalized()
        u = ups[i] if ups else UP
        s = t.cross(u)
        if s.length < .05:
            s = made[-1][1].copy() if made else Vector((1, 0, 0))
        s.normalize()
        made.append((p, s, s.cross(t).normalized()))
    return made


def sweep(m, fr, section, col, closed=False, ring=False, every=1):
    """Run a cross-section [(side, up), ...] along frames. col may be a list, changing every `every` steps."""
    rows = [[tuple(p + s * a + u * b) for a, b in section] for p, s, u in fr]
    if ring:
        rows.append(rows[0])
    cols = col if isinstance(col, (list, tuple)) else [col]
    for k in range(0, len(rows) - 1, every):
        m.surface(rows[k:k + every + 1], cols[(k // every) % len(cols)], closed=closed, caps=False)


def arc(r, a0, a1, n=8):
    """Round trough section, bottom at the track point."""
    return [(r * sin(radians(a0 + (a1 - a0) * k / n)), r - r * cos(radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]


def rim(m, fr, section, r, col, n=5):
    for a, b in (section[0], section[-1]):
        m.strand([(*(p + s * a + u * b), r) for p, s, u in fr], col, n)


def loop_belt(m, fr, half, col, t=.08, ring=False):
    sweep(m, fr, [(-half, 0), (half, 0), (half, -t), (-half, -t)], col, closed=True, ring=ring)


# ---------------------------------------------------------------- flat ground cut into regions
def inside(p, poly):
    hit, j = False, len(poly) - 1
    for i in range(len(poly)):
        (xi, yi), (xj, yj) = poly[i], poly[j]
        if (yi > p[1]) != (yj > p[1]) and p[0] < (xj - xi) * (p[1] - yi) / (yj - yi) + xi:
            hit = not hit
        j = i
    return hit


def ground(outer, regions, base):
    """Yield (triangle, colour). regions = [(polygon, colour or None)], the first match wins, None is a hole."""
    vs, es = [], []
    for poly in [outer] + [r[0] for r in regions]:
        o = len(vs)
        vs += [Vector(p[:2]) for p in poly]
        es += [(o + i, o + (i + 1) % len(poly)) for i in range(len(poly))]
    v, _, f, *_ = delaunay_2d_cdt(vs, es, [], 1, 1e-4)
    for t in f:
        c = sum((v[i] for i in t), Vector((0, 0))) / len(t)
        col = base
        for poly, q in regions:
            if inside(c, poly):
                col = q
                break
        if col:
            yield [tuple(v[i]) for i in t], col


def tri(m, pts, col):
    o = len(m.verts)
    m.verts.extend(pts)
    m.faces.append(tuple(range(o, o + len(pts))))
    m.colors.append(col)


def ngon(cx, cy, rx, ry=None, n=16, turn=0):
    return [(cx + rx * cos(turn + k * tau / n), cy + (ry or rx) * sin(turn + k * tau / n)) for k in range(n)]


# ---------------------------------------------------------------- people, in the pack's own proportions
def tone(code, r, g=None, b=None):
    g, b = r if g is None else g, r if b is None else b
    return "".join(f"{max(0, min(255, round(int(code[2 * i:2 * i + 2], 16) * k))):02x}" for i, k in enumerate((r, g, b)))


def graft(dst, src, mat, pal):
    """Add src to dst, moved by mat, with palette slots turned into plain colours."""
    o = len(dst.verts)
    dst.verts += [tuple(mat @ Vector(v)) for v in src.verts]
    dst.faces += [tuple(o + i for i in f) for f in src.faces]
    for c in src.colors:
        key, t = c if isinstance(c, tuple) else (c, 1.0)
        if key == BLUSH:
            key = tone(pal[SKIN], 1, .81, .80)
        elif isinstance(key, int):
            key = pal[key]
        dst.colors.append(tone(key, t ** .91) if t != 1 else key)


STAND = dict(thigh=(0, 0), calf=0, arm=((0, 7), (0, 7)), hand=12)
WAVE = dict(thigh=(0, 0), calf=0, arm=((150, 20), (0, 7)), hand=14)
SIT = dict(thigh=(84, 84), calf=-70, arm=((32, 12), (32, 12)), hand=20)
LOUNGE = dict(thigh=(62, 62), calf=-18, arm=((24, 30), (24, 30)), hand=10, lean=38)
DRIVE = dict(thigh=(84, 84), calf=-64, arm=((62, -4), (62, -4)), hand=18)
SURF = dict(thigh=(30, -18), calf=-26, arm=((14, 64), (14, 64)), hand=16)
PRONE = dict(thigh=(-6, -2), calf=-6, arm=((150, 8), (150, 8)), hand=26, head=52)
PRESENT = dict(thigh=(0, 0), calf=0, arm=((74, 26), (0, 7)), hand=12)


def figure(dst, at=(0, 0, 0), turn=0, pose=STAND, skin="edb18c", hair="462e27", top=None, bottom="d8692e", shoes=None,
           iris="3c6e8f", hat="crop", trim="f7f1dc", coat=False, sleeves=False, legs=False, smile=True, tilt=0, scale=1.0, glasses=None):
    """A person whose feet (or seat, for seated poses) are at `at`. turn: degrees, 0 looks along +Y."""
    pal = {SKIN: skin, HAIR: hair, COAT: top or skin, PANTS: bottom, TRIM: trim, IRIS: iris, KNIT: top or skin, WHISKERS: hair}
    seated = pose in (SIT, DRIVE, LOUNGE)
    base = .12 if seated else (.14 if pose is PRONE else .798 - (.09 if pose is SURF else 0))
    M = Matrix.Translation(at) @ Matrix.Rotation(radians(turn), 4, "Z") @ Matrix.Scale(scale, 4)
    if pose is PRONE:
        M = M @ Matrix.Translation((0, -.2, base)) @ Matrix.Rotation(radians(-90), 4, "X")
    else:
        M = M @ Matrix.Translation((0, 0, base)) @ Matrix.Rotation(radians(tilt), 4, "X")
    R = lambda a, ax: Matrix.Rotation(radians(a), 4, ax)
    T = Matrix.Translation
    add = lambda b, mat: graft(dst, b, mat, pal)
    body = M @ R(pose.get("lean", 0), "X")
    b = Builder()
    b.lathe([(-.06, .186, .14), (.065, .198, .149), (.255, .198, .148), (.39, .218, .144), (.458, .196, .125), (.498, .104, .095)], COAT, 14)
    b.lathe([(.462, .088, .082), (.567, .075, .073)], SKIN, 10)
    b.lathe([(-.1, .18, .14), (-.06, .2, .155), (.07, .203, .153)], PANTS, 14)
    if coat:
        b.lathe([(-.34, .25, .2), (.02, .208, .16), (.24, .206, .156), (.39, .226, .152), (.46, .2, .13)], COAT, 14)
        b.box(0, .165, .12, .02, .03, .56, "c3c9cc")
        for z in (.02, .14, .26):
            b.ball(.03, .175, z, .014, INK, 6, 4)
        b.box(0, .15, .38, .1, .03, .13, TRIM)
    add(b, body)
    b = Builder()
    npcs.build_face(b, dict(smile=smile, glasses=glasses))
    npcs.add_headgear(b, dict(hat=hat))
    add(b, body @ T((0, 0, .542)) @ R(pose.get("head", -pose.get("lean", 0) * .6), "X") @ Matrix.Scale(1.13, 4))
    for i, s in enumerate((1, -1)):
        fx, fy = pose["arm"][i]
        A = body @ T((.214 * s, 0, .422)) @ R(fx, "X") @ R(-fy * s, "Y")
        b = Builder()
        b.lathe([(.038, .042, .046), (.022, .066, .072), (-.035, .086, .092), (-.185, .076, .082), (-.28, .072, .076)], COAT if (top and sleeves) or coat else SKIN, 10)
        add(b, A)
        b = Builder()
        b.lathe([(.015, .066, .07), (-.105, .064, .068), (-.205, .052, .056)], COAT if coat else SKIN, 10)
        b.oval(0, 0, -.255, .05, .059, .08, SKIN, n=8, m=4)
        add(b, A @ T((0, 0, -.27)) @ R(pose["hand"], "X"))
        L = M @ T((.094 * s, 0, 0)) @ R(pose["thigh"][i], "X")
        b = Builder()
        b.lathe([(.072, .108, .126), (-.055, .108, .122), (-.22, .1, .11), (-.376, .094, .098)], PANTS if legs else SKIN, 10)
        if not legs:
            b.lathe([(.08, .112, .13), (-.2, .118, .126)], PANTS, 10)
        add(b, L)
        b = Builder()
        b.lathe([(.036, .094, .098), (-.14, .088, .09), (-.335, .07, .072)], PANTS if legs else SKIN, 10)
        b.oval(0, .06, -.368, .082, .15, .055, shoes or SKIN, n=10, m=5)
        add(b, L @ T((0, 0, -.36)) @ R(pose["calf"], "X"))


FOLK = [dict(skin="edb18c", hair="462e27", bottom="d8692e"), dict(skin="935940", hair="221d24", top="447873", bottom="447873", hat="bun"),
        dict(skin="ffc99c", hair="d49844", bottom="3f7fb0"), dict(skin="bf7651", hair="221d24", top="e0b23c", bottom="e0b23c", hat="ponytail"),
        dict(skin="73432f", hair="221d24", bottom="d95f5f", hat="afro"), dict(skin="f2b98f", hair="a34a28", top="d95f8a", bottom="39404c", hat="ponytail"),
        dict(skin="e7a777", hair="5e3a2e", top="71813a", bottom="39404c", hat="back_cap"), dict(skin="d88e61", hair="221d24", top="7a6bb0", bottom="7a6bb0", hat="bun")]


# ---------------------------------------------------------------- scene and export
class Scene:
    def __init__(self, name, here):
        kit.HERE = self.here = Path(here)
        self.name = name
        self.coll = fresh(name)
        self.root = bpy.data.objects.new(name, None)
        self.coll.objects.link(self.root)
        self.made, self.clear, self.hidden = {}, {}, []

    def add(self, m, name, at=(0, 0, 0), turn=0, see_through=None, hidden=False):
        ob = m.build_mesh(name, self.coll)
        ob.parent = self.root
        ob.location = at
        ob.rotation_euler.z = radians(turn)
        self.made[name] = ob
        if see_through:
            self.clear[name] = see_through
        if hidden:
            self.hidden.append(ob)
        return ob

    def finish(self, layout, glow=1.0):
        solid = [o for n, o in self.made.items() if n not in self.clear]
        paint(solid, tag="P")
        for n, (code, alpha) in self.clear.items():
            mat = bpy.data.materials.get(f"Clear_{code}") or bpy.data.materials.new(f"Clear_{code}")
            if not mat.node_tree:
                mat.use_nodes = True
            b = mat.node_tree.nodes["Principled BSDF"]
            b.inputs["Base Color"].default_value = (*npcs.hex_to_linear(code), 1)
            b.inputs["Alpha"].default_value = alpha
            b.inputs["Roughness"].default_value = .07
            mat.surface_render_method = "BLENDED"
            me = self.made[n].data
            me.materials.clear()
            me.materials.append(mat)
            for p in me.polygons:
                p.material_index = 0
        for mat in bpy.data.materials:
            s = mat.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
            e = mat.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value
            s.default_value = min(glow, s.default_value) if mat.name.startswith("P_Mat") and max(e[:3]) > .02 and s.default_value > 0 else 0.0
        for o in self.made.values():                         # Godot multiplies vertex colours in, so leave materials only
            while o.data.color_attributes:
                o.data.color_attributes.remove(o.data.color_attributes[0])
        (self.here / f"{self.name}.layout.json").write_text(json.dumps(layout, separators=(",", ":")))
        bpy.ops.export_scene.gltf(filepath=str(self.here / f"{self.name}.glb"), export_format="GLB", export_yup=True, export_vertex_color="NONE", export_apply=False)
        for f in (f"{self.name}.glb", f"{self.name}.layout.json"):
            shutil.copy(self.here / f, self.here / "demo" / f)
        for o in self.hidden:
            o.hide_render = o.hide_viewport = True
        save(self.name)
        shown = [o for o in self.made.values() if o not in self.hidden]
        print("objects", len(shown), "faces", sum(len(o.data.polygons) for o in shown), "materials", len(bpy.data.materials))


def rounded(points, d=3):
    return [[round(c, d) for c in p] for p in points]
