"""Turns drawn parts into Blender meshes with materials, box UVs and face colours."""
from pathlib import Path
import bpy
import numpy as np
from .textures import SETS

TEX = Path(__file__).resolve().parent.parent / "out" / "textures"


def lin(c):
    q = np.array([int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)])
    return np.where(q <= .04045, q / 12.92, ((q + .055) / 1.055) ** 2.4)


_lin, _mats = {}, {}


def material(name):
    """Textured in the .blend; the .glb carries the name only and Godot binds the shared maps."""
    if name in _mats:
        return _mats[name]
    ma = _mats[name] = bpy.data.materials.new(name)
    ma.use_nodes = True
    nt = ma.node_tree
    p = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    p.inputs["Roughness"].default_value, p.inputs["Metallic"].default_value = SETS[name][2], SETS[name][3]
    col = nt.nodes.new("ShaderNodeVertexColor")
    col.layer_name = "Col"
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type, mix.blend_type = "RGBA", "MULTIPLY"
    mix.inputs[0].default_value = 1
    for key, link in (("albedo", None), ("normal", "Normal")):
        f = TEX / f"{name}_{key}.jpg"
        if f.exists():
            t = nt.nodes.new("ShaderNodeTexImage")
            t.image = bpy.data.images.load(str(f), check_existing=True)
            if link:
                t.image.colorspace_settings.name = "Non-Color"
                nm = nt.nodes.new("ShaderNodeNormalMap")
                nt.links.new(t.outputs[0], nm.inputs["Color"])
                nt.links.new(nm.outputs[0], p.inputs[link])
            else:
                nt.links.new(t.outputs[0], mix.inputs[6])
    nt.links.new(col.outputs[0], mix.inputs[7])
    nt.links.new(mix.outputs[2], p.inputs["Base Color"])
    if name == "glass":
        p.inputs["Alpha"].default_value = .35
    if name == "glow":
        nt.links.new(col.outputs[0], p.inputs["Emission Color"])
        p.inputs["Emission Strength"].default_value = 3
    return ma


def cook(name, part, seed=0):
    """Part -> Blender mesh with box-mapped UVs in metres and per-face colour."""
    v = np.concatenate(part.v) - np.array(part.pivot)
    me = bpy.data.meshes.new(name)
    me.from_pydata(v.tolist(), [], [f[0] for f in part.f])
    mats = sorted({f[1] for f in part.f})
    for m in mats:
        me.materials.append(material(m))
    r = np.random.default_rng(seed)
    n = np.zeros(len(me.polygons) * 3)
    me.polygons.foreach_get("normal", n)
    ax = np.abs(n.reshape(-1, 3)).argmax(1)
    tot = np.array([len(f[0]) for f in part.f])
    scale = np.array([SETS[f[1]][1] for f in part.f])
    jit = np.array([f[3] for f in part.f]) * r.uniform(-1, 1, len(part.f)) + 1
    for f in part.f:
        if f[2] not in _lin:
            _lin[f[2]] = lin(f[2])
    rgb = np.clip(np.array([_lin[f[2]] for f in part.f]) * jit[:, None], 0, 1)
    me.polygons.foreach_set("material_index", [mats.index(f[1]) for f in part.f])
    idx = np.zeros(len(me.loops), int)
    me.loops.foreach_get("vertex_index", idx)
    p, a, s = v[idx], np.repeat(ax, tot), np.repeat(scale, tot)
    uv = np.where((a == 0)[:, None], p[:, (1, 2)], np.where((a == 1)[:, None], p[:, (0, 2)], p[:, (0, 1)])) / s[:, None]
    scr = np.repeat([f[1] == "screen" for f in part.f], tot)
    me.uv_layers.new(name="UV").data.foreach_set("uv", uv.ravel())
    if scr.any():
        fit_screens(me, part, v)
    ca = me.color_attributes.new("Col", "BYTE_COLOR", "CORNER")
    ca.data.foreach_set("color", np.repeat(np.column_stack([rgb, np.ones(len(rgb))]), tot, 0).ravel())
    return me


def fit_screens(me, part, v):
    """Stretch the display picture over each screen face."""
    uv = me.uv_layers[0].data
    for poly, f in zip(me.polygons, part.f):
        if f[1] == "screen" and len(f[0]) == 4:
            p = v[list(f[0])]
            side = np.cross(poly.normal, (0, 0, 1)) if abs(poly.normal.z) < .95 else np.array((-1.0, 0, 0))
            side = -side / np.linalg.norm(side)
            up = np.cross(poly.normal, side)
            q = np.column_stack([p @ side, p @ up])
            q = (q - q.min(0)) / np.maximum(np.ptp(q, 0), 1e-4)
            for i, li in enumerate(poly.loop_indices):
                uv[li].uv = q[i]
