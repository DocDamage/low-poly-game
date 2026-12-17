"""Conveyors, transfer towers, stackers, silos and loading chutes. Parts starting belt_ scroll."""
import random
from math import cos, pi, sin, tau
from kit.assets import asset
from kit.house import hook
from kit.running import *  # noqa: F401,F403
from kit.stones import rock
from .crushing import frame, hopper
from .conveyors_base import *  # noqa: F401,F403


def stacker(b, L, rise):
    """Radial stacker: the whole boom turns on its tail pivot."""
    b.cyl((0, 0, 0), (0, 0, .6), .9, "concrete", CON, n=16)
    b.part("slew_boom", (0, 0, .6))
    p, q = Vector((0, 0, 1.8)), Vector((0, L, 1.8 + rise))
    truss(b, p + Vector((0, 0, -1)), q + Vector((0, 0, -1)), 1.8, 1.2, ORG, .11, 1.8)
    belt(b, p, q, load="a8623c", seed=5)
    y, z = L * .6, 1.8 + rise * .6 - 1
    for s in (-1, 1):
        b.beam((s * .9, y, z), (s * 2.6, y, .6), .2, .2, "paint", ORG)
        wheel(b, s * 2.6, y, .6, .6, .4, YEL, False)
    b.beam((-2.6, y, .7), (2.6, y, .7), .2, .2, "paint", ORG)
    b.box(0, L + .5, rise + .6, 1.6, 1, 1.5, "paint", DGR)
    b.part("base")


def silo(b, r, h, c, m, words, lift=4.0):
    for k in range(6):
        a = tau * k / 6
        b.box(r * .8 * cos(a), r * .8 * sin(a), 0, .5, .5, lift + .4, "concrete", CON)
    b.lathe([(0, .5), (1.6, r * .7), (2.1, r), (h, r), (h + r * .3, r * .25), (h + r * .34, .1)], (0, 0, lift - 1.6), (0, 0, lift), m, c, 24)
    for k in range(int(h / 3)):
        b.ring(0, 0, lift + 1 + k * 3, r, .07, "steel", GRY, n=24)
    ladder(b, 0, -r - .02, 0, lift + h - 1.4, 0)
    rail(b, [(r * .8 * cos(tau * k / 8), r * .8 * sin(tau * k / 8), lift + h - 1.5) for k in range(8)], closed=True, kick=False)
    with b.at(0, 0, 0, pi / 4):
        text(b, words, 0, -r - .06, lift + h * .55, min(1.0, 4.6 / len(words)), 0, WHT if c != WHT else NAV)
    b.box(0, 0, lift - 2.1, .9, .9, .6, "steel", DGR)


def chute(b, h, tele, c):
    frame(b, 4.6, 3.4, h, c, .3)
    hopper(b, 3, 2.6, 1.6, h + .3, c)
    b.part("lift_spout", (0, 0, h))
    for k in range(3 if tele else 1):
        b.lathe([(0, .5 - k * .06), (.9, .56 - k * .06)], (0, 0, h - .7 - k * .75), (0, 0, h), "rubber" if tele else "steel", BLK if tele else GRY, 14)
    b.part("base")
    rail(b, [(-2.9, -2.4, h + .25), (2.9, -2.4, h + .25), (2.9, 2.4, h + .25), (-2.9, 2.4, h + .25)], closed=True)
    ladder(b, 2.9, 1.2, 0, h + .3, pi / 2)
    hook(b, "use", 0, -3.4, 0, use="chute")


def tripper(b):
    for s in (-1, 1):
        b.box(s * 1.5, 0, 0, .2, 4, .35, "steel", DGR)
        b.prism([(-2, .35), (2, .35), (.6, 2.6), (.2, 2.6)], s * 1.2 - .06, s * 1.2 + .06, "paint", ORG, "x")
    b.part("spinx_drum", (0, .4, 2.4)).cyl((-1, .4, 2.4), (1, .4, 2.4), .35, "rubber", BLK, n=16)
    b.part("base")
    for s in (-1, 1):
        b.beam((s * 1, .6, 1.8), (s * 2.5, .6, .6), .8, .5, "steel", GRY)


