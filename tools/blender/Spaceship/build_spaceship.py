"""The Wanderer: a two-deck explorer ship with a full interior, built to be walked through and flown.

1 unit = 1 m, +Y is the nose, Z = 0 is the ground when parked.
Lower deck (floor 1.5): cargo hold with the boarding ramp, engine room.
Upper deck (floor 4.3): lounge and galley, corridor, crew cabin, medbay, bridge.

Nodes the controller moves: Ramp, Ramp_Ext, Gear_*, Nacelle_*, Flame_*, Door_*_A/B, Core, Holo, Dish.
Nodes it reads: COL_Interior (walkable surfaces), COL_Hull_* (convex hull parts), and Spaceship.layout.json.
Run: blender --background --factory-startup --python-exit-code 1 --python tools/blender/Spaceship/build_spaceship.py
"""
import json
import sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "Avalon1928"))
import avalon1928_kit as kit
from avalon1928_kit import *
HERE = kit.HERE = Path(__file__).resolve().parent

HULL, HULL2, ACC, ACC2, DARK = "e9e1cd", "cfc5ad", "447873", "d8692e", "39404c"
WALL, DADO, CEIL, DECK, DECK2, TRIMC = "e4dfd1", "5f8f8a", "cfd0ca", "59636e", "6d5a4a", "b8b6ac"
CYAN, ORNG, WARM, PLASMA, REDL, GRN = "7ff0ff", "ffb347", "fff0c8", "8fe8ff", "ff5a4a", "7dff9a"
kit.EMISSIVE = (CYAN, ORNG, WARM, PLASMA, REDL, GRN)
L0, C0, L1, C1 = 1.5, 4.1, 4.3, 6.7                          # floor and ceiling of each deck
W, T = 3.2, .4                                               # half width inside, wall thickness
AFT, MID, TAP, FRONT = -9.5, 3.2, 7.0, 11.5
LAYOUT = dict(doors=[], lights=[], rooms=[], gear=[], seats={}, points={})

out, glass, col = Builder(), Builder(), Builder()            # exterior, all panes, walk collision
rooms = {}


def room(name):
    return rooms.setdefault(name, Builder())


def prism(m, o, u, v, n, a, b, c):
    """Box in a local frame: a, b, c are (from, to) along u, v, n."""
    p = lambda i, j, k: tuple(o + u * a[i] + v * b[j] + n * c[k])
    m.surface([[p(0, 0, k), p(1, 0, k), p(1, 1, k), p(0, 1, k)] for k in (0, 1)], m.tint)


def cells(w, h, holes):
    us = sorted({0, w, *[x for q in holes for x in q[:2]]})
    for a, b in zip(us, us[1:]):
        z = 0
        for q in sorted((q for q in holes if q[0] < b - 1e-6 and q[1] > a + 1e-6), key=lambda q: q[2]):
            if q[2] > z:
                yield (a, b), (z, q[2])
            z = q[3]
        if z < h:
            yield (a, b), (z, h)


def wall(inner, p0, p1, z0, z1, holes=(), ci=WALL, co=None, drop=0, rise=0, dado=True, back=None, thick=None):
    """Wall from p0 to p1 (interior face). Outside is to the left of p0->p1. holes: (u0, u1, z0, z1, kind).
    co = hull colour for an outside wall; back = (builder, colour) for a partition seen from both sides."""
    o = Vector((*p0, z0))
    u = Vector((p1[0] - p0[0], p1[1] - p0[1], 0))
    w = u.length
    u.normalize()
    v, n = Vector((0, 0, 1)), Vector((-u.y, u.x, 0))
    t = thick or (T if co else .16)
    h = z1 - z0
    hs = [(a, b, c - z0, d - z0, k) for a, b, c, d, k in holes]
    for ua, va in cells(w, h, hs):
        inner.tint = ci
        prism(inner, o, u, v, n, ua, va, (0, t * .4))
        if back:
            back[0].tint = back[1]
            prism(back[0], o, u, v, n, ua, va, (t * .4, t))
    if co:
        for ua, va in cells(w, h + drop + rise, [(a, b, c + drop, d + drop, k) for a, b, c, d, k in hs]):
            out.tint = co
            prism(out, o - v * drop, u, v, n, ua, va, (t * .6, t))
    if dado:                                                 # coloured lower strip and a light rail
        for side, m in ((-1, inner), (1, back[0] if back else None)):
            if m:
                at = (-.02, 0) if side < 0 else (t, t + .02)
                spans, x = [], 0
                for q in sorted(q for q in hs if q[2] < .9):
                    spans.append((x, q[0]))
                    x = q[1]
                for a, b in spans + [(x, w)]:
                    if b - a > .05:
                        m.tint = DADO
                        prism(m, o, u, v, n, (a, b), (0, .85), at)
                        m.tint = TRIMC
                        prism(m, o, u, v, n, (a, b), (.85, .91), (at[0] - .012, at[1] + .012))
    for a, b, c, d, kind in hs:
        m = inner
        m.tint = DARK if kind == "glass" else TRIMC
        e, k0, k1 = .07, -.04, t + .04
        for ua, va in (((a - e, a), (c - e, d + e)), ((b, b + e), (c - e, d + e)), ((a, b), (d, d + e))):
            prism(m, o, u, v, n, ua, va, (k0, k1))
        if c > .05:
            prism(m, o, u, v, n, (a, b), (c - e, c), (k0, k1))
        if kind == "glass":
            glass.tint = GLASS
            prism(glass, o, u, v, n, (a, b), (c, d), (t * .45, t * .55))
    col.tint = INK
    for ua, va in cells(w, h, [q for q in hs if q[4] != "glass"]):
        prism(col, o, u, v, n, ua, va, (0, t))


def floor_(m, x0, x1, y0, y1, z, c, t=.2, under=None):
    m.box((x0 + x1) / 2, (y0 + y1) / 2, z - .04, x1 - x0, y1 - y0, .08, c)
    if under:
        under[0].box((x0 + x1) / 2, (y0 + y1) / 2, z - t + .05, x1 - x0, y1 - y0, .1, under[1])
    col.box((x0 + x1) / 2, (y0 + y1) / 2, z - t / 2, x1 - x0, y1 - y0, t, INK)


def solid(x, y, z, w, d, h):
    """Invisible collision block for furniture; z is its centre."""
    col.box(x, y, z, w, d, h, INK)


def block(m, x, y, z, w, d, h, c, b=.04, hard=True):
    """Furniture box standing on z."""
    m.cbox(x, y, z + h / 2, w, d, h, c, b)
    if hard:
        solid(x, y, z + h / 2, w, d, h)


def light(x, y, z, energy=1.6, reach=6, c=WARM):
    LAYOUT["lights"].append(dict(at=[x, y, z], energy=energy, range=reach, color=c))


def strip(m, x, y, z, w, d, c=WARM):
    m.box(x, y, z - .03, w + .1, d + .1, .05, TRIMC)
    m.box(x, y, z - .06, w, d, .03, c)


