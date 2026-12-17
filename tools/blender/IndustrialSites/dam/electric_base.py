"""45 electrical and control assets: part 1 of 2."""
from math import cos, pi, sin, tau
from kit.assets import asset
from kit.house import hook
from kit.running import *  # noqa: F401,F403
from quarry.interiors import chair, monitor

C = "dam_electrical"


def leds(b, x, y, z, nx, nz, dx=.1, dz=.1, cs=("5aff8a", YEL, RED, CYA)):
    for i in range(nx):
        for j in range(nz):
            b.box(x + i * dx, y, z + j * dz, .05, .02, .05, "glow", cs[(i * 3 + j) % len(cs)], bev=0)


def insul(b, x, y, z, h, r=.14, c="8a4a34"):
    n = max(3, int(h / .22))
    b.lathe([(i * h / n + o, r * q) for i in range(n) for o, q in ((0, 1), (h / n * .6, .6))] + [(h, r * .4)], (x, y, z), (x, y, z + 1), "tile", c, 12)


def console(b, k):
    if k in ("curved", "straight", "double"):
        for j in range(5 if k == "curved" else 3):
            a = (j - 2) * .34 if k == "curved" else 0
            with b.at(4 * sin(a), 4 - 4 * cos(a), 0, a) if k == "curved" else b.at((j - 1) * 1.45, 0):
                b.prism([(-.45, 0), (.45, 0), (.45, 1.05), (.15, 1.08), (-.45, .75)], -.72, .72, "paint", WHT, "x")
                b.box(0, -.47, .1, 1.3, .03, .5, "paint", TEA, bev=0)
                monitor(b, 0, .28, 1.05, 1)
                leds(b, -.5, -.2, .9, 6, 1, .18)
                if k == "double":
                    b.box(0, .4, 1.8, 1.2, .06, .7, "paint", BLK)
                    b.box(0, .365, 1.84, 1.12, .01, .62, "screen", "ffffff", bev=0)
        chair(b, 0, -1, pi, BLK, True)
        hook(b, "use", 0, -1.4, 0, use="control")
    elif k == "mimic_wall":
        b.box(0, 0, .6, 9, .2, 3, "paint", NAV)
        b.box(0, -.11, .8, 8.6, .01, 2.6, "paint", "1b2f45", bev=0)
        for j in range(6):
            x = -3.5 + j * 1.4
            b.ring(x, -.13, 1.6, .32, .05, "glow", CYA, "y", 18, 4)
            b.box(x, -.13, 1.95, .05, .02, 1, "glow", "5aff8a", bev=0)
            text(b, str(j + 1), x, -.13, 1.6, .34, 0, WHT)
        b.box(0, -.13, 2.95, 8, .02, .06, "glow", YEL, bev=0)
        text(b, "TITAN DAM  GENERATION", 0, -.13, 3.3, .24, 0, WHT)
    elif k == "lever_desk":
        b.prism([(-.4, 0), (.4, 0), (.4, 1), (-.4, .8)], -1.2, 1.2, "paint", ORG, "x")
        for j in range(8):
            b.part(f"rock_lever{j}", (-1 + j * .28, 0, .9)).beam((-1 + j * .28, 0, .88), (-1 + j * .28, -.08, 1.3), .04, .04, "steel", STL)
            b.ball(-1 + j * .28, -.09, 1.33, .05, "paint", (RED, BLK)[j % 2], 8)
        b.part("base")
        hook(b, "use", 0, -1.1, 0, use="gates")
    elif k == "sync_panel":
        b.box(0, 0, 0, 1.6, .7, 2.1, "paint", LGR)
        for j in range(3):
            b.cyl((-.5 + j * .5, -.35, 1.5), (-.5 + j * .5, -.4, 1.5), .2, "paint", WHT, n=18)
            b.part(f"spiny_needle{j}", (-.5 + j * .5, -.42, 1.5)).beam((-.5 + j * .5, -.42, 1.5), (-.5 + j * .5, -.42, 1.67), .02, .02, "paint", RED)
            b.part("base")
        leds(b, -.6, -.36, .9, 12, 3)
        hook(b, "use", 0, -1.1, 0, use="sync")


def cabinet(b, n, c, k):
    for j in range(n):
        x = (j - (n - 1) / 2) * .82
        b.box(x, 0, 0, .8, .8, 2.1, "paint", c)
        b.box(x, -.41, .12, .7, .02, 1.85, "paint", c, bev=0)
        b.box(x + .28, -.43, .95, .04, .04, .2, "steel", BLK)
        if k == "breaker":
            b.box(x, -.43, .4, .5, .03, .5, "paint", DGR)
            b.box(x - .05, -.46, .55, .08, .05, .2, "paint", RED)
        elif k == "meter":
            for i in range(2):
                b.cyl((x - .16 + i * .32, -.42, 1.6), (x - .16 + i * .32, -.45, 1.6), .12, "paint", WHT, n=14)
        else:
            for i in range(6):
                b.box(x, -.425, .25 + i * .07, .5, .01, .03, "steel", BLK, bev=0)
        leds(b, x - .25, -.42, 1.3, 5, 1)


def trafo(b, k):
    w, d, h = {"main": (5, 3, 3.6), "aux": (2.6, 1.8, 2.2), "spare": (4, 2.6, 3)}[k]
    b.box(0, 0, -.1, w + 1.6, d + 1.6, .4, "concrete", CON)
    b.box(0, 0, .3, w, d, h, "paint", LGR if k != "spare" else GRN)
    for s in (-1, 1):
        for j in range(int(w / .32)):
            b.box(-w / 2 + .25 + j * .32, s * (d / 2 + .4), .6, .08, .75, h * .8, "paint", GRY, bev=0)
    for j in range(3):
        insul(b, (j - 1) * w * .28, 0, h + .3, 1.6 if k == "main" else .9, .2)
    b.cyl((-w * .4, d * .3, h + .9), (w * .4, d * .3, h + .9), .38, "paint", LGR)
    if k == "main":
        for s in (-1, 1):
            b.part(f"spiny_fan{s}", (s * 1.4, -d / 2 - .85, 1.6))
            for j in range(5):
                b.beam((s * 1.4, -d / 2 - .85, 1.6), (s * 1.4 + .5 * cos(tau * j / 5), -d / 2 - .85, 1.6 + .5 * sin(tau * j / 5)), .16, .04, "steel", STL)
            b.part("base")
