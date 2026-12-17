"""50 mountain pieces: trees, cliffs, boulders, meadow plants, water edges and trail furniture."""
import random
from math import cos, pi, sin, tau
from kit.assets import asset
from kit.running import *  # noqa: F401,F403
from kit.stones import rock
from quarry.greenery import broad, bush, pine, tuft
from .alpine_base import *  # noqa: F401,F403


def trail(b, k):
    if k == "signpost":
        b.cyl((0, 0, 0), (0, 0, 2.6), .08, "wood", TIM, n=8)
        for j, (w, c) in enumerate((("DAM 400 m", YEL), ("LAKE 0.1 km DOWN", BLU), ("SUMMIT  UP", RED))):
            with b.at(0, 0, 2.2 - j * .4, (-.5, .9, 2.6)[j]):
                b.box(.6, 0, 0, 1.3, .05, .26, "wood", c)
                text(b, w, .6, -.03, .13, .13, 0, WHT if c != YEL else BLK)
    elif k == "log_bridge":
        for s in (-1, 1):
            b.cyl((s * .5, -3.4, 0), (s * .5, 3.4, 0), .2, "bark", TIM, n=8)
            rail(b, [(s * .75, -3.2, .2), (s * .75, 3.2, .2)], 1, WOD, kick=False)
        for j in range(13):
            b.box(0, -3 + j * .5, .16, 1.5, .4, .08, "wood", WOD, bev=0)
    elif k == "cairn":
        for j in range(6):
            rock(b, .04 * (j % 2), 0, j * .24, .45 - j * .06, .42 - j * .055, .2, j, LI, sub=1)
    elif k == "campfire":
        for j in range(8):
            rock(b, .55 * cos(tau * j / 8), .55 * sin(tau * j / 8), 0, .18, .18, .16, j, LI, sub=1)
        for j in range(4):
            b.cyl((.35 * cos(j * 1.6), .35 * sin(j * 1.6), .05), (-.1 * cos(j * 1.6), -.1 * sin(j * 1.6), .45), .06, "bark", TIM, n=6)
        b.lathe([(0, .2), (.2, .24), (.7, .02)], (0, 0, .1), (0, 0, 9), "glow", "ff9a3c", 7)
    elif k == "tent":
        for s in (-1, 1):
            b.prism([(0, 1.5), (s * 1.2, 0), (s * 1.16, 0), (0, 1.44)], -1.3, 1.3, "fabric", ORG, "y")
        b.box(0, 0, 0, 2.2, 2.5, .04, "fabric", NAV, bev=0)
        b.box(.3, .2, .04, .7, 1.8, .12, "fabric", TEA)
    elif k == "wood_pile":
        for j in range(15):
            r, c = (0, j) if j < 6 else (1, j - 6) if j < 11 else (2, j - 11)
            b.cyl((-1, -.75 + c * .3 + r * .15, .14 + r * .26), (1, -.75 + c * .3 + r * .15, .14 + r * .26), .14, "bark", TIM, n=8)
    elif k == "split_fence":
        for x in (-2, 0, 2):
            b.box(x, 0, 0, .14, .14, 1.1, "wood", TIM)
        for z in (.4, .85):
            b.beam((-2.1, 0, z), (2.1, 0, z), .08, .12, "wood", WOD)
    elif k == "bird_hide":
        for x in (-1.6, 1.6):
            for y in (-1, 1):
                b.box(x, y, 0, .15, .15, 2.4, "wood", TIM)
        b.box(0, -1, 0, 3.4, .1, 1.1, "wood", WOD, bev=0)
        b.box(0, -1, 1.5, 3.4, .1, .8, "wood", WOD, bev=0)
        b.prism([(-1.5, 2.2), (1.4, 2.6), (1.4, 2.72), (-1.5, 2.32)], -2, 2, "wood", "6f5a3e", "x")
        b.box(0, .2, .45, 2.8, .35, .06, "wood", WOD)
    elif k == "eagle_nest":
        b.ring(0, 0, .2, .7, .25, "bark", "6f5a3e", n=12, k=5)
        for j in range(2):
            b.ball(-.1 + j * .25, 0, .2, .12, "tile", CRM, 8, 1.3)
    elif k == "ledge":
        rock(b, 0, 0, -.6, 3, 2, 1.1, 7, LI, flat=.4)
    elif k == "shore_driftwood":
        b.cyl((-1.6, 0, .15), (1.2, .4, .25), .16, "bark", "b3a792", .1, 7)
        b.cyl((.2, .2, .2), (.9, -.7, .5), .08, "bark", "b3a792", .03, 6)
    elif k == "lily_pads":
        for j in range(8):
            a = j * 2.4
            b.cyl((.35 * j ** .6 * cos(a), .35 * j ** .6 * sin(a), 0), (.35 * j ** .6 * cos(a), .35 * j ** .6 * sin(a), .02), .24, "leaf", GRN, n=9)
        b.lathe([(0, .05), (.1, .16), (.16, .1)], (.2, 0, .02), (.2, 0, 9), "leaf", "f4c7d8", 8)


