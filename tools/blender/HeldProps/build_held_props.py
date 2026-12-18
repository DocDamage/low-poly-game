"""Held props for townsfolk clips (data/animation/clip_props.json).

Each prop is one object named like its clip_props.json key, built at the size and
orientation of the simple shape it replaces, centred on its origin:
long props lie along Blender +Y (Godot -Z, the way a fist points), except the
spear and staff, which stand along Blender +Z (Godot +Y) like the old cylinders.

Run from this folder:
    blender --background --factory-startup --python build_held_props.py
Writes HeldProps.blend here and ../../../data/props/held_props.glb.
"""
import math
import os

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_GLB = os.path.normpath(os.path.join(HERE, "..", "..", "..", "data", "props", "held_props.glb"))

bpy.ops.wm.read_factory_settings(use_empty=True)
_mats = {}


def mat(hexcol, rough=0.8, metal=0.0):
    key = (hexcol, rough, metal)
    if key not in _mats:
        m = bpy.data.materials.new("M_" + hexcol)
        r, g, b = (int(hexcol[i:i + 2], 16) / 255.0 for i in (0, 2, 4))
        m.diffuse_color = (r ** 2.2, g ** 2.2, b ** 2.2, 1)
        m.use_nodes = True
        bsdf = m.node_tree.nodes["Principled BSDF"]
        bsdf.inputs["Base Color"].default_value = m.diffuse_color
        bsdf.inputs["Roughness"].default_value = rough
        bsdf.inputs["Metallic"].default_value = metal
        _mats[key] = m
    return _mats[key]


def _finish(o, m, bevel=0.0):
    o.data.materials.append(m)
    if bevel > 0:
        b = o.modifiers.new("bev", "BEVEL")
        b.width = bevel
        b.segments = 1
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.modifier_apply(modifier="bev")
    return o


def box(size, at, m, bevel=0.004, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=at, rotation=rot)
    o = bpy.context.active_object
    o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    return _finish(o, m, bevel)


def cyl(r, depth, at, m, rot=(0, 0, 0), verts=10, r2=None):
    if r2 is None:
        bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=depth, location=at, rotation=rot, vertices=verts)
    else:
        bpy.ops.mesh.primitive_cone_add(radius1=r, radius2=r2, depth=depth, location=at, rotation=rot, vertices=verts)
    return _finish(bpy.context.active_object, m)


def ball(r, at, m, scale=(1, 1, 1), sub=1):
    bpy.ops.mesh.primitive_ico_sphere_add(radius=r, location=at, subdivisions=sub)
    o = bpy.context.active_object
    o.scale = scale
    bpy.ops.object.transform_apply(scale=True)
    return _finish(o, m)


def join(name, parts):
    bpy.ops.object.select_all(action="DESELECT")
    for p in parts:
        p.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    o = bpy.context.active_object
    o.name = name
    o.data.name = name
    bpy.ops.object.origin_set(type="ORIGIN_CURSOR")
    return o


X90 = (math.pi / 2, 0, 0)
Y90 = (0, math.pi / 2, 0)

# --- carried (two hands, at the chest). Godot box sizes [x, y, z] -> Blender (x, z, y).
wood, wood_d = mat("8a6038"), mat("5e3f22")
p = []
for i, z in enumerate((-0.11, 0.0, 0.11)):  # side planks
    p.append(box((0.42, 0.3, 0.095), (0, 0, z), wood if i != 1 else mat("94683f")))
for x in (-0.2, 0.2):  # end battens
    p.append(box((0.03, 0.31, 0.33), (x, 0, 0), wood_d))
p.append(box((0.44, 0.04, 0.05), (0, -0.155, 0.11), wood_d))
p.append(box((0.44, 0.04, 0.05), (0, 0.155, 0.11), wood_d))
join("crate", p)

card, tape = mat("b98d5a"), mat("d9c49a", 0.5)
join("parcel", [box((0.36, 0.28, 0.26), (0, 0, 0), card, 0.006),
                box((0.37, 0.06, 0.005), (0, 0, 0.131), tape, 0),
                box((0.06, 0.285, 0.005), (0, 0, 0.131), tape, 0),
                box((0.1, 0.001, 0.07), (0.09, -0.141, 0.04), mat("f2f2ea"), 0)])

