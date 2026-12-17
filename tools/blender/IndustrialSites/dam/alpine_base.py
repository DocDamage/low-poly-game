"""50 mountain pieces: trees, cliffs, boulders, meadow plants, water edges and trail furniture: part 1 of 2."""
import random
from math import cos, pi, sin, tau
from kit.assets import asset
from kit.running import *  # noqa: F401,F403
from kit.stones import rock
from quarry.greenery import broad, bush, pine, tuft

C = "dam_nature"
MO, LI, SN = "6f8f52", "a7a394", "f4f7f8"


def spruce(b, h, n, c, snow=False):
    pine(b, h, n, c)
    if snow:
        b.ghost()
        for k in range(n):
            t = k / n
            z, r = h * (.18 + .7 * t) + .25, h * .13 * (1 - t * .82)
            b.lathe([(0, r), (h * .12, .02)], (0, 0, z + h * .05), (0, 0, 99), "leaf", SN, 8)
        b.ghost(False)


def cypress(b, h, c):
    b.cyl((0, 0, -.2), (0, 0, h * .3), .16, "bark", TIM, n=8)
    b.ghost()
    b.lathe([(0, .3), (h * .25, h * .1), (h * .6, h * .085), (h, .02)], (0, 0, h * .1), (0, 0, 99), "leaf", c, 9)
    b.ghost(False)


def birch(b, h, c, s):
    r = random.Random(s)
    for j in range(2 + s % 2):
        x, y = r.uniform(-.5, .5), r.uniform(-.5, .5)
        b.cyl((x, y, -.2), (x * 1.8, y * 1.8, h * .8), .13, "bark", "e8e4d8", .06, 7)
        b.ghost()
        for k in range(4):
            e = h * r.uniform(.1, .16)
            rock(b, x * 1.8 + r.uniform(-.9, .9), y * 1.8 + r.uniform(-.9, .9), h * (.5 + k * .12), e, e, e * 1.1, s * 9 + k + j * 31, c, .3, 2, "leaf", .1)
        b.ghost(False)


def crag(b, s, w, h, c):
    r = random.Random(s)
    for k in range(int(w / 1.6)):
        x = -w / 2 + (k + .5) * 1.6
        t = h * (1 - .5 * abs(x) / (w / 2)) * r.uniform(.7, 1)
        rock(b, x, r.uniform(-.5, .8), 0, 1.6, 1.8, t * .62, s * 11 + k, c if k % 3 else LI, .45)


def mossy(b, s, size):
    rock(b, 0, 0, 0, size, size * .85, size * .7, s, LI)
    b.ghost()
    rock(b, 0, 0, size * .34, size * .86, size * .72, size * .52, s, MO, sub=2)
    b.ghost(False)


def fall(b, h):
    """Rock step with a thin waterfall."""
    for s in (-1, 1):
        for k in range(int(h / 1.6)):
            rock(b, s * (1.9 + .3 * (k % 2)), .4, k * 1.5, 1.3, 1.3, 1.2, k + s * 7 + 20, LI)
    v = []
    for i in range(7):
        z = h * (1 - i / 6)
        v += [(-.9 - .06 * i, -.2 - .12 * i, z), (.9 + .06 * i, -.2 - .12 * i, z)]
    b.ghost()
    b.add(v, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(6)], "water", WHT, 0, True)
    b.prism([(2 * cos(tau * k / 12), -1.8 + 1.3 * sin(tau * k / 12)) for k in range(12)], -.05, .08, "glass", "bfe6ee")
    b.ghost(False)
