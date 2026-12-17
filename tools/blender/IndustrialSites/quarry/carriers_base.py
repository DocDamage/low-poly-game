"""Lifting gear, small vehicles, emergency vehicles and bikes. Forward is +y: part 1 of 2."""
from math import cos, pi, sin, tau
from kit.assets import asset
from kit.house import hook
from kit.running import *  # noqa: F401,F403
from .diggers import ram
from .haulers import C, axles, cab, lamps, truck


def forklift(b, c=ORG, tele=False):
    b.box(0, -.35, .3, 1.2, 2, .7, "paint", c)
    b.box(0, -1.2, .4, 1.2, .5, .9, "paint", DGR)
    for s in (-1, 1):
        for y in (.45, -.9):
            b.beam((s * .5, y, 1), (s * .5, y, 2.15), .07, .07, "paint", DGR)
    b.box(0, -.22, 2.15, 1.2, 1.6, .08, "paint", DGR)
    b.box(0, -.4, 1, .55, .5, .15, "fabric", BLK)
    b.ring(0, .2, 1.35, .18, .02, "rubber", BLK, "y", 10, 4)
    hook(b, "seat", 0, -.35, 1.5)
    axles(b, 1.05, ((.5, 0), (-.95, 0)), .34, .24, STL)
    b.part("mast", (0, .75, .2))
    for s in (-1, 1):
        b.box(s * .35, .8, .12, .12, .16, 2.5, "steel", DGR)
    b.part("forks", (0, .95, .1), "mast")
    b.box(0, .95, .15, 1, .08, .9, "steel", DGR)
    for s in (-1, 1):
        b.box(s * .3, 1.55, .1, .14, 1.2, .06, "steel", STL)
    b.part("base")


def telehandler(b):
    b.box(0, -.2, .8, 1.6, 4, .7, "paint", YEL)
    cab(b, -.6, .1, 1.1, .9, 1.5, 1.5)
    lamps(b, 1.85, 1.2, .65)
    axles(b, 2, ((1.3, 0), (-1.6, 0)), .62, .42, YEL)
    b.part("boom", (.35, -1.9, 1.8))
    b.beam((.35, -2, 1.8), (.35, 2.6, 1.5), .42, .46, "paint", YEL)
    b.part("inner", (.35, -1.5, 1.8), "boom")
    b.beam((.35, -1.5, 1.8), (.35, 3.1, 1.45), .3, .32, "steel", GRY)
    b.box(.35, 3.2, .5, 1.1, .12, 1.1, "steel", DGR)
    for s in (-1, 1):
        b.box(.35 + s * .35, 3.8, .5, .14, 1.2, .07, "steel", STL)
    b.part("base")


def hoist(b, x, y, z, L, parent):
    """Rope and hook block; the rope is one metre long and is stretched at run time."""
    b.part("rope", (x, y, z), parent).ghost()
    for s in (-.12, .12):
        b.cyl((x + s, y, z - L), (x + s, y, z), .03, "steel", DGR, n=5)
    b.part("hook", (x, y, z - L), parent)
    b.box(x, y, z - L - .7, .45, .35, .7, "paint", YEL)
    b.ring(x, y, z - L - 1.02, .24, .07, "steel", DGR, "y", 12, 6, -2.2, 2.2)
    b.ghost(False).part("base")


def mobile_crane(b):
    b.box(0, 0, 1, 2.6, 11, .7, "paint", YEL)
    cab(b, -.6, 4.7, 1.2, 1.3, 1.6, 1.6)
    lamps(b, 5.55, 1.3, 1)
    for y in (-4.6, 3.1):
        for s in (-1, 1):
            b.beam((s * 1.3, y, 1.1), (s * 2.9, y, 1.1), .28, .28, "paint", DGR)
            b.cyl((s * 2.9, y, 0), (s * 2.9, y, 1.2), .12, "steel", STL)
            b.box(s * 2.9, y, 0, .7, .7, .08, "steel", DGR)
    axles(b, 2.3, ((4.2, 0), (1.6, 0), (-1.8, 0), (-3.2, 0)), .62, .42, STL)
    b.part("house", (0, -1, 1.7))
    b.cyl((0, -1, 1.7), (0, -1, 2), 1, "steel", DGR, n=18)
    b.box(.2, -2, 2, 2, 3.4, 1, "paint", YEL)
    cab(b, -1.35, -.2, 2, 1, 1.6, 1.6)
    b.part("boom", (.2, -2.6, 3), "house")
    b.beam((.2, -2.8, 3.1), (.2, 6.5, 3.4), .75, .85, "paint", YEL)
    b.part("inner", (.2, -2.2, 3.1), "boom")
    b.beam((.2, -2.2, 3.12), (.2, 7.4, 3.43), .55, .62, "paint", WHT)
    hoist(b, .2, 7.2, 3.1, 1, "inner")


def crawler_crane(b):
    for s in (-1, 1):
        crawler(b, s * 2.3, 7, 1.3, .95)
    b.box(0, 0, .7, 3.8, 2.4, .6, "paint", DGR)
    b.part("house", (0, 0, 1.4))
    b.cyl((0, 0, 1.3), (0, 0, 1.6), 1.3, "steel", DGR, n=18)
    b.box(0, -1.6, 1.6, 3, 5, 1.7, "paint", RED)
    b.box(0, -4.4, 1.7, 3.2, 1, 1.8, "paint", DGR)
    cab(b, -1.9, .9, 1.6, 1.1, 1.7, 1.8, RED)
    b.part("boom", (0, 1, 2), "house")
    truss(b, (0, 1, 2), (0, 13, 22), 1.5, 1.5, RED, .11, 1.8)
    b.beam((0, -3, 5), (0, 13, 22.8), .05, .05, "steel", DGR)
    hoist(b, 0, 13.2, 22, 1, "boom")
