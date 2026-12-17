"""Overdue Island • Extinction Pending Safari Park. Blender 5.x, metres, north +Y. From WorldBuilder:
blender -b --factory-startup --python-exit-code 1 -P tools/blender/prehistoric.py [-- --no-render]

Writes data/locations/Dinosaurs.glb (dinosaur rigs on the Wildlife joint layout, the safari truck,
plant and rock templates), data/locations/Prehistoric.glb (terrain, safari road, fences, lodge,
garage, field station, dock, towers, nests, tracks, blind) and data/locations/Prehistoric.json
(heights, layout, species, plant placements). Shape and layout: prehistoric_shape.py."""
from pathlib import Path
import sys, json, random
collection_name = 'locations'
exec(Path(__file__).with_name('model_tools.py').read_text())
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
import prehistoric_shape as S
random.seed(66)
R = random.uniform


def m(k, c, metal=0., rough=.8):
    return material(k, c, metal, rough)


# --- palette ------------------------------------------------------------------------------------
sand, wetsand, grass, meadow, fern, jungle, rock, ash, sulphur, trail = [m(k, c) for k, c in zip(
    'Beach Shoal Grass Meadow Bracken Understory Basalt Ash Sulphur Trail'.split(),
    'e2c48d b39b6c 5f9440 86ad4e 4c7d35 3d6a2c 6f6a62 48433f c9b85a b98f5c'.split())]
bark, hide, claw, eye, tooth, plate, frill, crest, feather, quill = [m(k, c) for k, c in zip(
    'RexHide RexBelly Claw Eye Tooth Plate Frill Crest Plume Quill'.split(),
    '5b5236 b09b6c 2a2521 f2c230 f4eedb d55a2c c4572e b7372a 2b4f8f e9e1cc'.split())]
skins = {k: m(k + 'Skin', c) for k, c in [('Raptor', 'b8582e'), ('Strut', 'c9a46b'), ('Para', '5f7f3a'), ('Tri', 'a77a3e'),
                                         ('Stego', '56664a'), ('Ankylo', '6b5236'), ('Brachio', '6f8a8a'), ('Ptero', 'c8c2b4')]}
belly = m('Belly', 'd8c9a0')
dark = m('Stripe', '2f2a22')
teal, cream, cage, canvas, seat = [m(k, c) for k, c in zip('Expedition Ivory Cage Canvas Saddle'.split(),
                                                       '1f6f6b f0e2c0 e0702a b7a77a 7a4a2c'.split())]
timber, plank, stone, roofing, steel, hazard, wire, glow, water, straw, egg_c = [m(k, c) for k, c in zip(
    'Timber Plank Fieldstone Roofing Steel Hazard Wire Lantern Spring Nesting Shell'.split(),
    '6d4528 a87a4c 8b8478 3e5a3a 3a3f45 f2c12e 1b1d20 ffe7a0 3fb8b0 c9a25b efe6cf'.split())]
leaf, frond, needle, trunk = [m(k, c) for k, c in zip('Leaf Frond Needle Trunk'.split(), '4f8a35 6aa33c 2f5a32 5e4630'.split())]

book = dict(animals={}, dinos={}, ranges={}, fences=[], route=[], stops={}, towers={}, places={}, nests=[], tracks=[],
            blind=[], lots=[], truck={})


def egg(x, y, z, w, d, h, c, n=8):
    loft([[(x + w * k * cos(i * tau / n), y + d * k * sin(i * tau / n), z + h * a) for i in range(n)]
          for a, k in [(-.96, .23), (-.38, .95), (.35, 1), (.93, .43)]], c)


def spike(a, b, r, t, c, n=7):
    axis = (Vector(b) - Vector(a)).normalized()
    u = axis.orthogonal().normalized()
    w = axis.cross(u)
    loft([[Vector(p) + k * (u * cos(i * tau / n) + w * sin(i * tau / n)) for i in range(n)] for p, k in [(a, r), (b, t)]], c)


def slab(x, y, z, w, d, h, c):
    loft([[(x + i * w / 2, y + j * d / 2, z + k * h / 2) for i, j in [(-1, -1), (1, -1), (1, 1), (-1, 1)]] for k in [-1, 1]], c)


code = ''


def joint(name, at=(0, 0, 0), parent=None):
    obj = finish(code + name)
    obj.parent = parent
    obj.location = at
    return obj


# --- dinosaurs: Body, Neck, Head, Tail and FL FR BL BR (+Foot) as in Wildlife.glb ---------------
def quad_leg(key, at, length, r, skin, parent, bend=0.):
    spike((0, 0, .04 * length), (0, bend, -length * .5), r * 1.35, r * .85, skin)
    egg(0, 0, -length * .12, r * 1.4, r * 1.6, length * .3, skin)
    upper = joint(key, at, parent)
    spike((0, 0, 0), (0, -bend, -length * .46), r * .85, r * .7, skin)
    egg(0, -bend + r * .25, -length * .47, r * 1.05, r * 1.3, length * .05, claw)
    joint(key + 'Foot', (0, bend, -length * .5), upper)


def hind_leg(key, at, length, r, skin, parent):
    egg(0, 0, -length * .14, r * 1.5, r * 2.1, length * .33, skin)
    spike((0, 0, -length * .1), (0, -length * .1, -length * .5), r * 1.1, r * .7, skin)
    upper = joint(key, at, parent)
    spike((0, 0, 0), (0, length * .08, -length * .43), r * .66, r * .46, skin)
    for toe in (-1, 0, 1):
        spike((0, length * .08, -length * .46), (toe * r * .9, length * .08 + r * 2.6, -length * .49), r * .36, r * .07, claw)
    egg(0, length * .09, -length * .47, r * .85, r * 1.1, length * .04, skin)
    joint(key + 'Foot', (0, -length * .1, -length * .5), upper)


def arm(key, at, length, r, skin, parent, plume=None):
    spike((0, 0, 0), (0, length * .25, -length * .5), r, r * .7, skin)
    if plume:
        for j in range(5):
            spike((0, -r * .3, -length * (.1 + j * .09)), (0, -length * (.35 + j * .05), -length * (.2 + j * .1)), r * .5, .004, plume)
    upper = joint(key, at, parent)
    spike((0, 0, 0), (0, length * .42, -length * .18), r * .7, r * .42, skin)
    for k in (-1, 1):
        spike((0, length * .42, -length * .18), (k * r * .5, length * .58, -length * .38), r * .26, r * .04, claw)
    joint(key + 'Foot', (0, length * .25, -length * .5), upper)


def tail(length, r, drop, skin, at, parent, stripes=None, tip=None):
    def pt(t):
        return (0, -length * t, -drop * sin(t * 1.6))
    for j in range(10):
        spike(pt(j / 10), pt((j + 1) / 10), r * (1 - j * .088), max(.02, r * (1 - (j + 1) * .088)), skin)
        if stripes and j % 2 == 0 and j < 8:
            p = pt(j / 10 + .05)
            egg(p[0], p[1], p[2] + r * (1 - j * .088) * .55, r * (1 - j * .088) * .7, length * .02, r * .25, stripes)
    if tip:
        tip(pt)
    return joint('Tail', at, parent)


