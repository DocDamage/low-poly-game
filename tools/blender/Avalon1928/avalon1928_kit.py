"""Shared kit for the 1928 Avalon pack.

Reuses the MeshBuilder, face and assembly code from CityLife/build_more_urban_npcs.py so the
pieces share vertex encoding, proportions and pivots with the existing packs.
1 unit = 1 m, +Y is the front of every piece, Z = 0 is the ground.
"""
from pathlib import Path
from math import sin, cos, pi, tau, radians
import importlib.util
import sys
import bpy
from mathutils import Vector

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("citylife_npcs", HERE.parent / "CityLife" / "build_more_urban_npcs.py")
npcs = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(npcs)
SKIN, HAIR, COAT, PANTS, TRIM, IRIS, KNIT, WHISKERS, BLUSH = range(1, 10)

# heritage.py / CityLife colours
INK, BRICK, TEAL, SAND, SLATE = "221d28", "935348", "447873", "955841", "536663"
MOSS, RUST = "664633", "825c49"
CREAM, CANVAS, TEAK, NAVY, GLASS = "f7f1dc", "e6d5ad", "b37a43", "1a3958", "538597"
RED, GOLD, AMBER, OLIVE, LEAF = "bd3f2d", "eba952", "daa445", "426634", "71813a"
CLAY, STEEL, STONE, TIRE, CHROME = "81513c", "576875", "b6b1a8", "191d25", "dce2ec"
COAL, BLACK, SEAL = "393f49", "292f38", "141b24"
# period additions
MAILGREEN = "4d5336"      # olive drab street letter boxes, post-WWI to 1955
STOPYELLOW = "e8b92e"     # black on yellow STOP, 1920s to 1954
IRONGREEN = "2b4a42"
STRAW, ICE, MARIGOLD, SAIL = "dcb873", "cfe9ef", "ee8a1d", "ede3c8"
GLOW, LAMPGLOW, SAFELIGHT = "ffe2a0", "fff0c8", "d8362a"
EMISSIVE = (GLOW, LAMPGLOW, SAFELIGHT)


class Builder(npcs.MeshBuilder):
    def cbox(self, x, y, z, w, d, h, col, b=0.05):
        """Chamfered box, as in model_tools.box."""
        b = min(w / 3, d / 3, h / 3, b)
        rows = []
        for dz, t in [(-h / 2, b * .7), (-h / 2 + b, 0), (h / 2 - b, 0), (h / 2, b * .7)]:
            a, c, r = w / 2 - t, d / 2 - t, b * .8
            rows.append([(x + u, y + k, z + dz) for u, k in [(-a + r, -c), (a - r, -c), (a, -c + r), (a, c - r),
                                                             (a - r, c), (-a + r, c), (-a, c - r), (-a, -c + r)]])
        self.surface(rows, col)

    def slab(self, sections, col):
        """Loft of rectangles (z, half width, y back, y front)."""
        self.surface([[(-w, y0, z), (w, y0, z), (w, y1, z), (-w, y1, z)] for z, w, y0, y1 in sections], col)

    def gable(self, x, y, z, w, d, h, col, over=0.0):
        """Solid roof prism with its ridge along Y."""
        a, c = w / 2 + over, d / 2 + over
        self.surface([[(x - a, j, z), (x + a, j, z), (x, j, z + h)] for j in (y - c, y + c)], col)

    def disc(self, x, y, z, r, t, col, axis="y", n=16):
        e = {"x": (t / 2, 0, 0), "y": (0, t / 2, 0), "z": (0, 0, t / 2)}[axis]
        self.rod((x - e[0], y - e[1], z - e[2]), (x + e[0], y + e[1], z + e[2]), r, col, n)

    def ball(self, x, y, z, r, col, n=10, m=6):
        self.oval(x, y, z, r, r, r, col, n=n, m=m)

    def text(self, words, x, y, z, size, col, face="+y", fit=None, depth=0.03):
        cu = bpy.data.curves.new("txt", "FONT")
        cu.body, cu.size, cu.extrude = words, size, depth / 2
        cu.align_x = cu.align_y = "CENTER"
        cu.resolution_u = 3
        ob = bpy.data.objects.new("txt", cu)
        bpy.context.scene.collection.objects.link(ob)
        bpy.context.view_layer.update()
        me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        xs, ys = [v.co.x for v in me.vertices], [v.co.y for v in me.vertices]
        cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
        k = min(1.0, fit / (max(xs) - min(xs))) if fit else 1.0
        turn = {"+y": lambda a, b, c: (-a, c, b), "-y": lambda a, b, c: (a, -c, b),
                "+x": lambda a, b, c: (c, a, b), "-x": lambda a, b, c: (-c, -a, b),
                "+z": lambda a, b, c: (a, b, c)}[face]
        o = len(self.verts)
        for v in me.vertices:
            p = turn((v.co.x - cx) * k, (v.co.y - cy) * k, v.co.z)
            self.verts.append((x + p[0], y + p[1], z + p[2]))
        for f in me.polygons:
            self.faces.append(tuple(o + i for i in f.vertices))
            self.colors.append(col)
        bpy.data.objects.remove(ob)
        bpy.data.curves.remove(cu)
        bpy.data.meshes.remove(me)