def chair(m, x, y, z, turn, c=ACC2, s=1.0):
    """Pedestal seat; turn = direction it faces in degrees, 0 = nose."""
    a = radians(turn)
    f, r = Vector((-sin(a), cos(a), 0)), Vector((cos(a), sin(a), 0))
    at = lambda i, j, k: tuple(Vector((x, y, z)) + r * i + f * j + Vector((0, 0, k)))
    m.rod(at(0, 0, 0), at(0, 0, .42), .07, STEEL, 8)
    m.lathe([(z, .26, .26, y, x), (z + .05, .2, .2, y, x)], DARK, 10)
    for lo, hi, j0, j1, w in ((.4, .52, -.26, .27, .27), (.5, 1.12, -.3, -.18, .26), (1.14, 1.4, -.29, -.2, .16)):
        m.surface([[at(s * w * .94, j0, q), at(s * w, (j0 + j1) / 2, q), at(s * w * .94, j1, q), at(-s * w * .94, j1, q), at(-s * w, (j0 + j1) / 2, q), at(-s * w * .94, j0, q)] for q in (lo, hi)], c)
    for k in (-1, 1):
        m.rod(at(k * .31, -.2, .72), at(k * .31, .2, .72), .035, DARK, 6)
        m.rod(at(k * .31, -.2, .72), at(k * .27, -.2, .5), .025, DARK, 5)
    solid(x, y, z + .55, .5, .5, 1.1)


def screen(m, x, y, z, w, h, face, c=CYAN, rows=4):
    """Wall screen with a simple readout. face is the way it looks."""
    s = 1 if face[0] == "+" else -1
    X = face[1] == "x"
    put = lambda i, q, ww, hh, d, cc: m.box(x + (s * d if X else i), y + (i if X else s * d), z + q, .03 if X else ww, ww if X else .03, hh, cc)
    put(0, 0, w + .08, h + .08, 0, DARK)
    put(0, 0, w, h, .012, "16303c")
    for k in range(rows):
        q = h * (.36 - k * .72 / max(1, rows - 1))
        ln = w * (.78, .5, .66, .36, .6)[k % 5]
        put(-(w * .42 - ln / 2) * (1 if (face in ("+y", "-x")) else -1) * -1, q, ln, h * .07, .024, c if k != 1 else ORNG)


def door(name, x, y, z, axis, w=1.2, h=2.12, c=ACC):
    """Two leaves that slide apart along axis. Wall opening is w wide."""
    LAYOUT["doors"].append(dict(name=name, at=[x, y, z], axis=axis, travel=w / 2 - .04))
    made = []
    for s, tag in ((-1, "A"), (1, "B")):
        m = Builder()
        dx, dy = (w / 2, .07) if axis == "x" else (.07, w / 2)
        m.box(0, 0, h / 2, dx - .01, dy, h, c)
        for q, cc in ((h * .68, GLASS), (h * .28, TRIMC)):
            m.box(0, 0, q, dx * .62 if axis == "x" else .1, .1 if axis == "x" else dy * .62, h * .16, cc)
        edge = -s * (w / 4 - .03)
        m.box(edge if axis == "x" else 0, 0 if axis == "x" else edge, h / 2, .03 if axis == "x" else .09, .09 if axis == "x" else .03, h, ORNG)
        made.append((m, f"Door_{name}_{tag}", (x + s * w / 4, y, z) if axis == "x" else (x, y + s * w / 4, z)))
    return made


