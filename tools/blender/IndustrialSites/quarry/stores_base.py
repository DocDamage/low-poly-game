"""Yard stores, spares, signs and site furniture (part two of 80 props): part 1 of 2."""
from math import cos, pi, sin, tau
from kit.assets import asset
from kit.house import hook
from kit.running import *  # noqa: F401,F403
from kit.stones import rock
from .tools import C


def drum(b, c, n):
    for k in range(n):
        x, y = (k % 2) * .66, (k // 2) * .66
        b.lathe([(0, .29), (.02, .3), (.3, .3), (.31, .315), (.33, .3), (.6, .3), (.61, .315), (.63, .3), (.88, .3), (.9, .29)], (x, y, 0), (x, y, 1), "paint", c, 14)


def pallet(b, kind):
    for x in (-.5, 0, .5):
        b.box(x, 0, 0, .1, 1, .1, "wood", TIM)
    for k in range(6):
        b.box(0, -.43 + k * .172, .1, 1.2, .12, .025, "wood", WOD, bev=0)
    if kind == "bags":
        for k in range(12):
            b.box(-.36 + (k % 3) * .36, -.22 + (k % 6) // 3 * .46, .13 + k // 6 * .17, .34, .44, .16, "fabric", (CRM, LGR)[k % 2], bev=.05)
    elif kind == "bricks":
        b.box(0, 0, .13, 1.1, .9, .8, "brick", "b65a3e")
        for s in (-1, 1):
            b.box(s * .3, 0, .13, .04, .92, .82, "paint", BLU, bev=0)
    elif kind == "boxes":
        for k, (x, y, z, w) in enumerate(((-.3, -.2, .13, .5), (.3, -.2, .13, .45), (0, .25, .13, .42), (-.1, -.1, .58, .5))):
            b.box(x, y, z, w, w * .8, .42, "wood", "c99a62")
    elif kind == "core":
        for k in range(5):
            b.box(0, 0, .13 + k * .12, 1.1, .6, .1, "wood", WOD)
            for i in range(5):
                b.cyl((-.5, -.22 + i * .11, .25 + k * .12), (.5, -.22 + i * .11, .25 + k * .12), .04, "rock", (GRY, "a8623c", "d9c99f", "5b6167")[(i + k) % 4], n=7)


def spare(b, kind):
    if kind == "tyre_giant":
        b.lathe([(0, 1.15), (0, 1.7), (.15, 1.85), (1.05, 1.85), (1.2, 1.7), (1.2, 1.15)], m="rubber", c=BLK, n=24, cap=False)
        b.lathe([(0, 1.1), (1.2, 1.1)][::-1], m="rubber", c=DGR, n=24, cap=False)
    elif kind == "tyre_stack":
        for k in range(4):
            b.ring(.04 * (k % 2), 0, .18 + k * .34, .38, .17, "rubber", BLK, n=18, k=8)
    elif kind == "bucket_spare":
        n = 7
        b.prism([(1.1 * cos(pi * (.9 + i / n)), 1.2 + 1.1 * sin(pi * (.9 + i / n))) for i in range(n + 1)] + [(cos(pi * (.9 + i / n)), 1.2 + sin(pi * (.9 + i / n))) for i in range(n, -1, -1)], -1, 1, "rust", RST, "x")
    elif kind == "track_links":
        for k in range(9):
            b.box(0, k * .34 - 1.4, 0 + .03 * (k % 2), .8, .3, .12, "steel", DGR)
    elif kind == "gear":
        b.cyl((0, 0, 0), (0, 0, .3), .9, "steel", GRY, n=24)
        for k in range(18):
            a = tau * k / 18
            b.box(.95 * cos(a), .95 * sin(a), 0, .16, .14, .3, "steel", GRY, a, 0)
        b.cyl((0, 0, .3), (0, 0, .36), .25, "steel", DGR)
    elif kind == "pipes":
        for k in range(6):
            x, z = ((-.5 + k * .5, .24) if k < 3 else (-.25 + (k - 3) * .5, .66)) if k < 5 else (0, 1.08)
            b.cyl((x, -3, z), (x, 3, z), .23, "paint", BLU, n=12)
    elif kind == "engine_block":
        b.box(0, 0, .25, .9, 1.7, .7, "paint", YEL)
        for s in (-1, 1):
            for k in range(6):
                b.cyl((s * .25, -.65 + k * .26, .95), (s * .38, -.65 + k * .26, 1.2), .1, "steel", STL)
        for y in (-.6, .6):
            b.box(0, y, 0, 1.1, .12, .25, "wood", TIM)
    elif kind == "chain":
        for k in range(12):
            b.ring(.2 * sin(k * .9), -.9 + k * .16, .06, .09, .025, "rust", RST, "z" if k % 2 else "x", 10, 5)
    elif kind == "hose_reel":
        for s in (-1, 1):
            b.ring(s * .3, 0, .6, .55, .03, "paint", RED, "x", 18, 4)
            b.beam((s * .35, -.4, 0), (s * .35, 0, .6), .05, .05, "paint", DGR)
            b.beam((s * .35, .4, 0), (s * .35, 0, .6), .05, .05, "paint", DGR)
        for k in range(6):
            b.ring(-.25 + k * .1, 0, .6, .38, .05, "rubber", GRN, "x", 16, 5)
