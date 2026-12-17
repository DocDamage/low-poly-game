"""Shared detail kit for the walkable New Avalon venues (Little Elsewhere, Channel 3½).

Builds on the Avalon 1928 / CityLife MeshBuilder (per-face colours turned into materials, glowing hexes,
3D lettering) and adds pieces oriented by yaw: framed windows, lit doors, signs, eyes and faces.
Blender frame: X right, Y north (game −Z), Z up. Yaw 0 faces +Y; a piece's local +y is its front."""
from pathlib import Path
from math import sin, cos, pi, tau, atan2, hypot, radians
import sys
import bpy
from mathutils import Vector

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "Avalon1928"))
import avalon1928_kit as kit                     # noqa: E402
from avalon1928_kit import Builder, npcs, family  # noqa: E402

GLASS_HEXES = {"9fd8ff", "bfe9ff", "cfeeff"}
SEE_THROUGH = .32


def turn(yaw, lx, ly):
    return lx * cos(yaw) - ly * sin(yaw), lx * sin(yaw) + ly * cos(yaw)


def facing_yaw(dx, dy):
    """Yaw that points a piece's front (+y) along Blender direction (dx, dy)."""
    return atan2(-dx, dy)


def obox(m, cx, cy, z, yaw, lx, ly, w, d, h, col):
    """Box centred at local (lx, ly) of a frame at (cx, cy) turned by yaw; z is the bottom."""
    x, y = turn(yaw, lx, ly)
    m.box(cx + x, cy + y, z + h / 2, w, d, h, col, tilt_z=yaw)


def window(m, cx, cy, z, yaw, w, h, frame="2b2440", pane="2f4f7a", lit=None, sill=None, bars=1, out=0.):
    """Framed window on a wall facing yaw; (cx, cy) is the wall surface point, z the sill height."""
    t, k = .09, .06
    obox(m, cx, cy, z, yaw, 0, out + .01, w, .04, h, lit or pane)
    for lx, ww, hh, zz in [(-w / 2, t, h + t, z - t / 2), (w / 2, t, h + t, z - t / 2)]:
        obox(m, cx, cy, zz, yaw, lx, out + k, ww, .12, hh, frame)
    obox(m, cx, cy, z + h, yaw, 0, out + k, w + t, .12, t, frame)
    obox(m, cx, cy, z - t, yaw, 0, out + k + .04, w + .25, .2, t, sill or frame)
    for i in range(1, bars + 1):
        obox(m, cx, cy, z, yaw, -w / 2 + w * i / (bars + 1), out + k, .04, .08, h, frame)
    obox(m, cx, cy, z + h * .55, yaw, 0, out + k, w, .08, .04, frame)


def porthole(m, cx, cy, z, yaw, r, rim="c9b37a", pane="2f4f7a", lit=None):
    x, y = turn(yaw, 0, .02)
    path = [(cx + x + turn(yaw, r * cos(a * tau / 14), 0)[0], cy + y + turn(yaw, r * cos(a * tau / 14), 0)[1], z + r * sin(a * tau / 14), r * .16)
            for a in range(15)]
    m.strand(path, rim, 5)
    fx, fy = turn(yaw, 0, .01)
    m.oval(cx + fx, cy + fy, z, r * .9, r * .9, .02, lit or pane, tilt_x=pi / 2, tilt_z=yaw, n=12, m=3)


def door(m, cx, cy, z, yaw, w=1.4, h=2.4, col="6b3f8f", frame="2b2440", lamp="ffd27a", round_top=True, step="b5aec4"):
    """Door with frame, handle, step and a lamp over it, on a wall facing yaw."""
    obox(m, cx, cy, z, yaw, 0, .05, w, .1, h, col)
    for s in (-1, 1):
        obox(m, cx, cy, z, yaw, s * (w / 2 + .07), .1, .16, .2, h + .1, frame)
        obox(m, cx, cy, z + h * .45, yaw, s * w * .3, .14, .06, .08, .14, "e8c25a")
    obox(m, cx, cy, z + h, yaw, 0, .1, w + .3, .2, .16, frame)
    if round_top:
        x, y = turn(yaw, 0, .08)
        m.oval(cx + x, cy + y, z + h + .08, w * .5, .06, w * .32, frame, tilt_z=yaw, n=12, m=4)
    obox(m, cx, cy, z - .02, yaw, 0, .55, w + .8, 1.0, .14, step)
    x, y = turn(yaw, 0, .35)
    m.ball(cx + x, cy + y, z + h + .55, .16, lamp, 8, 5)
    obox(m, cx, cy, z + h + .3, yaw, 0, .22, .1, .3, .1, frame)


