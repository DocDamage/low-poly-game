"""Walk-in buildings and residents in the story-mode style.

Look: Bell Street and Union Station (quoins, cream trim, teak mullions, slate hips), the story room kit
(cream plaster over navy wainscot, teak rails, plank floors) and people assembled from the game's own
data/cast/HarborCast.glb parts with the pivots of scripts/world/resident.gd.

1 unit = 1 m, +Y is north, Z = 0 is the ground. Buildings face south. People look along local +Y.
Colours are hex strings with an optional finish: "m:" metal, "s:" satin, "g:" lit, "c:" clear glass, "w:" water.
Furniture is in story_props.py.
"""
import json
import random
import sys
from contextlib import contextmanager
from math import atan2, cos, hypot, pi, radians, sin, tau
from pathlib import Path

sys.dont_write_bytecode = True
BLENDER = Path(__file__).resolve().parent
sys.path.insert(0, str(BLENDER / "Avalon1928"))
import bpy
import bmesh
from mathutils import Matrix, Vector
from mathutils.geometry import delaunay_2d_cdt
import avalon1928_kit as kit
from avalon1928_kit import Builder

REPO = BLENDER.parents[1]
INK, BRICK, TEAL, SAND, SLATE, MOSS = "221d28", "935348", "447873", "955841", "536663", "664633"
CREAM, CANVAS, TEAK, NAVY = "f7f1dc", "e6d5ad", "b37a43", "1a3958"
RED, GOLD, AMBER, LEAF, OLIVE = "bd3f2d", "m:eba952", "daa445", "71813a", "426634"
CLAY, STEEL, STONE, CHROME = "81513c", "m:8b99a6", "b6b1a8", "m:dce2ec"
COAL, SEAL, ROOFGREEN, PLUM, ROSE = "393f49", "141b24", "4f7a6c", "6d3558", "c46a6a"
WHITE, LAWN, HEDGE, BEACH, PALE = "fff8ea", "7fa650", "3f7048", "ecd3a0", "e9dfc6"
GLASS, CLEAR = "c:8fc3d6", "c:cfe9ef"
LAMP, WARM, SCREEN, NEON = "g:fff0c8", "g:ffd98a", "g:7fe3ee", "g:ff6fb0"
WATER = "w:2f9fb0"
ALPHA = {GLASS: .34, CLEAR: .2}


def lin(code):
    return kit.npcs.hex_to_linear(code)


def split(c):
    key, t = c if isinstance(c, tuple) else (c, 1.0)
    if key[1:2] == ":":
        return key[0], key[2:], t
    return "d", key, t


def tint(c, t):
    key, k = c if isinstance(c, tuple) else (c, 1.0)
    return (key, k * t)


def material(finish, code):
    """Matte, satin and metal are one vertex-coloured material each. Lit, glass and water get one per colour."""
    name = {"d": "Story_Matte", "s": "Story_Satin", "m": "Story_Metal"}.get(finish) or {"g": "Lit_", "c": "Glass_", "w": "Water_"}[finish] + code
    mat = bpy.data.materials.get(name)
    if mat:
        return mat
    mat = bpy.data.materials.new(name)
    if not mat.node_tree:
        mat.use_nodes = True
    tree, b = mat.node_tree, mat.node_tree.nodes["Principled BSDF"]
    b.inputs["Specular IOR Level"].default_value = .25
    b.inputs["Roughness"].default_value = {"d": .83, "s": .36, "m": .3, "g": .6, "c": .08, "w": .06}[finish]
    if finish in "dsm":
        n = tree.nodes.new("ShaderNodeVertexColor")
        n.layer_name = "Color"
        tree.links.new(n.outputs[0], b.inputs["Base Color"])
        b.inputs["Metallic"].default_value = .5 if finish == "m" else 0
    else:
        rgb = (*lin(code), 1)
        b.inputs["Base Color"].default_value = mat.diffuse_color = rgb
        if finish == "g":
            b.inputs["Emission Color"].default_value = rgb
            b.inputs["Emission Strength"].default_value = 1.0
        else:
            b.inputs["Alpha"].default_value = ALPHA.get(f"{finish}:{code}", .72)
            mat.surface_render_method = "BLENDED"
    return mat