def eyes(x, y, z, r):
    for s in (-1, 1):
        egg(s * x, y, z, r, r, r, eye)
        egg(s * (x + r * .5), y + r * .2, z, r * .5, r * .5, r * .5, dark)


def jaws(L, w, h, skin, teeth=0):
    egg(0, L * .45, 0, w, L * .55, h, skin)                     # skull
    spike((0, L * .5, -h * .1), (0, L * 1.02, -h * .25), w * .78, w * .45, skin)   # snout
    egg(0, L * .6, -h * .62, w * .8, L * .42, h * .3, belly)      # lower jaw
    for j in range(teeth):
        for s in (-1, 1):
            spike((s * w * .62, L * (.45 + j * .5 / max(teeth, 1)), -h * .35), (s * w * .6, L * (.45 + j * .5 / max(teeth, 1)), -h * .55), w * .06, .003, tooth)


def meta(key, title, biped, reach, amp, speed, diet, active, fact, hip, L, grazer=False):
    book['animals'][key] = [hip, L, grazer, False]
    book['dinos'][key] = dict(title=title, biped=biped, reach=reach, amp=amp, speed=speed, diet=diet, active=active, fact=fact)


rigs = []


def tyrannosaurus():
    global code
    code = 'Tyrannosaurus'
    skin, hip = bark, 3.9
    egg(0, 0, 0, .95, 2.4, 1.2, skin)
    egg(0, .3, -.55, .8, 1.9, .7, hide)
    for j in range(7):
        egg(0, 1.6 - j * .55, 1.05, .32, .22, .2, dark)
    body = joint('Body', (0, 0, hip))
    spike((0, 0, 0), (0, 1.1, .5), .82, .66, skin)
    neck = joint('Neck', (0, 1.95, .35), body)
    jaws(1.9, .55, .62, skin, teeth=7)
    eyes(.42, .55, .3, .09)
    for s in (-1, 1):
        spike((s * .38, .4, .42), (s * .4, .75, .62), .12, .02, skin)
    joint('Head', (0, 1.0, .45), neck)
    for s, k in [(-1, 'L'), (1, 'R')]:
        arm('F' + k, (s * .62, 1.55, -.55), .9, .13, skin, body)
    for s, k in [(-1, 'L'), (1, 'R')]:
        hind_leg('B' + k, (s * .78, -.25, -.3), 3.6, .34, skin, body)
    rigs.append(tail(6.4, .78, .5, skin, (0, -2.15, .1), body, stripes=dark))
    meta(code, 'Tyrannosaurus', True, .35, .55, 1.7, 'meat', 'dusk', 'Bites harder than any land animal that has lived.', hip, 4.8)


def deinonychus():
    global code
    code = 'Deinonychus'
    skin, hip = skins['Raptor'], 1.0
    egg(0, 0, 0, .25, .58, .3, skin)
    egg(0, .1, -.14, .2, .45, .16, belly)
    for j in range(6):
        spike((0, .4 - j * .16, .26), (0, .3 - j * .16, .42), .05, .005, feather)
    body = joint('Body', (0, 0, hip))
    spike((0, 0, 0), (0, .3, .32), .16, .12, skin)
    neck = joint('Neck', (0, .5, .12), body)
    jaws(.42, .13, .14, skin, teeth=4)
    eyes(.1, .14, .06, .03)
    for j in range(5):
        spike((0, .1 - j * .05, .12), (0, -.05 - j * .07, .28 - j * .02), .03, .004, feather)
    joint('Head', (0, .3, .32), neck)
    for s, k in [(-1, 'L'), (1, 'R')]:
        arm('F' + k, (s * .18, .35, -.12), .55, .05, skin, body, plume=feather)
    for s, k in [(-1, 'L'), (1, 'R')]:
        hind_leg('B' + k, (s * .2, -.05, -.06), .94, .09, skin, body)

    def fan(pt):
        p = pt(.9)
        for j in range(7):
            a = (j - 3) * .22
            spike(p, (p[0] + sin(a) * .28, p[1] - .4, p[2] + .02), .04, .005, feather)
    rigs.append(tail(1.7, .16, 0, skin, (0, -.52, .04), body, stripes=dark, tip=fan))
    meta(code, 'Deinonychus', True, .5, 1.0, 1.72, 'meat', 'night', 'Hunts in packs and holds prey with a sickle claw.', hip, .9)


def struthiomimus():
    global code
    code = 'Struthiomimus'
    skin, hip = skins['Strut'], 1.55
    egg(0, 0, 0, .32, .62, .42, skin)
    egg(0, 0, .2, .26, .5, .22, dark)
    body = joint('Body', (0, 0, hip))
    spike((0, 0, 0), (0, .55, .95), .14, .08, skin)
    neck = joint('Neck', (0, .55, .15), body)
    egg(0, .12, 0, .1, .17, .1, skin)
    spike((0, .2, -.02), (0, .42, -.08), .06, .01, claw)
    eyes(.08, .1, .04, .025)
    joint('Head', (0, .55, .95), neck)
    for s, k in [(-1, 'L'), (1, 'R')]:
        arm('F' + k, (s * .22, .4, -.15), .7, .05, skin, body)
    for s, k in [(-1, 'L'), (1, 'R')]:
        hind_leg('B' + k, (s * .22, -.05, -.1), 1.45, .12, skin, body)
    rigs.append(tail(1.9, .2, .05, skin, (0, -.58, .03), body))
    meta(code, 'Struthiomimus', True, .9, 1.0, 1.72, 'plants', 'day', 'An ostrich-shaped sprinter that bolts at the first fright.', hip, 1.2, True)


def parasaurolophus():
    global code
    code = 'Parasaurolophus'
    skin, hip = skins['Para'], 2.4
    egg(0, 0, 0, .75, 1.6, .9, skin)
    egg(0, .2, -.45, .6, 1.2, .45, belly)
    for j in range(8):
        egg(0, 1.2 - j * .35, .82, .1, .12, .12, crest)
    body = joint('Body', (0, 0, hip))
    spike((0, 0, 0), (0, .7, .65), .4, .28, skin)
    neck = joint('Neck', (0, 1.4, .3), body)
    egg(0, .35, 0, .26, .42, .28, skin)
    spike((0, .55, -.05), (0, .95, -.2), .2, .16, skin)
    egg(0, .98, -.22, .2, .1, .08, dark)
    spike((0, .45, .22), (0, -.9, .78), .1, .07, crest)
    eyes(.2, .4, .1, .05)
    joint('Head', (0, .7, .65), neck)
    for s, k in [(-1, 'L'), (1, 'R')]:
        arm('F' + k, (s * .55, .95, -.45), 1.5, .12, skin, body)
    for s, k in [(-1, 'L'), (1, 'R')]:
        hind_leg('B' + k, (s * .62, -.25, -.2), 2.2, .25, skin, body)
    rigs.append(tail(3.8, .5, .3, skin, (0, -1.5, .1), body, stripes=dark))
    meta(code, 'Parasaurolophus', True, .8, .8, 1.3, 'plants', 'day', 'Calls through a hollow crest that runs back from its head.', hip, 2.8, True)


