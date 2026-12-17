"""Hand tools, safety gear, lamps and site clutter (part one of 80 props)."""
from math import cos, pi, sin, tau
from kit.assets import asset
from kit.running import *  # noqa: F401,F403

C = "quarry_props"


def held(b, kind):
    """Tools lie along y with the working end at +y."""
    h = lambda L, r=.018, c=WOD: b.cyl((0, -L / 2, .04), (0, L / 2, .04), r, "wood", c, n=8)
    if kind == "pickaxe":
        h(.9)
        b.prism([(-.34, .36), (-.15, .43), (.15, .43), (.34, .36), (.15, .48), (-.15, .48)], .015, .065, "steel", GRY)
    elif kind == "shovel":
        h(1)
        b.prism([(-.12, .48), (.12, .48), (.13, .68), (0, .8), (-.13, .68)], .03, .05, "steel", GRY)
        b.beam((-.07, -.5, .04), (.07, -.5, .04), .03, .03, "wood", WOD)
    elif kind == "sledgehammer":
        h(.85)
        b.box(0, .42, 0, .22, .09, .09, "steel", DGR)
    elif kind == "crowbar":
        sweep(b, [(0, -.4, .03), (0, .35, .03), (.02, .43, .06), (.07, .45, .1)], .014, "paint", RED, 6)
    elif kind == "wrench":
        b.box(0, 0, 0, .05, .5, .025, "steel", STL)
        b.ring(0, .3, .012, .05, .02, "steel", STL, a0=2.2, a1=7.2, n=10)
    elif kind == "spanner_giant":
        b.box(0, 0, 0, .12, 1.5, .05, "steel", STL)
        b.ring(0, .85, .025, .16, .06, "steel", STL, a0=2.2, a1=7.2, n=12)
        b.ring(0, -.85, .025, .13, .045, "steel", STL, n=12)
    elif kind == "grease_gun":
        b.cyl((0, -.2, .05), (0, .2, .05), .035, "paint", ORG)
        sweep(b, [(0, .2, .05), (0, .35, .05), (.1, .45, .05)], .01, "rubber", BLK, 6)
        b.beam((0, -.1, .09), (0, .18, .12), .02, .02, "steel", STL)
    elif kind == "hand_drill":
        b.box(0, 0, .12, .08, .28, .1, "paint", TEA)
        b.box(0, -.08, 0, .07, .08, .14, "rubber", BLK)
        b.cyl((0, .14, .17), (0, .36, .17), .01, "steel", STL, n=6)
    elif kind == "theodolite":
        for k in range(3):
            b.beam((0, 0, 1.3), (.5 * cos(tau * k / 3), .5 * sin(tau * k / 3), 0), .04, .05, "wood", YEL)
        b.box(0, 0, 1.3, .18, .2, .26, "paint", ORG)
        b.cyl((0, -.14, 1.46), (0, .16, 1.46), .05, "steel", BLK)
    elif kind == "geiger":
        b.box(0, 0, 0, .2, .14, .14, "paint", YEL)
        b.box(0, -.02, .14, .12, .08, .01, "screen", "ffffff", bev=0)
        b.cyl((.2, -.1, .04), (.2, .12, .04), .025, "steel", STL)