# ---------------------------------------------------------------- shell and decks
def structure():
    hold, eng, lounge, hall, cabin, med, bridge = map(room, ("Hold", "Engine", "Lounge", "Corridor", "Cabin", "Medbay", "Bridge"))
    doors = []
    # lower deck
    floor_(hold, -W, W, AFT - T, .5, L0, DECK)
    floor_(eng, -W, W, .5, 5.5, L0, "4c535e")
    port = [(1.6, 2.4, 2.9, 3.5, "glass"), (5.6, 6.4, 2.9, 3.5, "glass")]
    wall(hold, (W, .5), (W, AFT), L0, C0, [(a, b, c, d, k) for a, b, c, d, k in port], co=HULL, drop=.1)
    wall(hold, (-W, AFT), (-W, .5), L0, C0, [(1.4, 2.2, 2.9, 3.5, "glass"), (3.8, 4.6, 2.9, 3.5, "glass")], co=HULL, drop=.1)
    wall(hold, (W, AFT), (-W, AFT), L0, C0, [(1.4, 5.0, L0, 4.0, "door")], co=HULL, drop=.1)
    wall(eng, (W, 5.5), (W, .5), L0, C0, co=HULL, drop=.1, dado=False)
    wall(eng, (-W, .5), (-W, 5.5), L0, C0, co=HULL, drop=.1, dado=False)
    wall(eng, (-W, 5.5), (W, 5.5), L0, C0, dado=False)
    wall(hold, (-W, .5), (W, .5), L0, C0, [(2.55, 3.85, L0, L0 + 2.16, "door")], back=(eng, "8d949c"))
    doors += door("Engine", 0, .58, L0, "x", 1.3)
    # upper deck floor, with the stairwell cut out of the lounge
    S0, S1, SX = -4.4, -.5, -1.95
    floor_(hall, -.8, .8, AFT, -4.5, L1, DECK2, under=(hold, CEIL))
    floor_(cabin, -W, -.8, AFT, -4.5, L1, "7a5f52", under=(hold, CEIL))
    floor_(med, .8, W, AFT, -4.5, L1, "c9d3d3", under=(hold, CEIL))
    floor_(lounge, SX, W, -4.5, .5, L1, DECK2, under=(hold, CEIL))
    floor_(lounge, -W, SX, S1, .5, L1, DECK2, under=(hold, CEIL))
    floor_(lounge, -W, W, .5, MID, L1, DECK2, under=(eng, "5c636d"))
    floor_(bridge, -W, W, MID, 5.6, L1, DECK, under=(eng, "5c636d"))
    floor_(bridge, -W, W, 5.6, TAP, L1, DECK)
    tip = 1.6
    pts = [(-W, TAP), (W, TAP), (tip, FRONT), (-tip, FRONT)]
    for m, c in ((bridge, DECK), (col, INK)):
        m.surface([[(x, y, z) for x, y in pts] for z in (L1 - .2, L1)], c)
    # upper walls
    wall(cabin, (-W, AFT), (-W, -4.5), L1, C1, [(1.2, 2.6, 5.3, 6.1, "glass")], co=HULL, drop=.25, rise=.05)
    wall(med, (W, -4.5), (W, AFT), L1, C1, [(2.6, 3.8, 5.4, 6.1, "glass")], co=HULL, drop=.25, rise=.05)
    wall(lounge, (-W, -4.5), (-W, MID), L1, C1, [(1.3, 2.7, 5.5, 6.25, "glass"), (5.5, 7.0, 5.2, 6.2, "glass")], co=HULL, drop=.25, rise=.05)
    wall(lounge, (W, MID), (W, -4.5), L1, C1, [(.7, 2.2, 5.4, 6.2, "glass"), (4.0, 6.4, 5.1, 6.2, "glass")], co=HULL, drop=.25, rise=.05)
    wall(bridge, (-W, MID), (-W, TAP), L1, C1, [(1.0, 3.2, 5.2, 6.25, "glass")], co=HULL, drop=.25, rise=.05)
    wall(bridge, (W, TAP), (W, MID), L1, C1, [(.6, 2.8, 5.2, 6.25, "glass")], co=HULL, drop=.25, rise=.05)
    wall(cabin, (-.8, AFT), (-W, AFT), L1, C1, co=HULL, drop=.25, rise=.05)
    wall(med, (W, AFT), (.8, AFT), L1, C1, co=HULL, drop=.25, rise=.05)
    wall(hall, (.8, AFT), (-.8, AFT), L1, C1, [(.2, 1.4, 4.9, 6.3, "glass")], co=HULL, drop=.25, rise=.05)
    # partitions
    wall(hall, (-.8, AFT), (-.8, -4.5), L1, C1, [(2.6, 3.8, L1, L1 + 2.12, "door")], back=(cabin, WALL))
    wall(hall, (.8, -4.5), (.8, AFT), L1, C1, [(1.2, 2.4, L1, L1 + 2.12, "door")], back=(med, "eef2f0"))
    doors += door("Cabin", -.88, -6.3, L1, "y") + door("Medbay", .88, -6.3, L1, "y", c="d9e4e4")
    wall(lounge, (W, -4.5), (-W, -4.5), L1, C1, [(2.4, 4.0, L1, L1 + 2.2, "open")], back=(hall, WALL))
    wall(lounge, (-W, MID), (W, MID), L1, C1, [(2.5, 3.9, L1, L1 + 2.16, "door")], back=(bridge, "c3c9cc"))
    doors += door("Bridge", 0, MID + .08, L1, "x", 1.4)
    # tapered bridge sides, cut under the raked windscreen
    k = (FRONT - TAP)
    len_, hx = Vector((W - tip, k)).length, lambda y: W - (W - tip) * (y - TAP) / k
    yc = 10.1
    ul = len_ * (yc - TAP) / k
    for s in (1, -1):
        a, b, c = (s * W, TAP), (s * hx(yc), yc), (s * tip, FRONT)
        hole = [(.35, ul - .25, 5.15, 6.3, "glass")]
        if s > 0:
            hole = [(ul - q[1], ul - q[0], *q[2:]) for q in hole]
            wall(bridge, b, a, L1, C1, hole, co=HULL, drop=.25, rise=.05)
            wall(bridge, c, b, L1, 5.1, co=HULL, drop=.25, dado=False)
        else:
            wall(bridge, a, b, L1, C1, hole, co=HULL, drop=.25, rise=.05)
            wall(bridge, b, c, L1, 5.1, co=HULL, drop=.25, dado=False)
        nx = Vector((s * k, (W - tip), 0)).normalized()      # side quarterlight
        o = Vector((0, 0, 0)) + nx * .16
        tri = [Vector((b[0], b[1], 5.1)), Vector((c[0], c[1], 5.1)), Vector((b[0], b[1], C1))]
        glass.surface([[tuple(q + o * f) for q in tri] for f in (.9, 1.1)], GLASS)
        for p, q in ((tri[1], tri[2]), (tri[0], tri[2])):
            bridge.rod(tuple(p + o * 1.2), tuple(q + o * 1.2), .13, HULL2, 8)
        for (x, y), z1 in ((a, C1 + .05), (b, C1 + .05), (c, 5.1)):   # cover the hull joints
            d = Vector((s * .22, .06, 0))
            out.rod((x + d.x, y + d.y, 4.05), (x + d.x, y + d.y, z1), .21, HULL, 8)
    wall(bridge, (-tip, FRONT), (tip, FRONT), L1, 5.1, co=HULL, drop=.25, dado=False)
    ws = [Vector((-tip - .1, FRONT + .12, 5.1)), Vector((tip + .1, FRONT + .12, 5.1)), Vector((hx(yc) + .12, yc + .12, C1)), Vector((-hx(yc) - .12, yc + .12, C1))]
    glass.surface([[tuple(p + Vector((0, d, d))) for p in ws] for d in (0, .04)], GLASS)
    col.surface([[tuple(p + Vector((0, d, d))) for p in ws] for d in (0, .2)], INK)
    for f in (1 / 3, 2 / 3):
        bridge.rod(tuple(ws[0].lerp(ws[1], f)), tuple(ws[3].lerp(ws[2], f)), .06, HULL2, 6)
    bridge.rod(tuple(ws[0]), tuple(ws[1]), .12, HULL2, 8)
    bridge.rod(tuple(ws[3]), tuple(ws[2]), .14, HULL2, 8)
    # ceilings
    for m, x0, x1, y0, y1, c in ((hall, -.8, .8, AFT, -4.5, CEIL), (cabin, -W, -.8, AFT, -4.5, CEIL), (med, .8, W, AFT, -4.5, "eef2f0"),
                                 (lounge, -W, W, -4.5, MID, CEIL), (bridge, -W, W, MID, TAP, "8f979d")):
        m.box((x0 + x1) / 2, (y0 + y1) / 2, C1 + .04, x1 - x0, y1 - y0, .08, c)
    bridge.surface([[(x, y, z) for x, y in ((-W, TAP), (W, TAP), (hx(yc), yc), (-hx(yc), yc))] for z in (C1, C1 + .08)], "8f979d")
    solid(0, (AFT + yc) / 2, C1 + .15, 2 * W + .8, yc - AFT, .2)
    # ribs
    for m, ys, z0, z1 in ((hold, (-8.9, -6.6, -4.5, -2.2, .1), L0, C0), (lounge, (.4, 2.9), L1, C1), (bridge, (3.6, 6.8), L1, C1)):
        for y in ys:
            for s in (-1, 1):
                if m is hold and s < 0 and -4.5 < y < -.2:
                    continue
                m.cbox(s * (W - .06), y, (z0 + z1) / 2, .16, .22, z1 - z0, TRIMC, .04)
            if not (m is hold and -4.5 < y < -.2) and not (m is lounge and y < -.5):
                m.cbox(0, y, z1 - .06, 2 * W, .2, .14, TRIMC, .04)
            elif m is hold:
                m.cbox(.62, y, z1 - .06, 5.1, .2, .14, TRIMC, .04)
    # stairs: fourteen risers of 0.2
    rise, n = (L1 - L0) / 14, 13
    run = (S1 - S0) / n
    for i in range(n):
        hold.box(-2.58, S0 + (i + .5) * run, L0 + (i + 1) * rise - .04, 1.1, run + .03, .07, STEEL)
        hold.box(-2.58, S0 + i * run + .03, L0 + (i + 1) * rise - .045, 1.1, .05, .085, ACC2)
    for x in (-3.15, -2.0):
        hold.surface([[(x + d, S0 - .1, L0), (x + d, S0 + .25, L0), (x + d, S1 + .02, L1 - .28), (x + d, S1 + .02, L1 - .02), (x + d, S0 - .1, L0 + .24)] for d in (0, .06)], DARK)
    hold.rod((-1.98, S0, L0 + .95), (-1.98, S1 - .3, L1 + .72), .03, ACC2, 6)
    for f in (0, .33, .66):
        y = S0 + (S1 - .3 - S0) * f
        hold.rod((-1.98, y, L0 + f * 2.6), (-1.98, y, L0 + .95 + f * 2.57), .022, DARK, 5)
    col.surface([[(x, S0 - run, L0 - .05), (x, S1, L1), (x, S1, L1 - .3), (x, S0 + .1, L0 - .05)] for x in (-W, -2.0)], INK)
    solid(-1.97, (S0 + S1) / 2 - .2, L1 + .5, .06, S1 - S0 - .4, 1.0)   # railing round the stairwell
    lounge.rod((SX, S0, L1 + .98), (SX, S1, L1 + .98), .035, ACC2, 6)
    lounge.rod((SX, S0, L1 + .5), (SX, S1, L1 + .5), .022, DARK, 5)
    for i in range(6):
        y = S0 + .03 + (S1 - S0 - .06) * i / 5
        lounge.rod((SX, y, L1), (SX, y, L1 + .98), .026, DARK, 5)
    lounge.box(SX, (S0 + S1) / 2, L1 - .1, .06, S1 - S0, .24, TRIMC)
    LAYOUT["rooms"] += [dict(name=a, min=b, max=c) for a, b, c in (
        ("Cargo hold", [-W, AFT - 5, 0], [W, .5, C0]), ("Engine room", [-W, .5, L0], [W, 5.5, C0]), ("Corridor", [-.8, AFT, L1], [.8, -4.5, C1]),
        ("Crew cabin", [-W, AFT, L1], [-.8, -4.5, C1]), ("Medbay", [.8, AFT, L1], [W, -4.5, C1]), ("Lounge and galley", [-W, -4.5, L1], [W, MID, C1]), ("Bridge", [-W, MID, L1], [W, 12, C1]))]
    return doors


