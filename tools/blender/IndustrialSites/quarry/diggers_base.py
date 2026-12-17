"""Excavators, loaders, dozers and drills with articulated parts. Forward is +y: part 1 of 2."""
from math import cos, pi, sin, tau
from kit.assets import asset
from kit.running import *  # noqa: F401,F403
from kit.stones import rock
from .haulers import C, axles, cab, lamps


def ram(b, p, q, r=.14):
    p, q = Vector(p), Vector(q)
    b.cyl(p, p.lerp(q, .55), r, "paint", DGR, n=10)
    b.cyl(p.lerp(q, .5), q, r * .6, "steel", WHT, n=8)


def plate(b, pts, w, c, t=.1):
    """A box-section arm cut from a side outline."""
    b.prism(pts, -w / 2, w / 2, "paint", c, "x")
    for s in (-1, 1):
        for p in (pts[0], pts[len(pts) // 2]):
            b.cyl((s * w / 2, *p), (s * (w / 2 + t), *p), w * .3, "steel", DGR, n=10)


def excavator(b, k=1.0, c=YEL):
    """Parts: house turns on z; boom, stick and bucket turn on x. k scales the 120 tonne machine."""
    S = lambda *p: tuple(q * k for q in p)
    for s in (-1, 1):
        with b.at(0, 0, 0):
            crawler(b, s * 2.1 * k, 6.4 * k, 1.35 * k, .85 * k)
    b.box(0, 0, .6 * k, 3.6 * k, 2.6 * k, .7 * k, "paint", DGR)
    b.cyl(S(0, 0, 1.2), S(0, 0, 1.6), 1.35 * k, "steel", DGR, n=20)
    b.part("house", S(0, 0, 1.6))
    b.box(0, -.8 * k, 1.6 * k, 4 * k, 5.2 * k, .45 * k, "paint", c)
    b.box(0, -2.5 * k, 2.05 * k, 4 * k, 1.9 * k, 1.75 * k, "paint", DGR)
    b.box(.7 * k, -.7 * k, 2.05 * k, 2.5 * k, 1.7 * k, 1.5 * k, "paint", c)
    for i in range(5):
        b.box(2 * k, -.7 * k, (2.3 + i * .22) * k, .06, 1.4 * k, .08 * k, "steel", DGR, bev=0)
    b.cyl(S(1.2, -1.2, 3.5), S(1.2, -1.2, 4.3), .12 * k, "steel", DGR)
    cab(b, -1.35 * k, .75 * k, 2.05 * k, 1.25 * k, 1.9 * k, 1.9 * k, c)
    if k > .6:
        rail(b, [S(-1.9, -3.4, 3.8), S(1.9, -3.4, 3.8), S(1.9, -1.6, 3.8)], .9, kick=False)
        ladder(b, -2.1 * k, -1.2 * k, .9 * k, 2.1 * k, -pi / 2, cage=False)
    b.part("boom", S(.35, 1.4, 2.4), "house")
    with b.at(.35 * k, 0, 0):
        plate(b, [S(1.1, 2.1), S(1.8, 2.1), S(4.2, 4.6), S(8, 5.6), S(8, 6.1), S(3.9, 5.7), S(1.1, 2.8)], .75 * k, c)
        ram(b, S(0, 1.5, 2.2), S(0, 3.6, 4.4), .16 * k)
        ram(b, S(0, 4.2, 6), S(0, 7.6, 6.9), .14 * k)
        lamps(b, 4.4 * k, 5.2 * k, .5 * k, .1 * k)
    b.part("stick", S(.35, 7.8, 5.9), "boom")
    with b.at(.35 * k, 0, 0):
        plate(b, [S(7.2, 6.9), S(7.5, 5.6), S(8.4, 2.5), S(8.8, 2.5), S(8.4, 6), S(7.6, 7.1)], .6 * k, c)
        ram(b, S(0, 8.6, 5.8), S(0, 9, 3.4), .11 * k)
    b.part("bucket", S(.35, 8.6, 2.7), "stick")
    with b.at(.35 * k, 0, 0):
        n, R = 7, 1.0
        arc = [(8.2 + R * cos(pi * (.45 + .95 * i / n)), 1.75 + R * sin(pi * (.45 + .95 * i / n))) for i in range(n + 1)]
        inn = [(8.2 + (R - .13) * cos(pi * (.45 + .95 * i / n)), 1.75 + (R - .13) * sin(pi * (.45 + .95 * i / n))) for i in range(n, -1, -1)]
        b.prism([S(*p) for p in arc + inn], -.85 * k, .85 * k, "steel", GRY, "x")
        for s in (-1, 1):
            b.prism([S(*p) for p in arc], s * .85 * k - .05, s * .85 * k + .05, "steel", GRY, "x")
        b.box(0, 8.35 * k, 2.55 * k, .5 * k, .5 * k, .35 * k, "paint", DGR)
        for i in range(5):
            b.beam(S(-.7 + .35 * i, 8.1, .78), S(-.7 + .35 * i, 8.55, .66), .14 * k, .12 * k, "steel", STL)
    b.part("load", S(.35, 8.2, 1.7), "bucket").ghost()
    for i in range(4):
        rock(b, (.35 + (i - 1.5) * .42) * k, 8.2 * k, 1.1 * k, .5 * k, .5 * k, .5 * k, i, "a9a49c", sub=1)
    b.ghost(False).part("base")


def loader(b):
    b.box(0, -2.1, 1.2, 2.3, 2.9, 1.5, "paint", YEL)
    b.box(0, .9, 1, 1.8, 1.8, .9, "paint", YEL)
    cab(b, 0, -.2, 2.1, 1.8, 1.8, 1.8)
    for k in range(5):
        b.box(0, -3.57, 1.4 + k * .22, 1.8, .06, .1, "steel", DGR, bev=0)
    lamps(b, 1.85, 1.9, .75, .14)
    axles(b, 2.6, ((1.6, 0), (-2, 0)), 1.05, .8, YEL)
    b.part("arms", (0, 1, 2.2))
    for s in (-1, 1):
        b.prism([(.8, 2), (2.2, 2.1), (3.7, .75), (4, 1), (2.4, 2.6), (.8, 2.5)], s * .75 - .12, s * .75 + .12, "paint", YEL, "x")
    ram(b, (0, 1.4, 1.5), (0, 3.2, 1.7))
    b.part("bucket", (0, 3.8, .9), "arms")
    b.prism([(3.9, 1.5), (3.8, .4), (4.1, .08), (5.4, .02), (5.4, .12), (4.2, .25), (4, .5), (4.1, 1.5)], -1.7, 1.7, "steel", GRY, "x")
    for s in (-1, 1):
        b.prism([(3.9, 1.5), (3.8, .4), (4.1, .08), (5.3, .05), (4.5, 1.3)], s * 1.7 - .05, s * 1.7 + .05, "steel", GRY, "x")
    for k in range(8):
        b.box(-1.5 + k * .43, 5.5, .03, .16, .3, .09, "steel", STL)
    b.part("base")
