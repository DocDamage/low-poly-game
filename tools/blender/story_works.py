"""Working-site pieces: hulls with windows, decks with holes, trusses, helicopters, cranes, hard hats.

Used by OilPlatform and AircraftGraveyard. The game side is StoryAttractions/demo/jobs.gd.
"""
from story_fair import *

FOG = "c9ced0"


def hull(m, rows, c, n=14, x=0.0):
    """Body along Y. rows: (y, half width, half height, centre z)."""
    m.surface([[(x + a * cos(t * tau / n), y, z + b * sin(t * tau / n)) for t in range(n)] for y, a, b, z in rows], c)


def skin(m, rows, n, paint, r=0.0, x=0.0):
    """Like hull, one quad at a time. paint(j, i) is a colour, or None for an opening. i = 0 starts on +X and climbs."""
    P = [[(x + (a - r) * cos(t * tau / n), y, z + (b - r) * sin(t * tau / n)) for t in range(n + 1)] for y, a, b, z in rows]
    for j in range(len(rows) - 1):
        for i in range(n):
            c = paint(j, i)
            if c:
                m.quad([P[j][i], P[j][i + 1], P[j + 1][i + 1], P[j + 1][i]], c)


def along(rows, y):
    """(half width, half height, centre z) of a hull at y."""
    for p, q in zip(rows, rows[1:]):
        if min(p[0], q[0]) <= y <= max(p[0], q[0]):
            k = (y - p[0]) / (q[0] - p[0])
            return tuple(p[i] + (q[i] - p[i]) * k for i in (1, 2, 3))
    return rows[-1][1:]


