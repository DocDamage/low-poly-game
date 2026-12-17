"""Mega Waterpark: a slide tower, a wave pool, two surf simulators and a jet-boat race lagoon, all walkable.

1 unit = 1 m, +Y is north, Z = 0 is the pool deck. Park is 168 x 138 m, the gate is at the south end.
Nodes the game moves: Lift, Bucket, WaveGate_*, Boat_*, Mat_*, Surfer_*, Float_*, You_*, Raft, Flag.
Nodes it reads: COL_Park (walkable surfaces), Water_* (shaded in game) and MegaWaterpark.layout.json.
Run: blender --background --factory-startup --python-exit-code 1 --python build_waterpark.py
"""
import sys
from math import atan2
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from park_kit import *
import random

HERE = Path(__file__).resolve().parent
random.seed(7)
DECK, DECK2, GRASS, BEACH, PATH = "e6dcc3", "d6c7a6", "8aa564", "ecd39a", "cdb994"
TILE, TILE2, COPE = "8fcfd6", "6fb7c4", "f7f1dc"
TEALS, CORAL, SUN, AQUA, PLUM, LIME = "2f8f8a", "e8674a", "f2b93b", "4fb3cf", "7a5fa8", "8fbf4f"
FRAME, WHITE, DARK, PLANK = "576875", "f7f4ea", "39404c", "c9b48d"
BULB, NEON = "fff0c8", "7ff0ff"
kit.EMISSIVE = (BULB, NEON)
WL = -.32                                                    # still water level
LV = (12, 20, 28)                                            # tower platforms
LAY = dict(water=WL, pools=[], slides=[], surf=[], lift={}, race={}, places=[])

S = Scene("MegaWaterpark", HERE)
deck, tower, slides, shops, green, signs, col, race, surf, guests = (Builder() for _ in range(10))


def heading(d):
    return atan2(d.y, d.x)


def hard(x, y, z, w, d, h, turn=0.0):
    """Invisible collision box centred on x, y, z. turn in radians."""
    col.box(x, y, z, w, d, h, INK, tilt_z=turn)


def block(m, x, y, z, w, d, h, c, b=.04, solid=True):
    """Box standing on z."""
    m.cbox(x, y, z + h / 2, w, d, h, c, b)
    if solid:
        hard(x, y, z + h / 2, w, d, h)


def post(m, x, y, z0, z1, r, c, n=8):
    m.rod((x, y, z0), (x, y, z1), r, c, n)
    if z0 < 2.5:
        hard(x, y, (z0 + min(z1, 3)) / 2, r * 1.8, r * 1.8, min(z1, 3) - z0)


def rail(m, a, b, z, c=CORAL, h=1.05):
    """Guard rail between two plan points."""
    a, b = Vector((*a, z)), Vector((*b, z))
    n = max(1, round((b - a).length / 1.6))
    for q in (h, h * .55):
        m.rod(tuple(a + UP * q), tuple(b + UP * q), .04, c if q == h else WHITE, 6)
    for i in range(n + 1):
        p = a.lerp(b, i / n)
        m.rod(tuple(p), tuple(p + UP * h), .035, WHITE, 5)
    hard(*((a + b) / 2 + UP * .7), (b - a).length, .08, 1.4, heading(b - a))


def both(pts, c, m=None):
    tri(m or deck, pts, c)
    tri(col, pts, INK)


# ---------------------------------------------------------------- ground and pools
SWELL = [(-76, -18), (-30, -27), (-30, 27), (-76, 18)]
CYC = ngon(-27, 35.2, 4.6, 5.2, 14)
LAND = [(-8.2, -7.5), (7.2, -7.5), (7.2, 5.2), (-8.2, 5.2)]
PLUG = ngon(22, 58, 5.4, n=18)
RACE_MID = [(51, -38), (66, -33), (71, -18), (65, -4), (70, 12), (70, 30), (60, 43), (45, 44), (33, 36), (31, 22), (38, 10), (39, -3), (31, -15), (33, -31)]
HALF = 5.0


