"""44 furnished-interior pieces. Each one faces -y and stands on z = 0."""
from math import cos, pi, sin, tau
from kit.assets import asset
from kit.house import hook
from kit.running import *  # noqa: F401,F403
from kit.stones import rock
from .interiors_more import *  # noqa: F401,F403


def office(b, kind):
    if kind == "filing":
        for k in range(3):
            b.box(-.5 + k * .5, 0, 0, .48, .6, 1.3, "paint", (GRY, LGR)[k % 2])
            for i in range(4):
                b.box(-.5 + k * .5, -.31, .2 + i * .31, .2, .03, .03, "steel", STL)
    elif kind == "bookshelf":
        b.box(0, .16, 0, 1.4, .03, 2, "wood", TIM)
        for s in (-1, 1):
            b.box(s * .7, 0, 0, .05, .35, 2, "wood", WOD)
        for z in (0, .5, 1, 1.5, 1.96):
            b.box(0, 0, z, 1.4, .35, .04, "wood", WOD)
        for k in range(36):
            b.box(-.6 + (k % 9) * .145, 0, .04 + .5 * (k // 9), .1 + .02 * (k % 3), .24, .28 + .05 * (k % 4), "fabric", (RED, BLU, GRN, CRM, ORG, NAV, TEA)[k * 5 % 7], bev=0)
    elif kind in ("shift_board", "notice_board"):
        b.box(0, 0, 1, 2.2, .05, 1.2, "paint", WHT if kind == "shift_board" else "b98a55")
        for k in range(12):
            b.box(-.85 + (k % 4) * .55, -.035, 1.12 + (k // 4) * .34, .42, .01, .24, "paint", (YEL, TEA, RED, WHT, ORG)[k * 3 % 5], .06 * (-1) ** k * (kind != "shift_board"), 0)
        text(b, "SHIFT BOARD" if kind == "shift_board" else "NOTICES", 0, -.03, 2.12, .13, 0, NAV)
        if kind == "shift_board":
            hook(b, "use", 0, -1.1, 0, use="jobs")
    elif kind == "plan_chest":
        b.box(0, 0, 0, 1.3, .9, .95, "wood", WOD)
        for k in range(6):
            b.box(0, -.46, .08 + k * .145, 1.2, .02, .12, "wood", TIM)
        for k in range(3):
            b.cyl((-.5, -.1 + k * .12, 1), (.5, -.1 + k * .12 + .05, 1), .04, "paint", WHT, n=8)
    elif kind == "cctv":
        b.box(0, 0, .9, 3, .1, 1.5, "paint", BLK)
        for k in range(8):
            b.box(-1.1 + (k % 4) * .73, -.06, .98 + (k // 4) * .7, .66, .01, .6, "screen", "ffffff", bev=0)
    elif kind == "server":
        b.box(0, 0, 0, .7, .9, 2, "paint", BLK)
        for k in range(10):
            b.box(0, -.46, .2 + k * .17, .6, .02, .12, "steel", DGR, bev=0)
            for i in range(4):
                b.box(-.22 + i * .08, -.475, .24 + k * .17, .03, .01, .03, "glow", ("5aff8a", CYA, YEL)[(i + k) % 3], bev=0)
    elif kind == "safe":
        b.box(0, 0, 0, .9, .8, 1.2, "paint", DGR)
        b.box(0, -.41, .1, .75, .05, 1, "paint", GRY)
        handwheel(b, .05, -.48, .65, .14, BRS, "y")
    elif kind == "sofa":
        b.box(0, 0, .1, 2.1, .85, .32, "fabric", ORG)
        b.box(0, .36, .4, 2.1, .2, .5, "fabric", ORG)
        for s in (-1, 1):
            b.box(s * .98, 0, .1, .2, .85, .55, "fabric", ORG)
            b.box(s * .45, -.05, .42, .82, .65, .14, "fabric", "ee8f4c")
    elif kind == "coffee_table":
        b.lathe([(.38, .5), (.44, .5)], m="wood", c=WOD, n=16)
        b.cyl((0, 0, 0), (0, 0, .4), .08, "steel", DGR)
        for k in range(3):
            b.box(.1, 0, .44 + k * .015, .22, .3, .012, "paint", (RED, TEA, YEL)[k], k * .4, 0)
    elif kind == "plant":
        b.lathe([(0, .18), (.4, .25)], m="tile", c=TEA, n=12)
        for k in range(11):
            a, h = k * 2.4, .6 + .08 * (k % 5)
            b.lathe([(0, .02), (h * .6, .09), (h, .01)], (0, 0, .38), (cos(a) * .6, sin(a) * .6, 1.2), "leaf", (GRN, "3f7440")[k % 2], 5)
    elif kind == "clock":
        b.cyl((0, 0, 2.2), (0, -.06, 2.2), .25, "paint", WHT, n=20)
        b.ring(0, -.06, 2.2, .25, .025, "paint", NAV, "y", 20, 4)
        b.beam((0, -.08, 2.2), (.1, -.08, 2.3), .03, .01, "paint", BLK)
        b.beam((0, -.08, 2.2), (0, -.08, 2.4), .02, .01, "paint", BLK)


def lab(b, kind):
    if kind == "bench":
        b.box(0, 0, 0, 2.6, .8, .86, "paint", WHT)
        b.box(0, 0, .86, 2.7, .85, .05, "tile", DGR)
        for k in range(7):
            b.lathe([(0, .05), (.12, .05), (.18, .02), (.24, .02)], (-1 + k * .16, .15, .91), (-1 + k * .16, .15, 3), "glass", (CYA, ORG, "a7e88f")[k % 3], 8)
        b.box(.9, .1, .91, .4, .4, .5, "paint", LGR)
        b.box(.9, -.11, 1.1, .28, .01, .22, "screen", "ffffff", bev=0)
        for k in range(4):
            rock(b, .1 + k * .14, -.15, .9, .06, .05, .06, k, ("a8623c", GRY, "d9c99f", "5b6167")[k], sub=1)
    elif kind == "microscope":
        table(b, .9, .6, .86, WHT, "paint")
        b.box(0, .05, .86, .2, .26, .04, "paint", BLK)
        b.beam((0, .14, .9), (0, .08, 1.2), .06, .05, "paint", WHT)
        b.cyl((0, 0, 1.0), (0, -.08, 1.32), .035, "paint", WHT)
        chair(b, 0, -.65, pi, GRY)
        hook(b, "use", 0, -1, 0, use="assay")
    elif kind == "sample_rack":
        for z in (0, .45, .9, 1.35, 1.8):
            b.box(0, 0, z, 2.2, .45, .04, "steel", GRY)
        for s in (-1, 1):
            b.box(s * 1.1, 0, 0, .05, .45, 1.85, "steel", DGR)
        for k in range(24):
            b.box(-.95 + (k % 6) * .38, 0, .04 + .45 * (k // 6), .28, .34, .12, "paint", CRM)
            rock(b, -.95 + (k % 6) * .38, 0, .14 + .45 * (k // 6), .1, .1, .1, k, ("a8623c", GRY, "cf9a45", "5b6167")[k % 4], sub=1)


def show(b, kind):
    if kind in ("case_fossil", "case_mineral"):
        b.box(0, 0, 0, 1.5, .8, .85, "wood", TIM)
        b.box(0, 0, .85, 1.46, .76, .6, "glass", GLS, bev=0)
        if kind == "case_fossil":
            sweep(b, [(.26 * (1 - k / 30) * cos(k * .55), .1, 1.12 + .26 * (1 - k / 30) * sin(k * .55)) for k in range(29)], .04, "rock", "7a5a3c", 6)
        for k in range(5 if kind == "case_mineral" else 0):
            b.lathe([(0, .07), (.2, .07), (.3, .01)], (-.5 + k * .25, 0, .86), (-.48 + k * .25, 0, 2), "glow", ("a56be0", "4fd08a", "ffc94d", "ff5a66", "4a8cff")[k], 6)
        sign(b, "ANCIENT SEA" if kind == "case_fossil" else "MINERALS", 0, -.42, .5, 1.1, .22)
        hook(b, "use", 0, -1.1, 0, use=kind)
    elif kind == "quarry_model":
        b.box(0, 0, 0, 2.6, 2.2, .8, "wood", WOD)
        for k in range(6):
            b.ring(0, 0, .95 - k * .05, .95 - k * .13, .07, "rock", ("cf9a45", "a8623c", "d9c99f")[k % 3], n=20, k=4)
        b.box(0, 0, .8, 2.5, 2.1, .06, "grass", "7fae5a")
        for k in range(3):
            b.box(-.6 + k * .5, -.85, .86, .16, .12, .1, "paint", (RED, YEL, BLU)[k])
        hook(b, "use", 0, -1.7, 0, use="model")
    elif kind == "gift_shelf":
        for z in (0, .5, 1, 1.5):
            b.box(0, 0, z, 1.8, .45, .04, "wood", WOD)
        for s in (-1, 1):
            b.box(s * .9, 0, 0, .05, .45, 1.9, "wood", TIM)
        for k in range(18):
            x, z = -.72 + (k % 6) * .29, .04 + .5 * (k // 6)
            if k % 3 == 0:
                b.lathe([(0, .1), (.06, .09), (.12, .01)], (x, 0, z), (x, 0, 9), "paint", YEL, 10)
            elif k % 3 == 1:
                b.box(x, 0, z, .2, .1, .1, "paint", ORG)
                b.cyl((x - .06, -.07, z + .03), (x - .06, .07, z + .03), .04, "rubber", BLK, n=8)
            else:
                mug(b, x, 0, z, TEA)
    elif kind == "till":
        b.box(0, 0, 0, 1.8, .7, 1, "wood", WOD)
        b.box(0, 0, 1, 1.9, .8, .05, "tile", WHT)
        b.box(.4, .1, 1.05, .4, .35, .22, "paint", DGR)
        b.box(.4, .12, 1.27, .3, .04, .2, "screen", "ffffff", bev=0)
        hook(b, "use", 0, -1, 0, use="shop")
    elif kind == "first_aid_bed":
        b.box(0, 0, .3, .85, 2, .3, "steel", STL)
        b.box(0, 0, .6, .8, 1.95, .12, "fabric", WHT)
        b.box(0, .75, .72, .55, .35, .1, "fabric", WHT)
        b.cyl((.6, .8, 0), (.6, .8, 1.8), .02, "steel", STL)
        b.box(.6, .8, 1.5, .15, .06, .25, "glass", GLS)


SETS = {desk: ("office", "reception", "dispatch", "drafting", "meeting"), food: ("canteen_table", "servery", "stove", "fridge", "sink", "vending", "coffee", "cooler"),
        wash: ("lockers", "locker_bench", "shower", "toilet", "basins", "bunks"), office: ("filing", "bookshelf", "shift_board", "notice_board", "plan_chest", "cctv", "server", "safe", "sofa", "coffee_table", "plant", "clock"),
        lab: ("bench", "microscope", "sample_rack"), show: ("case_fossil", "case_mineral", "quarry_model", "gift_shelf", "till", "first_aid_bed")}
for f, kinds in SETS.items():
    for k in kinds:
        asset(C, f"{f.__name__}_{k}", f, k)
for n, c in (("orange", ORG), ("teal", TEA)):
    asset(C, f"chair_{n}", lambda b, c: chair(b, 0, 0, 0, c), c)
asset(C, "stool", lambda b: (b.cyl((0, 0, .6), (0, 0, .66), .18, "wood", WOD), [b.beam((0, 0, .6), (.2 * cos(tau * k / 3), .2 * sin(tau * k / 3), 0), .04, .04, "steel", DGR) for k in range(3)]))
asset(C, "rug_stripes", lambda b: [b.box(-1.2 + k * .4, 0, 0, .4, 1.8, .02, "fabric", (ORG, CRM, TEA)[k % 3], bev=0) for k in range(7)], col=False)
