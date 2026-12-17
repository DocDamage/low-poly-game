"""Lifting gear, small vehicles, emergency vehicles and bikes. Forward is +y."""
from math import cos, pi, sin, tau
from kit.assets import asset
from kit.house import hook
from kit.running import *  # noqa: F401,F403
from .diggers import ram
from .haulers import C, axles, cab, lamps, truck
from .carriers_base import *  # noqa: F401,F403


def scissor(b):
    b.box(0, 0, .3, 1.3, 2.6, .5, "paint", BLU)
    axles(b, 1.2, ((.95, 0), (-.95, 0)), .28, .2, STL)
    b.part("legs", (0, 0, .8))
    for k in range(4):
        for s in (-1, 1):
            b.beam((s * .5, -1.1, .85 + k * .16), (s * .5, 1.1, .95 + k * .16), .07, .09, "paint", ORG)
    b.part("deck", (0, 0, 1.5))
    b.box(0, 0, 1.5, 1.4, 2.7, .1, "steel", STL)
    rail(b, [(-.68, -1.3, 1.6), (.68, -1.3, 1.6), (.68, 1.3, 1.6), (-.68, 1.3, 1.6)], closed=True)
    b.part("base")


def mtb(b, c=TEA):
    hub, seat, head, r = (0, -.1, .3), (0, -.28, .88), (0, .42, .86), .34
    for p, q in ((hub, seat), (seat, head), (hub, head), (hub, (0, -.52, r)), (seat, (0, -.52, r)), (head, (0, .58, r))):
        b.cyl(p, q, .022, "paint", c, n=7)
    b.box(0, -.32, .92, .13, .26, .06, "rubber", BLK)
    b.cyl((-.36, .38, 1), (.36, .38, 1), .016, "steel", BLK, n=6)
    b.ring(0, -.1, .3, .09, .012, "steel", STL, "x", 14, 4)
    hook(b, "seat", 0, -.2, 1.3)
    for n, y in (("w0", .58), ("w1", -.52)):
        b.part(n, (0, y, r))
        b.ring(0, y, r, r - .03, .032, "rubber", BLK, "x", 22, 6)
        for k in range(8):
            b.beam((0, y, r), (0, y + (r - .04) * cos(tau * k / 8), r + (r - .04) * sin(tau * k / 8)), .008, .008, "steel", STL)
    b.part("base")


def quadbike(b, c=RED):
    b.box(0, 0, .45, .5, 1.5, .3, "paint", c)
    b.box(0, -.2, .75, .4, .8, .14, "fabric", BLK)
    for s in (-1, 1):
        for y in (.55, -.55):
            b.box(s * .42, y, .68, .4, .62, .07, "paint", c)
    b.cyl((-.4, .4, 1.02), (.4, .4, 1.02), .02, "steel", BLK, n=6)
    lamps(b, .82, .72, .2, .07)
    hook(b, "seat", 0, -.1, 1.25)
    axles(b, .9, ((.55, 0), (-.55, 0)), .3, .26, STL)


def buggy(b, c=ORG):
    b.box(0, 0, .42, 1.3, 2.8, .14, "steel", DGR)
    b.prism([(.6, .5), (1.6, .5), (1.6, .65), (.7, 1)], -.5, .5, "paint", c, "x")
    for s in (-1, 1):
        for p, q in (((s * .7, 1, .7), (s * .6, .3, 1.75)), ((s * .6, .3, 1.75), (s * .6, -.6, 1.75)), ((s * .6, -.6, 1.75), (s * .7, -1.4, .7)), ((s * .7, 1, .7), (s * .7, -1.4, .7))):
            b.cyl(p, q, .04, "paint", c, n=8)
        b.box(s * .33, -.35, .55, .5, .5, .8, "fabric", BLK)
    for y in (.3, -.6):
        b.cyl((-.6, y, 1.75), (.6, y, 1.75), .04, "paint", c, n=8)
    b.box(0, .3, 1.82, 1, .1, .12, "glow", LIT)
    motor(b, 0, -1.2, .55, .25, .6, DGR)
    hook(b, "seat", -.33, -.3, 1.35)
    axles(b, 1.7, ((1.15, 0), (-1.2, 0)), .45, .34, STL)


def boxvan(b, L, c, stripe, words, light):
    b.box(0, -1, 1.1, 2.5, L - 2.2, 2, "paint", c)
    for s in (-1, 1):
        b.box(s * 1.26, -1, 1.7, .03, L - 2.3, .4, "paint", stripe, bev=0)
        text(b, words, s * 1.3, -1, 2.5, .45, s * pi / 2, stripe)
        b.box(s * .6, -L / 2 - .02, 1.2, 1.1, .04, 1.8, "paint", c)
    b.box(0, L / 2 - 1, 3.2, 1.6, .3, .2, "glow", light)


asset(C, "forklift", forklift)
asset(C, "telehandler", telehandler)
asset(C, "mobile_crane", mobile_crane)
asset(C, "crawler_crane", crawler_crane)
asset(C, "scissor_lift", scissor)
asset(C, "mountain_bike", mtb)
asset(C, "quad_bike", quadbike)
asset(C, "offroad_buggy", buggy)
asset(C, "ambulance", truck, WHT, lambda b, L: boxvan(b, L, WHT, RED, "MINE RESCUE", "4aa8ff"), 6.4)
asset(C, "explosives_van", truck, ORG, lambda b, L: boxvan(b, L, ORG, BLK, "EXPLOSIVES", "ffb02e"), 6.4)
