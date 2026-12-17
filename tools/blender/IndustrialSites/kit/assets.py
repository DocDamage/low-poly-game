"""Asset registry and export: every asset gets LOD0-3 and a collision mesh, one .blend and one .glb per category."""
import importlib
import json
import time
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector
from .build import B
from .cook import cook

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
REG, LODS = {}, (0, 1, 2, 3, "C")


def asset(cat, name, fn, *a, col=True, **k):
    """Register one asset. fn(b, *a, **k) draws it; col=False leaves it without collision."""
    assert name not in REG, f"asset {name} declared twice"
    REG[name] = (cat, fn, a, k, col)


def draw(name, lod, rad):
    for keep in (1, .5, .2, .05):                          # an asset made only of small pieces keeps some of them
        b = B(lod, rad * keep)
        b.hooks = []
        REG[name][1](b, *REG[name][2], **REG[name][3])
        if lod == "C" or any(p.f for p in b.parts.values()):
            break
    return b


def bake(name, coll, at):
    cat, *_, col = REG[name]
    b0 = draw(name, 0, 1)
    pts = np.concatenate([q for p in b0.parts.values() for q in p.v])
    lo, hi = pts.min(0), pts.max(0)
    rad = float(np.linalg.norm(hi - lo)) / 2
    info = dict(cat=cat, rad=round(rad, 3), lo=lo.round(3).tolist(), hi=hi.round(3).tolist(), tris=[], parts={}, hooks=b0.hooks)
    for lod in LODS if col else LODS[:4]:
        b = b0 if lod == 0 else draw(name, lod, rad)
        weigh = lambda q: sum(len(f[0]) - 2 for p in q.parts.values() for f in p.f)
        if lod in (1, 2, 3) and weigh(b) > weigh(last):    # a far model never costs more than a near one
            b = last
        last, count = b, 0
        for key, p in b.parts.items():
            if not p.f:
                continue
            me = cook(f"{name}__{key}__{lod if lod == 'C' else f'L{lod}'}", p, len(name))
            o = bpy.data.objects.new(me.name, me)
            o.location = Vector(at) + Vector(p.pivot)
            coll.objects.link(o)
            o.hide_viewport = False
            count += sum(len(f[0]) - 2 for f in p.f)
            info["parts"].setdefault(key, dict(pivot=[round(q, 4) for q in p.pivot], parent=p.parent))
        info["tris"].append(count)
    return info


def build(site, only=()):
    t0, cats = time.time(), importlib.import_module(f"{site}.catalogue").CATEGORIES
    for mod in {m for k, _, ms in cats for m in ms if not only or k in only}:
        importlib.import_module(f"{site}.{mod}")
    (OUT / "assets").mkdir(parents=True, exist_ok=True)
    (OUT / "blend").mkdir(exist_ok=True)
    bpy.context.preferences.filepaths.save_version = 0
    total = 0
    for key, want, _ in cats:
        names = [n for n, r in REG.items() if r[0] == key]
        total += len(names)
        if only and key not in only:
            continue
        for coll in (bpy.data.objects, bpy.data.meshes):
            for o in list(coll):
                coll.remove(o)
        info, x, y, row = {}, 0.0, 0.0, 0.0
        for n in names:
            info[n] = bake(n, bpy.context.scene.collection, (x, y, 0))
            x, row = x + info[n]["rad"] * 2.2 + 1, max(row, info[n]["rad"] * 2.2 + 1)
            if x > 120:
                x, y, row = 0.0, y + row, 0.0
        f = OUT / "assets" / key
        f.with_suffix(".json").write_text(json.dumps(info))
        bpy.ops.export_scene.gltf(filepath=str(f.with_suffix(".glb")), export_format="GLB", export_yup=True, export_image_format="NONE", export_animations=False, export_vertex_color="ACTIVE", export_all_vertex_colors=False, export_active_vertex_color_when_no_material=True)
        bpy.ops.wm.save_as_mainfile(filepath=str(OUT / "blend" / f"{key}.blend"), compress=True)
        flag = "" if len(names) == want else f"  NOTE wanted {want}"
        print(f"DONE {key}: {len(names)} assets, {sum(i['tris'][0] for i in info.values())} tris, {time.time() - t0:.0f}s{flag}")
    print(f"DONE {site}: {total} assets declared")
