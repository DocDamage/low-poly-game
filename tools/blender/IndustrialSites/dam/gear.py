"""Angling, diving, sailing, climbing and maintenance gear."""
from math import cos, pi, sin, tau
from kit.assets import asset
from kit.house import hook
from kit.running import *  # noqa: F401,F403
from .gear_base import *  # noqa: F401,F403


def climbing(b, k):
    if k == "harness":
        b.ring(0, 0, .3, .17, .03, "fabric", RED, n=14, k=4)
        for s in (-1, 1):
            b.ring(s * .1, 0, .08, .1, .025, "fabric", RED, n=12, k=4)
        b.ring(0, -.2, .3, .04, .01, "steel", STL, "y", 8, 4)
    elif k == "rope_drop_15":
        b.ghost()
        for s in (-.05, .05):
            b.cyl((s, 0, -15), (s, 0, 0), .02, "fabric", (ORG, CYA)[s > 0], n=6)
        b.ghost(False)
    elif k == "anchor_bolt":
        b.box(0, -.02, 0, .1, .04, .12, "steel", STL)
        b.ring(0, -.06, .04, .05, .012, "steel", STL, "x", 10, 4)
    elif k == "crash_mat":
        b.box(0, 0, 0, 3, 2, .4, "fabric", BLU, bev=.06)
    elif k == "via_ferrata_5":
        for j in range(12):
            for s in (-1, 1):
                b.beam((s * .22, 0, .2 + j * .4), (s * .22, -.18, .2 + j * .4), .03, .03, "steel", STL)
            b.beam((-.22, -.18, .2 + j * .4), (.22, -.18, .2 + j * .4), .03, .03, "steel", STL)


def upkeep(b, k):
    if k == "torque_wrench":
        b.cyl((0, -.5, .04), (0, .35, .04), .025, "steel", STL, n=8)
        b.cyl((0, .4, 0), (0, .4, .1), .06, "steel", DGR, n=10)
        b.cyl((0, -.5, .04), (0, -.3, .04), .035, "rubber", RED, n=8)
    elif k in ("scaffold_low", "scaffold_high"):
        n = 2 if k == "scaffold_low" else 4
        for j in range(n):
            for x in (-1.2, 1.2):
                for y in (-.6, .6):
                    b.box(x, y, j * 2, .06, .06, 2, "steel", STL, bev=0)
                b.beam((x, -.6, j * 2 + .1), (x, .6, j * 2 + 1.9), .04, .04, "steel", STL)
            b.box(0, 0, j * 2 + 1.95, 2.5, 1.3, .07, "wood", WOD, bev=0)
        rail(b, [(-1.2, -.6, n * 2), (1.2, -.6, n * 2), (1.2, .6, n * 2), (-1.2, .6, n * 2)], 1, closed=True)
        ladder(b, 1.25, 0, 0, n * 2, pi / 2, STL, False)
    elif k == "step_ladder":
        for s in (-1, 1):
            b.beam((s * .3, -.4, 0), (s * .2, 0, 1.8), .05, .04, "steel", YEL)
            b.beam((s * .3, .4, 0), (s * .2, 0, 1.8), .05, .04, "steel", YEL)
        for j in range(5):
            b.box(0, -.34 + j * .08, .3 + j * .34, .5, .12, .03, "steel", STL)
    elif k == "leak_bucket":
        b.lathe([(0, .14), (.3, .18)], m="steel", c=STL, n=14)
        b.cyl((0, 0, .22), (0, 0, .23), .16, "glass", "7cc4d4", n=12)
    elif k == "grout_pump":
        b.box(0, 0, .25, 1.4, .7, .3, "paint", ORG)
        b.lathe([(0, .15), (.5, .42)], (.35, 0, .55), (.35, 0, 9), "steel", GRY, 14)
        motor(b, -.35, 0, .55, .18, .5)
        for s in (-1, 1):
            wheel(b, s * .2 - .5, 0, .2, .2, .1, DGR, False)
    elif k == "cable_drum":
        for s in (-1, 1):
            b.cyl((s * .55, 0, 1), (s * .65, 0, 1), 1, "wood", WOD, n=20)
        b.cyl((-.55, 0, 1), (.55, 0, 1), .75, "rubber", BLK, n=18)
    elif k == "sandbags":
        for j in range(12):
            r, q = (0, j) if j < 5 else (1, j - 5) if j < 9 else (2, j - 9)
            b.box(-1 + q * .5 + r * .25, 0, r * .2, .48, .34, .2, "fabric", "b9a27a", bev=.06)
    elif k == "tool_trolley":
        for z in (.2, .75):
            b.box(0, 0, z, .9, .5, .05, "paint", RED)
        for x in (-.42, .42):
            for y in (-.22, .22):
                b.box(x, y, .05, .04, .04, .9, "steel", STL, bev=0)
        for j in range(4):
            b.box(-.3 + j * .2, 0, .8, .06, .3, .04, "steel", (STL, GRY)[j % 2], .2 * j)
    elif k == "stretcher_basket":
        b.lathe([(0, .25), (.2, .3), (1.8, .3), (2, .25)], (0, -1, .2), (0, 9, .2), "paint", ORG, 10)
        b.box(0, 0, .3, .5, 1.8, .22, "fabric", WHT)
    elif k == "rescue_bag":
        b.box(0, 0, 0, .6, .35, .4, "fabric", RED, bev=.06)
        b.box(0, -.18, .15, .2, .01, .07, "fabric", WHT, bev=0)
        b.box(0, -.18, .085, .07, .01, .2, "fabric", WHT, bev=0)
    elif k == "flare_gun":
        b.box(0, 0, .05, .05, .2, .06, "paint", ORG)
        b.box(0, -.08, 0, .04, .06, .1, "paint", ORG)
    elif k == "megaphone":
        b.lathe([(0, .04), (.1, .05), (.35, .14)], (0, -.15, .12), (0, 9, .12), "paint", WHT, 12)
        b.box(0, -.08, 0, .04, .05, .1, "paint", BLK)


for k in ("rod_fly", "rod_spin", "rod_big", "rod_rack", "tackle_box", "bait_bucket", "landing_net", "trophy_carp", "trophy_perch", "scales", "podium"):
    asset(C, k, angling, k, col=k in ("rod_rack", "podium"))
for k in ("scuba_tank", "tank_rack", "fins", "mask", "helmet_brass", "wetsuit_rail", "dive_flag", "underwater_torch"):
    asset(C, k, diving, k, col=k in ("tank_rack", "wetsuit_rail"))
for k in ("lifejacket", "lifejacket_rack", "lifebuoy", "buoy_red", "buoy_green", "buoy_race", "boom_float", "fuel_pump", "oars", "rope_coil", "anchor", "boat_trailer"):
    asset(C, k, sailing, k, col=k not in ("lifejacket", "oars", "rope_coil"))
for k in ("harness", "rope_drop_15", "anchor_bolt", "crash_mat", "via_ferrata_5"):
    asset(C, k, climbing, k, col=k == "crash_mat")
for k in ("torque_wrench", "scaffold_low", "scaffold_high", "step_ladder", "leak_bucket", "grout_pump", "cable_drum", "sandbags", "tool_trolley", "stretcher_basket", "rescue_bag", "flare_gun", "megaphone"):
    asset(C, k, upkeep, k, col=k in ("scaffold_low", "scaffold_high", "grout_pump", "cable_drum", "sandbags", "tool_trolley"))
