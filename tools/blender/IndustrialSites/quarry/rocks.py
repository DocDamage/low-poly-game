"""75 stones, cliffs, heaps, minerals and fossils."""
import random
from math import cos, pi, sin, tau
from kit.assets import asset
from kit.shapes import *  # noqa: F401,F403
from kit.stones import rock

STONE = {"granite": "a9a49c", "limestone": "d9c99f", "ironstone": "a8623c", "basalt": "5b6167", "ochre": "cf9a45", "slate": "77828c"}
C = "quarry_rocks"


def boulder(b, s, size, c):
    rock(b, 0, 0, 0, size, size * (.75 + .08 * (s % 5)), size * (.6 + .07 * (s % 4)), s, c)


def slabs(b, s, c):
    r = random.Random(s)
    for k in range(3 + s % 3):
        with b.at(r.uniform(-.4, .4), r.uniform(-.4, .4), k * .32, r.uniform(0, 6), r.uniform(-.12, .12), r.uniform(-.12, .12)):
            w, d = r.uniform(1.1, 2.1), r.uniform(.9, 1.6)
            b.prism([(w * cos(tau * i / 6 + .3) * r.uniform(.75, 1), d * sin(tau * i / 6 + .3) * r.uniform(.75, 1)) for i in range(6)], 0, .34, "rock", c)


def scree(b, s, c, spread, n):
    r = random.Random(s)
    for k in range(n):
        a, q = r.uniform(0, tau), spread * r.random() ** .6
        z = r.uniform(.15, .55) * (1.4 - q / spread)
        rock(b, q * cos(a), q * sin(a), 0, z, z * r.uniform(.7, 1.1), z * .8, s * 99 + k, c, sub=1)


def cliff(b, s, w, h, c):
    """A face module of stacked, offset strata; its back is at y = 0 and it bulges toward -y."""
    r, z = random.Random(s), 0
    while z < h - .1:
        t = min(h - z, r.uniform(1.2, 2.6))
        n = max(3, int(w / 1.9))
        pts = [(w / 2, 1.0)] + [(-w / 2, 1.0)] + [(-w / 2 + w * i / n, -r.uniform(.2, 2.6) - (h - z) * .09) for i in range(n + 1)]
        b.prism(pts, z, z + t, "rock", c if r.random() < .7 else r.choice(list(STONE.values())[:5]))
        z += t
    for k in range(int(w / 2)):
        q = r.uniform(.3, .8)
        rock(b, r.uniform(-w / 2, w / 2), -1.6 - r.random(), 0, q, q, q, s * 7 + k, c, sub=1)


def lip(b, s, L, c):
    """Safety berm of dumped stone for a bench edge."""
    r, n = random.Random(s), int(L / .9)
    for k in range(n):
        q = r.uniform(.55, .95)
        rock(b, -L / 2 + (k + .5) * L / n, r.uniform(-.2, .2), 0, q, q * .9, q * .85, s * 31 + k, c, sub=1)


def heap(b, s, R, c, m="gravel"):
    """A stockpile cone with slumped sides."""
    r = random.Random(s)
    n, rows = b.sides(18), [(0, 1.0), (.18, .8), (.5, .45), (.62, .2)]
    v = [(R * q * cos(tau * i / n) * r.uniform(.94, 1.06), R * q * sin(tau * i / n) * r.uniform(.94, 1.06), R * z - .05) for z, q in rows for i in range(n)] + [(0, 0, R * .68)]
    f = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(3) for i in range(n)] + [(3 * n + i, 3 * n + (i + 1) % n, 4 * n) for i in range(n)]
    b.add(v, f, m, c, .05)
    for k in range(7):
        a, q = r.uniform(0, tau), r.uniform(.2, .5)
        rock(b, R * cos(a), R * sin(a), 0, q, q, q, s + k, c, sub=1)


def crystals(b, s, c, base, n=9):
    r = random.Random(s)
    rock(b, 0, 0, 0, .75, .65, .45, s, base)
    for k in range(n):
        a, t, h = r.uniform(0, tau), r.uniform(0, .5), r.uniform(.35, .95)
        p = (.35 * cos(a) * t * 2, .35 * sin(a) * t * 2, .2)
        q = (p[0] + h * cos(a) * t, p[1] + h * sin(a) * t, .2 + h)
        b.lathe([(0, .09), (h * .78, .1), (h, .012)], p, q, "glow" if k % 3 == 0 else "tile", c, 6)