# ---------------------------------------------------------------- furniture
def fit_out():
    hold, eng, lounge, hall, cabin, med, bridge = (rooms[k] for k in ("Hold", "Engine", "Lounge", "Corridor", "Cabin", "Medbay", "Bridge"))
    # hold
    for k in range(9):
        hold.box(-1.0 + (k % 3) * 1.6, -8.4 + (k // 3) * 2.6, L0 + .004, 1.2, .05, .012, STEEL)
    for s in (-1, 1):
        hold.box(s * 1.78, -8.1, L0 + .006, .09, 2.7, .014, ACC2)
    for x, y, z, w, d, h, c in ((2.55, -1.2, L0, 1.0, 1.0, .95, ACC2), (2.5, -1.15, L0 + .95, .8, .8, .7, ACC), (2.6, -2.55, L0, .9, 1.3, 1.2, "a8742f"),
                                (2.62, -4.0, L0, .85, 1.1, .8, ACC), (1.55, -.35, L0, .75, .7, .7, "a8742f")):
        block(hold, x, y, z, w, d, h, c, .05)
        for s in (-1, 1):
            hold.box(x, y + s * d * .3, z + h / 2, w + .02, .07, h + .02, DARK)
    for k in range(3):                                       # tanks
        x, y = 2.85, -5.4 - k * .55
        hold.lathe([(L0, .2, .2, y, x), (L0 + .08, .23, .23, y, x), (L0 + 1.25, .23, .23, y, x), (L0 + 1.4, .1, .1, y, x), (L0 + 1.5, .06, .06, y, x)], ("c8513b", ACC, "d9b14a")[k], 10)
    solid(2.85, -5.95, L0 + .7, .5, 1.6, 1.4)
    buggy(hold)
    for k, c in enumerate((ACC2, "e8e6dc", ACC)):            # suit lockers on the left wall
        y = -8.9 + k * .95 + .35
        block(hold, -2.85, y, L0, .62, .85, 2.1, TRIMC, .03)
        hold.box(-2.53, y, L0 + 1.06, .03, .7, 1.84, "20303a")
        hold.cbox(-2.5, y, L0 + 1.15, .12, .46, .6, c, .05)
        hold.oval(-2.5, y, L0 + 1.66, .1, .19, .2, c, n=10)
        hold.oval(-2.42, y, L0 + 1.67, .06, .14, .13, GOLD, n=10)
        for s in (-1, 1):
            hold.cbox(-2.5, y + s * .12, L0 + .6, .1, .17, .5, c, .03)
    screen(hold, 1.35, .46, L0 + 1.5, .7, .45, "-y", GRN)
    for y in (-7.6, -3.3):
        strip(hold, 1.0, y, C0, 1.2, .25)
    light(1.0, -7.3, 3.8, 1.5, 6.5)
    light(1.0, -2.6, 3.8, 1.5, 6.5)
    # engine room: a ring gantry round the core
    eng.lathe([(L0, 1.15, 1.15, 3.1), (L0 + .25, 1.15, 1.15, 3.1), (L0 + .4, .8, .8, 3.1)], DARK, 12)
    eng.lathe([(C0 - .5, .8, .8, 3.1), (C0 - .3, 1.15, 1.15, 3.1), (C0, 1.15, 1.15, 3.1)], DARK, 12)
    for k in range(6):
        a = k * tau / 6
        eng.rod((.95 * cos(a), 3.1 + .95 * sin(a), L0 + .2), (.95 * cos(a), 3.1 + .95 * sin(a), C0 - .2), .05, ACC2, 6)
    solid(0, 3.1, (L0 + C0) / 2, 1.9, 1.9, C0 - L0)
    glass.lathe([(L0 + .4, .78, .78, 3.1), (C0 - .5, .78, .78, 3.1)], GLASS, 12)
    for s in (-1, 1):
        for k in range(2):
            y = 1.7 + k * 2.3
            block(eng, s * 2.75, y, L0, .8, 1.6, 1.3, "59636e", .05)
            for j in range(4):
                eng.box(s * 2.34, y - .5 + j * .33, L0 + .85, .03, .2, .3, (CYAN, ORNG, GRN, CYAN)[(j + k) % 4])
            for j in range(3):
                eng.box(s * 2.34, y, L0 + .2 + j * .13, .03, 1.3, .05, DARK)
        for z in (3.3, 3.6, 3.85):
            eng.rod((s * 3.08, .7, z), (s * 3.08, 5.4, z), .07, (ACC2, ACC, STEEL)[int(z * 10) % 3], 7)
        eng.strand([(s * .8, 3.1, 3.75, .09), (s * 1.8, 3.1, 3.95, .09), (s * 3.0, 3.1, 3.6, .09)], STEEL, 7)
        strip(eng, s * 2.1, 3.1, C0, .25, 2.6)
    screen(eng, -1.6, 5.46, 3.0, 1.2, .7, "-y")
    screen(eng, 1.6, 5.46, 3.0, 1.2, .7, "-y", ORNG)
    block(eng, 0, 5.2, L0, 3.6, .5, .85, "4c535e", .04)
    light(0, 1.4, 3.7, 1.1, 5)
    light(0, 3.1, 2.9, 2.2, 5.5, PLASMA)
    # lounge: sofa under the big right-hand window, table, galley along the front left
    block(lounge, 2.75, -1.95, L1, .85, 3.0, .42, ACC, .06)
    block(lounge, 3.02, -1.95, L1 + .42, .3, 3.0, .42, ACC, .08, False)
    for y in (-3.55, -.35):
        block(lounge, 2.75, y, L1, .85, .24, .62, ACC, .06)
    for y, c in ((-2.9, ACC2), (-1.0, GOLD)):
        lounge.cbox(2.72, y, L1 + .6, .16, .42, .38, c, .06)
    lounge.lathe([(L1, .3, .3, -1.95, 1.5), (L1 + .04, .3, .3, -1.95, 1.5), (L1 + .06, .07, .07, -1.95, 1.5), (L1 + .44, .07, .07, -1.95, 1.5), (L1 + .45, .52, .52, -1.95, 1.5), (L1 + .51, .52, .52, -1.95, 1.5)], "a8742f", 12)
    solid(1.5, -1.95, L1 + .25, .9, .9, .5)
    lounge.lathe([(L1 + .51, .04, .04, -1.8, 1.4), (L1 + .62, .05, .05, -1.8, 1.4)], CREAM, 8)
    lounge.box(1.65, -2.1, L1 + .53, .3, .22, .03, ACC2, tilt_z=.4)
    block(lounge, -2.85, 1.75, L1, .7, 2.6, .9, "d8d2c2", .03)
    lounge.box(-2.83, 1.75, L1 + .93, .76, 2.64, .06, "7c5a3c")
    for k in range(4):
        lounge.box(-2.48, .78 + k * .64, L1 + .45, .03, .56, .66, ACC)
        lounge.box(-2.455, .78 + k * .64, L1 + .7, .03, .22, .03, CHROME)
    lounge.box(-2.85, 1.2, L1 + .965, .42, .5, .03, SEAL)    # hob, sink, tap
    for k in (-1, 1):
        lounge.disc(-2.85, 1.2 + k * .12, L1 + .985, .09, .012, ORNG, "z", 10)
    lounge.box(-2.85, 2.3, L1 + .966, .4, .5, .02, STEEL)
    lounge.strand([(-3.05, 2.3, L1 + .96, .022), (-3.05, 2.3, L1 + 1.22, .022), (-2.88, 2.3, L1 + 1.24, .022), (-2.86, 2.3, L1 + 1.16, .022)], CHROME, 6)
    block(lounge, -1.6, 2.86, L1, .9, .6, 2.1, "e8e4d8", .04)
    lounge.box(-1.3, 2.54, L1 + 1.2, .04, .04, .5, CHROME)
    lounge.box(-1.6, 2.55, L1 + .75, .86, .012, .03, DARK)
    block(lounge, 2.3, 1.7, L1, 1.1, 1.5, .74, "a8742f", .04)  # dining table and stools
    for y in (1.2, 2.2):
        lounge.lathe([(L1 + .74, .15, .15, y, 2.3), (L1 + .77, .17, .17, y, 2.3)], CREAM, 10)
    for x, y in ((1.35, 1.35), (1.35, 2.1)):
        lounge.lathe([(L1, .2, .2, y, x), (L1 + .04, .06, .06, y, x), (L1 + .4, .06, .06, y, x), (L1 + .42, .21, .21, y, x), (L1 + .5, .2, .2, y, x)], ACC2, 10)
        solid(x, y, L1 + .25, .36, .36, .5)
    lounge.lathe([(L1, .24, .24, -4.15, 2.85), (L1 + .45, .28, .28, -4.15, 2.85)], "c8513b", 8)
    for k in range(7):
        a = k * tau / 7
        lounge.strand([(2.85, -4.15, L1 + .42, .03), (2.85 + .12 * cos(a), -4.15 + .12 * sin(a), L1 + .85, .07), (2.85 + .28 * cos(a), -4.15 + .28 * sin(a), L1 + 1.05 + .1 * (k % 2), .01)], LEAF, 5)
    solid(2.85, -4.15, L1 + .4, .5, .5, .8)
    for y in (-3.2, 1.7):
        strip(lounge, .7, y, C1, 1.6, .3)
        light(.6, y, 6.3, 1.5, 6)
    # corridor
    for y in (-8.3, -5.6):
        strip(hall, 0, y, C1, .5, .9)
    light(0, -7, 6.35, 1.1, 5)
    for s in (-1, 1):
        hall.rod((s * .74, AFT + .1, L1 + 1.0), (s * .74, -7.1, L1 + 1.0), .025, ACC2, 6)
    # cabin: two bunk pairs, desk
    for k, (z, c) in enumerate(((L1 + .35, ACC), (L1 + 1.45, ACC2))):
        for y in (-8.35, ):
            cabin.cbox(-2.7, y, z - .12, .95, 2.15, .16, "8a6a4c", .03)
            cabin.cbox(-2.7, y, z + .03, .88, 2.05, .16, CREAM, .05)
            cabin.cbox(-2.7, y + .3, z + .1, .92, 1.4, .1, c, .04)
            cabin.cbox(-2.7, y - .8, z + .16, .62, .36, .12, "ffffff", .05)
            cabin.box(-2.24, y + .2, z + .16, .04, 1.2, .2, "8a6a4c")
    for y in (-9.4, -7.3):
        cabin.box(-2.24, y, L1 + 1.0, .07, .07, 2.0, "8a6a4c")
    for k in range(4):
        cabin.rod((-2.2, -7.62, L1 + .5 + k * .3), (-2.2, -7.3, L1 + .5 + k * .3), .02, CHROME, 5)
    solid(-2.7, -8.35, L1 + 1.0, .98, 2.2, 2.0)
    block(cabin, -2.8, -5.2, L1, .75, 1.3, .76, "a8742f", .03)
    screen(cabin, -3.12, -5.2, L1 + 1.3, .8, .5, "+x")
    cabin.lathe([(L1 + .76, .05, .05, -4.75, -2.95), (L1 + 1.0, .02, .02, -4.75, -2.95), (L1 + .98, .12, .12, -4.75, -2.95), (L1 + 1.12, .05, .05, -4.75, -2.95)], GOLD, 8)
    chair(cabin, -2.1, -5.2, L1, 90, ACC)
    block(cabin, -1.25, -9.2, L1, .75, .5, 2.0, "8a6a4c", .03)
    cabin.box(-1.25, -8.94, L1 + 1.0, .02, .02, 1.8, DARK)
    cabin.lathe([(L1 + .002, .8, .8, -6.6, -1.9), (L1 + .015, .8, .8, -6.6, -1.9)], "c8513b", 14)
    cabin.lathe([(L1 + .003, .55, .55, -6.6, -1.9), (L1 + .02, .55, .55, -6.6, -1.9)], GOLD, 14)
    cabin.box(-2.0, -4.53, L1 + 1.5, .6, .03, .8, ACC2)
    cabin.disc(-2.0, -4.55, L1 + 1.6, .18, .02, CREAM, "y", 12)
    strip(cabin, -1.9, -6.7, C1, .4, 1.2)
    light(-1.9, -6.7, 6.3, 1.2, 4.5)
    # medbay
    block(med, 2.55, -8.1, L1, .95, 2.1, .55, "dfe6e6", .05)
    med.cbox(2.55, -8.1, L1 + .63, .85, 2.0, .16, "7fb7c4", .06)
    med.cbox(2.55, -8.85, L1 + .76, .6, .36, .12, "ffffff", .05)
    med.strand([(3.1, -8.6, L1 + .4, .05), (3.1, -8.6, L1 + 1.8, .05), (2.6, -8.1, L1 + 1.95, .05)], STEEL, 7)
    med.lathe([(L1 + 1.78, .34, .34, -8.1, 2.55), (L1 + 1.9, .3, .3, -8.1, 2.55), (L1 + 1.97, .1, .1, -8.1, 2.55)], "ffffff", 12)
    med.disc(2.55, -8.1, L1 + 1.775, .24, .02, WARM, "z", 12)
    block(med, 2.85, -5.4, L1, .7, 1.5, .9, "ffffff", .03)
    med.box(2.85, -5.4, L1 + .92, .74, 1.54, .05, "7fb7c4")
    for k, c in enumerate((REDL, GRN, CYAN, ORNG)):
        med.lathe([(L1 + .94, .05, .05, -5.95 + k * .16, 2.95), (L1 + 1.12, .05, .05, -5.95 + k * .16, 2.95)], c, 8)
    med.cbox(2.75, -4.95, L1 + 1.08, .2, .4, .28, "ffffff", .03)
    med.box(2.64, -4.95, L1 + 1.08, .02, .18, .06, "c8413b")
    med.box(2.64, -4.95, L1 + 1.08, .02, .06, .18, "c8413b")
    screen(med, 1.02, -8.2, L1 + 1.45, 1.0, .6, "+x", GRN)
    med.box(1.02, -9.1, L1 + 1.4, .03, .5, .16, "c8413b")
    med.box(1.02, -9.1, L1 + 1.4, .03, .16, .5, "c8413b")
    chair(med, 1.75, -5.3, L1, -90, "7fb7c4")
    strip(med, 2.0, -6.8, C1, .5, 2.4, "fff0c8")
    light(2.0, -6.8, 6.3, 1.5, 4.8, "f3fbff")
    # bridge: holo table, side stations, two seats at the window
    bridge.lathe([(L1, .85, .85, 5.1), (L1 + .12, .85, .85, 5.1), (L1 + .2, .45, .45, 5.1), (L1 + .7, .5, .5, 5.1), (L1 + .78, .95, .95, 5.1), (L1 + .92, .95, .95, 5.1)], DARK, 14)
    bridge.lathe([(L1 + .92, .8, .8, 5.1), (L1 + .935, .8, .8, 5.1)], CYAN, 14)
    bridge.lathe([(L1 + .92, .7, .7, 5.1), (L1 + .94, .7, .7, 5.1)], "16303c", 14)
    solid(0, 5.1, L1 + .46, 1.6, 1.6, .92)
    for s in (-1, 1):
        block(bridge, s * 2.85, 5.1, L1, .65, 2.4, .8, "7b848c", .04)
        bridge.box(s * 2.62, 5.1, L1 + .86, .4, 2.2, .04, DARK, tilt_y=radians(16) * s)
        for k in range(5):
            bridge.box(s * 2.55, 4.3 + k * .4, L1 + .9, .2, .24, .03, (CYAN, ORNG, GRN, CYAN, REDL)[k], tilt_y=radians(16) * s)
        chair(bridge, s * 1.95, 5.1 + .1, L1, -90 * s, ACC)
        strip(bridge, s * 1.3, 4.9, C1, .25, 1.8)
    for s in (-1, 1):                                        # pilot on the left, co-pilot on the right
        chair(bridge, s * .85, 9.0, L1, 0, ACC2)
        bridge.strand([(s * .85, 10.55, L1 + .62, .05), (s * .85, 10.0, L1 + .8, .04)], DARK, 6)
        bridge.strand([(s * .85 - .2, 9.98, L1 + 1.0, .03), (s * .85 - .19, 9.98, L1 + .8, .03), (s * .85 + .19, 9.98, L1 + .8, .03), (s * .85 + .2, 9.98, L1 + 1.0, .03)], DARK, 6)
    bridge.surface([[(x * 1.0, y, z) for y, z in ((10.35, L1), (10.35, L1 + .62), (10.5, L1 + .82), (11.45, L1 + .98), (11.45, L1))] for x in (-1.62, 1.62)], "7b848c")
    solid(0, 10.95, L1 + .5, 3.2, 1.2, 1.0)
    for k in range(7):
        x = -1.26 + k * .42
        bridge.box(x, 10.75, L1 + .885, .32, .3, .03, "16303c", tilt_x=radians(9.5))
        bridge.box(x, 10.75, L1 + .9, .24, .05 + .05 * (k % 3), .03, (CYAN, GRN, ORNG)[k % 3], tilt_x=radians(9.5))
        bridge.box(x, 10.42, L1 + .74, .1, .03, .06, (REDL, ORNG, GRN)[k % 3], tilt_x=radians(40))
    block(bridge, 0, 9.0, L1, .4, .8, .55, "7b848c", .04)
    for k in range(3):
        bridge.rod((-.1 + k * .1, 9.1, L1 + .55), (-.1 + k * .1, 9.2, L1 + .78), .02, CHROME, 5)
        bridge.ball(-.1 + k * .1, 9.2, L1 + .8, .04, (REDL, ORNG, GRN)[k], 7, 4)
    light(0, 5.0, 6.2, 1.3, 5.5)
    light(0, 8.8, 6.2, .8, 4.5, CYAN)
    LAYOUT["seats"] = dict(pilot=dict(at=[-.85, 9.0, L1], eye=[-.85, 9.12, L1 + 1.5], exit=[0, 7.4, L1]))
    LAYOUT["points"] = dict(inside=[0, -6.5, L0], outside=[0, -16.5, 0], ramp=[0, AFT - 4.5, 0], ramp_panel=[2.4, -8.9, L0 + 1.2])


def buggy(m):
    """Little six-wheeled explorer strapped down in the hold."""
    x, y, z = .45, -5.6, L0
    m.cbox(x, y, z + .55, 1.3, 2.2, .36, "e0b13c", .08)
    m.cbox(x, y - .35, z + .92, 1.0, .9, .42, "e0b13c", .1)
    m.box(x, y + .12, z + .98, .86, .03, .28, GLASS)
    for s in (-1, 1):
        for k in (-.8, 0, .8):
            m.disc(x + s * .72, y + k, z + .3, .3, .24, TIRE, "x", 12)
            m.disc(x + s * .85, y + k, z + .3, .15, .03, CREAM, "x", 8)
        m.disc(x + s * .4, y + 1.11, z + .6, .09, .04, WARM, n=10)
    m.rod((x + .4, y - .75, z + 1.1), (x + .4, y - .85, z + 1.75), .015, DARK, 4)
    solid(x, y, z + .55, 1.7, 2.2, 1.1)


# ---------------------------------------------------------------- outside
def exterior():
    m = out
    X = W + T
    # belly and roof
    m.surface([[(-X, y, 1.45), (X, y, 1.45), (X - .9, y, .95), (-X + .9, y, .95)] for y in (AFT - T, 5.6)], HULL2)
    m.surface([[(-X, y, C1 + .02), (X, y, C1 + .02), (X - .8, y, 7.45), (-X + .8, y, 7.45)] for y in (AFT - T, TAP)]
              + [[(-2.45, 10.25, C1 + .04), (2.45, 10.25, C1 + .04), (1.8, 10.0, 7.05), (-1.8, 10.0, 7.05)]], HULL)
    # side band between the decks, stripe, panel seams
    for s in (-1, 1):
        m.box(s * (X + .02), (AFT - T + TAP) / 2, 4.22, .12, TAP - AFT + T, .36, ACC2)
        m.box(s * (X + .02), (AFT - T + TAP) / 2, 3.96, .1, TAP - AFT + T, .07, ACC)
        for y in (-7.0, -3.2, .5, 3.2):
            m.box(s * (X + .005), y, 2.75, .02, .05, 2.2, HULL2)
        for y in (-4.5, 0, 3.2, 7.0):
            m.box(s * (X + .005), y, 5.55, .02, .05, 2.3, HULL2)
        m.cbox(s * (X - .3), AFT - T + .05, 4.1, .9, .3, 5.6, HULL2, .1)
    # chin under the bridge
    m.surface([[(-w, y, z0 + .3), (-w * .78, y, z0), (w * .78, y, z0), (w, y, z0 + .3), (w, y, z1), (-w, y, z1)]
               for y, w, z0, z1 in ((5.58, X, .95, 4.12), (TAP, X, 1.35, 4.12), (9.6, 2.75, 2.35, 4.12), (11.75, 2.0, 3.3, 4.12), (12.9, 1.25, 3.75, 4.12))], HULL)
    m.surface([[(-w, y, z0), (w, y, z0), (w, y, z1 - .15), (w * .85, y, z1), (-w * .85, y, z1), (-w, y, z1 - .15)]
               for y, w, z0, z1 in ((11.85, 1.96, 4.05, 5.08), (12.9, 1.25, 4.05, 4.72), (13.25, .8, 4.0, 4.4))], ACC2)
    for s in (-1, 1):
        m.cbox(s * .78, 12.95, 4.2, .42, .2, .22, DARK, .05)
        m.box(s * .78, 13.06, 4.2, .32, .03, .13, WARM)
        # sponsons that swallow the landing gear
        for y in (-7.6, 3.6):
            m.cbox(s * (X + .42), y, 1.75, .95, 2.3, 1.5, HULL2, .22)
            m.box(s * (X + .91), y, 1.9, .03, 1.5, .3, ACC)
        # wing roots, pylons and fins
        m.surface([[(s * X, y0, z - .22), (s * X, y1, z - .22), (s * X, y1 - .1, z + .22), (s * X, y0 + .1, z + .22)] if k == 0 else
                   [(s * 5.35, y0 + .9, z - .14), (s * 5.35, y1 - 1.1, z - .14), (s * 5.35, y1 - 1.2, z + .14), (s * 5.35, y0 + 1.0, z + .14)] for k, (y0, y1, z) in enumerate(((-8.4, -1.8, 4.75), (-8.4, -1.8, 4.9)))], HULL)
        m.rod((s * 5.1, -5.2, 4.9), (s * 5.6, -5.2, 4.9), .5, DARK, 12)
        m.surface([[(s * x, y0, z), (s * x, y1, z), (s * (x + .16), y1, z), (s * (x + .16), y0, z)] for x, y0, y1, z in ((2.3, -9.8, -6.0, 7.3), (2.95, -10.6, -8.2, 9.5))], ACC2)
        m.box(s * 3.05, -9.4, 9.55, .22, 2.3, .16, HULL)
        m.box(s * 3.05, -10.6, 9.55, .12, .1, .12, REDL if s < 0 else GRN)
        # main thrusters either side of the ramp
        m.surface([[(s * 2.85 + r * cos(k * tau / 12), y, 5.5 + r * sin(k * tau / 12)) for k in range(12)] for y, r in ((-9.8, .6), (-10.2, .7), (-10.7, .78))], DARK)
        m.disc(s * 2.85, -10.71, 5.5, .6, .04, PLASMA, n=12)
        for y in (-5.5, 1.5):
            m.cbox(s * 1.6, y, .93, .9, 1.4, .14, DARK, .05)
    # spine, hatch, sensor housing, vents
    m.cbox(0, -3.2, 7.6, 1.5, 8.6, .42, HULL2, .14)
    m.box(0, -3.2, 7.82, .5, 8.0, .03, ACC)
    for k in range(5):
        m.box(0, -6.6 + k * .5, 7.84, 1.0, .2, .05, DARK)
    m.lathe([(7.4, .5, .5, 3.6), (7.75, .42, .42, 3.6)], DARK, 12)
    for s in (-1, 1):
        m.cbox(s * 1.9, 3.4, 7.5, .9, 2.4, .2, HULL2, .07)
    m.box(0, AFT - T - .08, 4.22, 4.2, .12, .2, ACC2)
    for s in (-1, 1):
        m.box(s * 1.96, AFT - T - .06, 2.75, .14, .16, 2.6, ACC2)
        m.box(s * 2.3, AFT - T - .1, 3.6, .24, .08, .12, WARM)


def lettering():
    m = Builder()
    for s, f in ((-1, "-x"), (1, "+x")):
        m.text("WANDERER", s * (W + T + .03), 1.75, 3.1, .8, DARK, f, 4.3, .04)
    m.text("W-28", 0, AFT - T - .03, 6.62, .22, DARK, "-y", 1.4, .03)
    return m


# ---------------------------------------------------------------- moving parts
def movers():
    made = []

    def part(name, at, build, parent=None):
        m = Builder()
        build(m)
        made.append((m, name, at, parent))

    def ramp(m):                                             # lies back along -Y from its hinge
        m.box(0, -1.28, -.07, 3.5, 2.56, .14, DARK)
        m.box(0, -1.28, -.17, 3.56, 2.6, .08, HULL)
        m.box(0, -1.28, -.215, 2.4, 1.5, .02, ACC)
        for k in range(6):
            m.box(0, -.3 - k * .42, .01, 2.9, .07, .03, STEEL)
        for s in (-1, 1):
            m.box(s * 1.66, -1.28, .03, .09, 2.5, .07, ORNG)

    def ext(m):
        m.box(0, -1.0, -.02, 3.1, 2.0, .06, STEEL)
        for k in range(4):
            m.box(0, -.3 - k * .45, .02, 2.6, .07, .03, DARK)
    part("Ramp", (0, AFT - T, L0 - .02), ramp)
    part("Ramp_Ext", (0, -2.5, -.05), ext, "Ramp")

    def gear(m):
        m.rod((0, 0, .12), (0, 0, 1.15), .13, STEEL, 8)
        m.rod((0, 0, .5), (0, 0, 1.15), .19, DARK, 8)
        m.cbox(0, 0, .08, .62, .95, .16, DARK, .05)
        m.box(0, .0, .17, .4, .6, .05, ACC2)
    for s, a in ((-1, "L"), (1, "R")):
        for y, b in ((-7.6, "B"), (3.6, "F")):
            part(f"Gear_{b}{a}", (s * (W + T + .42), y, 0), gear)

    def nacelle(m):                                          # points along +Y; origin on the pivot
        rows = [(-3.1, .55), (-3.0, .78), (-2.2, .98), (.6, 1.08), (2.1, 1.0), (2.8, .84)]
        m.surface([[(r * cos(k * tau / 14), y, r * sin(k * tau / 14)) for k in range(14)] for y, r in rows], HULL)
        for y, r, w, c in ((.7, 1.1, .5, ACC2), (-1.9, 1.02, .2, ACC), (2.72, .9, .22, DARK), (-2.95, .84, .3, DARK)):
            m.surface([[(r * cos(k * tau / 14), y + d, r * sin(k * tau / 14)) for k in range(14)] for d in (-w / 2, w / 2)], c)
        m.disc(0, 2.84, 0, .72, .04, SEAL, n=14)
        m.surface([[(r * cos(k * tau / 10), y, r * sin(k * tau / 10)) for k in range(10)] for y, r in ((2.8, .3), (3.1, .22), (3.25, .05))], ACC2)
        for k in range(8):
            a = k * tau / 8
            m.box(.48 * cos(a), 2.9, .48 * sin(a), .44, .04, .1, STEEL, tilt_y=a)
        m.disc(0, -3.11, 0, .62, .05, PLASMA, n=14)
    for s, a in ((-1, "L"), (1, "R")):
        part(f"Nacelle_{a}", (s * 6.2, -5.2, 4.9), nacelle)

    def flame(m):                                            # points along -Y, scaled by thrust
        m.surface([[(r * cos(k * tau / 10), y, r * sin(k * tau / 10)) for k in range(10)] for y, r in ((0, .5), (-.6, .42), (-1.8, .2), (-2.8, .02))], PLASMA)
    for a in "LR":
        part(f"Flame_{a}", (0, -3.14, 0), flame, f"Nacelle_{a}")
    for s, a in ((-1, "L"), (1, "R")):
        part(f"Flame_Main_{a}", (s * 2.85, -10.73, 5.5), flame)

    def core(m):
        for k in range(3):
            z = -.55 + k * .55
            m.oval(0, 0, z, .42 - .1 * abs(k - 1), .42 - .1 * abs(k - 1), .2, PLASMA, n=8, m=4)
        m.rod((0, 0, -.85), (0, 0, .85), .09, WARM, 8)
        for k in range(3):
            a = k * tau / 3
            m.strand([(.6 * cos(a + t * .5), .6 * sin(a + t * .5), -.8 + t * .32, .035) for t in range(6)], ORNG, 5)
    part("Core", (0, 3.1, (L0 + C0) / 2), core)

    def holo(m):
        m.oval(0, 0, 0, .3, .3, .3, "4fb6d8", n=12, m=8)
        for k in range(5):
            a = k * 1.3
            m.oval(.25 * cos(a), .25 * sin(a), -.12 + .07 * k, .1, .1, .06, GRN, n=7, m=4)
        for r, t in ((.46, .25), (.6, -.2)):
            m.strand([(r * cos(k * tau / 20), r * sin(k * tau / 20), t * r * cos(k * tau / 20), .008) for k in range(21)], CYAN, 4)
        m.oval(.6, 0, -.12, .05, .05, .05, ORNG, n=8)
    part("Holo", (0, 5.1, L1 + 1.45), holo)

    def dish(m):
        m.rod((0, 0, 0), (0, 0, .5), .07, STEEL, 7)
        m.surface([[(r * cos(k * tau / 12), .1 + y, .62 + r * sin(k * tau / 12)) for k in range(12)] for y, r in ((0, .08), (.1, .42), (.28, .68), (.31, .66), (.14, .38), (.05, .05))], HULL)
        m.rod((0, .1, .62), (0, .6, .62), .02, ACC2, 5)
        m.ball(0, .6, .62, .06, REDL, 7, 4)
    part("Dish", (0, 3.6, 7.75), dish)
    return made


def hull_colliders():
    """Convex blocks for the outside world. The hold doorway stays open behind the ramp."""
    X = W + T
    made = []
    for spec in ([[(-X, y, 1.0), (X, y, 1.0), (X, y, 7.45), (-X, y, 7.45)] for y in (AFT - T + .4, TAP)],
                 [[(-w, y, z0), (w, y, z0), (w, y, z1), (-w, y, z1)] for y, w, z0, z1 in ((TAP, X, 1.35, 7.4), (13.2, .9, 3.9, 4.6))],
                 [[(-7.3, y, 3.8), (-3.6, y, 3.8), (-3.6, y, 6.0), (-7.3, y, 6.0)] for y in (-8.5, -2.0)],
                 [[(7.3, y, 3.8), (3.6, y, 3.8), (3.6, y, 6.0), (7.3, y, 6.0)] for y in (-8.5, -2.0)],
                 [[(-3.2, y, 7.3), (3.2, y, 7.3), (3.2, y, 9.6), (-3.2, y, 9.6)] for y in (-10.6, -6.0)]):
        m = Builder()
        m.surface(spec, INK)
        made.append(m)
    for s in (-1, 1):
        for y in (-7.6, 3.6):
            m = Builder()
            m.box(s * (X + .42), y, 1.3, 1.0, 2.3, 2.5, INK)
            made.append(m)
    return made


def glassy(objs):
    """One see-through pane material, kept apart from the opaque palette."""
    mat = bpy.data.materials.new("Ship_Glass")
    if not mat.node_tree:
        mat.use_nodes = True
    b = mat.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (.25, .55, .65, 1)
    b.inputs["Alpha"].default_value = .22
    b.inputs["Roughness"].default_value = .12
    mat.surface_render_method = "BLENDED"
    for o in objs:
        o.data.materials.clear()
        o.data.materials.append(mat)
        for p in o.data.polygons:
            p.material_index = 0


def main():
    coll = fresh("Spaceship")
    root = bpy.data.objects.new("Spaceship", None)
    coll.objects.link(root)
    doors = structure()
    fit_out()
    exterior()
    made = {}

    def add(m, name, at=(0, 0, 0), parent=None):
        ob = m.build_mesh(name, coll)
        ob.parent = made[parent] if parent else root
        ob.location = at
        made[name] = ob
        return ob
    add(out, "Hull")
    add(lettering(), "Hull_Lettering")
    for k, m in rooms.items():
        add(m, "Room_" + k)
    add(glass, "Glass")
    for m, name, at in doors:
        add(m, name, at)
    for m, name, at, parent in movers():
        add(m, name, at, parent)
    hidden = [add(col, "COL_Interior")] + [add(m, f"COL_Hull_{k}") for k, m in enumerate(hull_colliders())]
    made["Ramp"].rotation_euler.x = radians(19)
    LAYOUT["gear"] = [n for n in made if n.startswith("Gear_")]
    LAYOUT["ramp"] = dict(open_degrees=19, closed_degrees=-90, extension=2.0)
    (HERE / "Spaceship.layout.json").write_text(json.dumps(LAYOUT, indent=1))
    show = [o for o in made.values() if o not in hidden]
    report([root])
    paint([o for o in show if o.name != "Glass"], tag="Ship")
    paint(hidden, tag="Col")
    glassy([made["Glass"]])
    for mat in bpy.data.materials:
        n = mat.node_tree.nodes["Principled BSDF"]
        if n.inputs["Emission Strength"].default_value > 0 and n.inputs["Emission Color"].default_value[0] + n.inputs["Emission Color"].default_value[1] > .02 and mat.name.startswith("Ship_Mat"):
            n.inputs["Emission Strength"].default_value = min(1.0, n.inputs["Emission Strength"].default_value)
    for o in made.values():                                  # materials only: Godot multiplies vertex colours in
        while o.data.color_attributes:
            o.data.color_attributes.remove(o.data.color_attributes[0])
    bpy.ops.export_scene.gltf(filepath=str(HERE / "Spaceship.glb"), export_format="GLB", export_yup=True, export_vertex_color="NONE", export_apply=False)
    import shutil
    for f in ("Spaceship.glb", "Spaceship.layout.json"):     # the try-out project keeps its own copy
        shutil.copy(HERE / f, HERE / "demo" / f)
    for o in hidden:
        o.hide_render = o.hide_viewport = True
    save("Spaceship")
    print("faces", sum(len(o.data.polygons) for o in show), "materials", len(bpy.data.materials))
    renders(made)


def renders(made):
    stage(sun=(-46, 0, 28), strength=3.0)
    ground = floor("8f9a86")
    for n in ("Flame_L", "Flame_R", "Flame_Main_L", "Flame_Main_R"):
        made[n].hide_render = True
    big = (1800, 1000)
    shoot("ship_front.png", (15, 25, 7.5), (0, .6, 3.9), 42, big)
    shoot("ship_back.png", (-13, -27, 8.5), (0, -2, 3.6), 42, big)
    # flying
    for n, r in (("Nacelle_L", 0), ("Nacelle_R", 0)):
        made[n].rotation_euler.x = r
    made["Ramp"].rotation_euler.x = radians(-90)
    made["Ramp_Ext"].location.y = -.5
    for n in LAYOUT["gear"]:
        made[n].location.z = .95
        made[n].hide_render = False
    for n in ("Flame_L", "Flame_R", "Flame_Main_L", "Flame_Main_R"):
        made[n].hide_render = False
    ground.location.z = -60
    shoot("ship_flying.png", (-19, 22, 11), (0, -.5, 4.4), 42, big)
    ground.location.z = 0
    made["Ramp"].rotation_euler.x = radians(19)
    made["Ramp_Ext"].location.y = -2.5
    for n in LAYOUT["gear"]:
        made[n].location.z = 0
    # inside, with the layout's lamps
    for q in LAYOUT["lights"]:
        l = bpy.data.lights.new("Lamp", "POINT")
        l.energy, l.color, l.shadow_soft_size = q["energy"] * 48, npcs.hex_to_linear(q["color"]), .4
        o = bpy.data.objects.new("Lamp", l)
        o.location = (q["at"][0], q["at"][1], q["at"][2] - .25)
        bpy.context.scene.collection.objects.link(o)
    for name, eye, look in (("hold", (1.7, -9.2, 3.2), (-.6, -1, 2.3)), ("engine", (-2.1, .95, 3.2), (.7, 4.4, 2.4)), ("lounge", (-1.4, 2.4, 5.95), (1.6, -3.2, 5.1)),
                            ("galley", (2.6, -3.9, 6.0), (-2.2, 2.6, 5.1)), ("cabin", (-1.1, -4.9, 6.0), (-2.7, -8.8, 5.2)), ("medbay", (1.2, -4.9, 6.0), (2.7, -8.8, 5.2)),
                            ("bridge", (0, 3.5, 6.05), (0, 10, 5.35)), ("pilot", (-.85, 9.12, 5.75), (-.5, 14, 5.5))):
        shoot(f"inside_{name}.png", eye, look, 18, (1300, 800))


if __name__ == "__main__":
    main()
