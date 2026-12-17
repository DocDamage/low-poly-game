"""Crushers, mills, screens, hoppers and separators. Part prefixes tell Godot how to move: spinx_, spiny_, spinz_, shake_, rock_: part 1 of 2."""
from math import cos, pi, sin, tau
from kit.assets import asset
from kit.house import hook
from kit.running import *  # noqa: F401,F403

C = "quarry_machinery"


def frame(b, w, d, h, c=DGR, t=.3, brace=True, deck=True):
    """Steel support with a walkable deck on top."""
    for x in (-w / 2, w / 2):
        for y in (-d / 2, d / 2):
            b.box(x, y, 0, t, t, h, "paint", c)
            b.box(x, y, -.3, t * 2.4, t * 2.4, .35, "concrete", CON)
    for x in (-w / 2, w / 2):
        b.beam((x, -d / 2, h), (x, d / 2, h), t, t, "paint", c)
        if brace:
            b.beam((x, -d / 2, .2), (x, d / 2, h), t * .5, t * .5, "paint", c)
    for y in (-d / 2, d / 2):
        b.beam((-w / 2, y, h), (w / 2, y, h), t, t, "paint", c)
    if deck:
        b.box(0, 0, h + t / 2, w + 1.6, d + 1.6, .1, "steel", GRY, bev=0)


def hopper(b, w, d, h, z=0.0, c=YEL, out=.35):
    t = .08
    for s in (-1, 1):
        b.prism([(s * w / 2, z + h), (s * w * out / 2, z), (s * (w * out / 2 - t), z), (s * (w / 2 - t), z + h)], -d / 2, d / 2, "paint", c, "y")
        b.prism([(s * d / 2, z + h), (s * d * out / 2, z), (s * (d * out / 2 - t), z), (s * (d / 2 - t), z + h)], -w / 2, w / 2, "paint", c, "x")
    for y in (-d / 2, d / 2):
        b.box(0, y, z + h - .2, w + .2, .16, .25, "paint", DGR)
    for x in (-w / 2, w / 2):
        b.box(x, 0, z + h - .2, .16, d + .2, .25, "paint", DGR)


def feedbin(b, w, d, h, legs):
    frame(b, w * .7, d * .7, legs, YEL, .28, deck=False)
    hopper(b, w, d, h, legs)
    for k in range(5):
        b.beam((-w / 2 + (k + .5) * w / 5, -d / 2, legs + h), (-w / 2 + (k + .5) * w / 5, d / 2, legs + h), .12, .18, "steel", DGR)


def flywheel(b, x, y, z, r, name="spinx_fly", c=RED):
    b.part(name, (x, y, z))
    b.ring(x, y, z, r * .88, r * .12, "paint", c, "x", 22, 6)
    b.cyl((x - .14, y, z), (x + .14, y, z), r * .22, "steel", DGR)
    for k in range(5):
        b.beam((x, y, z), (x, y + r * .85 * cos(tau * k / 5), z + r * .85 * sin(tau * k / 5)), .12, .14, "paint", c)
    b.part("base")


def jaw(b):
    for s in (-1, 1):
        b.prism([(-2, 0), (2.2, 0), (2.2, 1.6), (1.1, 3.6), (-2, 3.6)], s * 1.15 - .12, s * 1.15 + .12, "paint", YEL, "x")
        for y in (-1.2, 0, 1.2):
            b.box(s * 1.32, y, .2, .16, .2, 2.8, "paint", "d99a1f")
    b.box(0, -1.9, 0, 2.2, .25, 3.6, "paint", YEL)
    for k in range(7):
        b.box(-.9 + k * .3, -1.7, .4, .14, .16, 3, "steel", GRY)
    flywheel(b, -1.75, .9, 3, 1.05)
    flywheel(b, 1.75, .9, 3, 1.05, "spinx_fly2")
    b.cyl((-1.8, .9, 3), (1.8, .9, 3), .2, "steel", STL)
    motor(b, -1.9, 3, .1, .45, 1.2)
    b.part("rock_jaw", (0, .9, 3))
    b.prism([(.5, 3.5), (1.2, 3.2), (-.6, .4), (-.95, .5)], -.95, .95, "steel", GRY, "x")
    b.part("base")
    hook(b, "use", 0, -2.6, 0, use="crusher")


