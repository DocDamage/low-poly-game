"""Excavators, loaders, dozers and drills with articulated parts. Forward is +y."""
from math import cos, pi, sin, tau
from kit.assets import asset
from kit.running import *  # noqa: F401,F403
from kit.stones import rock
from .haulers import C, axles, cab, lamps
from .diggers_base import *  # noqa: F401,F403


def dozer(b):
    for s in (-1, 1):
        crawler(b, s * 1.3, 4.6, 1.2, .7)
    b.box(0, .6, .8, 1.7, 2.8, 1.3, "paint", YEL)
    cab(b, 0, -.9, 1.9, 1.9, 1.7, 1.6)
    b.cyl((.45, .9, 2.1), (.45, .9, 3.2), .1, "steel", DGR)
    lamps(b, 2.02, 1.8, .6, .12)
    b.part("blade", (0, -.3, .7))
    n = 8
    b.prism([(3 - .32 * sin(pi * i / n), .05 + 1.45 * i / n) for i in range(n + 1)] + [(2.86 - .32 * sin(pi * i / n), .05 + 1.45 * i / n) for i in range(n, -1, -1)], -2.2, 2.2, "steel", GRY, "x")
    for s in (-1, 1):
        b.beam((s * 1.8, -.3, .6), (s * 1.8, 2.8, .5), .2, .3, "paint", YEL)
    b.part("ripper", (0, -2.2, 1.2))
    b.box(0, -2.7, 1, 1.6, .4, .4, "paint", YEL)
    for x in (-.6, 0, .6):
        b.prism([(-2.6, 1.2), (-2.95, 1.2), (-3.05, .35), (-2.7, .1), (-2.75, .6)], x - .09, x + .09, "steel", DGR, "x")
    b.part("base")


def grader(b):
    b.beam((0, -1.5, 1.8), (0, 4, 1.9), .5, .5, "paint", YEL)
    b.box(0, -2.9, 1, 1.9, 2.5, 1.2, "paint", YEL)
    cab(b, 0, -1, 1.8, 1.8, 1.7, 1.8)
    lamps(b, 4.3, 1.9, .3, .12)
    axles(b, 2.1, ((3.8, 0), (-2.2, 0), (-3.7, 0)), .72, .42, YEL)
    b.part("blade", (0, 1, .9))
    b.ring(0, 1, 1, .75, .09, "steel", DGR)
    with b.at(0, 1, 0, .35):
        b.prism([(-.1, .08), (.12, .08), (.02, .45), (.12, .85), (-.1, .85), (-.16, .45)], -2, 2, "steel", GRY, "x")
    b.part("base")


def drill(b):
    for s in (-1, 1):
        crawler(b, s * 1.4, 5.4, 1.1, .6)
    b.box(0, -.4, 1.1, 2.9, 5.2, .35, "paint", YEL)
    b.box(.4, -1.8, 1.45, 2, 2.2, 1.6, "paint", YEL)
    cab(b, -.8, 1.1, 1.45, 1.2, 1.4, 1.8)
    for y in (-2.9, 2.6):
        for s in (-1, 1):
            b.cyl((s * 1.2, y, 0), (s * 1.2, y, 1.5), .12, "steel", STL)
            b.cyl((s * 1.2, y, 0), (s * 1.2, y, .1), .35, "steel", DGR)
    b.part("mast", (0, 2.2, 1.6))
    truss(b, (.5, 2.5, .6), (.5, 2.5, 13), .9, .9, YEL, .1, 1.3)
    b.part("bit", (.5, 2.05, 0), "mast")
    b.cyl((.5, 2.05, .2), (.5, 2.05, 11), .13, "steel", STL)
    b.lathe([(0, .05), (.25, .22), (.5, .2), (.55, .13)], (.5, 2.05, -.1), (.5, 2.05, 1), "steel", DGR, 10)
    b.box(.5, 2.05, 10.4, .8, .7, .8, "paint", RED)
    b.part("base")


def roller(b):
    b.box(0, -1.2, 1, 1.9, 2, 1, "paint", YEL)
    cab(b, 0, -.3, 1.3, 1.6, 1.4, 1.6)
    for s in (-1, 1):
        b.beam((s * 1.15, .4, .9), (s * 1.15, 2, .8), .14, .3, "paint", YEL)
    axles(b, 1.9, ((-1.7, 0),), .75, .5, YEL)
    b.part("drum", (0, 2, .8))
    b.cyl((-1.05, 2, .8), (1.05, 2, .8), .8, "steel", GRY, n=24)
    b.part("base")


asset(C, "excavator_120t", excavator)
asset(C, "excavator_mini", excavator, .38, ORG)
asset(C, "wheel_loader", loader)
asset(C, "bulldozer", dozer)
asset(C, "motor_grader", grader)
asset(C, "blast_hole_drill", drill)
asset(C, "soil_roller", roller)