def triceratops():
    global code
    code = 'Triceratops'
    skin, hip = skins['Tri'], 2.25
    egg(0, 0, 0, 1.05, 2.0, 1.05, skin)
    egg(0, 0, -.5, .85, 1.6, .5, belly)
    body = joint('Body', (0, 0, hip))
    spike((0, 0, 0), (0, .55, .05), .72, .62, skin)
    neck = joint('Neck', (0, 1.85, .15), body)
    egg(0, .45, 0, .52, .7, .5, skin)
    spike((0, .8, -.15), (0, 1.35, -.4), .32, .1, skin)
    spike((0, 1.25, -.35), (0, 1.5, -.5), .12, .02, claw)            # beak
    for s in (-1, 1):
        spike((s * .25, .55, .35), (s * .32, 1.55, .85), .12, .015, tooth)
    spike((0, 1.0, .1), (0, 1.25, .45), .1, .015, tooth)
    rows = [(1.15 * cos(a), -.15, .2 + 1.15 * sin(a)) for a in [i * pi / 10 for i in range(11)]]
    inner = [(.45 * cos(a), .25, .15 + .45 * sin(a)) for a in [i * pi / 10 for i in range(11)]]
    for a, b, c, d in zip(rows, rows[1:], inner, inner[1:]):
        panel([c, d, b, a], frill)
        panel([a, b, d, c], frill)
    for p in rows[::2]:
        egg(*p, .09, .09, .09, dark)
    eyes(.4, .55, .22, .06)
    joint('Head', (0, .55, .05), neck)
    for s, k in [(-1, 'L'), (1, 'R')]:
        quad_leg('F' + k, (s * .72, 1.25, -.2), 2.0, .22, skin, body, .12)
    for s, k in [(-1, 'L'), (1, 'R')]:
        quad_leg('B' + k, (s * .8, -1.2, 0), 2.25, .26, skin, body, -.15)
    rigs.append(tail(2.7, .55, .6, skin, (0, -1.9, .05), body))
    meta(code, 'Triceratops', False, .35, .55, 1.1, 'plants', 'day', 'Three horns and a bony frill, grazing low ferns in herds.', hip, 4.0)


def stegosaurus():
    global code
    code = 'Stegosaurus'
    skin, hip = skins['Stego'], 2.3
    egg(0, 0, .25, .85, 1.9, 1.1, skin)
    egg(0, 0, -.3, .7, 1.5, .5, belly)
    for j in range(9):
        t = (j - 4) / 4.6
        for s in (-1, 1):
            y = -t * 1.7 + (.12 if s > 0 else -.12)
            z = 1.2 - t * t * .6
            hgt = .55 + .45 * (1 - t * t)
            x = s * .14
            panel([(x, y - .28, z), (x, y + .28, z), (x * 1.6, y + .05, z + hgt), (x * 1.6, y - .1, z + hgt * .92)], plate)
            panel([(x, y + .28, z), (x, y - .28, z), (x * 1.6, y - .1, z + hgt * .92), (x * 1.6, y + .05, z + hgt)], plate)
    body = joint('Body', (0, 0, hip))
    spike((0, 0, 0), (0, .6, -.45), .45, .3, skin)
    neck = joint('Neck', (0, 1.7, -.2), body)
    egg(0, .25, 0, .2, .38, .2, skin)
    spike((0, .45, -.05), (0, .65, -.12), .14, .06, claw)
    eyes(.15, .25, .06, .04)
    joint('Head', (0, .6, -.45), neck)
    for s, k in [(-1, 'L'), (1, 'R')]:
        quad_leg('F' + k, (s * .6, 1.2, -.85), 1.45, .18, skin, body, .1)
    for s, k in [(-1, 'L'), (1, 'R')]:
        quad_leg('B' + k, (s * .7, -.9, 0), 2.3, .27, skin, body, -.15)

    def spikes(pt):
        p = pt(.85)
        for s in (-1, 1):
            for j in (0, 1):
                spike((p[0], p[1] + j * .35, p[2] + .1), (s * .75, p[1] + j * .35 - .45, p[2] + .55), .07, .01, tooth)
    rigs.append(tail(2.8, .55, .3, skin, (0, -1.8, .2), body, tip=spikes))
    meta(code, 'Stegosaurus', False, .3, .55, 1.0, 'plants', 'day', 'Two rows of tall plates and a spiked tail called a thagomizer.', hip, 3.8)


def ankylosaurus():
    global code
    code = 'Ankylosaurus'
    skin, hip = skins['Ankylo'], 1.45
    egg(0, 0, .1, 1.25, 1.8, .72, skin)
    for j in range(6):
        for i in range(-3, 4):
            egg(i * .32, 1.3 - j * .5, .68 - abs(i) * .1 - abs(j - 2.5) * .03, .1, .1, .08, hide)
    for s in (-1, 1):
        for j in range(5):
            spike((s * 1.1, 1.1 - j * .55, .05), (s * 1.45, 1.0 - j * .55, -.05), .1, .01, tooth)
    body = joint('Body', (0, 0, hip))
    spike((0, 0, 0), (0, .45, -.1), .55, .48, skin)
    neck = joint('Neck', (0, 1.75, -.05), body)
    egg(0, .35, 0, .48, .45, .3, skin)
    for s in (-1, 1):
        spike((s * .4, .1, .15), (s * .6, -.15, .25), .09, .01, tooth)
    eyes(.38, .42, .12, .045)
    joint('Head', (0, .45, -.1), neck)
    for s, k in [(-1, 'L'), (1, 'R')]:
        quad_leg('F' + k, (s * .92, 1.1, -.1), 1.35, .22, skin, body, .08)
    for s, k in [(-1, 'L'), (1, 'R')]:
        quad_leg('B' + k, (s * .98, -1.0, 0), 1.45, .25, skin, body, -.08)

    def club(pt):
        p = pt(1.0)
        egg(p[0], p[1] - .1, p[2], .42, .32, .25, hide)
    rigs.append(tail(2.7, .38, 0, skin, (0, -1.7, .05), body, tip=club))
    meta(code, 'Ankylosaurus', False, .25, .45, .8, 'plants', 'day', 'Armour from snout to tail, finished with a bony club.', hip, 3.5)


