"""Gates, hoists, gantry cranes, big valves and the cable car."""
from math import cos, pi, sin, tau
from kit.assets import asset
from kit.house import hook
from kit.running import *  # noqa: F401,F403
from .turbines import C
from .gates_base import *  # noqa: F401,F403


def cable(b, k):
    if k == "cabin":
        b.box(0, 0, .15, 2.2, 3, .15, "steel", DGR)
        for s in (-1, 1):
            b.box(s * 1.08, 0, .3, .06, 3, .8, "paint", RED)
            b.box(s * 1.08, 0, 1.1, .04, 2.9, 1, "glass", GLS, bev=0)
            b.box(0, s * 1.48, .3, 2.2 if s > 0 else .7, .06, .8, "paint", RED)
        for x in (-1.05, 1.05):
            for y in (-1.45, 1.45):
                b.box(x, y, .3, .1, .1, 2, "paint", RED)
        b.box(0, 0, 2.3, 2.4, 3.2, .16, "paint", WHT)
        b.beam((0, 0, 2.4), (0, 0, 4.4), .14, .14, "steel", DGR)
        for y in (-.5, .5):
            b.cyl((-.1, y, 4.45), (.1, y, 4.45), .22, "steel", STL)
        b.beam((0, -.6, 4.4), (0, .6, 4.4), .1, .14, "paint", YEL)
        hook(b, "seat", 0, 0, 1.6)
    elif k == "pylon":
        for s in (-1, 1):
            b.beam((s * 2.4, 0, -2), (s * .6, 0, 18), .5, .5, "paint", TEA)
        for z in (3, 7, 11, 15):
            e = 2.4 - 1.8 * (z + 2) / 20
            b.beam((-e, 0, z), (e, 0, z), .25, .25, "paint", TEA)
        b.box(0, 0, 18, 6, .5, .4, "paint", TEA)
        for s in (-1, 1):
            b.cyl((s * 2.8 - .1, 0, 18.5), (s * 2.8 + .1, 0, 18.5), .3, "steel", STL)
    elif k == "wheel":
        b.part("spinz_wheel", (0, 0, 4.4)).ring(0, 0, 4.4, 2, .16, "paint", YEL, n=28)
        for j in range(6):
            b.beam((0, 0, 4.4), (1.9 * cos(tau * j / 6), 1.9 * sin(tau * j / 6), 4.4), .14, .16, "paint", YEL)
        b.part("base").cyl((0, 0, 0), (0, 0, 4.4), .35, "steel", DGR)
    elif k == "rope_20":
        b.cyl((0, -10, 0), (0, 10, 0), .05, "steel", BLK, n=5)


def rig(b, k):
    if k == "trash_rack":
        for j in range(17):
            b.box(-4 + j * .5, 0, 0, .1, .3, 9, "steel", DGR, bev=0)
        for z in (.2, 3, 6, 8.8):
            b.box(0, .1, z, 8.4, .2, .25, "steel", RST)
    elif k == "trash_rake":
        b.box(0, 0, 8, 3, 2, .3, "paint", ORG)
        b.part("lift_rake", (0, -1, 2)).box(0, -1.1, 2, 2.8, .3, .4, "paint", ORG)
        for j in range(8):
            b.box(-1.2 + j * .34, -1.4, 1.8, .08, .5, .1, "steel", STL)
        b.part("base")
        for s in (-1, 1):
            b.box(s * 1.3, -.8, 0, .15, .2, 8, "steel", GRY)
    elif k == "stoplogs":
        for j in range(5):
            b.box(0, 0, .1 + j * .62, 8, .5, .55, "paint", (ORG, YEL)[j % 2])
    elif k == "lifting_beam":
        b.box(0, 0, .8, 6, .4, .6, "paint", YEL)
        for s in (-1, 0, 1):
            b.ring(s * 2.6, 0, .6 if s else 1.6, .22, .06, "steel", DGR, "y", 12, 5)
        for s in (-1, 1):
            b.box(s * 2, 0, 0, .3, .8, .8, "wood", TIM)
    elif k == "jack":
        b.cyl((0, 0, 0), (0, 0, .5), .22, "paint", YEL)
        b.part("lift_ram", (0, 0, .5)).cyl((0, 0, .3), (0, 0, .75), .12, "steel", STL)
        b.part("base").cyl((.2, 0, .15), (.45, 0, .15), .05, "rubber", BLK)
    elif k == "chain_hoist":
        b.box(0, 0, -.4, .4, .3, .4, "paint", ORG)
        for s in (-.08, .08):
            b.cyl((s, 0, -2.6), (s, 0, -.4), .015, "steel", STL, n=5)
        b.ring(0, 0, -2.7, .1, .03, "steel", DGR, "y", 10, 4, -2, 2)
    elif k == "spill_sheet":
        from .blocks import skin
        from .shape import R, SILL, thick
        prof = [(R - 4, SILL + .9), (R - 8, SILL - .4), (R - 12, SILL - 4.8)] + [(R - thick(z) - 2.9, z) for z in range(int(SILL) - 18, 20, -14)] + [(R - thick(14) - 4.5, 15.5), (R - thick(8) - 8, 8.5), (R - thick(4) - 16, 6), (R - thick(0) - 26, 9), (R - thick(0) - 34, 8.5), (R - thick(0) - 42, 4.8)]
        skin(b, prof, -1.15, 1.15, 4, "water", WHT, 0)
    elif k == "sluice_jet":
        sweep(b, [(0, -j * 2.2, -.16 * j * j) for j in range(9)], [.7 + .14 * j for j in range(9)], "water", WHT, 10)


