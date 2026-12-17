"""Trucks. Forward is +y. Wheels are parts named w<axle><L|R>; w0 steers: part 1 of 2."""
from math import cos, pi, sin
from kit.assets import asset
from kit.house import hook
from kit.running import *  # noqa: F401,F403

C = "quarry_vehicles"


def axles(b, track, rows, r, w, c):
    """rows: (y, dual). Each wheel set is a part turning about its axle."""
    for i, (y, dual) in enumerate(rows):
        for s, t in ((-1, "L"), (1, "R")):
            b.part(f"w{i}{t}", (s * track / 2, y, r))
            wheel(b, s * track / 2, y, r, r, w, c)
            if dual:
                wheel(b, s * (track / 2 - w * 1.08), y, r, r, w, c, False)
        b.part("base")
        b.cyl((-track / 2, y, r), (track / 2, y, r), r * .22, "steel", DGR, n=8)


def lamps(b, y, z, w, r=.12, back=False):
    for s in (-1, 1):
        b.cyl((s * w, y, z), (s * w, y + (-.06 if back else .06), z), r, "glow", "ff5a48" if back else LIT, n=10)


def cab(b, x, y, z, w, d, h, c=YEL):
    glassbox(b, x, y, z, w, d, h, c)
    b.box(x, y - d * .15, z + h * .1, w * .45, d * .32, h * .3, "fabric", BLK)
    b.ring(x, y + d * .2, z + h * .48, .2, .025, "rubber", BLK, "y", 12, 5)
    for s in (-1, 1):
        b.beam((x + s * w * .5, y + d * .5, z + h * .7), (x + s * (w * .5 + .35), y + d * .6, z + h * .7), .04, .04, "steel", BLK)
        b.box(x + s * (w * .5 + .38), y + d * .6, z + h * .45, .06, .22, h * .3, "paint", BLK)
    hook(b, "seat", x, y, z + h * .45)


def haul(b):
    """240 tonne class: 7.6 m wide, deck-mounted cab, tipping body."""
    for s in (-1, 1):
        b.beam((s * 1.1, -5.2, 2.1), (s * 1.1, 6, 2.1), .5, .9, "paint", DGR)
    b.box(0, 5.1, 1.5, 5, 1.7, 2.6, "paint", YEL)
    for k in range(7):
        b.box(0, 6, 1.75 + k * .3, 3, .08, .1, "steel", DGR, bev=0)
    b.box(0, 4.6, 4.1, 7.4, 2.9, .22, "paint", YEL)
    rail(b, [(-3.6, 3.2, 4.3), (-3.6, 6, 4.3), (3.6, 6, 4.3), (3.6, 3.2, 4.3)], 1)
    cab(b, -1.9, 4.5, 4.32, 2, 2.2, 1.9)
    b.box(1.7, 4.2, 4.32, 1.9, 1.7, 1.2, "paint", YEL)
    b.cyl((3, 4.2, 4.3), (3, 4.2, 5.9), .16, "steel", DGR)
    stairs(b, -2.2, 7.2, .9, 3.3, -1.3, .8)
    b.box(0, 6.25, 1.1, 7, .5, .7, "paint", DGR)
    lamps(b, 6.5, 1.5, 2.9, .2)
    text(b, "240", 1.7, 6.2, 3.2, .8, pi, BLK)
    for s in (-1, 1):
        b.cyl((s * 2.3, 1.4, 1.3), (s * 2.3, 3.1, 1.3), .62, "paint", DGR)
    axles(b, 6.1, ((3.9, 0), (-2.9, 1)), 1.85, 1.25, YEL)
    b.part("bed", (0, -4.4, 3.1))
    side = [(-6.1, 4.4), (-4.4, 2.9), (2.6, 3.35), (3.2, 5.5), (6.3, 6.5), (6.3, 6.72), (3, 5.9), (-6.1, 6.1)]
    for s in (-1, 1):
        b.prism(side, s * 3.5 - .12, s * 3.5 + .12, "paint", YEL, "x")
        for y in (-4.6, -3, -1.4, .2, 1.8):
            b.box(s * 3.72, y, 3.4, .22, .26, 2.4, "paint", "d99a1f")
    b.prism([(-6.1, 4.35), (-4.4, 2.8), (2.6, 3.2), (3.2, 5.5), (6.3, 6.5), (6.3, 6.75), (3, 5.8), (2.35, 3.5), (-4.4, 3.1), (-6.1, 4.65)], -3.5, 3.5, "steel", GRY, "x")
    for y in (-3.5, -1.5, .5):
        b.box(0, y, 2.75, 5.5, .3, .35, "paint", "d99a1f")
    b.part("load", (0, -1, 3.4), "bed").ghost()
    for k in range(9):
        from kit.stones import rock
        rock(b, (k % 3 - 1) * 1.9, -3 + (k // 3) * 1.9, 3.1, 1.5, 1.4, 1.5, k + 3, "a9a49c", sub=1)
    b.ghost(False).part("base")


def truck(b, c, body, L=8, cabc=None, rows=None, r=.55):
    """Road trucks share a frame; `body` draws what they carry."""
    b.box(0, 0, .75, 1, L, .28, "paint", DGR)
    b.box(0, L / 2 - .9, .7, 2.4, 1.8, .9, "paint", cabc or c)
    cab(b, 0, L / 2 - 1, 1.55, 2.3, 1.6, 1.6, cabc or c)
    b.box(0, L / 2 + .06, .45, 2.5, .2, .45, "paint", DGR)
    for k in range(5):
        b.box(0, L / 2 + .02, .95 + k * .12, 1.3, .05, .05, "steel", STL, bev=0)
    lamps(b, L / 2 + .14, .8, .95)
    lamps(b, -L / 2 - .02, .9, .95, .09, True)
    for s in (-1, 1):
        b.cyl((s * .95, .6, .75), (s * .95, 1.7, .75), .3, "steel", STL)
    body(b, L)
    axles(b, 2.05, rows or ((L / 2 - 1.1, 0), (-L / 2 + 2.4, 1), (-L / 2 + 1.1, 1)), r, .34, STL)
