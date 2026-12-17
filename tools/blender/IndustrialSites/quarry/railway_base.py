"""Freight railway: track modules, two locomotives, eight wagons, signals and yard furniture. Trains face +y: part 1 of 2."""
from math import cos, pi, radians, sin, tau
from kit.assets import asset
from kit.house import hook
from kit.running import *  # noqa: F401,F403
from kit.stones import rock
from .crushing import frame, hopper

C = "quarry_rail"
G, H = .75, .5                                             # half gauge, rail top


def bed(b, path, sleepers=True):
    """Ballast, sleepers and rails along a plan path of (x, y, heading)."""
    n = len(path)
    v = [(x + o * cos(a), y + o * sin(a), z) for x, y, a in path for o, z in ((-2.3, -.1), (-1.5, .28), (1.5, .28), (2.3, -.1))]
    b.add(v, [(i * 4 + k, i * 4 + k + 1, i * 4 + k + 5, i * 4 + k + 4) for i in range(n - 1) for k in range(3)], "gravel", "9c958a")
    for s in (-G, G):
        v = [(x + (s + o) * cos(a), y + (s + o) * sin(a), z) for x, y, a in path for o, z in ((-.05, .34), (-.05, H), (.05, H), (.05, .34))]
        b.add(v, [(i * 4 + k, i * 4 + k + 1, i * 4 + k + 5, i * 4 + k + 4) for i in range(n - 1) for k in range(3)], "steel", "8a7c72")
    for p, q in zip(path, path[1:]) if sleepers else ():
        L = ((q[0] - p[0]) ** 2 + (q[1] - p[1]) ** 2) ** .5
        m = max(1, round(L / .7))
        for k in range(m):
            t = (k + .5) / m
            b.box(p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, .2, 2.5, .25, .15, "wood", TIM, p[2] + (q[2] - p[2]) * t)


def line(L, n=1):
    return [(0, L * i / n, 0) for i in range(n + 1)]


def bend(R, deg, sgn, n=6):
    """Turns left when sgn is 1."""
    return [(-sgn * R * (1 - cos(radians(deg) * i / n)), R * sin(radians(deg) * i / n), sgn * radians(deg) * i / n) for i in range(n + 1)]


def points(b, sgn):
    bed(b, line(20, 2))
    bed(b, bend(60, 19, sgn), False)
    b.box(-sgn * 2.4, 1.5, .1, .6, .5, .5, "paint", DGR)


def bogie(b, y, i, r=.46):
    b.box(0, y, .8, 1.9, 1.9, .25, "steel", DGR)
    for k, d in enumerate((-.8, .8)):
        b.part(f"w{i + k}", (0, y + d, H + r))
        for s in (-1, 1):
            b.cyl((s * G, y + d, H + r), (s * (G + .12), y + d, H + r), r, "steel", GRY, n=16)
        b.cyl((-G, y + d, H + r), (G, y + d, H + r), .09, "steel", DGR, n=6)
        b.part("base")
        for s in (-1, 1):
            b.box(s * 1.02, y + d, .75, .16, .5, .4, "steel", DGR)


def under(b, L):
    b.box(0, 0, 1.35, 2.2, L, .28, "steel", DGR)
    bogie(b, -L / 2 + 1.9, 0)
    bogie(b, L / 2 - 1.9, 2)
    for s in (-1, 1):
        b.cyl((0, s * L / 2, 1.3), (0, s * (L / 2 + .45), 1.3), .14, "steel", STL, n=8)