def safety(b, kind):
    if kind.startswith("hardhat"):
        c = {"hardhat_yellow": YEL, "hardhat_white": WHT, "hardhat_red": RED}[kind]
        b.lathe([(0, .17), (.02, .145), (.09, .135), (.15, .08), (.165, .01)], m="paint", c=c, n=14)
        b.box(0, .14, 0, .18, .1, .015, "paint", c)
        b.beam((0, -.12, .12), (0, .1, .15), .04, .03, "paint", c)
    elif kind == "cone":
        b.box(0, 0, 0, .42, .42, .04, "rubber", BLK)
        b.lathe([(.04, .15), (.3, .1), (.3, .1), (.46, .07), (.7, .025)], m="paint", c=ORG, n=12)
        b.lathe([(0, .104), (.14, .078)], (0, 0, .3), (0, 0, 1), "paint", WHT, 12, False)
    elif kind == "barrier":
        for s in (-1, 1):
            b.box(s * .8, 0, 0, .06, .5, .06, "paint", DGR)
            b.box(s * .8, 0, 0, .05, .05, 1.1, "paint", DGR)
        for k in range(6):
            b.box(-.83 + k * .33, 0, .72, .33, .04, .25, "paint", RED if k % 2 else WHT, bev=0)
    elif kind == "jersey":
        b.prism([(-.3, 0), (.3, 0), (.3, .12), (.12, .35), (.08, .85), (-.08, .85), (-.12, .35), (-.3, .12)], -1.5, 1.5, "concrete", CON, "y")
        b.box(.1, 0, .6, .02, 2.4, .12, "paint", ORG, bev=0)
    elif kind == "extinguisher":
        b.lathe([(0, .08), (.42, .08), (.5, .03), (.56, .03)], m="paint", c=RED, n=12)
        sweep(b, [(.03, 0, .53), (.13, 0, .45), (.12, 0, .2)], .015, "rubber", BLK, 6)
        b.box(0, 0, .55, .05, .16, .03, "steel", BLK)
    elif kind == "fire_point":
        b.box(0, 0, 0, 1.3, .3, 1.7, "paint", RED)
        for x in (-.35, 0, .35):
            b.lathe([(0, .1), (.2, .13)], (x, -.2, .8), (x, -.2, 1), "steel", STL, 10)
        sign(b, "FIRE POINT", 0, 0, 1.75, 1.3, .3, 0, RED)
    elif kind == "eyewash":
        b.cyl((0, 0, 0), (0, 0, .9), .04, "paint", GRN)
        b.lathe([(0, .06), (.1, .2)], (0, 0, .88), (0, 0, 1), "steel", STL, 12)
        sign(b, "EYE WASH", 0, .05, 1.2, .6, .25, 0, GRN)
    elif kind == "stretcher":
        for s in (-1, 1):
            b.cyl((s * .28, -1.05, .2), (s * .28, 1.05, .2), .02, "steel", STL, n=6)
        b.box(0, 0, .19, .54, 1.7, .04, "fabric", ORG)
    elif kind == "vest_rack":
        b.box(0, 0, 1.7, 1.6, .06, .08, "wood", WOD)
        for k in range(5):
            c = (ORG, YEL)[k % 2]
            b.box(-.62 + k * .31, 0, .95, .26, .1, .72, "fabric", c)
            b.box(-.62 + k * .31, -.052, 1.15, .26, .01, .06, "fabric", WHT, bev=0)
        for s in (-1, 1):
            b.box(s * .78, 0, 0, .06, .06, 1.75, "wood", WOD)
    elif kind == "ppe_shelf":
        for z in (0, .6, 1.2, 1.8):
            b.box(0, 0, z, 1.6, .4, .04, "wood", WOD)
        for k in range(12):
            b.lathe([(0, .14), (.08, .13), (.15, .02)], (-.6 + (k % 4) * .4, 0, .04 + (k // 4) * .6), (-.6 + (k % 4) * .4, 0, 9), "paint", (YEL, WHT, RED, BLU)[k % 4], 10)
    elif kind == "rope_anchor":
        b.box(0, 0, 0, .9, .6, .12, "steel", DGR)
        for s in (-1, 1):
            b.cyl((s * .25, 0, .12), (s * .25, 0, .9), .05, "paint", RED)
        b.cyl((-.35, 0, .8), (.35, 0, .8), .06, "paint", RED)
        for k in range(4):
            b.ring(0, -.1, .22 + k * .05, .26 - k * .02, .025, "fabric", ORG)


def light(b, kind):
    if kind == "mast":
        b.box(0, 0, .3, 1.2, 1.8, .7, "paint", YEL)
        for s in (-1, 1):
            wheel(b, s * .7, 0, .3, .3, .2, STL, False)
        b.cyl((0, .6, 1), (0, .6, 7), .07, "steel", STL)
        for x in (-.5, .5):
            for z in (6.7, 7.3):
                b.box(x, .5, z, .6, .18, .45, "paint", DGR)
                b.box(x, .4, z + .05, .5, .03, .35, "glow", LIT, bev=0)
    elif kind == "street":
        b.cyl((0, 0, -.2), (0, 0, 7), .1, "paint", DGR, .06, 8)
        b.beam((0, 0, 6.9), (0, -1.5, 7.2), .08, .08, "paint", DGR)
        b.box(0, -1.6, 7.1, .3, .8, .12, "paint", DGR)
        b.box(0, -1.6, 7.06, .22, .6, .04, "glow", LIT, bev=0)
    elif kind == "flood":
        for s in (-1, 1):
            b.beam((s * .3, 0, 0), (0, 0, .7), .05, .05, "paint", YEL)
        b.box(0, 0, .7, .5, .16, .4, "paint", YEL)
        b.box(0, -.09, .74, .42, .02, .32, "glow", LIT, bev=0)
    elif kind == "lantern":
        b.cyl((0, 0, 0), (0, 0, .06), .1, "paint", RED)
        b.cyl((0, 0, .06), (0, 0, .24), .07, "glow", LIT)
        b.cyl((0, 0, .24), (0, 0, .3), .09, "paint", RED, .05)
        b.ring(0, 0, .34, .08, .01, "steel", STL, "y", 10, 4)
    elif kind == "beacon":
        b.cyl((0, 0, 0), (0, 0, .1), .16, "paint", DGR)
        b.cyl((0, 0, .1), (0, 0, .34), .12, "glow", ORG, .1)
    elif kind == "string":
        sweep(b, [(0, -5 + k, 0 - .25 * sin(pi * k / 10)) for k in range(11)], .012, "rubber", BLK, 4)
        for k in range(1, 10, 2):
            b.ball(0, -5 + k, -.12 - .25 * sin(pi * k / 10), .07, "glow", LIT, 8)


for k in ("pickaxe", "shovel", "sledgehammer", "crowbar", "wrench", "spanner_giant", "grease_gun", "hand_drill", "theodolite", "geiger"):
    asset(C, k, held, k, col=False)
for k in ("hardhat_yellow", "hardhat_white", "hardhat_red", "cone", "barrier", "jersey", "extinguisher", "fire_point", "eyewash", "stretcher", "vest_rack", "ppe_shelf", "rope_anchor"):
    asset(C, k, safety, k)
for k in ("mast", "street", "flood", "lantern", "beacon", "string"):
    asset(C, f"light_{k}", light, k, col=k in ("mast", "street"))