def cone(b, r, h, c, mode):
    b.lathe([(0, r * 1.1), (.3, r * 1.1), (.35, r * .8), (h * .45, r * .75), (h * .6, r), (h * .95, r * 1.02), (h, r * .9)], m="paint", c=c, n=24)
    for k in range(8):
        a = tau * k / 8
        b.beam((r * .78 * cos(a), r * .78 * sin(a), .3), (r * cos(a), r * sin(a), h * .62), .14, .2, "paint", DGR)
    b.part("spinz_head", (0, 0, h))
    b.lathe([(0, r * .75), (h * .25, r * .3), (h * .36, r * .12)], (0, 0, h), (0, 0, h + 1), "steel", GRY, 12)
    if mode:
        for k in range(3):
            b.beam((0, 0, h * 1.1), (r * .85 * cos(tau * k / 3), r * .85 * sin(tau * k / 3), h * 1.02), .2, .2, "steel", DGR)
    b.part("base")
    motor(b, r * 1.9, 0, .1, r * .3, r * .8)
    b.cyl((r * .7, 0, r * .4), (r * 1.6, 0, r * .4), .12, "steel", STL)


def rolls(b, teeth):
    b.box(0, 0, 0, 3.2, 3, .4, "paint", DGR)
    for s in (-1, 1):
        b.box(s * 1.5, 0, .4, .2, 2.8, 2, "paint", YEL)
        b.part(f"spinx_roll{s}", (0, s * .62, 1.3))
        b.cyl((-1.3, s * .62, 1.3), (1.3, s * .62, 1.3), .5, "steel", GRY, n=18)
        for i in range(teeth):
            for k in range(8):
                a = tau * (k + i * .4) / 8
                b.box(-1.1 + i * 2.2 / max(1, teeth - 1), s * .62 + .55 * cos(a), 1.22 + .55 * sin(a), .16, .16, .16, "steel", DGR)
        b.part("base")
    hopper(b, 3, 2.8, 1, 2.3)
    motor(b, 2.4, .6, .4, .38, 1)


def mill(b, r, L, c):
    for s in (-1, 1):
        b.box(0, s * (L / 2 + .6), 0, r * 1.6, .9, r * 1.1, "concrete", CON)
        b.cyl((0, s * L / 2, r * 1.45), (0, s * (L / 2 + 1), r * 1.45), r * .4, "steel", DGR)
    b.part("spiny_drum", (0, 0, r * 1.45))
    b.lathe([(0, r * .4), (r * .3, r), (L - r * .3, r), (L, r * .4)], (0, -L / 2, r * 1.45), (0, 0, r * 1.45), "paint", c, 24)
    for y in (-L * .3, 0, L * .3):
        b.ring(0, y, r * 1.45, r * 1.02, .09, "steel", DGR, "y", 24, 5)
    for k in range(10):
        a = tau * k / 10
        b.beam((r * 1.02 * cos(a), -L * .36, r * 1.45 + r * 1.02 * sin(a)), (r * 1.02 * cos(a), L * .36, r * 1.45 + r * 1.02 * sin(a)), .1, .1, "steel", GRY)
    b.part("base")
    motor(b, r * 1.5, L * .3, 0, .6, 1.6, BLU, "y")


def screen(b, decks, w, L, c):
    frame(b, w + .5, L * .7, 1.6, DGR, .22, deck=False)
    b.part("shake_deck", (0, 0, 1.8))
    with b.at(0, 0, 2.2, 0, -.2):
        for s in (-1, 1):
            b.prism([(-L / 2, -.5), (L / 2, -.5), (L / 2, .35 + decks * .35), (-L / 2, .35 + decks * .35)], s * w / 2 - .06, s * w / 2 + .06, "paint", c, "x")
            for k in range(3):
                b.cyl((s * w / 2, -L * .3 + k * L * .3, -.3), (s * (w / 2 + .2), -L * .3 + k * L * .3, -.3), .2, "steel", DGR, n=10)
        for k in range(decks):
            b.box(0, 0, -.3 + k * .45, w, L, .05, "steel", GRY, bev=0)
            for i in range(int(L / .5)):
                b.box(0, -L / 2 + .25 + i * .5, -.25 + k * .45, w, .05, .05, "steel", DGR, bev=0)
        b.cyl((-w / 2 - .4, 0, .1), (w / 2 + .4, 0, .1), .22, "paint", RED)
    b.part("base")
    for s in (-1, 1):
        for y in (-L * .33, L * .33):
            b.cyl((s * w * .55, y, 1.6), (s * w * .55, y, 2), .13, "steel", STL, n=8)
