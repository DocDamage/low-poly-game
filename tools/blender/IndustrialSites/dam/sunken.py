"""45 things under the reservoir: the drowned village of Alderwick, weed, fish and wrecks."""
import random
from math import cos, pi, sin, tau
from kit.assets import asset
from kit.house import hook, wall
from kit.running import *  # noqa: F401,F403
from kit.stones import rock
from .sunken_base import *  # noqa: F401,F403


def weed(b, k):
    r = random.Random(k)
    b.ghost()
    if k.startswith("kelp"):
        for j in range(7):
            x, y, h = r.uniform(-.7, .7), r.uniform(-.7, .7), r.uniform(3, 6)
            for s in range(5):
                z0, z1 = h * s / 5, h * (s + 1) / 5
                a, e = .25 * sin(s * 1.3 + j), .25 * sin((s + 1) * 1.3 + j)
                b.add([(x + a - .12, y, z0), (x + a + .12, y, z0), (x + e + .1, y, z1), (x + e - .1, y, z1)] * 2, [(0, 1, 2, 3), (7, 6, 5, 4)], "leaf", SLIME if k[-1] == "1" else "7f8f43", .08, True)
    elif k == "weed_carpet":
        for j in range(26):
            x, y, h = r.uniform(-2, 2), r.uniform(-2, 2), r.uniform(.3, .9)
            b.lathe([(0, .05), (h, .01)], (x, y, 0), (x + r.uniform(-.3, .3), y, h), "leaf", (MOSS, SLIME, "8aa05c")[j % 3], 4)
    elif k.startswith("drowned_tree"):
        b.cyl((0, 0, -.3), (.3, 0, 5), .24, "bark", "5b5347", .1, 8)
        for j in range(8):
            a, z = r.uniform(0, tau), r.uniform(1.6, 4.8)
            b.cyl((.15, 0, z), (1.8 * cos(a), 1.8 * sin(a), z + 1.3), .08, "bark", "5b5347", .02, 5)
        if k[-1] == "2":
            for j in range(10):
                b.lathe([(0, .02), (.8, .05), (1, .01)], (r.uniform(-1.4, 1.4), r.uniform(-1.4, 1.4), r.uniform(2.6, 4.6)), (0, 0, -99), "leaf", SLIME, 4)
    elif k == "mussels":
        rock(b, 0, 0, 0, .8, .7, .45, 4, S2)
        for j in range(16):
            a = tau * j / 16
            b.ball(.6 * cos(a) * (.5 + .5 * (j % 2)), .55 * sin(a) * (.5 + .5 * (j % 2)), .45, .1, "tile", "3c4a63", 7, .6)
    elif k == "algae_rock":
        rock(b, 0, 0, 0, 1.3, 1.1, .9, 9, SLIME)
        rock(b, 1.2, .5, 0, .6, .6, .5, 10, MOSS)
    b.ghost(False)


def fish(b, L, c, c2, kind):
    """Swims toward +y; `tail` sways."""
    b.ghost()
    tall = {"trout": .2, "perch": .3, "pike": .14, "eel": .07, "carp": .34}[kind]
    b.lathe([(0, .02), (L * .2, L * tall * .8), (L * .45, L * tall), (L * .72, L * tall * .5), (L * .8, L * .05)], (0, L * .45, 0), (0, -9, 0), "tile", c, 8)
    b.prism([(L * .1, L * tall * .7), (-L * .15, L * tall * .7), (-L * .1, L * tall * 1.5), (L * .04, L * tall * 1.4)], -.008 * L, .008 * L, "leaf", c2, "x")
    for s in (-1, 1):
        b.ball(s * L * tall * .5, L * .33, L * .04, L * .025, "paint", BLK, 6)
    b.part("tail", (0, -L * .33, 0))
    b.prism([(-L * .33, -.02), (-L * .33, .02), (-L * .55, L * .16), (-L * .5, 0), (-L * .55, -L * .16)], -.008 * L, .008 * L, "leaf", c2, "x")
    b.ghost(False).part("base")


