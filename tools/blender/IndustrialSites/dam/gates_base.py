"""Gates, hoists, gantry cranes, big valves and the cable car: part 1 of 2."""
from math import cos, pi, sin, tau
from kit.assets import asset
from kit.house import hook
from kit.running import *  # noqa: F401,F403
from .turbines import C


def radial(b, w=10.6, h=13):
    """Spillway gate on trunnions. The whole gate is one part that swings about the trunnion pin."""
    b.part("swing_gate", (0, -11, 3))
    R, n = 11.5, 8
    v = []
    for i in range(n + 1):
        a = -.32 + 1.12 * i / n
        for r in (R, R - .25):
            v += [(x, -11 + r * cos(a), 3 + r * sin(a)) for x in (-w / 2, w / 2)]
    f = []
    for i in range(n):
        o = i * 4
        f += [(o, o + 4, o + 5, o + 1), (o + 2, o + 3, o + 7, o + 6), (o, o + 2, o + 6, o + 4), (o + 1, o + 5, o + 7, o + 3)]
    f += [(0, 1, 3, 2), (n * 4, n * 4 + 2, n * 4 + 3, n * 4 + 1)]
    b.add(v, f, "paint", TEA)
    for i in (1, 3, 5, 7):
        a = -.32 + 1.12 * i / n
        b.beam((-w / 2, -11 + (R - .5) * cos(a), 3 + (R - .5) * sin(a)), (w / 2, -11 + (R - .5) * cos(a), 3 + (R - .5) * sin(a)), .5, .4, "paint", "25797e")
    for s in (-1, 1):
        for i in (1, 4, 7):
            a = -.32 + 1.12 * i / n
            b.beam((s * (w / 2 - .6), -11, 3), (s * (w / 2 - 1), -11 + (R - .6) * cos(a), 3 + (R - .6) * sin(a)), .45, .5, "paint", "25797e")
        b.cyl((s * (w / 2 - 1.1), -11, 3), (s * (w / 2 + .1), -11, 3), .6, "steel", DGR, n=14)
    b.part("base")


def slide(b, w, h, c):
    for s in (-1, 1):
        b.box(s * (w / 2 + .2), 0, 0, .4, .5, h * 2 + .6, "steel", DGR)
    b.box(0, 0, h * 2 + .4, w + .8, .7, .4, "steel", DGR)
    b.part("lift_gate", (0, 0, 0)).box(0, 0, 0, w, .25, h, "paint", c)
    for k in range(int(h / .7)):
        b.box(0, -.18, .2 + k * .7, w, .14, .18, "paint", DGR, bev=0)
    b.cyl((0, 0, h), (0, 0, h * 2 + .3), .08, "steel", STL)
    b.part("base")
    b.box(0, 0, h * 2 + .8, .8, .8, .6, "paint", YEL)


def hoist(b, k):
    b.box(0, 0, 0, 5, 2, .25, "steel", DGR)
    b.part("spinx_drum", (0, 0, 1.1)).cyl((-1.3, 0, 1.1), (1.3, 0, 1.1), .6, "steel", GRY, n=20)
    for s in (-1, 1):
        b.ring(s * 1.35, 0, 1.1, .72, .07, "paint", RED, "x", 20, 5)
    b.part("base")
    for s in (-1, 1):
        b.box(s * 1.65, 0, .25, .3, 1, 1.2, "paint", YEL)
    motor(b, 2.4, .2, .25, .35, .9)
    if k:
        b.box(0, 0, 2.1, 5.2, 2.4, .12, "paint", TEA)
        for x in (-2.4, 2.4):
            for y in (-1, 1):
                b.box(x, y, .25, .12, .12, 1.9, "paint", TEA)


def bridge_crane(b, span, c, words):
    """Overhead crane: base rides rails along x, slidey_trolley runs across, lift_hook goes up and down. Origin at rail height."""
    for s in (-1, 1):
        b.box(0, s * span / 2, 0, 5.6, .7, .8, "paint", c)
        b.box(s * 1.8, 0, .6, .9, span, 1.5, "paint", c)
        text(b, words, s * 2.27, 0, 1.4, 1, s * pi / 2, BLK)
        rail(b, [(s * 2.4, -span / 2, 2.1), (s * 2.4, span / 2, 2.1)], .9, c, kick=False)
    glassbox(b, 0, -span / 2 + 2, -2, 2, 2, 2.2, c)
    b.part("slidey_trolley", (0, 0, 2.1))
    b.box(0, 0, 2.1, 3.4, 3, .4, "paint", RED)
    motor(b, 0, .9, 2.5, .4, 1.1)
    b.cyl((-.9, -.4, 3), (.9, -.4, 3), .5, "steel", GRY, n=18)
    b.part("rope", (0, 0, 2.1), "slidey_trolley").ghost()
    for s in (-.25, .25):
        b.cyl((s, 0, 1.1), (s, 0, 2.1), .04, "steel", DGR, n=5)
    b.part("hook", (0, 0, 1.1), "slidey_trolley")
    b.box(0, 0, .2, .9, .6, .9, "paint", YEL)
    b.ring(0, 0, -.25, .38, .12, "steel", DGR, "y", 14, 6, -2.2, 2.2)
    b.ghost(False).part("base")