class Piece:
    """One model: a body mesh plus an optional lettering child that can be hidden for Label3D text."""
    def __init__(self, name, coll):
        self.name, self.coll, self.m, self.t = name, coll, Builder(), Builder()

    def done(self):
        body = self.m.build_mesh(self.name, self.coll)
        if self.t.faces:
            self.t.build_mesh(self.name + "_Lettering", self.coll).parent = body
        return body


def family(ob):
    return [ob] + [c for k in ob.children for c in family(k)]


def fresh(name):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    coll = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(coll)
    return coll


def paint(objs, palette=None, tag="A28"):
    npcs.apply_preview_materials([o for o in objs if o.type == "MESH"], palette or {}, tag, emissive_hexes=EMISSIVE)
    for code, power in ((GLOW, .4), (SAFELIGHT, .25)):     # lit windows sit below lamp bulbs
        want = npcs.hex_to_linear(code)
        for mat in bpy.data.materials:
            if mat.name.startswith(tag + "_Mat") and all(abs(a - b) < .004 for a, b in zip(mat.diffuse_color, want)):
                mat.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = power


def export(name):
    bpy.ops.export_scene.gltf(filepath=str(HERE / f"{name}.glb"), export_format="GLB", export_yup=True,
                              export_vertex_color="ACTIVE", export_apply=False)


def save(name):
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / f"{name}.blend"), compress=True)


def stage(sun=(50, 0, 160), strength=3.2, sky="a9b4bf", sky_strength=0.75, warm="fff1dc"):
    s = bpy.context.scene
    s.render.engine = "BLENDER_EEVEE"
    s.eevee.taa_render_samples = 48
    s.eevee.use_raytracing = True
    s.view_settings.view_transform = "Standard"
    w = bpy.data.worlds.new("Sky")
    s.world = w
    if not w.node_tree:
        w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (*npcs.hex_to_linear(sky), 1)
    bg.inputs[1].default_value = sky_strength
    light = bpy.data.lights.new("Sun", "SUN")
    light.energy, light.angle, light.color = strength, 0.03, npcs.hex_to_linear(warm)
    o = bpy.data.objects.new("Sun", light)
    o.rotation_euler = [radians(a) for a in sun]
    s.collection.objects.link(o)


def shoot(path, eye, look, lens=45, size=(1600, 800)):
    s = bpy.context.scene
    cam = bpy.data.cameras.new("Cam")
    cam.lens, cam.clip_end = lens, 2000
    o = bpy.data.objects.new("Cam_" + Path(path).stem, cam)
    s.collection.objects.link(o)
    o.location = eye
    o.rotation_euler = (Vector(look) - Vector(eye)).to_track_quat("-Z", "Y").to_euler()
    s.camera = o
    s.render.resolution_x, s.render.resolution_y = size
    s.render.filepath = str(HERE / path)
    bpy.ops.render.render(write_still=True)


def floor(col="8b939c", size=400):
    b = Builder()
    b.box(0, 0, -.06, size, size, .1, col)
    ob = b.build_mesh("PreviewFloor", bpy.context.scene.collection)
    paint([ob], tag="Floor")
    return ob


def report(objs):
    bpy.context.view_layer.update()
    for o in objs:
        fam = [k for k in family(o) if k.type == "MESH"]
        pts = [k.matrix_world @ Vector(c) for k in fam for c in k.bound_box]
        dims = [round(max(p[i] for p in pts) - min(p[i] for p in pts), 2) for i in range(3)]
        print(f"{o.name:30s} {dims} ground {min(p[2] for p in pts):.3f} faces {sum(len(k.data.polygons) for k in fam)}")


def gallery(prefix, rows, gap=2.0, eye=(5, 46, 11), z=4.2, lens=40, spacing=60, size=(1800, 800)):
    """Lay the pieces out in rows, then render each row on its own, framed to its width."""
    s = bpy.context.scene
    everything = [o for r in rows for top in r for o in family(top)]
    spans = []
    for r, row in enumerate(rows):
        def wide(o):
            xs = [(k.matrix_world @ Vector(c)).x for k in family(o) if k.type == "MESH" for c in k.bound_box]
            return max(xs) - min(xs), (max(xs) + min(xs)) / 2 - o.location.x
        bpy.context.view_layer.update()
        ws = [wide(o) for o in row]
        total = sum(w + gap for w, _ in ws)
        x = total / 2
        for o, (w, off) in zip(row, ws):
            o.location.x, o.location.y = x - (w + gap) / 2 - off, o.location.y - spacing * r
            x -= w + gap
        spans.append(total)
    for r, row in enumerate(rows):
        show = {k.name for o in row for k in family(o)}
        for o in everything:
            o.hide_render = o.name not in show
        dist = spans[r] * lens / 36 * 1.06
        base = -spacing * r
        zz = z[r] if isinstance(z, tuple) else z
        shoot(f"{prefix}_{r + 1}.png", (eye[0] * dist / 46, base + dist, zz + eye[2] * dist / 46), (0, base, zz), lens, size)
    for o in everything:
        o.hide_render = False
