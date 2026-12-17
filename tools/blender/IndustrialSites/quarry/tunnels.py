"""Tunnel modules on a 10 m cell: straight, corner, tee, cross, end and ramp in three linings, plus portals and shafts."""
import random
from math import cos, pi, sin, tau
from kit.assets import asset
from kit.house import hook
from kit.running import *  # noqa: F401,F403
from kit.stones import rock

C = "quarry_mine"
HW, SIDE, TOP, IN = 2.6, 2.9, 4.4, 1.7      # half width, wall height, crown height, crown half width
LOOK = {"main": ("concrete", "b9b4aa", "concrete", "9b978e"), "timber": ("rock", "8f7d6b", "dirt", "7c6853"), "cave": ("rock", "77706c", "rock", "675f5a")}
ARMS = {"straight": "SN", "corner": "SE", "tee": "SEW", "cross": "NESW", "end": "S"}
TURN = {"S": 0, "E": pi / 2, "N": pi, "W": -pi / 2}


def side(b, s, y0, y1, m, c):
    b.prism([(s * HW, -.1), (s * HW, SIDE), (s * IN, TOP), (s * IN, TOP + .5), (s * (HW + .5), TOP + .5), (s * (HW + .5), -.1)], y0, y1, m, c, "y")


def cell(b, style, form):
    """Arms run from the centre square to the edge of the cell."""
    m, c, fm, fc = LOOK[style]
    r = random.Random(style + form)
    arms = ARMS[form]
    b.box(0, 0, -.3, 2 * HW, 2 * HW, .3, fm, fc, bev=0)
    b.box(0, 0, TOP, 2 * HW + .1, 2 * HW + .1, .4, m, c, bev=0)
    for d, a in TURN.items():
        with b.at(0, 0, 0, a):
            if d in arms:
                b.box(0, -(5 + HW) / 2, -.3, 2 * HW, 5 - HW, .3, fm, fc, bev=0)
                b.box(0, -(5 + HW) / 2, TOP, 2 * IN + .1, 5 - HW, .4, m, c, bev=0)
                for s in (-1, 1):
                    side(b, s, -5, -HW, m, c)
                dress(b, style, r)
            else:
                b.prism([(-HW, -.1), (-HW, SIDE), (-IN, TOP), (-IN, TOP + .5), (-HW - .5, TOP + .5), (-HW - .5, -.1)], -HW - .5, HW + .5, m, c, "x")
    if form in ("straight", "cross", "tee"):
        b.box(0, 0, TOP - .2, .5, .5, .12, "glow", LIT)
        hook(b, "light", 0, 0, TOP - .7)


def dress(b, style, r):
    if style == "main":
        for y in (-4.7, -3.2):
            for s in (-1, 1):
                b.beam((s * (HW - .05), y, 0), (s * (HW - .05), y, SIDE), .16, .16, "rust", RST)
                b.beam((s * (HW - .05), y, SIDE), (s * (IN - .05), y, TOP - .08), .16, .16, "rust", RST)
            b.beam((-IN, y, TOP - .08), (IN, y, TOP - .08), .16, .16, "rust", RST)
        b.cyl((-HW + .25, -5, 2.6), (-HW + .25, -HW, 2.6), .1, "paint", BLU, n=8)
        b.cyl((-HW + .22, -5, 2.3), (-HW + .22, -HW, 2.3), .06, "paint", RED, n=8)
    elif style == "timber":
        for y in (-4.6, -3):
            for s in (-1, 1):
                b.beam((s * (HW - .25), y, 0), (s * (IN + .15), y, 3.9), .26, .26, "wood", TIM)
            b.beam((-HW + .3, y, 3.95), (HW - .3, y, 3.95), .28, .28, "wood", WOD)
        for k in range(4):
            b.beam((-1.5 + k, -5, 4.16), (-1.5 + k, -HW, 4.16), .5, .05, "wood", WOD)
    else:
        b.ghost()
        for k in range(5):
            q, s = r.uniform(.4, .9), r.choice((-1, 1))
            rock(b, s * (HW - .1), r.uniform(-4.8, -2.8), 0, q * .7, q, q * 1.3, r.randrange(999), "6d6662", sub=1)
            if r.random() < .5:
                b.lathe([(0, .2), (.9, .02)], (r.uniform(-1.2, 1.2), r.uniform(-4.6, -2.8), TOP), (0, 0, -99), "rock", "8d847c", 6)
        b.ghost(False)


def ramp(b, style):
    """Drops 2.5 m over one cell toward -y."""
    m, c, fm, fc = LOOK[style]
    with b.at(0, 0, 0):
        b.prism([(-5, -2.9), (5, -.4), (5, 0), (-5, -2.5)], -HW, HW, fm, fc, "x")
        b.prism([(-5, TOP - 2.5), (5, TOP), (5, TOP + .5), (-5, TOP - 2)], -HW, HW, m, c, "x")
        for s in (-1, 1):
            b.prism([(-5, -2.7), (5, -.2), (5, TOP + .3), (-5, TOP - 2.2)], s * (HW + .2) - .2, s * (HW + .2) + .2, m, c, "x")
        for y in (-3, 0, 3):
            b.box(0, y, TOP - 1.4 + y * .25, .5, .4, .1, "glow", LIT)


