"""44 furnished-interior pieces. Each one faces -y and stands on z = 0: part 1 of 3."""
from math import cos, pi, sin, tau
from kit.assets import asset
from kit.house import hook
from kit.running import *  # noqa: F401,F403
from kit.stones import rock

C = "quarry_interiors"


def chair(b, x, y, rz, c=NAV, wheels=False):
    with b.at(x, y, 0, rz):
        b.box(0, 0, .42, .46, .46, .08, "fabric", c)
        b.box(0, .22, .55, .44, .07, .45, "fabric", c)
        if wheels:
            b.cyl((0, 0, .1), (0, 0, .42), .04, "steel", STL)
            for k in range(5):
                b.beam((0, 0, .08), (.26 * cos(tau * k / 5), .26 * sin(tau * k / 5), .05), .05, .05, "steel", DGR)
        else:
            for i in (-.19, .19):
                for j in (-.19, .19):
                    b.box(i, j, 0, .04, .04, .42, "steel", DGR, bev=0)


def table(b, w, d, h=.74, c=WOD, m="wood"):
    b.box(0, 0, h - .05, w, d, .05, m, c)
    for i in (-1, 1):
        for j in (-1, 1):
            b.box(i * (w / 2 - .07), j * (d / 2 - .07), 0, .07, .07, h - .05, "steel", DGR, bev=0)


def monitor(b, x, y, z, w=.5):
    b.box(x, y, z, .2, .14, .02, "paint", BLK)
    b.box(x, y, z, .04, .04, .2, "paint", BLK)
    b.box(x, y, z + .14, w, .04, w * .6, "paint", BLK)
    b.box(x, y - .022, z + .16, w - .04, .01, w * .6 - .04, "screen", "ffffff", bev=0)


def mug(b, x, y, z, c=RED):
    b.cyl((x, y, z), (x, y, z + .1), .04, "tile", c, n=8)


def desk(b, kind):
    if kind == "office":
        table(b, 1.6, .75)
        monitor(b, .2, .15, .74)
        b.box(.2, -.15, .74, .45, .15, .02, "paint", LGR)
        mug(b, -.5, 0, .74)
        for k in range(4):
            b.box(-.55 + .01 * k, .2, .74 + k * .03, .25, .32, .028, "paint", (WHT, CRM)[k % 2], .1 * k, 0)
        b.box(-.6, 0, .1, .35, .6, .55, "paint", GRY)
        chair(b, 0, -.75, pi, NAV, True)
    elif kind == "reception":
        b.box(0, 0, 0, 3, .6, 1.02, "wood", WOD)
        b.box(0, -.05, 1.02, 3.2, .8, .06, "tile", WHT)
        b.box(0, -.32, .25, 2.6, .04, .4, "paint", ORG)
        monitor(b, -.8, .1, 1.08, .42)
        mug(b, .4, 0, 1.08, TEA)
        b.ball(1.1, -.1, 1.1, .06, "steel", BRS, 10)
        chair(b, 0, .8, 0, TEA, True)
    elif kind == "dispatch":
        b.prism([(-.45, 0), (.45, 0), (.45, .95), (.1, 1.0), (-.45, .72)], -1.5, 1.5, "paint", LGR, "x")
        for k in range(3):
            monitor(b, -1 + k, .25, .98, .8)
        for k in range(16):
            b.box(-1.3 + (k % 8) * .37, -.25 + (k // 8) * .16, .8 + (k // 8) * .07, .1, .08, .05, "glow", (RED, "5aff8a", YEL, CYA)[k % 4])
        chair(b, 0, -.95, pi, BLK, True)
        hook(b, "use", 0, -1.3, 0, use="console")
    elif kind == "drafting":
        with b.at(0, 0, .85, 0, .45):
            b.box(0, 0, 0, 1.4, .9, .05, "wood", CRM)
            b.box(0, 0, .05, 1.1, .7, .005, "paint", BLU, bev=0)
            for k in range(5):
                b.ring(-.1, 0, .06, .3 - k * .05, .006, "paint", WHT, n=14, k=3)
        for s in (-1, 1):
            b.box(s * .6, 0, 0, .06, .5, .85, "wood", TIM)
        chair(b, 0, -.9, pi, WOD)
    elif kind == "meeting":
        table(b, 3.4, 1.3, .75, TIM)
        for k in range(3):
            for s in (-1, 1):
                chair(b, -1.1 + k * 1.1, s * 1, 0 if s > 0 else pi, TEA)
        for k in range(4):
            b.box(-1 + k * .6, .2 * (-1) ** k, .75, .3, .22, .01, "paint", WHT, .3 * k, 0)
        mug(b, .3, -.1, .75)
