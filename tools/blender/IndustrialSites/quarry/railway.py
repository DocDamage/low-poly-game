"""Freight railway: track modules, two locomotives, eight wagons, signals and yard furniture. Trains face +y."""
from math import cos, pi, radians, sin, tau
from kit.assets import asset
from kit.house import hook
from kit.running import *  # noqa: F401,F403
from kit.stones import rock
from .crushing import frame, hopper
from .railway_base import *  # noqa: F401,F403


def signal(b, kind):
    b.box(0, 0, -.2, .7, .7, .3, "concrete", CON)
    b.cyl((0, 0, 0), (0, 0, 4.6 if kind != "dwarf" else .6), .09, "paint", LGR, n=8)
    if kind in ("three", "dwarf"):
        z = 3.6 if kind == "three" else .5
        b.box(0, 0, z, .5, .25, 1.3, "paint", BLK)
        for k, c in enumerate(("ff4a3d", "ffc23d", "4dff8a")):
            b.cyl((0, -.14, z + .25 + k * .4), (0, -.2, z + .25 + k * .4), .13, "glow", c, n=10)
    elif kind == "semaphore":
        b.part("rock_arm", (0, 0, 4.3)).box(.75, -.1, 4.15, 1.5, .06, .3, "paint", RED)
        b.part("base")
    else:
        for a in (.8, -.8):
            with b.at(0, -.1, 3.6, 0, 0, a):
                b.box(0, 0, -.1, 1.6, .05, .2, "paint", WHT)
        for s in (-1, 1):
            b.cyl((s * .4, -.1, 2.7), (s * .4, -.2, 2.7), .17, "glow", "ff4a3d", n=10)
        b.part("rock_gate", (0, .3, 1.1)).box(3.4, .3, 1.05, 7, .1, .14, "paint", WHT)
        for k in range(4):
            b.box(1 + k * 1.7, .24, 1.04, .8, .02, .16, "paint", RED, bev=0)
        b.part("base")


