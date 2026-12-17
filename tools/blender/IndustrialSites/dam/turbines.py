"""Turbine and generator assemblies. spinz_ parts turn with the unit."""
from math import cos, pi, sin, tau
from kit.assets import asset
from kit.house import hook
from kit.running import *  # noqa: F401,F403
from .turbines_base import *  # noqa: F401,F403


def pit(b):
    """Turbine pit between the machine floor and the runner: barrel, shaft, guide ring and servomotors."""
    for k in range(20):
        a = tau * (k + .5) / 20
        if k not in (14, 15):
            with b.at(5.2 * cos(a), 5.2 * sin(a), 0, a):
                b.box(0, 0, 0, .5, 1.72, 6.4, "concrete", "bdb6a7" if k % 2 else "c8c2b3", bev=0)
    b.box(0, 0, -.2, 9.6, 9.6, .2, "steel", GRY, bev=0)
    b.part("spinz_shaft", (0, 0, 0)).cyl((0, 0, 0), (0, 0, 6.4), .55, "steel", STL, n=18)
    b.cyl((0, 0, 1.1), (0, 0, 1.5), 1, "steel", GRY, n=18)
    for k in range(10):
        b.cyl((.8 * cos(tau * k / 10), .8 * sin(tau * k / 10), 1.5), (.8 * cos(tau * k / 10), .8 * sin(tau * k / 10), 1.65), .09, "steel", BRS, n=6)
    b.part("base")
    b.ring(0, 0, .35, 2.6, .22, "paint", RED, n=26)
    for s in (-1, 1):
        b.cyl((s * 2.6, -1.2, .4), (s * 2.6, 1.4, .4), .2, "paint", YEL)
    for k in range(18):
        a = tau * k / 18
        b.cyl((2.1 * cos(a), 2.1 * sin(a), 0), (2.1 * cos(a), 2.1 * sin(a), .7), .08, "steel", DGR, n=6)
    b.ring(0, 0, 5.8, 4.6, .12, "glow", LIT, n=24, k=4)
    hook(b, "light", 0, 2.5, 4)


