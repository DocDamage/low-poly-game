"""Noise, colour ramps and mesh writing for the terrain."""
import time
import bpy
import numpy as np
from .assets import OUT
from .cook import lin, material
from .textures import SETS

MATS = ["rock", "dirt", "gravel", "grass", "asphalt"]


def fbm(x, y, scale, seed, octaves=5, gain=.5):
    """Value noise in metres; works on arrays of any shape."""
    r = np.random.default_rng(seed)
    out, amp, tot = np.zeros(np.shape(x)), 1.0, 0.0
    for o in range(octaves):
        g = r.random((256, 256))
        u, v = np.asarray(x) / scale * 2 ** o + 77.3 * o, np.asarray(y) / scale * 2 ** o + 31.7 * o
        i, j = np.floor(u).astype(int), np.floor(v).astype(int)
        a, b = u - i, v - j
        a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b)
        c = lambda di, dj: g[(i + di) % 256, (j + dj) % 256]
        out += amp * ((c(0, 0) * (1 - a) + c(1, 0) * a) * (1 - b) + (c(0, 1) * (1 - a) + c(1, 1) * a) * b)
        tot += amp
        amp *= gain
    return out / tot * 2 - 1


def smooth(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def tri_mesh(name, P, mat, rgb, org=(0, 0, 0), scale=None):
    """Triangle soup (n, 3, 3) to a flat-shaded Blender mesh."""
    n = len(P)
    me = bpy.data.meshes.new(name)
    me.from_pydata(P.reshape(-1, 3).tolist(), [], np.arange(n * 3).reshape(-1, 3).tolist())
    for m in MATS:
        me.materials.append(material(m))
    me.polygons.foreach_set("material_index", mat.astype(int))
    nm = np.abs(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]))
    ax = np.where(nm[:, 2] > .55 * np.linalg.norm(nm, axis=1), 2, nm.argmax(1))
    W = P + np.asarray(org)
    sc = np.array([SETS[m][1] for m in MATS])[mat.astype(int)][:, None, None]
    uv = np.where((ax == 0)[:, None, None], W[:, :, (1, 2)], np.where((ax == 1)[:, None, None], W[:, :, (0, 2)], W[:, :, (0, 1)])) / sc
    me.uv_layers.new(name="UV").data.foreach_set("uv", uv.ravel())
    ca = me.color_attributes.new("Col", "BYTE_COLOR", "CORNER")
    ca.data.foreach_set("color", np.repeat(np.column_stack([np.clip(rgb, 0, 1), np.ones(n)]), 3, 0).ravel())
    return me


def clear():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    for m in list(bpy.data.meshes):
        bpy.data.meshes.remove(m)


def write(path):
    bpy.ops.export_scene.gltf(filepath=str(path), export_format="GLB", export_yup=True, export_image_format="NONE", export_animations=False, export_vertex_color="ACTIVE", export_all_vertex_colors=False)


def mix(table, t):
    """Blend between hex colours by index t."""
    c = np.array([lin(h) for h in table])
    i = np.clip(np.asarray(t), 0, len(table) - 1.001)
    k = i.astype(int)
    return c[k] + (c[k + 1] - c[k]) * (i - k)[:, None]


__all__ = ["fbm", "smooth", "mix", "MATS", "tri_mesh", "clear", "write"]