class Pen(Builder):
    """The 1928 mesh builder plus a few shapes, with a finish per face."""

    def quad(self, pts, c):
        o = len(self.verts)
        self.verts.extend(tuple(p) for p in pts)
        self.faces.append(tuple(range(o, o + len(pts))))
        self.colors.append(c)

    def slabs(self, x0, x1, y0, y1, z0, z1, c):
        self.box((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, x1 - x0, y1 - y0, z1 - z0, c)

    def cyl(self, x, y, z0, z1, r, c, n=12, r2=None):
        self.lathe([(z0, r, r, y, x), (z1, r if r2 is None else r2, r if r2 is None else r2, y, x)], c, n)

    def spin(self, x, y, z, rows, c, n=12):
        self.lathe([(z + h, r, r, y, x) for h, r in rows], c, n)

    def ring(self, x, y, z, r, t, c, axis="z", n=20, a0=0.0, a1=tau):
        q = {"z": lambda a: (x + r * cos(a), y + r * sin(a), z), "y": lambda a: (x + r * cos(a), y, z + r * sin(a)), "x": lambda a: (x, y + r * cos(a), z + r * sin(a))}[axis]
        for k in range(n):
            self.rod(q(a0 + (a1 - a0) * k / n), q(a0 + (a1 - a0) * (k + 1) / n), t, c, 5)

    def cooked(self, name, flat_up=False):
        me = bpy.data.meshes.new(name)
        me.from_pydata([tuple(v) for v in self.verts], [], self.faces)
        slots, keys, rgba = {}, [], []
        # Godot only reads vertex colours for a material that is not a mesh's first surface somewhere: matte goes last.
        for fin, code in sorted({(q[0], q[1] if q[0] in "gcw" else "") for q in map(split, self.colors)}, key=lambda q: ("gcwmsd".index(q[0]), q[1])):
            slots[fin, code] = len(slots)
            me.materials.append(material(fin, code))
        for f, c in zip(self.faces, self.colors):
            fin, code, t = split(c)
            key = (fin, code if fin in "gcw" else "")
            keys.append(slots[key])
            px = (*[min(1.0, v * t * t) for v in lin(code)], 1.0) if fin in "dsm" else (1, 1, 1, 1)
            rgba.extend(px * len(f))
        me.polygons.foreach_set("material_index", keys)
        ca = me.color_attributes.new(name="Color", type="FLOAT_COLOR", domain="CORNER")
        ca.data.foreach_set("color", rgba)
        me.color_attributes.active_color = ca
        bm = bmesh.new()
        bm.from_mesh(me)
        if flat_up:
            for f in bm.faces:
                if f.normal.z < 0:
                    f.normal_flip()
        else:
            bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
        bm.to_mesh(me)
        bm.free()
        me.update()
        return me


POINTS, PATHS = ("at", "look", "exit", "to", "base", "top"), ("pts", "ends", "pads", "spots")


class World:
    """Collects layers, moving nodes, collision and the interaction sheet, then writes .blend, .glb and .json."""

    def __init__(self, name, here):
        kit.HERE = self.here = Path(here)
        self.name = name
        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.coll = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(self.coll)
        self.pens, self.nodes, self.flat, self.hidden = {}, [], set(), set()
        self.lay = dict(things=[], people=[], lights=[], rooms=[], runs=[], zones=[], info={})
        self.names = set()
        self.cast = Cast()
        self.pens["COL"] = self.col = Pen()

    def pen(self, name, flat=False):
        if name not in self.pens:
            self.pens[name] = Pen()
            if flat:
                self.flat.add(name)
        return self.pens[name]

    @contextmanager
    def place(self, x, y, z=0.0, turn=0.0, scale=1.0):
        """Everything made inside is built in local coordinates and then moved."""
        m = Matrix.Translation((x, y, z)) @ Matrix.Rotation(radians(turn), 4, "Z") @ Matrix.Scale(scale, 4)
        marks = {k: len(p.verts) for k, p in self.pens.items()}
        n0 = len(self.nodes)
        l0 = {k: len(v) for k, v in self.lay.items() if isinstance(v, list)}
        yield
        for k, p in self.pens.items():
            s = marks.get(k, 0)
            p.verts[s:] = [tuple(m @ Vector(v)) for v in p.verts[s:]]
        for nd in self.nodes[n0:]:
            if nd["parent"] is None:
                nd["mat"] = m @ nd["mat"]
        for k, v in self.lay.items():
            if not isinstance(v, list):
                continue
            for d in v[l0.get(k, 0):]:
                for q in POINTS:
                    if q in d:
                        d[q] = list(m @ Vector(d[q]))
                for q in PATHS:
                    if q in d:
                        d[q] = [list(m @ Vector(p)) for p in d[q]]
                if "turn" in d:
                    d["turn"] += turn
                if "by" in d:
                    d["by"] = list(m.to_3x3() @ Vector(d["by"]))
                if "box" in d:                             # rooms keep a local rectangle and its frame
                    d["frame"] = [list(r) for r in (m @ Matrix(d["frame"]))]

    def node(self, name, pen=None, at=(0, 0, 0), turn=0.0, parent=None, mesh=None, rot=None, hide=False):
        """A separate object the game can move. Pass mesh to share geometry."""
        assert name not in self.names, name
        self.names.add(name)
        if mesh is None and pen is not None:
            mesh = pen.cooked(name)
        r = Matrix.Rotation(radians(turn), 4, "Z")
        if rot:
            r = r @ Matrix.Rotation(rot[0], 4, "X") @ Matrix.Rotation(rot[1], 4, "Y")
        self.nodes.append(dict(name=name, mesh=mesh, mat=Matrix.Translation(at) @ r, parent=parent))
        if hide:
            self.hidden.add(name)
        return mesh

    def thing(self, kind, at, text="", **kw):
        d = dict(kind=kind, at=list(at), text=text, reach=kw.pop("reach", 1.9), **kw)
        self.lay["things"].append(d)
        return d

    def run(self, kind, **kw):
        """Motion that never stops: spin, path, wave, foucault."""
        self.lay["runs"].append(dict(kind=kind, **kw))

    def zone(self, kind, x0, x1, y0, y1, z0, z1, **kw):
        """A box that does something to whoever stands in it: lean, sway, shift, leap, enter."""
        self.lay["zones"].append(dict(kind=kind, box=[x0, x1, y0, y1, z0, z1], frame=[list(r) for r in Matrix.Identity(4)], **kw))

    def light(self, x, y, z, energy=1.4, reach=9, color="ffe9c0", **kw):
        self.lay["lights"].append(dict(at=[x, y, z], energy=energy, range=reach, color=color, **kw))

    def room(self, name, x0, x1, y0, y1, z0=-.5, z1=3.6):
        self.lay["rooms"].append(dict(name=name, box=[x0, x1, y0, y1, z0, z1], frame=[list(r) for r in Matrix.Identity(4)]))

    def hard(self, x, y, z0, w, d, h, turn=0.0):
        self.col.box(x, y, z0 + h / 2, w, d, h, INK, tilt_z=radians(turn))

    def finish(self):
        made = {}
        for name, p in self.pens.items():
            if not p.faces:
                continue
            ob = bpy.data.objects.new(name, p.cooked(name, name in self.flat))
            self.coll.objects.link(ob)
            made[name] = ob
        people = bpy.data.collections.new(self.name + "_Cast")
        bpy.context.scene.collection.children.link(people)
        for nd in self.nodes:
            ob = bpy.data.objects.new(nd["name"], nd["mesh"])
            (people if nd.get("cast") else self.coll).objects.link(ob)
            made[nd["name"]] = ob
            if nd["parent"]:
                ob.parent = made[nd["parent"]]
            ob.matrix_local = nd["mat"]
        bpy.context.view_layer.update()
        self.lay["hidden"] = sorted(self.hidden)

        def clean(v):
            if isinstance(v, float):
                return round(v, 3)
            if isinstance(v, (list, tuple, Vector)):
                return [clean(q) for q in v]
            if isinstance(v, dict):
                return {k: clean(q) for k, q in v.items()}
            return v
        for t in self.lay["things"] + self.lay["runs"]:
            for q in ([t["node"]] if "node" in t else []) + list(t.get("nodes", [])) + list(t.get("show", [])) + [t[k] for k in ("hold", "foe") if k in t]:
                assert q in made, (t["kind"], q)
        (self.here / f"{self.name}.layout.json").write_text(json.dumps(clean(self.lay), separators=(",", ":")), encoding="utf8")
        bpy.ops.export_scene.gltf(filepath=str(self.here / f"{self.name}.glb"), export_format="GLB", export_yup=True, export_vertex_color="MATERIAL", export_apply=False)
        gone = set(self.hidden)                            # parents come before their children
        for nd in self.nodes:
            if nd["parent"] in gone:
                gone.add(nd["name"])
        for n in gone | {"COL"}:
            made[n].hide_render = made[n].hide_viewport = True
        for i, q in enumerate(self.lay["lights"]):         # the same lamps, so the .blend lights up as in the demo
            if q.get("node") in self.hidden or q.get("night"):
                continue
            lamp = bpy.data.lights.new(f"Lamp_{i}", "POINT")
            lamp.energy, lamp.color, lamp.shadow_soft_size, lamp.use_shadow = q["energy"] * 45, lin(q["color"]), .3, False
            lamp.use_custom_distance, lamp.cutoff_distance = True, q["range"]
            o = bpy.data.objects.new(f"Lamp_{i}", lamp)
            o.location = q["at"]
            self.coll.objects.link(o)
        for n in self.lay["info"].get("airy", []):
            made[n].visible_shadow = False
        self.made = made
        kit.stage(sun=(46, 0, 34), strength=3.0, sky="b9d3de", sky_strength=.85)
        bpy.context.scene.eevee.taa_render_samples = 24
        kit.save(self.name)
        polys = sum(len(o.data.polygons) for n, o in made.items() if o.type == "MESH" and n != "COL")
        print(f"DONE {self.name}: {len(made)} objects, {polys} faces, {len(self.lay['things'])} interactions, {len(self.lay['people'])} people, {len(self.lay['lights'])} lamps")

    def shots(self, views):
        """views: (file, eye, look, lens, [name prefixes to lift off]). Arguments after -- pick some, or none."""
        want = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
        if "none" in want:
            return
        for name, eye, look, lens, hide in views:
            if want and name not in want:
                continue
            gone = [o for n, o in self.made.items() if any(n.startswith(h) for h in hide)]
            for o in gone:
                o.hide_render = True
            kit.shoot(name + ".png", eye, look, lens, (1600, 900))
            for o in gone:
                o.hide_render = False


# ---------------------------------------------------------------- residents
SHORT = (1, 2, 3, 5, 8, 10, 11, 14, 16)
STAND = dict(arm=(-4, -4), fore=(11, 11), leg=(0, 0), calf=0, hips=.798)
SIT = dict(arm=(21, 21), fore=(44, 44), leg=(85, 85), calf=-86, hips=.58)
SERVE = dict(STAND, arm=(34, 34), fore=(56, 56))
HOLD = dict(STAND, arm=(-4, 30), fore=(11, 62))
WAVE = dict(STAND, arm=(-4, 150), fore=(11, 30))
PLAY = dict(STAND, arm=(38, 38), fore=(52, 52))
SITPLAY = dict(SIT, arm=(38, 38), fore=(52, 52))
LIE = dict(arm=(12, 12), fore=(8, 8), leg=(0, 0), calf=0, hips=.16, lie=True)


class Cast:
    """Meshes from the game's cast library, recoloured through the same palette slots as wardrobe.gdshader."""

    def __init__(self):
        self.parts = {}
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=str(REPO / "data" / "cast" / "HarborCast.glb"))
        for o in set(bpy.data.objects) - before:
            if o.type == "MESH":
                me = o.data
                ca = me.color_attributes[0].data
                self.parts[o.name] = ([tuple(v.co) for v in me.vertices], [tuple(p.vertices) for p in me.polygons], [tuple(ca[p.loop_start].color) for p in me.polygons])
            bpy.data.objects.remove(o, do_unlink=True)

    def put(self, dst, key, pal):
        v, f, c = self.parts[key]
        o = len(dst.verts)
        dst.verts.extend(v)
        for face, (r, g, b, a) in zip(f, c):
            dst.faces.append(tuple(o + i for i in face))
            if a < .5:
                slot = round(r * 10)
                if slot == 9:
                    s = pal[1]
                    dst.colors.append("".join(f"{min(255, round(int(s[k:k + 2], 16) * m)):02x}" for k, m in ((0, 1), (2, .81), (4, .8))))
                else:
                    dst.colors.append((pal[slot], round(g, 2)))
            else:
                dst.colors.append("".join(f"{max(0, min(255, round(q * 255))):02x}" for q in (r, g, b)))