def brachiosaurus():
    global code
    code = 'Brachiosaurus'
    skin, hip = skins['Brachio'], 3.6
    egg(0, 0, .2, 1.4, 2.6, 1.6, skin)
    egg(0, 1.2, 1.0, 1.25, 1.6, 1.3, skin)
    egg(0, 0, -.6, 1.1, 2.0, .8, belly)
    body = joint('Body', (0, 0, hip))
    pts = [(0, 0, 0), (0, .9, 1.9), (0, 1.9, 4.1), (0, 2.8, 6.2), (0, 3.3, 7.0)]
    radii = [.75, .62, .48, .36, .3]
    for a, b, ra, rb in zip(pts, pts[1:], radii, radii[1:]):
        spike(a, b, ra, rb, skin)
    for j in range(4):
        egg(0, .7 + j * .65, 1.5 + j * 1.4 + .3, .08, .25, .2, dark)
    neck = joint('Neck', (0, 2.3, 1.6), body)
    egg(0, .35, 0, .3, .55, .3, skin)
    egg(0, .05, .3, .24, .3, .22, skin)
    spike((0, .65, -.08), (0, .9, -.14), .2, .14, skin)
    eyes(.24, .25, .14, .05)
    joint('Head', (0, 3.3, 7.0), neck)
    for s, k in [(-1, 'L'), (1, 'R')]:
        quad_leg('F' + k, (s * .95, 1.55, 1.1), 4.7, .36, skin, body, .1)
    for s, k in [(-1, 'L'), (1, 'R')]:
        quad_leg('B' + k, (s * 1.0, -1.45, 0), 3.6, .38, skin, body, -.1)
    rigs.append(tail(6.0, .82, 1.1, skin, (0, -2.4, .3), body))
    meta(code, 'Brachiosaurus', False, .18, .5, 1.0, 'plants', 'day', 'Browses treetops twelve metres up on front legs longer than its back.', hip, 5.0, True)


def pteranodon():
    """Bird rig: Body, Head, WingL/R, TipL/R, FootL/R (as the Wildlife birds)."""
    global code
    code = 'Pteranodon'
    skin, L = skins['Ptero'], 1.8
    wing = 3.0
    egg(0, 0, 0, .16, .45, .17, skin)
    hip = .5
    body = joint('Body', (0, 0, hip))
    spike((0, 0, 0), (0, .95, -.08), .09, .01, claw)
    spike((0, .02, .06), (0, -.75, .2), .07, .01, crest)
    egg(0, 0, .02, .1, .16, .1, skin)
    eyes(.07, .07, .05, .02)
    joint('Head', (0, .45, .14), body)
    for s, side in [(-1, 'L'), (1, 'R')]:
        spike((0, 0, 0), (0, -.05, -.35), .03, .02, claw)
        joint('Foot' + side, (s * .1, -.25, -.1), body)
        panel([(0, .25, 0), (s * wing * .45, .12, 0), (s * wing * .45, -.3, -.02), (0, -.35, 0)], skin)
        panel([(0, -.35, 0), (s * wing * .45, -.3, -.02), (s * wing * .45, .12, 0), (0, .25, 0)], skin)
        spike((0, .25, 0), (s * wing * .45, .14, .02), .04, .03, skin)
        root = joint('Wing' + side, (s * .14, 0, .06), body)
        panel([(0, .14, 0), (s * wing * .55, .05, 0), (0, -.3, -.02)], skin)
        panel([(0, -.3, -.02), (s * wing * .55, .05, 0), (0, .14, 0)], skin)
        spike((0, .14, 0), (s * wing * .55, .05, 0), .03, .005, skin)
        joint('Tip' + side, (s * wing * .45, 0, 0), root)
    rigs.append(body)
    book['animals'][code] = [hip, L, False, False, 'bird']
    book['dinos'][code] = dict(title='Pteranodon', biped=False, reach=1, amp=1, speed=6, diet='fish', active='day',
                               fact='A toothless flier with a seven-metre wingspan and a swept-back crest.')


for build in [tyrannosaurus, deinonychus, struthiomimus, parasaurolophus, triceratops, stegosaurus, ankylosaurus, brachiosaurus, pteranodon]:
    build()
code = ''
bodies = [o for o in scene.objects if o.name.endswith('Body') and o.parent is None]


# --- safari truck -------------------------------------------------------------------------------
def truck():
    box(0, 0, .78, 2.0, 4.9, .4, dark)
    box(0, -.2, 1.18, 2.24, 4.7, .72, teal, .06)
    box(0, 1.72, 1.52, 2.05, 1.45, .5, cream, .08)
    box(0, 2.47, 1.22, 1.78, .1, .62, dark)
    for s in (-1, 1):
        disk_y(s * .68, 2.53, 1.34, .14, white)
        box(s * 1.1, 1.75, 1.2, .2, 1.3, .5, teal, .05)
        box(s * 1.1, -1.65, 1.2, .2, 1.3, .5, teal, .05)
        box(s * 1.13, -.2, 1.55, .05, 4.5, .08, cream)
        box(s * .98, .82, 2.05, .07, .07, 1.0, cage)
    box(0, 2.6, .95, 2.1, .22, .26, dark)
    box(0, .84, 2.05, 1.9, .06, .9, glass)
    box(0, .84, 2.52, 1.98, .08, .08, cage)
    box(0, -.75, 1.56, 2.0, 3.0, .08, plank)
    for y in (.25, -.65, -1.55):
        box(0, y, 1.85, 1.86, .5, .16, seat, .04)
        box(0, y - .26, 2.15, 1.86, .1, .5, seat, .04)
    for y in (.82, -.2, -1.2, -2.2):
        for s in (-1, 1):
            rod((s * 1.04, y, 1.52), (s * 1.04, y, 2.9), .045, cage)
        rod((-1.04, y, 2.9), (1.04, y, 2.9), .045, cage)
    for s in (-1, 1):
        rod((s * 1.04, .82, 2.9), (s * 1.04, -2.2, 2.9), .045, cage)
    box(0, -.7, 2.98, 2.2, 3.3, .07, canvas, .03)
    for x in (-.6, -.2, .2, .6):
        disk_y(x, .85, 3.0, .09, white)
    rod((-.8, .85, 2.98), (.8, .85, 2.98), .04, dark)
    spare = [(.42 * cos(i * tau / 12), -2.62, 1.45 + .42 * sin(i * tau / 12)) for i in range(12)]
    loft([[(p[0], p[1] - .02, p[2]) for p in spare], [(p[0], p[1] - .3, p[2]) for p in spare]], tire)
    rod((.9, 1.55, 1.6), (.9, 1.6, 2.6), .06, dark)        # snorkel
    box(0, -2.58, .95, 2.1, .2, .24, dark)
    for s in (-1, 1):
        box(s * .85, -2.62, 1.25, .2, .05, .14, red)


def disk_y(x, y, z, r, c, n=12):
    loft([[(x + r * cos(i * tau / n), y, z + r * sin(i * tau / n)) for i in range(n)],
          [(x + r * cos(i * tau / n), y + .05, z + r * sin(i * tau / n)) for i in range(n)]], c)


