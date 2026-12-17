"""Interior pieces for the dam (part two): lounge, emergency room and the hidden laboratory. Each faces -y."""
from math import cos, pi, sin, tau
from kit.assets import asset
from kit.house import hook
from kit.running import *  # noqa: F401,F403
from quarry.interiors import chair, table
from .furnishings import C


def lounge(b, k):
    if k == "armchair":
        b.box(0, 0, .12, .9, .8, .32, "fabric", TEA)
        b.box(0, .33, .4, .9, .2, .6, "fabric", TEA)
        for s in (-1, 1):
            b.box(s * .42, 0, .12, .16, .8, .55, "fabric", TEA)
    elif k == "fireplace":
        b.box(0, .2, 0, 2.6, .6, 1.3, "rock", "9a9184")
        b.box(0, .25, 1.3, 1.5, .5, 1.6, "rock", "9a9184")
        b.box(0, -.12, .1, 1.1, .06, .75, "paint", BLK, bev=0)
        b.box(0, -.1, 1.3, 2.8, .5, .1, "wood", TIM)
        for j in range(3):
            b.lathe([(0, .12), (.15, .14), (.45, .01)], (-.25 + j * .25, -.2, .15), (-.25 + j * .25, -.2, 9), "glow", "ff9a3c", 6)
        hook(b, "light", 0, -.8, 1)
    elif k == "floor_lamp":
        b.cyl((0, 0, 0), (0, 0, .04), .16, "steel", DGR)
        b.cyl((0, 0, .04), (0, 0, 1.5), .02, "steel", BRS, n=6)
        b.lathe([(0, .24), (.3, .15)], (0, 0, 1.45), (0, 0, 9), "glow", LIT, 14)
    elif k == "jukebox":
        b.prism([(-.45, 0), (.45, 0), (.45, 1.1), (.3, 1.45), (0, 1.55), (-.3, 1.45), (-.45, 1.1)], -.3, .3, "wood", RED, "y")
        b.ring(0, -.31, 1, .36, .04, "glow", YEL, "y", 18, 4, -pi / 2, pi / 2)
        b.box(0, -.32, .3, .6, .03, .5, "glow", ORG, bev=0)
        hook(b, "use", 0, -1, 0, use="music")
    elif k == "pool_table":
        b.box(0, 0, .6, 1.4, 2.6, .22, "wood", TIM)
        b.box(0, 0, .82, 1.2, 2.4, .02, "fabric", "2f8a5a", bev=0)
        for i in (-.6, .6):
            for j in (-1.15, 1.15):
                b.box(i, j, 0, .14, .14, .6, "wood", TIM)
        for j in range(7):
            b.ball(-.2 + (j * .37) % .6, -.8 + (j * .61) % 1.6, .87, .03, "paint", (RED, YEL, WHT, BLU)[j % 4], 7)
    elif k == "bed_single":
        b.box(0, 0, .1, 1, 2, .3, "wood", WOD)
        b.box(0, 0, .4, .96, 1.95, .18, "fabric", WHT)
        b.box(0, -.3, .5, 1, 1.3, .12, "fabric", BLU)
        b.box(0, .75, .58, .6, .35, .12, "fabric", WHT)
        b.box(0, 1, .1, 1, .06, .95, "wood", WOD)
    elif k == "wardrobe":
        b.box(0, 0, 0, 1.4, .6, 2.1, "wood", WOD)
        for s in (-1, 1):
            b.box(s * .34, -.31, .1, .64, .02, 1.9, "wood", TIM)
            b.box(s * .06, -.34, 1, .03, .03, .14, "steel", BRS)
    elif k == "rug_waves":
        for j in range(6):
            b.box(0, -.75 + j * .3, 0, 2.6, .3, .02, "fabric", (BLU, WHT, TEA)[j % 3], bev=0)


