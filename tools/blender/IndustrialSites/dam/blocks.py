"""The dam body in curved blocks, the spillway bays, the crest road and its fittings."""
from kit.assets import asset
from kit.house import hook
from kit.running import *  # noqa: F401,F403
from .shape import BAY, CREST, GR, LIFTS, R, SILL, STEP, polar, thick
from .blocks_base import *  # noqa: F401,F403


def abutment(b, s):
    """Where the crest meets the hillside."""
    b.prism([(-9, -22), (9, -20), (9, 5), (-9, 5)], -24, -.02, "concrete", DC)
    b.box(s * 4, 3.5, 0, 9, .5, 1.1, "concrete", DD)
    for k in range(3):
        b.box(-6 + k * 6, -21, -20, 1.6, 3, 19, "concrete", DD)


def crest(b, kind):
    if kind == "lamp":
        b.cyl((0, 0, 0), (0, 0, 6), .1, "paint", TEA, .06, 8)
        for s in (-1, 1):
            b.beam((0, 0, 5.9), (0, s * 1.5, 6.3), .07, .07, "paint", TEA)
            b.ball(0, s * 1.6, 6.15, .24, "glow", LIT, 12)
    elif kind == "viewpoint":
        b.prism([(4 * cos(pi * k / 8), -4 * sin(pi * k / 8)) for k in range(9)][::-1], -.35, 0, "concrete", DC)
        rail(b, [(4 * cos(pi * k / 8), -4 * sin(pi * k / 8), 0) for k in range(9)], 1.1, TEA)
    elif kind == "plaque":
        b.box(0, 0, 0, 2.4, .7, 1.1, "concrete", DC)
        with b.at(0, -.1, 1.1, 0, -.9):
            b.box(0, 0, 0, 2, .05, .9, "steel", BRS)
            text(b, "TITAN DAM", 0, -.03, .62, .3, 0, NAV)
            text(b, "180 m HIGH  420 m LONG", 0, -.03, .25, .13, 0, NAV)
    elif kind == "gauge_board":
        b.box(0, 0, 0, .8, .1, 10, "paint", WHT)
        for k in range(20):
            b.box(-.15 + .1 * (k % 2), -.06, k * .5, .4, .02, .22, "paint", (BLU, RED)[k > 16], bev=0)
        for k in range(10):
            text(b, str(163 + k), .22, -.07, k + .5, .25, 0, BLK)
    elif kind == "ladder_face":
        ladder(b, 0, -.1, 0, 14, 0)
        b.box(0, -.9, 13.9, 1.8, 1.8, .12, "steel", GRY)
    elif kind == "rappel_frame":
        for s in (-1, 1):
            b.beam((s * .8, .8, 0), (s * .6, -.6, 2.6), .14, .14, "paint", ORG)
        b.beam((-.8, -.6, 2.6), (.8, -.6, 2.6), .16, .16, "paint", ORG)
        for s in (-.3, .3):
            b.cyl((s, -.6, 2.3), (s, -.6, 2.6), .12, "steel", STL)
        hook(b, "use", 0, 1.3, 0, use="rappel")


BLOCKS = []
w = [-50, -44, -38.2, -32.4, -26.6, -20.8, -15, -9, -3, 3]
e = [25, 31, 37.5, 44, 50]


def base_of(a0, a1):
    """The foundation follows the valley side, with enough depth to stay buried."""
    x = min(abs(R * sin(a * pi / 180)) for a in (a0, a1))
    return -14 if x < 112 else max(-14, (x - 112) / 78 * 180 - 34)


for side, cuts in (("west", w), ("east", e)):
    for k, (a0, a1) in enumerate(zip(cuts, cuts[1:])):
        z = base_of(a0, a1)
        asset(C, f"dam_block_{side}_{k + 1}", block, a0, a1, z, 0 if z > 60 else 2, max(12.0, z))
        BLOCKS.append((f"dam_block_{side}_{k + 1}", (a0 + a1) / 2))
asset(C, "spillway_bay", bay)
asset(C, "crest_road", road, False)
asset(C, "crest_bridge", road, True)
asset(C, "crest_road_lift", road, False, True)
for n, s in (("west", -1), ("east", 1)):
    asset(C, f"crest_abutment_{n}", abutment, s)
for k in ("lamp", "viewpoint", "plaque", "gauge_board", "ladder_face", "rappel_frame"):
    asset(C, f"crest_{k}", crest, k)
