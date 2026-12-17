"""Angling, diving, sailing, climbing and maintenance gear: part 1 of 2."""
from math import cos, pi, sin, tau
from kit.assets import asset
from kit.house import hook
from kit.running import *  # noqa: F401,F403

C = "dam_props"


def angling(b, k):
    if k in ("rod_fly", "rod_spin", "rod_big"):
        c = {"rod_fly": GRN, "rod_spin": RED, "rod_big": NAV}[k]
        b.cyl((0, -.3, 0), (0, .05, .02), .022, "wood", "c9a06a", n=8)
        b.cyl((0, .05, .02), (0, 2.4, .5), .012, "paint", c, .003, 6)
        b.cyl((-.05, -.05, -.06), (.05, -.05, -.06), .05, "steel", BRS, n=12)
    elif k == "rod_rack":
        b.box(0, 0, 0, 1.6, .4, .12, "wood", TIM)
        b.box(0, .1, 1, 1.6, .06, .1, "wood", TIM)
        for s in (-1, 1):
            b.box(s * .78, .1, 0, .06, .06, 1.1, "wood", TIM)
        for j in range(6):
            b.cyl((-.6 + j * .24, 0, .12), (-.6 + j * .24, .12, 2.3), .014, "paint", (RED, GRN, NAV)[j % 3], .004, 6)
    elif k == "tackle_box":
        b.box(0, 0, 0, .45, .25, .2, "paint", GRN)
        b.part("hinge_lid", (0, .12, .2)).box(0, 0, .2, .45, .25, .06, "paint", TEA)
        b.part("base")
    elif k == "bait_bucket":
        b.lathe([(0, .13), (.28, .17)], m="paint", c=ORG, n=14)
        b.cyl((0, 0, .24), (0, 0, .25), .15, "dirt", "6b4a38", n=12)
    elif k == "landing_net":
        b.ring(0, .5, .05, .25, .015, "wood", WOD, n=16)
        b.cyl((0, -.5, .05), (0, .25, .05), .018, "wood", WOD, n=6)
        b.lathe([(0, .24), (-.25, .12)], (0, .5, .05), (0, .5, 9), "fabric", LGR, 12, False)
    elif k.startswith("trophy"):
        from .sunken import fish
        b.prism([(.65 * cos(tau * j / 14), .34 * sin(tau * j / 14)) for j in range(14)], .02, .07, "wood", TIM, "y") if b.lod != "C" else None
        with b.at(0, -.06, 0, pi / 2):
            fish(b, .9, (BRS, "8fa85a")[k == "trophy_perch"], ORG, "carp" if k == "trophy_carp" else "perch")
    elif k == "scales":
        b.box(0, 0, 0, .5, .35, .2, "paint", WHT)
        b.box(0, -.18, .05, .3, .01, .12, "screen", "ffffff", bev=0)
        b.lathe([(0, .1), (.08, .28)], (0, 0, .2), (0, 0, 9), "steel", STL, 14)
    elif k == "podium":
        for x, h, n, c in ((0, .9, "1", BRS), (-1.1, .6, "2", STL), (1.1, .4, "3", "b5714a")):
            b.box(x, 0, 0, 1.05, 1, h, "wood", WOD)
            text(b, n, x, -.51, h * .55, .36, 0, c)


def diving(b, k):
    if k == "scuba_tank":
        b.lathe([(0, .08), (.03, .1), (.55, .1), (.63, .04), (.7, .03)], m="paint", c=YEL, n=14)
        b.box(0, 0, .68, .12, .05, .05, "steel", STL)
    elif k == "tank_rack":
        b.box(0, 0, 0, 1.8, .5, .1, "steel", DGR)
        b.box(0, .2, .5, 1.8, .05, .06, "steel", DGR)
        for j in range(6):
            b.lathe([(0, .1), (.55, .1), (.63, .04), (.7, .03)], (-.7 + j * .28, 0, .1), (-.7 + j * .28, 0, 9), "paint", (YEL, TEA)[j % 2], 12)
    elif k == "fins":
        for s in (-1, 1):
            b.prism([(s * .12 - .07, -.15), (s * .12 + .07, -.15), (s * .12 + .11, .4), (s * .12 - .11, .4)], 0, .03, "rubber", BLU)
    elif k == "mask":
        b.ring(0, 0, .08, .08, .02, "rubber", BLK, "y", 14, 5)
        b.box(0, -.01, .03, .14, .02, .1, "glass", GLS, bev=0)
    elif k == "helmet_brass":
        b.ball(0, 0, .25, .24, "steel", BRS, 16)
        b.ring(0, 0, .06, .24, .04, "steel", COP, n=18)
        b.cyl((0, -.2, .27), (0, -.27, .27), .1, "glass", GLS, n=12)
        b.ring(0, -.25, .27, .1, .02, "steel", BRS, "y", 14, 5)
        for s in (-1, 1):
            b.cyl((s * .2, 0, .27), (s * .27, 0, .27), .07, "glass", GLS, n=10)
    elif k == "wetsuit_rail":
        for s in (-1, 1):
            b.box(s * 1.1, 0, 0, .05, .5, .05, "steel", STL)
            b.box(s * 1.1, 0, 0, .04, .04, 1.8, "steel", STL)
        b.cyl((-1.1, 0, 1.78), (1.1, 0, 1.78), .02, "steel", STL, n=6)
        for j in range(5):
            b.box(-.8 + j * .4, 0, .55, .34, .12, 1.15, "rubber", BLK)
            b.box(-.8 + j * .4, -.065, .8, .06, .01, .9, "rubber", (ORG, CYA, YEL)[j % 3], bev=0)
    elif k == "dive_flag":
        b.cyl((0, 0, 0), (0, 0, 2.4), .03, "steel", WHT, n=6)
        b.box(.4, 0, 1.8, .8, .02, .55, "fabric", RED)
        b.beam((.02, -.015, 2.33), (.78, -.015, 1.82), .02, .1, "fabric", WHT)
    elif k == "underwater_torch":
        b.cyl((0, -.14, .05), (0, .1, .05), .035, "paint", YEL, n=10)
        b.cyl((0, .1, .05), (0, .18, .05), .055, "glow", LIT, n=10)