SKINS = ["d88e61", "f2b98f", "935940", "73432f", "e7a777", "ad6849", "ffc99c", "bf7651"]
HAIRS = ["302428", "462e27", "241f28", "a34a28", "e1ae5e", "61372b", "352c32", "a8a2a1"]


def person(w, name, at, turn=0, pose=STAND, act="idle", lines=(), title="", talk=True, hold=None, skirt=None, apron=None, scale=1.0, solid=True, extra=None, star=None, **look):
    """A story resident. `look` uses the appearance keys of resident.gd (Shirt, Outer, Leg, Cut, Hat, Skin ...)."""
    g = look.get
    coat, pants, trim = g("Coat", "447873"), g("Pants", "344662"), g("Trim", "f4c668")
    pal = {1: g("Skin", "edb18c"), 2: g("Hair", "462e27"), 3: coat, 4: pants, 5: trim, 6: g("Iris", "779997"), 7: g("Knit", "c35433"), 8: g("Whiskers", g("Hair", "462e27"))}
    dye = lambda c: {**pal, 7: c} if c else pal
    cast, n0 = w.cast, len(w.nodes)
    shirt, outer, leg = g("Shirt", 1), g("Outer", 0), g("Leg", 1)
    R = Matrix.Rotation

    def turned(*mats):
        for m in mats:
            w.nodes[-1]["mat"] = w.nodes[-1]["mat"] @ m
    root = Pen()
    if skirt:                                              # gowns and skirts hang from the hips, as in the 1928 cast
        length, flare, c = skirt
        root.lathe([(.07, .2, .152), (-.02, .212, .165), (-length * .5, .225 + flare * .4, .19 + flare * .4), (-length, .24 + flare, .205 + flare), (-length + .03, .2 + flare, .17 + flare)], c, 18)
        root.lathe([(-length, .245 + flare, .21 + flare), (-length + .035, .243 + flare, .208 + flare)], trim, 18)
        root.band(.05, .205, .157, .045, trim)
    lie = pose.get("lie", False)
    w.node(name, None, at, turn)
    w.node(name + "_Hips", root if root.faces else None, (0, 0, pose["hips"] * scale), parent=name)
    turned(R(radians(90 if lie else 0), 4, "X"), Matrix.Scale(scale, 4))
    b = Pen()
    cast.put(b, f"Shirt{shirt}", pal)
    if outer:
        cast.put(b, f"Outer{outer}", dye(g("OuterColor")))
    for key in ("Neck", "Bag", "Layer"):
        if g(key):
            cast.put(b, f"{key}{g(key)}", pal)
    if g("Cape"):
        cast.put(b, f"Cape{g('Cape')}", dye(g("CapeColor")))
    if apron:
        b.lathe([(-.3, .222, .172), (-.02, .212, .163), (.02, .21, .161)], apron, 18)
        b.box(0, .168, .2, .25, .022, .36, apron)
        for s in (-1, 1):
            b.strand([(s * .11, .165, .37, .012), (s * .11, .06, .497, .012), (0, -.1, .51, .012)], apron, 5)
    if g("sash"):
        b.strand([(-.17, .07, .47, .035), (0, .175, .28, .035), (.19, .1, .02, .035)], g("sash"), 5)
    if extra:
        extra(b)
    w.node(name + "_Chest", b, (0, 0, 0), parent=name + "_Hips")
    h = Pen()
    cast.put(h, f"Jaw{g('Jaw', 0)}", pal)
    for key in ("Gaze", "Brow", "Nose", "Mouth"):
        cast.put(h, f"{key}{g(key, 0)}", pal)
    for key in ("Mark", "Ear"):
        if g(key):
            cast.put(h, f"{key}{g(key)}", pal)
    hat, cut = g("Hat", 0), g("Cut", 3)
    if hat in (1, 2, 3, 6, 7, 8, 9, 10, 11) or g("chefhat") or g("crest"):
        cut = 10 if g("long") else 17
    cast.put(h, f"Cut{cut}", pal)
    if hat:
        cast.put(h, f"Hat{hat}", dye(g("HatColor")))
    if g("crest"):                                         # a custom hat: fn(pen), in head space
        g("crest")(h)
    if g("Specs"):
        cast.put(h, "Frames" if g("Specs") == 1 else f"Specs{g('Specs')}", pal)
    if g("beard"):
        cast.put(h, "Mariner" if g("beard") == 2 else "Scruff", pal)
    if g("chefhat"):
        h.lathe([(.3, .29, .25), (.43, .29, .25)], WHITE, 18)
        h.oval(0, 0, .5, .32, .29, .14, WHITE, n=14, m=6)
    w.node(name + "_Head", h, (0, 0, .542), parent=name + "_Chest")
    turned(Matrix.Scale(1.13, 4))
    short = shirt in SHORT and not outer
    sleeve = (g("OuterColor") or pal[7]) if outer else coat
    skin = pal[1]
    for i, s in enumerate((-1, 1)):                        # index 0 is the -X side, as in resident.gd
        tag = "LR"[i]
        a = Pen()
        a.lathe([(.038, .042, .046), (.022, .066, .072), (-.035, .086, .092), (-.185, .077, .083), (-.28, .072, .076)], sleeve, 14)
        if short:
            a.band(-.215, .084, .088, .035, trim, n=14)
            a.lathe([(-.215, .07, .074), (-.285, .066, .07)], skin, 12)
        w.node(f"{name}_Arm_{tag}", a, (s * .212, 0, .424), parent=name + "_Chest")
        turned(R(radians(pose["arm"][i]), 4, "X"), R(radians(-6.5 * s), 4, "Y"))
        a = Pen()
        a.lathe([(.015, .066, .07), (-.105, .066, .07), (-.205, .054, .058)], skin if short else sleeve, 12)
        if not short:
            a.band(-.228, .059, .063, .032, trim, n=12)
        glove = g("gloves") or skin
        a.oval(0, 0, -.272, .052, .06, .074, glove, n=9, m=6)
        a.oval(-s * .045, .035, -.25, .021, .026, .042, glove, n=7, m=4, tilt_y=.25 * s)
        if hold and i == 1:
            hold(a)
        w.node(f"{name}_Fore_{tag}", a, (0, 0, -.27), parent=f"{name}_Arm_{tag}")
        turned(R(radians(pose["fore"][i]), 4, "X"))
        a = Pen()
        cast.put(a, f"Leg{leg}", pal)
        w.node(f"{name}_Leg_{tag}", a, (s * .094, 0, 0), parent=name + "_Hips")
        turned(R(radians(pose["leg"][i]), 4, "X"))
        a = Pen()
        cast.put(a, f"Calf{leg}", pal)
        cast.put(a, f"Shoe{g('Shoe', 4)}", dye(g("ShoeColor")))
        w.node(f"{name}_Calf_{tag}", a, (0, 0, -.36), parent=f"{name}_Leg_{tag}")
        turned(R(radians(pose["calf"]), 4, "X"))
    for nd in w.nodes[n0:]:
        nd["cast"] = True
    seated = pose["hips"] == .58
    w.lay["people"].append(dict(node=name, at=list(at), act=act, pose="lie" if lie else "sit" if seated else "stand", arm=list(pose["arm"]), fore=list(pose["fore"])))
    if solid and not lie:
        w.hard(at[0], at[1], at[2], .5, .5, 1.75 * scale)
    if talk and lines:
        shown = title or name.replace("_", " ")
        w.thing("talk", (at[0], at[1], at[2] + 1.2), "Talk to " + shown, node=name, title=shown, lines=list(lines), reach=2.4, **({"star": star} if star else {}))


