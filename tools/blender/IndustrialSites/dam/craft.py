"""20 boats, submersibles and service vehicles. Forward is +y; a boat floats with its waterline at z = 0."""
from math import cos, pi, sin, tau
from kit.assets import asset
from kit.house import hook
from kit.running import *  # noqa: F401,F403
from quarry.haulers import axles, cab, lamps, truck
from .craft_base import *  # noqa: F401,F403


def small(b, k):
    if k == "rowboat":
        hull(b, 3.8, 1.4, .5, "a05a3c", .2, deck="c9a06a", m="wood", band=CRM)
        for y in (-1, .1):
            b.box(0, y, .5, 1.3, .3, .05, "wood", WOD)
        for s in (-1, 1):
            b.cyl((s * .5, 0, .6), (s * 2, -.6, .15), .03, "wood", WOD, n=6)
            b.box(s * 2.05, -.62, .05, .5, .16, .03, "wood", WOD, -s * .4)
        hook(b, "seat", 0, -.2, 1)
    elif k == "kayak":
        hull(b, 4.2, .75, .25, ORG, .15, .1)
        b.ring(0, -.1, .3, .32, .04, "rubber", BLK, n=14)
        b.cyl((-1, .3, .6), (1, .3, .75), .02, "steel", BLK, n=6)
        hook(b, "seat", 0, -.1, .8)
    elif k == "dinghy_sail":
        hull(b, 4.6, 1.7, .55, BLU, .3, deck=WOD, band=WHT)
        b.cyl((0, .6, .5), (0, .6, 6), .05, "wood", WOD, .03, 8)
        b.prism([(.5, 1.2), (.5, 5.8), (-2, 1.2)], -.01, .01, "fabric", WHT, "x")
        b.prism([(.7, 5), (.7, 1), (2.2, .9)], -.01, .01, "fabric", ORG, "x")
        hook(b, "seat", 0, -1, 1)
    elif k == "tour_boat":
        hull(b, 14, 4.2, 1.2, WHT, .6, deck=WOD, band=TEA)
        b.box(0, -1, 1.25, 3.6, 8, 1, "paint", WHT)
        b.box(0, -1, 2.25, 3.5, 7.9, .9, "glass", GLS, bev=0)
        b.box(0, -1, 3.15, 4, 8.6, .16, "paint", TEA)
        for j in range(5):
            for s in (-1, 1):
                b.box(s * .95, -4 + j * 1.4, 3.31, 1.2, .5, .8, "wood", ORG)
        rail(b, [(-1.95, -5.2, 3.3), (-1.95, 3.2, 3.3), (1.95, 3.2, 3.3), (1.95, -5.2, 3.3)], 1, WHT, True)
        sign(b, "LADY OF THE LAKE", 0, 3.35, 2.6, 3, .4, pi, TEA)
        hook(b, "seat", 0, 2.6, 2.4)
    elif k == "work_barge":
        b.box(0, 0, -.5, 6, 14, 1.3, "rust", RST)
        b.box(0, 0, .8, 5.8, 13.8, .08, "steel", GRY, bev=0)
        glassbox(b, 1.4, -5, .88, 2.4, 2.4, 2.4, YEL)
        b.part("slew_crane", (0, 2, .88)).cyl((0, 2, .9), (0, 2, 2.4), .5, "paint", ORG)
        truss(b, (0, 2, 2.4), (0, 9, 6.5), .7, .7, ORG, .07, 1.2)
        b.part("base")
        for y in (-6.5, 6.5):
            for s in (-1, 1):
                b.ring(s * 3.05, y * .8, .2, .4, .16, "rubber", BLK, "x", 14, 6)
    elif k == "pontoon_raft":
        for s in (-1, 1):
            b.cyl((s * 1, -2.4, 0), (s * 1, 2.4, 0), .4, "paint", LGR, n=12)
        b.box(0, 0, .4, 3, 5, .12, "wood", WOD)
        rail(b, [(-1.45, -2.4, .5), (-1.45, 2.4, .5), (1.45, 2.4, .5), (1.45, -2.4, .5)], .9, WHT, kick=False)
    elif k == "rov":
        b.box(0, 0, .15, .9, 1.2, .4, "paint", YEL)
        b.box(0, 0, -.15, 1, 1.3, .08, "steel", DGR)
        for s in (-1, 1):
            b.box(s * .48, 0, -.15, .05, 1.2, .35, "steel", DGR)
            b.cyl((s * .28, .6, .05), (s * .28, .68, .05), .09, "glow", LIT, n=10)
            b.part(f"spiny_thr{s}", (s * .3, -.62, .2)).cyl((s * .3, -.68, .2), (s * .3, -.6, .2), .13, "steel", BRS, n=6)
            b.part("base")
        b.ball(0, .6, .12, .14, "glass", BLK, 12)
        for s in (-.2, .2):
            b.beam((s, .6, -.1), (s * 1.3, 1.1, -.2), .05, .05, "steel", ORG)
        hook(b, "seat", 0, .1, .3)
    elif k == "mini_sub":
        b.lathe([(0, .1), (.5, .8), (1.4, 1), (3, 1), (4, .6), (4.4, .15)], (0, 2, .2), (0, -9, .2), "paint", ORG, 20)
        b.ball(0, 1.7, .25, .86, "glass", GLS, 18)
        for s in (-1, 1):
            b.cyl((s * 1, -1.4, -.5), (s * 1, 1.2, -.5), .22, "paint", BLK)
            b.cyl((s * .8, 1.4, .9), (s * .8, 1.6, .9), .16, "glow", LIT, n=10)
        b.cyl((0, -.2, 1.1), (0, -.2, 1.6), .42, "paint", ORG)
        b.part("spiny_prop", (0, -2.5, .2))
        for j in range(4):
            b.beam((0, -2.5, .2), (.5 * cos(tau * j / 4), -2.5, .2 + .5 * sin(tau * j / 4)), .2, .05, "steel", BRS)
        b.part("base")
        hook(b, "seat", 0, 1.1, .5)