def deck(w, zone, x0, x1, y0, y1, z, t=.5, holes=(), c=SLATE, c2=None, edge=AMBER, cell=4.0, hard=True):
    """Plated floor with rectangular holes (x0, x1, y0, y1)."""
    m = w.pen(zone)

    def cells(step):
        xs, ys = {x0, x1}, {y0, y1}
        for a, b, p, q in holes:
            xs |= {v for v in (a, b) if x0 < v < x1}
            ys |= {v for v in (p, q) if y0 < v < y1}
        if step:
            for s, lo, hi in ((xs, x0, x1), (ys, y0, y1)):
                n = max(1, round((hi - lo) / step))
                s |= {lo + (hi - lo) * k / n for k in range(n)}
        xs, ys = sorted(xs), sorted(ys)
        for i in range(len(xs) - 1):
            for j in range(len(ys) - 1):
                u, v = (xs[i] + xs[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2
                if not any(a < u < b and p < v < q for a, b, p, q in holes):
                    yield i, j, xs[i], xs[i + 1], ys[j], ys[j + 1]
    for i, j, a, b, p, q in cells(cell):
        m.slabs(a, b, p, q, z - t, z, (c, tint(c, 1.04), c2 or tint(c, .96))[(i * 2 + j) % 3])
    if hard:
        for _, _, a, b, p, q in cells(0):
            w.hard((a + b) / 2, (p + q) / 2, z - t, b - a, q - p, t)
    if edge:
        for a, b, p, q in ((x0, x1, y0 - .12, y0), (x0, x1, y1, y1 + .12), (x0 - .12, x0, y0, y1), (x1, x1 + .12, y0, y1)):
            m.slabs(a, b, p, q, z - t - .25, z + .12, edge)
        for a, b, p, q in holes:
            for u0, u1, v0, v1 in ((a, b, p - .1, p), (a, b, q, q + .1), (a - .1, a, p, q), (b, b + .1, p, q)):
                m.slabs(u0, u1, v0, v1, z - t, z + .03, edge)


def rails(w, zone, pts, z, c=AMBER, gaps=(), closed=False):
    """Yellow working railing through pts. gaps: indices of the runs to leave open."""
    for k, (a, b) in enumerate(zip(pts, pts[1:] + (pts[:1] if closed else []))):
        if k in gaps:
            continue
        m = w.pen(zone)
        A, B = Vector((*a, z)), Vector((*b, z))
        L, U = (B - A).length, Vector((0, 0, 1))
        n = max(1, round(L / 2.0))
        for h, r in ((1.08, .035), (.58, .022)):
            m.rod(A + U * h, B + U * h, r, c, 5)
        ang, mid = atan2(B.y - A.y, B.x - A.x), (A + B) / 2
        m.box(mid.x, mid.y, z + .08, L, .03, .16, c, tilt_z=ang)
        for i in range(n + 1):
            p = A.lerp(B, i / n)
            m.rod(p, p + U * 1.08, .032, c, 5)
        w.col.box(mid.x, mid.y, z + .55, L, .08, 1.1, INK, tilt_z=ang)


def grate_stairs(w, zone, x, y, z, rise, run, wd, turn=0.0, c=COAL, rail=AMBER, on=(1, 1)):
    stairs(w, zone, x, y, z, rise, run, wd, turn, c=c, side=STEEL, rail=rail, rails=on)


def truss(m, a, b, r0, r1, n, c=CREAM, t=.14, up=None):
    """Square lattice mast from a to b. r0, r1 are the half widths of its ends."""
    A, B = Vector(a), Vector(b)
    d = (B - A).normalized()
    u = d.cross(Vector(up) if up else (Vector((1, 0, 0)) if abs(d.z) > .7 else Vector((0, 0, 1)))).normalized()
    v = d.cross(u)
    ring = lambda k: [A.lerp(B, k) + (u * i + v * j) * (r0 + (r1 - r0) * k) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    rows = [ring(k / n) for k in range(n + 1)]
    for k, (p, q) in enumerate(zip(rows, rows[1:])):
        for i in range(4):
            m.rod(p[i], q[i], t, c, 5)
            m.rod(p[i], p[(i + 1) % 4], t * .6, c, 4)
            m.rod(p[i], q[(i + 1) % 4], t * .5, c, 4) if k % 2 else m.rod(p[(i + 1) % 4], q[i], t * .5, c, 4)
    for i in range(4):
        m.rod(rows[-1][i], rows[-1][(i + 1) % 4], t * .6, c, 4)


def pipe(m, pts, r=.16, c=STEEL, n=8, collar=GOLD):
    m.strand([(*p, r) for p in pts], c, n)
    for p in pts[1:-1]:
        m.ball(*p, r * 1.12, c, 8, 5)
    for a, b in zip(pts, pts[1:]):
        A, B = Vector(a), Vector(b)
        if collar and (B - A).length > 1.6:
            d = (B - A).normalized() * .07
            for k in (.12, .88):
                p = A.lerp(B, k)
                m.rod(p - d, p + d, r * 1.4, collar, n)


def valve(w, zone, name, x, y, z, face=(0, -1), r=.32, c=RED):
    """Hand wheel as a node that turns about its own axle. Returns the node name."""
    p = Pen()
    p.ring(0, 0, 0, r, .035, c, "y", 14)
    for k in range(4):
        p.rod((0, 0, 0), (r * cos(k * pi / 2), 0, r * sin(k * pi / 2)), .022, c, 4)
    p.disc(0, 0, 0, .07, .1, GOLD, "y", 8)
    w.pen(zone).rod((x, y, z), (x - face[0] * .4, y - face[1] * .4, z), .05, STEEL, 7)
    w.node(name, p, (x, y, z), atan2(face[0], -face[1]) * 180 / pi)
    return name


def container(m, x, y, z, c, wd=2.4, ln=6.0, h=2.5, along="x"):
    a, b = (ln, wd) if along == "x" else (wd, ln)
    m.box(x, y, z + h / 2, a - .1, b - .1, h - .1, c)
    n = int(ln / .42)
    for k in range(n):
        q = -ln / 2 + (k + .5) * ln / n
        for s in (-1, 1):
            m.box(*((x + q, y + s * wd / 2) if along == "x" else (x + s * wd / 2, y + q)), z + h / 2, *((.2, .06) if along == "x" else (.06, .2)), h - .34, tint(c, 1.1))
    for i in (-1, 1):
        for j in (-1, 1):
            m.box(x + i * (a / 2 - .06), y + j * (b / 2 - .06), z + h / 2, .14, .14, h, tint(c, .86))
            m.box(x + i * (a / 2 - .08), y + j * (b / 2 - .08), z + h + .03, .22, .22, .08, GOLD)


def hardhat(c=AMBER, lamp=False):
    def put(h):
        h.lathe([(.19, .325, .335), (.3, .325, .335), (.42, .27, .28), (.5, .14, .15), (.53, .02, .02)], c, 14)
        h.lathe([(.19, .36, .42, .04), (.215, .355, .415, .04)], tint(c, .92), 14)
        h.box(0, 0, .45, .06, .5, .12, tint(c, 1.1))
        if lamp:
            h.ball(0, .35, .32, .05, LAMP, 7, 5)
    return put


def goggles(c=TEAK):
    """Leather flying helmet and goggles."""
    def put(h):
        h.lathe([(-.08, .3, .27, -.05), (.1, .335, .31, -.03), (.32, .32, .31), (.46, .17, .17), (.5, .02, .02)], c, 14)
        for s in (-1, 1):
            h.disc(s * .11, .3, .3, .085, .06, GOLD, "y", 10)
            h.disc(s * .11, .335, .3, .065, .03, "s:3d6f86", "y", 10)
    return put


HIVIS = dict(Coat="df9030", sash="f4eee1", Pants="344662", Shoe=2)


def crew(w, name, at, turn, pose=STAND, act="idle", hat=AMBER, **look):
    """A background worker in orange with a hard hat."""
    guest(w, name, at, turn, pose, act, crest=hardhat(hat), **{**HIVIS, **look})


def heli(w, name, x, y, z, turn=0.0, c=RED, c2=CREAM, pilot=None, words="", hide=False, scale=1.0):
    """Helicopter standing on its skids at z. Its rotors are children: <name>_Rotor (about y), <name>_Tail (about x)."""
    m = Pen()
    body = [(-2.0, .35, .5, 1.75), (-1.4, 1.0, .95, 1.55), (-.2, 1.25, 1.12, 1.5), (1.2, 1.22, 1.08, 1.45), (2.2, .95, .85, 1.3), (2.75, .5, .45, 1.12), (2.95, .08, .08, 1.05)]

    def paint(j, i):
        if j in (3, 4) and i in (1, 2, 3, 4, 5, 6):
            return CLEAR
        if j in (1, 2) and i in (1, 6):
            return CLEAR
        return c2 if i in (0, 7, 8, 15) else (tint(c, .92) if i > 8 else c)
    skin(m, body, 16, paint)
    hull(m, [(-1.5, .45, .5, 1.9), (-4.8, .2, .24, 2.15), (-6.6, .13, .16, 2.3)], c, 10)
    for j in (2, 4):
        a, b, q = along(body, (-.2, 2.2)[j == 4])
        m.surface([[(a * cos(t * pi / 6) * k, (-.2, 2.2)[j == 4] + d, q + b * sin(t * pi / 6) * k) for t in range(7)] for k, d in ((1.02, -.04), (1.02, .04))], c, closed=False)
    m.box(0, -6.4, 3.0, .12, .9, 1.5, c2, tilt_x=-.35)
    m.box(0, -5.6, 2.3, 2.2, .5, .08, c2)
    m.cbox(0, -.5, 2.75, 1.1, 2.4, .55, c, .16)
    m.cyl(0, -.2, 2.9, 3.35, .11, INK, 8)
    m.slabs(-1.0, 1.0, -1.2, 1.6, .58, .66, INK)
    for s in (-1, 1):
        m.strand([(s * 1.15, -1.7, .1, .05), (s * 1.15, 1.7, .1, .05), (s * 1.15, 2.2, .35, .05)], STEEL, 6)
        for q in (-.9, 1.0):
            m.rod((s * 1.15, q, .1), (s * .7, q, .75), .045, STEEL, 6)
        m.cbox(s * .45, 1.25, .95, .5, .5, .55, NAVY, .05)
        m.cbox(s * .45, -.45, .95, .5, .5, .55, NAVY, .05)
        m.box(s * 1.24, -.3, 1.95, .05, 1.3, .06, GOLD)
    m.cbox(0, 1.95, 1.0, 1.3, .3, .7, INK, .05)
    m.ball(0, 2.7, .75, .12, LAMP, 8, 5)
    if words:
        for s, f in ((-1, "-x"), (1, "+x")):
            m.text(words, s * .33, -3.0, 2.1, .34, c2, f, fit=2.6)
    w.node(name, m, (x, y, z), turn, hide=hide)
    r = Pen()
    r.cyl(0, 0, -.06, .1, .2, INK, 10)
    for k in range(4):
        a = k * pi / 2
        r.surface([[(u * cos(a) - v * sin(a), u * sin(a) + v * cos(a), d) for v in (-.16, .16)] + [(u * cos(a) - v * sin(a), u * sin(a) + v * cos(a), d + .035) for v in (.16, -.16)] for u, d in ((.15, .02), (4.9, -.06))], INK if k % 2 else COAL)
    w.node(name + "_Rotor", r, (0, -.2, 3.38), parent=name)
    r = Pen()
    for k in range(2):
        r.box(0, 0, 0, .04, 1.5, .13, INK, tilt_x=k * pi / 2)
    w.node(name + "_Tail", r, (.2, -6.5, 2.9), parent=name)
    if pilot:
        who, look = pilot
        with w.place(x, y, z, turn):
            person(w, who, (.45, 1.2, .62), 0, SIT, "still", talk=False, solid=False, scale=.92, **look)
        w.lay["info"].setdefault("attach", []).append([who, name])
        if hide:
            w.hidden.add(who)
    return [[name + "_Rotor", "y", 26.0], [name + "_Tail", "x", 31.0]]


def jib(w, zone, name, x, y, z, ln, c=AMBER, cab=RED, r=1.0, turn=0.0, hook=GOLD):
    """Slewing crane top. The boom rests level along +Y from (x, y, z). Returns the fields a crane control needs."""
    p = Pen()
    p.cyl(0, 0, -.9, -.2, 1.9 * r, NAVY, 16)
    p.cbox(0, -1.8 * r, .9, 3.0 * r, 4.2 * r, 2.2, cab, .12)
    p.cbox(1.9 * r, .6 * r, 1.2, 1.3 * r, 1.8 * r, 2.0, CREAM, .08)
    p.box(1.9 * r, 1.53 * r, 1.4, 1.1 * r, .05, 1.2, "s:3d6f86")
    p.cbox(0, -4.2 * r, 1.0, 2.8 * r, 1.0, 2.0, COAL, .08)
    for s in (-1, 1):
        p.rod((s * .9 * r, 0, .2), (0, -2.4 * r, 5.4 * r), .14, c, 6)
    w.node(name, p, (x, y, z), turn)
    b = Pen()
    truss(b, (0, 0, 0), (0, ln, 0), .62 * r, .3 * r, max(6, int(ln / 2.4)), c, .07 * r + .02)
    b.disc(0, ln, 0, .42 * r, .3, INK, "x", 12)
    w.node(name + "_Boom", b, (0, 0, 0), parent=name)
    h = Pen()
    h.cbox(0, 0, .55, .5, .34, .7, cab, .06)
    h.strand([(0, 0, .2, .07), (.16, 0, .02, .07), (.1, 0, -.14, .06), (-.08, 0, -.12, .04)], hook, 7)
    w.node(name + "_Hook", h, (x, y + ln * .55, z - 6))
    return dict(node=name, boom=name + "_Boom", hook=name + "_Hook", base=[x, y, z], jib=ln)


def flames(n=9, s=1.0):
    """A fire as one node, its foot at the origin."""
    f = Pen()
    r = random.Random(n)
    for k in range(n):
        a, d = k * 2.4, s * .85 * ((k + .3) / n) ** .5
        h = s * r.uniform(1.3, 2.6) * (1.15 - d / s * .5)
        f.spin(d * cos(a), d * sin(a), 0, [(0, .14 * s), (h * .3, .3 * s), (h * .65, .16 * s), (h, .005)], ("g:ff9a3c", "g:ffd24a", "g:ff7a1f")[k % 3], 6)
    return f


def console(w, zone, x, y, z, turn, wd=2.4, c=NAVY, lit=("g:ff6a4a", "g:8fe9d2", "g:ffd98a"), seed=0):
    """Sloping control desk. Work it from local -Y."""
    with w.place(x, y, z, turn):
        m, r = w.pen(zone), random.Random(seed)
        m.surface([[(s * wd / 2, -.35, 0), (s * wd / 2, -.35, .8), (s * wd / 2, .3, 1.12), (s * wd / 2, .3, 0)] for s in (-1, 1)], c)
        slope = atan2(.32, .65)
        for k in range(int(wd / .16)):
            for j in range(3):
                q = r.random()
                px, py = -wd / 2 + .12 + k * .16, -.22 + j * .19
                pz = .83 + (py + .35) * .49
                if q < .5:
                    m.ball(px, py, pz, .034, lit[r.randrange(3)], 6, 4)
                elif q < .75:
                    m.box(px, py, pz, .09, .1, .03, CREAM, tilt_x=slope)
                else:
                    m.rod((px, py, pz), (px, py, pz + .1), .012, CHROME, 5)
        m.box(0, -.37, .8, wd + .06, .06, .05, GOLD)
        w.hard(0, 0, 0, wd, .7, 1.05)


def monitor_wall(m, x, y, z, wd, h, cols, rows, seed=0, face="-y"):
    r = random.Random(seed)
    s = FACES[face]
    dims = lambda a, d: (a, d) if s[0] == 0 else (d, a)
    for i in range(cols):
        for j in range(rows):
            u, v = -wd / 2 + (i + .5) * wd / cols, z - h / 2 + (j + .5) * h / rows
            px, py = (x + u, y) if s[0] == 0 else (x, y + u)
            a, b = wd / cols - .08, h / rows - .08
            m.box(px, py, v, *dims(a, .1), b, INK)
            m.box(px + s[0] * .055, py + s[1] * .055, v, *dims(a - .1, .02), b - .1, ("g:1f5f6f", "g:274b63", "g:2f6b57")[r.randrange(3)])
            for k in range(5):
                q = -a * .38 + k * a * .19
                e = (px + q, py + s[1] * .07) if s[0] == 0 else (px + s[0] * .07, py + q)
                hh = b * r.uniform(.12, .6)
                m.box(*e, v - b * .36 + hh / 2, *dims(a * .1, .01), hh, (SCREEN, WARM, "g:8fe9d2")[r.randrange(3)])
