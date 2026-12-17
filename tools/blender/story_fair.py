"""Pieces shared by the four fairground packs: goals, gabled roofs, grandstands, banners, dressing mirrors.

Used by MedievalKingdom, SnowMountain, TelevisionStudios and ImpossibleMuseum. The game side of every
control named here is StoryAttractions/demo/games.gd.
"""
from story_props import *

GOALS = []


def goal(w, kind, at, text, tick, **kw):
    """A control that counts towards the visitor's card."""
    if tick not in GOALS:
        GOALS.append(tick)
    return w.thing(kind, at, text, tick=tick, **kw)


def gable(w, zone, x0, x1, y0, y1, z, h, c=ROOFGREEN, along="x", over=.6, trim=CREAM, end=None, t=.22):
    """Pitched roof with its ridge along x or y. `end` fills the triangular gable walls."""
    m = w.pen(zone)
    swap = along == "y"
    a0, a1, b0, b1 = (y0, y1, x0, x1) if swap else (x0, x1, y0, y1)
    P = (lambda a, b, q: (b, a, q)) if swap else (lambda a, b, q: (a, b, q))
    mid, half = (b0 + b1) / 2, (b1 - b0) / 2
    drop = h * over / half
    for s in (-1, 1):
        lo, hi = (mid + s * (half + over), z - drop), (mid, z + h)
        for k in range(5):                                 # courses of slate
            u0, u1 = k / 5, (k + 1) / 5
            q = [(lo[0] + (hi[0] - lo[0]) * u, lo[1] + (hi[1] - lo[1]) * u) for u in (u0, min(1, u1 + .03))]
            lift = .03 * (k % 2)
            m.surface([[P(a, q[0][0], q[0][1] + lift), P(a, q[1][0], q[1][1] + lift), P(a, q[1][0], q[1][1] + t + lift), P(a, q[0][0], q[0][1] + t + lift)] for a in (a0 - over, a1 + over)], tint(c, (.95, 1.03, .98, 1.05, 1.0)[k]))
        for a in (a0 - over - .03, a1 + over + .03):       # bargeboards
            m.rod(P(a, *lo), P(a, *hi), .12, trim, 4)
    m.box(*P((a0 + a1) / 2, mid, z + h + t), *((.3, a1 - a0 + 2 * over, .2) if swap else (a1 - a0 + 2 * over, .3, .2)), trim)
    if end:
        for a in (a0 + .1, a1 - .1):
            m.surface([[P(a + d, b0, z), P(a + d, b1, z), P(a + d, mid, z + h)] for d in (-.1, .1)], end)


def timbers(w, zone, x0, x1, y0, y1, z0, z1, c=TEAK, gap=2.3, t=.16, skip=()):
    """Half-timbering on the outside of four walls. skip: (side, from, to) spans kept clear for doors and windows."""
    m = w.pen(zone)
    for side in "SNWE":
        lo, hi = (x0, x1) if side in "SN" else (y0, y1)
        fix = {"S": y0 - t, "N": y1 + t, "W": x0 - t, "E": x1 + t}[side]
        put = lambda u, z, du, dz, tilt=0: m.box(*((u, fix, z) if side in "SN" else (fix, u, z)), *((du, .1, dz) if side in "SN" else (.1, du, dz)), c, **({"tilt_y": tilt} if side in "SN" else {"tilt_x": -tilt}))
        for z in (z0 + .08, z1 - .08):
            put((lo + hi) / 2, z, hi - lo + .4, .2)
        n = max(2, round((hi - lo) / gap))
        free = lambda u: not any(s == side and a - .1 < u < b + .1 for s, a, b in skip)
        for k in range(n + 1):
            u = lo + (hi - lo) * k / n
            if free(u):
                put(u, (z0 + z1) / 2, .2, z1 - z0)
            if k < n and all(free(u + q) for q in (.2, (hi - lo) / n / 2, (hi - lo) / n - .2)):
                d = (hi - lo) / n
                put(u + d / 2, (z0 + z1) / 2, .14, hypot(d, z1 - z0) - .3, atan2(d, z1 - z0) * (1 if k % 2 else -1))


