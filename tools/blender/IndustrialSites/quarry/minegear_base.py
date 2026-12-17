"""Headframe, cages, carts, narrow-gauge track and everything that stands in a tunnel: part 1 of 2."""
from math import cos, pi, sin, tau
from kit.assets import asset
from kit.house import hook
from kit.running import *  # noqa: F401,F403
from kit.stones import rock
from .rocks import STONE
from .tunnels import C, HW, SIDE, TOP, TURN, ARMS


def headframe(b, h):
    for s in (-1, 1):
        for y in (-3.6, 3.6):
            b.beam((s * 4, y, 0), (s * 2, y * .5, h), .55, .55, "paint", RED)
        b.beam((s * 3, 14, 0), (s * 1.6, 1, h - 1), .6, .6, "paint", RED)
    for x, y, w, d in ((0, -2.6, 7, 2), (0, 2.6, 7, 2), (-2.6, 0, 2, 3.2), (2.6, 0, 2, 3.2)):
        b.box(x, y, -.25, w, d, .3, "concrete", CON, bev=0)  # collar round the cage, open toward the winding house
    rail(b, [(-1.7, 1.7, .05), (-1.7, -1.7, .05), (1.7, -1.7, .05), (1.7, 1.7, .05)])
    n = int(h / 5)
    for k in range(1, n + 1):
        z, t = k * h / n, 4 - 2 * k / n
        u = 3.6 - 1.8 * k / n
        for p, q in (((-t, -u, z), (t, -u, z)), ((-t, u, z), (t, u, z)), ((-t, -u, z), (-t, u, z)), ((t, -u, z), (t, u, z))):
            b.beam(p, q, .3, .3, "paint", RED)
        if k == 1:
            continue
        e, w = t + 2 / n, u + 1.8 / n
        b.beam((-e, -w, z - h / n), (t, -u, z), .18, .18, "paint", RED)
        b.beam((e, w, z - h / n), (-t, u, z), .18, .18, "paint", RED)
    b.box(0, 0, h, 6, 5, .3, "steel", GRY)
    rail(b, [(-3, -2.5, h + .3), (3, -2.5, h + .3), (3, 2.5, h + .3), (-3, 2.5, h + .3)], closed=True)
    for s in (-1, 1):
        b.part(f"spinx_sheave{s}", (s * .9, 0, h + 2.2))
        b.ring(s * .9, 0, h + 2.2, 1.8, .14, "paint", YEL, "x", 24, 6)
        for k in range(6):
            b.beam((s * .9, 0, h + 2.2), (s * .9, 1.75 * cos(tau * k / 6), h + 2.2 + 1.75 * sin(tau * k / 6)), .1, .12, "paint", YEL)
        b.part("base")
        b.cyl((s * .9, 1.8, h + 2.4), (s * .9, 22, 2.2), .04, "steel", BLK, n=5)
    ladder(b, 2.2, 3.4, 0, h, pi / 2)
    sign(b, "IRONRIDGE", 0, -2.3, h + 1.6, 5.4, 1.3)


def drum(b):
    for s in (-1, 1):
        b.box(0, s * 1.9, 0, 2, .5, 1.5, "concrete", CON)
    b.part("spiny_drum", (0, 0, 2))
    b.cyl((0, -1.5, 2), (0, 1.5, 2), 1.4, "steel", GRY, n=26)
    for y in (-1.5, 0, 1.5):
        b.ring(0, y, 2, 1.65, .12, "paint", RED, "y", 26, 6)
    b.part("base")
    motor(b, 0, 3.2, 1.1, .8, 1.5, BLU, "y")
    b.box(-2.6, 0, 0, .9, 1.4, 1.1, "paint", NAV)
    b.box(-2.6, 0, 1.1, .6, 1.2, .08, "screen", "ffffff", bev=0)
    hook(b, "use", -3.6, 0, 0, use="hoist")


