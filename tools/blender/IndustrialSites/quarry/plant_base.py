"""Pumps, generators, fans, compressors and workshop machinery: part 1 of 2."""
from math import cos, pi, sin, tau
from kit.assets import asset
from kit.house import hook
from kit.running import *  # noqa: F401,F403
from .crushing import C


def skid(b, w, d, h=.18, c=DGR):
    for s in (-1, 1):
        b.box(0, s * (d / 2 - .08), 0, w, .14, h, "steel", c)
    for k in range(3):
        b.box((k - 1) * (w / 2 - .1), 0, 0, .14, d, h, "steel", c)


def pump(b, k, c, tall=False):
    skid(b, 3 * k, 1.2 * k)
    motor(b, -.7 * k, 0, .18, .38 * k, 1.1 * k)
    b.cyl((-.1 * k, 0, .56 * k), (.5 * k, 0, .56 * k), .12 * k, "steel", STL)
    b.part("spinx_coupling", (.2 * k, 0, .56 * k)).cyl((.1 * k, 0, .56 * k), (.3 * k, 0, .56 * k), .2 * k, "paint", RED, n=8)
    b.part("base")
    b.ring(.8 * k, 0, .6 * k, .3 * k, .22 * k, "paint", c, "x", 18, 8)
    b.cyl((.6 * k, 0, .6 * k), (1 * k, 0, .6 * k), .34 * k, "paint", c)
    pipe(b, [(.95 * k, 0, .6 * k), (1.9 * k, 0, .6 * k)], .17 * k, c=c)
    pipe(b, [(.8 * k, .35 * k, .6 * k), (.8 * k, .35 * k, (3.4 if tall else 1.8) * k)], .15 * k, c=c)
    handwheel(b, .8 * k, .35 * k - .35 * k, 1.35 * k, .18 * k, axis="y")
    hook(b, "use", 0, -1.5 * k, 0, use="pump")


def sump(b):
    b.lathe([(0, .3), (.1, .35), (.9, .35), (1.05, .2)], m="paint", c=ORG, n=14)
    b.ring(0, 0, 1.15, .16, .03, "steel", STL, "y")
    sweep(b, [(.3, 0, .3), (.8, 0, .3), (1, 0, 1), (1, .2, 2.4)], .09, "rubber", BLU)


def genset(b, L, c, words):
    b.box(0, 0, .2, L, 2.3, 2.4, "paint", c)
    b.box(0, 0, 0, L + .1, 2.4, .2, "paint", DGR)
    for k in range(int(L / .5)):
        for s in (-1, 1):
            b.box(-L / 2 + .3 + k * .5, s * 1.16, .6, .3, .05, 1.1, "steel", DGR, bev=0)
    b.cyl((L * .3, 0, 2.6), (L * .3, 0, 3.4), .16, "steel", DGR)
    b.box(-L / 2 - .02, .4, 1.1, .05, .9, .7, "screen", "ffffff", bev=0)
    b.part("spinx_fan", (L / 2 + .05, 0, 1.4))
    for k in range(6):
        b.beam((L / 2 + .05, 0, 1.4), (L / 2 + .05, .8 * cos(tau * k / 6), 1.4 + .8 * sin(tau * k / 6)), .05, .2, "steel", STL)
    b.part("base")
    b.ring(L / 2 + .03, 0, 1.4, .9, .06, "steel", DGR, "x", 20, 5)
    text(b, words, 0, -1.2, 2.1, .4, 0, WHT)
    hook(b, "use", -L / 2 - 1, .4, 0, use="generator")


def portable(b):
    b.box(0, 0, .15, .9, .6, .55, "paint", RED)
    for s in (-1, 1):
        sweep(b, [(-.5, s * .35, .05), (-.5, s * .35, .85), (.5, s * .35, .85), (.5, s * .35, .05)], .03, "steel", DGR, 6)
    b.cyl((0, 0, .7), (0, 0, .8), .12, "steel", STL)


def fan(b, r, n, c, stand=True, duct=0.0):
    z = r + (.5 if stand else 0)
    b.ring(0, 0, z, r, r * .1, "paint", c, "y", 24, 6)
    b.lathe([(0, r * 1.02), (r * .7, r * 1.02)], (0, 0, z), (0, 1, z), "paint", c, 22, False)
    b.lathe([(0, r * .96), (r * .7, r * .96)][::-1], (0, 0, z), (0, 1, z), "paint", DGR, 22, False)
    b.part("spiny_blades", (0, r * .3, z))
    b.ball(0, r * .2, z, r * .22, "paint", DGR, 12)
    for k in range(n):
        with b.at(0, r * .3, z, 0, 0, tau * k / n):
            b.prism([(r * .15, -.2 * r), (r * .92, -.1 * r), (r * .9, .12 * r), (r * .15, .05 * r)], -.02, .05, "steel", STL)
    b.part("base")
    for k in range(4):
        b.beam((0, r * .68, z), (r * cos(tau * k / 4 + .4), r * .68, z + r * sin(tau * k / 4 + .4)), .05, .05, "steel", DGR)
    if stand:
        for s in (-1, 1):
            b.beam((s * r * .8, r * .3, 0), (s * r * .7, r * .3, z - r * .6), .1, .4, "paint", DGR)
    if duct:
        for k in range(int(duct)):
            b.ring(0, r * .7 + k + .5, z, r * .95, .06, "fabric", YEL, "y", 18, 5)
        b.lathe([(0, r * .95), (duct, r * .95)], (0, r * .7, z), (0, 9, z), "fabric", YEL, 18, False)


def compressor(b, r, L, c):
    skid(b, L + .4, r * 2.4)
    b.lathe([(0, r * .6), (.12, r), (L - .12, r), (L, r * .6)], (-L / 2, 0, r + .25), (0, 0, r + .25), "paint", c, 18)
    motor(b, 0, 0, r * 2 + .25, r * .5, L * .4, DGR)
    b.cyl((L * .3, 0, r * 2 + .2), (L * .3, 0, r * 2 + .7), .06, "steel", STL)
    b.cyl((L * .3, -.1, r * 2 + .72), (L * .3, .1, r * 2 + .72), .13, "paint", WHT)


def transformer(b):
    b.box(0, 0, .3, 2, 1.4, 1.9, "paint", LGR)
    for s in (-1, 1):
        for k in range(8):
            b.box(-.8 + k * .23, s * .95, .5, .06, .45, 1.5, "paint", GRY)
    for k in range(3):
        b.lathe([(0, .13), (.15, .09), (.3, .13), (.45, .09), (.6, .13), (.7, .05)], (-.6 + k * .6, 0, 2.2), (-.6 + k * .6, 0, 3.2), "tile", "8a4a34", 12)
    b.box(0, 0, 0, 2.4, 1.8, .3, "concrete", CON)
