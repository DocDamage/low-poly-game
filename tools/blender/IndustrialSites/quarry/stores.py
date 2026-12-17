"""Yard stores, spares, signs and site furniture (part two of 80 props)."""
from math import cos, pi, sin, tau
from kit.assets import asset
from kit.house import hook
from kit.running import *  # noqa: F401,F403
from kit.stones import rock
from .tools import C
from .stores_base import *  # noqa: F401,F403


def yard(b, kind):
    if kind == "container":
        for x in range(12):
            for s in (-1, 1):
                b.box(-2.8 + x * .51, s * 1.2, .1, .4, .08, 2.4, "paint", TEA, bev=0)
        b.box(0, 0, 0, 6.06, 2.4, .14, "steel", DGR, bev=0)
        b.box(0, 0, 2.5, 6.06, 2.44, .1, "paint", TEA, bev=0)
        b.box(0, 0, .1, 6, 2.36, 2.4, "paint", "2b8085", bev=0)
        for s in (-1, 1):
            b.cyl((3.04, s * .3, .2), (3.04, s * .3, 2.4), .03, "steel", STL, n=6)
    elif kind == "skip":
        b.prism([(-1.2, 0), (1.2, 0), (1.9, 1.4), (-1.9, 1.4)], -.85, .85, "paint", YEL, "y")
        for k in range(6):
            rock(b, -1.2 + k * .5, (-1) ** k * .3, 1.1, .4, .4, .4, k, GRY, sub=1)
    elif kind == "fence":
        for k in range(3):
            b.box(-1.5 + k * 1.5, 0, 0, .06, .06, 2.4, "steel", STL)
        for k in range(14):
            b.box(0, 0, .15 + k * .15, 3, .015, .015, "steel", STL, bev=0)
            b.box(-1.4 + k * .215, 0, .1, .015, .015, 2.1, "steel", STL, bev=0)
        for z in (2.25, 2.4):
            b.beam((-1.5, 0, z), (1.5, 0, z), .03, .03, "rust", RST)
    elif kind == "gate":
        for s in (-1, 1):
            b.box(s * 4.4, 0, 0, .4, .4, 3, "concrete", CON)
        b.part("slide_gate", (0, .25, 0)).box(0, .25, .15, 8.4, .08, .15, "paint", YEL)
        b.box(0, .25, 2, 8.4, .08, .15, "paint", YEL)
        for k in range(22):
            b.box(-4.1 + k * .39, .25, .2, .05, .05, 1.9, "paint", YEL, bev=0)
        b.part("base")
    elif kind == "boom_gate":
        b.box(0, 0, 0, .4, .5, 1.1, "paint", YEL)
        b.part("rock_gate", (0, 0, 1)).box(2.7, 0, .95, 5.6, .08, .12, "paint", WHT)
        for k in range(5):
            b.box(.8 + k * 1.1, -.045, .94, .5, .02, .14, "paint", RED, bev=0)
        b.part("base")
        hook(b, "use", 0, -1.2, 0, use="gate")
    elif kind == "bench":
        for k in range(3):
            b.box(0, -.15 + k * .16, .45, 1.8, .13, .05, "wood", WOD)
        for k in range(2):
            b.box(0, .3, .65 + k * .18, 1.8, .05, .14, "wood", WOD)
        for s in (-1, 1):
            b.box(s * .75, 0, 0, .08, .5, .45, "steel", DGR)
            b.box(s * .75, .33, .4, .06, .05, .6, "steel", DGR)
    elif kind == "picnic":
        b.box(0, 0, .72, 1.8, .8, .06, "wood", WOD)
        for s in (-1, 1):
            b.box(0, s * .75, .44, 1.8, .28, .05, "wood", WOD)
            b.beam((s * .65, -.75, 0), (s * .65, .3, .72), .08, .08, "wood", TIM)
            b.beam((s * .65, .75, 0), (s * .65, -.3, .72), .08, .08, "wood", TIM)
    elif kind == "bin":
        b.lathe([(0, .24), (.8, .29), (.82, .31), (.9, .31)], m="paint", c=GRN, n=14)
    elif kind == "telescope":
        b.cyl((0, 0, 0), (0, 0, 1.2), .07, "paint", NAV)
        b.beam((0, .22, 1.3), (0, -.32, 1.42), .18, .2, "paint", STL)
        for s in (-1, 1):
            b.cyl((s * .07, -.35, 1.5), (s * .07, -.28, 1.49), .06, "glass", GLS, n=10)
    elif kind == "flag":
        b.cyl((0, 0, 0), (0, 0, 7), .06, "steel", WHT, .04, 8)
        b.prism([(0, 5.6), (1.2, 5.75), (2.2, 5.5), (2.2, 6.7), (1.2, 6.95), (0, 6.8)], -.015, .015, "fabric", ORG, "y")
    elif kind == "map_board":
        for s in (-1, 1):
            b.box(s * 1.1, 0, 0, .12, .12, 2.1, "wood", TIM)
        b.box(0, -.02, .9, 2.2, .06, 1.2, "paint", CRM)
        for k in range(6):
            b.ring(-.2, -.06, 1.5, .5 - k * .08, .015, "paint", (YEL, ORG, RED, RST, DGR, BLU)[k], "y", 18, 4)
        text(b, "IRONRIDGE QUARRY", 0, -.06, 2.0, .17, 0, NAV)
    elif kind == "bike_rack":
        for k in range(5):
            b.ring(-1 + k * .5, 0, .35, .35, .025, "steel", STL, "x", 14, 5)
        b.box(0, 0, 0, 2.4, .1, .05, "steel", STL)
    elif kind == "race_arch":
        for s in (-1, 1):
            b.box(s * 3.4, 0, 0, .5, .5, 3.8, "fabric", RED)
        b.box(0, 0, 3.8, 7.4, .5, .9, "fabric", RED)
        text(b, "ROCKY ROAD RALLY", 0, -.28, 4.25, .5, 0, WHT)
    elif kind == "checkpoint":
        for s in (-1, 1):
            b.cyl((s * 2.4, 0, 0), (s * 2.4, 0, 2.4), .05, "paint", WHT, n=8)
            b.prism([(s * 2.4, 1.6), (s * 2.4 + .9, 2), (s * 2.4, 2.4)][::1], -.01, .01, "fabric", (YEL, TEA)[s > 0], "y")
    elif kind == "marker_post":
        b.box(0, 0, 0, .12, .12, 1.2, "paint", WHT)
        b.box(0, 0, .8, .13, .13, .2, "paint", RED, bev=0)
    elif kind == "wind_sock":
        b.cyl((0, 0, 0), (0, 0, 5), .05, "steel", WHT, n=8)
        for k in range(4):
            b.lathe([(0, .3 - k * .05), (.5, .25 - k * .05)], (.1 + k * .5, 0, 4.8), (9, 0, 4.4), "fabric", ORG if k % 2 == 0 else WHT, 10, False)


