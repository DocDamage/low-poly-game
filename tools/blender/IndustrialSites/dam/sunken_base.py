"""45 things under the reservoir: the drowned village of Alderwick, weed, fish and wrecks: part 1 of 2."""
import random
from math import cos, pi, sin, tau
from kit.assets import asset
from kit.house import hook, wall
from kit.running import *  # noqa: F401,F403
from kit.stones import rock

C = "dam_underwater"
S1, S2, MOSS, SLIME = "8f948a", "7a8078", "5f7f5a", "4c6e5c"


def ruin(b, w, d, h, s, c=S1, roof=.6, chimney=True, floors=1, door=1.2):
    """A roofless stone cottage: enterable, with rafters, a hearth and weed on the sills."""
    r = random.Random(s)
    b.box(0, 0, -.8, w + .4, d + .4, .85, "rock", S2, bev=0)
    H = h * floors
    win = [(w * .22, 1, 1, 2.1, "gap"), (w * .78, 1, 1, 2.1, "gap")]
    for k in range(floors):
        sides = (((-w / 2, -d / 2), (w / 2, -d / 2), win + [(w / 2, door if k == 0 else 1, 0 if k == 0 else 1, 2.2, "gap")]), ((w / 2, -d / 2), (w / 2, d / 2), []),
                 ((w / 2, d / 2), (-w / 2, d / 2), [(w * .4, 1.1, 0 if k == 0 else 1, 2.1, "gap")]), ((-w / 2, d / 2), (-w / 2, -d / 2), [(d / 2, 1, 1, 2.1, "gap")]))
        for p, q, holes in sides:
            wall(b, p, q, k * h, h, .45, c, S2, "rock", holes, TIM, "rock")
    for e in (-1, 1):
        b.prism([(-d / 2, H), (d / 2, H), (0, H + d * .42)], e * (w / 2 - .22) - .2, e * (w / 2 - .22) + .2, "rock", c, "x")
    n = int(w / 1)
    for k in range(n):
        x = -w / 2 + .7 + k * (w - 1.4) / max(1, n - 1)
        for e in (-1, 1):
            if r.random() < roof:
                b.beam((x, e * d / 2, H), (x, 0, H + d * .42), .14, .16, "wood", "5f4a38")
    if chimney:
        b.box(w / 2 - .9, 0, 0, .9, 1.6, H + d * .42 + 1, "rock", S2)
        b.box(w / 2 - 1.4, 0, 0, .12, 1, .9, "rock", BLK, bev=0)
    if floors > 1:
        b.box(-w * .2, 0, h, w * .55, d - .5, .14, "wood", "5f4a38", bev=0)
    b.ghost()
    for k in range(7):
        x, y = r.uniform(-w / 2, w / 2), r.choice((-1, 1)) * (d / 2 + .3)
        rock(b, x, y, 0, .4, .35, .35, s + k, MOSS, sub=1)
    b.ghost(False)
    hook(b, "spot", -w * .3, d * .22, .06, 0, asset="sunken_table")
    hook(b, "room", 0, -d * .1, 0, name="sunken house")


def church(b):
    ruin(b, 8, 15, 6, 4, "a39d8c", .8, False, door=2)
    b.box(0, -10, 0, 5, 5, 13, "rock", "a39d8c")
    b.box(0, -12.4, 0, 1.6, .6, 2.6, "rock", BLK, bev=0)
    for k in range(2):
        b.box((k - .5) * 4.2, -10, 13, .8, 5, .9, "rock", S2)
    b.lathe([(0, 2.9), (7, .1)], (0, -10, 13), (0, -10, 99), "rock", "5c6b70", 4)
    b.part("swing_bell", (0, -12.2, 11)).lathe([(0, .75), (.15, .68), (.8, .4), (1.1, .1)], (0, -12.9, 9.8), (0, -12.9, 99), "steel", BRS, 16)
    b.part("base")
    for k in range(4):
        for s in (-1, 1):
            b.box(s * 1.8, -3 + k * 2.2, .05, 2.4, .5, .9, "wood", "5f4a38")