def small(b, kind):
    if kind == "scraper":
        b.beam((-1, 0, .6), (1, 0, .6), .1, .1, "steel", STL)
        for k in range(5):
            b.box(-.6 + k * .3, 0, .62, .26, .05, .28, "rubber", ORG)
    elif kind == "weigher":
        b.box(0, 0, 0, 2, .6, .3, "paint", BLU)
        b.cyl((-.8, 0, .42), (.8, 0, .42), .1, "steel", STL)
        b.box(1.3, 0, 0, .12, .12, 1.4, "paint", DGR)
        b.box(1.3, -.02, 1.3, .5, .2, .4, "screen", "ffffff", bev=0)
    elif kind == "diverter":
        hopper(b, 1.8, 1.4, 1.2, 1.6, YEL)
        for s in (-1, 1):
            b.beam((s * .2, 0, 1.6), (s * 1.3, 0, 0), .8, .7, "steel", GRY)
        b.part("rock_gate", (0, 0, 1.5)).box(0, 0, .9, .08, .7, .7, "paint", RED)
        b.part("base")
    elif kind == "estop":
        b.box(0, 0, 0, .08, .08, 1.1, "paint", YEL)
        b.box(0, 0, 1.05, .22, .14, .3, "paint", YEL)
        b.cyl((0, -.07, 1.2), (0, -.14, 1.2), .07, "paint", RED, n=10)
    else:
        b.box(0, 0, 0, 3, 1, .12, "steel", GRY)
        rail(b, [(-1.5, .5, .1), (1.5, .5, .1)])
        stairs(b, -1.9, -.1, -1.2, 1.2, 1.4, .9, pi / 2)


def dome(b):
    b.lathe([(0, 14), (3, 13.6), (7, 11), (10, 6.5), (11.4, 1.6)], m="paint", c=WHT, n=28, cap=False)
    b.lathe([(0, 13.8), (3, 13.4), (7, 10.8), (10, 6.3), (11.4, 1.5)][::-1], m="paint", c=LGR, n=28, cap=False)
    b.cyl((0, 0, 11.2), (0, 0, 12.2), 1.8, "paint", BLU, n=14)
    for k in range(14):
        a = tau * k / 14
        b.beam((13.9 * cos(a), 13.9 * sin(a), 0), (13.5 * cos(a), 13.5 * sin(a), 3.1), .3, .3, "paint", BLU)


for kind in ("truss", "covered", "ground"):
    for L, rise in ((12, 0), (24, 0), (12, 3.6), (24, 7.2)):
        asset(C, f"conveyor_{kind}_{L}{'_up' if rise else ''}", run, L, rise, kind)
asset(C, "conveyor_overland_48", run, 48, 0, "covered")
for k in ("drive", "tail", "take_up"):
    asset(C, f"pulley_{k}", pulley, k)
for h, c in ((8, BLU), (12, TEA), (16, ORG)):
    asset(C, f"transfer_tower_{h}", transfer, h, c)
for h in (4, 8, 12):
    asset(C, f"trestle_{h}", trestle, h)
asset(C, "radial_stacker_short", stacker, 16, 5)
asset(C, "radial_stacker_long", stacker, 28, 10)
for n, r, h, c, m, w in (("cement", 3.4, 12, WHT, "concrete", "CEMENT"), ("gravel", 4.2, 10, LGR, "concrete", "GRAVEL"), ("ore", 3.6, 14, "c0603a", "paint", "IRON ORE"), ("lime", 2.6, 10, BLU, "paint", "LIME"), ("sand", 3, 8, "e0b860", "paint", "SAND")):
    asset(C, f"silo_{n}", silo, r, h, c, m, w)
for n, h, t, c in (("truck", 6, False, YEL), ("rail", 5.4, True, ORG), ("silo", 4.6, True, TEA)):
    asset(C, f"loading_chute_{n}", chute, h, t, c)
asset(C, "belt_tripper", tripper)
for k in ("scraper", "weigher", "diverter", "estop", "crossover"):
    asset(C, f"belt_{k}", small, k)
asset(C, "stockpile_dome", dome)
asset(C, "reclaim_hopper", lambda b: (hopper(b, 5, 5, 2, 1.8, GRY), frame(b, 4, 4, 2, DGR, .3, deck=False), b.box(0, 0, .6, 1.4, 6, .5, "paint", YEL)))