def rescue(b, k):
    if k == "map_table":
        table(b, 2.6, 1.6, .85, TIM)
        b.box(0, 0, .85, 2.3, 1.3, .01, "paint", "cfe0c0", bev=0)
        b.prism([(-.2, -.6), (.2, -.6), (.5, .1), (.3, .6), (-.4, .6), (-.5, 0)], .86, .865, "paint", BLU)
        for j in range(5):
            b.lathe([(0, .03), (.1, .005)], (-.8 + j * .4, .3 * (-1) ** j, .86), (-.8 + j * .4, .3 * (-1) ** j, 9), "paint", (RED, YEL)[j % 2], 6)
        hook(b, "use", 0, -1.3, 0, use="jobs")
    elif k == "radio_desk":
        table(b, 1.8, .8)
        b.box(-.4, .15, .74, .7, .35, .45, "paint", DGR)
        for j in range(4):
            b.cyl((-.65 + j * .17, -.03, .95), (-.65 + j * .17, -.06, .95), .04, "steel", STL, n=8)
        b.box(.4, .1, .74, .5, .3, .3, "paint", BLK)
        b.cyl((.1, -.2, .74), (.1, -.2, 1), .015, "steel", BLK, n=6)
        b.ball(.1, -.2, 1.02, .035, "steel", STL, 8)
        chair(b, 0, -.8, pi, RED, True)
        hook(b, "use", 0, -1.2, 0, use="radio")
    elif k == "kit_shelf":
        for z in (0, .6, 1.2, 1.8):
            b.box(0, 0, z, 2, .5, .04, "steel", GRY)
        for s in (-1, 1):
            b.box(s * 1, 0, 0, .05, .5, 1.85, "steel", DGR)
        for j in range(9):
            b.box(-.65 + (j % 3) * .65, 0, .04 + (j // 3) * .6, .5, .36, .36, "fabric", (RED, ORG, WHT)[j % 3], bev=.05)
    elif k == "triage_bed":
        b.box(0, 0, .5, .8, 2, .14, "fabric", WHT)
        for x in (-.35, .35):
            for y in (-.8, .8):
                b.box(x, y, 0, .04, .04, .5, "steel", STL)
        b.box(.7, 0, 0, .03, 2.2, 1.9, "fabric", TEA, bev=0)
    elif k == "pole_slide":
        b.cyl((0, 0, 0), (0, 0, 5), .05, "steel", BRS, n=12)
        b.ring(0, 0, 3.4, .8, .05, "paint", YEL, n=20)


def secret(b, k):
    if k == "specimen_tube":
        b.cyl((0, 0, 0), (0, 0, .5), .6, "steel", DGR, n=18)
        b.cyl((0, 0, .5), (0, 0, 2.3), .5, "glass", "7affc8", n=18)
        b.cyl((0, 0, 2.3), (0, 0, 2.7), .6, "steel", DGR, n=18)
        b.lathe([(0, .02), (.3, .16), (.7, .12), (1, .02)], (0, 0, .9), (0, 0, 9), "leaf", "ff8a5c", 8)
        for j in range(5):
            b.lathe([(0, .04), (.5, .01)], (0, 0, 1), (.4 * cos(tau * j / 5), .4 * sin(tau * j / 5), .55), "leaf", "ff8a5c", 5)
    elif k == "holo_table":
        b.lathe([(0, .7), (.7, .5), (.8, .9), (.88, .9)], m="steel", c=DGR, n=20)
        b.ring(0, 0, .9, .8, .03, "glow", CYA, n=24, k=4)
        b.part("spinz_holo", (0, 0, 1.4))
        for j in range(5):
            b.ring(0, 0, 1.1 + j * .17, .55 * sin(pi * (j + .7) / 5.6), .012, "glow", CYA, n=20, k=4)
        b.part("base")
        hook(b, "use", 0, -1.4, 0, use="holo")
    elif k == "coil_engine":
        b.cyl((0, 0, 0), (0, 0, .5), 1.4, "concrete", "7d8a88", n=24)
        for j in range(3):
            b.ring(0, 0, .85 + j * .5, 1.05 - j * .16, .13, "steel", COP, n=26, k=8)
        b.cyl((0, 0, .5), (0, 0, 2.2), .22, "steel", STL)
        b.part("spinz_core", (0, 0, 2.5)).ball(0, 0, 2.5, .34, "glow", CYA, 14)
        b.ring(0, 0, 2.5, .5, .03, "steel", BRS, "x", 20, 4)
        b.part("base")
        hook(b, "use", 0, -2.1, 0, use="core")
        hook(b, "light", 0, -1.5, 2.4)
    elif k == "formula_board":
        b.box(0, 0, .8, 3, .08, 1.5, "paint", "2f4a40")
        for j, t in enumerate(("WATER + TIME = ?", "E = mgh (ask about h)", "DO NOT PRESS IT")):
            text(b, t, 0, -.05, 1.95 - j * .4, .2, 0, WHT)
    elif k == "archive_shelf":
        for z in (0, .55, 1.1, 1.65, 2.2):
            b.box(0, 0, z, 2, .5, .04, "steel", GRY)
        for j in range(20):
            b.box(-.8 + (j % 5) * .4, 0, .04 + (j // 5) * .55, .32, .42, .34, "paint", ("b98a55", "a67a48")[j % 2])
    elif k == "tape_computer":
        b.box(0, 0, 0, 2.2, .8, 2, "paint", TEA)
        for s in (-1, 1):
            b.part(f"spiny_reel{s}", (s * .5, -.42, 1.5)).cyl((s * .5, -.4, 1.5), (s * .5, -.46, 1.5), .32, "paint", WHT, n=18)
            for j in range(3):
                x, z = s * .5 + .18 * cos(tau * j / 3), 1.5 + .18 * sin(tau * j / 3)
                b.cyl((x, -.455, z), (x, -.47, z), .06, "paint", BLK, n=8)
            b.part("base")
        for j in range(24):
            b.box(-.9 + (j % 12) * .16, -.41, .6 + (j // 12) * .16, .07, .02, .07, "glow", (RED, YEL, "5aff8a")[j % 3], bev=0)


for f, ks in {lounge: ("armchair", "fireplace", "floor_lamp", "jukebox", "pool_table", "bed_single", "wardrobe", "rug_waves"),
              rescue: ("map_table", "radio_desk", "kit_shelf", "triage_bed", "pole_slide"),
              secret: ("specimen_tube", "holo_table", "coil_engine", "formula_board", "archive_shelf", "tape_computer")}.items():
    for k in ks:
        asset(C, k, f, k, col=k != "rug_waves")
for n, cc in (("blue", BLU), ("red", RED), ("cream", CRM)):
    asset(C, f"dining_chair_{n}", lambda b, cc: chair(b, 0, 0, 0, cc), cc)