def sailing(b, k):
    if k == "lifejacket":
        for s in (-1, 1):
            b.box(s * .11, 0, 0, .18, .12, .5, "fabric", ORG, bev=.03)
        b.box(0, -.065, .2, .4, .01, .05, "fabric", BLK, bev=0)
    elif k == "lifejacket_rack":
        b.box(0, .1, 0, 2, .06, 2, "wood", WOD, bev=0)
        for j in range(8):
            for s in (-1, 1):
                b.box(-.72 + (j % 4) * .48 + s * .1, 0, .2 + (j // 4) * .9, .17, .12, .5, "fabric", (ORG, YEL)[j % 2], bev=.03)
    elif k == "lifebuoy":
        b.box(0, 0, 0, .1, .1, 1.5, "paint", WHT)
        b.ring(0, -.1, 1.1, .3, .07, "paint", RED, "y", 20, 6)
        for j in range(4):
            a = tau * j / 4 + .8
            b.box(.3 * cos(a), -.1, 1.1 + .3 * sin(a) - .08, .16, .16, .16, "paint", WHT, 0, 0)
    elif k.startswith("buoy"):
        c = {"buoy_red": RED, "buoy_green": GRN, "buoy_race": ORG}[k]
        if k == "buoy_race":
            b.lathe([(-.3, .7), (0, .9), (1.6, .7), (2.4, .1)], m="fabric", c=c, n=14)
            b.lathe([(0, .86), (.5, .8)], (0, 0, .6), (0, 0, 9), "fabric", WHT, 14, False)
        else:
            b.lathe([(-.5, .5), (0, .8), (.3, .8), (.5, .3)], m="paint", c=c, n=14)
            for j in range(3):
                b.beam((.3 * cos(tau * j / 3), .3 * sin(tau * j / 3), .4), (.1 * cos(tau * j / 3), .1 * sin(tau * j / 3), 1.8), .06, .06, "paint", c)
            b.ball(0, 0, 1.95, .16, "glow", c, 10)
    elif k == "boom_float":
        for j in range(4):
            b.cyl((0, -2.3 + j * 1.25, 0), (0, -1.2 + j * 1.25, 0), .3, "paint", ORG, n=12)
    elif k == "fuel_pump":
        b.box(0, 0, 0, .7, .5, 1.6, "paint", TEA)
        b.box(0, -.26, 1, .5, .01, .35, "screen", "ffffff", bev=0)
        sweep(b, [(.35, 0, 1.2), (.6, 0, .9), (.55, 0, .3), (.4, -.1, .8)], .025, "rubber", BLK, 6)
    elif k == "oars":
        for s in (-1, 1):
            b.cyl((s * .1, -1.1, .03), (s * .1, .7, .03), .025, "wood", WOD, n=6)
            b.box(s * .1, .9, .015, .16, .5, .03, "wood", RED)
    elif k == "rope_coil":
        for j in range(4):
            b.ring(0, 0, .04 + j * .05, .3 - j * .02, .03, "fabric", CRM, n=16, k=5)
    elif k == "anchor":
        b.cyl((0, 0, .1), (0, 0, 1.2), .05, "rust", DGR, n=8)
        b.ring(0, 0, 1.3, .12, .03, "rust", DGR, "y", 12, 5)
        b.ring(0, 0, .6, .5, .06, "rust", DGR, "y", 14, 5, pi * .55, pi * 1.45)
    elif k == "boat_trailer":
        for s in (-1, 1):
            b.beam((s * .8, -2, .6), (s * .3, 2.2, .6), .1, .12, "steel", STL)
            wheel(b, s * 1.05, -.9, .35, .35, .22, STL, False)
        b.beam((0, 2, .6), (0, 3, .5), .12, .12, "steel", STL)