def guest(w, name, at, turn=0, pose=STAND, act="idle", formal=False, **over):
    """A background resident with a look seeded by the name."""
    r = random.Random(name)
    look = dict(Skin=r.choice(SKINS), Hair=r.choice(HAIRS[:7]), Cut=r.choice([0, 1, 2, 3, 4, 6, 7, 11, 13, 20, 23, 24]), Coat=r.choice(["1c7684", "c84936", "455da1", "df9030", "99547d", "369981", "953a42", "5e5093"]),
                Pants=r.choice(["24334c", "4c3d43", "354651", "345784", "594538"]), Shirt=r.choice([1, 2, 3, 4, 9, 14]), Leg=r.choice([1, 2, 3]), Gaze=r.randrange(6), Jaw=r.randrange(5), Mouth=r.choice([0, 2, 3, 4]),
                Brow=r.randrange(6), Nose=r.randrange(5), Shoe=r.choice([1, 2, 4, 5]), Knit=r.choice(["c35433", "ede3c8", "447873", "e3b665"]), Trim=r.choice(["f4c668", "f4eee1", "e7a95d"]), Ear=r.choice([0, 0, 1, 3]), Specs=r.choice([0, 0, 0, 1, 6]))
    if formal:
        if r.random() < .5:
            look.update(Shirt=6, Outer=6, OuterColor=r.choice(["221d28", "1a3958", "6d3558", "ede3c8"]), Coat="fff4da", Leg=3, Pants="221d28", Shoe=4)
        else:
            c = r.choice(["bd3f2d", "447873", "6d3558", "eba952", "1a3958"])
            look.update(Shirt=1, Coat=c, Cut=r.choice([2, 4, 6, 11, 19, 21]), Ear=4, Neck=3)
            over.setdefault("skirt", (.66, .1, c))
    look.update(over)
    person(w, name, at, turn, pose, act, talk=False, **look)


