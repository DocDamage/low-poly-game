"""Conveyors, transfer towers, stackers, silos and loading chutes. Parts starting belt_ scroll: part 1 of 2."""
import random
from math import cos, pi, sin, tau
from kit.assets import asset
from kit.house import hook
from kit.running import *  # noqa: F401,F403
from kit.stones import rock
from .crushing import frame, hopper

C = "quarry_conveyors"
W = 1.5


def belt(b, p, q, w=W, load=None, seed=0):
    """Troughed belt, idlers and a return run from p to q."""
    p, q = Vector(p), Vector(q)
    L = (q - p).length
    n = max(2, int(L / 1.5))
    for k in range(n + 1):
        o = p.lerp(q, k / n)
        b.cyl(o + Vector((-w * .22, 0, .02)), o + Vector((w * .22, 0, .02)), .07, "steel", STL, n=7)
        for s in (-1, 1):
            b.cyl(o + Vector((s * w * .24, 0, .02)), o + Vector((s * w * .52, 0, .2)), .07, "steel", STL, n=7)
    b.part("belt_top", p)
    d = [(-.5, .3), (-.24, .11), (.24, .11), (.5, .3)]
    v = [tuple(o + Vector((x * w, 0, z))) for o in (p, q) for x, z in d]
    b.add(v, [(i, i + 1, 5 + i, 4 + i) for i in range(3)] + [(4 + i, 5 + i, i + 1, i) for i in range(3)], "rubber", BLK)
    b.part("base")
    b.beam(p - Vector((0, 0, .42)), q - Vector((0, 0, .42)), w * .9, .03, "rubber", BLK)
    if load:
        r = random.Random(seed)
        b.part("flow_ore", p).ghost()
        for k in range(int(L / .55)):
            s = r.uniform(.16, .3)
            o = p.lerp(q, (k + .5) / int(L / .55))
            rock(b, o.x + r.uniform(-.25, .25), o.y, o.z + .14, s, s, s, k + seed, load, sub=1)
        b.ghost(False).part("base")


def run(b, L, rise, kind, legs=True, load="a9a49c"):
    """One conveyor span along +y climbing by rise."""
    z0 = 1.1 if kind == "ground" else 1.6
    p, q = Vector((0, 0, z0)), Vector((0, L, z0 + rise))
    if kind == "ground":
        for s in (-1, 1):
            b.beam(p + Vector((s * .85, 0, -.25)), q + Vector((s * .85, 0, -.25)), .1, .24, "paint", YEL)
    else:
        truss(b, p + Vector((0, 0, -1)), q + Vector((0, 0, -1)), 1.9, 1.15, YEL, .1, 1.8)
        for s in (-1, 1):
            b.beam(p + Vector((s * 1.45, 0, -.12)), q + Vector((s * 1.45, 0, -.12)), .75, .05, "steel", GRY)
            rail(b, [p + Vector((s * 1.8, 0, -.1)), q + Vector((s * 1.8, 0, -.1))], kick=False)
    belt(b, p, q, load=load, seed=int(L + rise))
    if kind == "covered":
        n = max(1, round(L / 3))
        for k in range(n):
            o = p.lerp(q, (k + .5) / n)
            with b.at(*o, 0, 0 if not rise else __import__("math").atan2(rise, L)):
                b.prism([(1.3 * cos(pi * i / 6), .1 + 1.15 * sin(pi * i / 6)) for i in range(7)], -L / n * .49, L / n * .49, "paint", TEA if k % 2 else "35a0a6", "y")
    if legs:
        n = max(1, round(L / 9))
        for k in range(n + (rise == 0)):
            o = p.lerp(q, (k + (.5 if rise else 0)) / n if n else 0)
            for s in (-1, 1):
                b.beam((s * 1.3, o.y, 0), (s * .8, o.y, o.z - .9), .2, .2, "paint", YEL)
                b.box(s * 1.3, o.y, -.2, .6, .6, .3, "concrete", CON)
            if o.z > 3:
                b.beam((-1.1, o.y, o.z * .4), (1.1, o.y, o.z * .4), .12, .12, "paint", YEL)


def pulley(b, kind):
    for s in (-1, 1):
        b.box(s * .95, 0, 0, .16, 1.3, 1.5, "paint", YEL)
    b.part("spinx_drum", (0, 0, 1.2)).cyl((-.85, 0, 1.2), (.85, 0, 1.2), .38, "rubber", BLK, n=18)
    b.cyl((-1.1, 0, 1.2), (1.1, 0, 1.2), .08, "steel", STL)
    b.part("base")
    if kind == "drive":
        motor(b, 1.9, 0, .7, .36, 1)
        b.box(1.25, 0, .8, .45, .7, .8, "paint", BLU)
    elif kind == "take_up":
        b.box(0, .2, -2.6, 1.4, .8, 1.4, "concrete", CON)
        for s in (-1, 1):
            b.cyl((s * .6, .2, -1.3), (s * .6, .2, 1), .04, "steel", STL)
    else:
        b.box(0, -.5, .5, 1.7, .08, 1.2, "steel", GRY)


def transfer(b, h, c):
    """Enclosed tower where one belt drops on to the next."""
    for s in (-1, 1):
        for y in (-2.2, 2.2):
            b.box(s * 2.2, y, 0, .35, .35, h, "paint", DGR)
        b.beam((s * 2.2, -2.2, .3), (s * 2.2, 2.2, h - 3.4), .18, .18, "paint", DGR)
    b.box(0, 0, h - 3.2, 5, 5, .15, "steel", GRY)
    b.box(0, 0, h - 3.05, 4.7, 4.7, 3.1, "paint", c)
    for k in range(7):
        for y in (-2.38, 2.38):
            b.box(-2 + k * .66, y, h - 3, .08, .06, 3, "paint", WHT, bev=0)
    b.prism([(-2.7, h), (2.7, h + .5), (2.7, h + .7), (-2.7, h + .2)], -2.7, 2.7, "paint", DGR, "y")
    hopper(b, 2, 2, 1.8, h - 5, DGR)
    b.box(0, 0, h - 5 - max(0, h - 8), .8, .8, max(.1, h - 8), "steel", GRY)
    ladder(b, 2.45, 0, 0, h - 2, pi / 2)
    b.box(0, -2.4, h - 2, 1.4, .06, 1, "glass", GLS)


def trestle(b, h):
    for s in (-1, 1):
        b.beam((s * (1 + h * .12), 0, 0), (s * .9, 0, h), .26, .26, "paint", YEL)
        b.box(s * (1 + h * .12), 0, -.2, .8, .8, .35, "concrete", CON)
    for k in range(1, int(h / 2.5) + 1):
        z = k * h / (int(h / 2.5) + 1)
        e = .9 + (1 + h * .12 - .9) * (1 - z / h)
        b.beam((-e, 0, z), (e, 0, z), .14, .14, "paint", YEL)
    b.beam((-1.3, 0, h), (1.3, 0, h), .28, .3, "paint", YEL)
