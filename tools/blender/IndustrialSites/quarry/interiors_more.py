"""44 furnished-interior pieces. Each one faces -y and stands on z = 0: part 2 of 3."""
from math import cos, pi, sin, tau
from kit.assets import asset
from kit.house import hook
from kit.running import *  # noqa: F401,F403
from kit.stones import rock
from .interiors_base import *  # noqa: F401,F403


def food(b, kind):
    if kind == "canteen_table":
        table(b, 2.2, .9, .74, CRM, "tile")
        for k in range(3):
            for s in (-1, 1):
                chair(b, -.75 + k * .75, s * .75, 0 if s > 0 else pi, (ORG, TEA, YEL)[k])
                if (k + s) % 2:
                    b.cyl((-.75 + k * .75, s * .22, .74), (-.75 + k * .75, s * .22, .76), .13, "tile", WHT)
                    b.ball(-.75 + k * .75, s * .22, .77, .07, "leaf", (ORG, GRN)[k % 2], 8, .6)
        b.box(0, 0, .74, .08, .08, .18, "paint", RED)
    elif kind == "servery":
        b.box(0, 0, 0, 4, .9, .9, "steel", STL)
        b.box(0, -.5, .7, 4, .3, .04, "steel", STL)
        for k, c in enumerate((ORG, "b5651d", GRN, YEL, RED)):
            b.box(-1.6 + k * .8, 0, .9, .64, .6, .05, "leaf", c)
        b.box(0, -.3, 1.3, 4, .03, .35, "glass", GLS, bev=0)
        for k in range(5):
            b.cyl((-1.6 + k * .8, 0, 1.9), (-1.6 + k * .8, 0, 2.05), .16, "glow", ORG, .05)
    elif kind == "stove":
        b.box(0, 0, 0, 1.8, .8, .9, "steel", STL)
        for k in range(6):
            b.ring(-.6 + (k % 3) * .6, -.18 + (k // 3) * .36, .91, .11, .015, "steel", BLK, n=12, k=4)
        b.lathe([(0, .16), (.28, .16)], (-.6, .18, .92), (-.6, .18, 2), "steel", GRY)
        b.box(0, .1, 1.9, 1.9, .9, .4, "steel", STL)
        for k in range(6):
            b.cyl((-.7 + k * .28, -.4, .8), (-.7 + k * .28, -.44, .8), .04, "paint", BLK, n=8)
    elif kind == "fridge":
        b.box(0, 0, 0, 1.3, .8, 2.1, "steel", WHT)
        for s in (-1, 1):
            b.box(s * .33, -.41, .1, .6, .02, 1.9, "glass", GLS, bev=0)
            b.box(s * .06, -.45, .8, .03, .04, .5, "steel", STL)
        for k in range(12):
            b.cyl((-.5 + k % 4 * .33, -.43, .35 + k // 4 * .55), (-.5 + k % 4 * .33, -.43, .6 + k // 4 * .55), .05, "paint", (RED, GRN, ORG, BLU)[k % 4], n=7)
    elif kind == "sink":
        b.box(0, 0, 0, 1.8, .7, .86, "steel", STL)
        for s in (-1, 1):
            b.box(s * .42, 0, .8, .7, .48, .07, "steel", DGR)
        sweep(b, [(0, .25, .86), (0, .25, 1.15), (0, .1, 1.2), (0, 0, 1.1)], .02, "steel", STL, 6)
    elif kind == "vending":
        b.box(0, 0, 0, 1, .8, 1.9, "paint", RED)
        b.box(-.12, -.41, .6, .65, .02, 1.15, "glow", "fff0d0", bev=0)
        for k in range(16):
            b.box(-.36 + k % 4 * .16, -.43, .68 + k // 4 * .27, .1, .04, .16, "paint", (YEL, BLU, GRN, ORG)[(k + k // 4) % 4], bev=0)
        b.box(.36, -.42, 1, .16, .02, .3, "screen", "ffffff", bev=0)
        hook(b, "use", 0, -1, 0, use="snack")
    elif kind == "coffee":
        b.box(0, 0, 0, 1.2, .6, .9, "wood", WOD)
        b.box(-.2, .05, .9, .45, .4, .5, "paint", BLK)
        b.box(-.2, -.16, 1.2, .3, .02, .12, "screen", "ffffff", bev=0)
        for k in range(5):
            mug(b, .2 + (k % 3) * .12, -.1 + (k // 3) * .15, .9, (RED, TEA, YEL)[k % 3])
        hook(b, "use", 0, -.9, 0, use="snack")
    elif kind == "cooler":
        b.box(0, 0, 0, .34, .34, .95, "paint", WHT)
        b.lathe([(0, .08), (.06, .14), (.36, .14), (.4, .1)], (0, 0, .95), (0, 0, 2), "glass", "9fd5ef", 12)


def wash(b, kind):
    if kind == "lockers":
        for k in range(5):
            b.box(-.8 + k * .4, 0, .08, .39, .5, 1.85, "paint", (BLU, TEA)[k % 2])
            b.box(-.9 + k * .4, -.26, 1, .03, .03, .12, "steel", STL)
            for i in range(3):
                b.box(-.8 + k * .4, -.255, 1.6 + i * .07, .22, .01, .02, "paint", BLK, bev=0)
    elif kind == "locker_bench":
        b.box(0, 0, .42, 2, .35, .06, "wood", WOD)
        for s in (-1, 1):
            b.box(s * .8, 0, 0, .06, .3, .42, "steel", DGR)
        b.box(.5, 0, .48, .3, .22, .14, "rubber", BLK)
    elif kind == "shower":
        for s in (-1, 1):
            b.box(s * .55, 0, 0, .05, 1.1, 2.1, "tile", TEA, bev=0)
        b.box(0, .53, 0, 1.1, .05, 2.1, "tile", WHT, bev=0)
        sweep(b, [(0, .48, .9), (0, .48, 2), (0, .25, 2.05)], .018, "steel", STL, 6)
        b.cyl((0, .25, 2), (0, .25, 2.05), .1, "steel", STL)
    elif kind == "toilet":
        for s in (-1, 1):
            b.box(s * .5, 0, .15, .04, 1.4, 1.9, "paint", TEA, bev=0)
        b.box(.15, -.7, .15, .66, .04, 1.9, "paint", "287c81", bev=0)
        b.lathe([(0, .12), (.2, .14), (.38, .21), (.42, .2)], (0, .25, 0), (0, .25, 1), "tile", WHT, 12)
        b.box(0, .55, .4, .42, .18, .4, "tile", WHT)
    elif kind == "basins":
        b.box(0, .1, .75, 2.2, .5, .1, "tile", WHT)
        for k in range(3):
            b.lathe([(0, .08), (.12, .19)], (-.7 + k * .7, 0, .74), (-.7 + k * .7, 0, 2), "tile", LGR, 12)
        b.box(0, .33, 1.1, 2.1, .03, .8, "glass", WHT, bev=0)
    elif kind == "bunks":
        for z in (.35, 1.45):
            b.box(0, 0, z, .95, 2.05, .12, "wood", WOD)
            b.box(0, 0, z + .12, .9, 2, .16, "fabric", WHT)
            b.box(0, -.25, z + .2, .93, 1.4, .1, "fabric", (NAV, ORG)[z > 1])
            b.box(0, .8, z + .26, .6, .35, .1, "fabric", WHT)
        for i in (-.46, .46):
            for j in (-1, 1):
                b.box(i, j, 0, .07, .07, 1.95, "wood", TIM)
        ladder(b, .5, -.6, 0, 1.6, pi / 2, WOD, False)