def portal(b, h, words, c):
    """Concrete headwall that closes the cut in the bench face. The tunnel starts at y = 0 and runs to +y."""
    W = 9.5
    for s in (-1, 1):
        b.box(s * (W + HW) / 2, 0, -1, W - HW, 1.6, h + 1, "concrete", CON, bev=0)
        b.prism([(s * W, -1), (s * (W + 5), -7), (s * (W + 6), -7), (s * (W + 1.5), .8), (s * W, .8)], -1, h * .7, "concrete", CON)
        b.box(s * (HW + .5), -1.1, 0, .8, .6, SIDE + 1.6, "concrete", c)
    b.box(0, 0, TOP, 2 * HW, 1.6, h - TOP, "concrete", CON, bev=0)
    b.box(0, 0, -.3, 2 * HW, 1.6, .3, "concrete", LOOK["main"][3], bev=0)
    b.box(0, -1.1, TOP + .1, 2 * HW + 2, .6, 1.3, "concrete", c)
    text(b, words, 0, -1.43, TOP + .75, .75, 0, WHT)
    for s in (-1, 1):
        b.cyl((s * 4.2, -.9, 3.6), (s * 4.2, -1.3, 3.5), .25, "glow", LIT, n=10)
        hook(b, "light", s * 4.2, -2, 3.4)
    b.box(0, -.2, h, 2 * W + 2, 2.4, .4, "concrete", c, bev=0)
    rail(b, [(-W - 1, -1.2, h + .4), (W + 1, -1.2, h + .4)])
    for k in range(6):
        b.box(-6.5 + k * 2.6, -.85, h * .62, .22, .2, .22, "steel", DGR)


def shaft(b, h, guides=True):
    """One ring of lined shaft, open in the middle."""
    n = 16
    for i in range(n):
        a = tau * (i + .5) / n
        with b.at(3.1 * cos(a), 3.1 * sin(a), 0, a):
            b.box(0, 0, 0, .4, 1.28, h, "concrete", "a39f96" if i % 2 else "b1ada3", bev=0)
    for x, y in ((-1.5, 0), (1.5, 0)) if guides else ():
        b.box(x * 1.2, y, 0, .16, .16, h, "steel", DGR)
    for k in range(int(h / 2.5)):
        b.beam((-2.8, 1.75, 1 + k * 2.5), (2.8, 1.75, 1 + k * 2.5), .16, .2, "rust", RST)
    ladder(b, 0, 2.7, 0, h, pi, cage=False)


def station(b):
    """Shaft station: a 10 m hall with the shaft opening in the middle of its floor."""
    for a in TURN.values():
        with b.at(0, 0, 0, a):
            for s in (-1, 1):
                b.box(s * 3.8, -4.75, 0, 2.4, .5, 5.4, "concrete", CON, bev=0)
            b.box(0, -4.75, TOP, 5.4, .5, 1, "concrete", CON, bev=0)
            b.box(0, -3.8, -.3, 10 if a in (0, pi) else 5.2, 2.4, .3, "steel", GRY, bev=0)
    for x, y, w, d in ((0, -2.1, 5.2, 1), (0, 2.1, 5.2, 1), (-2.1, 0, 1, 3.2), (2.1, 0, 1, 3.2)):
        b.box(x, y, -.3, w, d, .3, "steel", GRY, bev=0)
    for x, y, w, d in ((0, -4, 10, 2), (0, 4, 10, 2), (-4, 0, 2, 6), (4, 0, 2, 6)):
        b.box(x, y, 5.4, w, d, .3, "concrete", CON, bev=0)
    for s in (-1, 1):
        rail(b, [(s * 1.7, -1.6, 0), (s * 1.7, 1.7, 0)])
    rail(b, [(-1.7, 1.7, 0), (1.7, 1.7, 0)])
    for x in (-3.8, 3.8):
        for y in (-3.8, 3.8):
            b.box(x, y, 5.2, .6, .3, .12, "glow", LIT)
            hook(b, "light", x * .9, y * .9, 4.6)
    sign(b, "SHAFT STATION", 0, 4.4, 3.2, 3.6, .6, 0)


for st in LOOK:
    for fo in ARMS:
        asset(C, f"tunnel_{st}_{fo}", cell, st, fo)
    asset(C, f"tunnel_{st}_ramp", ramp, st)
asset(C, "portal_main", portal, 20, "IRONRIDGE No. 1", YEL)
asset(C, "portal_deep", portal, 20, "DEEP LEVEL", ORG)
asset(C, "shaft_ring_5", shaft, 5)
asset(C, "shaft_ring_15", shaft, 15)
asset(C, "shaft_station", station)