def yard(b, kind):
    if kind == "buffer":
        for s in (-1, 1):
            b.beam((s * .75, 0, .4), (s * .75, 0, 1.6), .2, .2, "steel", RED)
            b.beam((s * .75, 1.8, .4), (s * .75, 0, 1.5), .16, .16, "steel", RED)
            b.cyl((s * .75, -.5, 1.3), (s * .75, 0, 1.3), .24, "steel", DGR)
        b.box(0, -.05, 1.1, 2.3, .25, .5, "wood", WHT)
    elif kind == "level_crossing":
        bed(b, line(8, 1))
        for x, w in ((-1.9, 1.9), (0, 1.3), (1.9, 1.9)):
            b.box(x, 4, .2, w, 6, .28, "wood", WOD, bev=0)
    elif kind == "platform":
        b.box(0, 0, -.3, 4, 20, 1.5, "concrete", CON, bev=0)
        b.box(-1.8, 0, 1.2, .3, 20, .02, "paint", YEL, bev=0)
        for y in (-6, 6):
            b.box(1, y, 1.2, .2, .2, 2.8, "paint", NAV)
        b.box(.6, 0, 4, 3, 15, .15, "paint", TEA)
        sign(b, "IRONRIDGE FREIGHT", 1.1, 0, 2.6, 4, .6, -pi / 2)
        stairs(b, 0, -11.9, -.0, 1.2, 1.9, 2)
        ramp_hull(b, 0, -11.9, 0, 1.2, 1.9, 2)
    elif kind == "gantry":
        for s in (-1, 1):
            for y in (-2, 2):
                b.beam((s * 4.4, y, 0), (s * 4, y * .5, 7.5), .35, .35, "paint", YEL)
            b.box(s * 4.4, 0, 0, .5, 5.4, .5, "paint", DGR)
        truss(b, (-7, 0, 7.4), (7, 0, 7.4), 1.8, 1.3, YEL, .14, 1.6)
        b.part("slide_trolley", (0, 0, 7.3)).box(0, 0, 6.8, 1.6, 1.8, .5, "paint", RED)
        b.cyl((0, 0, 4.6), (0, 0, 6.8), .05, "steel", BLK, n=5)
        b.box(0, 0, 4.1, 2.4, .5, .5, "paint", YEL)
        b.part("base")
        hook(b, "use", 5.6, 0, 0, use="gantry")
    elif kind == "water_crane":
        b.cyl((0, 0, 0), (0, 0, 4), .22, "paint", GRN)
        pipe(b, [(0, 0, 4), (0, 0, 4.4), (2.2, 0, 4.4), (2.2, 0, 3.4)], .16, c=GRN)
        handwheel(b, 0, -.4, 1.4, .25, RED, "y")
    elif kind == "relay_box":
        b.box(0, 0, 0, 1.2, .6, 1.5, "paint", LGR)
        b.box(0, -.31, .2, .5, .02, 1.1, "paint", GRY)
    elif kind == "switch_stand":
        b.box(0, 0, 0, .5, .5, .3, "steel", DGR)
        b.part("rock_lever", (0, 0, .3)).beam((0, 0, .3), (.35, 0, 1.3), .06, .06, "paint", RED)
        b.part("base").cyl((0, .15, .3), (0, .15, 1.6), .03, "steel", STL, n=6)
        b.box(0, .15, 1.5, .4, .04, .4, "paint", YEL, pi / 4)
    elif kind in ("sleeper_stack", "rail_stack"):
        for k in range(4):
            for i in range(6):
                if kind == "sleeper_stack":
                    b.box(*((-.75 + i * .3, 0) if k % 2 else (0, -.75 + i * .3)), k * .17, *((.25, 2.5) if k % 2 else (2.5, .25)), .15, "wood", TIM)
                else:
                    b.box(-.6 + i * .24, 0, k * .18, .12, 9, .15, "steel", RST, bev=0)
    elif kind == "handcar":
        b.box(0, 0, .9, 1.6, 2.4, .14, "wood", WOD)
        for y in (-.8, .8):
            for s in (-1, 1):
                b.cyl((s * G, y, H + .3), (s * (G + .1), y, H + .3), .3, "steel", GRY, n=12)
        b.beam((0, 0, 1), (0, 0, 2), .14, .14, "paint", RED)
        b.part("rock_lever", (0, 0, 2)).beam((0, -1, 2), (0, 1, 2), .08, .08, "steel", DGR)
        b.part("base")
    elif kind == "footbridge":
        for s in (-1, 1):
            for y in (-1, 1):
                b.box(s * 5, y, 0, .3, .3, 6, "paint", GRN)
        b.box(0, 0, 6, 11, 2.2, .2, "steel", GRY, bev=0)
        for y in (-1.05, 1.05):
            rail(b, [(-5.5, y, 6.2), (5.5, y, 6.2)], c=GRN)
        for s in (-1, 1):
            stairs(b, s * 14.9, 0, 0, 6.2, 9.4, 2, s * pi / 2, GRY, GRN)
            ramp_hull(b, s * 14.9, 0, 0, 6.2, 9.4, 2, s * pi / 2)
    elif kind == "pole":
        b.cyl((0, 0, -.3), (0, 0, 8), .14, "bark", TIM, .1, 8)
        for z in (7, 7.6):
            b.box(0, 0, z, 2, .12, .12, "wood", TIM)
            for x in (-.8, -.3, .3, .8):
                b.cyl((x, 0, z + .12), (x, 0, z + .3), .05, "tile", WHT, n=6)
    elif kind == "milepost":
        b.box(0, 0, 0, .3, .12, 1, "concrete", WHT)
        text(b, "1 KM", 0, -.07, .75, .13, 0, BLK)
    elif kind == "weigh_rail":
        bed(b, line(12, 1))
        for s in (-1, 1):
            b.box(s * 1.6, 6, .2, .5, 10, .3, "paint", YEL)
        b.box(2.8, 6, 0, .2, .2, 2.4, "paint", DGR)
        b.box(2.8, 5.9, 2.2, 1.6, .2, .8, "paint", BLK)
        text(b, "84.6 t", 2.8, 5.78, 2.6, .34, 0, "ff9a3c", "glow")


for L in (10, 20):
    asset(C, f"track_straight_{L}", lambda b, L: bed(b, line(L, L // 10)), L, col=False)
for n, s in (("left", 1), ("right", -1)):
    asset(C, f"track_curve_{n}", lambda b, s: bed(b, bend(80, 15, s)), s, col=False)
    asset(C, f"track_points_{n}", points, s, col=False)
asset(C, "locomotive_mainline", engine, 15, "c8402f", YEL, "IRONRIDGE")
asset(C, "locomotive_shunter", engine, 10, GRN, ORG, "YARD 2")
for n, L, k, c in (("hopper_grey", 12, "hopper", GRY), ("hopper_red", 12, "hopper", "b0503a"), ("gondola", 12, "gondola", NAV), ("tank", 12, "tank", BLK), ("container", 13, "flat", TEA), ("box", 12, "box", "8c5a3c"), ("caboose", 9, "van", RED)):
    asset(C, f"wagon_{n}", wagon, L, k, c)
for k in ("three", "dwarf", "semaphore", "crossing"):
    asset(C, f"signal_{k}", signal, k)
for k in ("buffer", "level_crossing", "platform", "gantry", "water_crane", "relay_box", "switch_stand", "sleeper_stack", "rail_stack", "handcar", "footbridge", "pole", "milepost", "weigh_rail"):
    asset(C, f"rail_{k}", yard, k, col=k not in ("level_crossing", "weigh_rail"))
from .plant import weighbridge  # noqa: E402
asset(C, "truck_weighbridge", weighbridge)
asset(C, "rail_load_bridge", lambda b: (frame(b, 6, 8, 6.2, ORG, .35), hopper(b, 4, 5, 1.8, 6.6, ORG), ladder(b, 3.9, 0, 0, 6.4, pi / 2)))
