"""Frontier Motors: ten unusual vehicles in the Avalon Motors style.

Run:  blender --background --factory-startup --python build_frontier_motors.py

Same primitives (model_tools.py), material names and coachwork habits as
avalon_motors.py / fleet_studio.py / heron_land.py: chamfered lofted shells, smoked
glass greenhouses with painted roof caps and rod pillars, Gasket trim, black arch
rings, paired lamp clusters on Gasket plates, Porcelain number plates, shared alloy
wheels. One shared "Enamel" material per pack so the game can repaint it, like the
existing fleet. Blender axes: X right, Y forward, Z up, metres.

Moving parts (fans, propellers, legs, doors, roof, flames) are separate child
objects with their origin on the pivot. Everything lands in this folder:
FrontierMotors.glb / .blend, frontier_specs.json and the preview PNGs.
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
BLENDER = HERE.parent
# model_tools.py resolves its paths from __file__; point it at avalon_motors.py so it
# only touches folders that already exist (data/motors, tools/blender/Motors).
collection_name = "motors"
__file__ = str(BLENDER / "avalon_motors.py")
exec((BLENDER / "model_tools.py").read_text(encoding="utf-8-sig"))
__file__ = str(HERE / "build_frontier_motors.py")
_finish = finish


def finish(name):
    """model_tools finish(), welded first so open rings and panels get outward normals."""
    o = _finish(name)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(o.data)
    bm.free()
    return o

# Palette shared with fleet_studio.py and heron_land.py
blue = material("Cobalt", "164ba4")
gold = material("School", "ffb629")
ivory = material("Porcelain", "eef1ef")
rescue = material("Rescue", "c72a28")
wood = material("Oak", "ac7142")
aqua = material("Flux", "4cfff9")
sand = material("CanvasKhaki", "b5a379")

specs, types, moving = {}, {}, {}
objs, roots = {}, []


# ------------------------------------------------------------------ helpers
def basis(axis):
    t = Vector(axis).normalized()
    u = t.orthogonal().normalized()
    return t, u, t.cross(u)


def lathe(c, axis, profile, mat, n=16, phase=0.):
    """Loft of circles along an axis: (offset, radius) pairs."""
    t, u, w = basis(axis)
    c = Vector(c)
    loft([[c + t * h + max(r, .002) * (u * cos(i * tau / n + phase) + w * sin(i * tau / n + phase)) for i in range(n)]
          for h, r in profile], mat)


def duct(c, axis, ri, ro, depth, mat, n=24):
    """Open ring (fan duct, hubless tyre, life ring)."""
    t, u, w = basis(axis)
    c = Vector(c)

    def circ(h, r):
        return [c + t * h + r * (u * cos(i * tau / n) + w * sin(i * tau / n)) for i in range(n)]
    rings = [circ(-depth / 2, ri), circ(-depth / 2, ro), circ(depth / 2, ro), circ(depth / 2, ri)]
    for k in range(4):
        p, q = rings[k], rings[(k + 1) % 4]
        for i in range(n):
            panel([p[i - 1], p[i], q[i], q[i - 1]], mat)


def slab(c, ax, ay, sx, sy, sz, mat):
    """Box on any orientation: ax along sx, ay along sy."""
    c = Vector(c)
    ax = Vector(ax).normalized()
    ay = Vector(ay)
    ay = (ay - ax * ay.dot(ax)).normalized()
    az = ax.cross(ay)
    loft([[c + az * h + ax * i * sx / 2 + ay * j * sy / 2 for i, j in [(-1, -1), (1, -1), (1, 1), (-1, 1)]]
          for h in (-sz / 2, sz / 2)], mat)


def lift(dz, start=0):
    v[start:] = [(x, y, z + dz) for x, y, z in v[start:]]


def lettering(text, x, y, z, size, ink, side):
    font = bpy.data.curves.new('Coach lettering', 'FONT')
    font.body = text
    font.align_x = 'CENTER'
    font.align_y = 'CENTER'
    font.size = size
    font.resolution_u = 3
    tmp = bpy.data.objects.new('Type', font)
    scene.collection.objects.link(tmp)
    bpy.context.view_layer.update()
    mesh = tmp.to_mesh()
    put([(x, y + side * p.co.x, z + p.co.y) for p in mesh.vertices], [list(p.vertices) for p in mesh.polygons], ink)
    tmp.to_mesh_clear()
    bpy.data.objects.remove(tmp, do_unlink=True)
    bpy.data.curves.remove(font)


def bar(y, z, w, police=False):
    box(0, y, z, w, .28, .075, seal)
    for s in (-1, 1):
        box(s * w * .26, y, z + .08, w * .46, .245, .12, (blue if s < 0 else red) if police else amber, .035)


def hull(L, w, sill, belt, nose, tail, a, d):
    """fleet_studio body(): the painted lower shell."""
    e = L / 2

    def section(y, x, h):
        return [(u, y, t) for u, t in [(-x * .87, sill), (x * .87, sill), (x, sill + .14), (x, h - .11),
                                       (x * .9, h), (-x * .9, h), (-x, h - .11), (-x, sill + .14)]]
    loft([section(-e, w * .92, tail), section(-e + .23, w, tail + .045), section(a, w, belt), section(d, w, belt),
          section(e - .25, w, nose + .065), section(e, w * .91, nose)], paint)


def greenhouse(w, top, belt, roof, a, b, c, d, cap=None):
    """Smoked glass loft, painted roof cap and rod pillars."""
    loft([shell(belt - .07, w * .96, (d - a) / 2, (d + a) / 2, .12), shell(roof - .06, top, (c - b) / 2, (b + c) / 2, .1)], glass)
    box(0, (b + c) / 2, roof - .038, top * 2 + .04, c - b + .045, .105, cap or paint, .04)
    for s in (-1, 1):
        for y, t in [(a, b), (d, c)]:
            rod((s * w * .892, y, belt - .02), (s * (top - .055), t, roof - .04), .057, paint)
        if c - b > 1.03:
            rod((s * w * .968, (a + d) / 2, belt - .03), (s * top, (b + c) / 2, roof - .05), .052, seal)
            box(s * w, (a + d) / 2 - .18, belt - .18, .046, .19, .046, chrome)


def arches(w, r, axles, heavy=False, z=None):
    for s in (-1, 1):
        for y in axles:
            for j in range(8):
                def arch(k):
                    t = k * pi / 8
                    return (s * w, y + (r + .048) * cos(t), (z or r) + (r + .048) * sin(t))
                rod(arch(j), arch(j + 1), .043 if heavy else .025, black)


def lamps(e, z, w, front=True, rear=True, ze=None, er=None):
    """Lamp clusters on Gasket plates, amber markers below. e = front end, er = rear end."""
    er = -e if er is None else er
    for s in (-1, 1):
        for end, zz, mat, on in [(e, z, white, front), (er, ze if ze else z, red, rear)]:
            if not on:
                continue
            box(s * w * .666, end, zz - .172, w * .448, .062, .186, seal)
            box(s * w * .65, end * 1.001, zz - .147, w * .364, .077, .077, mat)
            box(s * w * .82, end, zz - .235, .072, .076, .04, amber)


def face(e, nose, sill, w, er=None, plates=True, rear=True):
    """Bumpers, Porcelain plates and the chrome-slatted grille."""
    er = -e if er is None else er
    for end in ((e, er) if rear else (e,)):
        box(0, end, sill + .064, 1.81 * w, .108, .13, black, .035)
        if plates:
            box(0, end, sill + .16, .414, .133, .096, ivory)
    box(0, e, nose - .19, .86 * w, .066, .25, seal)
    for j in range(3):
        box(0, e + .039, nose - .28 + j * .076, .77 * w, .02, .018, chrome)


def mirrors(w, d, belt):
    for s in (-1, 1):
        box(s * w * .98, d - .19, belt + .065, .26, .16, .135, black, .042)
        box(s * w * 1.045, d - .274, belt + .07, .119, .012, .073, rim)


def sills(w, L, z):
    for s in (-1, 1):
        box(s * w * .996, 0, z, .065, L - .52, .115, seal)


def part(name, pivot=(0, 0, 0), parent=None, axis=None, kind=None):
    o = finish(name)
    p = Vector(pivot)
    for vt in o.data.vertices:
        vt.co -= p
    o.location = p
    if parent:
        o.parent = objs[parent]
    objs[name] = o
    if kind:
        root = parent.split("_")[0] if parent else name
        moving.setdefault(root, []).append(dict(part=name, kind=kind, pivot=[round(q, 3) for q in pivot],
                                                axis=list(axis) if axis else None))
    return o


def vehicle(name, kind, L, w, r, axles, speed, color, top):
    types[name] = kind
    specs[name] = [L, w, r, axles, speed, top, color]
    o = part(name)
    roots.append(o)
    return o


def put_wheels(owner, template, track, r, axles, dual=(), scale=True):
    for y in axles:
        for s in (-1, 1):
            for k, inset in enumerate([0] + ([.3] if y in dual else [])):
                w = template.copy()
                w.name = f"{owner}_Wheel_{'L' if s < 0 else 'R'}{'F' if y > 0 else 'B'}{k or ''}"
                scene.collection.objects.link(w)
                w.parent = objs[owner]
                w.location = (s * (track - inset), y, r)
                if scale:
                    w.scale = (r / .344,) * 3
                if s < 0:
                    w.rotation_euler.z = pi
                objs[w.name] = w
        moving.setdefault(owner, []).append(dict(part=f"{owner}_Wheel_*", kind="wheel", axis=[1, 0, 0], radius=r))


def blades(c, axis, n, r0, r1, chord, mat, pitch=.5, thick=.03):
    t, u, w = basis(axis)
    c = Vector(c)
    for i in range(n):
        a = i * tau / n
        radial = u * cos(a) + w * sin(a)
        tangent = t.cross(radial)
        slab(c + radial * (r0 + r1) / 2, radial, tangent * cos(pitch) + t * sin(pitch), r1 - r0, chord, thick, mat)


# ------------------------------------------------------------------ shared wheels (avalon_motors.py)
loft([[(x, r * cos(t * tau / 28), r * sin(t * tau / 28)) for t in range(28)] for x, r in
      [(-.128, .279), (-.104, .333), (-.085, .344), (.085, .344), (.104, .333), (.128, .279)]], tire)
rod((-.12, 0, 0), (.13, 0, 0), .236, rim, 24)
rod((.127, 0, 0), (.134, 0, 0), .202, black, 24)
for i in range(7):
    t = i * tau / 7
    rod((.136, .048 * cos(t), .048 * sin(t)), (.136, .21 * cos(t + .2), .21 * sin(t + .2)), .028, rim, 5)
    rod((.148, .043 * cos(t), .043 * sin(t)), (.158, .043 * cos(t), .043 * sin(t)), .008, seal)
rod((.13, 0, 0), (.15, 0, 0), .077, chrome, 12)
rod((.15, 0, 0), (.16, 0, 0), .03, seal, 12)
wheel = finish("Wheel")

# Lunar wire wheel: woven tyre with chevron treads, at its real radius .41
duct((0, 0, 0), (1, 0, 0), .33, .41, .24, rim, 28)
for i in range(18):
    a = i * tau / 18
    for s in (-1, 1):
        slab((s * .06, .414 * cos(a), .414 * sin(a)), (s * .5, -sin(a), cos(a)), (0, cos(a), sin(a)), .14, .05, .03, gold)
rod((-.1, 0, 0), (.1, 0, 0), .11, seal, 12)
for i in range(6):
    a = i * tau / 6
    rod((.04, 0, 0), (.04, .33 * cos(a), .33 * sin(a)), .018, rim, 5)
rod((.1, 0, 0), (.13, 0, 0), .06, chrome, 10)
wire = finish("WireWheel")


# ------------------------------------------------------------------ 1. flying car
def skylark():
    L, w, r = 4.5, .93, .3
    sill, belt, roof = r * .76, .9, 1.3
    a, b, c, d = -1.55, -.85, .2, 1.02
    hull(L, w, sill, belt, .74, .86, a, d)
    greenhouse(w, w * .77, belt, roof, a, b, c, d, black)
    arches(w, r, [1.4, -1.4])
    lamps(L / 2, .74, w, ze=.86)
    face(L / 2, .74, sill, w)
    mirrors(w, d, belt)
    sills(w, L, sill + .081)
    # Fan outriggers: Gasket arms, Enamel ducts, Flux lift rings
    for sx in (-1, 1):
        for sy in (-1, 1):
            cx, cy = sx * 1.62, sy * 1.55
            box(sx * 1.04, cy, .8, .34, .34, .12, seal, .03)
            duct((cx, cy, .82), (0, 0, 1), .5, .61, .28, paint)
            duct((cx, cy, .95), (0, 0, 1), .58, .64, .05, seal)
            duct((cx, cy, .7), (0, 0, 1), .47, .5, .04, aqua)
            for k in range(2):
                rod((cx - .5, cy + (k - .5) * .3, .72), (cx + .5, cy + (k - .5) * .3, .72), .018, rim, 4)
            box(cx + sx * .6, cy, .82, .05, .2, .1, red if sx < 0 else white)
    # Twin tail fins with stop lamps
    for s in (-1, 1):
        slab((s * .62, -1.95, 1.05), (0, 1, .35), (s * .25, 0, 1), .62, .5, .05, paint)
        box(s * .66, -2.12, 1.25, .06, .06, .16, red)
    box(0, 0, .2, 1.2, 3.2, .05, aqua, .02)                      # under-glow strip
    vehicle("Skylark", "Flying car", L, w - .05, r, [1.4, -1.4], 60, "248ee1", roof)
    put_wheels("Skylark", wheel, w - .06, r, [1.4, -1.4])
    for sx in (-1, 1):
        for sy in (-1, 1):
            cx, cy = sx * 1.62, sy * 1.55
            rod((cx, cy, .76), (cx, cy, .9), .11, seal, 10)
            rod((cx, cy, .9), (cx, cy, .93), .07, aqua, 10)
            blades((cx, cy, .83), (0, 0, 1), 5, .1, .47, .14, rim, .45, .025)
            part(f"Skylark_Fan_{'F' if sy > 0 else 'B'}{'L' if sx < 0 else 'R'}", (cx, cy, .83), "Skylark", (0, 0, 1), "spin")


# ------------------------------------------------------------------ 2. personal submarine
def minnow():
    z = .95
    lathe((0, 0, z), (0, 1, 0), [(-2.0, .12), (-1.8, .38), (-1.2, .7), (-.2, .82), (.8, .8), (1.3, .66)], paint)
    lathe((0, 0, z), (0, 1, 0), [(1.3, .67), (1.62, .6), (1.85, .43), (1.98, .22), (2.03, .02)], glass)
    duct((0, 1.3, z), (0, 1, 0), .63, .72, .09, seal)
    lathe((0, 0, z), (0, 1, 0), [(-.3, .835), (-.05, .835)], ivory)          # Porcelain hull band
    # Sail, hatch and periscope
    box(0, .15, z + .86, .62, 1.1, .34, paint, .12)
    box(0, .15, z + 1.04, .5, .95, .04, seal, .02)
    rod((0, .2, z + 1.02), (0, .2, z + 1.12), .24, seal, 14)
    rod((0, .2, z + 1.12), (0, .2, z + 1.15), .17, rim, 14)
    rod((.18, -.25, z + 1.0), (.18, -.25, z + 1.45), .035, rim)
    box(.18, -.2, z + 1.46, .07, .16, .07, seal)
    box(0, .66, z + .9, .05, .05, .06, white)
    # Shrouded propeller, cross fins, side stabilisers
    duct((0, -2.12, z), (0, 1, 0), .5, .6, .42, paint)
    duct((0, -2.33, z), (0, 1, 0), .55, .62, .05, seal)
    for i in range(4):
        a = i * tau / 4
        slab((.38 * cos(a), -2.0, z + .38 * sin(a)), (cos(a), 0, sin(a)), (0, 1, 0), .3, .42, .04, seal)
    for s in (-1, 1):
        slab((s * .92, -1.45, z), (1, 0, 0), (0, 1, 0), .62, .6, .07, paint)
        box(s * 1.24, -1.45, z, .04, .5, .09, red if s < 0 else white)
        # Thruster pods with Flux rings
        lathe((s * .9, 0, z - .2), (0, 1, 0), [(-1.0, .05), (-.95, .16), (-.2, .17), (-.1, .1)], seal, 10)
        duct((s * .9, -1.0, z - .2), (0, 1, 0), .08, .14, .04, aqua, 12)
        # Skids on struts
        rod((s * .52, -1.4, .1), (s * .52, 1.3, .1), .05, seal)
        rod((s * .52, 1.3, .1), (s * .5, 1.5, .2), .05, seal)
        for y in (-.9, .7):
            rod((s * .52, y, .1), (s * .38, y, .35), .035, rim)
        # Lamps either side of the dome
        rod((s * .5, 1.42, .55), (s * .55, 1.6, .55), .08, seal, 10)
        rod((s * .55, 1.6, .55), (s * .56, 1.63, .55), .06, white, 10)
        box(s * .835, -.18, z + .12, .02, .5, .2, ivory)
    for s in (-1, 1):
        lettering('MINNOW', s * .845, -.18, z + .12, .14, blue, s)
    # Sample arm under the bow
    rod((.28, 1.25, .35), (.42, 1.75, .3), .04, rim)
    rod((.42, 1.75, .3), (.4, 2.0, .22), .03, rim)
    for k in (-1, 1):
        rod((.4, 2.0, .22), (.4 + k * .06, 2.1, .2), .015, seal)
    vehicle("Minnow", "Personal submarine", 4.4, .82, 0, [], 9, "f6901f", z + 1.15)
    lathe((0, -2.12, z), (0, 1, 0), [(-.12, .02), (-.08, .1), (.1, .11), (.16, .05)], seal, 10)
    blades((0, -2.12, z), (0, 1, 0), 4, .08, .48, .2, rim, .6, .03)
    part("Minnow_Prop", (0, -2.12, z), "Minnow", (0, 1, 0), "spin")


# ------------------------------------------------------------------ 3. giant walker
def longstride():
    L, w = 3.4, 1.05
    start = len(v)
    a, b, c, d = -1.35, -1.15, .5, 1.25
    hull(L, w, .3, .95, .78, .9, a, d)
    greenhouse(w, w * .88, .95, 1.78, a, b, c, d)
    bar(-.1, 1.78 + .065, 1.4)
    lamps(L / 2, .78, w, ze=.9)
    face(L / 2, .78, .3, w, plates=False)
    mirrors(w, d, .95)
    sills(w, L, .38)
    for s in (-1, 1):
        lettering('LONGSTRIDE', s * (w + .02), -.55, .62, .2, ivory, s)
        rod((s * .7, -1.62, .9), (s * .7, -1.62, 2.15), .06, seal)     # exhaust stacks
        rod((s * .7, -1.62, 2.15), (s * .7, -1.66, 2.2), .07, black)
    lift(3.05, start)
    box(0, 0, 3.2, 1.75, 2.7, .42, seal, .06)
    box(0, 0, 2.92, 1.3, 2.1, .2, black, .04)
    rod((0, 0, 2.82), (0, 0, 2.55), .3, seal, 12)                    # belly turret
    rod((0, .25, 2.6), (0, .55, 2.6), .05, white, 10)
    # Boarding ladder down the left flank
    for k in (-1, 1):
        rod((-1.12, .7 + k * .2, .6), (-1.12, .7 + k * .2, 3.35), .025, rim)
    for j in range(9):
        rod((-1.12, .5, .8 + j * .3), (-1.12, .9, .8 + j * .3), .02, rim)
    vehicle("Longstride", "Walking vehicle", 5.2, 2.4, 0, [], 6, "eeaf37", 4.85)
    for sx in (-1, 1):
        for sy in (-1, 1):
            hip = Vector((sx * .95, sy * 1.05, 3.1))
            knee = Vector((sx * 2.05, sy * 1.8, 3.75))
            ankle = Vector((sx * 2.25, sy * 2.1, .5))
            rod(hip - Vector((sx * .2, 0, 0)), hip + Vector((sx * .25, 0, 0)), .27, seal, 12)
            rod(hip, knee, .2, paint, 6)
            rod(hip + Vector((0, 0, -.25)), knee + Vector((0, 0, -.3)), .05, chrome)
            rod(knee - Vector((sx * .22, 0, 0)), knee + Vector((sx * .22, 0, 0)), .23, seal, 12)
            rod(knee, ankle, .15, black, 6)
            slab(knee.lerp(ankle, .4) + Vector((0, sy * .1, 0)), ankle - knee, (0, sy, 0), 1.6, .36, .08, paint)
            rod(knee.lerp(ankle, .15), ankle + Vector((0, 0, .25)), .045, chrome)
            rod(ankle, ankle - Vector((0, 0, .3)), .2, seal, 10)
            rod((ankle.x, ankle.y, 0), (ankle.x, ankle.y, .22), .5, black, 10)
            rod((ankle.x, ankle.y, .22), (ankle.x, ankle.y, .3), .36, seal, 10)
            box(sx * 1.95, sy * 1.72, 4.05, .2, .2, .08, amber if sy > 0 else red)
            part(f"Longstride_Leg_{'F' if sy > 0 else 'B'}{'L' if sx < 0 else 'R'}", tuple(hip), "Longstride",
                 (1, 0, 0), "leg")


# ------------------------------------------------------------------ 4. amphibious RV
def pelican():
    w = 1.2
    rows = []
    for y, x, top, chine, keel in [(-3.6, 1.12, 1.35, .78, .62), (-3.25, 1.2, 1.38, .76, .48), (1.8, 1.2, 1.38, .76, .45),
                                   (2.9, 1.15, 1.36, .88, .66), (3.55, .95, 1.32, 1.12, 1.06)]:
        cx = x * .74
        rows.append([(-x, y, top), (x, y, top), (cx, y, chine), (cx * .5, y, keel + .07), (0, y, keel),
                     (-cx * .5, y, keel + .07), (-cx, y, chine)])
    loft(rows, paint)
    for s in (-1, 1):
        rod((s * 1.21, -3.25, 1.38), (s * 1.21, 2.9, 1.38), .055, black)          # rub rail
        rod((s * 1.17, 2.9, 1.36), (s * .97, 3.55, 1.32), .055, black)
    rod((0, -3.25, .48), (0, 1.8, .45), .045, seal)                               # keel strip
    # Living box, stripes and windows
    box(0, -.9, 2.33, 2.4, 5.4, 1.9, ivory, .12)
    for s in (-1, 1):
        box(s * 1.205, -.9, 1.62, .03, 5.3, .16, paint)
        box(s * 1.205, -.9, 1.76, .03, 5.3, .05, gold)
        for y in (-2.9, -1.6, .3):
            box(s * 1.21, y, 2.55, .03, .95, .58, glass, .02)
            box(s * 1.215, y, 2.88, .03, 1.05, .06, seal)
        box(s * 1.205, -3.6, 1.7, .05, .08, .3, red)
        lettering('PELICAN', s * 1.225, -1.0, 1.98, .24, paint, s)
    # Cab
    loft([shell(1.35, 1.16, .78, 2.55, .15), shell(1.98, 1.16, .78, 2.55, .15)], paint)
    loft([shell(1.95, 1.13, .78, 2.45, .14), shell(2.95, 1.03, .42, 2.08, .12)], glass)
    box(0, 2.05, 2.93, 2.1, .9, .1, ivory, .04)
    for s in (-1, 1):
        rod((s * 1.1, 3.2, 1.95), (s * 1.0, 2.5, 2.92), .057, paint)
        box(s * 1.17, 3.05, 2.05, .26, .16, .135, black, .042)
        rod((s * 1.0, 1.9, 1.95), (s * 1.0, 1.9, 3.15), .05, black)               # snorkels
    lamps(3.33, 1.85, w, rear=False)
    box(0, 3.34, 1.63, .9, .07, .22, seal)
    for j in range(3):
        box(0, 3.38, 1.56 + j * .07, .8, .02, .018, chrome)
    rod((-1.0, 3.5, 1.3), (1.0, 3.5, 1.3), .09, black)                            # rubber fender
    box(0, 3.52, 1.42, .414, .04, .096, ivory)
    for s in (-1, 1):
        box(s * .82, -3.62, 2.1, .3, .06, .4, red)
        box(s * .82, -3.62, 1.78, .3, .06, .1, amber)
    box(0, -3.62, 1.55, .414, .05, .096, ivory)
    rod((-1.15, -3.68, 1.4), (1.15, -3.68, 1.4), .07, black)
    box(0, -3.62, 2.55, 1.2, .04, .5, glass)
    duct((.55, -3.65, 2.35), (0, 1, 0), .16, .27, .07, rescue, 16)                # life ring
    for k in (-1, 1):                                                              # swim ladder
        rod((-.6 + k * .18, -3.7, .55), (-.6 + k * .18, -3.7, 3.3), .025, rim)
    for j in range(8):
        rod((-.78, -3.7, .65 + j * .33), (-.42, -3.7, .65 + j * .33), .02, rim)
    # Roof: air conditioner, solar panels, rails
    box(0, -.2, 3.4, .8, .9, .25, ivory, .06)
    for j in range(4):
        box(0, -.62 + j * .28, 3.53, .7, .04, .02, seal)
    for y in (-2.6, -1.6):
        slab((0, y, 3.32), (1, 0, 0), (0, 1, .1), 1.7, .85, .04, glass)
    for s in (-1, 1):
        rod((s * 1.1, -3.4, 3.4), (s * 1.1, 1.5, 3.4), .03, rim)
    arches(w, .46, [2.15, -1.9], True, .46)
    # Stern rudder
    slab((0, -3.72, .78), (0, 1, 0), (0, 0, 1), .3, .45, .05, seal)
    vehicle("Pelican", "Amphibious RV", 7.2, 1.1, .46, [2.15, -1.9], 28, "689b79", 3.55)
    put_wheels("Pelican", wheel, 1.1, .46, [2.15, -1.9])
    lathe((0, -3.5, .78), (0, 1, 0), [(-.1, .02), (-.05, .08), (.08, .08)], seal, 10)
    blades((0, -3.52, .78), (0, 1, 0), 3, .06, .28, .14, chrome, .6, .02)
    part("Pelican_Prop", (0, -3.52, .78), "Pelican", (0, 1, 0), "spin")
    box(1.21, 1.2, 2.2, .03, .7, 1.55, seal)
    box(1.225, 1.2, 2.35, .03, .55, .5, glass)
    rod((1.24, .95, 2.1), (1.24, .95, 2.25), .015, chrome)
    part("Pelican_Door", (1.22, 1.55, 2.2), "Pelican", (0, 0, 1), "door")


# ------------------------------------------------------------------ 5. jetpack
def zephyr():
    box(0, 0, .5, .44, .08, .62, seal, .03)
    for s in (-1, 1):
        lathe((s * .15, -.13, 0), (0, 0, 1), [(.2, .07), (.24, .1), (.78, .1), (.86, .07), (.9, .03)], paint, 14)
        lathe((s * .15, -.13, 0), (0, 0, 1), [(.66, .102), (.72, .102)], ivory, 14)
        lathe((s * .15, -.13, 0), (0, 0, 1), [(.03, .1), (.1, .08), (.2, .065)], seal, 14)
        lathe((s * .15, -.13, 0), (0, 0, 1), [(.025, .085), (.03, .085)], aqua, 14)
        slab((s * .27, -.14, .3), (s, 0, 0), (0, 0, 1), .14, .22, .03, paint)
        box(s * .15, -.13, .92, .05, .05, .04, amber)
        # Straps over the shoulders and down the chest
        rod((s * .12, .04, .78), (s * .13, .2, .9), .03, black)
        rod((s * .13, .2, .9), (s * .14, .3, .7), .03, black)
        rod((s * .14, .3, .7), (s * .14, .26, .42), .03, black)
        # Control arms
        rod((s * .23, -.02, .36), (s * .3, .3, .36), .025, rim)
        rod((s * .3, .3, .3), (s * .3, .3, .44), .03, black)
        box(s * .3, .3, .46, .03, .03, .02, red if s > 0 else white)
    rod((-.15, .28, .4), (.15, .28, .4), .03, black)
    box(0, .03, .2, .5, .05, .06, black, .02)
    vehicle("Zephyr", "Jetpack", .6, .35, 0, [], 18, "dc2733", .95)
    for s in (-1, 1):
        lathe((s * .15, -.13, 0), (0, 0, 1), [(.02, .075), (-.2, .06), (-.55, .01)], aqua, 10)
        part(f"Zephyr_Flame_{'L' if s < 0 else 'R'}", (s * .15, -.13, .02), "Zephyr", (0, 0, -1), "flame")


# ------------------------------------------------------------------ 6. lunar rover
def tranquil():
    for s in (-1, 1):
        rod((s * .55, -1.45, .55), (s * .55, 1.45, .55), .04, rim)
    for y in (-1.45, -1.15, 0, 1.15, 1.45):
        rod((-.55, y, .55), (.55, y, .55), .035, rim)
    box(0, 0, .62, 1.12, 2.5, .05, seal)
    for s in (-1, 1):
        for y in (-1.15, 1.15):
            rod((s * .55, y, .55), (s * .86, y, .41), .04, rim)                 # suspension arms
            for j in range(6):                                                    # fenders
                t0, t1 = .25 + j * .42, .25 + (j + 1) * .42
                p0 = (s * 1.0, y + .5 * cos(t0), .41 + .5 * sin(t0))
                p1 = (s * 1.0, y + .5 * cos(t1), .41 + .5 * sin(t1))
                slab(((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, (p0[2] + p1[2]) / 2), (1, 0, 0),
                     Vector(p1) - Vector(p0), .3, .22, .02, paint)
        # Seats: rim frames and canvas
        x = s * .3
        box(x, -.15, .8, .42, .45, .06, sand)
        slab((x, -.42, 1.05), (1, 0, 0), (0, .25, 1), .42, .5, .05, sand)
        for k in (-1, 1):
            rod((x + k * .2, .07, .64), (x + k * .2, -.38, .8), .02, rim)
            rod((x + k * .2, -.38, .8), (x + k * .2, -.48, 1.3), .02, rim)
        rod((x - .21, -.48, 1.3), (x + .21, -.48, 1.3), .02, rim)
        box(s * .28, 1.47, .82, .14, .04, .08, white)
    # Console with T-handle
    box(0, .45, .95, .38, .18, .32, seal, .03)
    box(0, .45, 1.12, .32, .14, .02, ivory)
    rod((0, .25, .72), (0, .25, 1.0), .025, rim)
    rod((-.08, .25, 1.0), (.08, .25, 1.0), .02, black)
    # Front foil box, camera and umbrella antenna
    box(0, 1.25, .8, .9, .35, .32, gold, .03)
    box(0, 1.25, .97, .7, .25, .02, ivory)
    rod((.35, 1.3, .95), (.35, 1.3, 1.6), .025, rim)
    box(.35, 1.32, 1.66, .16, .22, .14, ivory, .02)
    rod((.35, 1.43, 1.66), (.35, 1.47, 1.66), .045, black, 10)
    rod((-.35, 1.3, .95), (-.35, 1.3, 1.85), .025, rim)
    lathe((-.35, 1.32, 1.9), (0, .55, .83), [(-.02, .04), (.0, .42), (.1, .48), (.13, .02)], ivory, 16)
    rod((-.35, 1.32, 1.9), (-.35, 1.65, 2.37), .015, rim)
    rod((.12, 1.15, .95), (.12, 1.15, 2.2), .01, rim)
    # Rear tool pallet under a foil blanket
    box(0, -1.25, .78, .95, .38, .3, rim, .02)
    box(0, -1.25, .96, .9, .34, .06, gold, .02)
    for k in (-1, 1):
        rod((k * .3, -1.4, .95), (k * .35, -1.6, 1.45), .02, seal)
    box(-.46, -1.25, .9, .04, .3, .2, red)
    vehicle("Tranquil", "Lunar rover", 3.1, 1.0, .41, [1.15, -1.15], 8, "3c64ad", 2.37)
    put_wheels("Tranquil", wire, 1.0, .41, [1.15, -1.15], scale=False)


# ------------------------------------------------------------------ 7. hot-air balloon
def marigold():
    base, n = 4.4, 12
    prof = [(0, .95), (1.0, 1.65), (2.6, 3.6), (4.6, 5.0), (6.8, 5.6), (8.6, 5.4), (10.4, 4.5), (11.8, 2.9), (12.7, 1.2)]

    def ring(h, r):
        return [(r * cos(i * tau / (n * 2)), r * sin(i * tau / (n * 2)), base + h) for i in range(n * 2)]
    rings = [ring(h, r) for h, r in prof]
    for j in range(len(rings) - 1):
        p, q = rings[j], rings[j + 1]
        for i in range(n * 2):
            mat = ivory if j == len(rings) - 2 else (paint if (i // 2) % 2 else gold)
            panel([p[i - 1], p[i], q[i], q[i - 1]][::-1], mat)
    crown = (0, 0, base + 12.95)
    for i in range(n * 2):
        panel([rings[-1][i - 1], rings[-1][i], crown][::-1], ivory)
    panel(rings[0], seal)                                                         # dark mouth
    lathe((0, 0, base), (0, 0, 1), [(-1.1, .82), (0, .95)], seal, 24)             # skirt
    for i in range(n):                                                            # load tapes
        a = i * tau / n
        for j in range(len(prof) - 1):
            (h0, r0), (h1, r1) = prof[j], prof[j + 1]
            rod((r0 * 1.01 * cos(a), r0 * 1.01 * sin(a), base + h0), (r1 * 1.01 * cos(a), r1 * 1.01 * sin(a), base + h1), .025, seal, 4)
    # Basket: Oak with canvas weave bands and a padded rim
    box(0, 0, .55, 1.3, 1.3, 1.1, wood, .06)
    for k in range(4):
        z = .2 + k * .24
        for s in (-1, 1):
            box(s * .655, 0, z, .02, 1.2, .06, sand)
            box(0, s * .655, z, 1.2, .02, .06, sand)
    for s in (-1, 1):
        rod((s * .66, -.66, 1.12), (s * .66, .66, 1.12), .06, seal, 8)
        rod((-.66, s * .66, 1.12), (.66, s * .66, 1.12), .06, seal, 8)
        for t in (-1, 1):
            rod((s * .62, t * .62, 1.1), (s * .42, t * .42, 3.05), .03, rim)      # burner frame poles
            rod((s * .42, t * .42, 3.05), (s * .95 * .7071, t * .95 * .7071, base), .015, black, 4)
            box(s * .72, t * .3, .8, .14, .14, .2, sand, .04)                    # sandbags
        rod((s * .38, .38, .9), (s * .38, .38, 1.35), .15, rim, 12)              # fuel tanks
        rod((s * .38, -.38, .9), (s * .38, -.38, 1.35), .15, ivory, 12)
    for s in (-1, 1):
        rod((s * .42, -.42, 3.05), (s * .42, .42, 3.05), .03, rim)
        rod((-.42, s * .42, 3.05), (.42, s * .42, 3.05), .03, rim)
    duct((0, 0, 3.1), (0, 0, 1), .16, .26, .22, chrome, 16)
    duct((0, 0, 3.32), (0, 0, 1), .16, .26, .16, chrome, 16)
    box(0, -.3, 3.05, .2, .14, .12, seal)
    box(.665, .3, 1.0, .02, .45, .16, ivory)
    lettering('MARIGOLD', .677, .3, 1.0, .08, paint, 1)
    vehicle("Marigold", "Hot-air balloon", 11.2, 5.6, 0, [], 6, "e65320", 17.35)
    lathe((0, 0, 3.42), (0, 0, 1), [(0, .18), (.35, .2), (.8, .1), (1.15, .02)], amber, 10)
    lathe((0, 0, 3.42), (0, 0, 1), [(0, .1), (.5, .1), (.85, .01)], white, 8)
    part("Marigold_Flame", (0, 0, 3.42), "Marigold", (0, 0, 1), "flame")


# ------------------------------------------------------------------ 8. hovercraft
def glide():
    loft([shell(.03, 1.2, 2.7, 0, .6), shell(.18, 1.44, 2.95, 0, .75), shell(.46, 1.52, 3.06, 0, .8),
          shell(.64, 1.45, 2.99, 0, .78)], tire)
    loft([shell(.6, 1.4, 2.94, 0, .72), shell(.98, 1.37, 2.9, 0, .7)], paint)
    pts = shell(.78, 1.53, 3.07, 0, .8)
    for i in range(8):
        rod(pts[i - 1], pts[i], .05, seal)
    # Cabin
    loft([shell(.95, 1.2, 1.35, .75, .5), shell(1.95, 1.0, 1.0, .6, .4)], glass)
    loft([shell(1.92, 1.02, 1.02, .6, .4), shell(2.08, .95, .95, .6, .36)], paint)
    for s in (-1, 1):
        rod((s * 1.05, 2.0, .95), (s * .9, 1.45, 1.95), .057, paint)
        rod((s * 1.15, -.55, .95), (s * .95, -.3, 1.95), .057, paint)
        rod((s * 1.2, .75, .95), (s * 1.0, .6, 1.95), .052, seal)
        rod((s * 1.3, -2.6, 1.15), (s * 1.3, 2.4, 1.15), .025, rim)               # handrails
        for y in (-2.4, -1.2, 0, 1.2, 2.3):
            rod((s * 1.3, y, .98), (s * 1.3, y, 1.15), .02, rim)
        box(s * .7, 2.9, .9, .5, .06, .15, seal)
        box(s * .7, 2.93, .92, .4, .06, .08, white)
        box(s * 1.0, 2.86, .82, .08, .07, .05, amber)
        box(s * .7, -2.92, .95, .4, .06, .08, red)
    box(0, 2.95, .72, .414, .06, .096, ivory)
    for s in (-1, 1):
        lettering('GLIDE', s * 1.38, -.9, .8, .2, ivory, s)
    # Lift fan grille in the deck
    duct((0, -1.15, 1.0), (0, 0, 1), .38, .48, .1, seal, 16)
    for k in range(-3, 4):
        rod((k * .1, -1.5, 1.03), (k * .1, -.8, 1.03), .012, rim, 4)
    # Twin thrust ducts on Gasket pylons, with rudders
    for s in (-1, 1):
        cx = s * .78
        duct((cx, -2.25, 1.78), (0, 1, 0), .62, .74, .5, paint)
        duct((cx, -2.0, 1.78), (0, 1, 0), .7, .77, .06, seal)
        slab((cx, -2.25, 1.0), (1, 0, 0), (0, 1, 0), .3, .45, .3, seal)
        for k in range(-2, 3):
            rod((cx + k * .22, -1.98, 1.2), (cx + k * .22, -1.98, 2.36), .015, rim, 4)
        for k in (-.25, .25):
            slab((cx + k, -2.62, 1.78), (0, 1, 0), (0, 0, 1), .32, 1.1, .05, seal)
    vehicle("Glide", "Hovercraft", 6.1, 1.5, 0, [], 24, "57cdd4", 2.55)
    for s in (-1, 1):
        cx = s * .78
        lathe((cx, -2.25, 1.78), (0, 1, 0), [(-.2, .03), (-.12, .14), (.12, .14), (.2, .05)], seal, 10)
        blades((cx, -2.25, 1.78), (0, 1, 0), 5, .1, .6, .24, rim, .5, .03)
        part(f"Glide_Fan_{'L' if s < 0 else 'R'}", (cx, -2.25, 1.78), "Glide", (0, 1, 0), "spin")


# ------------------------------------------------------------------ 9. maglev motorcycle
def arc():
    def section(y, x, zb, zt):
        return [(-x * .6, y, zb), (x * .6, y, zb), (x, y, zb + (zt - zb) * .3), (x, y, zt - (zt - zb) * .25),
                (x * .7, y, zt), (-x * .7, y, zt), (-x, y, zt - (zt - zb) * .25), (-x, y, zb + (zt - zb) * .3)]
    loft([section(-1.08, .08, .74, .86), section(-.78, .17, .56, .9), section(-.2, .2, .44, .93), section(.3, .22, .4, 1.02),
          section(.72, .2, .48, 1.06), section(1.0, .14, .58, .96), section(1.12, .06, .7, .84)], paint)
    box(0, -.52, .96, .26, .6, .08, seal, .03)
    box(0, -.86, .92, .14, .16, .09, seal, .03)
    slab((0, .86, 1.12), (1, 0, 0), (0, -.45, .9), .32, .3, .02, glass)
    box(0, .3, 1.03, .28, .3, .02, black, .01)
    rod((-.32, .68, 1.12), (.32, .68, 1.12), .022, rim)
    for s in (-1, 1):
        rod((s * .3, .68, 1.12), (s * .36, .64, 1.12), .03, black)
        rod((s * .1, .82, .85), (s * .08, .78, .58), .03, rim)                   # fork to the inner ring
        rod((s * .12, -.55, .62), (s * .08, -.78, .58), .03, rim)                # swing arm
        rod((s * .16, -.1, .45), (s * .26, -.1, .45), .02, seal)                 # pegs
        box(s * .085, 0, .35, .012, .95, .04, aqua)
        box(s * .2, .3, .7, .01, .5, .04, aqua)
    box(0, 0, .35, .16, 1.0, .12, seal, .03)                                      # magnet coils
    for j in range(5):
        box(0, -.4 + j * .2, .29, .18, .06, .04, black)
    rod((0, 1.1, .78), (0, 1.16, .78), .06, white, 12)
    box(0, -1.09, .8, .14, .04, .05, red)
    box(0, -1.1, .68, .16, .03, .07, ivory)
    vehicle("Arc", "Maglev motorcycle", 2.3, 0, .34, [.78, -.78], 70, "862bc4", 1.18)
    for name, y in (("F", .78), ("B", -.78)):
        duct((0, y, .34), (1, 0, 0), .27, .34, .14, tire, 28)
        duct((0, y, .34), (1, 0, 0), .235, .27, .06, aqua, 28)
        duct((0, y, .34), (1, 0, 0), .2, .235, .1, rim, 28)
        part(f"Arc_Wheel_{name}", (0, y, .34), "Arc", (1, 0, 0), "spin")


# ------------------------------------------------------------------ 10. motorhome with an interior
def wall(along, at, a0, a1, z0, z1, holes, t, mat, glazed=True):
    """Wall in the plane x=at (along='y') or y=at (along='x'), with rectangular openings."""
    cuts = sorted({a0, a1, *[h[0] for h in holes], *[h[1] for h in holes]})

    def block(p0, p1, q0, q1, m, thick):
        c, l = (p0 + p1) / 2, p1 - p0
        if along == 'y':
            box(at, c, (q0 + q1) / 2, thick, l, q1 - q0, m, .01)
        else:
            box(c, at, (q0 + q1) / 2, l, thick, q1 - q0, m, .01)
    for p0, p1 in zip(cuts, cuts[1:]):
        hole = next((h for h in holes if h[0] <= p0 and p1 <= h[1]), None)
        if not hole:
            block(p0, p1, z0, z1, mat, t)
            continue
        if hole[2] > z0:
            block(p0, p1, z0, hole[2], mat, t)
        if hole[3] < z1:
            block(p0, p1, hole[3], z1, mat, t)
        if glazed and len(hole) < 5:
            block(p0, p1, hole[2], hole[3], glass, t * .3)


def homestead():
    W, F, C = 1.22, .95, 3.15                    # half width, floor top, ceiling
    front, back = 2.2, -4.2                       # habitation box
    # Chassis, floor
    box(0, -.6, .62, 1.7, 7.2, .3, black, .04)
    box(0, (front + back) / 2, .9, 2 * W, front - back, .1, seal, .02)
    box(0, (front + back) / 2, F - .01, 2 * W - .16, front - back - .16, .02, wood)
    # Walls with windows; the entry door opening is on the right
    wall('y', -W + .04, back, front, F, C, [(1.0, 1.9, 1.85, 2.45), (-3.6, -2.6, 1.85, 2.45)], .08, ivory)
    wall('y', W - .04, back, front, F, C, [(1.25, 1.95, F, 2.95, 'door'), (-.4, .8, 1.85, 2.45), (-1.8, -1.3, 2.2, 2.6),
                                           (-3.6, -2.7, 1.85, 2.45)], .08, ivory)
    wall('x', back + .04, -W, W, F, C, [(-.6, .6, 1.9, 2.5)], .08, ivory)
    # Outside: Enamel and School stripes, lamps, bumper, plate, awning, step
    for s in (-1, 1):
        box(s * (W + .005), -1.0, 1.35, .02, 6.4, .2, paint)
        box(s * (W + .005), -1.0, 1.5, .02, 6.4, .05, gold)
        box(s * (W + .005), -1.0, 3.0, .02, 6.4, .12, paint)
        box(s * .95, back - .01, 2.3, .2, .06, .7, red)
        box(s * .95, back - .01, 1.85, .2, .06, .12, amber)
    for s in (-1, 1):
        lettering('HOMESTEAD', s * (W + .02), -2.3, 1.75, .24, paint, s)
    box(0, back - .03, .72, 2.3, .1, .14, black, .035)
    box(0, back - .02, .9, .414, .04, .096, ivory)
    box(W + .08, -1.0, 3.0, .12, 3.0, .14, seal, .04)                              # awning roll
    box(W + .2, 1.6, .7, .3, .7, .05, rim)                                         # entry step
    arches(W, .42, [2.75, -2.1], True, .42)
    # Cab and over-cab bunk
    loft([shell(.36, 1.16, 1.0, 3.2, .14), shell(1.22, 1.18, 1.0, 3.2, .14), shell(1.3, 1.16, .9, 3.1, .14)], paint)
    slab((0, 3.42, 1.68), (1, 0, 0), (0, -.65, .75), 2.2, .99, .03, glass)
    for s in (-1, 1):
        box(s * 1.16, 2.72, 1.68, .03, .95, .7, glass)
        rod((s * 1.12, 3.76, 1.3), (s * 1.06, 3.08, 2.06), .057, paint)
        rod((s * 1.16, 2.22, 1.3), (s * 1.16, 2.22, 2.08), .05, paint)
    box(0, (front + 3.4) / 2, 2.08, 2 * W, 3.4 - front, .1, seal, .03)
    wall('y', -W + .04, front, 3.4, 2.13, C, [], .08, ivory)
    wall('y', W - .04, front, 3.4, 2.13, C, [(2.5, 3.1, 2.35, 2.75)], .08, ivory)
    wall('x', 3.36, -W, W, 2.13, C, [(-.7, .7, 2.4, 2.8)], .08, ivory)
    lamps(4.2, 1.02, W, rear=False)
    face(4.2, 1.02, .36, W, rear=False)
    for s in (-1, 1):
        box(s * 1.32, 3.1, 1.6, .1, .14, .3, black, .03)
    # Inside: cab seats, dinette, kitchen, fridge, wardrobe, washroom, bed, bunk, cupboards, lamps
    for s in (-1, 1):
        box(s * .55, 2.75, 1.42, .5, .5, .12, seal, .04)
        slab((s * .55, 2.47, 1.77), (1, 0, 0), (0, .2, 1), .5, .65, .1, seal)
    box(-.75, 1.45, F + .4, .7, .75, .05, wood, .02)                                 # dinette table
    rod((-.75, 1.45, F), (-.75, 1.45, F + .38), .04, rim)
    for y in (.75, 2.1):
        box(-.8, y, F + .2, .75, .4, .4, wood, .02)
        box(-.8, y, F + .44, .72, .38, .08, blue, .03)
        box(-.8, y + (.17 if y < 1 else -.17), F + .75, .72, .08, .55, blue, .03)
    box(.9, .2, F + .45, .55, 1.3, .9, wood, .02)                                    # kitchen
    box(.9, .2, F + .91, .6, 1.34, .04, ivory, .01)
    box(.9, .55, F + .9, .36, .4, .03, chrome)
    rod((1.08, .55, F + .92), (1.08, .55, F + 1.15), .015, chrome)
    box(.9, -.15, F + .94, .4, .45, .03, seal)
    for k in (-1, 1):
        for q in (-1, 1):
            rod((.9 + k * .1, -.15 + q * .1, F + .955), (.9 + k * .1, -.15 + q * .1, F + .965), .06, black, 10)
    box(-.92, -.45, F + .9, .55, .6, 1.8, ivory, .03)                                # fridge
    rod((-.63, -.2, F + .6), (-.63, -.2, F + 1.4), .015, chrome)
    box(-.92, -1.25, F + 1.0, .55, .9, 2.0, wood, .03)                               # wardrobe
    wall('y', .1, -2.25, -.8, F, C - .05, [(-1.9, -1.25, F, 2.95, 'door')], .05, ivory, False)
    wall('x', -.8, .1, W - .08, F, C - .05, [], .05, ivory)
    wall('x', -2.25, .1, W - .08, F, C - .05, [], .05, ivory)
    rod((.85, -2.0, F), (.85, -2.0, F + .42), .2, ivory, 12)                       # toilet, basin, shower tray
    box(.85, -2.1, F + .55, .35, .15, .3, ivory, .03)
    box(.95, -1.05, F + .8, .3, .35, .15, ivory, .03)
    rod((1.05, -1.05, F + .88), (1.05, -1.05, F + .98), .012, chrome)
    box(.6, -1.55, F + .03, .8, .5, .05, rim)
    box(0, -3.25, F + .25, 2 * W - .2, 1.75, .5, wood, .02)                          # bed
    box(0, -3.25, F + .57, 2 * W - .3, 1.7, .16, ivory, .04)
    box(0, -3.0, F + .67, 2 * W - .3, 1.15, .06, paint, .02)
    for s in (-1, 1):
        box(s * .5, -3.95, F + .72, .7, .3, .12, ivory, .05)
    box(0, 2.8, 2.25, 2 * W - .2, 1.1, .14, ivory, .04)                              # over-cab bunk
    box(0, 2.6, 2.33, 2 * W - .25, .55, .04, blue, .02)
    for s in (-1, 1):
        box(s * (W - .25), -1.0, 2.9, .35, 1.4, .4, wood, .02)                     # cupboards
        box(s * (W - .25), -3.25, 2.9, .35, 1.7, .4, wood, .02)
    for y in (1.3, -.2, -3.2):
        rod((0, y, C - .02), (0, y, C - .06), .14, white, 12)
    rod((.9, -1.5, C - .02), (.9, -1.5, C - .05), .09, white, 10)
    vehicle("Homestead", "Motorhome", 8.4, W - .05, .42, [2.75, -2.1], 26, "b35733", 3.5)
    put_wheels("Homestead", wheel, W - .05, .42, [2.75, -2.1], dual=(-2.1,))
    # Roof lifts off for the interior camera
    box(0, (back + 3.4) / 2, C + .07, 2 * W + .04, 3.4 - back + .04, .14, ivory, .04)
    box(0, -.6, C + .3, .8, .9, .3, ivory, .06)
    for j in range(4):
        box(0, -1.0 + j * .27, C + .46, .7, .04, .02, seal)
    box(0, -3.0, C + .17, .6, .6, .08, glass, .03)
    for s in (-1, 1):
        rod((s * 1.05, -4.0, C + .2), (s * 1.05, 1.4, C + .2), .03, rim)
    part("Homestead_Roof", (0, 0, C), "Homestead", (0, 0, 1), "roof")
    # Doors on hinges
    box(W - .02, 1.6, F + 1.0, .06, .68, 1.98, ivory, .02)
    box(W + .015, 1.6, 2.35, .02, .45, .45, glass)
    box(W + .015, 1.6, 1.25, .02, .6, .12, paint)
    rod((W + .04, 1.32, 1.9), (W + .04, 1.32, 2.05), .015, chrome)
    part("Homestead_Door", (W - .02, 1.95, F), "Homestead", (0, 0, 1), "door")
    box(.1, -1.575, F + .97, .04, .63, 1.92, ivory, .02)
    rod((.06, -1.33, F + 1.0), (.06, -1.33, F + 1.1), .012, chrome)
    part("Homestead_BathDoor", (.1, -1.9, F), "Homestead", (0, 0, 1), "door")


# ------------------------------------------------------------------ build, export, preview
for make in (skylark, minnow, longstride, pelican, zephyr, tranquil, marigold, glide, arc, homestead):
    make()
for template in (wheel, wire):
    template.hide_set(True)
    template.hide_render = True
for o in [*objs.values(), wheel, wire]:
    if o.type == 'MESH':
        while o.data.color_attributes:
            o.data.color_attributes.remove(o.data.color_attributes[0])
bpy.ops.export_scene.gltf(filepath=str(HERE / 'FrontierMotors.glb'), export_format='GLB', export_yup=True,
                          export_vertex_color='NONE', use_visible=True)
(HERE / 'frontier_specs.json').write_text(json.dumps(dict(
    note="Avalon Motors hardpoints: length, half track, tyre radius, axle stations (forward +), top m/s, roof, paint.",
    specs=specs, types=types, moving=moving), indent=1), encoding='utf8')
# Game copies: the model next to AvalonMotors.glb and a fleet_specs-style table
import shutil
GAME = HERE.parents[2]
shutil.copy(HERE / 'FrontierMotors.glb', GAME / 'data' / 'motors' / 'FrontierMotors.glb')
modes = {"Skylark": "fly", "Minnow": "dive", "Longstride": "walk", "Pelican": "amphibious", "Zephyr": "jet",
         "Tranquil": "road", "Marigold": "balloon", "Glide": "hover", "Arc": "road", "Homestead": "road"}
assert modes.keys() == specs.keys()
(GAME / 'scripts' / 'world' / 'frontier_specs.gd').write_text(
    'extends RefCounted\n# Written by tools/blender/FrontierMotors/build_frontier_motors.py. Same columns as fleet_specs.gd:\n'
    '# length, half track, radius, axles, top m/s, roof, paint. MODES picks the handling in cinema.gd.\n'
    'const DATA=' + json.dumps(specs, indent=1) + '\nconst TYPES=' + json.dumps(types, indent=1) +
    '\nconst MODES=' + json.dumps(modes, indent=1) + '\nconst WHEELS=' + json.dumps({n: "Frontier" for n in specs}, indent=1) + '\n',
    encoding='utf8')

# Showroom tint: each vehicle's own Enamel colour (the GLB keeps one shared Enamel, like AvalonMotors.glb)
for root in roots:
    m = mats['Enamel'].copy()
    m.name = 'Enamel ' + root.name
    hexc = specs[root.name][6]
    col = (*[pow(int(hexc[i:i + 2], 16) / 255, 2.2) for i in (0, 2, 4)], 1)
    m.diffuse_color = col
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = col
    for o in [root, *root.children_recursive]:
        if o.type == 'MESH' and o.data.users == 1:
            for i, slot in enumerate(o.material_slots):
                if slot.material == mats['Enamel']:
                    o.material_slots[i].link = 'OBJECT'
                    o.material_slots[i].material = m

flux = mats['Flux'].node_tree.nodes["Principled BSDF"].inputs
flux["Emission Color"].default_value = (*mats['Flux'].diffuse_color[:3], 1)
flux["Emission Strength"].default_value = 1.5

for i, root in enumerate(roots):
    root.location = ((i % 5 - 2) * 16, -(i // 5) * 22, 0)
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(HERE / 'FrontierMotors.blend'), compress=True)

# Renders: one tile per vehicle on the fleet's navy showroom backdrop
import sys
eng = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items]
scene.render.engine = 'BLENDER_EEVEE' if 'BLENDER_EEVEE' in eng else 'BLENDER_EEVEE_NEXT'
scene.view_settings.view_transform = 'Standard'
world = bpy.data.worlds.new('Showroom')
world.use_nodes = True
world.node_tree.nodes['Background'].inputs[0].default_value = (.012, .022, .04, 1)
world.node_tree.nodes['Background'].inputs[1].default_value = 1.0
scene.world = world
sun_data = bpy.data.lights.new('Sun', 'SUN')
sun_data.energy = 3.2
sun_data.angle = .3
sun = bpy.data.objects.new('Sun', sun_data)
sun.rotation_euler = (math.radians(50), 0, math.radians(-35))
scene.collection.objects.link(sun)
fill_data = bpy.data.lights.new('Fill', 'SUN')
fill_data.energy = 1.0
fill = bpy.data.objects.new('Fill', fill_data)
fill.rotation_euler = (math.radians(60), 0, math.radians(150))
scene.collection.objects.link(fill)
cam_data = bpy.data.cameras.new('Cam')
cam_data.type = 'ORTHO'
cam = bpy.data.objects.new('Cam', cam_data)
scene.collection.objects.link(cam)
scene.camera = cam
scene.render.film_transparent = False
tiles = HERE / 'tiles'
tiles.mkdir(exist_ok=True)


def bounds(root):
    pts = []
    for o in [root, *root.children_recursive]:
        if o.type == 'MESH' and not o.hide_render:
            pts += [o.matrix_world @ Vector(c) for c in o.bound_box]
    lo = Vector([min(p[i] for p in pts) for i in range(3)])
    hi = Vector([max(p[i] for p in pts) for i in range(3)])
    return lo, hi


def shoot(path, roots_on, view=(-.62, .74, .42), size=(640, 520), pad=1.12, hide=()):
    for o in scene.objects:
        if o.type == 'MESH':
            o.hide_render = True
    for root in roots_on:
        for o in [root, *root.children_recursive]:
            if o.name not in hide:
                o.hide_render = False
    bpy.context.view_layer.update()
    lo, hi = Vector((1e9,) * 3), Vector((-1e9,) * 3)
    for root in roots_on:
        a, b = bounds(root)
        lo = Vector([min(lo[i], a[i]) for i in range(3)])
        hi = Vector([max(hi[i], b[i]) for i in range(3)])
    centre, span = (lo + hi) / 2, (hi - lo).length
    d = Vector(view).normalized()
    cam.location = centre + d * span * 3
    cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    cam_data.ortho_scale = span * pad
    cam_data.clip_end = span * 10
    scene.render.resolution_x, scene.render.resolution_y = size
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


for root in roots:
    shoot(tiles / f"{root.name}.png", [root])
    shoot(tiles / f"{root.name}_back.png", [root], view=(.62, -.74, .42))
# Inside the motorhome, roof off
shoot(HERE / 'homestead_inside.png', [objs['Homestead']], view=(-.35, .3, .89), size=(1400, 800), pad=.75,
      hide={"Homestead_Roof"})
# Walker and flying car in motion poses
objs['Longstride_Leg_FL'].rotation_euler.x = math.radians(-12)
objs['Longstride_Leg_BR'].rotation_euler.x = math.radians(10)
objs['Homestead_Door'].rotation_euler.z = math.radians(100)
shoot(HERE / 'homestead_door_open.png', [objs['Homestead']], view=(.9, .25, .35), size=(1200, 700), pad=.9)
print("FRONTIER OK", len(roots), "vehicles", sum(len(o.data.polygons) for o in objs.values() if o.type == 'MESH'), "faces")