def service(b, k):
    if k == "gallery_cart":
        b.box(0, 0, .3, 1, 2, .2, "paint", YEL)
        b.box(0, -.4, .5, .9, .45, .4, "fabric", BLK)
        b.box(0, .85, .5, .9, .15, .5, "paint", YEL)
        b.ring(0, .5, 1, .17, .02, "rubber", BLK, "y", 10, 4)
        b.box(0, -.95, .5, .9, .2, .35, "steel", DGR)
        lamps(b, .95, .7, .3, .07)
        hook(b, "seat", 0, -.3, 1.1)
        axles(b, .9, ((.65, 0), (-.65, 0)), .25, .18, STL)
    elif k == "wall_crawler":
        b.box(0, 0, .15, .8, 1, .3, "paint", ORG)
        for s in (-1, 1):
            with b.at(0, 0, 0):
                crawler(b, s * .5, 1.2, .3, .2)
        b.box(0, .4, .45, .2, .2, .2, "paint", BLK)
        b.cyl((0, .5, .55), (0, .54, .55), .07, "glass", CYA, n=10)
    elif k == "rescue_helicopter":
        b.lathe([(0, .1), (.6, .9), (1.8, 1.15), (4, 1.1), (5.2, .6), (9.4, .22)], (0, 3.2, 1.7), (0, -9, 1.9), "paint", RED, 18)
        b.ball(0, 2.1, 1.75, 1.02, "glass", GLS, 16)
        b.box(0, -6, 1.9, .1, .9, 1.9, "paint", WHT)
        for s in (-1, 1):
            b.cyl((s * 1, -2, .1), (s * 1, 2.2, .1), .07, "steel", DGR, n=8)
            for y in (-1, 1):
                b.beam((s * 1, y, .1), (s * .6, y, .9), .07, .07, "steel", DGR)
            text(b, "TITAN RESCUE", s * 1.15, -.4, 1.8, .34, s * pi / 2, WHT)
        b.cyl((0, 0, 2.7), (0, 0, 3.3), .14, "steel", STL)
        b.part("spinz_rotor", (0, 0, 3.3))
        for j in range(4):
            with b.at(0, 0, 3.3, tau * j / 4):
                b.box(2.6, 0, 0, 5, .28, .05, "paint", DGR)
        b.part("spinx_tail", (.2, -6.1, 2.6))
        for j in range(3):
            b.beam((.2, -6.1, 2.6), (.2, -6.1 + .7 * cos(tau * j / 3), 2.6 + .7 * sin(tau * j / 3)), .04, .14, "paint", WHT)
        b.part("base")
        hook(b, "seat", 0, 1.6, 1.9)


for k in ("patrol", "race_red", "race_teal", "race_gold", "fishing"):
    asset(C, f"boat_{k}", motorboat, k)
asset(C, "jetski_orange", jetski, ORG)
asset(C, "jetski_blue", jetski, BLU)
for k in ("rowboat", "kayak", "dinghy_sail", "tour_boat", "work_barge", "pontoon_raft", "rov", "mini_sub"):
    asset(C, k, small, k)
for k in ("gallery_cart", "wall_crawler", "rescue_helicopter"):
    asset(C, k, service, k)
asset(C, "service_van", truck, TEA, lambda b, L: (b.box(0, -1, 1.1, 2.4, L - 2.2, 1.9, "paint", TEA), [text(b, "TITAN DAM", s * 1.22, -1, 2.1, .5, s * pi / 2, WHT) for s in (-1, 1)]), 6)
asset(C, "fire_engine", truck, RED, lambda b, L: (b.box(0, -1, 1.1, 2.5, L - 2.4, 1.8, "paint", RED), b.beam((-.6, -3.4, 3.2), (-.6, 2.4, 3.2), .5, .12, "steel", STL), [b.box(s * 1.26, -1.4 + j * 1.4, 1.4, .03, 1.2, 1.1, "steel", LGR, bev=0) for s in (-1, 1) for j in range(2)], b.box(0, L / 2 - 1, 3.2, 1.6, .3, .2, "glow", "4aa8ff")), 7.6)
