"""Interior modules: inspection galleries on a 10 m cell, lift shafts, stair flights and rock tunnels."""
from math import cos, pi, sin, tau
from kit.assets import asset
from kit.house import hook
from kit.running import *  # noqa: F401,F403
from .galleries_base import *  # noqa: F401,F403


def shaft(b, h, crown=False):
    """Lift shaft, 2.8 m clear, with its landing door on the -y side at the foot."""
    c = "b9b4a8"
    b.box(0, 1.5, 0, 3.2, .2, h, "concrete", c, bev=0)
    for s in (-1, 1):
        b.box(s * 1.5, 0, 0, .2, 3, h, "concrete", c, bev=0)
        b.box(s * 1.27, -1.5, 0, .64, .2, h, "concrete", c, bev=0)
        b.box(s * 1.35, .9, 0, .1, .14, h, "steel", STL, bev=0)
    b.box(0, -1.5, 2.5, 2, .2, h - 2.5, "concrete", c, bev=0)
    b.box(0, -1.45, 2.8, .5, .12, .12, "glow", LIT)
    if crown:
        b.box(0, 0, h, 3.2, 3.2, .3, "concrete", c)
        motor(b, 0, 0, h - 1, .35, 1)


def lift_car(b):
    """Car floor is z = 0; the door faces -y. Leaves are parts."""
    b.box(0, 0, -.14, 2.5, 2.6, .14, "steel", GRY, bev=0)
    b.box(0, 0, 2.5, 2.5, 2.6, .12, "steel", LGR, bev=0)
    b.box(0, 1.27, 0, 2.5, .06, 2.5, "steel", STL, bev=0)
    for s in (-1, 1):
        b.box(s * 1.22, 0, 0, .06, 2.6, 2.5, "steel", STL, bev=0)
        b.box(s * 1.18, 0, .95, .05, 2, .08, "steel", BRS, bev=0)
    b.box(0, 0, 2.44, 1.4, 1.4, .05, "glow", LIT, bev=0)
    b.box(1.16, -.9, 1, .05, .35, .7, "paint", DGR)
    for k in range(13):
        b.box(1.13, -1 + (k % 3) * .1, 1.06 + (k // 3) * .12, .02, .06, .06, "glow", LIT, bev=0)
    hook(b, "light", 0, 0, 2)
    for s in (-1, 1):
        b.part(f"leaf_{'LR'[s > 0]}", (s * .5, -1.28, 0)).box(s * .5, -1.28, 0, 1, .05, 2.45, "steel", STL, bev=0)
    b.part("base")


def stairwell(b, rise):
    """Dog-leg flight joining two gallery levels, entered from -y."""
    b.box(0, 1.5, -.25, 3.2, 8, .25, "concrete", "a9a59a", bev=0)
    n = round(rise / 3.5)
    for k in range(n):
        up = k % 2 == 0
        stairs(b, -.75 if up else .75, -1 if up else 4.2, k * rise / n, rise / n, 5.2, 1.3, 0 if up else pi, GRY, YEL)
        ramp_hull(b, -.75 if up else .75, -1 if up else 4.2, k * rise / n, rise / n, 5.2, 1.3, 0 if up else pi)
        b.box(0, 4.9 if up else -1.7, (k + 1) * rise / n - .15, 3, 1.5, .15, "steel", GRY, bev=0)
    for x, y, w, d in ((-1.65, 1.5, .2, 8.2), (1.65, 1.5, .2, 8.2), (0, 5.6, 3.4, .2)):
        b.box(x, y, 0, w, d, rise + 3, "concrete", "c9c4b8", bev=0)


def penetration(b, kind):
    wc = "8f8a80"
    if kind == "rock_bolt_wall":
        b.box(0, 0, 0, 4, .25, 3, "concrete", wc)
        for k in range(8):
            b.box(-1.5 + (k % 4), -.15, .7 + (k // 4) * 1.4, .25, .08, .25, "steel", DGR)
    elif kind == "seep_wall":
        b.box(0, 0, 0, 4, .2, 3, "concrete", "9aa79f")
        for k in range(5):
            b.box(-1.5 + k * .75, -.11, .2, .18, .02, 2.4 - .3 * (k % 3), "glass", "9fd0d8", bev=0)
    elif kind == "instrument_niche":
        b.box(0, .1, 0, 2, .2, 2.4, "concrete", wc)
        for k in range(3):
            b.cyl((-.6 + k * .6, -.02, 1.5), (-.6 + k * .6, -.12, 1.5), .2, "paint", WHT, n=14)
            b.beam((-.6 + k * .6, -.13, 1.5), (-.5 + k * .6, -.13, 1.62), .02, .02, "paint", RED)
        hook(b, "use", 0, -.8, 0, use="reading")
    elif kind == "pendulum":
        b.box(0, 0, 0, 1.2, 1.2, .1, "concrete", wc)
        b.cyl((0, 0, .5), (0, 0, 3), .006, "steel", STL, n=4)
        b.part("rock_bob", (0, 0, 3)).lathe([(0, .02), (.2, .14), (.5, .14), (.55, .02)], (0, 0, .25), (0, 0, 1), "steel", BRS, 12)
        b.part("base")
        for k in range(4):
            b.beam((.55 * cos(tau * k / 4 + .8), .55 * sin(tau * k / 4 + .8), .1), (.45 * cos(tau * k / 4 + .8), .45 * sin(tau * k / 4 + .8), 1.2), .04, .04, "steel", YEL)
        hook(b, "use", 0, -1.1, 0, use="reading")


for st in LOOK:
    for fo in ("straight", "end", "lift", "niche", "door"):
        asset(C, f"gallery_{st}_{fo}", gallery, st, fo)
    asset(C, f"gallery_{st}_adit", gallery, st, "adit")
asset(C, "lift_shaft_14", shaft, 14)
asset(C, "lift_shaft_head", shaft, 5, True)
asset(C, "lift_car", lift_car)
asset(C, "stairwell_14", stairwell, 14)
for k in ("rock_bolt_wall", "seep_wall", "instrument_niche", "pendulum"):
    asset(C, f"gallery_{k}", penetration, k)