asset(C, "spillway_gate", radial)
for n, w, h, c in (("sluice_gate", 2.4, 3, ORG), ("intake_gate", 5, 6, YEL), ("tailrace_gate", 8, 7, RED), ("canal_gate", 1.4, 1.4, BLU)):
    asset(C, n, slide, w, h, c)
asset(C, "gate_hoist_open", hoist, 0)
asset(C, "gate_hoist_covered", hoist, 1)
asset(C, "bridge_crane_160", bridge_crane, 25, YEL, "160 t")
asset(C, "bridge_crane_40", bridge_crane, 25, ORG, "40 t")
asset(C, "crest_gantry", crest_gantry)
for n, r, k, c in (("butterfly_large", 2, "butterfly", BLU), ("butterfly_small", .8, "butterfly", TEA), ("sphere_large", 1.5, "sphere", ORG), ("sphere_small", .7, "sphere", GRN), ("needle", .8, "needle", RED), ("gate_large", .8, "gate", BLU), ("gate_small", .4, "gate", RED)):
    asset(C, f"valve_{n}", valve, r, k, c)
for k in ("cabin", "pylon", "wheel", "rope_20"):
    asset(C, f"cablecar_{k}", cable, k, col=k != "rope_20")
for k in ("trash_rack", "trash_rake", "stoplogs", "lifting_beam", "jack", "chain_hoist", "spill_sheet", "sluice_jet"):
    asset(C, k, rig, k, col=k not in ("spill_sheet", "sluice_jet", "chain_hoist"))


def aux(b, k):
    """Smaller plant that stands beside the units."""
    if k == "penstock_manhole":
        b.cyl((0, 0, 0), (0, 0, .6), .55, "paint", BLU, n=18)
        for j in range(10):
            b.cyl((.48 * cos(tau * j / 10), .48 * sin(tau * j / 10), .6), (.48 * cos(tau * j / 10), .48 * sin(tau * j / 10), .7), .05, "steel", STL, n=6)
    elif k == "air_valve":
        b.lathe([(0, .2), (.5, .2), (.6, .4), (1, .4), (1.2, .1)], m="paint", c=TEA, n=14)
    elif k == "flow_meter":
        b.cyl((-.8, 0, .6), (.8, 0, .6), .3, "paint", BLU)
        b.box(0, 0, .85, .4, .3, .5, "paint", WHT)
        b.box(0, -.16, 1, .3, .01, .25, "screen", "ffffff", bev=0)
        for s in (-1, 1):
            b.box(s * .6, 0, 0, .2, .4, .35, "concrete", CON)
    elif k == "drainage_pump":
        motor(b, 0, 0, 2.2, .45, 1.2)
        b.cyl((0, 0, 0), (0, 0, 2.3), .3, "paint", GRN)
        pipe(b, [(0, 0, .8), (1.4, 0, .8), (1.4, 0, 3.4)], .2, c=GRN)
        hook(b, "use", 0, -1.5, 0, use="pump")
    elif k == "water_filter":
        for s in (-1, 1):
            b.lathe([(0, .3), (.1, .45), (1.4, .45), (1.6, .2)], (s * .6, 0, .2), (s * .6, 0, 9), "paint", BLU, 14)
        pipe(b, [(-1.4, 0, .5), (1.4, 0, .5)], .1, c=BLU)
    elif k == "vibration_post":
        b.box(0, 0, 0, .12, .12, 1.1, "paint", YEL)
        b.box(0, -.05, 1.1, .4, .14, .35, "screen", "ffffff", bev=0)
    elif k == "turbine_cutaway":
        from .turbines import francis, gatering
        b.box(0, 0, 0, 5, 5, .5, "wood", TIM)
        with b.at(0, 0, .6, 0):
            francis(b, .8)
            with b.at(0, 0, .2):
                gatering(b, 1) if b.lod in (0, 1) else None
        sign(b, "TURN ME", 0, -2.52, .06, 1.6, .36, 0, RED)
        hook(b, "use", 0, -3.2, 0, use="cutaway")
    elif k == "spare_shaft":
        b.lathe([(0, .9), (.25, .9), (.25, .5), (5.75, .5), (5.75, .9), (6, .9)], (-3, 0, 1.1), (9, 0, 1.1), "steel", STL, 20)
        for s in (-1, 1):
            b.box(s * 2, 0, 0, .5, 1.6, .65, "wood", TIM)
    elif k == "relief_valve":
        b.cyl((0, 0, 0), (0, 0, .8), .25, "paint", RED)
        b.lathe([(0, .3), (.5, .3), (.9, .08)], (0, 0, .8), (0, 0, 9), "paint", RED, 12)
        b.beam((0, 0, 1.6), (.8, 0, 1.75), .05, .05, "steel", STL)


for k in ("penstock_manhole", "air_valve", "flow_meter", "drainage_pump", "water_filter", "vibration_post", "turbine_cutaway", "spare_shaft", "relief_valve"):
    asset(C, k, aux, k)