wick, greens = mat("a87b3c"), mat("4f8a32")
p = [cyl(0.2, 0.2, (0, 0, 0), wick, verts=14, r2=0.16)]
for z in (-0.06, 0.0, 0.06):
    p.append(cyl(0.205 - (z + 0.1) * 0.2, 0.014, (0, 0, z), mat("8c6630"), verts=14))
for i in range(6):
    a = i * math.tau / 6
    p.append(ball(0.07, (math.cos(a) * 0.1, math.sin(a) * 0.1, 0.11), greens if i % 2 else mat("d06a2a")))
p.append(ball(0.08, (0, 0, 0.13), mat("8fbf3a")))
p.append(cyl(0.012, 0.36, (0, 0, 0.2), wick, rot=Y90, verts=6))
join("basket", p)

steel, food = mat("c9c9c9", 0.35, 0.6), mat("d9883a")
p = [box((0.44, 0.3, 0.02), (0, 0, 0), steel, 0.003)]
for y in (-0.15, 0.15):
    p.append(box((0.44, 0.012, 0.035), (0, y, 0.015), steel, 0))
for x in (-0.22, 0.22):
    p.append(box((0.012, 0.3, 0.035), (x, 0, 0.015), steel, 0))
for i, (x, y, c) in enumerate(((-0.12, -0.05, "d9883a"), (0.0, 0.06, "c23b2a"), (0.12, -0.04, "e8c25a"), (-0.05, 0.08, "6aa13a"))):
    p.append(cyl(0.055, 0.03, (x, y, 0.025), mat("f4f1ea"), verts=12))
    p.append(ball(0.04, (x, y, 0.05), mat(c), scale=(1, 1, 0.6)))
join("tray", p)

bag = mat("2a2e33", 0.3)
# a lumpy sack of rubbish tied at the top, not a round ball
join("bin_bag", [ball(0.16, (0, 0, -0.04), bag, scale=(1.15, 0.85, 0.95), sub=1),
                 ball(0.11, (0.07, 0.03, 0.06), bag, scale=(1, 0.9, 1), sub=1),
                 ball(0.1, (-0.08, -0.03, 0.05), bag, scale=(1, 0.9, 1), sub=1),
                 cyl(0.035, 0.1, (0, 0, 0.16), bag, verts=6, r2=0.02),
                 ball(0.03, (0.05, 0, 0.22), bag, scale=(1.8, 0.5, 0.7)),
                 ball(0.03, (-0.05, 0, 0.22), bag, scale=(1.8, 0.5, 0.7)),
                 box((0.08, 0.002, 0.03), (0.1, -0.135, -0.02), mat("e3c34a"), 0)])

rust, grey = mat("8a5a3a", 0.9, 0.3), mat("6d7278", 0.6, 0.7)
join("scrap", [box((0.46, 0.24, 0.03), (0, 0, -0.06), grey, 0.002, rot=(0, 0.08, 0.05)),
               box((0.38, 0.2, 0.025), (0.02, 0.01, -0.03), rust, 0.002, rot=(0, -0.1, 0.3)),
               cyl(0.035, 0.5, (0, -0.04, 0.0), grey, rot=Y90, verts=8),
               cyl(0.025, 0.4, (0.03, 0.06, 0.03), rust, rot=(0, math.pi / 2, 0.4), verts=8),
               box((0.08, 0.08, 0.08), (-0.14, 0.05, 0.05), mat("4a4e54", 0.5, 0.8))])