truck()
truck_obj = finish('SafariTruck')


def wheel():
    n = 14
    for x0, x1, r, c in [(-.19, .19, .5, tire), (-.2, .2, .27, rim)]:
        loft([[(x, r * cos(i * tau / n), r * sin(i * tau / n)) for i in range(n)] for x in (x0, x1)], c)


wheel()
wheel_obj = finish('SafariWheel')
book['truck'] = dict(wheels=[[s * 1.05, .5, -y] for y in (1.6, -1.55) for s in (-1, 1)], seat=[0, 2.6, 0.25], radius=.5)


# --- plant and rock templates (instanced by the game) ------------------------------------------
def cycad():
    spike((0, 0, 0), (0, 0, 1.1), .32, .26, trunk)
    for i in range(10):
        a = i * tau / 10
        spike((0, 0, 1.1), (1.5 * cos(a), 1.5 * sin(a), 1.6 + .2 * sin(a * 3)), .16, .02, frond)


def tree_fern():
    spike((0, 0, 0), (.1, 0, 4.2), .2, .15, trunk)
    for i in range(9):
        a = i * tau / 9
        link_pts = [(.1, 0, 4.2), (1.3 * cos(a), 1.3 * sin(a), 4.9), (2.4 * cos(a), 2.4 * sin(a), 4.2)]
        for p, q in zip(link_pts, link_pts[1:]):
            spike(p, q, .22, .08, fern)


def araucaria():
    spike((0, 0, 0), (0, 0, 15), .45, .15, trunk)
    for j in range(7):
        z = 7 + j * 1.25
        r = 3.2 - j * .38
        for i in range(6):
            a = i * tau / 6 + j * .4
            spike((0, 0, z), (r * cos(a), r * sin(a), z - .4), .32, .12, needle)
    egg(0, 0, 15.2, .9, .9, 1.1, needle)


def palm():
    pts = [(0, 0, 0), (.3, 0, 3), (.8, 0, 6), (1.3, 0, 8.2)]
    for p, q in zip(pts, pts[1:]):
        spike(p, q, .22, .18, trunk)
    for i in range(8):
        a = i * tau / 8
        spike((1.3, 0, 8.2), (1.3 + 3 * cos(a), 3 * sin(a), 7.2), .3, .03, leaf)


def horsetail():
    for i in range(9):
        a, r = i * 2.4, .25 + .1 * (i % 3)
        spike((r * cos(a), r * sin(a), 0), (r * 1.4 * cos(a), r * 1.4 * sin(a), 1.4 + .4 * (i % 2)), .06, .02, frond)


def fern_clump():
    for i in range(8):
        a = i * tau / 8
        spike((0, 0, .05), (.9 * cos(a), .9 * sin(a), .55), .14, .02, fern)


def boulder():
    egg(0, 0, .5, 1.3, 1.0, .9, rock, 7)
    egg(.6, .3, .3, .7, .6, .5, rock, 6)


for key, maker in [('Cycad', cycad), ('TreeFern', tree_fern), ('Araucaria', araucaria), ('IslandPalm', palm), ('Horsetail', horsetail),
                   ('GroundFern', fern_clump), ('Boulder', boulder)]:
    maker()
    finish(key)
templates_out = ['SafariTruck', 'SafariWheel', 'Cycad', 'TreeFern', 'Araucaria', 'IslandPalm', 'Horsetail', 'GroundFern', 'Boulder']

# --- the island ---------------------------------------------------------------------------------
xs, zs, H, road, road_h = S.grid()
inland = -S.sdf(*np.meshgrid(xs, zs))
vr = np.hypot(*np.meshgrid(xs - S.VOLCANO[0], zs - S.VOLCANO[1]))


def hgt(x, z):
    return float(S.height(H, x, z))


def zone_mat(i, j, tri_h, slope):
    x, z = xs[i], zs[j]
    hmax, hmin = max(tri_h), min(tri_h)
    if hmax < S.LEVEL - .2:
        return wetsand
    if hmin < S.LEVEL + .9 or inland[j, i] < 14:
        return sand
    if vr[j, i] < 46 and hmax > 50:
        return sulphur if vr[j, i] < 30 else ash
    if hmax > 62:
        return ash if slope > .4 else rock
    if slope > 1.0:
        return rock
    if slope > .5:
        return fern
    for name, ((cx, cz), (rx, rz), fenced, _) in S.RANGES.items():
        if ((x - cx) / rx) ** 2 + ((z - cz) / rz) ** 2 < 1.1 and not fenced:
            return meadow
    n = sin(x * .031) * cos(z * .027) + .5 * sin((x + z) * .05)
    return jungle if n > .55 else fern if n > -.2 else grass


