"""Crushers, mills, screens, hoppers and separators. Part prefixes tell Godot how to move: spinx_, spiny_, spinz_, shake_, rock_."""
from math import cos, pi, sin, tau
from kit.assets import asset
from kit.house import hook
from kit.running import *  # noqa: F401,F403
from .crushing_base import *  # noqa: F401,F403


def trommel(b):
    frame(b, 2.4, 5, 1.4, YEL, .22, deck=False)
    b.part("spiny_drum", (0, 0, 2.5))
    for k in range(7):
        b.ring(0, -3 + k, 2.5, 1.05, .07, "steel", GRY, "y", 22, 5)
    for k in range(18):
        a = tau * k / 18
        b.beam((1.05 * cos(a), -3, 2.5 + 1.05 * sin(a)), (1.05 * cos(a), 3, 2.5 + 1.05 * sin(a)), .06, .06, "steel", DGR)
    b.part("base")
    b.box(0, 3.6, 1.2, 2.2, .7, 2.2, "paint", YEL)
    motor(b, 1.6, -2.6, 1.4, .35, .9, axis="y")


def feeder(b, grizzly):
    b.box(0, 0, .8, 2.4, 5, .3, "paint", DGR)
    for s in (-1, 1):
        b.box(s * 1.2, 0, .9, .12, 5, 1.1, "paint", YEL)
        for y in (-2, 2):
            b.box(s, y, 0, .25, .25, .9, "paint", DGR)
    b.part("shake_bed", (0, 0, 1.1))
    for k in range(11 if grizzly else 20):
        if grizzly:
            b.beam((-1 + k * .2, -2.4, 1.3), (-1 + k * .2, 2.4, 1.05), .08, .16, "steel", GRY)
        else:
            b.box(0, -2.4 + k * .25, 1.1, 2.2, .22, .14, "steel", GRY)
    b.part("base")
    motor(b, -1.7, 1.8, .6, .34, .9)


def sorter(b, words, c, beam):
    b.box(0, 0, .3, 2.2, 4.4, 2, "paint", c)
    b.box(0, 0, 2.3, 2.6, 2, .9, "paint", WHT)
    b.box(-1.12, .4, 1.2, .05, 1.4, .8, "screen", "ffffff", bev=0)
    b.box(0, 2.4, 1, 1.6, .5, .5, "steel", GRY)
    for k in range(5):
        b.box(1.12, -1.6 + k * .8, .9, .06, .4, .3, "glow", beam)
    text(b, words, -1.14, -1.2, 1.7, .34, -pi / 2, WHT)
    for s in (-1, 1):
        for y in (-1.9, 1.9):
            b.box(s * .9, y, 0, .2, .2, .3, "paint", DGR)
    hook(b, "use", -2, .4, 0, use="sorter")


def elevator(b, h):
    for s in (-1, 1):
        b.box(0, s * .75, 0, 1.2, .9, h, "paint", YEL)
    b.box(0, 0, h, 1.8, 3, 1.4, "paint", DGR)
    b.box(0, 0, 0, 1.8, 3.2, 1.5, "paint", DGR)
    ladder(b, .85, .6, 1.5, h + 1.4, pi / 2)
    b.part("lift_buckets", (0, 0, 1.5)).ghost()
    for k in range(int(h / 1.2)):
        b.box(-.62, .75, 1.6 + k * 1.2, .16, .6, .4, "steel", GRY)
    b.ghost(False).part("base")
    motor(b, 1.3, -.6, h + .2, .35, .9)


def dust(b, n):
    frame(b, n * 1.3, 1.8, 1.8, DGR, .2, deck=False)
    for k in range(n):
        x = (k - (n - 1) / 2) * 1.5
        with b.at(x, 0, 0):
            hopper(b, 1.4, 1.8, 1.1, 1, LGR, .2)
            b.box(0, 0, 2.1, 1.4, 1.8, 2.8, "paint", LGR)
            for i in range(4):
                b.box(0, -.92, 2.4 + i * .6, 1.2, .05, .08, "paint", GRY, bev=0)
    pipe(b, [(-n * .75, 0, 4), (-n * .75 - .9, 0, 4), (-n * .75 - .9, 0, .4)], .28, c=BLU)


def cyclone(b):
    frame(b, 1.8, 1.8, 2.2, YEL, .18, deck=False)
    b.lathe([(0, .15), (2, .85), (3.6, .85), (3.65, .4), (4.4, .4)], (0, 0, 1.2), (0, 0, 2.2), "paint", TEA, 18)
    pipe(b, [(0, 0, 5.4), (0, 0, 6.2), (1.8, 0, 6.2), (1.8, 0, 3)], .3, c=TEA)