def wreck(b, k):
    if k == "wreck_steamer":
        from .craft import hull
        with b.at(0, 0, .6, 0, .12, .25):
            hull(b, 16, 4.6, 1.8, "6b5446", .8, deck="5f4a38", m="rust")
            b.box(0, -1, 2, 3, 5, 1.8, "rust", "7a5a48")
            b.cyl((0, 1.6, 2), (0, 1.6, 5.4), .5, "rust", "5d4a40")
        sign(b, "MARGUERITE", 2.6, -5, 1.4, 2.4, .5, pi / 2, "4b5a7c")
    elif k == "wreck_rowboat":
        from .craft import hull
        with b.at(0, 0, .2, 0, .1, .5):
            hull(b, 3.6, 1.3, .5, "6d5642", .2, m="wood")
    elif k == "wreck_crane":
        for s in (-1, 1):
            crawler(b, s * 1.5, 4.5, 1, .6)
        b.box(0, 0, 1, 2.6, 3.6, 1.6, "rust", "8a6a3a")
        truss(b, (0, 1.6, 1.6), (0, 8, .4), 1, 1, "8a6a3a", .12, 1.4)
    elif k == "treasure_chest":
        b.box(0, 0, 0, .9, .55, .45, "wood", "6d4a32")
        b.part("hinge_lid", (0, .27, .45)).prism([(-.27 * cos(pi * i / 6), .45 + .22 * sin(pi * i / 6)) for i in range(7)], -.45, .45, "wood", "7d5634", "x")
        b.part("base")
        for x in (-.3, .3):
            b.box(x, 0, 0, .07, .57, .46, "steel", BRS)
        hook(b, "use", 0, -1, 0, use="chest")
    elif k == "diving_bell":
        b.lathe([(0, 1.4), (.1, 1.5), (2, 1.3), (2.6, .8), (2.8, .2)], (0, 0, .8), (0, 0, 9), "steel", BRS, 20)
        for j in range(4):
            a = tau * j / 4
            b.cyl((1.4 * cos(a), 1.4 * sin(a), 0), (1.3 * cos(a), 1.3 * sin(a), 1), .08, "steel", DGR)
            b.cyl((1.3 * cos(a + .8), 1.3 * sin(a + .8), 2), (1.5 * cos(a + .8), 1.5 * sin(a + .8), 2), .3, "glow", "a8e0ff", n=12)
        b.ring(0, 0, 3.7, .25, .06, "steel", BRS, "y")
        hook(b, "use", 0, -2.2, 0, use="air")
    elif k == "lab_hatch":
        b.cyl((0, 0, -.5), (0, 0, .5), 1.8, "concrete", "7d8a88", n=20)
        b.part("hinge_lid", (-1.2, 0, .6)).cyl((0, 0, .5), (0, 0, .75), 1.2, "steel", YEL, n=20)
        handwheel(b, 0, 0, .95, .5)
        b.part("base")
        for j in range(6):
            b.cyl((1.5 * cos(tau * j / 6), 1.5 * sin(tau * j / 6), .5), (1.5 * cos(tau * j / 6), 1.5 * sin(tau * j / 6), .6), .09, "glow", CYA, n=8)
        hook(b, "use", 0, -2.3, .4, use="lab_hatch")
    elif k == "seabed_pipe":
        b.cyl((0, -5, .5), (0, 5, .5), .5, "rust", "6f7f78", n=14)
        for y in (-3, 3):
            b.box(0, y, -.2, 1.6, .7, .5, "concrete", S2)
    elif k == "seabed_lamp":
        b.box(0, 0, 0, .7, .7, .25, "concrete", S2)
        b.cyl((0, 0, .25), (0, 0, 1.2), .05, "steel", STL)
        b.ball(0, 0, 1.35, .22, "glow", CYA, 12)
        hook(b, "light", 0, 0, 1.8)


for i, (w, d, h, c, fl) in enumerate(((6, 5, 2.8, S1, 1), (7, 5.5, 2.8, "9a8f80", 2), (5, 5, 2.6, "86806f", 1), (8, 6, 2.9, S2, 1), (6.5, 6, 2.8, "a0927c", 2))):
    asset(C, f"sunken_cottage_{i + 1}", ruin, w, d, h, i * 3 + 1, c, .35 + .12 * i, True, fl)
asset(C, "sunken_church", church)
for k in ("mill", "bridge", "well", "barn", "school", "inn", "station_halt"):
    asset(C, f"sunken_{k}", place, k)
for k in ("lane_straight", "stone_wall", "lamp_post", "phone_box", "cart", "old_car", "bench_iron", "gravestones", "statue", "bedframe"):
    asset(C, f"sunken_{k}", street, k)
asset(C, "sunken_table", street, "sunken_table")
for k in ("kelp_1", "kelp_2", "weed_carpet", "drowned_tree_1", "drowned_tree_2", "mussels", "algae_rock"):
    asset(C, k, weed, k, col=k in ("algae_rock", "drowned_tree_1", "drowned_tree_2"))
for n, L, c, c2 in (("trout", .6, "b9876a", ORG), ("perch", .4, "8fa85a", RED), ("pike", 1.1, "6f8a5a", "a5a04d"), ("eel", 1, "4a5048", "5d6a5f"), ("carp", .8, "d88a3c", "e6b060")):
    asset(C, f"fish_{n}", fish, L, c, c2, n, col=False)
for k in ("wreck_steamer", "wreck_rowboat", "wreck_crane", "treasure_chest", "diving_bell", "lab_hatch", "seabed_pipe", "seabed_lamp"):
    asset(C, k, wreck, k)
asset(C, "bubbles", lambda b: [b.ball(.2 * sin(k * 2.1), .2 * cos(k * 1.7), k * .22, .05 + .02 * (k % 3), "glass", "d8f4ff", 7) for k in range(9)], col=False)
