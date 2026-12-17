"""Turbine and generator assemblies. spinz_ parts turn with the unit: part 1 of 2."""
from math import cos, pi, sin, tau
from kit.assets import asset
from kit.house import hook
from kit.running import *  # noqa: F401,F403

C = "dam_hydro"


def blades(b, n, r0, r1, z0, z1, twist, c=BRS, t=.06):
    """Curved blades between hub and rim."""
    for k in range(n):
        a = tau * k / n
        m = 4
        rows = []
        for i in range(m + 1):
            u = i / m
            r, g, z = r0 + (r1 - r0) * u, a + twist * u, z0 + (z1 - z0) * u
            rows += [(r * cos(g), r * sin(g), z), (r * cos(g + .16), r * sin(g + .16), z + abs(z1 - z0) * .8 + .25)]
        v = rows + [(x, y, z - t) for x, y, z in rows]
        o = len(rows)
        f = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(m)] + [(o + 2 * i + 2, o + 2 * i + 3, o + 2 * i + 1, o + 2 * i) for i in range(m)]
        f += [(2 * i + 2, o + 2 * i + 2, o + 2 * i, 2 * i) for i in range(m)] + [(2 * i + 1, o + 2 * i + 1, o + 2 * i + 3, 2 * i + 3) for i in range(m)]
        b.add(v, f, "steel", c, .05)


def francis(b, k=1.0, spin=True):
    if spin:
        b.part("spinz_runner", (0, 0, 0))
    b.lathe([(0, 1.9 * k), (.25 * k, 2.05 * k), (.5 * k, 1.9 * k), (1.1 * k, .6 * k), (1.5 * k, .45 * k)], (0, 0, .9 * k), (0, 0, 9), "steel", STL, 20)
    blades(b, 13, 1.3 * k, 1.95 * k, .1 * k, .25 * k, .5)
    b.ring(0, 0, .12 * k, 1.8 * k, .13 * k, "steel", BRS, n=26)
    b.part("base")


def kaplan(b, k=1.0):
    b.part("spinz_runner", (0, 0, 0))
    b.lathe([(0, .05), (.5 * k, .5 * k), (1.3 * k, .62 * k), (2 * k, .4 * k), (3 * k, .35 * k)], (0, 0, 0), (0, 0, 1), "steel", STL, 18)
    for j in range(5):
        with b.at(0, 0, 1 * k, tau * j / 5, .45):
            b.prism([(.5 * k, -.25 * k), (1.2 * k, -.75 * k), (2 * k, -.6 * k), (2.1 * k, .4 * k), (1.1 * k, .6 * k), (.5 * k, .25 * k)], -.05, .07, "steel", BRS)
    b.part("base")


def pelton(b):
    b.part("spinx_runner", (0, 0, 1.6))
    b.cyl((-.2, 0, 1.6), (.2, 0, 1.6), .95, "steel", STL, n=20)
    for j in range(18):
        a = tau * j / 18
        with b.at(0, 1.15 * cos(a), 1.6 + 1.15 * sin(a), 0, a):
            for s in (-1, 1):
                b.box(s * .17, .12, -.14, .28, .36, .28, "steel", BRS)
    b.part("base")
    for s in (-1, 1):
        b.box(s * .7, 0, 0, .3, .5, 1.75, "paint", TEA)


def spiral(b, r, c):
    """Scroll case that narrows as it wraps the runner."""
    n = 22
    path = [((r + .9 * (1 - i / n)) * cos(-tau * .93 * i / n), (r + .9 * (1 - i / n)) * sin(-tau * .93 * i / n), 0) for i in range(n + 1)]
    sweep(b, [(r + 1, 6, 0), (r + 1, 3, 0)] + path, [1.5, 1.5] + [1.42 * (1 - i / n) + .3 for i in range(n + 1)], "paint", c, 12)
    for i in range(0, n, 4):
        x, y, _ = path[i]
        b.box(x, y, -2.2, .6, .6, 1.6, "concrete", CON)


def gatering(b, k):
    b.ring(0, 0, 0, 2.6, .18, "steel", GRY, n=28)
    b.ring(0, 0, 1.2, 2.6, .18, "steel", GRY, n=28)
    for j in range(20):
        a = tau * j / 20
        with b.at(2.6 * cos(a), 2.6 * sin(a), 0, a + (.6 if k else 1.5)):
            b.box(0, 0, 0, .12, .62, 1.2, "steel", BRS if k else STL)
            if k:
                b.cyl((0, 0, 1.2), (0, 0, 1.7), .07, "steel", DGR, n=6)
    if k:
        b.ring(0, 0, 1.6, 2.3, .1, "paint", RED, n=28)


def generator(b, num, c=BLU):
    """What stands above the floor: the ribbed disc, white drum and blue band."""
    b.cyl((0, 0, .02), (0, 0, .14), 7.6, "paint", c, n=44)
    b.ring(0, 0, .12, 7.6, .14, "steel", STL, n=44, k=5)
    for k in range(22):
        a = tau * k / 22
        b.beam((3.4 * cos(a), 3.4 * sin(a), .16), (7.5 * cos(a), 7.5 * sin(a), .16), .05, .04, "paint", NAV)
    b.lathe([(0, 3.3), (2.7, 3.3), (2.85, 3.15)], (0, 0, .14), (0, 0, 1), "paint", WHT, 36)
    b.lathe([(0, 3.34), (.8, 3.34)], (0, 0, 1.2), (0, 0, 9), "paint", c, 36, False)
    b.lathe([(0, 3.33), (.12, 3.33)], (0, 0, .5), (0, 0, 9), "paint", c, 36, False)
    for a in (-pi / 2, pi / 2):
        with b.at(0, 0, 0, a + pi / 2):
            b.box(0, -3.36, 1.1, 1.1, .08, 1, "paint", WHT)
            text(b, str(num), 0, -3.42, 1.6, .9, 0, c)
    b.part("spinz_cap", (0, 0, 2.99))
    for k in range(6):
        b.cyl((2 * cos(tau * k / 6), 2 * sin(tau * k / 6), 2.99), (2 * cos(tau * k / 6), 2 * sin(tau * k / 6), 3.06), .42, "steel", GRY, n=14)
    b.cyl((0, 0, 2.99), (0, 0, 3.2), .7, "paint", RED, n=18)
    b.box(.45, 0, 3.2, .3, .12, .03, "paint", WHT)
    b.part("base")
    b.box(4.4, 2.2, .14, 1, .5, 1.5, "paint", LGR, .5)
    b.box(4.25, 2, 1, .05, .3, .3, "screen", "ffffff", .5, 0)
    hook(b, "use", 5.4, 2.8, .14, use="unit", unit=num)
