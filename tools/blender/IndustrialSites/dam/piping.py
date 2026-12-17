"""50 pipe and tunnel modules. Pipes run along y at the height of their centre line."""
from math import cos, pi, sin, tau
from kit.assets import asset
from kit.house import hook
from kit.running import *  # noqa: F401,F403
from kit.stones import rock
from .piping_base import *  # noqa: F401,F403


def tunnel(b, style, form):
    """Service tunnels of the research annexe and the old diversion works; 10 m cell along y, like the mine modules."""
    from quarry.tunnels import ARMS, TURN
    wc, fc, m = {"lab": ("e6ebe8", "b5c4c4", "plaster"), "brick": ("a86a52", "7c7066", "brick")}[style]
    w, h = 1.8, 3.2
    arms = ARMS[form]
    b.box(0, 0, -.25, 2 * w, 2 * w, .25, "tile" if style == "lab" else "concrete", fc, bev=0)
    b.box(0, 0, h, 2 * w + .4, 2 * w + .4, .25, m, wc, bev=0)
    for d, a in TURN.items():
        with b.at(0, 0, 0, a):
            if d in arms:
                b.box(0, -(5 + w) / 2, -.25, 2 * w, 5 - w, .25, "tile" if style == "lab" else "concrete", fc, bev=0)
                b.box(0, -(5 + w) / 2, h, 2 * w + .4, 5 - w, .25, m, wc, bev=0)
                for s in (-1, 1):
                    b.box(s * (w + .1), -(5 + w) / 2, 0, .2, 5 - w, h, m, wc, bev=0)
                    b.box(s * (w - .01), -(5 + w) / 2, 1, .03, 5 - w, .2, "paint", CYA if style == "lab" else YEL, bev=0)
                b.box(0, -3.6, h - .08, .25, 1.4, .07, "glow", "d8f6ff" if style == "lab" else LIT, bev=0)
            else:
                b.box(0, -w - .1, 0, 2 * w, .2, h, m, wc, bev=0)
    for i in (-1, 1):
        for j in (-1, 1):
            b.box(i * (w + .1), j * (w + .1), 0, .2, .2, h, m, wc, bev=0)
    hook(b, "light", 0, 0, h - .6)


for s in SIZE:
    for f in ("straight", "elbow", "tee", "riser", "valve", "reducer", "cap"):
        asset(C, f"pipe_{s}_{f}", pipe_kit, s, f)
for k in ("saddle", "hanger", "wall_bracket", "manifold", "gauge_cluster", "leak_clamp", "strainer"):
    asset(C, f"pipe_{k}", support, k)
for k in ("straight", "bend", "anchor"):
    asset(C, f"penstock_{k}", penstock, k)
for s in ("lab", "brick"):
    for f in ("straight", "corner", "tee", "cross", "end"):
        asset(C, f"service_{s}_{f}", tunnel, s, f)


def special(b, k):
    if k == "bulkhead_door":
        for s in (-1, 1):
            b.box(s * 1.3, 0, 0, 1, .4, 3.2, "concrete", CON, bev=0)
        b.box(0, 0, 2.3, 1.6, .4, .9, "concrete", CON, bev=0)
        b.part("hinge_door", (-.8, -.25, 0)).box(0, -.25, .05, 1.7, .16, 2.25, "paint", YEL)
        handwheel(b, 0, -.4, 1.2, .32, RED, "y")
        b.part("base")
        hook(b, "use", 0, -1.3, 0, use="hatch")
    elif k == "access_hatch":
        b.ring(0, 0, .08, .65, .08, "steel", YEL, n=20)
        b.part("hinge_lid", (-.6, 0, .12)).cyl((0, 0, .1), (0, 0, .18), .6, "steel", DGR, n=20)
        handwheel(b, 0, 0, .28, .25)
        b.part("base")
        hook(b, "use", 0, -1.2, 0, use="hatch")
    elif k == "hydraulic_door":
        for s in (-1, 1):
            b.box(s * 2.6, 0, 0, .8, .8, 4.2, "paint", YEL)
            b.cyl((s * 2.6, -.5, .4), (s * 2.6, -.5, 2.6), .14, "steel", STL)
        b.box(0, 0, 4, 6, .8, .6, "paint", YEL)
        b.part("lift_door", (0, 0, 0)).box(0, 0, 0, 4.4, .3, 4, "steel", GRY)
        for j in range(4):
            b.box(-1.6 + j * 1.07, -.17, .2, .35, .05, 3.6, "paint", ORG, .35 * 0, 0)
        b.part("base")
        hook(b, "use", 3.6, -1, 0, use="hatch")
    elif k == "vent_fan":
        b.box(0, 0, 0, 1.6, .5, 1.6, "paint", GRY)
        b.part("spiny_fan", (0, -.2, .8))
        for j in range(6):
            with b.at(0, -.2, .8, 0, 0, tau * j / 6):
                b.prism([(.08, -.1), (.66, -.16), (.66, .06), (.08, .05)], -.02, .03, "steel", STL)
        b.part("base").ring(0, -.26, .8, .7, .06, "paint", YEL, "y", 20, 4)
    elif k == "silencer":
        b.cyl((0, -1.5, 0), (0, 1.5, 0), .55, "steel", LGR, n=16)
    elif k == "duct_5":
        b.box(0, 0, 0, .8, 5, .55, "steel", LGR, bev=0)
        for j in range(5):
            b.box(0, -2 + j, -.02, .86, .08, .6, "steel", GRY, bev=0)
    elif k == "sump_pit":
        for x, y, w, d in ((0, -1.1, 2.6, .3), (0, 1.1, 2.6, .3), (-1.15, 0, .3, 2), (1.15, 0, .3, 2)):
            b.box(x, y, -.6, w, d, .75, "concrete", CON, bev=0)
        b.box(0, 0, -.2, 2, 1.9, .04, "glass", "5ba3ad", bev=0)
        rail(b, [(-1.3, -1.25, .15), (1.3, -1.25, .15), (1.3, 1.25, .15), (-1.3, 1.25, .15)], closed=True)
    elif k == "burst_pipe":
        b.cyl((0, -2, 0), (0, -.3, 0), .4, "paint", TEA, n=14)
        b.cyl((0, .3, -.1), (0, 2, 0), .4, "paint", TEA, n=14)
        for j in range(7):
            b.beam((.4 * cos(tau * j / 7), -.3, .4 * sin(tau * j / 7)), (.62 * cos(tau * j / 7), .05, .62 * sin(tau * j / 7)), .14, .05, "rust", RST)
        hook(b, "use", -1.5, 0, -.8, pi / 2, use="repair")


for k in ("bulkhead_door", "access_hatch", "hydraulic_door", "vent_fan", "silencer", "duct_5", "sump_pit", "burst_pipe"):
    asset(C, k, special, k)
asset(C, "pipe_bundle", lambda b: [b.cyl((-.4 + j * .27, -2.5, 0), (-.4 + j * .27, 2.5, 0), .1, "paint", (RED, BLU, GRN, YEL)[j], n=10) for j in range(4)])
