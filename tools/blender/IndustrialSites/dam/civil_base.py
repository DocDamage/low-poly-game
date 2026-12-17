"""Concrete and steelwork outside the dam body: basin, tailrace, walls, bridges, jetties and paths: part 1 of 2."""
from math import cos, pi, sin, tau
from kit.assets import asset
from kit.house import hook
from kit.running import *  # noqa: F401,F403
from .blocks import DC, DD

C = "dam_structure"


def works(b, k):
    if k == "baffle_block":
        b.prism([(-1.5, 0), (1.5, 0), (1.5, 1.2), (.2, 2.4), (-1.5, 2.4)], -1.2, 1.2, "concrete", DC, "x")
    elif k == "end_sill":
        for i in range(5):
            b.prism([(-1.5, 0), (2, 0), (1, 2.2), (-1.5, 2.2)], -5 + i * 2.1, -3.6 + i * 2.1, "concrete", DD, "x")
        b.box(0, .2, 0, 10.4, 3, .9, "concrete", DC)
    elif k in ("training_wall", "retaining_wall", "quay_wall"):
        h = {"training_wall": 16, "retaining_wall": 9, "quay_wall": 6}[k]
        b.prism([(-.7, 0), (2.2, 0), (.7, h), (-.7, h)], -5, 5, "concrete", DC, "x")
        for x in (-3.4, 0, 3.4):
            b.prism([(1.2, 0), (3.2, 0), (.8, h * .9)], x - .3, x + .3, "concrete", DD, "x")
        rail(b, [(-5, 0, h), (5, 0, h)], c=TEA)
    elif k == "draft_outlet":
        for s in (-1, 1):
            b.box(s * 6, 0, 0, 4, 3, 15, "concrete", DC)
        b.box(0, 0, 9, 8, 3, 6, "concrete", DC)
        for i in range(7):
            b.box(-3.6 + i * 1.2, -.4, 0, .2, .3, 9, "steel", DGR, bev=0)
        b.box(0, .6, 0, 8, .2, 9, "paint", "1f2d33", bev=0)
    elif k == "intake_tower":
        b.lathe([(0, 5), (34, 5), (36, 6), (38, 6)], m="concrete", c=DC, n=20)
        b.box(0, 0, 38, 11, 11, .4, "concrete", DD)
        rail(b, [(-5.3, -5.3, 38.4), (5.3, -5.3, 38.4), (5.3, 5.3, 38.4), (-5.3, 5.3, 38.4)], closed=True, c=TEA)
        for i in range(10):
            a = tau * i / 10
            b.box(5 * cos(a), 5 * sin(a), 6, .5, .3, 22, "steel", DGR, a)
    elif k == "fish_ladder":
        for i in range(8):
            b.box(0, i * 2.5, i * .6 - 1, 3, 2.4, 1, "concrete", DC)
            for s in (-1, 1):
                b.box(s * 1.6, i * 2.5, i * .6 - 1, .25, 2.5, 2.2, "concrete", DD)
            b.box(.4, i * 2.5 + 1.1, i * .6, 2, .2, .6, "concrete", DD)
            b.box(0, i * 2.5, i * .6 + .25, 2.9, 2.2, .04, "glass", "7cc4d4", bev=0)
    elif k == "fish_counter":
        b.box(0, 0, 0, 3, 2, 2.6, "concrete", DC)
        b.box(0, -1.02, .6, 2.2, .06, 1.4, "glass", GLS)
        sign(b, "FISH TODAY 412", 0, -1.02, 2.1, 2.4, .4)


