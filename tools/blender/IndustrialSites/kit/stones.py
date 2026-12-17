"""Faceted stones."""
import random
import bpy
from mathutils import Vector, noise
from .shapes import GRY


def rock(b, x, y, z, sx, sy, sz, seed=0, c=GRY, rough=.35, sub=2, m="rock", sink=.15, flat=0.0):
    """A faceted stone; every LOD keeps the same silhouette noise."""
    sub = {0: sub, 1: max(1, sub - 1), 2: 1, 3: 1, "C": 1}[b.lod]
    v, f = ico(sub)
    r, out = random.Random(seed), []
    o = Vector((r.random() * 50, r.random() * 50, r.random() * 50))
    cuts = [(Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, .7))).normalized(), r.uniform(.62, .9)) for _ in range(5)]
    for p in v:
        q = Vector(p) * (1 + rough * noise.noise(Vector(p) * 1.4 + o))
        for nrm, d in cuts:
            e = q.dot(nrm) - d
            if e > 0:
                q -= nrm * e
        if flat and q.z > flat:
            q.z = flat
        out.append((x + q.x * sx, y + q.y * sy, z + max(-.6, q.z) * sz + sz * (.6 - sink)))
    b.add(out, f, m, c, .07)


_ico = {}


def ico(sub):
    if sub not in _ico:
        me = bpy.data.meshes.new("i")
        import bmesh
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1)
        bm.to_mesh(me)
        _ico[sub] = ([tuple(p.co) for p in me.vertices], [tuple(p.vertices) for p in me.polygons])
        bm.free()
    return _ico[sub]
