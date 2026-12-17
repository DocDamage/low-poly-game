"""Trucks. Forward is +y. Wheels are parts named w<axle><L|R>; w0 steers."""
from math import cos, pi, sin
from kit.assets import asset
from kit.house import hook
from kit.running import *  # noqa: F401,F403
from .haulers_base import *  # noqa: F401,F403


def tank(b, L, c, words, spray):
    b.lathe([(0, .7), (.15, 1), (L - 3.3, 1), (L - 3.15, .7)], (0, -L / 2 + .2, 2.05), (0, 0, 2.05), "paint", c, 18)
    for y in (-2.6, -.6):
        b.box(0, y, 1.02, 1.8, .3, .4, "paint", DGR)
    b.cyl((0, -1.5, 3), (0, -1.5, 3.25), .35, "steel", STL)
    for s in (-1, 1):
        text(b, words, s * 1.02, -1.2, 2.05, .5, s * pi / 2, WHT)
        b.beam((s * .7, -L / 2 + .3, 3), (s * .7, 1.2, 3), .05, .05, "paint", YEL)
        if spray:
            b.cyl((s * .9, -L / 2 - .1, .7), (s * 1.1, -L / 2 - .35, .6), .1, "steel", DGR, .18)
        else:
            b.ring(s * .95, -L / 2 + .9, 1.2, .3, .06, "rubber", BLK, "x")


def flat(b, L, sides):
    b.box(0, -1.1, 1.05, 2.5, L - 2.4, .16, "wood", WOD)
    b.box(0, L / 2 - 2.2, 1.2, 2.5, .1, 1.4, "paint", YEL)
    for s in (-1, 1) if sides else ():
        b.box(s * 1.22, -1.1, 1.2, .07, L - 2.4, .55, "paint", YEL)


def lowbed(b, L):
    b.box(0, 1.3, 1.05, 1.6, .9, .25, "steel", DGR)
    b.prism([(1.8, 1.3), (1.8, 1.65), (-.5, 1.65), (-1.6, .95), (-9, .95), (-9, .65), (-1.4, .65), (-.4, 1.3)], -1.45, 1.45, "paint", YEL, "x")
    for k in range(3):
        for s in (-1, 1):
            wheel(b, s * 1.15, -6.2 - k * 1.15, .42, .42, .5, STL, False)
    for s in (-1, 1):
        b.prism([(-9, .7), (-9, .95), (-9.3, 2.2), (-9.45, 2.2), (-9.3, .7)], s * .9 - .3, s * .9 + .3, "steel", GRY, "x")


def artic(b):
    b.box(0, 3.1, 1.2, 2.6, 2.8, 1.2, "paint", YEL)
    cab(b, 0, 2.6, 2.3, 1.7, 1.8, 1.7)
    b.box(0, 4.1, 2.4, 2.2, 1.1, .5, "paint", YEL)
    lamps(b, 4.65, 1.8, 1, .16)
    b.cyl((0, .9, .9), (0, .9, 1.9), .32, "steel", DGR)
    b.box(0, -1.9, 1.1, 1.1, 5, .5, "paint", DGR)
    axles(b, 2.6, ((3.2, 0), (-1.3, 0), (-3.1, 0)), .95, .75, YEL)
    b.part("bed", (0, -4, 1.7))
    b.prism([(-5, 2.5), (-4, 1.6), (.4, 1.75), (1, 3.2), (.75, 3.2), (.2, 2), (-4, 1.9), (-5, 2.8)], -1.5, 1.5, "steel", GRY, "x")
    for s in (-1, 1):
        b.prism([(-5, 2.5), (-4, 1.6), (.4, 1.75), (1, 3.3), (-5, 3)], s * 1.55 - .07, s * 1.55 + .07, "paint", YEL, "x")
    b.part("base")


def pickup(b, c, bar=True):
    for s in (-1, 1):
        b.box(s * .82, 0, .5, .3, 5, .62, "paint", c)
    b.box(0, 1.75, .55, 1.6, 1.4, .68, "paint", c)
    b.box(0, -1.4, .55, 1.5, 2, .12, "steel", DGR)
    b.box(0, -2.45, .55, 1.6, .08, .6, "paint", c)
    cab(b, 0, .35, .75, 1.75, 1.7, 1.15, c)
    lamps(b, 2.48, .85, .75, .1)
    lamps(b, -2.5, .85, .82, .07, True)
    b.box(0, 2.5, .42, 1.8, .16, .25, "paint", DGR)
    if bar:
        b.box(0, .35, 1.92, 1.1, .25, .12, "glow", "ffb02e")
        b.beam((.8, -2.3, 1), (.8, -2.3, 3), .03, .03, "paint", ORG)
        b.prism([(-2.3, 2.6), (-2.3, 3), (-2.75, 2.8)], .78, .82, "fabric", ORG, "x")
    axles(b, 1.7, ((1.6, 0), (-1.5, 0)), .42, .28, STL)


def bus(b):
    b.box(0, 0, .55, 2.5, 9, .9, "paint", YEL)
    b.box(0, 0, 1.45, 2.4, 8.8, .95, "glass", GLS, bev=0)
    for k in range(8):
        for s in (-1, 1):
            b.box(s * 1.21, -4.35 + k * 1.24, 1.45, .06, .12, .95, "paint", YEL, bev=0)
    b.box(0, 0, 2.4, 2.5, 9, .28, "paint", WHT)
    for k in range(6):
        for s in (-1, 1):
            b.box(s * .75, -3.6 + k * 1.1, .9, .85, .45, .95, "fabric", NAV)
    sign(b, "SHIFT BUS", 0, 4.53, 2.35, 1.8, .34, pi)
    lamps(b, 4.52, .9, .95)
    lamps(b, -4.52, .9, .95, .1, True)
    hook(b, "seat", -.6, 3.6, 1.6)
    axles(b, 2.2, ((3, 0), (-2.8, 1)), .5, .3, STL)


asset(C, "haul_truck_240t", haul)
asset(C, "articulated_dumper", artic)
asset(C, "water_truck", truck, BLU, lambda b, L: tank(b, L, BLU, "DUST CONTROL", True))
asset(C, "fuel_truck", truck, RED, lambda b, L: tank(b, L, RED, "DIESEL", False))
asset(C, "flatbed_truck", truck, GRN, lambda b, L: flat(b, L, True))
asset(C, "low_loader", truck, ORG, lowbed, 7)
asset(C, "quarry_pickup", pickup, ORG)
asset(C, "crew_bus", bus)
