"""Interior modules: inspection galleries on a 10 m cell, lift shafts, stair flights and rock tunnels: part 1 of 2."""
from math import cos, pi, sin, tau
from kit.assets import asset
from kit.house import hook
from kit.running import *  # noqa: F401,F403

C = "dam_structure"
W, H = 1.35, 3.1                                           # half width and height inside
LOOK = {"dry": ("d3cfc4", "a9a59a", TEA), "wet": ("a9b3ab", "7d8a85", BLU), "power": ("dcd2bd", "9c9488", ORG)}


def lining(b, x0, x1, style, north=(), south=(), caps=()):
    """Passage along x. north/south: openings (x, width, height) in the long walls."""
    wc, fc, stripe = LOOK[style]
    L = x1 - x0
    b.box((x0 + x1) / 2, 0, -.25, L, 2 * W + .4, .25, "concrete", fc, bev=0)
    b.box((x0 + x1) / 2, 0, H, L, 2 * W + .4, .25, "concrete", wc, bev=0)
    for s, gaps in ((1, north), (-1, south)):
        x = x0
        for gx, gw, gh in sorted(gaps) + [(x1 + 1, 2, 0)]:
            e = min(gx - gw / 2, x1)
            if e - x > .02:
                b.box((x + e) / 2, s * (W + .1), 0, e - x, .2, H, "concrete", wc, bev=0)
                b.box((x + e) / 2, s * (W - .005), .95, e - x, .02, .16, "paint", stripe, bev=0)
            if gh:
                b.box(gx, s * (W + .1), gh, gw, .2, H - gh, "concrete", wc, bev=0)
            x = gx + gw / 2
    for x in caps:
        b.box(x, 0, 0, .25, 2 * W + .4, H, "concrete", wc, bev=0)


def fit(b, style, lamps=(-2.5, 2.5)):
    """Pipes, cable tray, drain and lamps."""
    for x in lamps:
        b.box(x, 0, H - .12, 1.2, .18, .08, "glow", LIT)
        b.box(x, 0, H - .05, 1.3, .28, .05, "paint", DGR)
    hook(b, "light", 0, 0, H - .5)
    b.ghost()
    b.box(0, W - .22, 2.45, 10, .3, .05, "steel", GRY, bev=0)
    for k in range(3):
        b.cyl((-5, W - .12 - k * .1, 2.54), (5, W - .12 - k * .1, 2.54), .03, "rubber", (BLK, RED, BLU)[k], n=6)
    b.cyl((-5, -W + .16, 2.6), (5, -W + .16, 2.6), .1, "paint", LOOK[style][2], n=8)
    b.box(0, -W + .14, .004, 10, .2, .01, "steel", DGR, bev=0)
    b.ghost(False)


def gallery(b, style, form):
    if form == "straight":
        lining(b, -5.03, 5.03, style)
    elif form == "end":
        lining(b, -5.03, 2, style, caps=(1.9,))
        b.box(1.7, 0, 0, .3, 1.2, 1.9, "paint", LGR)
    elif form == "lift":
        lining(b, -5.03, 5.03, style, north=((0, 2.1, 2.5),))
        for s in (-1, 1):
            b.box(s * 1.15, W - .05, 0, .22, .3, 2.6, "paint", YEL)
        b.box(0, W - .05, 2.5, 2.5, .3, .3, "paint", YEL)
        b.box(1.5, W - .04, 1.1, .25, .08, .4, "screen", "ffffff", bev=0)
    elif form == "adit":
        lining(b, -5.03, 5.03, style, south=((0, 2 * W, H),))
    elif form == "niche":
        lining(b, -5.03, 5.03, style, south=((0, 4, 2.6),))
        b.box(0, -W - 1.3, -.25, 4, 2.2, .25, "concrete", LOOK[style][1], bev=0)
        b.box(0, -W - 1.3, 2.6, 4.4, 2.4, .2, "concrete", LOOK[style][0], bev=0)
        b.box(0, -W - 2.4, 0, 4.4, .2, 2.7, "concrete", LOOK[style][0], bev=0)
        for s in (-1, 1):
            b.box(s * 2.1, -W - 1.2, 0, .2, 2.4, 2.7, "concrete", LOOK[style][0], bev=0)
    elif form == "door":
        lining(b, -5.03, 5.03, style)
        for s in (-1, 1):
            b.box(0, s * 1.05, 0, .5, .62, H, "paint", YEL, bev=0)
        b.box(0, 0, 2.3, .5, 1.5, H - 2.3, "paint", YEL, bev=0)
    fit(b, style)
