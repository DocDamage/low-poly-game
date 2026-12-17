"""20 boats, submersibles and service vehicles. Forward is +y; a boat floats with its waterline at z = 0: part 1 of 2."""
from math import cos, pi, sin, tau
from kit.assets import asset
from kit.house import hook
from kit.running import *  # noqa: F401,F403
from quarry.haulers import axles, cab, lamps, truck

C = "dam_craft"


def hull(b, L, w, h, c, keel=.4, stern=.85, deck=None, m="paint", band=None):
    """Lofted hull: stations from transom to bow."""
    st = [(-L / 2, stern), (-L * .2, 1), (L * .12, .98), (L * .34, .66), (L * .5, .04)]
    v = []
    for i, (y, q) in enumerate(st):
        up = h * (1 + .28 * (i / 4) ** 2)
        v += [(-w / 2 * q, y, up), (-w / 2 * q * .86, y, -.05), (0, y - (.22 * L * .5 if i == 4 else 0), -keel * (1 if i < 4 else .2)), (w / 2 * q * .86, y, -.05), (w / 2 * q, y, up)]
    f = [(i * 5 + k, i * 5 + k + 1, i * 5 + k + 6, i * 5 + k + 5) for i in range(4) for k in range(4)]
    f += [(0, 1, 2, 3, 4)[::-1]] + [(i * 5, i * 5 + 5, i * 5 + 9, i * 5 + 4) for i in range(4)]
    b.add(v, f, m, c)
    if deck:
        b.add([(x * .93, y * .97, z + .03) for x, y, z in v[0::5]] + [(x * .93, y * .97, z + .03) for x, y, z in v[4::5]], [(i, 5 + i, 6 + i, i + 1) for i in range(4)], "wood", deck, .03, True)
    if band:
        for s, o in ((-1, 0), (1, 4)):
            for i in range(4):
                b.beam(Vector(v[i * 5 + o]) - Vector((0, 0, .06)), Vector(v[i * 5 + 5 + o]) - Vector((0, 0, .06)), .09, .12, "paint", band)


def motorboat(b, kind):
    L, w, h, c, k = {"patrol": (7.5, 2.6, .9, WHT, NAV), "race_red": (6, 2, .6, RED, WHT), "race_teal": (6, 2, .6, TEA, YEL), "race_gold": (6, 2, .6, YEL, BLK), "fishing": (6.4, 2.4, .9, GRN, CRM)}[kind]
    hull(b, L, w, h, c, deck=WOD, band=k)
    if kind in ("patrol", "fishing"):
        glassbox(b, 0, .3, h + .05, w * .62, 2, 1.7, WHT)
        b.box(0, -L * .3, h + .05, w * .6, .5, .4, "fabric", k)
        rail(b, [(-w * .42, -L * .42, h), (-w * .48, -L * .1, h)], .6, STL, kick=False)
        rail(b, [(w * .42, -L * .42, h), (w * .48, -L * .1, h)], .6, STL, kick=False)
        if kind == "patrol":
            b.box(0, .3, h + 1.8, 1, .2, .16, "glow", "4aa8ff")
            for s in (-1, 1):
                text(b, "RESCUE", s * (w / 2 + .02), -.8, .45, .42, s * pi / 2, NAV)
        else:
            for s in (-1, 1):
                b.cyl((s * .8, -1.6, 1), (s * 1.5, -3.4, 3), .02, "wood", WOD, .01, 6)
    else:
        b.prism([(.2, h), (1.3, h + .1), (.1, h + .6), (0, h + .6)], -w * .34, w * .34, "glass", GLS, "x")
        for y in (-.5, -1.5):
            b.box(0, y, h + .03, w * .6, .5, .34, "fabric", k)
        b.prism([(-2.9, h + .1), (-2.2, h + .1), (-2.5, h + .95), (-2.9, h + .95)], -.9, .9, "paint", k, "x")
        text(b, {"race_red": "7", "race_teal": "12", "race_gold": "1"}[kind], 0, 1.9, h + .16, .8, 0, WHT, up=False)
    hook(b, "seat", 0, -.4, h + .9)
    b.box(0, -L / 2 - .15, .1, .5, .35, .9, "paint", BLK)
    b.part("spiny_prop", (0, -L / 2 - .3, -.3))
    for j in range(3):
        b.beam((0, -L / 2 - .3, -.3), (.2 * cos(tau * j / 3), -L / 2 - .3, -.3 + .2 * sin(tau * j / 3)), .1, .04, "steel", BRS)
    b.part("base")


def jetski(b, c):
    hull(b, 3, 1.05, .35, c, .25, band=BLK)
    b.prism([(-1, .35), (.5, .35), (.9, .55), (.4, 1), (0, .8), (-1, .75)], -.26, .26, "paint", WHT, "x")
    b.box(0, -.5, .72, .4, 1.1, .12, "rubber", BLK)
    b.cyl((-.38, .45, 1.05), (.38, .45, 1.05), .025, "rubber", BLK, n=6)
    hook(b, "seat", 0, -.4, 1.2)