def banner(m, x, y, z, wd=1.0, h=2.4, c=RED, c2=CREAM, face="-y", emblem=0):
    """Hanging cloth with a swallow tail and a simple charge."""
    s = FACES[face]
    u = (1, 0) if s[0] == 0 else (0, 1)
    P = lambda a, q, d=0: (x + u[0] * a + s[0] * d, y + u[1] * a + s[1] * d, z - q)
    m.rod(P(-wd / 2 - .12, 0), P(wd / 2 + .12, 0), .03, GOLD, 6)
    for a in (-wd / 2 - .12, wd / 2 + .12):
        m.ball(*P(a, 0), .06, GOLD, 7, 5)
    for sg in (-1, 1):
        m.surface([[P(0, 0, d), P(sg * wd / 2, 0, d), P(sg * wd / 2, h, d), P(0, h - .35, d)] for d in (0, .04)], c if sg < 0 or emblem % 2 else tint(c, 1.12))
    ax = "y" if s[0] == 0 else "x"
    if emblem % 3 == 0:
        m.disc(*P(0, h * .4, .05), wd * .26, .03, c2, ax, 12)
        m.disc(*P(0, h * .4, .075), wd * .14, .03, c, ax, 8)
    elif emblem % 3 == 1:
        for sg in (-1, 1):
            m.rod(P(-wd * .28 * sg, h * .24, .06), P(wd * .28 * sg, h * .58, .06), .06, c2, 4)
    else:
        for k in range(3):
            m.rod(P(-wd * .3, h * (.24 + .14 * k), .05), P(wd * .3, h * (.24 + .14 * k), .05), .05, c2, 4)


def flag(m, x, y, z, c=RED, c2=GOLD, h=2.0, size=1.2):
    m.rod((x, y, z), (x, y, z + h), .045, TEAK, 6)
    m.ball(x, y, z + h + .04, .09, GOLD, 8, 5)
    for k in range(4):
        a, b = k / 4, (k + 1) / 4
        q = lambda t: (x + .05 + size * t, y + .14 * sin(t * 5), z + h - .1 - size * .12 * t)
        (p0, p1), hh = (q(a), q(b)), lambda t: size * .62 * (1 - t * .85)
        m.quad([p0, p1, (p1[0], p1[1], p1[2] - hh(b)), (p0[0], p0[1], p0[2] - hh(a))], c if k % 2 == 0 else c2)
        m.quad([(p[0], p[1] + .012, p[2]) for p in (p0, p1)] + [(p1[0], p1[1] + .012, p1[2] - hh(b)), (p0[0], p0[1] + .012, p0[2] - hh(a))], c if k % 2 == 0 else c2)


@at_turn
def stand(w, m, wd=16.0, rows=4, c=TEAK, seat_c=NAVY, roof=None, people=0, name="Fan", act=("clap", "wave", "idle"), **look):
    """Tiered seating facing local -Y. Row 0 is at the front."""
    for k in range(rows):
        z, y = .35 + k * .42, .5 + k * .95
        m.slabs(-wd / 2, wd / 2, y - .5, y + .45, 0, z, tint(c, .9 + .05 * (k % 2)))
        m.cbox(0, y + .12, z + .4, wd - .5, .42, .1, seat_c, .02)
        for j in range(int(wd / 2) + 1):
            m.box(-wd / 2 + .4 + j * (wd - .8) / int(wd / 2), y + .12, z + .2, .08, .3, .36, INK)
        w.hard(0, y, 0, wd, .95, z)
        w.hard(0, y + .12, z, wd - .5, .42, .42)
    top, back = .35 + rows * .42, .02 + rows * .95
    m.slabs(-wd / 2, wd / 2, back, back + .12, 0, top + 1.2, seat_c)
    w.hard(0, back + .06, 0, wd, .12, top + 1.2)
    if roof:
        n = int(wd / 1.0)
        for k in range(n):
            x0, x1 = -wd / 2 + wd * k / n, -wd / 2 + wd * (k + 1) / n
            m.surface([[(x, -.6, top + 1.9 + d), (x, back + .4, top + 2.7 + d)] for d in (0, .08) for x in ((x0, x1) if d == 0 else (x1, x0))], roof if k % 2 else CREAM)
            m.box((x0 + x1) / 2, -.6, top + 1.8, wd / n, .04, .34, roof if k % 2 else CREAM)
        for x in (-wd / 2 + .1, 0, wd / 2 - .1):
            m.rod((x, -.45, 0), (x, -.45, top + 1.95), .06, TEAK, 7)
            m.rod((x, back, 0), (x, back, top + 2.7), .06, TEAK, 7)
            w.hard(x, -.45, 0, .14, .14, 3)
    r = random.Random(name)
    spots = [(k, j) for k in range(rows) for j in range(int((wd - 1) / .95))]
    r.shuffle(spots)
    for i, (k, j) in enumerate(spots[:people]):
        guest(w, f"{name}_{i}", (-wd / 2 + .9 + j * .95, .5 + k * .95 - .02, .35 + k * .42 - .09), 180, SIT, act[i % len(act)], solid=False, scale=r.choice((1, 1, .82)), **look)


