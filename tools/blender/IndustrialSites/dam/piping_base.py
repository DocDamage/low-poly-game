"""50 pipe and tunnel modules. Pipes run along y at the height of their centre line: part 1 of 2."""
from math import cos, pi, sin, tau
from kit.assets import asset
from kit.house import hook
from kit.running import *  # noqa: F401,F403
from kit.stones import rock

C = "dam_pipes"
SIZE = {"s": (.16, RED), "m": (.4, TEA), "l": (.9, BLU)}


def flange(b, p, d, r, c):
    p, d = Vector(p), Vector(d)
    b.cyl(p - d * r * .18, p + d * r * .18, r * 1.4, "paint", c, n=16)
    if r > .3:
        for k in range(8):
            u = d.orthogonal().normalized()
            w = d.cross(u)
            o = p + (u * cos(tau * k / 8) + w * sin(tau * k / 8)) * r * 1.22
            b.cyl(o - d * r * .3, o + d * r * .3, r * .08, "steel", STL, n=5)


def pipe_kit(b, size, form):
    r, c = SIZE[size]
    L = {"s": 2, "m": 4, "l": 6}[size]
    if form == "straight":
        b.cyl((0, -L / 2, 0), (0, L / 2, 0), r, "paint", c, n=16)
        for s in (-1, 1):
            flange(b, (0, s * L / 2, 0), (0, 1, 0), r, c)
    elif form == "elbow":
        pipe(b, [(0, -r * 3, 0), (0, 0, 0), (r * 3, 0, 0)], r, c=c, flange=False)
        flange(b, (0, -r * 3, 0), (0, 1, 0), r, c)
        flange(b, (r * 3, 0, 0), (1, 0, 0), r, c)
    elif form == "tee":
        b.cyl((0, -r * 3, 0), (0, r * 3, 0), r, "paint", c, n=16)
        b.cyl((0, 0, 0), (r * 3, 0, 0), r, "paint", c, n=16)
        for p, d in (((0, -r * 3, 0), (0, 1, 0)), ((0, r * 3, 0), (0, 1, 0)), ((r * 3, 0, 0), (1, 0, 0))):
            flange(b, p, d, r, c)
    elif form == "riser":
        pipe(b, [(0, -r * 3, 0), (0, 0, 0), (0, 0, L)], r, c=c, flange=False)
        flange(b, (0, 0, L), (0, 0, 1), r, c)
    elif form == "valve":
        b.cyl((0, -r * 2.4, 0), (0, r * 2.4, 0), r, "paint", c, n=16)
        b.ball(0, 0, 0, r * 1.45, "paint", RED if c != RED else YEL, 14)
        b.cyl((0, 0, r), (0, 0, r * 2.8), r * .2, "steel", STL)
        handwheel(b, 0, 0, r * 2.9, r * 1.2, RED)
        hook(b, "use", -r - .9, 0, -.6, pi / 2, use="valve")
    elif form == "reducer":
        b.lathe([(0, r), (r, r), (r * 2.4, r * .6), (r * 3.4, r * .6)], (0, -r * 1.7, 0), (0, 9, 0), "paint", c, 16)
        flange(b, (0, -r * 1.7, 0), (0, 1, 0), r, c)
    elif form == "cap":
        b.lathe([(0, r), (r * .6, r), (r * 1.1, r * .7), (r * 1.3, .02)], (0, 0, 0), (0, 9, 0), "paint", c, 16)
        flange(b, (0, 0, 0), (0, 1, 0), r, c)


def support(b, k):
    if k == "saddle":
        b.prism([(-1.1, 0), (1.1, 0), (1, 1.1), (.75, 1.3), (.5, .95), (0, .8), (-.5, .95), (-.75, 1.3), (-1, 1.1)], -.4, .4, "concrete", CON, "y")
    elif k == "hanger":
        for s in (-1, 1):
            b.cyl((s * .5, 0, 0), (s * .5, 0, 1.4), .03, "steel", STL, n=6)
        b.box(0, 0, -.08, 1.2, .12, .1, "steel", YEL)
    elif k == "wall_bracket":
        b.box(0, -.4, 0, .12, .9, .12, "steel", YEL)
        b.beam((0, -.75, 0), (0, 0, -.6), .08, .08, "steel", YEL)
    elif k == "manifold":
        b.cyl((-1.6, 0, .9), (1.6, 0, .9), .25, "paint", BLU)
        for j in range(5):
            x = -1.2 + j * .6
            b.cyl((x, 0, .9), (x, 0, 2), .1, "paint", BLU, n=10)
            handwheel(b, x, -.2, 1.5, .14, (RED, YEL)[j % 2], "y")
            b.cyl((x, 0, 2), (x, 0, 2.1), .16, "paint", NAV, n=10)
        for s in (-1, 1):
            b.box(s * 1.3, 0, 0, .15, .5, .7, "steel", DGR)
        hook(b, "use", 0, -1.1, 0, use="valve")
    elif k == "gauge_cluster":
        for j, c in enumerate((RED, BLU, TEA)):
            b.cyl((-.4 + j * .4, 0, 0), (-.4 + j * .4, 0, .4), .03, "steel", STL, n=6)
            b.cyl((-.4 + j * .4, -.04, .5), (-.4 + j * .4, .04, .5), .14, "paint", c, n=16)
            b.cyl((-.4 + j * .4, -.05, .5), (-.4 + j * .4, -.04, .5), .12, "paint", WHT, n=16)
    elif k == "leak_clamp":
        b.ring(0, 0, 0, .44, .1, "paint", YEL, "y", 16, 4)
        for s in (-1, 1):
            b.box(s * .55, 0, -.1, .2, .3, .2, "steel", DGR)
    elif k == "strainer":
        b.cyl((0, -.8, 0), (0, .8, 0), .3, "paint", GRN)
        b.cyl((0, 0, 0), (0, -.5, -.8), .26, "paint", GRN)


def penstock(b, k):
    r = 2.1
    if k == "straight":
        b.cyl((0, -5, 0), (0, 5, 0), r, "paint", TEA, n=24)
        for y in (-5, -2.5, 0, 2.5, 5):
            b.ring(0, y, 0, r, .1, "paint", "25797e", "y", 24, 4)
    elif k == "bend":
        sweep(b, [(0, -6 * sin(pi / 2 * i / 8), 6 - 6 * cos(pi / 2 * i / 8)) for i in range(9)], r, "paint", TEA, 24)
    elif k == "anchor":
        b.box(0, 0, -3.4, 6, 4, 6.4, "concrete", CON)
        b.ring(0, -2.05, 0, r, .18, "steel", DGR, "y", 24, 5)