# --- one hand. Length along Blender +Y (Godot -Z, away from the fist).
gun, gun_wood, olive = mat("2b2d30", 0.5, 0.5), mat("7a6a4f"), mat("6b6a45")
join("rifle", [box((0.07, 0.36, 0.08), (0, 0.06, 0.02), olive),            # receiver / handguard
               cyl(0.016, 0.3, (0, 0.38, 0.035), gun, rot=X90, verts=8),   # barrel
               cyl(0.022, 0.05, (0, 0.52, 0.035), gun, rot=X90, verts=8),  # muzzle
               box((0.06, 0.26, 0.1), (0, -0.26, -0.01), gun_wood),        # stock
               box((0.05, 0.06, 0.13), (0, -0.02, -0.08), gun),            # magazine
               box((0.04, 0.05, 0.08), (0, -0.1, -0.06), gun),             # grip
               box((0.03, 0.12, 0.03), (0, 0.04, 0.08), gun),              # sight rail
               box((0.035, 0.04, 0.045), (0, 0.0, 0.11), gun)])            # scope block

join("pistol", [box((0.034, 0.2, 0.045), (0, 0.04, 0.03), gun),            # slide
                box((0.032, 0.07, 0.11), (0, -0.04, -0.03), mat("1c1d1f")),  # grip
                box((0.02, 0.06, 0.008), (0, 0.0, -0.01), gun, 0.001),      # trigger guard
                cyl(0.008, 0.02, (0, 0.145, 0.035), mat("111111"), rot=X90, verts=6)])

blade, brass, leather = mat("d7dbe0", 0.25, 0.9), mat("b58b3a", 0.4, 0.8), mat("4a2f1e")
# the blade starts at the hand's end of the old box (y = -0.36) plus grip; total 0.72
join("sword", [box((0.065, 0.5, 0.018), (0, 0.06, 0), blade, 0.004),
               cyl(0.046, 0.07, (0, 0.345, 0), blade, rot=(-math.pi / 2, math.pi / 4, 0), verts=4, r2=0.0),  # point
               box((0.16, 0.025, 0.03), (0, -0.2, 0), brass),                   # crossguard
               cyl(0.017, 0.12, (0, -0.28, 0), leather, rot=X90, verts=8),       # grip
               ball(0.025, (0, -0.35, 0), brass)])                              # pommel

# riot shield: the old box was 0.5 (x) by 0.62 (y) by 0.05 (z), turned in Godot
poly, frame = mat("9fb4c8", 0.15, 0.1), mat("3b4a66", 0.5, 0.4)
join("shield", [box((0.5, 0.02, 0.62), (0, 0, 0), poly, 0.01),
                box((0.52, 0.03, 0.03), (0, 0, 0.31), frame, 0),
                box((0.52, 0.03, 0.03), (0, 0, -0.31), frame, 0),
                box((0.03, 0.03, 0.62), (0.25, 0, 0), frame, 0),
                box((0.03, 0.03, 0.62), (-0.25, 0, 0), frame, 0),
                box((0.3, 0.025, 0.06), (0, 0.0, 0.15), mat("1b2333"), 0),   # view band
                box((0.22, 0.005, 0.05), (0, -0.013, 0.0), mat("f2f2f2"), 0),  # POLICE strip
                box((0.03, 0.06, 0.14), (0, 0.05, -0.02), frame)])           # handle

# spear and staff stand along Blender +Z (Godot +Y), as the old cylinders did
shaft = mat("7a5634")
join("spear", [cyl(0.02, 1.5, (0, 0, -0.1), shaft, verts=8),
               cyl(0.045, 0.22, (0, 0, 0.76), mat("c0c4ca", 0.3, 0.9), verts=4, r2=0.0),
               cyl(0.025, 0.06, (0, 0, 0.64), brass, verts=8),
               ball(0.03, (0, 0, -0.85), brass)])

staff = mat("8a6a3f")
join("staff", [cyl(0.025, 1.5, (0, 0, 0), staff, verts=8),
               cyl(0.03, 0.12, (0, 0, 0.6), mat("b8432f"), verts=8),
               cyl(0.03, 0.12, (0, 0, -0.6), mat("b8432f"), verts=8)])

os.makedirs(os.path.dirname(OUT_GLB), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "HeldProps.blend"))
bpy.ops.export_scene.gltf(filepath=OUT_GLB, export_format="GLB", export_apply=True, export_yup=True)
print("held props:", sorted(o.name for o in bpy.data.objects))