def mirror(w, zone, x, y, z, turn, names, looks, lines, tick, text, title, wd=1.5, h=2.5):
    """A dressing mirror. Behind the frame is a lit alcove where the costume waits. names are hidden residents."""
    with w.place(x, y, z, turn):
        m = w.pen(zone)
        m.box(0, 1.5, h / 2, wd + .3, .1, h + .2, "8fb3bd")
        for s in (-1, 1):
            m.box(s * (wd / 2 + .1), .78, h / 2, .1, 1.5, h + .2, "a9c6cc")
            m.cbox(s * (wd / 2 + .08), 0, h / 2, .2, .16, h + .1, GOLD, .04)
            m.ball(s * (wd / 2 + .08), 0, h + .2, .13, GOLD, 9, 6)
        m.box(0, .78, .03, wd + .2, 1.5, .06, "7d9fa8")
        m.box(0, .78, h + .06, wd + .2, 1.5, .08, "a9c6cc")
        m.cbox(0, 0, .08, wd + .3, .2, .18, GOLD, .04)
        m.cbox(0, 0, h + .05, wd + .3, .2, .2, GOLD, .04)
        m.box(0, .02, h / 2, wd, .012, h, CLEAR)
        w.hard(0, .75, 0, wd + .3, 1.55, h)
        w.light(0, .35, h - .3, 1.1, 3.2, "fff0c8")
        goal(w, "dress", (0, -1.2, 1.1), text, tick, nodes=names, looks=looks, lines=lines, title=title, reach=2.0)


def costumes(w, at, turn, rows, zone=None):
    """rows: (name, kwargs for person). All but the first are hidden in the .blend too."""
    for k, (name, kw) in enumerate(rows):
        person(w, name, at, turn, talk=False, solid=False, **kw)
        if k:
            w.hidden.add(name)
    return [r[0] for r in rows]


def rack(m, x, y, z, wd=2.0, c=TEAK):
    m.cbox(x, y, z, wd, .12, .16, c, .02)


def crates(w, zone, x, y, z=0.0, n=3, seed=0):
    m, r = w.pen(zone), random.Random(seed)
    for k in range(n):
        s = r.uniform(.55, .85)
        px, py, a = x + (k % 2) * .8, y + (k // 2) * .75, r.uniform(-.2, .2)
        m.box(px, py, z + s / 2, s, s, s, TEAK, tilt_z=a)
        for q in (-1, 1):
            m.box(px, py, z + s / 2 + q * s * .42, s + .04, s + .04, s * .12, CLAY, tilt_z=a)
        w.hard(px, py, z, s, s, s)


def barrel(w, zone, x, y, z=0.0, h=.95, c=CLAY):
    m = w.pen(zone)
    m.spin(x, y, z, [(0, h * .3), (h * .5, h * .37), (h, h * .3)], c, 12)
    for q in (.14, .5, .86):
        r = h * (.37 - abs(q - .5) * .17) + .012
        m.cyl(x, y, z + h * q - .03, z + h * q + .03, r, STEEL, 12)
    w.hard(x, y, z, h * .66, h * .66, h)


def feast(m, x, y, z, wd, seed=0):
    """Dishes along a table top."""
    r = random.Random(seed)
    n = int(wd / .55)
    for k in range(n):
        px, py, q = x - wd / 2 + (k + .5) * wd / n, y + r.uniform(-.18, .18), r.randrange(5)
        m.cyl(px, py, z, z + .02, .19, GOLD, 12)
        if q == 0:
            m.oval(px, py, z + .12, .15, .11, .1, "c9763f", n=9, m=6); m.rod((px + .12, py, z + .12), (px + .24, py, z + .17), .02, CREAM, 5)
        elif q == 1:
            for j in range(5):
                m.ball(px + .08 * cos(j * 1.3), py + .08 * sin(j * 1.3), z + .07, .055, (RED, LEAF)[j % 2], 7, 5)
        elif q == 2:
            m.cyl(px, py, z + .02, z + .14, .14, "eba952", 12); m.ball(px, py, z + .16, .04, RED, 6, 4)
        elif q == 3:
            m.spin(px, py, z, [(0, .05), (.02, .02), (.1, .02), (.13, .07), (.24, .075)], GOLD, 9)
        else:
            m.spin(px, py, z + .02, [(0, .1), (.1, .13), (.16, .02)], "d9a15f", 10)