def engine(b, L, c, c2, words):
    under(b, L)
    b.box(0, -.3, 1.6, 3, L - .3, .12, "steel", GRY)
    b.box(0, -1.5, 1.7, 2, L - 6.5, 2.1, "paint", c)
    b.box(0, -1.5, 2.4, 2.06, L - 6.5, .4, "paint", c2)
    cabz = L / 2 - 3
    b.box(0, cabz, 1.7, 2.9, 2.6, 1.2, "paint", c)
    b.box(0, cabz, 2.9, 2.7, 2.4, .9, "glass", GLS, bev=0)
    for s in (-1, 1):
        for y in (-1.2, 1.2):
            b.box(s * 1.36, cabz + y, 2.9, .14, .14, .9, "paint", c, bev=0)
        text(b, words, s * 1.06, -1.5, 3.2, .5, s * pi / 2, WHT)
        rail(b, [(s * 1.45, -L / 2 + .2, 1.7), (s * 1.45, cabz - 1.4, 1.7)], c=c2, kick=False)
    b.box(0, cabz, 3.8, 3, 2.8, .2, "paint", c2)
    b.box(0, L / 2 - .8, 1.7, 1.8, 1.4, 1, "paint", c2)
    for k in range(3):
        b.cyl((0, -3.4 + k * 1.6, 3.8), (0, -3.4 + k * 1.6, 4), .5, "steel", DGR, n=14)
    for s in (-1, 1):
        b.cyl((s * .6, L / 2 - .1, 2.2), (s * .6, L / 2 - .02, 2.2), .16, "glow", LIT, n=10)
    hook(b, "seat", -.6, cabz, 3.3)
    hook(b, "light", 0, L / 2 + 2, 2.5)


def wagon(b, L, kind, c):
    under(b, L)
    if kind == "hopper":
        hopper(b, 2.8, L - .8, 1.7, 1.5, c, .6)
        b.part("load", (0, 0, 2.6)).ghost()
        for k in range(8):
            rock(b, (k % 2 - .5) * 1.1, -L / 2 + 1.2 + k * (L - 2.4) / 7, 2.5, .85, .85, .7, k, "a9a49c", sub=1)
        b.ghost(False).part("base")
    elif kind == "gondola":
        b.box(0, 0, 1.6, 2.8, L - .4, .1, "steel", GRY)
        for s in (-1, 1):
            b.box(s * 1.4, 0, 1.6, .1, L - .4, 1.3, "paint", c)
            b.box(0, s * (L / 2 - .2), 1.6, 2.8, .1, 1.3, "paint", c)
            for k in range(6):
                b.box(s * 1.48, -L / 2 + .8 + k * (L - 1.6) / 5, 1.6, .08, .16, 1.3, "paint", c)
    elif kind == "tank":
        b.lathe([(0, .7), (.35, 1.25), (L - 1.5, 1.25), (L - 1.15, .7)], (0, -L / 2 + .6, 2.95), (0, 0, 2.95), "paint", c, 18)
        b.cyl((0, 0, 4.1), (0, 0, 4.4), .45, "steel", STL)
        ladder(b, 1.35, 0, 1.6, 4.3, pi / 2, cage=False)
    elif kind == "flat":
        b.box(0, 0, 1.6, 2.8, L - .3, .12, "wood", WOD)
        b.box(0, -2, 1.72, 2.4, 5.6, 2.4, "paint", c)
        for k in range(9):
            b.box(1.22, -4.5 + k * .62, 1.9, .04, .2, 2, "paint", c, bev=0)
    elif kind == "box":
        b.box(0, 0, 1.6, 2.8, L - .4, 2.5, "paint", c)
        b.box(1.42, 0, 1.7, .06, 2.4, 2.2, "paint", WHT)
        b.box(0, 0, 4.1, 2.9, L - .2, .12, "paint", DGR)
    else:
        b.box(0, 0, 1.6, 2.7, L - 2, 2.1, "wood", c)
        b.box(0, 0, 3.7, 3, L - .6, .14, "paint", DGR)
        b.box(0, 0, 3.84, 1.6, 1.8, .8, "paint", c)
        for s in (-1, 1):
            rail(b, [(-1.3, s * (L / 2 - .2), 1.6), (1.3, s * (L / 2 - .2), 1.6)])
            for y in (-1.6, 1.6):
                b.box(s * 1.36, y, 2.4, .05, 1, .8, "glass", GLS, bev=0)
