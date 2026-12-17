"""Moving-machinery shapes: wheels, crawlers, motors, handwheels and cabs."""
from math import cos, pi, sin, tau
from .shapes import *  # noqa: F401,F403


def wheel(b, x, y, z, r, w, c=YEL, lug=True):
    """Tyre with the axle along x."""
    b.lathe([(-w / 2, r * .62), (-w / 2, r * .9), (-w * .36, r), (w * .36, r), (w / 2, r * .9), (w / 2, r * .62)], (x, y, z), (x + 1, y, z), "rubber", BLK, 22)
    b.cyl((x - w * .46, y, z), (x + w * .46, y, z), r * .56, "paint", c, n=16)
    b.cyl((x - w * .53, y, z), (x + w * .53, y, z), r * .2, "steel", DGR, n=8)
    for k in range(8):
        a = tau * k / 8
        b.cyl((x - w * .5, y + r * .4 * cos(a), z + r * .4 * sin(a)), (x + w * .5, y + r * .4 * cos(a), z + r * .4 * sin(a)), r * .04, "steel", STL, n=5)
    if lug and b.lod == 0:
        for k in range(18):
            a = tau * k / 18
            with b.at(x, y, z, 0, a):
                b.box((-1) ** k * w * .22, 0, r * .97, w * .46, r * .13, r * .06, "rubber", BLK, bev=0)


def crawler(b, x, L, h, w, c=DGR):
    """One track along y."""
    k, r = L / 2 - h / 2, h / 2
    out = [(-k + r * cos(a), r + r * sin(a)) for a in (1.5 * pi - pi * i / 6 for i in range(7))] + [(k + r * cos(a), r + r * sin(a)) for a in (.5 * pi - pi * i / 6 for i in range(7))]
    b.prism(out[::-1], x - w / 2, x + w / 2, "rubber", BLK, "x")
    for i in range(6):
        y = -k + 2 * k * i / 5
        b.cyl((x - w * .54, y, r * (1 if i in (0, 5) else .62)), (x + w * .54, y, r * (1 if i in (0, 5) else .62)), r * (.74 if i in (0, 5) else .42), "steel", c, n=12)
    n = max(8, int(2 * k / .42))
    for i in range(n):
        for z in (-.02, h - .05):
            b.box(x, -k + 2 * k * (i + .5) / n, z, w * 1.06, .16, .08, "steel", GRY, bev=0)


def motor(b, x, y, z, r=.4, L=1.1, c=BLU, axis="x"):
    with b.at(x, y, z, 0 if axis == "x" else pi / 2):
        b.cyl((-L / 2, 0, r), (L / 2, 0, r), r, "paint", c, n=14)
        for k in range(7):
            a = tau * k / 7
            b.beam((-L * .4, r * cos(a), r + r * sin(a)), (L * .4, r * cos(a), r + r * sin(a)), .05, .07, "paint", c)
        b.cyl((L / 2, 0, r), (L / 2 + r * .3, 0, r), r * .86, "paint", DGR, n=14)
        b.cyl((-L / 2 - r * .6, 0, r), (-L / 2, 0, r), r * .22, "steel", STL, n=8)
        b.box(0, 0, 0, L * .7, r * 1.5, r * .3, "paint", DGR)
        b.box(0, 0, r * 1.9, r * .7, r * .6, r * .35, "paint", c)


def handwheel(b, x, y, z, r=.3, c=RED, axis="z"):
    b.ring(x, y, z, r, r * .1, "paint", c, axis, 16, 5)
    for k in range(2):
        a = pi / 2 * k
        u = {"z": (cos(a), sin(a), 0), "y": (cos(a), 0, sin(a)), "x": (0, cos(a), sin(a))}[axis]
        b.beam([p - r * q for p, q in zip((x, y, z), u)], [p + r * q for p, q in zip((x, y, z), u)], r * .12, r * .12, "paint", c)


def glassbox(b, x, y, z, w, d, h, c=YEL, rz=0.0, t=.08):
    """A cab: posts, glass and a roof."""
    with b.at(x, y, z, rz):
        b.box(0, 0, 0, w, d, h * .34, "paint", c)
        b.box(0, 0, h * .34, w * .94, d * .94, h * .56, "glass", GLS, bev=0)
        for i in (-1, 1):
            for j in (-1, 1):
                b.box(i * (w - t) / 2, j * (d - t) / 2, h * .34, t, t, h * .57, "paint", c, bev=0)
        b.box(0, 0, h * .9, w * 1.08, d * 1.08, h * .1, "paint", c)