def lettering(m, words, cx, cy, z, yaw, size, col, fit=None, depth=.06, out=0.):
    """3D text standing on a wall facing yaw (readable from the front), centred at (cx, cy, z)."""
    cu = bpy.data.curves.new("txt", "FONT")
    cu.body, cu.size, cu.extrude = words, size, depth / 2
    cu.align_x = cu.align_y = "CENTER"
    cu.resolution_u = 3
    ob = bpy.data.objects.new("txt", cu)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    xs, ys = [v.co.x for v in me.vertices], [v.co.y for v in me.vertices]
    mx, my = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    k = min(1.0, fit / (max(xs) - min(xs))) if fit else 1.0
    o = len(m.verts)
    for v in me.vertices:
        # Seen from the front (+y), reading runs toward the viewer's right, which is local −x.
        lx, ly, lz = -(v.co.x - mx) * k, v.co.z + out + depth / 2, (v.co.y - my) * k
        x, y = turn(yaw, lx, ly)
        m.verts.append((cx + x, cy + y, z + lz))
    for f in me.polygons:
        m.faces.append(tuple(o + i for i in f.vertices))
        m.colors.append(col)
    bpy.data.objects.remove(ob)
    bpy.data.curves.remove(cu)
    bpy.data.meshes.remove(me)


def signboard(m, words, cx, cy, z, yaw, w, h, board="2b2440", ink="fff2c4", rim="e8c25a", size=None, out=.0):
    """Board with a rim and raised lettering, mounted on a wall facing yaw."""
    obox(m, cx, cy, z - h / 2, yaw, 0, out + .08, w, .16, h, board)
    for lz, hh in [(z - h / 2 - .05, .08), (z + h / 2 - .03, .08)]:
        obox(m, cx, cy, lz, yaw, 0, out + .1, w + .1, .2, hh, rim)
    lines = words.split("\n")
    size = size or h * .55 / len(lines)
    for i, line in enumerate(lines):
        lz = z + (len(lines) - 1) * size * .62 - i * size * 1.24
        lettering(m, line, cx, cy, lz, yaw, size, ink, fit=w * .9, out=out + .17)


def eye(m, x, y, z, r, iris="7af7ff", aim=(0, 1, 0), lid=None, sleepy=0.):
    """Glossy eye: dark ball, iris, pupil and a white glint; optional lid colour drawn half closed."""
    d = Vector(aim).normalized()
    c = Vector((x, y, z))
    m.ball(x, y, z, r, "141a22", 10, 7)
    m.ball(*(c + d * r * .55), r * .62, iris, 9, 6)
    m.oval(*(c + d * r * .98), r * .26, r * .2, r * .3, "141a22", n=8)
    g = c + (d + Vector((-.3, 0, .38))).normalized() * r * .98
    m.ball(*g, r * .17, "ffffff", 6, 4)
    if lid:
        m.oval(x, y + r * .05, z + r * (.55 - sleepy), r * 1.08, r * 1.08, r * (.55 + sleepy), lid, n=10, m=4)


def smile(m, x, y, z, w, col="3a1a2a", depth=.4):
    m.strand([(x - w, y, z + w * .25, w * .09), (x - w * .45, y + w * .08, z - w * depth * .5, w * .11),
              (x + w * .45, y + w * .08, z - w * depth * .5, w * .11), (x + w, y, z + w * .25, w * .09)], col, 5)


def cheeks(m, x, y, z, gap, r, col="ff9fb0"):
    for s in (-1, 1):
        m.oval(x + s * gap, y, z, r, r * .25, r * .6, col, n=8, m=3)


def glass_materials():
    """Make the window-glass colours see-through after painting."""
    want = [tuple(round(c, 3) for c in npcs.hex_to_linear(h)) for h in GLASS_HEXES]
    for mat in bpy.data.materials:
        if tuple(round(c, 3) for c in mat.diffuse_color[:3]) in want:
            mat.diffuse_color[3] = SEE_THROUGH
            bsdf = mat.node_tree.nodes["Principled BSDF"]
            bsdf.inputs["Alpha"].default_value = SEE_THROUGH
            bsdf.inputs["Roughness"].default_value = .05
            try:
                mat.surface_render_method = "BLENDED"
            except Exception:
                mat.blend_method = "BLEND"


def soften_glow(limit=1.4):
    for mat in bpy.data.materials:
        e = mat.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
        if e.default_value > limit:
            e.default_value = limit


def strip_colors(objs):
    for o in objs:
        for k in family(o):
            if k.type == "MESH":
                while k.data.color_attributes:
                    k.data.color_attributes.remove(k.data.color_attributes[0])


def export(path, objs):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        for k in family(o):
            k.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(path), export_format="GLB", export_yup=True, use_selection=True,
                              export_vertex_color="NONE", export_animations=False, export_apply=False)


def lamp(at, power, col="ffe2b0", size=.6, kind="POINT"):
    light = bpy.data.lights.new("Lamp", kind)
    light.energy, light.color, light.shadow_soft_size = power, npcs.hex_to_linear(col), size
    o = bpy.data.objects.new("Lamp", light)
    o.location = at
    bpy.context.scene.collection.objects.link(o)
    return o