# ---------------------------------------------------------------- shells
def wall(w, zone, a, b, z=0.0, h=4.0, t=.3, out=BRICK, inn=CREAM, holes=(), dado=NAVY, trim=CREAM, mull=TEAK, both=False, rail=TEAK, crown=True, glass=GLASS, inzone=None, keys=True):
    """Wall from a to b. Its outside is on the right of travel, so walk a building anticlockwise.

    holes: dicts(at, w, z0, z1, kind) with `at` measured from a. kind: win, open, arch, door.
    both=True finishes the two faces as rooms, for partitions.
    """
    m, mi = w.pen(zone), w.pen(inzone or zone)
    out = inn if both and out == BRICK else out
    A, B = Vector((*a, 0)), Vector((*b, 0))
    L = (B - A).length
    u = (B - A) / L
    o = Vector((u.y, -u.x, 0))
    ang = atan2(u.y, u.x)

    def bx(pen, s0, s1, n0, n1, z0, z1, c):
        if s1 - s0 < .004 or z1 - z0 < .004:
            return
        p = A + u * (s0 + s1) / 2 + o * (n0 + n1) / 2
        pen.box(p.x, p.y, z + (z0 + z1) / 2, s1 - s0, n1 - n0, z1 - z0, c, tilt_z=ang)

    holes = [dict(dict(z0=0.0, z1=2.5, kind="open"), **q) for q in holes]
    cuts = sorted({0.0, L, *[v for q in holes for v in (q["at"] - q["w"] / 2, q["at"] + q["w"] / 2)]})
    solid = []
    for s0, s1 in zip(cuts, cuts[1:]):
        mid, lo, spans = (s0 + s1) / 2, 0.0, []
        for q in sorted((q for q in holes if abs(q["at"] - mid) < q["w"] / 2), key=lambda q: q["z0"]):
            if q["z0"] > lo + .004:
                spans.append((lo, q["z0"]))
            lo = q["z1"]
        if lo < h - .004:
            spans.append((lo, h))
        for z0, z1 in spans:
            bx(m, s0, s1, 0, t / 2, z0, z1, out)
            bx(mi, s0, s1, -t / 2, 0, z0, z1, inn)
            bx(w.col, s0, s1, -t / 2, t / 2, z0, z1, INK)
        if spans and spans[0][0] < .01 and spans[0][1] >= .6:
            solid.append((s0, s1, min(1.0, spans[0][1] - .02)))
    for sgn in ((-1, 1) if both else (-1,)):               # story room kit: boarded navy dado, teak rail, crown
        q = (lambda d: (-t / 2 - d, -t / 2)) if sgn < 0 else (lambda d: (t / 2, t / 2 + d))
        if dado:
            for s0, s1, top in solid:
                bx(mi, s0, s1, *q(.025), 0, top, dado)
                bx(mi, s0, s1, *q(.05), 0, .2, tint(dado, .9))
                if top == 1.0:
                    bx(mi, s0, s1, *q(.07), 1.0, 1.08, rail)
                n = max(1, int((s1 - s0) / .5))
                for k in range(n):
                    c = s0 + (k + .5) * (s1 - s0) / n
                    bx(mi, c - .03, c + .03, *q(.05), .2, top, dado)
        if crown:
            bx(mi, 0, L, *q(.07), h - .16, h, rail)
    for q in holes:
        s0, s1, z0, z1 = q["at"] - q["w"] / 2, q["at"] + q["w"] / 2, q["z0"], q["z1"]
        for side in (1, -1):
            pen = m if side > 0 else mi
            c = trim if side > 0 and not both else (rail if both else CREAM)
            for x0, x1, y0, y1, d in ((s0 - .14, s0, z0, z1, .07), (s1, s1 + .14, z0, z1, .07), (s0 - .2, s1 + .2, z1, z1 + .18, .11)):
                bx(pen, x0, x1, *((t / 2, t / 2 + d) if side > 0 else (-t / 2 - d, -t / 2)), y0, y1, c)
        for s in (s0, s1):
            bx(m, s - .012, s + .012, -t / 2, t / 2, z0, z1, trim)
        if keys and not both and q["w"] < 4:
            bx(m, q["at"] - .12, q["at"] + .12, t / 2, t / 2 + .17, z1 - .02, z1 + .3, trim)
        if q["kind"] == "arch":                            # spandrels turn the square head into an arch
            r = min(q["w"] / 2, 1.1)
            for sg in (-1, 1):
                e = q["at"] + sg * q["w"] / 2
                rows = [[A + u * (e - sg * r * (1 - cos(k / 6 * pi / 2))) + o * n + Vector((0, 0, z + z1 - r * (1 - sin(k / 6 * pi / 2)))) for n in (-t / 2, t / 2)] for k in range(7)]
                c = A + u * e + Vector((0, 0, z + z1))
                for p, r2 in zip(rows, rows[1:]):
                    m.surface([[c + o * n, p[j], r2[j]] for j, n in ((0, -t / 2), (1, t / 2))], trim)
        if q["kind"] == "win":
            bx(m, s0 - .2, s1 + .2, t / 2, t / 2 + .2, z0 - .13, z0, trim)
            bx(mi, s0 - .15, s1 + .15, -t / 2 - .16, -t / 2, z0 - .07, z0, CREAM)
            bx(m, s0, s1, -.02, .02, z0, z1, glass)
            n = q.get("bars") or max(2, round(q["w"] / .9))
            for k in range(1, n):
                c = s0 + (s1 - s0) * k / n
                bx(m, c - .035, c + .035, -.05, .05, z0, z1, mull)
            c = z0 + (z1 - z0) * .58
            bx(m, s0, s1, -.05, .05, c - .035, c + .035, mull)
            for c in ((s0, s0 + .06), (s1 - .06, s1)):
                bx(m, *c, -.05, .05, z0, z1, mull)
            bx(w.col, s0, s1, -t / 2, t / 2, z0, z1, INK)
        if q["kind"] == "door":
            p = A + u * q["at"]
            door(w, q.get("name") or f"Door_{len(w.names)}", p.x, p.y, z, q["w"], z1, ang, q.get("col", CLAY), q.get("glass", True), q["w"] > 1.5, q.get("label", "door"), q.get("flip", False))