def basin(poly, depth, floor=None, gap=()):
    """Walls, floor and coping for a pool. depth is a function of x, y."""
    n = len(poly)
    for k in range(n):
        a, b = poly[k], poly[(k + 1) % n]
        if max(depth(*a), depth(*b)) > .05:
            both([(*a, 0), (*b, 0), (*b, -depth(*b)), (*a, -depth(*a))], TILE2 if k % 2 else TILE)
        if k not in gap:
            e = Vector((b[0] - a[0], b[1] - a[1], 0))
            deck.box((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, .02, e.length + .3, .55, .09, COPE, tilt_z=heading(e))
    if floor:
        floor()
    else:
        both([(x, y, -depth(x, y)) for x, y in poly], TILE)


def water(name, tris, kind, code="4fb9d6", alpha=.62, poly=()):
    m = Builder()
    for t in tris:
        tri(m, t, code)
    S.add(m, f"Water_{name}", see_through=(code, alpha))
    LAY["pools"].append(dict(name=f"Water_{name}", kind=kind, poly=poly))


def pools():
    mid = spline([(x, y, WL) for x, y in RACE_MID], 1.6, True)
    fr = frames(mid, closed=True)
    out = [tuple((p + s * HALF)[:2]) for p, s, u in fr]
    inn = [tuple((p - s * HALF)[:2]) for p, s, u in fr]
    lawns = [[(-84, -62), (-8, -62), (-8, -54), (-26, -46), (-60, -44), (-72, -34), (-84, -30)],
             [(84, -62), (8, -62), (8, -54), (22, -46), (30, -47), (60, -50), (78, -40), (84, -20)],
             [(-84, 76), (-84, 36), (-60, 33), (-44, 40), (-34, 52), (-30, 76)],
             [(84, 76), (84, 40), (76, 44), (62, 54), (42, 54), (33, 62), (33, 76)],
             ngon(52, 25, 11, 10, 14), ngon(54, -18, 8, 9, 12), [(78.5, -18), (84, -18), (84, 38), (78.5, 38)]]
    sand = [(-30, -27), (-22.5, -25), (-21, -8), (-22.5, 0), (-28, 2), (-28, 27), (-30, 27)]
    path = [(-5, -62), (5, -62), (5, -34), (9, -26), (9, -9), (-9, -9), (-9, -26), (-5, -34)]
    regions = [(SWELL, None), (CYC, None), (LAND, None), (PLUG, None), (inn, "ISLE"), (out, None)]
    regions += [(p, GRASS) for p in lawns] + [(sand, BEACH), (path, PATH)]
    for t, c in ground([(-84, -62), (84, -62), (84, 76), (-84, 76)], regions, DECK):
        if c == "ISLE":
            x, y = sum(p[0] for p in t) / 3, sum(p[1] for p in t) / 3
            c = GRASS if inside((x, y), lawns[4]) or inside((x, y), lawns[5]) else DECK2
        both([(x, y, 0) for x, y in t], c)
    # wave pool: the floor climbs to a beach along the east side
    dep = lambda x, y=0: max(0.0, min(2.6, (-30 - x) / 46 * 3.1))
    wide = lambda x: 18 + 9 * (x + 76) / 46

    def slope():
        xs = [-76, -68.6, -55, -42, -30]
        for i, (a, b) in enumerate(zip(xs, xs[1:])):
            both([(a, -wide(a), -dep(a)), (b, -wide(b), -dep(b)), (b, wide(b), -dep(b)), (a, wide(a), -dep(a))], (TILE2, TILE, "a9dcdc", BEACH)[i])
    basin(SWELL, dep, floor=slope, gap=(1,))
    for k in range(1, 5):                                    # depth lines on the pool floor
        x = -42 - k * 7
        deck.box(x, 0, -dep(x) + .02, .35, 2 * wide(x) - 1, .03, WHITE)
    grid, nx, ny = [], 34, 34
    P = lambda i, j: (-76 + 46 * i / nx, (18 + 9 * i / nx) * (2 * j / ny - 1), WL)
    for i in range(nx):
        for j in range(ny):
            a, b, c, d = P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1)
            grid += [[a, b, c], [a, c, d]] if (i + j) % 2 else [[a, b, d], [b, c, d]]
    water("Wave", grid, "wave", poly=SWELL)
    for name, poly, dd in (("Cyclone", CYC, 1.7), ("Landing", LAND, 1.7), ("Plughole", PLUG, 2.2)):
        basin(poly, lambda x, y: dd)
        mid_ = Vector((sum(p[0] for p in poly) / len(poly), sum(p[1] for p in poly) / len(poly), WL))
        fan = []
        for k in range(len(poly)):
            a, b = Vector((*poly[k], WL)), Vector((*poly[(k + 1) % len(poly)], WL))
            c, d = mid_.lerp(a, .5), mid_.lerp(b, .5)
            fan += [[tuple(v) for v in q] for q in ((mid_, c, d), (c, a, b), (c, b, d))]
        water(name, fan, "still", poly=rounded(poly))
    n, lanes, tris = len(mid), 4, []                         # race channel
    for k in range(n):
        (p, s, u), (q, r, w) = fr[k], fr[(k + 1) % n]
        for j in range(lanes):
            f, g = -HALF + 2 * HALF * j / lanes, -HALF + 2 * HALF * (j + 1) / lanes
            a, b, c, d = p + s * f, p + s * g, q + r * g, q + r * f
            tris += [[tuple(a), tuple(b), tuple(c)], [tuple(a), tuple(c), tuple(d)]]
        a, b, c, d = (p - s * HALF), (p + s * HALF), (q + r * HALF), (q - r * HALF)
        both([(v.x, v.y, -1.6) for v in (a, b, c, d)], TILE2)
        for e, f in ((a, d), (b, c)):
            both([(e.x, e.y, 0), (f.x, f.y, 0), (f.x, f.y, -1.6), (e.x, e.y, -1.6)], TILE if k % 2 else TILE2)
        for e, f, o, cc in ((a, d, s * -.3, CORAL), (b, c, s * .3, TEALS)):
            v, h = f - e, (e + f) / 2 + o
            race.box(h.x, h.y, .16, v.length + .1, .5, .34, (cc, WHITE)[(k // 2) % 2], tilt_z=heading(v))
            hard(h.x, h.y, .16, v.length + .1, .5, .34, heading(v))
    water("Race", tris, "race")
    return mid, fr


# ---------------------------------------------------------------- slide tower
def slab(m, poly, z, t, c):
    """Walkable platform from a convex plan polygon."""
    for b, cc in ((m, c), (col, INK)):
        b.surface([[(x, y, q) for x, y in poly] for q in (z - t, z)], cc)


TX, TY0, TY1 = 6.2, 50.0, 62.5
SH = (3.6, 6.2, 58.0, 60.6)                                  # lift shaft x0 x1 y0 y1, open to the west


def build_tower():
    for x in (-TX + .3, 0, TX - .3):
        for y in (TY0 + .35, TY1 - .3):
            if x or y > 55:
                post(tower, x, y, 0, 32.2, .34, FRAME, 8)
    for x in (-TX + .3, TX - .3):                            # cross bracing on the two sides
        for z0, z1 in ((4, 12), (12, 20), (20, 28)):
            tower.rod((x, TY0 + .35, z0), (x, TY1 - .3, z1 - .4), .09, AQUA, 6)
            tower.rod((x, TY1 - .3, z0), (x, TY0 + .35, z1 - .4), .09, AQUA, 6)
    x0, x1, y0, y1 = SH
    for i, z in enumerate(LV):
        c = (SUN, CORAL, TEALS)[i]
        for poly in ([(-TX, TY0), (x0, TY0), (x0, TY1), (-TX, TY1)], [(x0, TY0), (TX, TY0), (TX, y0), (x0, y0)], [(x0, y1), (TX, y1), (TX, TY1), (x0, TY1)]):
            slab(tower, poly, z, .34, PLANK)
        for a, b in (((-TX, TY0), (TX, TY0)), ((-TX, TY0), (-TX, TY1)), ((TX, TY0), (TX, TY1))):
            e = Vector((b[0] - a[0], b[1] - a[1], 0))
            tower.box((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, z - .2, e.length + .2, .16, .38, c, tilt_z=heading(e))
        west, east, south = {12: (None, None, [(-5.65, .05)]), 20: ((51.8, 54.2), (51.4, 53.6), []), 28: (None, None, [(2.5, 4.5)])}[z]
        for x, g in ((-TX + .12, west), (TX - .12, east)):
            for a, b in ([(TY0, TY1)] if not g else [(TY0, g[0]), (g[1], TY1)]):
                rail(tower, (x, a), (x, b), z, c)
        q = -TX
        for a, b in south + [(TX, TX)]:
            if a - q > .1:
                rail(tower, (q, TY0 + .12), (a, TY0 + .12), z, c)
            q = b
        rail(tower, (-3.9, TY1 - .1), (TX, TY1 - .1), z, c)   # the stairs arrive at the west end
        for y in (y0, y1):
            rail(tower, (x0, y), (x1, y), z, WHITE)
        tower.box(x0 - .02, (y0 + y1) / 2, z + 2.6, .12, 2.6, .36, SUN)
        signs.text(f"LEVEL {i + 1}", x0 - .1, (y0 + y1) / 2, z + 2.6, .28, INK, "-x")
    for x in (x0, x1):                                       # lift guides
        for y in (y0, y1):
            tower.rod((x, y, 0), (x, y, 31.6), .08, SUN, 6)
    for y in (y0 - .05, y1 + .05):                           # keep people out from under the lift
        hard((x0 + x1) / 2, y, 1.4, x1 - x0, .08, 2.8)
        tower.box((x0 + x1) / 2, y, .6, x1 - x0, .05, 1.2, SUN)
    hard(x1 + .05, (y0 + y1) / 2, 1.4, .08, y1 - y0, 2.8)
    tower.box((x0 + x1) / 2, (y0 + y1) / 2, 31.4, 2.9, 2.9, .5, DARK)
    z = 32.2                                                 # roof
    tower.surface([[(-a, 56.2 - b, q), (a, 56.2 - b, q), (a, 56.2 + b, q), (-a, 56.2 + b, q)] for q, a, b in ((z, 7.6, 7.8), (z + .35, 7.6, 7.8), (z + 1.6, 4.2, 4.3), (z + 5.4, .25, .25))], CORAL)
    for a, b, q in ((7.3, 7.5, z + .46), (5.9, 6.05, z + .98), (3.6, 3.7, z + 2.2), (2.2, 2.25, z + 3.5)):
        for s in (-1, 1):
            tower.box(0, 56.2 + s * b, q, 2 * a, .14, .12, WHITE)
            tower.box(s * a, 56.2, q, .14, 2 * b, .12, WHITE)
    tower.rod((0, 56.2, z + 5), (0, 56.2, z + 9), .09, WHITE, 6)
    for s, f in ((-1, "-y"), (1, "+y")):
        tower.cbox(0, 56.2 + s * 7.75, 31.2, 12.5, .3, 1.9, TEALS, .08)
        signs.text("MEGA WATERPARK", 0, 56.2 + s * 7.95, 31.2, 1.5, WHITE, f, fit=11.6, depth=.1)
    # stairs: fourteen flights of 2 m behind the tower
    A, B, run = (TY1 + .12, TY1 + 1.62), (TY1 + 1.78, TY1 + 3.28), 3.9
    for k in range(14):
        lo, hi = k * 2.0, k * 2.0 + 2
        ya, yb = A if k % 2 == 0 else B
        xa, xb = (-run, run) if k % 2 == 0 else (run, -run)
        s = 1 if xb > 0 else -1
        for i in range(10):
            tower.box(xa + (xb - xa) * (i + .5) / 10, (ya + yb) / 2, lo + (i + 1) * .2 - .05, 2 * run / 10 + .04, yb - ya, .1, PLANK if i % 2 else DECK2)
        for y in (ya, yb):
            tower.surface([[(x, y + d, q) for x, q in ((xa, lo - .18), (xb, hi - .18), (xb, hi + .08), (xa, lo + .08))] for d in (-.05, .05)], FRAME)
            tower.rod((xa, y, lo + 1.0), (xb, y, hi + 1.0), .04, (SUN, CORAL, TEALS)[k % 3], 6)
            tower.rod((xb, y, hi), (xb, y, hi + 1.0), .035, WHITE, 5)
            tri(col, [(xa, y, lo), (xb, y, hi), (xb, y, hi + 1.3), (xa, y, lo + 1.3)], INK)
        col.surface([[(xa - s * .4, y, lo - .1), (xb, y, hi), (xb, y, hi - .2), (xa, y, lo - .25)] for y in (ya, yb)], INK)
        slab(tower, [(s * run, A[0] - .12), (s * (run + 2), A[0] - .12), (s * (run + 2), B[1] + .05), (s * run, B[1] + .05)], hi, .2, PLANK)
        rail(tower, (s * (run + 1.95), A[0]), (s * (run + 1.95), B[1]), hi, WHITE)
        rail(tower, (s * run, B[1]), (s * (run + 1.95), B[1]), hi, WHITE)
        if not (s < 0 and hi in LV):
            rail(tower, (s * run, A[0] - .08), (s * (run + 1.95), A[0] - .08), hi, WHITE)
        if hi == 28:
            rail(tower, (-run, A[0]), (-run, A[1]), hi, WHITE)
    for x in (-run - 1.9, run + 1.9):
        post(tower, x, B[1], 0, 29.2, .16, FRAME, 7)
    tower.cbox(-5.2, 67.4, 2.9, 2.6, .16, .7, CORAL, .04)
    for x in (-6.4, -4.0):
        tower.rod((x, 67.4, 0), (x, 67.4, 2.8), .05, WHITE, 6)
    signs.text("STAIRS", -5.2, 67.5, 2.9, .5, WHITE, "+y")
    LAY["lift"] = dict(node="Lift", at=[(x0 + x1) / 2, (y0 + y1) / 2], size=[2.4, 2.4], stops=[0, *LV], gate=[x0, (y0 + y1) / 2])
    m = Builder()                                            # lift cab, origin on its floor
    m.box(0, 0, -.08, 2.36, 2.36, .16, DARK)
    for x in (-1.1, 1.1):
        for y in (-1.1, 1.1):
            m.rod((x, y, 0), (x, y, 2.5), .05, SUN, 6)
    m.box(0, 0, 2.55, 2.36, 2.36, .12, SUN)
    m.box(0, 0, 2.47, 1.2, 1.2, .05, BULB)
    for q in (.5, 1.0):
        for s in (-1, 1):
            m.box(0, s * 1.1, q, 2.2, .06, .08, WHITE)
        m.box(1.1, 0, q, .06, 2.2, .08, WHITE)
    S.add(m, "Lift", (*LAY["lift"]["at"], .02))


# ---------------------------------------------------------------- slides
def track(name, title, pts, section, colors, kind, level, ups=None, closed=False, every=4, **more):
    fr = frames(pts, ups)
    sweep(slides, fr, section, colors, closed=closed, every=every)
    sweep(col, fr, section, INK, closed=closed, every=len(pts))
    if not closed:
        rim(slides, fr, section, .07, WHITE)
    LAY["slides"].append(dict(name=name, title=title, kind=kind, level=level, pts=rounded([p for p, s, u in fr]), ups=rounded([u for p, s, u in fr]), **more))
    return fr


def gate_of(x, y, z, words, c, axis, width=2.9):
    """Sign over the mouth of a slide. axis is the way the sign looks."""
    X = axis == "x"
    for s in (-1, 1):
        p = (x, y + s * width * .46) if X else (x + s * width * .46, y)
        tower.rod((*p, z), (*p, z + 3.2), .07, WHITE, 6)
    tower.cbox(x, y, z + 3.05, .16 if X else width, width if X else .16, .62, c, .05)
    for f, o in (("+", .1), ("-", -.1)):
        signs.text(words, x + (o if X else 0), y + (0 if X else o), z + 3.05, .4, WHITE, f + axis, fit=width - .4)


def build_slides():
    # the Drop: 28 m, very steep
    x = 3.5
    prof = [(50.6, 28.02), (49.4, 28.0), (48.3, 27.3), (46.9, 23.6), (45.0, 17.4), (43.0, 11.2), (40.8, 5.8), (37.8, 2.5), (33.6, 1.25), (26, .8), (15, .5), (7, .22), (4.2, -.05)]
    fr = track("Drop", "The Drop", spline([(x, y, z) for y, z in prof], .5), arc(.85, -88, 88), [CORAL, CORAL, SUN], "body", 28, every=6, friction=.006)
    for p, s, u in fr[10::9]:
        if p.z > 2.6:
            for k in (-1, 1):
                slides.rod((p.x + k * .95, p.y, p.z + .3), (p.x + k * 1.3, p.y, -.05), .13, FRAME, 7)
                hard(p.x + k * 1.25, p.y, 1.5, .25, .25, 3)
    gate_of(x, 50.1, 28, "THE DROP", CORAL, "y", 2.4)
    # mat race: four lanes, three humps
    prof = [(50.8, 12.02), (49.2, 11.95), (46.5, 10.6), (42.5, 8.6), (39.5, 8.1), (36.5, 6.9), (32.5, 5.1), (29.5, 4.75), (26.5, 3.8), (22.5, 2.3), (19.5, 2.1), (16, 1.3), (11, .5), (7.5, .18), (4.4, -.05)]
    sec = [(-.68, .42), (-.66, .04), (-.5, 0), (.5, 0), (.66, .04), (.68, .42)]
    for k, lx in enumerate((-4.95, -3.55, -2.15, -.75)):
        c = (CORAL, SUN, TEALS, PLUM)[k]
        track(f"Mat{k + 1}", "Mat race", spline([(lx, y, z) for y, z in prof], .6), sec, [c, c, WHITE], "mat", 12, every=5, friction=.018, lane=k)
    for p, s, u in frames(spline([(-2.85, y, z) for y, z in prof], .6))[8::11]:
        if p.z > 1:
            slides.box(p.x, p.y, p.z - .2, 5.8, .22, .24, FRAME)
            for k in (-1, 1):
                post(slides, p.x + k * 2.7, p.y, -.05, p.z - .15, .13, FRAME, 7)
    gate_of(-2.85, 50.1, 12, "MAT RACE", SUN, "y", 5.9)
    # Cyclone: closed tube, two and a quarter turns round a column
    cx, cy, r = -20, 46, 7.0
    pts = [(-5.6, 53, 20.02), (-8, 53, 19.9), (-13, 53, 19.3), (-17, 53, 18.7)]
    for k in range(37):
        a = radians(90 + 360 * 2.25 * k / 36)
        pts.append((cx + r * cos(a), cy + r * sin(a), 18.2 - 16.5 * k / 36))
    pts = spline(pts + [(-27, 42.6, .9), (-27, 39.6, .35), (-27, 37.6, -.02)], .6)
    ups = []
    for i, p in enumerate(pts):
        c = Vector((cx - p.x, cy - p.y, 0)).normalized()
        lean = min(1, max(0, (i - 12) / 18)) * min(1, max(0, (len(pts) - 8 - i) / 12))
        ups.append((UP + c * .55 * lean).normalized())
    fr = track("Cyclone", "The Cyclone", pts, arc(1.25, -180, 180, 12)[:-1], [TEALS, TEALS, SUN, TEALS, TEALS, AQUA], "tube", 20, ups, True, 5, friction=.012)
    tower.rod((cx, cy, 0), (cx, cy, 21.5), .75, WHITE, 12)
    hard(cx, cy, 1.5, 1.2, 1.2, 3)
    tower.cone(cx, cy, 21.4, 1.5, .1, 2.0, CORAL, n=12)
    for p, s, u in fr[24:-12:9]:
        out = Vector((p.x - cx, p.y - cy, 0)).normalized()
        tower.rod((cx, cy, p.z + 1.2), tuple(p + u * 1.25 - out * 1.3), .13, FRAME, 7)
    for x in (-10, -15):
        post(tower, x, 53, -.05, 19.4, .22, FRAME, 8)
    gate_of(-5.9, 53, 20, "CYCLONE", TEALS, "x")
    # Plughole: raft chute into a big bowl, round and round, then down the middle
    bx, by, R, zb = 22, 58, 8.0, 8.6
    prof = lambda q: zb + 4.4 * (q / R) ** 2.2
    pts = [(5.6, 52.5, 20.02), (8, 52.5, 19.7), (12, 51.6, 17.2), (16, 50.7, 14.2), (19, 50.5, 13.0)]
    spin = []
    for k in range(61):
        f = k / 60
        q = 7.3 * (1 - f) ** .8 + .25
        a = radians(-90 + 360 * 3.3 * f ** 1.15)
        spin.append((bx + q * cos(a), by + q * sin(a), prof(q) + .05))
    line = spline(pts + spin + [(bx, by, 7.4), (bx, by, 4), (bx, by, WL + .1)], .6)
    ups = []
    for p in line:
        c = Vector((bx - p.x, by - p.y, 0))
        ups.append((UP + c * .085 * min(1, max(0, (p.x - 14) / 6))).normalized() if p.z > 8.4 else UP)
    fr = frames(line, ups)
    last = next(i for i, p in enumerate(line) if p.x > 20.6)
    sec = arc(1.35, -100, 100)
    sweep(slides, fr[:last], sec, [PLUM, PLUM, LIME], every=4)
    sweep(col, fr[:last], sec, INK, every=last)
    rim(slides, fr[:last], sec, .08, WHITE)
    LAY["slides"].append(dict(name="Plughole", title="The Plughole", kind="raft", level=20, friction=.018, pts=rounded([p for p, s, u in fr]), ups=rounded([u for p, s, u in fr])))
    N, qs = 24, (1.5, 3, 4.6, 6.2, 7.3, 8.0)
    at = lambda q, k: (bx + q * cos(k * tau / N), by + q * sin(k * tau / N), prof(q))
    for i, (a, b) in enumerate(zip(qs, qs[1:])):
        for k in range(N):
            both([at(a, k), at(a, k + 1), at(b, k + 1), at(b, k)], LIME if (k + i) % 6 == 0 else ("8a6fb8" if i % 2 else PLUM), slides)
    lip = [(bx + 8 * cos(a), by + 8 * sin(a), prof(8)) for a in (radians(-70 + k * 11.5) for k in range(26))]
    slides.surface([[(x, y, z + h) for x, y, z in lip] for h in (0, .9)], WHITE, closed=False, caps=False)
    slides.strand([(x, y, z + .9, .09) for x, y, z in lip], LIME, 5)
    slides.surface([[(bx + 1.5 * cos(k * tau / 14), by + 1.5 * sin(k * tau / 14), z) for k in range(14)] for z in (zb - 1.5, zb + .12)], LIME, caps=False)
    for k in range(6):
        a = k * tau / 6 + .3
        x, y = bx + 6.6 * cos(a), by + 6.6 * sin(a)
        post(slides, x, y, 0, prof(6.6) - .24, .2, FRAME, 8)
        slides.rod((x, y, 5.2), (bx + 1.5 * cos(a), by + 1.5 * sin(a), zb - .2), .1, AQUA, 6)
    for x, y, z in ((9.5, 52.3, 18.7), (14, 51, 15.4)):
        post(slides, x, y, 0, z, .2, FRAME, 8)
    gate_of(5.9, 52.5, 20, "PLUGHOLE", PLUM, "x")


# ---------------------------------------------------------------- surf simulators
def build_surf():
    prof = [(0, .55), (3.2, .5), (5, .75), (7, 1.35), (9, 2.1), (10.8, 2.65), (12, 2.85), (12.8, 2.8)]
    w, y0 = 4.0, 4.5
    for k, cx in enumerate((-22.4, -13.2)):
        for a, b in zip(prof, prof[1:]):
            for j, s in enumerate((-w, -w / 3, w / 3)):
                t = s + w * 2 / 3
                both([(cx + s, y0 + a[0], a[1]), (cx + t, y0 + a[0], a[1]), (cx + t, y0 + b[0], b[1]), (cx + s, y0 + b[0], b[1])], AQUA if j == 1 else TEALS, surf)
        sheet = []
        for a, b in zip(prof, prof[1:]):
            for j in range(8):
                f, g = cx - w + j * w / 4, cx - w + (j + 1) * w / 4
                sheet.append([(f, y0 + a[0], a[1] + .1), (g, y0 + a[0], a[1] + .1), (g, y0 + b[0], b[1] + .1), (f, y0 + b[0], b[1] + .1)])
        water(f"Surf{k + 1}", sheet, "sheet", "8fe0ea", .6)
        for s in (-1, 1):                                    # padded side walls
            x = cx + s * (w + .3)
            surf.surface([[(x + d, y0 + y, z) for y, z in [(-1.2, 0), (-1.2, 1.05)] + [(y, z + .5) for y, z in prof[1:]] + [(15.4, 3.3), (15.4, 0)]] for d in (-.3, .3)], (CORAL, SUN)[k])
            hard(x, y0 + 7, 1.7, .6, 16.4, 3.4)
        surf.box(cx, y0 - .7, .3, 2 * w, 1.0, .6, DARK)      # jets
        hard(cx, y0 - .7, .3, 2 * w, 1.0, .6)
        for j in range(7):
            surf.disc(cx - 3.3 + j * 1.1, y0 - .18, .62, .2, .16, WHITE, "y", 8)
        surf.box(cx, y0 + 14.1, 2.62, 2 * w, 2.6, .2, DARK)  # walk-off grating at the top
        hard(cx, y0 + 14.1, 2.62, 2 * w, 2.6, .2)
        for j in range(12):
            surf.box(cx - 3.7 + j * .67, y0 + 14.1, 2.74, .12, 2.5, .04, FRAME)
        surf.box(cx, y0 + 15.2, 1.3, 2 * w, .2, 2.6, TEALS)
        hard(cx, y0 + 15.3, 2, 2 * w, .2, 4)
        for x in (cx - 4.3, cx + 4.3):
            surf.rod((x, y0 + 15.2, 0), (x, y0 + 15.2, 7.2), .14, WHITE, 7)
        surf.cbox(cx, y0 + 15.2, 6.5, 8.8, .25, 1.3, (CORAL, SUN)[k], .08)
        signs.text(("SURF ONE", "SURF TWO")[k], cx, y0 + 15.05, 6.5, .95, WHITE if k == 0 else INK, "-y")
        LAY["surf"].append(dict(center=cx, y0=y0, half=w, profile=prof, start=[cx, y0 - 2.6]))
    for i in range(7):                                       # board rack
        surf.oval(-25.4 + i * .5, 1.2, 1.15, .06, .28, 1.05, (CORAL, SUN, TEALS, WHITE, PLUM, LIME, AQUA)[i], n=10, m=8)
    surf.box(-23.9, 1.5, .9, 3.8, .1, .1, "a8742f")
    surf.box(-23.9, 1.2, .12, 3.8, .5, .24, "a8742f")
    hard(-23.9, 1.3, .8, 3.8, .6, 1.6)


# ---------------------------------------------------------------- race lagoon
def boat(m, c, num, rider):
    """Chunky two-tone jet boat. Origin at the waterline, nose along +Y."""
    m.surface([[(-w, y, z0), (w, y, z0), (w * 1.18, y, z1), (-w * 1.18, y, z1)] for y, w, z0, z1 in ((-1.35, .62, -.22, .34), (.2, .68, -.24, .36), (1.1, .42, -.12, .42), (1.65, .1, .12, .46))], c)
    m.strand([(.78 * cos(a) * (1 if sin(a) < 0 else .92), -.05 + 1.5 * sin(a), .34, .2) for a in (k * tau / 16 for k in range(17))], WHITE, 7)
    m.box(0, -.2, .3, 1.05, 1.5, .06, DARK)
    m.cbox(0, -.78, .62, .74, .18, .62, DARK, .06)
    m.cbox(0, .72, .55, .8, .5, .34, c, .08)
    m.rod((0, .5, .62), (0, .3, .86), .035, DARK, 5)
    m.strand([(.17 * cos(k * tau / 10), .28 + .05 * sin(k * tau / 10), .88 + .16 * sin(k * tau / 10), .022) for k in range(11)], INK, 5)
    for s in (-1, 1):
        m.rod((s * .34, -1.3, .2), (s * .34, -1.75, .16), .13, FRAME, 8)
        m.text(str(num), s * 1.01, -.2, .36, .34, INK, "+x" if s > 0 else "-x")
        m.box(s * .5, -1.2, .74, .05, .24, .4, DARK)
    m.cbox(0, -1.2, .95, 1.25, .34, .06, c, .02)
    if rider:
        figure(m, (0, -.42, .36), 0, DRIVE, **rider)


def build_race(mid, fr):
    n, d = len(mid), LAY["race"]
    d.update(mid=rounded(mid), half=HALF, laps=3, boosts=[], buoys=[], grid=[])
    p, s, u = fr[0]                                          # start arch at point 0
    ang = heading(s)
    for k in (-1, 1):
        q = p + s * k * (HALF + 1.1)
        post(race, q.x, q.y, 0, 5.6, .28, WHITE, 8)
        race.ball(q.x, q.y, 5.8, .45, SUN, 10, 6)
    race.box(p.x, p.y, 4.9, 2 * HALF + 2.2, .4, 1.3, TEALS, tilt_z=ang)
    for j in range(10):
        for i in range(2):
            o = p + s * (-HALF + .5 + j)
            race.box(o.x, o.y, 4.02 + i * .22, 1.0, .42, .22, WHITE if (i + j) % 2 else INK, tilt_z=ang)
    sub = Builder()
    for f, o in (("+y", .24), ("-y", -.24)):
        sub.text("JET BOAT RACE", 0, o, 0, .85, WHITE, f, fit=9.6, depth=.08)
    graft(signs, sub, Matrix.Translation((p.x, p.y, 4.9)) @ Matrix.Rotation(ang, 4, "Z"), {})
    for f, side in ((.16, 1.8), (.37, -1.8), (.52, 1.8), (.71, -1.8), (.88, 1.8)):
        i = int(f * n)
        q, s, u = fr[i]
        c, t = q + s * side, (mid[(i + 1) % n] - mid[i]).normalized()
        a = heading(s)
        for k in range(3):
            for e in (-1, 1):
                o = c + t * (k * 1.1 - 1.1) + s * e * .5
                race.box(o.x, o.y, WL + .08, 1.25, .34, .1, NEON, tilt_z=a - e * .6)
        d["boosts"].append([round(c.x, 2), round(c.y, 2)])
    for f, side in ((.1, 1.5), (.23, -1.9), (.3, 2.1), (.45, 0), (.6, 1.8), (.66, -1.6), (.8, 2.0), (.9, -1.2)):
        q, s, u = fr[int(f * n)]
        c = q + s * side
        race.lathe([(WL - .25, .3, .3, c.y, c.x), (WL, .5, .5, c.y, c.x), (WL + .4, .42, .42, c.y, c.x), (WL + 1.1, .12, .12, c.y, c.x)], CORAL, 9)
        race.lathe([(WL + .45, .42, .42, c.y, c.x), (WL + .7, .32, .32, c.y, c.x)], WHITE, 9)
        d["buoys"].append([round(c.x, 2), round(c.y, 2)])
    for k in range(6):
        q, s, u = fr[-(2 + (k // 2) * 2)]
        c = q + s * (-2.1 if k % 2 == 0 else 2.1)
        d["grid"].append([round(c.x, 3), round(c.y, 3)])
        m = Builder()
        boat(m, (CORAL, SUN, TEALS, PLUM, LIME, AQUA)[k], k + 1, None if k == 5 else {**FOLK[k], "hat": "hardhat"})
        S.add(m, f"Boat_{k + 1}", (c.x, c.y, WL))
    q, s, u = fr[-6]                                         # dock on the outer bank, by the start
    bank = q + s * (HALF + 2.6)
    d["dock"] = [round(bank.x, 2), round(bank.y, 2)]
    LAY["places"].append(dict(name="Race dock", at=[bank.x, bank.y, 0], r=9))
    bx, by = bank.x - 4, bank.y - 2
    race.cbox(bx, by, 1.35, 2.6, .3, 2.5, TEALS, .06)
    hard(bx, by, 1.2, 2.6, .3, 2.4)
    for w, z, h in (("JET BOAT", 2.15, .42), ("RACE", 1.65, .42), ("3 LAPS", 1.1, .3)):
        for f, o in (("+y", .17), ("-y", -.17)):
            signs.text(w, bx, by + o, z, h, WHITE, f)
    a0, a1 = Vector((26.6, 3.5, 0)), Vector((51.8, 3.5, 0))  # bridge to the island, high enough for boats
    arch = [a0.lerp(a1, k / 18) + UP * (3.1 * (1 - (abs(k - 9) / 9) ** 2)) for k in range(19)]
    bf = frames(arch)
    loop_belt(race, bf, 1.5, PLANK, .25)
    loop_belt(col, bf, 1.5, INK, .25)
    for e in (-1, 1):
        for h in (1.0, .55):
            race.strand([(*(p + s * e * 1.4 + UP * h), .045) for p, s, u in bf], CORAL if h == 1 else WHITE, 6)
        for p, s, u in bf[::2]:
            race.rod(tuple(p + s * e * 1.4), tuple(p + s * e * 1.4 + UP), .04, WHITE, 5)
        for a, b in zip(bf, bf[1:]):
            p, q = a[0] + a[1] * e * 1.4, b[0] + b[1] * e * 1.4
            tri(col, [tuple(p), tuple(q), tuple(q + UP * 1.3), tuple(p + UP * 1.3)], INK)
    for k in range(5):                                       # grandstand, podium and scoreboard on the island
        block(race, 55.5, 9.2 + k * .95, 0, 11, .95, .45 * (k + 1), (DECK2, PLANK)[k % 2], .03)
        for j in range(7):
            if random.random() < .5:
                figure(guests, (50.8 + j * 1.55, 9.0 + k * .95, .45 * (k + 1)), 180, SIT, **random.choice(FOLK))
    for x in (49.7, 61.3):
        for y in (8.6, 13.4):
            post(race, x, y, 0, 5.2, .12, WHITE, 6)
    race.surface([[(49.4, y, z), (61.6, y, z), (61.6, y, z + .14), (49.4, y, z + .14)] for y, z in ((7.8, 4.7), (14, 5.6))], CORAL)
    for x, h, c, w in ((54, 1.0, SUN, "1"), (52.5, .7, "c3c9cc", "2"), (55.5, .5, "b37a43", "3")):
        block(race, x, -5.5, 0, 1.45, 1.3, h, c, .03)
        signs.text(w, x, -6.18, h / 2, .4, INK, "-y")
    bx, by = 47.5, -10.5
    for x in (bx - 2.1, bx + 2.1):
        post(race, x, by, 0, 5.4, .14, FRAME, 7)
    race.cbox(bx, by, 4.3, 5.2, .3, 2.6, DARK, .06)
    LAY["board"] = [bx, by - .2, 4.0]
    signs.text("BEST LAP", bx, by - .2, 5.1, .5, SUN, "-y")


# ---------------------------------------------------------------- everything around
def palm(x, y, h=5.0, lean=.5):
    a = random.random() * tau
    tip = Vector((x + lean * cos(a), y + lean * sin(a), h))
    green.strand([(x, y, -.05, .24), (x + lean * .3 * cos(a), y + lean * .3 * sin(a), h * .5, .17), (*tip, .13)], "9a7550", 7)
    hard(x, y, 1.2, .4, .4, 2.4)
    for k in range(8):
        b = k * tau / 8 + a
        pts = [tip + Vector((cos(b) * r, sin(b) * r, z)) for r, z in ((0, 0), (.9, .42), (1.8, .1), (2.4, -.8))]
        w, hw = Vector((-sin(b), cos(b), 0)), (.1, .34, .26, .02)
        for i in range(3):
            for e in (-1, 1):
                q = [pts[i], pts[i + 1], pts[i + 1] + w * hw[i + 1] * e - UP * hw[i + 1] * .5, pts[i] + w * hw[i] * e - UP * hw[i] * .5]
                tri(green, [tuple(v) for v in q], ("5f8c52", "71a05a")[k % 2])
    for k in range(3):
        green.ball(tip.x + .16 * cos(k * 2.1), tip.y + .16 * sin(k * 2.1), h - .14, .13, "81513c", 6, 4)


def bush(x, y, r=.8):
    for k in range(3):
        green.oval(x + (k - 1) * r * .7, y + (k % 2) * .3, r * .45, r * .75, r * .7, r * .7, ("5f8c52", "71a05a", "4f7a4a")[k], n=7, m=4)


def umbrella(x, y, c, z=0):
    shops.rod((x, y, z), (x, y, z + 2.5), .045, WHITE, 6)
    for k in range(8):
        a, b = k * tau / 8, (k + 1) * tau / 8
        tri(shops, [(x, y, z + 2.75), (x + 1.5 * cos(a), y + 1.5 * sin(a), z + 2.15), (x + 1.5 * cos(b), y + 1.5 * sin(b), z + 2.15)], c if k % 2 else WHITE)


def stand(x, y, turn, z=0):
    return Matrix.Translation((x, y, z)) @ Matrix.Rotation(radians(turn), 4, "Z")


def lounger(x, y, turn, c, who=None):
    sub = Builder()
    sub.box(0, .42, .3, .62, 1.25, .08, c)
    sub.box(0, -.48, .5, .62, .75, .08, c, tilt_x=radians(-38))
    for a in (-.26, .26):
        for b in (-.15, .95):
            sub.box(a, b, .14, .05, .05, .28, WHITE)
    if who:
        figure(sub, (0, -.2, .36), 0, LOUNGE, glasses="shades", **who)
    graft(shops, sub, stand(x, y, turn), {})
    hard(x, y, .2, .7, 1.5, .4, radians(turn))


def kiosk(x, y, turn, words, c, c2, kind):
    """Small shop, 5 x 3.4 m, counter on its +Y side."""
    sub, sg, cl = Builder(), Builder(), Builder()
    for a, b, w, d in ((0, -1.6, 5, .2), (-2.4, 0, .2, 3.4), (2.4, 0, .2, 3.4)):
        sub.box(a, b, 1.4, w, d, 2.8, WHITE)
        cl.box(a, b, 1.4, w, d, 2.8, INK)
        sub.box(a, b, .45, w + .04, d + .04, .9, c)
    sub.box(0, 1.6, .5, 5, .3, 1.0, c)
    sub.box(0, 1.68, 1.04, 5.1, .62, .08, PLANK)
    cl.box(0, 1.6, .8, 5, .5, 1.6, INK)
    sub.surface([[(a, b, z) for a, b in ((-2.8, -2.0), (2.8, -2.0), (2.8, 2.2), (-2.8, 2.2))] for z in (2.8, 2.95)], c2)
    for k in range(8):
        a = -2.8 + k * .7
        tri(sub, [(a, 2.0, 2.8), (a + .7, 2.0, 2.8), (a + .7, 2.9, 2.35), (a, 2.9, 2.35)], c if k % 2 else WHITE)
    sub.cbox(0, 1.9, 3.5, 4.4, .2, .9, c2, .05)
    sg.text(words, 0, 2.02, 3.5, .62, WHITE, "+y", fit=4.0)
    sub.box(0, 0, 2.74, 1.6, .3, .05, BULB)
    if kind == "ice":
        sub.lathe([(3.95, .06, .06, -.5), (5.0, .42, .42, -.5)], "dcb873", 9)
        for q, r, cc in ((5.1, .5, "f4b6c2"), (5.55, .42, CREAM), (5.95, .3, "8a5a3c")):
            sub.ball(0, -.5, q, r, cc, 9, 6)
        for k in range(5):
            sub.lathe([(1.08, .1, .1, 1.65, -1.6 + k * .5), (1.22, .12, .12, 1.65, -1.6 + k * .5)], ("f4b6c2", LIME, SUN, "8a5a3c", AQUA)[k], 8)
    elif kind == "food":
        for k in range(4):
            sub.cbox(-1.5 + k * .9, 1.6, 1.16, .34, .3, .14, (SUN, CORAL)[k % 2], .05)
        sub.cbox(0, -.5, 4.2, 2.0, .8, .5, "d99a4e", .18)
        sub.cbox(0, -.5, 4.48, 2.3, .5, .34, CORAL, .14)
    else:
        for k in range(5):
            sub.strand([(-1.7 + k * .85 + .3 * cos(j * tau / 10), -1.4, 1.9 + .3 * sin(j * tau / 10), .1) for j in range(11)], (CORAL, SUN, TEALS, PLUM, LIME)[k], 6)
    figure(sub, (.9, .5, 0), 0, WAVE, top=c, trim=WHITE, hat="cap", skin=random.choice(FOLK)["skin"])
    for a, b in ((shops, sub), (signs, sg), (col, cl)):
        graft(a, b, stand(x, y, turn), {})


def guard_chair(x, y, turn, who):
    sub = Builder()
    for a in (-.6, .6):
        for b in (-.6, .6):
            sub.rod((a * 1.2, b * 1.2, 0), (a * .8, b * .8, 2.0), .06, WHITE, 6)
    sub.box(0, 0, 2.0, 1.2, 1.2, .1, CORAL)
    sub.box(0, -.45, 2.6, 1.0, .1, 1.1, WHITE)
    for k in range(4):
        sub.box(0, .9 - k * .03, .4 + k * .42, .9, .07, .07, WHITE)
    figure(sub, (0, -.1, 2.05), 0, SIT, top=CORAL, bottom=CORAL, hat="cap", glasses="shades", **who)
    graft(shops, sub, stand(x, y, turn), {})
    hard(x, y, 1.1, 1.5, 1.5, 2.2)
    umbrella(x, y, CORAL, 2.1)


def surroundings():
    for a, b in (((-84, -62), (-6.5, -62)), ((6.5, -62), (84, -62)), ((84, -62), (84, 76)), ((84, 76), (-84, 76)), ((-84, 76), (-84, -62))):
        a, b = Vector((*a, 0)), Vector((*b, 0))
        d = b - a
        n = round(d.length / 6)
        for k in range(n):
            p, q = a + d * (k + .5) / n, a + d * k / n
            shops.box(p.x, p.y, 1.1, d.length / n - .1, .16, 2.0, (TEALS, AQUA, SUN, CORAL)[k % 4], tilt_z=heading(d))
            shops.box(q.x, q.y, 1.25, .3, .3, 2.5, WHITE)
        m = (a + b) / 2
        hard(m.x, m.y, 3, d.length, .4, 6, heading(d))
    hard(0, -62.4, 3, 14, .4, 6)
    for s in (-1, 1):                                        # entrance: ticket booths and a wave arch
        block(shops, s * 7.2, -58.5, 0, 3.0, 3.0, 3.2, CORAL if s < 0 else TEALS, .1)
        shops.box(s * 5.68, -58.5, 1.75, .06, 1.8, 1.2, GLASS)
        shops.box(s * 5.5, -58.5, 1.08, .5, 2.2, .08, PLANK)
        signs.text("TICKETS", s * 7.2, -56.94, 2.6, .5, WHITE, "+y")
        shops.lathe([(3.2, 1.9, 1.9, -58.5, s * 7.2), (4.6, .1, .1, -58.5, s * 7.2)], SUN, 8)
        shops.rod((s * 4.9, -55.6, 0), (s * 4.9, -55.6, 6.2), .34, WHITE, 10)
        hard(s * 4.9, -55.6, 1.5, .6, .6, 3)
        for k in range(3):
            block(shops, s * (1.2 + k * 1.5), -58.5, 0, .22, 1.3, 1.05, FRAME, .03)
    arch = [(-5.8 + 11.6 * k / 24, -55.6, 5.9 + 1.5 * sin(pi * k / 24) + .35 * sin(k * 1.05)) for k in range(25)]
    for a, b in zip(arch, arch[1:]):
        shops.surface([[(a[0], a[1] + d, a[2]), (b[0], b[1] + d, b[2]), (b[0], b[1] + d, b[2] - 1.7), (a[0], a[1] + d, a[2] - 1.7)] for d in (-.25, .25)], AQUA)
    shops.strand([(x, y, z + .05, .2) for x, y, z in arch], WHITE, 6)
    for f, y in (("-y", -55.9), ("+y", -55.3)):
        signs.text("MEGA WATERPARK", 0, y, 6.2, 1.15, WHITE, f, fit=8.6, depth=.12)
    kiosk(-14, -44, -28, "TUBES & TOWELS", TEALS, CORAL, "tubes")
    kiosk(14, -44, 28, "BIG SCOOP", CORAL, TEALS, "ice")
    kiosk(17.5, -20, 90, "SNACK SHACK", SUN, CORAL, "food")
    for k in range(6):                                       # lockers
        block(shops, -17.5 + k * .75, -31.6, 0, .7, .6, 2.1, (CORAL, SUN, TEALS)[k % 3], .03)
        shops.box(-17.5 + k * .75 + .2, -31.27, 1.1, .05, .04, .18, WHITE)
    block(shops, 0, -38, 0, 3.4, .24, 2.6, TEALS, .06)        # park map
    y = -38.14
    shops.box(0, y, 1.5, 3.0, .03, 1.8, "a8c98a")
    shops.box(-.85, y - .02, 1.5, .8, .03, .7, AQUA)
    shops.strand([(.95 + .3 * cos(k * tau / 12), y - .03, 1.45 + .55 * sin(k * tau / 12), .05) for k in range(13)], AQUA, 5)
    shops.box(0, y - .02, 2.05, .2, .03, .25, CORAL)
    shops.box(-.3, y - .02, 1.62, .25, .03, .2, SUN)
    signs.text("YOU ARE HERE", 0, y - .03, .78, .2, INK, "-y")
    shops.ball(0, y - .04, .98, .07, CORAL, 7, 4)
    cx, cy = 15.5, 22                                        # splash garden with the tipping bucket
    for s in (-1, 1):
        for t in (-1, 1):
            shops.rod((cx + s * 2.3, cy + t * 1.6, 0), (cx + s * 1.7, cy, 7.2), .13, CORAL, 7)
            hard(cx + s * 2.2, cy + t * 1.5, 1.2, .3, .3, 2.4)
    shops.rod((cx - 1.9, cy, 7.2), (cx + 1.9, cy, 7.2), .12, WHITE, 8)
    m = Builder()
    m.lathe([(-1.0, .75, .75), (.75, 1.15, 1.15), (.8, 1.25, 1.25), (.95, 1.25, 1.25), (.9, 1.05, 1.05), (-.8, .65, .65)], SUN, 12)
    m.lathe([(-.2, .96, .96), (.1, 1.03, 1.03)], CORAL, 12)
    m.lathe([(.6, 1.0, 1.0), (.66, 1.0, 1.0)], AQUA, 12)
    S.add(m, "Bucket", (cx, cy, 6.9))
    LAY["bucket"] = dict(node="Bucket", at=[cx, cy])
    for x, y, h, c in ((11.5, 14, 2.6, CORAL), (19.4, 15, 3.1, TEALS), (12, 31, 2.8, PLUM)):
        shops.rod((x, y, 0), (x, y, h), .16, WHITE, 8)
        shops.lathe([(h - .1, 1.5, 1.5, y, x), (h + .15, 1.45, 1.45, y, x), (h + .7, .8, .8, y, x), (h + .9, .1, .1, y, x)], c, 12)
        for k in range(5):
            shops.ball(x + .85 * cos(k * 1.26), y + .85 * sin(k * 1.26), h + .62, .2, WHITE, 7, 4)
        hard(x, y, 1.2, .35, .35, 2.4)
    LAY["jets"] = [[11, 24], [13, 27], [18.5, 28], [19.5, 22], [14.5, 17], [17, 18.5]]
    for x, y in LAY["jets"]:
        shops.disc(x, y, .03, .22, .05, FRAME, "z", 10)
    block(shops, -78, 0, 0, 4, 37, 4.4, "cfe3e2", .12)        # wave machine wall at the deep end
    for k in range(6):
        y = -14.5 + k * 5.8
        shops.box(-75.98, y, 1.5, .1, 4.4, 3.0, DARK)
        m = Builder()
        m.box(0, 0, 0, .14, 4.3, 2.4, AQUA)
        for q in (-.7, 0, .7):
            m.box(.09, 0, q, .06, 4.3, .16, WHITE)
        S.add(m, f"WaveGate_{k + 1}", (-75.85, y, 1.6))
    shops.cbox(-76, 0, 5.4, .4, 20, 2.0, TEALS, .1)
    signs.text("THE BIG SWELL", -75.75, 0, 5.4, 1.7, WHITE, "+x", fit=18, depth=.12)
    LAY["wave"] = dict(x0=-76, x1=-30, e0=18, e1=27)
    for k in range(7):                                       # beach
        y = -22 + k * 3.4
        if k != 4:
            lounger(-25.4, y, 90, (CORAL, SUN, TEALS)[k % 3], FOLK[k % 8] if k % 2 == 0 else None)
        if k % 2:
            umbrella(-24.4, y + 1.6, (CORAL, TEALS, SUN)[k % 3])
    for k, (x, y) in enumerate(((-46, -29), (-52, -28), (-58, -27), (-46, 29.5), (-52, 28.5), (-58, 27.5))):
        lounger(x, y, 0 if y < 0 else 180, (SUN, TEALS, CORAL)[k % 3], FOLK[(k + 3) % 8] if k % 2 == 0 else None)
        if k in (1, 4):
            umbrella(x + 1.6, y, (CORAL, SUN)[k % 2])
    guard_chair(-34, -31, 60, dict(skin="bf7651", hair="221d24"))
    guard_chair(-10.5, -2, -60, dict(skin="ffc99c", hair="d49844"))
    for x, y, t, p, k in ((-4, -29, 160, WAVE, 1), (-2.8, -29.4, 200, STAND, 0), (9.5, -38, 210, STAND, 5), (11, -37, 60, WAVE, 4), (-9.5, -38.5, 150, STAND, 2), (-28.5, -10, 90, STAND, 6),
                          (-27.8, -11.4, 80, WAVE, 3), (-15, .8, 10, STAND, 7), (-19, 2.2, 0, WAVE, 0), (13, 20, 40, WAVE, 2), (18, 24, 120, WAVE, 3), (9.6, 8, 110, STAND, 1),
                          (11.8, -14, 250, STAND, 6), (25.5, 6, 270, STAND, 5), (-1, 69.5, 180, STAND, 4), (.6, 70.4, 190, STAND, 7), (25, -24, 280, WAVE, 2)):
        figure(guests, (x, y, 0), t, p, **FOLK[k])
        hard(x, y, .9, .4, .4, 1.8)
    for z, x, y, t, k in ((12, 1.8, 55, 170, 6), (20, -2.2, 57.5, 120, 1), (28, .4, 53, 200, 5)):   # queues on the tower
        figure(guests, (x, y, z), t, STAND, **FOLK[k])
        figure(guests, (x - 1, y + 2, z), t - 20, STAND, **FOLK[(k + 3) % 8])
    for x, y, w, t in ((-6, -33, 3, 0), (6, -33, 3, 0), (9, 40, 3, 90), (-12, 30, 3, 0), (24, 14, 3, 90), (54, -1, 3, 180)):
        sub = Builder()
        for q in (-.18, .06, .3):
            sub.box(0, q, .5, w, .18, .07, "b37a43")
        for q in (.62, .86):
            sub.box(0, .46, q, w, .06, .18, "b37a43")
        for s in (-1, 1):
            sub.box(s * w * .4, .1, .25, .1, .5, .5, FRAME)
        graft(shops, sub, stand(x, y, t), {})
        hard(x, y, .45, w, .7, .9, radians(t))
    for x, y in ((-9, -50), (9, -50), (-20, -50), (20, -50), (-40, -50), (-62, -50), (-78, -40), (40, -55), (62, -56), (79, -46), (-74, 30), (-60, 40), (-46, 46), (-38, 58), (-58, 60), (-76, 66),
                 (80, -10), (80, 8), (80, 26), (72, 52), (56, 62), (44, 60), (70, 68), (-11, -22), (11, -30), (-35, 32.5), (49, 26), (55, 30), (58, 21), (52, -20), (57, -24), (56, -12), (9, 46), (28, -50), (36, 70), (-24, 70)):
        palm(x + random.uniform(-.6, .6), y + random.uniform(-.6, .6), random.uniform(4.4, 7.2), random.uniform(.3, 1.1))
    for x, y in ((-12, -58), (12, -58), (-30, -54), (-50, -56), (30, -58), (52, -56), (70, -54), (-66, 46), (-50, 68), (-70, 72), (48, 68), (62, 70), (50, 22), (54, 25), (52, -16), (81, 0), (81, 34), (-80, -50)):
        bush(x, y, random.uniform(.8, 1.3))
    for x, y in ((-9.5, -24), (9.5, -24), (-9.5, -12), (9.8, -12), (-27, -32), (24, -10), (24, 30), (-8.8, 14), (8.6, 14), (-12, 42), (45, 13), (64, 10)):
        shops.rod((x, y, 0), (x, y, 4.2), .07, WHITE, 6)
        shops.ball(x, y, 4.4, .3, BULB, 8, 6)
        hard(x, y, 1.2, .2, .2, 2.4)


def ring_float(m, c):
    m.strand([(.46 * cos(k * tau / 14), .46 * sin(k * tau / 14), .04, .17) for k in range(15)], c, 8)
    for k in range(4):
        a = k * tau / 4
        m.strand([(.46 * cos(a + t), .46 * sin(a + t), .04, .185) for t in (-.16, 0, .16)], WHITE, 8)


def board(m, c):
    m.oval(0, 0, .04, .3, .95, .05, c, n=12, m=5)


def mat(m, c):
    m.box(0, 0, .05, .78, 1.5, .08, c)
    m.box(0, .74, .1, .78, .14, .14, WHITE)


def movers():
    for k, (x, y) in enumerate([(-62, -8), (-58, 9), (-52, -2), (-47, 13), (-45, -14), (-66, 5), (-41, 3)]):
        m = Builder()
        ring_float(m, (CORAL, SUN, TEALS, PLUM, LIME, AQUA, CORAL)[k])
        figure(m, (0, -.12, -.06), 0, LOUNGE, **FOLK[k])
        S.add(m, f"Float_{k + 1}", (x, y, WL), k * 50)
    for k in range(4):                                       # mats; the first is the player's
        m = Builder()
        mat(m, (CORAL, SUN, TEALS, PLUM)[k])
        if k:
            figure(m, (0, .1, .06), 0, PRONE, **FOLK[k + 2])
        S.add(m, f"Mat_{k + 1}", (-4.95 + 1.4 * k, 51.4, 12.04), 180)
    you = dict(skin="e7a777", hair="5e3a2e", top=CORAL, bottom=TEALS)
    for name, pose, at in (("Mat", PRONE, (0, .1, .06)), ("Sit", LOUNGE, (0, -.1, .05)), ("Drive", DRIVE, (0, -.42, .36)), ("Surf", SURF, (0, 0, .08))):
        m = Builder()
        figure(m, at, 0 if name != "Surf" else -70, pose, **you)
        if name == "Surf":
            board(m, SUN)
        S.add(m, f"You_{name}", (0, -72, 0))
    m = Builder()                                            # raft for the Plughole
    m.strand([(1.0 * cos(k * tau / 16), 1.0 * sin(k * tau / 16), .24, .26) for k in range(17)], LIME, 8)
    m.lathe([(.06, .95, .95), (.14, .95, .95)], "9a83c4", 14)
    S.add(m, "Raft", (4.6, 54.9, 20))
    m = Builder()
    board(m, WHITE)
    figure(m, (0, 0, .08), -70, SURF, **FOLK[5])
    S.add(m, "Surfer_1", (-22.4, 12, 1.5))
    m = Builder()
    for k in range(5):
        tri(m, [(k * .5, .05 * (k % 2), .5 - k * .03), ((k + 1) * .5, .05 * ((k + 1) % 2), .5 - (k + 1) * .03), ((k + 1) * .5, .05 * ((k + 1) % 2), -.5 + (k + 1) * .03), (k * .5, .05 * (k % 2), -.5 + k * .03)], SUN)
    S.add(m, "Flag", (.08, 56.2, 40.5))


def main():
    mid, fr = pools()
    build_tower()
    build_slides()
    build_surf()
    build_race(mid, fr)
    surroundings()
    movers()
    LAY["places"] += [dict(name=n, at=a, r=r) for n, a, r in (("The Big Swell wave pool", [-53, 0, 0], 30), ("Surf simulators", [-17.8, 10, 0], 12), ("Splash garden", [15.5, 22, 0], 10),
                                                              ("Slide tower", [0, 57, 0], 12), ("Race island", [53, 0, 0], 26), ("Entrance plaza", [0, -46, 0], 18))]
    for m, n in ((deck, "Ground"), (tower, "Tower"), (slides, "Slides"), (shops, "Shops"), (green, "Planting"), (signs, "Signs"), (race, "Lagoon"), (surf, "SurfSim"), (guests, "Guests")):
        S.add(m, n)
    S.add(col, "COL_Park", hidden=True)
    S.finish(LAY)
    if "--no-renders" not in sys.argv:
        renders()


def renders():
    stage(sun=(48, 0, 35), strength=3.1, sky="a9c8d8", sky_strength=.8)
    bpy.context.scene.eevee.use_raytracing = False
    floor("8aa564", 900).location.z = -3.2
    for n in ("You_Mat", "You_Sit", "You_Drive", "You_Surf"):
        S.made[n].hide_render = True
    big = (1800, 1000)
    shoot("park_aerial.png", (-95, -120, 85), (2, 4, 2), 34, big)
    shoot("park_gate.png", (3, -80, 7), (0, -30, 9), 30, big)
    shoot("park_tower.png", (-34, 4, 15), (-2, 48, 14), 26, big)
    shoot("park_plughole.png", (46, 68, 24), (18, 56, 9), 30, big)
    shoot("park_wavepool.png", (-20, -32, 9), (-58, 4, 0), 28, big)
    shoot("park_surf.png", (-9, -10, 5), (-19, 14, 2.4), 28, big)
    shoot("park_race.png", (27, -50, 13), (54, -8, 0), 28, big)


if __name__ == "__main__":
    main()
