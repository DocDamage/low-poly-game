"""The main powerhouse: machine floor at z = 0, generator hall at z = 7. Origin is the middle of the 124 x 30 m plan."""
from math import cos, pi, sin
from kit.assets import asset
from kit.house import floor, hook, wall
from kit.running import *  # noqa: F401,F403
from quarry.buildings import E, N, W, put, room
from .furnishings import C

L, D, UP, TOP = 124, 30, 7.0, 29.0
UNITS = [-37 + 18 * i for i in range(6)]
WELLS = ((-47, -13.2), (59, -13.2))                        # stair foot (x, y); flights climb toward +x and -x


def shell(b):
    w, d = L / 2, D / 2
    out, inn = "c3beb0", "c9cdc6"
    b.box(0, 0, -8, L + 2, D + 2, 7.7, "concrete", "a8a294", bev=0)
    floor(b, -w, w, -d, d, 0, m="concrete", c="a9aca4", t=.3)
    adit = (w - 15, 3.4, 0, 3.1, "gap")                    # measured from the east end of the north wall
    wall(b, (-w, -d), (w, -d), 0, UP, .6, out, inn, "concrete")
    wall(b, (w, d), (-w, d), 0, UP, .6, out, inn, "concrete", [adit])
    for s in (-1, 1):
        wall(b, (s * w, -s * d), (s * w, s * d), 0, UP, .6, out, inn, "concrete")
    x0, x1 = WELLS[0][0] - .2, WELLS[0][0] + 10.4          # generator floor around two stairwells
    x2, x3 = WELLS[1][0] - 10.4, WELLS[1][0] + .2
    for a in ((-w, x0, -d, d), (x1, x2, -d, d), (x3, w, -d, d), (x0, x1, -d + 3, d), (x2, x3, -d + 3, d)):
        floor(b, *a, UP, m="tile", c="f1eee2", t=.5)
    for (x, y), s in zip(WELLS, (1, -1)):
        stairs(b, x, y, 0, UP, 10, 2, -s * pi / 2, GRY, TEA)
        ramp_hull(b, x, y, 0, UP, 10, 2, -s * pi / 2)
        rail(b, [(x, -d + 3, UP), (x + s * 10.2, -d + 3, UP)], c=TEA)
        rail(b, [(x, -d + .4, UP), (x, -d + 3, UP)], c=TEA)
    tall = [(8 + k * 9, 4.4, 7, 17, "win") for k in range(13)]
    south = [q for q in tall if abs(q[0] - (w - 54)) > 6.6] + [(w - 54, 8, 0, 6.5, "gap"), (w + 30, 2.4, 0, 2.6, "door")]
    south = [q for q in south if q[4] != "win" or abs(q[0] - (w + 30)) > 3.6]
    out, inn = "d9d3c3", "dfe3dd"
    wall(b, (-w, -d), (w, -d), UP, TOP - UP, .6, out, inn, "concrete", south, TEA)
    wall(b, (w, d), (-w, d), UP, TOP - UP, .6, out, inn, "concrete", tall, TEA)
    for s in (-1, 1):
        wall(b, (s * w, -s * d), (s * w, s * d), UP, TOP - UP, .6, out, inn, "concrete", [(8 + k * 7, 4, 7, 17, "win") for k in range(3)], TEA)
        b.box(0, 12.5 * s, UP + 14.4, L - 1, 1, .6, "paint", YEL, bev=0)
    for k in range(15):
        x = -w + 1 + k * (L - 2) / 14
        for s in (-1, 1):
            if not (s < 0 and (abs(x + 54) < 5 or abs(x - 30) < 2)):
                b.box(x, s * (d - .7), UP, .9, .9, 15, "concrete", "cfc9b9", bev=0)
    n = 8                                                  # vaulted roof
    arc = [(-(d + .8) * cos(pi * i / n), TOP - .3 + 4.5 * sin(pi * i / n)) for i in range(n + 1)]
    for (y0, z0), (y1, z1) in zip(arc, arc[1:]):
        b.prism([(y0, z0), (y1, z1), (y1, z1 + .3), (y0, z0 + .3)], -w - .6, w + .6, "paint", "5f8f94", "x")
    for s in (-1, 1):
        b.prism(arc, s * w - .2, s * w + .2, "concrete", out, "x")
    for k in range(10):
        x = -w + 6.2 + k * (L - 12.4) / 9
        for (y0, z0), (y1, z1) in zip(arc, arc[1:]):
            b.beam((x, y0 * .97, z0 - .2), (x, y1 * .97, z1 - .2), .2, .3, "paint", WHT)
        for y in (-8, 0, 8):
            b.box(x, y, TOP + 1.2, 2.2, .5, .12, "glow", "fff4dc", bev=0)
        if k % 2:
            hook(b, "light", x, 0, TOP - 5, big=1)
        for y in (-9, 9):
            b.box(x, y, UP - .62, 1.6, .25, .08, "glow", LIT, bev=0)
            hook(b, "light", x, y, UP - 1.2)
    sign(b, "TITAN DAM POWERHOUSE", 0, -d - .4, TOP - 3.6, 34, 2.4, 0, NAV)


def powerhouse(b):
    shell(b)
    put(b, 0, *[("turbine_pit", x, 0) for x in UNITS], *[("oil_unit", x + 8, 9, N) for x in UNITS[:5]], *[("cooler_unit", x + 8, -9) for x in UNITS[1:5]],
        *[("valve_butterfly_large", x + 5, 11.6) for x in (UNITS[0], UNITS[2], UNITS[4])], ("drainage_pump", -57, 9), ("drainage_pump", -57, 5), ("switchgear_7", -54, 13.6), ("battery_rack", -60.5, -4, W),
        ("pipe_manifold", 26, 13.9), ("cable_drum", -52, 0), ("water_filter", 4, 13.6))
    put(b, UP + .02, *[(f"generator_unit_{k + 1}", x, 0) for k, x in enumerate(UNITS)], *[("governor", x + 2, 12.6) for x in UNITS], *[("exciter_cabinet", x + 6.2, 13) for x in UNITS[:5]],
        ("runner_francis_on_stand", -58, 4), ("rotor", -51, 8), ("lifting_beam", -59, -5, W), ("spare_shaft", -52, 1), ("tool_trolley", -49, -6), ("console_sync_panel", 59, 13.4), ("fire_point", 61.2, -2, E),
        ("turbine_cutaway", -57, 11), ("office_shift_board", 43.5, 13.9), ("step_ladder", -47, 10))
    room(b, 0, Machine_floor=(-10, -11), Turbine_gallery=(45, 11))
    room(b, UP, Generator_hall=(8, 10), Erection_bay=(-54, -8))


asset(C, "powerhouse", powerhouse)
