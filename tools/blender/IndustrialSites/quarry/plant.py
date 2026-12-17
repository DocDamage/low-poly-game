"""Pumps, generators, fans, compressors and workshop machinery."""
from math import cos, pi, sin, tau
from kit.assets import asset
from kit.house import hook
from kit.running import *  # noqa: F401,F403
from .crushing import C
from .plant_base import *  # noqa: F401,F403


def powerpack(b):
    b.box(0, 0, .1, 1.6, 1, .8, "paint", BLU)
    motor(b, -.3, 0, .9, .28, .8, DGR)
    for k in range(4):
        sweep(b, [(.3 + k * .12, -.45, .85), (.3 + k * .12, -.8, .8), (.3 + k * .12, -1, .1)], .035, "rubber", BLK, 6)
        b.box(.3 + k * .12, -.4, .9, .07, .07, .22, "paint", RED)


def lift(b, w, L, posts):
    for x in (-w / 2, w / 2):
        for y in ((-L / 2, L / 2) if posts == 4 else (0,)):
            b.box(x, y, 0, .35, .45 if posts == 2 else .35, 3.4 if posts == 2 else 2.4, "paint", BLU)
    b.part("lift_deck", (0, 0, .15))
    for s in (-1, 1):
        if posts == 4:
            b.box(s * w * .27, 0, .15, w * .24, L, .14, "steel", YEL)
        else:
            for e in (-1, 1):
                b.beam((s * w / 2, 0, .25), (s * w * .2, e * 1.2, .25), .16, .12, "paint", YEL)
    b.part("base")
    b.box(-w / 2 - .3, 0, 1.1, .25, .4, .6, "paint", DGR)
    hook(b, "use", -w / 2 - 1.1, 0, 0, use="lift")


def machine(b, kind):
    b.box(0, 0, 0, 2.2 if kind == "lathe" else 1.2, 1, .8, "paint", GRN if kind != "press" else RED)
    if kind == "lathe":
        b.box(-.8, 0, .8, .6, .8, .65, "paint", GRN)
        b.part("spinx_chuck", (-.4, 0, 1.15)).cyl((-.5, 0, 1.15), (-.3, 0, 1.15), .22, "steel", STL)
        b.cyl((-.3, 0, 1.15), (.6, 0, 1.15), .07, "steel", GRY)
        b.part("base").box(.8, 0, .8, .35, .4, .5, "paint", GRN)
    elif kind == "press":
        for s in (-1, 1):
            b.box(s * .5, 0, .8, .18, .3, 1.8, "paint", RED)
        b.box(0, 0, 2.4, 1.3, .4, .4, "paint", RED)
        b.part("lift_ram", (0, 0, 1.4)).cyl((0, 0, 1.3), (0, 0, 2.4), .12, "steel", STL)
        b.part("base")
    elif kind == "drill":
        b.cyl((0, .25, .8), (0, .25, 2.4), .1, "steel", STL)
        b.box(0, .05, 1.8, .4, .9, .5, "paint", GRN)
        b.part("spinz_bit", (0, -.25, 1.5)).cyl((0, -.25, 1.25), (0, -.25, 1.8), .04, "steel", STL)
        b.part("base").box(0, -.2, 1, .7, .7, .08, "steel", GRY)
    elif kind == "grinder":
        b.box(0, 0, .8, .4, .3, .3, "paint", DGR)
        b.part("spinx_stones", (0, 0, 1.1))
        for s in (-1, 1):
            b.cyl((s * .3, 0, 1.1), (s * .42, 0, 1.1), .22, "rock", LGR)
        b.part("base")
    else:
        b.box(0, .2, .8, .9, .5, .7, "paint", ORG)
        sweep(b, [(.3, -.3, .9), (.6, -.6, .5), (.9, -.7, .05), (1.3, -.4, .05)], .03, "rubber", BLK, 6)
        b.cyl((-.9, .1, 0), (-.9, .1, 1.5), .14, "paint", TEA)
    hook(b, "use", 0, -1.2, 0, use="bench")


def vessel(b, r, h, c, words, up=True):
    if up:
        b.lathe([(0, r), (h, r), (h + r * .25, r * .7), (h + r * .36, .1)], m="paint", c=c, n=22)
        ladder(b, 0, -r - .02, .2, h + .6, 0)
        for z in (h * .33, h * .66):
            b.ring(0, 0, z, r, .05, "steel", DGR)
        text(b, words, r * .72, -r * .78, h * .6, .6, pi / 4, WHT)
    else:
        for y in (-h * .3, h * .3):
            b.box(0, y, 0, r * 1.5, .4, r * .8, "concrete", CON)
        b.lathe([(0, r * .5), (r * .3, r), (h - r * .3, r), (h, r * .5)], (0, -h / 2, r * 1.4), (0, 0, r * 1.4), "paint", c, 20)
        text(b, words, -r - .02, 0, r * 1.4, .6, -pi / 2, WHT)
        b.box(0, 0, r * 2.35, .8, 1.6, .1, "steel", GRY)


def weighbridge(b):
    b.box(0, 0, -.2, 5, 18, .35, "concrete", CON)
    b.part("shake_plate", (0, 0, .16)).box(0, 0, .15, 4.4, 16, .12, "steel", GRY)
    b.part("base")
    for s in (-1, 1):
        b.box(s * 2.5, 0, .15, .25, 17.6, .3, "paint", YEL)
    b.box(-3.4, 8, 0, .25, .25, 3, "paint", DGR)
    b.box(-3.4, 7.9, 2.6, 1.8, .2, .9, "paint", BLK)
    text(b, "SCALE OK", -3.4, 7.78, 3.05, .32, 0, "ff9a3c", "glow")
    hook(b, "use", -3.4, 6.4, 0, use="weigh")


for n, f, a in (("pump_centrifugal", pump, (1, BLU)), ("pump_highlift", pump, (1.6, RED, True)), ("pump_dewatering", pump, (1.3, YEL)), ("pump_submersible", sump, ()), ("generator_container", genset, (6, GRN, "1.2 MW")), ("generator_trailer", genset, (3.4, YEL, "400 kW")), ("generator_portable", portable, ()),
                ("fan_main", fan, (1.9, 10, BLU)), ("fan_tunnel", fan, (.7, 8, YEL, False, 4)), ("fan_jet", fan, (.5, 7, ORG, False)), ("compressor", compressor, (.55, 2.4, ORG)), ("air_receiver", compressor, (.8, 3.4, BLU)), ("transformer_site", transformer, ()), ("hydraulic_powerpack", powerpack, ()),
                ("lift_four_post", lift, (3.6, 6, 4)), ("lift_two_post", lift, (3.4, 1, 2)), ("workshop_lathe", machine, ("lathe",)), ("workshop_press", machine, ("press",)), ("workshop_drill", machine, ("drill",)), ("workshop_grinder", machine, ("grinder",)), ("workshop_welder", machine, ("weld",)),
                ("water_tank", vessel, (2.2, 5, BLU, "WATER")), ("fuel_tank", vessel, (1.3, 6, RED, "DIESEL", False))):
    asset(C, n, f, *a)
