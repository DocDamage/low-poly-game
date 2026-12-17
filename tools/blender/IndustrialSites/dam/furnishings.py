"""Interior pieces for the dam (part one): exhibits, dining and lounge. Each faces -y."""
from math import cos, pi, sin, tau
from kit.assets import asset
from kit.house import hook
from kit.running import *  # noqa: F401,F403
from quarry.interiors import chair, mug, table

C = "dam_interiors"


def exhibit(b, k):
    if k == "dam_model":
        b.box(0, 0, 0, 3.2, 2.4, .8, "wood", TIM)
        b.box(0, 0, .8, 3.1, 2.3, .06, "grass", "6f9a52", bev=0)
        for s in (-1, 1):
            b.prism([(s * .75, .86), (s * 1.5, .86), (s * 1.5, 1.6)], -1.1, 1.1, "grass", "5f8a48", "y")
        for j in range(8):
            a = -.6 + j * .17
            b.box(1.2 * sin(a), -1.1 + 1.2 * cos(a), .86, .24, .1, .6, "concrete", WHT, -a, 0)
        b.box(0, .65, .86, 1.5, .85, .48, "glass", "58b0c4", bev=0)
        sign(b, "PRESS FOR FLOOD", 0, -1.22, .45, 1.8, .24, 0, RED)
        hook(b, "use", 0, -1.8, 0, use="model")
    elif k == "timeline_wall":
        b.box(0, 0, .5, 6, .12, 2.2, "paint", NAV)
        b.box(0, -.07, 1.5, 5.6, .02, .05, "paint", YEL, bev=0)
        for j, y in enumerate(("1911", "1938", "1957", "1961", "TODAY")):
            b.box(-2.4 + j * 1.2, -.08, 1.65, .8, .03, .6, "paint", (CRM, "c9b78f")[j % 2], bev=0)
            b.ball(-2.4 + j * 1.2, -.08, 1.52, .07, "paint", RED, 8)
            text(b, y, -2.4 + j * 1.2, -.08, 1.25, .22, 0, WHT)
    elif k == "diver_suit":
        b.cyl((0, 0, 0), (0, 0, .15), .7, "wood", TIM, n=18)
        for s in (-1, 1):
            b.lathe([(0, .16), (.1, .12), (.8, .14)], (s * .16, 0, .15), (s * .12, 0, 9), "fabric", "8d7a55", 10)
            b.lathe([(0, .12), (.7, .09)], (s * .3, 0, 1.45), (s * .75, -.1, .8), "fabric", "8d7a55", 10)
        b.lathe([(0, .26), (.35, .32), (.65, .22)], (0, 0, .9), (0, 0, 9), "fabric", "8d7a55", 14)
        b.ball(0, 0, 1.78, .25, "steel", BRS, 16)
        b.cyl((0, -.2, 1.8), (0, -.28, 1.8), .11, "glass", GLS, n=12)
    elif k == "fish_tank":
        b.box(0, 0, 0, 2.4, .9, .7, "wood", TIM)
        b.box(0, 0, .7, 2.3, .85, 1.1, "glass", "6fc0d8", bev=0)
        b.box(0, 0, 1.8, 2.4, .9, .12, "wood", TIM)
        for j in range(6):
            b.lathe([(0, .01), (.1, .06), (.22, .01)], (-.8 + j * .3, -.1 * (-1) ** j, .95 + .12 * (j % 4)), (9, 0, 1), "tile", (ORG, YEL, RED)[j % 3], 6)
        for j in range(5):
            b.lathe([(0, .05), (.6, .01)], (-1 + j * .5, .2, .72), (-1 + j * .5, .2, 9), "leaf", GRN, 5)
        hook(b, "use", 0, -1.2, 0, use="tank")
    elif k == "photo_wall":
        for j in range(8):
            x, z = -1.8 + (j % 4) * 1.2, 1 + (j // 4) * .75
            b.box(x, 0, z, .9, .05, .62, "wood", TIM)
            b.box(x, -.03, z + .06, .78, .01, .5, "paint", ("c9b78f", "a8bcc4", "d8c8a0")[j % 3], bev=0)
            b.prism([(x - .35, z + .08), (x + .3, z + .08), (x, z + .4)], -.04, -.036, "paint", "7d8a6a", "y")
    elif k == "water_wheel_toy":
        b.box(0, 0, 0, 1.4, 1, .7, "wood", WOD)
        b.part("spinx_wheel", (0, 0, 1.3)).ring(0, 0, 1.3, .45, .04, "paint", RED, "x", 16, 4)
        for j in range(8):
            b.box(0, .42 * cos(tau * j / 8), 1.26 + .42 * sin(tau * j / 8), .3, .1, .1, "paint", YEL, bev=0)
        b.part("base")
        hook(b, "use", 0, -1.2, 0, use="cutaway")
    elif k == "ticket_booth":
        b.box(0, 0, 0, 1.8, 1.2, 1, "wood", TEA)
        b.box(0, 0, 1, 1.75, 1.15, 1.1, "glass", GLS, bev=0)
        b.box(0, 0, 2.1, 2.1, 1.5, .2, "paint", RED)
        sign(b, "TICKETS", 0, -.78, 2.12, 1.5, .34, 0, NAV)
    elif k == "turnstile":
        b.box(-.5, 0, 0, .25, .9, 1, "steel", STL)
        b.part("spinx_arms", (-.35, 0, .85))
        for j in range(3):
            b.beam((-.35, 0, .85), (.3, .12 * cos(tau * j / 3), .85 + .35 * sin(tau * j / 3)), .05, .05, "steel", STL)
        b.part("base")
    elif k == "leaflet_rack":
        b.box(0, 0, 0, .8, .4, 1.6, "wood", WOD)
        for j in range(9):
            b.box(-.25 + (j % 3) * .25, -.22, .4 + (j // 3) * .4, .19, .03, .28, "paint", (ORG, BLU, YEL, GRN, RED)[j % 5], bev=0)


def dining(b, k):
    if k in ("bistro_table", "window_table"):
        if k == "bistro_table":
            b.lathe([(.7, .55), (.76, .55)], m="wood", c=TIM, n=20)
            b.cyl((0, 0, 0), (0, 0, .7), .06, "steel", DGR)
            seats = [(cos(tau * j / 3), sin(tau * j / 3), tau * j / 3 - pi / 2) for j in range(3)]
        else:
            table(b, 1.6, .9, .76, CRM, "fabric")
            seats = [(x, y, 0 if y > 0 else pi) for x in (-.4, .4) for y in (-.8, .8)]
        for x, y, a in seats:
            chair(b, x, y, a, TEA if k == "window_table" else ORG)
        b.lathe([(0, .05), (.16, .03), (.2, .05)], (0, 0, .76), (0, 0, 9), "tile", BLU, 10)
        b.ball(0, 0, 1.02, .08, "leaf", RED, 8)
        for x, y, a in seats[:2]:
            b.cyl((x * .4, y * .4, .76), (x * .4, y * .4, .78), .12, "tile", WHT, n=14)
            b.lathe([(0, .03), (.09, .02), (.1, .045), (.2, .05)], (x * .4 + .18, y * .4, .76), (x * .4 + .18, y * .4, 9), "glass", "cfe8f0", 8)
    elif k == "bar_counter":
        b.box(0, 0, 0, 4.4, .7, 1.05, "wood", TIM)
        b.box(0, -.05, 1.05, 4.6, .9, .06, "tile", DGR)
        for j in range(5):
            b.cyl((-1.8 + j * .9, -1, 0), (-1.8 + j * .9, -1, .7), .04, "steel", STL, n=8)
            b.cyl((-1.8 + j * .9, -1, .7), (-1.8 + j * .9, -1, .78), .19, "fabric", RED, n=14)
        for j in range(3):
            b.cyl((-.3 + j * .3, .1, 1.1), (-.3 + j * .3, .1, 1.5), .03, "steel", BRS, n=8)
        hook(b, "use", 1.3, -1.6, 0, use="snack")
    elif k == "bar_shelf":
        b.box(0, .12, .9, 3.6, .04, 1.4, "glass", "cfe0e6", bev=0)
        for z in (.9, 1.4, 1.9):
            b.box(0, 0, z, 3.6, .3, .05, "wood", WOD)
        for j in range(26):
            b.lathe([(0, .05), (.2, .05), (.26, .02), (.34, .02)], (-1.7 + (j % 13) * .28, 0, .95 + (j // 13) * .5), (-1.7 + (j % 13) * .28, 0, 9), "glass", (GRN, ORG, RED, CYA, YEL)[j * 3 % 5], 7)
    elif k == "buffet":
        b.box(0, 0, 0, 2.6, .9, .85, "fabric", WHT)
        for j in range(4):
            b.lathe([(0, .26), (.06, .28), (.1, .2), (.24, .04)], (-.95 + j * .63, 0, .85), (-.95 + j * .63, 0, 9), "steel", (STL, BRS)[j % 2], 14)
    elif k == "booth_seat":
        for s in (-1, 1):
            b.box(0, s * .95, 0, 1.6, .55, .45, "fabric", RED)
            b.box(0, s * 1.2, .45, 1.6, .14, .75, "fabric", RED)
        table(b, 1.4, .8, .75, WHT, "tile")
        mug(b, .2, .1, .75, YEL)
    elif k == "kitchen_island":
        b.box(0, 0, 0, 2.2, 1, .88, "steel", STL)
        b.box(0, 0, .88, 2.3, 1.1, .05, "wood", WOD)
        for j in range(5):
            b.ball(-.8 + j * .22, .2, 1, .08, "leaf", (RED, ORG, GRN)[j % 3], 8)
        b.box(.5, -.1, .93, .5, .35, .03, "wood", TIM)


for f, ks in {exhibit: ("dam_model", "timeline_wall", "diver_suit", "fish_tank", "photo_wall", "water_wheel_toy", "ticket_booth", "turnstile", "leaflet_rack"),
              dining: ("bistro_table", "window_table", "bar_counter", "bar_shelf", "buffet", "booth_seat", "kitchen_island")}.items():
    for k in ks:
        asset(C, k, f, k)