def core(b, k):
    if k == "stator":
        b.lathe([(0, 3), (1.6, 3)], cap=False, m="paint", c=GRN, n=32)
        b.lathe([(1.6, 2.2), (0, 2.2)], cap=False, m="paint", c=DGR, n=32)
        for j in range(36):
            a = tau * j / 36
            b.box(2.35 * cos(a), 2.35 * sin(a), -.2, .18, .1, 2, "steel", COP, a, 0)
        b.ring(0, 0, 1.6, 2.6, .42, "paint", GRN, n=32, k=4)
    elif k == "rotor":
        b.part("spinz_rotor", (0, 0, 0))
        b.cyl((0, 0, -1), (0, 0, 2.6), .35, "steel", STL)
        b.lathe([(0, 1.5), (1.4, 1.5)], m="paint", c=RED, n=28)
        for j in range(16):
            a = tau * j / 16
            b.box(1.65 * cos(a), 1.65 * sin(a), .05, .4, .4, 1.3, "steel", COP, a)
        b.part("base")
    elif k == "bearing":
        b.ring(0, 0, .3, 1, .3, "steel", BRS, n=24, k=4)
        for j in range(8):
            b.box(.62 * cos(tau * j / 8), .62 * sin(tau * j / 8), 0, .3, .34, .6, "steel", STL, tau * j / 8)
    elif k == "coupling":
        b.lathe([(0, .5), (.5, .5), (.5, .95), (.8, .95), (.8, .5), (1.3, .5)], m="steel", c=STL, n=22)
    elif k == "draft_tube":
        sweep(b, [(0, 0, 4), (0, 0, 2), (0, 0, .8), (0, -.8, 0), (0, -2.4, -.2), (0, -6, -.2)], [1.6, 1.8, 2, 2.1, 2.2, 2.5], "paint", TEA, 16)
    elif k == "governor":
        b.box(0, 0, 0, 1.6, .9, 1.9, "paint", TEA)
        b.box(0, -.46, 1, 1.1, .02, .6, "screen", "ffffff", bev=0)
        handwheel(b, 0, -.5, .6, .22, RED, "y")
        b.part("spinz_balls", (0, 0, 1.9)).cyl((0, 0, 1.9), (0, 0, 2.4), .04, "steel", BRS)
        for s in (-1, 1):
            b.beam((0, 0, 2.35), (s * .3, 0, 2.15), .03, .03, "steel", BRS)
            b.ball(s * .32, 0, 2.12, .08, "steel", BRS, 8)
        b.part("base")
        hook(b, "use", 0, -1.3, 0, use="governor")
    elif k == "oil_unit":
        b.lathe([(0, .3), (.1, .55), (2, .55), (2.2, .2)], (-.8, 0, .2), (-.8, 0, 9), "paint", YEL, 16)
        b.box(.6, 0, 0, 1.6, 1.2, .9, "paint", YEL)
        motor(b, .6, 0, .9, .28, .8)
        pipe(b, [(-.3, 0, .6), (.2, 0, .6), (.2, 0, 1.3)], .07, c=YEL, flange=False)
    elif k == "exciter":
        b.lathe([(0, .8), (1, .8), (1.2, .5)], m="paint", c=ORG, n=20)
        for j in range(3):
            b.ring(0, 0, .25 + j * .25, .82, .04, "steel", COP, n=20, k=4)
    elif k == "cooler_unit":
        b.box(0, 0, 0, 2.2, .7, 2.2, "paint", BLU)
        for j in range(12):
            b.box(-.95 + j * .172, -.37, .2, .06, .04, 1.8, "steel", STL, bev=0)
        pipe(b, [(1.1, 0, .4), (1.7, 0, .4), (1.7, 0, 2.6)], .12, c=BLU)
    elif k == "brake_ring":
        b.ring(0, 0, .2, 1.8, .1, "steel", GRY, n=26)
        for j in range(6):
            b.box(1.8 * cos(tau * j / 6), 1.8 * sin(tau * j / 6), 0, .4, .5, .45, "paint", RED, tau * j / 6)


def stand(b, f, *a, z=1.0):
    """A part on a workshop or museum stand."""
    for j in range(4):
        x, y = 1.3 * cos(tau * j / 4 + .8), 1.3 * sin(tau * j / 4 + .8)
        b.box(x, y, 0, .25, .25, z, "wood", TIM)
    b.box(0, 0, z - .15, 2.4, .25, .15, "wood", WOD)
    b.box(0, 0, z - .15, .25, 2.4, .15, "wood", WOD)
    with b.at(0, 0, z):
        f(b, *a)


for n, f, a in (("runner_francis", francis, ()), ("runner_kaplan", kaplan, ()), ("runner_pelton", pelton, ()), ("spiral_case_teal", spiral, (3, TEA)), ("spiral_case_small", spiral, (1.8, ORG)), ("wicket_gates", gatering, (1,)), ("stay_ring", gatering, (0,)), ("turbine_pit", pit, ())):
    asset(C, n, f, *a)
for k in range(1, 7):
    asset(C, f"generator_unit_{k}", generator, k)
for k in ("stator", "rotor", "bearing", "coupling", "draft_tube", "governor", "oil_unit", "exciter", "cooler_unit", "brake_ring"):
    asset(C, k, core, k)
asset(C, "runner_francis_on_stand", stand, francis, .6, False)
asset(C, "runner_kaplan_on_stand", stand, kaplan, .6)
asset(C, "spare_blade", lambda b: (b.prism([(-.9, 0), (-.2, -.5), (.9, -.3), (1, .5), (0, .7)], .3, .42, "steel", BRS), b.box(0, 0, 0, 1.6, .3, .3, "wood", TIM)))
