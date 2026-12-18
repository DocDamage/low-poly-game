"""Reads each cast kit's .blend and writes every person's palette (slot -> linear RGB)
to data/cast/kit_palettes.json, so the game can colour the slot-encoded vertex colours
the kits export (alpha < 0.5: red*10 = slot, green = shade; see CityLife MeshBuilder.rgba).
Run: blender --background --factory-startup --python tools/animation/dump_kit_palettes.py
"""
import json
from pathlib import Path
import bpy

ROOT = Path(__file__).resolve().parents[2]
kits = json.loads((ROOT / "data/cast/kit_sources.json").read_text(encoding="utf-8"))["kits"]
out = {}
for kit, cfg in kits.items():
    blend = ROOT / Path(cfg["source"]).with_suffix(".blend")
    bpy.ops.wm.open_mainfile(filepath=str(blend))
    people = {}
    for ob in bpy.data.objects:
        if not ob.name.endswith("_Hips"):
            continue
        who = ob.name[:-5]
        pal = {}
        for o in [ob] + list(ob.children_recursive):
            if o.type != "MESH" or not o.data.color_attributes.active_color:
                continue
            me, ca = o.data, o.data.color_attributes.active_color
            for poly in me.polygons:
                r, g, b, a = ca.data[poly.loop_start].color if ca.domain == "CORNER" else ca.data[me.loops[poly.loop_start].vertex_index].color
                if a >= 0.5 or g < 0.05 or poly.material_index >= len(me.materials) or not me.materials[poly.material_index]:
                    continue
                slot = int(round(r * 10))
                if str(slot) in pal or slot == 9:
                    continue
                c = me.materials[poly.material_index].diffuse_color
                pal[str(slot)] = [round(c[i] / (g * g), 5) for i in range(3)]
        if pal:
            people[who] = pal
    out[kit] = people
    print(kit, len(people))
(ROOT / "data/cast/kit_palettes.json").write_text(json.dumps({"notes": "Written by tools/animation/dump_kit_palettes.py from the kits' .blend files: per person, palette slot -> linear RGB (1 skin, 2 hair, 3 coat, 4 pants, 5 trim, 6 iris, 7 knit, 8 whiskers; 9 blush is derived from skin).", "kits": out}, indent=0), encoding="utf-8")