def door(w, name, x, y, z, wd, h, ang, col=CLAY, glass=True, double=False, label="door", flip=False):
    """Hinged panelled leaves, as on Bell Street. E swings them."""
    u = Vector((cos(ang), sin(ang), 0))
    lw = wd / 2 - .02 if double else wd - .03
    nodes = []
    for i, s in enumerate((1, -1) if double else (1,)):
        m = Pen()
        m.box(s * lw / 2, 0, h / 2, lw, .07, h - .03, col)
        for f in (-1, 1):
            m.box(s * lw / 2, f * .036, h * .24, lw * .66, .02, h * .26, TEAK)
            m.rod((s * (lw - .1), f * .04, h * .42), (s * (lw - .1), f * .1, h * .42), .018, GOLD, 6)
            m.rod((s * (lw - .1), f * .1, h * .37), (s * (lw - .1), f * .1, h * .52), .022, GOLD, 7)
        if glass:
            m.box(s * lw / 2, 0, h * .68, lw * .68, .085, h * .42, "s:3d6f86")
            m.box(s * lw / 2, 0, h * .68, .05, .1, h * .42, TEAK)
        c = Vector((x, y, z)) - u * s * wd / 2
        nm = f"{name}_{i}"
        w.node(nm, m, c, ang * 180 / pi)
        nodes.append(nm)
    sg = -1 if flip else 1
    w.thing("door", (x, y, z + 1.1), label, nodes=nodes, swing=[95 * sg, -95 * sg][:len(nodes)], reach=2.0)


def planks(w, zone, x0, x1, y0, y1, z=0.0, c=TEAK, across=False, width=.5, base=True):
    m = w.pen(zone)
    n = max(1, round(((y1 - y0) if across else (x1 - x0)) / width))
    r = random.Random(int(x0 * 7 + y0 * 13))
    for k in range(n):
        q, g = tint(c, r.choice((.97, 1.0, 1.03, .94))), .012
        if across:
            m.slabs(x0, x1, y0 + (y1 - y0) * k / n + g, y0 + (y1 - y0) * (k + 1) / n - g, z - .05, z, q)
        else:
            m.slabs(x0 + (x1 - x0) * k / n + g, x0 + (x1 - x0) * (k + 1) / n - g, y0, y1, z - .05, z, q)
    if base:
        m.slabs(x0, x1, y0, y1, z - .2, z - .045, CLAY)
        w.hard((x0 + x1) / 2, (y0 + y1) / 2, z - .25, x1 - x0, y1 - y0, .25)


def tiles(w, zone, x0, x1, y0, y1, z=0.0, c=CREAM, c2=SLATE, size=1.0, base=True, border=None):
    m = w.pen(zone)
    nx, ny = max(1, round((x1 - x0) / size)), max(1, round((y1 - y0) / size))
    for i in range(nx):
        for j in range(ny):
            q = border if border and (i in (0, nx - 1) or j in (0, ny - 1)) else (c if (i + j) % 2 else c2)
            m.slabs(x0 + (x1 - x0) * i / nx, x0 + (x1 - x0) * (i + 1) / nx, y0 + (y1 - y0) * j / ny, y0 + (y1 - y0) * (j + 1) / ny, z - .05, z, q)
    if base:
        m.slabs(x0, x1, y0, y1, z - .2, z - .05, STONE)
        w.hard((x0 + x1) / 2, (y0 + y1) / 2, z - .25, x1 - x0, y1 - y0, .25)