SIGNS = (("BLAST ZONE", RED), ("HARD HATS ON", BLU), ("20 KM/H", WHT), ("HAUL ROAD", YEL), ("MIND THE EDGE", ORG), ("DEEP WATER", RED), ("VISITORS", GRN), ("NO DIGGING UP", BLU), ("KEEP LEFT", BLU), ("EXPLOSIVES", ORG))


def board(b, words, c):
    for s in (-1, 1):
        b.box(s * .7, .05, 0, .07, .07, 1.9, "steel", STL)
    b.box(0, 0, 1.2, 1.9, .05, .8, "paint", c)
    ink = BLK if c in (WHT, YEL) else WHT
    b.box(0, -.03, 1.26, 1.78, .01, .68, "paint", ink, bev=0)
    b.box(0, -.037, 1.29, 1.72, .01, .62, "paint", c, bev=0)
    text(b, words, 0, -.05, 1.6, min(.3, 2.5 / len(words)), 0, ink)


for n, c in (("oil", BLU), ("fuel", RED), ("waste", GRN)):
    asset(C, f"drum_{n}", drum, c, 1)
    asset(C, f"drums_{n}_stack", drum, c, 4)
for k in ("empty", "bags", "bricks", "boxes", "core"):
    asset(C, f"pallet_{k}", pallet, k)
for k in ("tyre_giant", "tyre_stack", "bucket_spare", "track_links", "gear", "pipes", "engine_block", "chain", "hose_reel"):
    asset(C, k, spare, k)
for k in ("container", "skip", "fence", "gate", "boom_gate", "bench", "picnic", "bin", "telescope", "flag", "map_board", "bike_rack", "race_arch", "checkpoint", "marker_post", "wind_sock"):
    asset(C, f"yard_{k}", yard, k, col=k not in ("checkpoint",))
for w, c in SIGNS:
    asset(C, "sign_" + w.lower().replace(" ", "_").replace("/", ""), board, w, c)
for n, c in (("blue", BLU), ("red", RED), ("green", GRN)):
    asset(C, f"toolbox_{n}", lambda b, c: (b.box(0, 0, 0, .5, .24, .2, "paint", c), b.prism([(-.12, .2), (.12, .2), (.05, .3), (-.05, .3)], -.25, .25, "paint", c, "x"), b.beam((-.12, 0, .34), (.12, 0, .34), .03, .03, "steel", STL)), c, col=False)
asset(C, "tool_chest", lambda b: (b.box(0, 0, .12, 1.2, .5, .95, "paint", RED), [b.box(0, -.26, .2 + k * .17, 1.1, .02, .13, "paint", "a8322a") for k in range(5)], [b.box(0, -.28, .27 + k * .17, .4, .03, .03, "steel", STL) for k in range(5)]))
asset(C, "parcel_supply", lambda b: (b.box(0, 0, 0, 1.6, 1.2, 1, "wood", WOD), text(b, "NEW AVALON", 0, -.62, .5, .22, 0, NAV), b.box(0, 0, 0, .12, 1.23, 1.02, "paint", BLU, bev=0)))