CH = 32
chunks = []
for cj in range(0, S.NZ - 1, CH):
    for ci in range(0, S.NX - 1, CH):
        any_face = False
        for j in range(cj, min(cj + CH, S.NZ - 1)):
            for i in range(ci, min(ci + CH, S.NX - 1)):
                a, b, c, d = H[j, i], H[j, i + 1], H[j + 1, i], H[j + 1, i + 1]
                if max(a, b, c, d) < S.LEVEL - 13.5:
                    continue
                pa, pb, pc, pd = [(xs[ii], -zs[jj], H[jj, ii]) for ii, jj in [(i, j), (i + 1, j), (i, j + 1), (i + 1, j + 1)]]
                for tri in ((pa, pb, pd), (pa, pd, pc)):
                    hs = [p[2] for p in tri]
                    slope = (max(hs) - min(hs)) / S.STEP
                    put(list(tri), [(0, 1, 2)], zone_mat(i, j, hs, slope))
                any_face = True
        if any_face:
            chunks.append(finish('Terrain_%d_%d' % (ci // CH, cj // CH)))

# The safari road: a 7 m ribbon on the smoothed road heights.
n = len(road)
rows = []
for k in range(n):
    p, q = road[(k - 1) % n], road[(k + 1) % n]
    t = q - p
    t = t / max(np.linalg.norm(t), 1e-6)
    nrm = np.array([-t[1], t[0]])
    y = road_h[k] + .09
    rows.append([(road[k][0] + nrm[0] * s * 3.5, -(road[k][1] + nrm[1] * s * 3.5), y) for s in (-1, 1)])
for k in range(n):
    a, b = rows[k], rows[(k + 1) % n]
    panel([a[0], a[1], b[1], b[0]], trail)
road_obj = finish('SafariRoad')
book['route'] = [[round(float(p[0]), 2), round(float(y), 2), round(float(p[1]), 2)] for p, y in zip(road, road_h)]
for name, key_index in S.STOPS.items():
    kp = np.array(S.ROUTE_KEYS[key_index], float)
    book['stops'][name] = int(np.argmin(np.linalg.norm(road - kp, axis=1)))

# Electric fences round the predator paddocks: 7 m posts every ~6 m, five live wires.
for name, ((cx, cz), (rx, rz), fenced, residents) in S.RANGES.items():
    book['ranges'][name] = dict(center=[cx, hgt(cx, cz), cz], radii=[rx, rz], fenced=fenced, residents=[list(r) for r in residents])
    if not fenced:
        continue
    count = int(2 * pi * max(rx, rz) / 6)
    posts = [(cx + rx * cos(k * tau / count), cz + rz * sin(k * tau / count)) for k in range(count)]
    for k, (x, z) in enumerate(posts):
        y = hgt(x, z)
        rod((x, -z, y - .3), (x, -z, y + 7.2), .16, steel, 6)
        rod((x, -z, y + 7.2), (x, -z, y + 7.5), .2, hazard, 6)
        if k % 4 == 0:
            ox, oz = (x - cx) * .02, (z - cz) * .02
            panel([(x + ox - .4, -(z + oz), y + 2.2), (x + ox + .4, -(z + oz), y + 2.2), (x + ox + .4, -(z + oz), y + 2.9), (x + ox - .4, -(z + oz), y + 2.9)], hazard)
        x2, z2 = posts[(k + 1) % count]
        y2 = hgt(x2, z2)
        for w in range(5):
            rod((x, -z, y + 1.2 + w * 1.4), (x2, -z2, y2 + 1.2 + w * 1.4), .025, wire, 4)
        book['fences'].append([round(x, 2), round(z, 2), round(x2, 2), round(z2, 2)])
fence_obj = finish('ElectricFences')


def pad(key):
    x, z = S.PLACES[key] if key in S.PLACES else key
    return x, z, hgt(x, z)


def lodge(x, z, y):
    """Fossil Fuel Lodge: fieldstone base, timber frame, two green roofs, a deep veranda."""
    Y = -z
    box(x, Y, y + .6, 30, 16, 1.2, stone, .1)
    box(x, Y, y + 3.6, 26, 12, 5, plank, .05)
    for i in range(-6, 7):
        rod((x + i * 2.2, Y - 7.5, y + 1.2), (x + i * 2.2, Y - 7.5, y + 6.3), .22, timber)
    box(x, Y - 6.1, y + 3.3, 24, .12, 3.4, glass)
    box(x, Y - 7.5, y + 1.3, 30, 3.4, .2, plank)
    for k, (w, d, h0, rise) in enumerate([(32, 18, 6.3, 4.5), (14, 9, 10.6, 3)]):
        loft([[(x - w / 2, Y - d / 2, y + h0), (x + w / 2, Y - d / 2, y + h0), (x + w / 2, Y + d / 2, y + h0), (x - w / 2, Y + d / 2, y + h0)],
              [(x - w / 2 + .5, Y, y + h0 + rise), (x + w / 2 - .5, Y, y + h0 + rise), (x + w / 2 - .5, Y + .01, y + h0 + rise), (x - w / 2 + .5, Y + .01, y + h0 + rise)]], roofing)
        if k == 1:
            box(x, Y, y + 8.5, 12, 7, 4.2, plank, .05)
    for s in (-1, 1):
        rod((x + s * 7, Y + 2, y + 6), (x + s * 7, Y + 2, y + 14.5), .5, stone)
    for i in range(7):
        disk(x - 9 + i * 3, Y - 7.8, y + 5.6, .2, .35, glow)


def disk(x, y, z, r, h, c, n=12):
    rod((x, y, z), (x, y, z + h), r, c, n)


def garage(x, z, y):
    """Tar Pit Garage: open shed for the safari trucks, fuel pump and tyre stack."""
    Y = -z
    box(x, Y, y + .15, 26, 15, .3, stone)
    for i in range(-3, 4):
        for s in (-1, 1):
            rod((x + i * 4, Y + s * 6.8, y + .3), (x + i * 4, Y + s * 6.8, y + 6), .18, steel)
    loft([[(x - 13.5, Y - 7.5, y + 6), (x + 13.5, Y - 7.5, y + 6), (x + 13.5, Y + 7.5, y + 7.6), (x - 13.5, Y + 7.5, y + 7.6)],
          [(x - 13.5, Y - 7.5, y + 6.3), (x + 13.5, Y - 7.5, y + 6.3), (x + 13.5, Y + 7.5, y + 7.9), (x - 13.5, Y + 7.5, y + 7.9)]], cage)
    box(x + 11, Y - 5.5, y + 1.2, .8, .6, 1.8, teal)
    for k in range(4):
        disk(x - 11, Y + 5 - k * .1, y + .3 + k * .38, .5, .36, tire)


def station(x, z, y):
    """Field station: cabin on stilts, radio mast, map board and crates."""
    Y = -z
    for s in (-1, 1):
        for t in (-1, 1):
            rod((x + s * 4, Y + t * 3, y), (x + s * 4, Y + t * 3, y + 1.4), .16, timber)
    box(x, Y, y + 1.5, 9, 7, .25, plank)
    box(x, Y, y + 3.2, 8, 6, 3.2, plank, .05)
    box(x, Y - 3.05, y + 3.3, 4, .1, 1.4, glass)
    loft([[(x - 4.8, Y - 3.8, y + 4.8), (x + 4.8, Y - 3.8, y + 4.8), (x + 4.8, Y + 3.8, y + 4.8), (x - 4.8, Y + 3.8, y + 4.8)],
          [(x - 4.6, Y, y + 6.6), (x + 4.6, Y, y + 6.6), (x + 4.6, Y + .01, y + 6.6), (x - 4.6, Y + .01, y + 6.6)]], roofing)
    rod((x + 3.5, Y + 2.5, y + 4.8), (x + 3.5, Y + 2.5, y + 14), .08, steel)
    rod((x + 2.5, Y + 2.5, y + 13), (x + 4.5, Y + 2.5, y + 13), .05, steel)
    box(x - 2, Y - 5.5, y + 1.4, 3.2, .15, 2, cream)
    box(x - 2, Y - 5.45, y + 1.4, 2.9, .08, 1.7, meadow)
    for k in range(3):
        box(x + 4 + k * .9, Y - 4.5, y + .4, .8, .8, .8, timber, .02)


def dock(gx, gz):
    y = .9
    for k in range(13):
        zz = gz - 4 - k * 4.5
        box(gx, -zz, y, 4, 4.4, .25, plank, .02)
        for s in (-1, 1):
            rod((gx + s * 1.9, -zz, -6), (gx + s * 1.9, -zz, y + .9), .18, timber)
    box(gx + 5, -(gz - 58), 2.5, 6, 6, 3.4, plank, .05)


def tower(x, z, y):
    """Observation tower: four timber legs, X braces, switchback stairs, a roofed deck at 22 m."""
    Y = -z
    top = 22.0
    for s in (-1, 1):
        for t in (-1, 1):
            rod((x + s * 2.6, Y + t * 2.6, y - .4), (x + s * 2.2, Y + t * 2.2, y + top + 3.2), .22, timber)
    for k in range(5):
        z0, z1 = y + k * 4.4, y + (k + 1) * 4.4
        for (ax, ay), (bx, by) in [((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))]:
            rod((x + ax * 2.5, Y + ay * 2.5, z0), (x + bx * 2.5, Y + by * 2.5, z1), .07, timber)
            rod((x + bx * 2.5, Y + by * 2.5, z0), (x + ax * 2.5, Y + ay * 2.5, z1), .07, timber)
        d = 1 if k % 2 == 0 else -1
        for st in range(10):
            sx = x + d * (-2.2 + st * .48)
            box(sx, Y - 3.4, z0 + st * .44 + .2, .5, 1.1, .08, plank)
        box(x + d * 2.6, Y - 3.4, z1 + .1, 1.0, 1.1, .1, plank)
        rod((x - 2.4, Y - 3.95, z0 + .9), (x + 2.4, Y - 3.95, z1 + .9), .04, timber)
    box(x, Y, y + top, 7, 7, .3, plank)
    for (ax, ay), (bx, by) in [((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))]:
        rod((x + ax * 3.4, Y + ay * 3.4, y + top + 1.1), (x + bx * 3.4, Y + by * 3.4, y + top + 1.1), .06, timber)
    loft([[(x - 4, Y - 4, y + top + 3.2), (x + 4, Y - 4, y + top + 3.2), (x + 4, Y + 4, y + top + 3.2), (x - 4, Y + 4, y + top + 3.2)],
          [(x - .2, Y - .2, y + top + 5.6), (x + .2, Y - .2, y + top + 5.6), (x + .2, Y + .2, y + top + 5.6), (x - .2, Y + .2, y + top + 5.6)]], roofing)
    rod((x + 3, Y - 3, y + top + .2), (x + 3.4, Y - 3.6, y + top + 1.5), .1, steel)
    return top


def nest(x, z, y):
    Y = -z
    loft([[(x + r * cos(i * tau / 14), Y + r * sin(i * tau / 14), y + h) for i in range(14)] for r, h in [(1.6, 0), (1.5, .35), (1.0, .4), (.8, .15)]], straw)
    for k in range(6):
        a = k * tau / 6
        egg(x + .55 * cos(a), Y + .55 * sin(a), y + .45, .2, .2, .28, egg_c, 8)


def footprint(x, z, y, a):
    Y = -z
    for k in (-1, 0, 1):
        d = Vector((sin(a + k * .45), cos(a + k * .45), 0))
        p = Vector((x, Y, y + .05))
        panel([p + d * .2 + Vector((.12, 0, 0)), p + d * 1.0, p + d * .2 - Vector((.12, 0, 0))], dark)
    egg(x, Y, y + .02, .4, .5, .03, dark)


def blind(x, z, y):
    Y = -z
    box(x, Y, y + 1.4, 5, 4, 2.8, plank, .05)
    box(x, Y + 2.02, y + 1.8, 3.6, .08, .5, dark)
    loft([[(x - 2.8, Y - 2.3, y + 2.8), (x + 2.8, Y - 2.3, y + 2.8), (x + 2.8, Y + 2.3, y + 3.2), (x - 2.8, Y + 2.3, y + 3.2)],
          [(x - 2.8, Y - 2.3, y + 3.0), (x + 2.8, Y - 2.3, y + 3.0), (x + 2.8, Y + 2.3, y + 3.4), (x - 2.8, Y + 2.3, y + 3.4)]], roofing)


def gate_arch(x, z, y):
    Y = -z
    for s in (-1, 1):
        rod((x + s * 5, Y, y), (x + s * 5, Y, y + 7.5), .55, timber, 8)
        disk(x + s * 5, Y, y, .9, .8, stone)
    box(x, Y, y + 7.6, 12.5, 1.0, 1.4, plank, .05)
    spike((x - 6, Y, y + 8.5), (x + 6, Y, y + 8.5), .25, .25, timber)


def signpost(x, z, y):
    Y = -z
    rod((x, Y, y), (x, Y, y + 2.6), .1, timber)
    box(x, Y, y + 2.4, 2.4, .12, .8, plank, .02)


lx, lz, ly = pad('lodge')
lodge(lx, lz, ly)
book['places']['lodge'] = [lx, ly, lz]
gx, gz, gy = pad('depot')
garage(gx, gz, gy)
book['places']['depot'] = [gx, gy, gz]
sx, sz, sy = pad('station')
station(sx, sz, sy)
book['places']['station'] = [sx, sy, sz]
ax, az, ay = pad('gate')
gate_arch(ax, az + 16, hgt(ax, az + 16))
book['places']['gate'] = [ax, ay, az]
dock(*S.PLACES['gate'])
book['places']['dock'] = [S.PLACES['dock'][0], .9, S.PLACES['dock'][1]]
vx, vz = S.VOLCANO
crater = min(hgt(vx + dx, vz + dz) for dx in range(-20, 21, 5) for dz in range(-20, 21, 5))
disk(vx, -vz, crater + .25, 15, .2, water, 20)
book['places']['springs'] = [vx, crater + .45, vz]
for name, (x, z) in S.TOWERS.items():
    y = hgt(x, z)
    top = tower(x, z, y)
    book['towers'][name] = [x, round(y, 2), z, round(y + top + .15, 2)]
for x, z in S.NESTS:
    y = hgt(x, z)
    nest(x, z, y)
    book['nests'].append([x, round(y, 2), z])
for k, (x, z) in enumerate(S.TRACKS):
    nx_, nz_ = S.TRACKS[min(k + 1, len(S.TRACKS) - 1)]
    a = math.atan2(nx_ - x, -(nz_ - z)) if k + 1 < len(S.TRACKS) else 0
    for step in (-1.6, 1.6):
        footprint(x + step * sin(a), z - step * cos(a), hgt(x, z), a)
    book['tracks'].append([x, round(hgt(x, z), 2), z])
bx, bz = S.BLIND
blind(bx, bz, hgt(bx, bz))
book['blind'] = [bx, round(hgt(bx, bz), 2), bz]
for name, stop_i in book["stops"].items():
    px, py, pz = book["route"][stop_i]
    signpost(px + 6, pz, hgt(px + 6, pz))
buildings = finish('ParkBuildings')

# --- plants and rocks: placements for the game (key, x, z, scale, y, angle) ---------------------
road_pts = road
keep_out = [(S.PLACES[k], r) for k, r in [('lodge', 30), ('depot', 22), ('station', 16), ('gate', 16)]]
keep_out += [(p, 12) for p in S.TOWERS.values()] + [(p, 6) for p in S.NESTS] + [(S.BLIND, 8)]
tall_clear = list(S.TOWERS.values())
attempts = 0
while len(book['lots']) < 4200 and attempts < 60000:
    attempts += 1
    x, z = R(S.X0 + 20, -S.X0 - 20), R(S.Z0 + 20, -S.Z0 - 20)
    s_in = -float(S.sdf(x, z))
    if s_in < 4:
        continue
    if np.min(np.hypot(road_pts[:, 0] - x, road_pts[:, 1] - z)) < 9:
        continue
    if any(math.hypot(x - p[0], z - p[1]) < r for p, r in keep_out):
        continue
    y = hgt(x, z)
    vrr = math.hypot(x - S.VOLCANO[0], z - S.VOLCANO[1])
    if vrr < 60 and y > 50:
        continue
    in_range = None
    for name, ((cx, cz), (rx, rz), fenced, _) in S.RANGES.items():
        k = ((x - cx) / rx) ** 2 + ((z - cz) / rz) ** 2
        if k < 1.15:
            in_range = (name, fenced)
    if in_range and random.random() < (.85 if not in_range[1] else .6):
        continue                                              # grassland and open paddock floor
    if s_in < 30:
        key = random.choice(['IslandPalm', 'IslandPalm', 'GroundFern', 'Boulder'])
    elif y > 40:
        key = random.choice(['Araucaria', 'Boulder', 'Boulder', 'GroundFern'])
    else:
        nse = sin(x * .031) * cos(z * .027) + .5 * sin((x + z) * .05)
        pool = ['TreeFern', 'Cycad', 'Horsetail', 'GroundFern', 'Araucaria'] if nse > -.2 else ['Cycad', 'GroundFern', 'Araucaria', 'Boulder', 'Horsetail']
        key = random.choice(pool)
    if key == 'Araucaria' and min(math.hypot(x - p[0], z - p[1]) for p in tall_clear) < 45:
        key = 'Cycad'                                         # keep the tower decks above the canopy
    size = R(.6, 1.05) if key == 'Araucaria' else R(.75, 1.35)
    book['lots'].append([key, round(x, 1), round(z, 1), round(size, 2), round(y - .05, 2), round(R(0, tau), 2)])

book['grid'] = dict(x0=S.X0, z0=S.Z0, step=S.STEP, nx=S.NX, nz=S.NZ, h=[round(float(v), 2) for v in H.ravel()])
book['origin'] = list(S.ORIGIN)
book['level'] = S.LEVEL

# --- export --------------------------------------------------------------------------------------
for o in scene.objects:
    if o.type == 'MESH':
        while o.data.color_attributes:
            o.data.color_attributes.remove(o.data.color_attributes[0])


def export(path, objs):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
        for c in o.children_recursive:
            c.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(path), export_format='GLB', export_yup=True, use_selection=True,
                              export_vertex_color='NONE', export_animations=False)


dino_objs = bodies + [scene.objects[k] for k in templates_out]
island_objs = chunks + [road_obj, fence_obj, buildings]
export(folder / 'Dinosaurs.glb', dino_objs)
export(folder / 'Prehistoric.glb', island_objs)
(folder / 'Prehistoric.json').write_text(json.dumps(book, separators=(',', ':')))
print('dinosaurs', len(bodies), 'lots', len(book['lots']), 'fence segments', len(book['fences']), 'route', len(book['route']))

# Linked placements for editing; lay the herd out beside the island.
for i, b in enumerate(bodies):
    b.location = (-900 + (i % 5) * 18, 700 + (i // 5) * 20, 0)
for k, key in enumerate(templates_out):
    scene.objects[key].location = (-900 + k * 10, 650, 0)
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(source / 'Prehistoric.blend'), compress=True)

if '--no-render' in sys.argv:
    raise SystemExit
# --- preview renders -----------------------------------------------------------------------------
eng = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items]
scene.render.engine = 'BLENDER_EEVEE' if 'BLENDER_EEVEE' in eng else 'BLENDER_EEVEE_NEXT'
scene.view_settings.view_transform = 'Standard'
world = bpy.data.worlds.new('Sky')
world.use_nodes = True
world.node_tree.nodes['Background'].inputs[0].default_value = (.35, .55, .75, 1)
scene.world = world
sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN'))
sun.data.energy = 3.5
sun.rotation_euler = (math.radians(45), 0, math.radians(-30))
scene.collection.objects.link(sun)
cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam'))
scene.collection.objects.link(cam)
scene.camera = cam
sea = bpy.data.meshes.new('Sea')
sea.from_pydata([(-2000, -2000, S.LEVEL), (2000, -2000, S.LEVEL), (2000, 2000, S.LEVEL), (-2000, 2000, S.LEVEL)], [], [(0, 1, 2, 3)])
sea.materials.append(mats[water])
sea_obj = bpy.data.objects.new('Sea', sea)
scene.collection.objects.link(sea_obj)
for key in templates_out:
    scene.objects[key].hide_render = True
lot_mesh = {k: scene.objects[k].data for k in templates_out}
for row in book['lots'][::3]:
    ob = bpy.data.objects.new('lot', lot_mesh[row[0]])
    ob.location = (row[1], -row[2], row[4])
    ob.scale = (row[3],) * 3
    ob.rotation_euler.z = row[5]
    scene.collection.objects.link(ob)
out = Path(__file__).with_name('PrehistoricPreview')
out.mkdir(exist_ok=True)
(out / '.gdignore').touch()


def shot(name, loc, look, lens=35, size=(1280, 720)):
    cam.location = loc
    cam.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    cam.data.lens = lens
    cam.data.clip_end = 5000
    scene.render.resolution_x, scene.render.resolution_y = size
    scene.render.filepath = str(out / name)
    bpy.ops.render.render(write_still=True)


shot('island.png', (150, 900, 520), (0, -20, 0), 28)
shot('lodge.png', (S.PLACES['lodge'][0] - 40, -S.PLACES['lodge'][1] + 60, ly + 30), (S.PLACES['lodge'][0], -S.PLACES['lodge'][1], ly + 4), 35)
shot('hollow.png', (S.TOWERS['Hollow Tower'][0] + 10, -S.TOWERS['Hollow Tower'][1] + 10, book['towers']['Hollow Tower'][3] + 2),
     (S.RANGES['Tyrant Hollow'][0][0], -S.RANGES['Tyrant Hollow'][0][1], 4), 30)
sea_obj.hide_render = True
for o in scene.objects:
    if o.type == 'MESH' and (o.name.startswith('Terrain') or o.name == 'lot'):
        o.hide_render = True
x = -900
for b in bodies:
    key = b.name[:-4]
    b.location = (x, 700, book['animals'][key][0] + (6 if key == 'Pteranodon' else 0))
    b.rotation_euler.z = -pi / 2
    x += {'Brachiosaurus': 22, 'Tyrannosaurus': 18, 'Pteranodon': 9}.get(key, 12)
truck_obj.location = (x, 700, 0)
truck_obj.rotation_euler.z = -pi / 2
truck_obj.hide_render = False
wheel_obj.hide_render = True
shot('herd.png', ((-900 + x) / 2, 560, 8), ((-900 + x) / 2, 700, 4), 24, (1800, 520))