def ceiling(w, zone, x0, x1, y0, y1, z, beams=1.6, c=CREAM, beam=TEAK, along="y"):
    """Plaster with teak joists, like the story dining rooms."""
    m = w.pen(zone)
    m.slabs(x0, x1, y0, y1, z, z + .12, c)
    w.hard((x0 + x1) / 2, (y0 + y1) / 2, z, x1 - x0, y1 - y0, .12)
    if beams:
        span = (x1 - x0) if along == "y" else (y1 - y0)
        n = max(1, round(span / beams))
        for k in range(n):
            q = (k + .5) * span / n
            if along == "y":
                m.box(x0 + q, (y0 + y1) / 2, z - .09, .15, y1 - y0, .18, beam)
            else:
                m.box((x0 + x1) / 2, y0 + q, z - .09, x1 - x0, .15, .18, beam)


def hip(w, zone, x, y, z, wd, d, h, c=ROOFGREEN, over=.7, ridge=.35):
    """Slate hip roof over a cream cornice on dentils, as on Union Station."""
    m = w.pen(zone)
    a, b = wd / 2 + over, d / 2 + over
    m.box(x, y, z + .06, wd + .5, d + .5, .3, CREAM)
    for s in (-1, 1):
        n = int(wd / .6)
        for k in range(n):
            m.box(x - wd / 2 + (k + .5) * wd / n, y + s * (d / 2 + .3), z - .14, .2, .2, .18, CREAM)
        n = int(d / .6)
        for k in range(n):
            m.box(x + s * (wd / 2 + .3), y - d / 2 + (k + .5) * d / n, z - .14, .2, .2, .18, CREAM)
    m.box(x, y, z + .28, 2 * a, 2 * b, .16, INK)
    r, q, lo = max(0.0, a - b), max(0.0, b - a), None
    for k in range(6):
        t = k / 5
        aa, bb = a + (r + ridge - a) * t, b + (q + ridge - b) * t
        row = [(x + i * aa, y + j * bb, z + .36 + h * t) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        if lo:
            m.surface([lo, row], tint(c, (.95, 1.0, 1.04, .98, 1.02)[k - 1]), caps=(k == 5))
        lo = row
    m.box(x, y, z + .38 + h, 2 * (r + ridge) + .2, 2 * (q + ridge) + .2, .12, CREAM)


def parapet(w, zone, x0, x1, y0, y1, z, c=CREAM, cap=INK, h=.7, roof=COAL, t=.3):
    """Flat Bell Street roof: cornice, dentils and a parapet."""
    m = w.pen(zone)
    m.slabs(x0, x1, y0, y1, z, z + .19, roof)
    w.hard((x0 + x1) / 2, (y0 + y1) / 2, z, x1 - x0, y1 - y0, .19)
    for a, b, p, q in ((x0 - .12, x1 + .12, y0 - .12, y0 + t), (x0 - .12, x1 + .12, y1 - t, y1 + .12), (x0 - .12, x0 + t, y0, y1), (x1 - t, x1 + .12, y0, y1)):
        m.slabs(a, b, p, q, z, z + h, c)
        m.slabs(a - .1, b + .1, p - .1, q + .1, z + h, z + h + .12, cap)
    m.slabs(x0 - .3, x1 + .3, y0 - .3, y1 + .3, z - .02, z + .16, c)
    n = int((x1 - x0) / .55)
    for k in range(n):
        for y in (y0 - .22, y1 + .22):
            m.box(x0 + (k + .5) * (x1 - x0) / n, y, z - .12, .18, .16, .18, c)
    n = int((y1 - y0) / .55)
    for k in range(n):
        for x in (x0 - .22, x1 + .22):
            m.box(x, y0 + (k + .5) * (y1 - y0) / n, z - .12, .16, .18, .18, c)


def quoins(w, zone, pts, z0, z1, a=CREAM, b=TEAK):
    m = w.pen(zone)
    n = int((z1 - z0) / .5)
    cx, cy = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
    for x, y in pts:                                       # nudged out so they never show indoors
        x, y = x + (.12 if x > cx else -.12), y + (.12 if y > cy else -.12)
        for k in range(n):
            s = .52 if k % 2 else .42
            m.box(x, y, z0 + (k + .5) * (z1 - z0) / n, s, s, (z1 - z0) / n - .03, a if k % 2 else b)


def column(m, x, y, z0, z1, r=.3, c=CREAM, n=12):
    k = min(.28, (z1 - z0) * .15)
    m.lathe([(z0, r * 1.35, r * 1.35, y, x), (z0 + k * .7, r * 1.35, r * 1.35, y, x), (z0 + k, r, r, y, x), (z1 - k * 1.2, r * .84, r * .84, y, x), (z1 - k, r * 1.3, r * 1.3, y, x), (z1, r * 1.3, r * 1.3, y, x)], c, n)


def awning(m, x0, x1, y, z, a=RED, b=CREAM, out=1.15):
    """Striped canvas on a south front."""
    n = max(4, round((x1 - x0) / .5))
    st = (x1 - x0) / n
    for k in range(n):
        x, c = x0 + (k + .5) * st, a if k % 2 == 0 else b
        m.surface([[(x - st / 2, y, z + d), (x + st / 2, y, z + d), (x + st / 2, y - out, z - .42 + d), (x - st / 2, y - out, z - .42 + d)] for d in (0, .07)], c)
        m.box(x, y - out, z - .48, st, .04, .24, c)


FACES = {"-y": (0, -1), "+y": (0, 1), "+x": (1, 0), "-x": (-1, 0)}


def board(m, words, x, y, z, wd, h=.9, c=NAVY, ink=GOLD, face="-y", size=None, frame=AMBER):
    """Navy fascia with amber rails and raised gilt letters."""
    s = FACES[face]
    dims = lambda a, d: (a, d) if s[0] == 0 else (d, a)
    m.box(x, y, z, *dims(wd, .16), h, c)
    for k in (-1, 1):
        m.box(x + s[0] * .05, y + s[1] * .05, z + k * (h / 2 - .035), *dims(wd + .06, .16), .07, frame)
    m.text(words, x + s[0] * .1, y + s[1] * .1, z, size or h * .58, ink, face, fit=wd * .9)


def label(m, words, x, y, z, face="-y", wd=1.1, sub=""):
    """Exhibit plate on a navy post."""
    s = FACES[face]
    dims = lambda a, d: (a, d) if s[0] == 0 else (d, a)
    m.cyl(x, y, z, z + .95, .035, NAVY, 8)
    m.cyl(x, y, z, z + .04, .16, NAVY, 12)
    m.box(x, y, z + 1.12, *dims(wd, .06), .42, NAVY)
    m.box(x + s[0] * .012, y + s[1] * .012, z + 1.12, *dims(wd - .06, .06), .36, CREAM)
    m.text(words, x + s[0] * .046, y + s[1] * .046, z + (1.19 if sub else 1.12), .13, NAVY, face, fit=wd - .16, depth=.012)
    if sub:
        m.text(sub, x + s[0] * .046, y + s[1] * .046, z + 1.03, .075, CLAY, face, fit=wd - .16, depth=.01)


def stairs(w, zone, x, y, z, rise, run, wd, turn=0.0, c=TEAK, side=CREAM, rail=GOLD, rails=(1, 1), carpet=None):
    """Flight climbing along local +Y from (x, y). Collision is a smooth ramp."""
    with w.place(x, y, z, turn):
        m = w.pen(zone)
        n = max(2, round(rise / .175))
        for k in range(n):
            y0, zt = run * k / n, rise * (k + 1) / n
            m.slabs(-wd / 2, wd / 2, y0, run * (k + 1) / n + .02, max(0, zt - .34), zt - .045, side)
            m.slabs(-wd / 2 - .02, wd / 2 + .02, y0 - .03, run * (k + 1) / n, zt - .045, zt, c)
            if carpet:
                m.slabs(-wd * .32, wd * .32, y0 - .035, run * (k + 1) / n, zt, zt + .015, carpet)
                m.slabs(-wd * .32, wd * .32, y0 - .045, y0 - .03, zt - .17, zt + .015, carpet)
        w.col.surface([[(s * wd / 2, -.3, -.02), (s * wd / 2, run, rise), (s * wd / 2, run, rise - .25), (s * wd / 2, -.3, -.3)] for s in (-1, 1)], INK)
        for s, on in zip((-1, 1), rails):
            if not on:
                continue
            sx = s * (wd / 2 - .05)
            m.rod((sx, 0, .95), (sx, run, rise + .95), .04, rail, 7)
            for k in range(n // 2 + 1):
                t = min(1, k * 2 / n)
                m.rod((sx, run * t, rise * t), (sx, run * t, rise * t + .95), .02, INK, 5)
            w.col.surface([[(sx + d, 0, 0), (sx + d, run, rise), (sx + d, run, rise + 1.0), (sx + d, 0, 1.0)] for d in (-.04, .04)], INK)


def railing(w, zone, a, b, z=0.0, c=GOLD, post=INK, glass=False, h=1.0):
    m = w.pen(zone)
    A, B, U = Vector((*a, z)), Vector((*b, z)), Vector((0, 0, 1))
    L = (B - A).length
    n = max(1, round(L / (1.5 if glass else .3)))
    m.rod(A + U * h, B + U * h, .04, c, 7)
    if not glass:
        m.rod(A + U * .12, B + U * .12, .022, post, 5)
    for k in range(n + 1):
        p = A.lerp(B, k / n)
        m.rod(p, p + U * h, .03 if glass or k % 5 == 0 else .014, post, 5)
    ang, c2 = atan2(B.y - A.y, B.x - A.x), (A + B) / 2
    if glass:
        m.box(c2.x, c2.y, z + h * .5, L, .025, h * .8, CLEAR, tilt_z=ang)
    w.col.box(c2.x, c2.y, z + h / 2, L, .08, h, INK, tilt_z=ang)


# ---------------------------------------------------------------- ground and curves
def flat(m, outer, regions, base, z=0.0):
    """Level ground cut into coloured regions. A region colour of None is a hole. First match wins."""
    vs, es = [], []
    for poly in [outer] + [r[0] for r in regions]:
        o = len(vs)
        vs += [Vector(p[:2]) for p in poly]
        es += [(o + i, o + (i + 1) % len(poly)) for i in range(len(poly))]
    v, _, f, *_ = delaunay_2d_cdt(vs, es, [], 1, 1e-4)
    for t in f:
        c = sum((v[i] for i in t), Vector((0, 0))) / len(t)
        col = next((q for poly, q in regions if inside(c, poly)), base)
        if col:
            m.quad([(v[i].x, v[i].y, z) for i in t], col)


def inside(p, poly):
    hit, j = False, len(poly) - 1
    for i in range(len(poly)):
        (xi, yi), (xj, yj) = poly[i][:2], poly[j][:2]
        if (yi > p[1]) != (yj > p[1]) and p[0] < (xj - xi) * (p[1] - yi) / (yj - yi) + xi:
            hit = not hit
        j = i
    return hit


def rect(x0, x1, y0, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def ngon(x, y, r, n=32, r2=None, a0=0.0):
    return [(x + r * cos(a0 + k * tau / n), y + (r2 or r) * sin(a0 + k * tau / n)) for k in range(n)]


def spline(points, step=.4, closed=False):
    p = [Vector(q) for q in points]
    n, raw = len(p), []
    for i in range(n if closed else n - 1):
        g = lambda k: p[k % n] if closed else p[max(0, min(n - 1, k))]
        a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2)
        k = max(2, round((c - b).length / step))
        for j in range(k):
            t = j / k
            raw.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return raw if closed else raw + [p[-1]]