def cage(b, skip=False):
    if skip:
        b.prism([(-.9, 0), (.9, .7), (.9, 3.4), (-.9, 3.4)], -.9, .9, "rust", RST, "x")
        b.box(0, 0, 3.4, 2, 2, .2, "steel", DGR)
        return
    b.box(0, 0, -.1, 3, 3, .12, "steel", GRY, bev=0)
    b.box(0, 0, 2.7, 3, 3, .12, "paint", YEL, bev=0)
    for x in (-1.45, 1.45):
        for y in (-1.45, 1.45):
            b.box(x, y, 0, .1, .1, 2.7, "paint", YEL)
        for k in range(9):
            b.box(x, -1.3 + k * .325, 0, .04, .04, 2.7, "steel", STL, bev=0)
    b.box(0, 0, 2.55, .6, .3, .1, "glow", LIT)
    b.box(1.35, -1.1, 1.1, .12, .3, .5, "paint", DGR)
    for s in (-.4, .4):
        b.cyl((s, 0, 2.8), (0, 0, 4), .04, "steel", BLK, n=5)
    hook(b, "light", 0, 0, 2.2)


def cart(b, c, load, side=False):
    b.prism([(-.45, .45), (.45, .45), (.68, 1.25), (-.68, 1.25)], -.95, .95, "rust" if not side else "paint", c, "y")
    b.box(0, 0, 1.2, 1.46, 2, .08, "steel", DGR)
    b.box(0, 0, .32, .8, 2.1, .14, "steel", DGR)
    for s in (-1, 1):
        b.cyl((0, s * 1.05, .4), (0, s * 1.2, .4), .12, "steel", STL, n=8)
    for i, y in enumerate((-.55, .55)):
        b.part(f"w{i}", (0, y, .22))
        for s in (-1, 1):
            b.cyl((s * .36, y, .22), (s * .46, y, .22), .22, "steel", GRY, n=14)
        b.part("base")
    b.part("load", (0, 0, 1)).ghost()
    for k in range(7):
        rock(b, (k % 2 - .5) * .5, -.7 + k * .23, .95, .35, .32, .3, k, load, sub=1)
    b.ghost(False).part("base")


def loco(b):
    b.box(0, 0, .35, 1.2, 3.2, .6, "paint", ORG)
    b.box(0, .9, .95, 1.1, 1.3, .55, "paint", ORG)
    b.box(0, -.9, .95, 1.1, .3, .5, "paint", DGR)
    b.box(0, -.35, 2.15, 1.25, 1.6, .08, "paint", YEL)
    for s in (-1, 1):
        for y in (-1.05, .35):
            b.box(s * .55, y, .95, .07, .07, 1.2, "paint", YEL)
    b.box(.3, .2, .95, .12, .12, .5, "steel", RED)
    b.cyl((0, 1.55, 1.1), (0, 1.65, 1.1), .16, "glow", LIT, n=12)
    hook(b, "seat", 0, -.6, 1.75)
    for i, y in enumerate((-.9, .9)):
        b.part(f"w{i}", (0, y, .26))
        for s in (-1, 1):
            b.cyl((s * .36, y, .26), (s * .47, y, .26), .26, "steel", GRY, n=14)
        b.part("base")


def mancar(b):
    b.box(0, 0, .35, 1.3, 4, .16, "steel", DGR)
    for k in range(4):
        b.box(0, -1.5 + k, .5, 1.2, .4, .45, "wood", WOD)
        for s in (-1, 1):
            b.box(s * .62, -1.7 + k, .5, .06, .06, 1.5, "paint", BLU)
    b.box(0, 0, 2, 1.4, 4.1, .07, "paint", BLU)
    for y in (-1.3, 1.3):
        for s in (-1, 1):
            b.cyl((s * .36, y, .24), (s * .46, y, .24), .24, "steel", GRY, n=14)


def track(b, form):
    arms = ARMS[form]
    if form == "corner":
        for r in (4.6, 5.4):
            b.ring(5, -5, .16, r, .05, "steel", STL, "z", 24, 4, pi / 2, pi)
        for k in range(8):
            a = pi / 2 + (k + .5) * pi / 16
            with b.at(5 + 5 * cos(a), -5 + 5 * sin(a), 0, a):
                b.box(0, 0, 0, 1.3, .2, .1, "wood", TIM)
        return
    for d in arms:
        with b.at(0, 0, 0, TURN[d]):
            for s in (-.4, .4):
                b.box(s, -2.5, .1, .07, 5, .1, "steel", STL, bev=0)
            for k in range(7):
                b.box(0, -.35 - k * .72, 0, 1.3, .2, .1, "wood", TIM)
    if form == "end":
        b.box(0, .3, 0, 1.2, .3, .8, "wood", RED)