def magnet(b):
    frame(b, 2.6, 1.6, 2.8, YEL, .2, deck=False)
    b.box(0, 0, 1.9, 2, 1.2, .55, "paint", RED)
    for s in (-1, 1):
        b.cyl((s * 1.15, -.6, 2.15), (s * 1.15, .6, 2.15), .28, "steel", GRY)
    b.box(0, 0, 2.45, 2.4, 1.1, .06, "rubber", BLK)
    b.box(0, 0, 1.82, 2.4, 1.1, .06, "rubber", BLK)


def tower(b, c, levels):
    """Crusher house: decks, stairs and a hopper mouth, big enough to climb."""
    for k in range(levels):
        z = k * 4.2
        for x in (-4, 4):
            for y in (-3.5, 3.5):
                b.box(x, y, z, .45, .45, 4.2, "paint", DGR)
            b.beam((x, -3.5, z + .2), (x, 3.5, z + 4), .2, .2, "paint", DGR)
        for x, y, w, d in ((0, -3.4, 9.4, 2.2), (0, 3.4, 9.4, 2.2), (-3.6, 0, 2.2, 4.6), (3.6, 0, 2.2, 4.6)):
            b.box(x, y, z + 4.1, w, d, .12, "steel", GRY, bev=0)
        rail(b, [(-4.7, -2.9, z + 4.2), (-4.7, 4.5, z + 4.2), (4.7, 4.5, z + 4.2), (4.7, -4.5, z + 4.2), (-3.2, -4.5, z + 4.2)])
        stairs(b, -5.5, -2.2 if k % 2 == 0 else -2.2, z, 4.2, 5.2, 1.1)
        ramp_hull(b, -5.5, -2.2, z, 4.2, 5.2, 1.1)
        b.box(-5.3, 3.6, z + 4.1, 1.5, 1.5, .12, "steel", GRY, bev=0)
        b.box(-5.5, -3.2, z + 4.1, 1.7, 1.9, .12, "steel", GRY, bev=0)
    z = levels * 4.2
    b.cyl((0, 0, 0), (0, 0, z - 2.4), 1.7, "paint", c, n=20)
    b.lathe([(0, 1.7), (.5, 2.3), (2, 2.4), (2.6, 1.9)], (0, 0, z - 2.6), (0, 0, z), "paint", c, 20)
    b.part("spinz_head", (0, 0, z))
    b.lathe([(0, 1.5), (.6, .6), (.9, .2)], (0, 0, z), (0, 0, z + 1), "steel", GRY, 10)
    b.part("base")


for n, f, a in (("jaw_crusher", jaw, ()), ("cone_crusher", cone, (1.5, 2.6, TEA, 0)), ("gyratory_crusher", cone, (2.6, 4.2, YEL, 1)), ("fine_cone_crusher", cone, (1, 1.8, GRN, 0)), ("roll_crusher_toothed", rolls, (6,)), ("roll_crusher_smooth", rolls, (0,)),
                ("ball_mill", mill, (1.3, 5, BLU)), ("sag_mill", mill, (2.6, 3.4, GRN)), ("vibrating_screen_single", screen, (1, 2, 4.4, YEL)), ("vibrating_screen_double", screen, (2, 2.4, 5.4, ORG)), ("vibrating_screen_triple", screen, (3, 2.8, 6.4, BLU)),
                ("trommel", trommel, ()), ("apron_feeder", feeder, (False,)), ("grizzly_feeder", feeder, (True,)), ("feed_hopper_small", feedbin, (4, 4, 2, 2.4)), ("feed_hopper_truck", feedbin, (9, 7, 3.6, 3.4)), ("surge_bin", feedbin, (5, 5, 4.4, 5)),
                ("optical_sorter", sorter, ("OPTICAL", NAV, "8ff0ff")), ("xray_sorter", sorter, ("X-RAY", "5e4a8f", "c79bff")), ("rock_elevator", elevator, (14,)), ("rock_elevator_tall", elevator, (22,)), ("dust_collector_2", dust, (2,)), ("dust_collector_4", dust, (4,)),
                ("cyclone_separator", cyclone, ()), ("magnetic_separator", magnet, ()), ("crusher_tower", tower, (YEL, 3)), ("secondary_tower", tower, (TEA, 2))):
    asset(C, n, f, *a)