def fossil(b, kind):
    with b.at(0, 0, .1, 0, .9):
        b.prism([(.62 * cos(tau * i / 9), .5 * sin(tau * i / 9)) for i in range(9)], -.1, .08, "rock", STONE["limestone"])
        c = "7a5a3c"
        if kind == "ammonite":
            sweep(b, [(.4 * (1 - i / 30) * cos(i * .55), .4 * (1 - i / 30) * sin(i * .55), .1) for i in range(29)], [.075 * (1 - i / 32) for i in range(29)], "rock", c, 6)
        elif kind == "trilobite":
            for k in range(9):
                b.lathe([(-.2 + .012 * k, .02), (0, .05), (.2 - .012 * k, .02)], (0, .3 - k * .07, .1), (1, .3 - k * .07, .1), "rock", c, 6)
            b.ball(0, .36, .09, .15, "rock", c, 10, .5)
        elif kind == "fern":
            b.beam((0, -.4, .1), (0, .4, .1), .03, .03, "rock", c)
            for k in range(8):
                for e in (-1, 1):
                    b.beam((0, -.35 + k * .09, .1), (e * (.3 - .03 * k), -.25 + k * .09, .1), .035, .02, "rock", c)
        elif kind == "fish":
            b.lathe([(-.35, .02), (-.1, .12), (.2, .09), (.34, .02)], (0, 0, .08), (1, 0, .08), "rock", c, 8)
            for k in range(7):
                b.beam((-.2 + k * .06, -.15, .13), (-.17 + k * .06, .15, .13), .015, .015, "rock", WHT)
            b.prism([(-.34, 0), (-.5, .15), (-.46, 0), (-.5, -.15)], .08, .12, "rock", c)
        else:
            for k in range(3):
                b.prism([(0, -.35), (.05, 0), (.22, .3), (.12, .33), (0, .1), (-.12, .33), (-.22, .3), (-.05, 0)] if k == 1 else [(-.35 + .6 * (k // 2), -.2), (-.25 + .6 * (k // 2), -.2), (-.3 + .6 * (k // 2), .1)], .08, .12, "rock", c)


def icicles(b, s, up):
    r = random.Random(s)
    for k in range(6 + s % 4):
        x, y, h, q = r.uniform(-1, 1), r.uniform(-.8, .8), r.uniform(.5, 2.2), r.uniform(.1, .26)
        b.lathe([(0, q), (h * .3, q * .7), (h * .7, q * .3), (h, .015)], (x, y, 0), (x, y, 1 if up else -1), "rock", STONE["limestone"], 8)


def arch(b):
    for e in (-1, 1):
        for k in range(4):
            rock(b, e * (3.4 - k * .25), 0, k * 1.5, 1.5, 1.5, 1.3, k + e * 9, STONE["limestone"])
    for k in range(5):
        rock(b, -2.6 + k * 1.3, 0, 5.4 + .5 * sin(pi * k / 4), 1.3, 1.4, .9, 40 + k, STONE["limestone"])


for i, (k, size) in enumerate((k, s) for k in ("granite", "limestone", "ironstone", "basalt") for s in (.7, 1.6, 3.2)):
    asset(C, f"boulder_{k}_{i % 3 + 1}", boulder, i * 7 + 3, size, STONE[k])
for i, k in enumerate(STONE):
    asset(C, f"slabs_{k}", slabs, i + 11, STONE[k])
for i in range(8):
    asset(C, f"scree_{i + 1}", scree, i + 50, list(STONE.values())[i % 6], 2 + i % 4, 10 + i * 2, col=False)
for i, (w, h) in enumerate(((8, 6), (12, 9), (16, 12), (10, 18))):
    for k in ("limestone", "ironstone", "granite"):
        asset(C, f"cliff_{w}x{h}_{k}", cliff, i * 5 + len(k), w, h, STONE[k])
for i in range(6):
    asset(C, f"berm_{i + 1}", lip, i + 80, (6, 10)[i % 2], list(STONE.values())[i])
for i, k in enumerate(("granite", "ironstone", "limestone", "basalt")):
    asset(C, f"stockpile_{k}_small", heap, i + 5, 5, STONE[k])
    asset(C, f"stockpile_{k}_large", heap, i + 15, 11, STONE[k])
for i in range(5):
    asset(C, f"rubble_{i + 1}", heap, i + 33, 1.6 + i * .6, list(STONE.values())[i], "rock")
for i, (k, c) in enumerate((("amethyst", "a56be0"), ("emerald", "4fd08a"), ("citrine", "ffc94d"), ("ruby", "ff5a66"), ("azurite", "4a8cff"), ("quartz", "e8f4ff"))):
    asset(C, f"mineral_{k}", crystals, i + 2, c, STONE["basalt"])
for k in ("ammonite", "trilobite", "fern", "fish", "claw"):
    asset(C, f"fossil_{k}", fossil, k)
for i in range(4):
    asset(C, f"{'stalagmites' if i % 2 else 'stalactites'}_{i // 2 + 1}", icicles, i + 1, bool(i % 2))
asset(C, "rock_arch", arch)
asset(C, "rock_pillar_tall", lambda b: [rock(b, 0, 0, k * 1.7, 1.7 - k * .12, 1.6 - k * .1, 1.3, k, STONE["ochre"]) for k in range(6)])
asset(C, "rock_pillar_balanced", lambda b: [rock(b, 0, 0, z, s, s, h, int(z), STONE["ironstone"]) for z, s, h in ((0, 1.2, 1.1), (1.6, .8, 1), (2.9, 2.1, 1.3))])