def place(b, k):
    r = random.Random(k)
    if k == "mill":
        ruin(b, 7, 6, 3.2, 12, floors=2)
        b.part("spinx_wheel", (-4.4, 0, 2.6))
        for s in (-.5, .5):
            b.ring(-4.4 + s, 0, 2.6, 2.4, .12, "wood", "5f4a38", "x", 22, 5)
        for j in range(12):
            a = tau * j / 12
            b.box(-4.4, 2.2 * cos(a), 2.6 + 2.2 * sin(a) - .25, 1, .08, .5, "wood", "6d5642", bev=0)
            b.beam((-4.4, 0, 2.6), (-4.4, 2.3 * cos(a), 2.6 + 2.3 * sin(a)), .1, .1, "wood", "5f4a38")
        b.part("base")
    elif k == "bridge":
        n = 10
        arch = [(-4 * cos(pi * i / n), 3.2 * sin(pi * i / n) - 1) for i in range(n + 1)]
        b.prism([(-9, -1), (-9, 2.6), (0, 3.4), (9, 2.6), (9, -1)] [::-1], -1.9, 1.9, "rock", S1, "y") if b.lod == 3 else [b.prism([(x0, z0), (x1, z1), (x1, 3.4 - abs(x1) * .09), (x0, 3.4 - abs(x0) * .09)], -1.9, 1.9, "rock", S1 if i % 2 else S2, "y") for i, ((x0, z0), (x1, z1)) in enumerate(zip([(-9, -1)] + arch, arch + [(9, -1)]))]
        for s in (-1, 1):
            for x in (-6, -2, 2, 6):
                b.box(x, s * 1.8, 3.2 - abs(x) * .09, 3.8, .35, .7, "rock", S2)
    elif k == "well":
        b.lathe([(0, 1), (.9, 1)], m="rock", c=S1, n=14, cap=False)
        b.lathe([(.9, .75), (-1, .75)], m="rock", c=BLK, n=14, cap=False)
        b.ring(0, 0, .9, .88, .14, "rock", S2, n=14, k=4)
        for s in (-1, 1):
            b.box(s * .9, 0, .9, .14, .14, 1.5, "wood", "5f4a38")
        b.cyl((-1, 0, 2), (1, 0, 2), .1, "wood", "6d5642")
    elif k == "barn":
        ruin(b, 11, 8, 4, 31, "7d6a56", .4, False, door=3)
    elif k == "school":
        ruin(b, 12, 7, 3.8, 22, "a08a74", .7)
        sign(b, "ALDERWICK SCHOOL 1911", 0, -3.8, 2.6, 5, .6, 0, "4b6a5c")
    elif k == "inn":
        ruin(b, 9, 7, 3, 8, "94867a", .6, floors=2)
        b.beam((-2, -3.6, 3.4), (-2, -4.8, 3.4), .1, .1, "steel", BLK)
        sign(b, "THE DRY DOG", -2, -4.4, 2.5, 1.2, .8, pi / 2, "4b5a7c", both=True)
    elif k == "station_halt":
        b.box(0, 0, 0, 12, 3, 1, "rock", S1, bev=0)
        b.box(0, .6, 1, 5, 1.6, 2.6, "brick", "8a5d4a")
        sign(b, "ALDERWICK HALT", 4, 0, 2, 3.2, .6, 0, "3c5a50")


