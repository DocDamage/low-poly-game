"""Headframe, cages, carts, narrow-gauge track and everything that stands in a tunnel."""
from math import cos, pi, sin, tau
from kit.assets import asset
from kit.house import hook
from kit.running import *  # noqa: F401,F403
from kit.stones import rock
from .rocks import STONE
from .tunnels import C, HW, SIDE, TOP, TURN, ARMS
from .minegear_base import *  # noqa: F401,F403


def jumbo(b):
    b.box(0, -.6, .5, 1.6, 3.4, .9, "paint", YEL)
    glassbox(b, 0, -1.1, 1.4, 1.3, 1.2, 1.3, YEL)
    for s in (-1, 1):
        for y in (-1.8, .6):
            wheel(b, s * .95, y, .45, .45, .35, DGR, False)
        b.part(f"rock_arm{s}", (s * .5, .9, 1.2))
        b.beam((s * .5, .9, 1.2), (s * .9, 3.4, 1.7), .2, .2, "paint", ORG)
        b.beam((s * .9, 2.2, 1.75), (s * .9, 5, 1.85), .18, .2, "steel", GRY)
        b.cyl((s * .9, 2.4, 1.95), (s * .9, 5.3, 2.02), .04, "steel", STL, n=6)
        b.part("base")


def prop(b, kind):
    if kind == "refuge":
        b.box(0, 0, 0, 2.2, 4.4, 2.3, "paint", ORG)
        b.box(0, -2.22, .2, .9, .08, 1.9, "paint", WHT)
        handwheel(b, 0, -2.3, 1.1, .22, DGR, "y")
        sign(b, "REFUGE", 0, -2.24, 2.35, 1.6, .4)
        b.box(.8, -2.2, 2, .25, .1, .2, "glow", "5aff8a")
    elif kind == "fan_door":
        for s in (-1, 1):
            b.box(s * (HW - .5), 0, 0, 1.1, .3, SIDE + .6, "concrete", CON, bev=0)
            b.box(s * .95, -.1, 0, 1.2, .1, 2.6, "paint", RED)
        b.box(0, 0, 2.6, 4.2, .3, 1.8, "concrete", CON, bev=0)
        b.ring(0, -.16, 3.4, .5, .06, "steel", DGR, "y")
    elif kind == "collapse":
        for k in range(16):
            rock(b, (k % 4 - 1.5) * 1.25, (k // 4 - 1.5) * .8, (k % 5) * .55, .95, .9, .85, k, list(STONE.values())[k % 4], sub=1)
        for s in (-1, 1):
            b.beam((s * 2, -1.4, 0), (-s * .8, .6, 3.4), .25, .25, "wood", TIM)
    elif kind == "ore_pass":
        b.box(0, 0, 0, 2.4, 2.4, .5, "concrete", CON)
        for k in range(6):
            b.beam((-1.1, -1 + k * .4, .55), (1.1, -1 + k * .4, .55), .1, .12, "steel", DGR)
    elif kind == "lamp_rack":
        b.box(0, 0, 0, 2.2, .35, 1.9, "paint", NAV)
        for k in range(15):
            b.cyl((-.85 + k % 5 * .42, -.18, .5 + k // 5 * .5), (-.85 + k % 5 * .42, -.3, .5 + k // 5 * .5), .09, "glow", LIT if k % 4 else "5aff8a", n=8)
    elif kind == "duct":
        b.cyl((0, -5, 0), (0, 5, 0), .42, "fabric", YEL, n=12)
        for k in range(10):
            b.ring(0, -4.5 + k, 0, .43, .03, "steel", DGR, "y", 12, 4)
    elif kind == "crate":
        for x, y, z in ((0, 0, 0), (.85, .1, 0), (.4, 0, .5)):
            b.box(x, y, z, .8, .5, .46, "wood", WOD)
            b.box(x, y - .26, z + .12, .5, .02, .2, "paint", ORG, bev=0)
    elif kind == "drill_hand":
        b.box(0, 0, .6, .16, .18, .5, "paint", ORG)
        b.cyl((0, 0, 0), (0, 0, .6), .025, "steel", STL, n=6)
        b.beam((-.25, 0, 1.08), (.25, 0, 1.08), .05, .05, "rubber", BLK)
    elif kind == "geode":
        rock(b, 0, 0, 0, 1.7, 1.1, 1.8, 5, STONE["basalt"])
        for k in range(14):
            a, t = tau * k / 14, .5 + .3 * (k % 3)
            b.lathe([(0, .1), (.4, .09), (.55, .01)], (t * cos(a), -.8, 1 + t * sin(a) * .8), (t * cos(a) * .6, -2, 1 + t * sin(a) * .5), "glow", "b07bff", 6)
    elif kind == "water_pool":
        b.prism([((2.1 + .2 * (k % 3)) * cos(tau * k / 12), (2.6 + .3 * (k % 2)) * sin(tau * k / 12)) for k in range(12)], -.02, .06, "glass", "58a7b8")
    elif kind == "cable_reel":
        for s in (-1, 1):
            b.cyl((s * .35, 0, .6), (s * .42, 0, .6), .6, "wood", WOD, n=16)
        b.cyl((-.35, 0, .6), (.35, 0, .6), .4, "rubber", RED, n=14)
    elif kind == "phone":
        b.box(0, 0, 0, .12, .12, 1.3, "paint", YEL)
        b.box(0, -.05, 1.3, .4, .25, .5, "paint", RED)
        b.beam((-.12, -.2, 1.65), (.12, -.2, 1.65), .07, .08, "rubber", BLK)
    elif kind == "first_aid":
        b.box(0, 0, 0, 1.1, .4, 1.7, "paint", WHT)
        for w, h in ((.5, .16), (.16, .5)):
            b.box(0, -.21, 1 - h / 2, w, .04, h, "paint", "4f8f5b", bev=0)
    elif kind == "ladderway":
        b.box(0, 0, 4.3, 2, 2, .12, "steel", GRY, bev=0)
        ladder(b, 0, -.4, 0, 4.4, 0, cage=False)
        rail(b, [(-1, 1, 4.4), (1, 1, 4.4)])
    elif kind == "bolt_mesh":
        for k in range(9):
            b.box(-2 + k * .5, 0, 0, .03, .03, 2.8, "steel", STL, bev=0)
            b.box(0, 0, .15 + k * .32, 4, .03, .03, "steel", STL, bev=0)
        for k in range(8):
            b.box(-1.6 + (k % 4) * 1.05, -.05, .8 + k // 4 * 1.2, .2, .06, .2, "steel", DGR)
    elif kind == "lhd":
        b.box(0, -1.4, .5, 1.7, 2.6, .9, "paint", YEL)
        glassbox(b, -.4, -.6, 1.4, .9, 1.1, .9, YEL)
        b.prism([(1.2, 1.2), (1.1, .3), (1.5, .1), (2.8, .1), (2.8, .2), (1.6, .35), (1.4, 1.2)], -1, 1, "steel", GRY, "x")
        b.beam((0, 0, .9), (0, 1.5, .6), .6, .4, "paint", YEL)
        for s in (-1, 1):
            for y in (-2, .5):
                wheel(b, s * .95, y, .55, .55, .45, DGR, False)
    elif kind == "regulator":
        for k in range(7):
            b.box(0, 0, .3 + k * .42, 4.6, .1, .3, "steel", GRY)
        for s in (-1, 1):
            b.box(s * 2.4, 0, 0, .3, .3, 3.3, "paint", YEL)
    else:
        b.box(0, 0, 0, .07, .07, 1.5, "paint", DGR)
        sign(b, kind.upper(), 0, -.05, 1.5, 2, .55, 0, {"flooded": BLU, "no entry": RED}.get(kind, GRN), both=True)


for h in (22, 30):
    asset(C, f"headframe_{h}", headframe, h)
asset(C, "hoist_drum", drum)
asset(C, "shaft_cage", cage)
asset(C, "shaft_skip", cage, True)
for n, c, l in (("stone", RST, STONE["granite"]), ("ore", "8a5a45", STONE["ironstone"]), ("gem", TEA, "a56be0")):
    asset(C, f"minecart_{n}", cart, c, l, n == "gem")
asset(C, "mine_locomotive", loco)
asset(C, "mine_mancar", mancar)
for f in ARMS:
    asset(C, f"mine_track_{f}", track, f, col=False)
asset(C, "drill_jumbo", jumbo)
for k in ("refuge", "fan_door", "collapse", "ore_pass", "lamp_rack", "duct", "crate", "drill_hand", "geode", "first_aid", "ladderway", "bolt_mesh", "lhd", "regulator", "water_pool", "cable_reel", "phone", "flooded", "no entry", "exit", "deep level"):
    asset(C, "mine_" + k.replace(" ", "_"), prop, k, col=k not in ("duct", "water_pool"))
