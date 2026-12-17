"""35 plants, ground dressings and weather set pieces."""
import random
from math import cos, pi, sin, tau
from kit.assets import asset
from kit.shapes import *  # noqa: F401,F403
from kit.stones import rock

C = "quarry_nature"
G = ["4f8a45", "3f7440", "6a9c4a", "86a94e", "2f6147"]


def pine(b, h, tiers, c, lean=0.0):
    b.cyl((0, 0, -.3), (lean, 0, h * .9), h * .028, "bark", TIM, h * .01, 8)
    for k in range(tiers):
        t = k / tiers
        z, r = h * (.18 + .7 * t), h * .2 * (1 - t * .82)
        n = b.sides(9)
        v = [(lean * t + r * (1 if i % 2 else .72) * cos(tau * i / (2 * n) + k), r * (1 if i % 2 else .72) * sin(tau * i / (2 * n) + k), z - r * .25) for i in range(2 * n)] + [(lean * t, 0, z + h * .25 * (1.15 - t * .5)), (lean * t, 0, z)]
        b.ghost()
        b.add(v, [(i, (i + 1) % (2 * n), 2 * n) for i in range(2 * n)] + [((i + 1) % (2 * n), i, 2 * n + 1) for i in range(2 * n)], "leaf", c, .08)
        b.ghost(False)


def broad(b, h, s, c, blobs=6):
    r = random.Random(s)
    b.cyl((0, 0, -.3), (0, 0, h * .55), h * .04, "bark", TIM, h * .025, 8)
    b.ghost()
    for k in range(blobs):
        a, q = tau * k / blobs + r.random(), h * .17 * (k > 0)
        z = r.uniform(.5, .68) if k else .75
        b.beam((0, 0, h * .45), (q * cos(a), q * sin(a), h * z), h * .025, h * .025, "bark", TIM)
        e = h * r.uniform(.17, .24)
        rock(b, q * cos(a), q * sin(a), h * z - e * .5, e, e, e * .85, s * 13 + k, c, .3, 2, "leaf", .1)
    b.ghost(False)


def bush(b, s, c, flower=None):
    r = random.Random(s)
    for k in range(4):
        e = r.uniform(.35, .7)
        rock(b, r.uniform(-.6, .6), r.uniform(-.5, .5), 0, e, e, e * .8, s + k, c, .3, 2, "leaf", .2)
    if flower:
        for k in range(14):
            a = r.uniform(0, tau)
            b.ball(.75 * cos(a) * r.random(), .7 * sin(a) * r.random(), r.uniform(.45, .85), .06, "leaf", flower, 5)


def tuft(b, s, c, h=.5, n=14, head=None):
    r = random.Random(s)
    for k in range(n):
        a, q, t = r.uniform(0, tau), r.random() * .35, r.uniform(.5, 1) * h
        x, y = q * cos(a), q * sin(a)
        p, w = (x + .25 * t * cos(a), y + .25 * t * sin(a), t), .03
        b.add([(x - w * sin(a), y + w * cos(a), 0), (x + w * sin(a), y - w * cos(a), 0), p, (x + w * .5, y + w * .5, 0)], [(0, 1, 2), (1, 3, 2), (3, 0, 2), (0, 3, 1)], "leaf", c, .1)
        if head and k % 3 == 0:
            b.ball(*p, .05, "leaf", head, 5)


def stump(b, log):
    if log:
        b.cyl((-1.6, 0, .25), (1.6, .2, .3), .28, "bark", TIM, .22, 9)
        b.cyl((-1.64, 0, .25), (-1.6, 0, .25), .24, "wood", WOD, n=9)
        for e in (-.6, .7):
            b.cyl((e, 0, .3), (e + .3, .5, .8), .06, "bark", TIM, .03, 6)
    else:
        b.cyl((0, 0, -.1), (0, 0, .5), .42, "bark", TIM, .34, 10)
        b.cyl((0, 0, .5), (0, 0, .52), .3, "wood", WOD, n=10)


def puddle(b, s, c, m="glass"):
    r = random.Random(s)
    b.prism([((1.6 + r.random()) * cos(tau * i / 11), (1.1 + r.random() * .6) * sin(tau * i / 11)) for i in range(11)], -.05, .03, m, c)


def tracks(b, w, gap):
    for e in (-1, 1):
        for k in range(16):
            b.box(e * gap / 2, -4 + k * .52, -.03, w, .3, .05, "dirt", "8a7457", .2 * e, 0)


def dead(b, s):
    r = random.Random(s)
    b.cyl((0, 0, -.2), (.2, 0, 3.4), .16, "bark", "8d8172", .07, 7)
    for k in range(6):
        a, z = r.uniform(0, tau), r.uniform(1.2, 3)
        b.cyl((.1, 0, z), (1.1 * cos(a), 1.1 * sin(a), z + .9), .06, "bark", "8d8172", .015, 5)


for i, (h, t) in enumerate(((5, 4), (8, 5), (12, 6), (16, 8), (10, 7), (7, 6))):
    asset(C, f"pine_{i + 1}", pine, h, t, G[i % 2 + 3 * (i == 4)], .4 * (i == 5))
for i, h in enumerate((5, 7, 9, 11, 6)):
    asset(C, f"tree_{i + 1}", broad, h, i + 3, G[i], 5 + i % 3)
for i in range(4):
    asset(C, f"bush_{i + 1}", bush, i + 70, G[i], col=False)
for n, c in (("gorse", "ffd23e"), ("heather", "b671c9"), ("broom", "ff9d3c")):
    asset(C, f"bush_{n}", bush, len(n), G[1], c, col=False)
for i in range(4):
    asset(C, f"grass_tuft_{i + 1}", tuft, i, (G[2], G[3], "c9b25e", "a5a04d")[i], .35 + .15 * i, col=False)
for n, c in (("poppies", "e5432f"), ("daisies", "fff6d8"), ("thistles", "a45ad0")):
    asset(C, f"wild_{n}", tuft, len(n) + 20, G[0], .55, 16, c, col=False)
asset(C, "reeds", tuft, 40, G[3], 1.7, 24, "7d5634", col=False)
asset(C, "stump", stump, False)
asset(C, "fallen_log", stump, True)
for i in range(2):
    asset(C, f"dead_tree_{i + 1}", dead, i + 4)
asset(C, "puddle_rain", puddle, 4, "6d93a3", col=False)
asset(C, "puddle_oil", puddle, 8, "2f2a3d", col=False)
asset(C, "mud_patch", puddle, 9, "7c6345", "dirt", col=False)
asset(C, "track_marks_truck", tracks, 1.3, 5.2, col=False)
asset(C, "track_marks_crawler", tracks, .8, 3.4, col=False)