def crest_gantry(b):
    """Travelling gantry on the dam crest."""
    for s in (-1, 1):
        for y in (-2.4, 2.4):
            b.beam((s * 3.4, y, .5), (s * 2.4, y, 11), .6, .6, "paint", YEL)
        b.box(s * 3.4, 0, .1, .8, 6.4, .7, "paint", DGR)
        for y in (-2.6, 2.6):
            b.cyl((s * 3.4 - .3, y, .35), (s * 3.4 + .3, y, .35), .35, "steel", GRY)
        b.beam((s * 3, -2.4, 5), (s * 3, 2.4, 5), .4, .4, "paint", YEL)
    b.box(0, 0, 11, 7, 6.4, .8, "paint", YEL)
    b.box(0, 3, 11.8, 4.4, 4, 2.6, "paint", YEL)
    b.box(0, 1, 12.6, 3.6, .06, 1, "glass", GLS, bev=0)
    b.part("slidey_boom", (0, 0, 11.8)).box(0, 2, 11.9, 1, 13, .9, "paint", ORG)
    b.part("rope", (0, 7.6, 11.9), "slidey_boom").ghost().cyl((0, 7.6, 10.9), (0, 7.6, 11.9), .05, "steel", BLK, n=5)
    b.part("hook", (0, 7.6, 10.9), "slidey_boom").box(0, 7.6, 10, .7, .5, .9, "paint", RED)
    b.ring(0, 7.6, 9.6, .3, .1, "steel", DGR, "y", 12, 5, -2.2, 2.2)
    b.ghost(False).part("base")
    ladder(b, 3.1, -2.9, .6, 11, 0, cage=True)
    sign(b, "TITAN 2 x 60 t", 0, -3.25, 11.1, 4.6, .6)


def valve(b, r, kind, c):
    if kind == "butterfly":
        b.ring(0, 0, r * 1.5, r, r * .18, "paint", c, "y", 26, 6)
        b.part("spinx_disc", (0, 0, r * 1.5)).cyl((0, -.08, r * 1.5), (0, .08, r * 1.5), r * .88, "steel", STL, n=24)
        b.part("base")
        b.box(r * 1.4, 0, r * 1.1, r * .6, r * .5, r * .8, "paint", YEL)
    elif kind == "sphere":
        b.ball(0, 0, r * 1.4, r * 1.2, "paint", c, 18)
        for s in (-1, 1):
            b.lathe([(0, r * .8), (r * .6, r * .8), (r * .6, r), (r * .75, r)], (0, s * r * .9, r * 1.4), (0, s * 99, r * 1.4), "paint", c, 18)
        b.box(r * 1.5, 0, r * 1, r * .5, r * .8, r * .8, "paint", YEL)
    elif kind == "needle":
        b.lathe([(0, r), (r, r * 1.3), (r * 2.6, r * 1.3), (r * 3.4, r * .7)], (0, -r * 1.6, r * 1.5), (0, 9, r * 1.5), "paint", c, 20)
        b.lathe([(0, r * .6), (r * .9, .02)], (0, r * 1.7, r * 1.5), (0, 9, r * 1.5), "steel", BRS, 14)
    elif kind == "gate":
        b.cyl((0, -r * 1.2, r * 1.2), (0, r * 1.2, r * 1.2), r * .8, "paint", c)
        b.box(0, 0, r * .5, r * 1.7, r * .7, r * 2.6, "paint", c)
        b.cyl((0, 0, r * 3), (0, 0, r * 4), r * .12, "steel", STL)
        handwheel(b, 0, 0, r * 3.9, r * .75)
    for s in (-1, 1):
        b.box(s * r * .7, 0, 0, r * .3, r * .8, r * .7, "concrete", CON)
    hook(b, "use", 0, -r * 1.2 - 1.2, 0, use="valve")