def street(b, k):
    if k in ("lane_straight", "lane_cross"):
        for j in range(60 if k == "lane_straight" else 70):
            r = random.Random(j)
            b.box(-1.8 + (j % 6) * .72, -4.6 + (j // 6) * 1.02, -.1, .66, .94, .16 + .05 * r.random(), "rock", (S1, S2)[j % 2], bev=0)
    elif k == "stone_wall":
        for j in range(16):
            rock(b, -3.75 + (j % 8) * 1.07, 0, (j // 8) * .5, .6, .35, .36, j, (S1, S2)[j % 2], sub=1)
    elif k == "lamp_post":
        b.lathe([(0, .16), (.3, .07), (3, .05)], m="rust", c="5d6a5f", n=10)
        b.lathe([(0, .12), (.5, .2), (.7, .04)], (0, 0, 3), (0, 0, 9), "glass", "a8e0c8", 6)
    elif k == "phone_box":
        for x in (-.42, .42):
            for y in (-.42, .42):
                b.box(x, y, 0, .1, .1, 2.2, "rust", "8f3f35")
        b.box(0, 0, 2.2, 1.05, 1.05, .25, "rust", "8f3f35")
        b.box(0, .4, .9, .4, .1, .6, "paint", BLK)
        b.box(0, 0, -.05, 1, 1, .1, "rock", S2)
        hook(b, "use", 0, -1.2, 0, use="deep_phone")
    elif k == "cart":
        b.box(0, 0, .7, 1.3, 2.2, .1, "wood", "5f4a38")
        for s in (-1, 1):
            b.box(s * .65, 0, .8, .06, 2.2, .4, "wood", "6d5642")
            b.ring(s * .85, 0, .6, .55, .05, "wood", "5f4a38", "x", 16, 4)
            for j in range(6):
                b.beam((s * .85, 0, .6), (s * .85, .55 * cos(tau * j / 6), .6 + .55 * sin(tau * j / 6)), .05, .05, "wood", "5f4a38")
            b.beam((s * .4, 1.1, .7), (s * .4, 2.6, .2), .07, .07, "wood", "5f4a38")
    elif k == "old_car":
        b.box(0, 0, .4, 1.5, 3.6, .55, "rust", "7a5a48")
        b.box(0, -.4, .95, 1.4, 1.8, .7, "rust", "6b5446")
        b.box(0, -.4, 1.05, 1.44, 1.5, .4, "glass", "7fb0a8", bev=0)
        for s in (-1, 1):
            b.cyl((s * .45, 1.8, .75), (s * .45, 1.9, .75), .16, "glass", GLS, n=10)
            for y in (-1.1, 1.1):
                b.ring(s * .78, y, .36, .28, .1, "rubber", BLK, "x", 14, 6)
    elif k == "bench_iron":
        for s in (-1, 1):
            b.box(s * .7, 0, 0, .06, .5, .45, "rust", "5d6a5f")
        for j in range(3):
            b.box(0, -.15 + j * .16, .45, 1.7, .12, .04, "wood", "6d5642")
    elif k == "gravestones":
        for j in range(6):
            with b.at((j % 3 - 1) * 1.4, (j // 3) * 1.8, 0, .1 * (j % 3 - 1), .08 * (j % 2)):
                b.prism([(-.35, 0), (.35, 0), (.35, .8), (.2, 1), (-.2, 1), (-.35, .8)], -.07, .07, "rock", (S1, S2)[j % 2], "y")
    elif k == "statue":
        b.box(0, 0, 0, 1.6, 1.6, 1.4, "rock", S1)
        b.lathe([(0, .45), (1, .34), (1.5, .4), (1.8, .16)], (0, 0, 1.4), (0, 0, 9), "rust", "5f8f7c", 12)
        b.ball(0, 0, 3.4, .24, "rust", "5f8f7c", 12)
        b.beam((.3, 0, 2.8), (.9, -.3, 3.5), .16, .16, "rust", "5f8f7c")
        sign(b, "FIRST MAYOR. CANNOT SWIM.", 0, -.82, .5, 1.5, .4, 0, "4b6a5c")
    elif k == "sunken_table":
        b.box(0, 0, .7, 1.4, .8, .07, "wood", "6d5642")
        for s in (-1, 1):
            b.box(s * .6, 0, 0, .08, .6, .7, "wood", "5f4a38")
        b.lathe([(0, .06), (.1, .1), (.22, .07), (.25, .03)], (.3, 0, .77), (.3, 0, 9), "tile", "b9c9d8", 10)
        b.cyl((-.3, .1, .77), (-.3, .1, .79), .12, "tile", WHT, n=12)
    elif k == "bedframe":
        for y in (-1, 1):
            b.box(0, y, 0, 1.2, .06, 1.1 if y > 0 else .7, "rust", "5d6a5f")
        b.box(0, 0, .35, 1.1, 2, .06, "rust", "5d6a5f")