def way(b, k):
    if k == "river_bridge":
        for s in (-1, 1):
            truss(b, (-20, s * 3.6, 0), (20, s * 3.6, 0), .5, 3, TEA, .22, 4)
        b.box(0, 0, -.5, 40, 7.4, .5, "concrete", DD, bev=0)
        b.box(0, 0, 0, 40, 6, .06, "asphalt", "6b7075", bev=0)
        for x in (-19, 19):
            b.box(x, 0, -14, 2, 7, 13.5, "concrete", DC)
    elif k == "footbridge_rope":
        for i in range(30):
            z = -1.6 * sin(pi * (i + .5) / 30)
            b.box(-14.5 + i, 0, z, .8, 1.4, .07, "wood", WOD, bev=0)
        for s in (-1, 1):
            sweep(b, [(-15 + i * 3, s * .75, 1.1 - 1.6 * sin(pi * i / 10)) for i in range(11)], .04, "fabric", CRM, 6)
            for i in range(11):
                b.beam((-15 + i * 3, s * .75, -1.6 * sin(pi * i / 10)), (-15 + i * 3, s * .75, 1.1 - 1.6 * sin(pi * i / 10)), .02, .02, "fabric", CRM)
            for x in (-15.2, 15.2):
                b.box(x, s * .8, -1, .25, .25, 2.6, "wood", TIM)
    elif k == "catwalk_10":
        b.box(0, 0, -.1, 10.04, 1.5, .1, "steel", GRY, bev=0)
        for s in (-1, 1):
            rail(b, [(-5, s * .72, 0), (5, s * .72, 0)])
        for x in (-4, 4):
            b.beam((x, .7, -.1), (x, 1.6, -1.6), .12, .12, "steel", DGR)
    elif k in ("jetty_10", "jetty_tee", "floating_dock"):
        c = WOD if k != "floating_dock" else LGR
        w = 2.6 if k != "floating_dock" else 4
        for i in range(17):
            b.box(0, -4.7 + i * .588, 0, w, .54, .08, "wood" if c == WOD else "steel", c, bev=0)
        if k == "jetty_tee":
            b.box(0, 5.8, 0, 9, 2.4, .08, "wood", WOD, bev=0)
        for s in (-1, 1):
            for y in (-4, 0, 4):
                if k == "floating_dock":
                    b.cyl((s * 1.4, y - 1.6, -.4), (s * 1.4, y + 1.6, -.4), .42, "paint", ORG, n=12)
                else:
                    b.cyl((s * w * .46, y, -7), (s * w * .46, y, .9), .14, "wood", TIM, n=8)
            b.box(s * w * .4, 2, .08, .3, .1, .12, "steel", DGR)
    elif k == "boat_ramp":
        b.prism([(-10, 1.2), (10, -2.6), (10, -3.4), (-10, -3)], -3, 3, "concrete", DC, "x")
        for i in range(12):
            b.box(0, -9 + i * 1.6, 1.02 - i * .305, 5.6, .12, .06, "concrete", DD)
    elif k in ("steps_hill", "steps_steel"):
        stairs(b, 0, 0, 0, 5, 7.5, 2.2, 0, DC if k == "steps_hill" else GRY, TEA if k == "steps_hill" else YEL, "concrete" if k == "steps_hill" else "steel")
        ramp_hull(b, 0, 0, 0, 5, 7.5, 2.2)
    elif k == "guard_rail":
        for x in (-2, 0, 2):
            b.box(x, 0, 0, .12, .12, .8, "steel", DGR)
        b.box(0, -.08, .45, 4.04, .06, .32, "steel", STL, bev=.02)
    elif k == "rock_net":
        for i in range(7):
            b.beam((-3 + i, 0, 0), (-3 + i, -.5, 4), .04, .04, "steel", STL)
            b.beam((-3, -.5 * i / 7, i * .6), (3, -.5 * i / 7, i * .6), .03, .03, "steel", STL)
        for x in (-3, 3):
            b.box(x, 0, 0, .2, .2, 4.2, "paint", GRN)
    elif k == "tunnel_mouth":
        for s in (-1, 1):
            b.box(s * 4.2, 0, 0, 3, 1.6, 7, "concrete", DC)
        b.box(0, 0, 4.6, 5.6, 1.6, 2.4, "concrete", DC)
        sign(b, "RESEARCH B", 0, -.82, 5.2, 3.2, .7, 0, DGR)
        b.part("slide_door", (5.5, .3, 0)).box(5.5, .3, 0, 5.4, .3, 4.6, "steel", GRY)
        for i in range(5):
            b.box(3.5 + i, .12, 0, .15, .1, 4.6, "paint", YEL)
        b.part("base")