for i, (h, n, c, s) in enumerate(((9, 6, "3f6f4c", 0), (13, 7, "356447", 0), (18, 9, "2f5b42", 0), (6, 5, "4d7f52", 0), (12, 7, "446f58", 1), (16, 8, "3a6650", 1))):
    asset(C, f"spruce_{i + 1}", spruce, h, n, c, bool(s))
for i, (h, c) in enumerate(((8, "c99b3c"), (11, "b7a540"), (7, "8fa24a"))):
    asset(C, f"larch_{i + 1}", pine, h, 6, c, .5 * i)
for i in range(3):
    asset(C, f"birch_{i + 1}", birch, 6 + i * 2, ("9dbb5a", "c9c04f", "e0a03e")[i], i + 2)
for i in range(3):
    asset(C, f"maple_{i + 1}", broad, 7 + i * 2, i + 40, ("7da34d", "d9743a", "5b8f4b")[i], 7)
asset(C, "cypress_tall", cypress, 11, "3d6b4a")
asset(C, "cypress_short", cypress, 6, "4a7a52")
for i, (w, h) in enumerate(((8, 6), (12, 10), (16, 14), (10, 16))):
    asset(C, f"crag_{i + 1}", crag, i + 3, w, h, (LI, "8d918c", "9b9080", "7f8a8c")[i])
for i, s in enumerate((.6, 1.3, 2.4, 4)):
    asset(C, f"mossy_boulder_{i + 1}", mossy, i + 17, s)
asset(C, "waterfall_small", fall, 5)
asset(C, "waterfall_tall", fall, 12)
for k in ("signpost", "log_bridge", "cairn", "campfire", "tent", "wood_pile", "split_fence", "bird_hide", "eagle_nest", "ledge", "shore_driftwood", "lily_pads"):
    asset(C, k, trail, k, col=k != "lily_pads")
for n, c, h in (("edelweiss", WHT, .3), ("gentian", "4a6ee0", .35), ("alpenrose", "e8587a", .6), ("arnica", "ffc23d", .5), ("fireweed", "d65fb0", 1.1), ("fern", None, .8)):
    asset(C, f"meadow_{n}", tuft, len(n) * 3, "5f8f4a", h, 18, c, col=False)
for i in range(3):
    asset(C, f"juniper_{i + 1}", bush, i + 90, ("3f6f4c", "5a7f5a", "6f8f52")[i], col=False)
asset(C, "bulrush", tuft, 61, "7f8f43", 2, 22, "6d4a32", col=False)
asset(C, "pebble_beach", lambda b: [rock(b, 1.8 * cos(k * 2.4) * (k / 26) ** .5, 1.8 * sin(k * 2.4) * (k / 26) ** .5, 0, .16 + .05 * (k % 3), .15, .1, k, (LI, "8d918c", "c9bfa8")[k % 3], sub=1) for k in range(26)], col=False)
