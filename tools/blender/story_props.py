"""Furniture, fittings, planting and hand props for story_kit.py, in the story-mode room style.

Most pieces are fn(w, zone, x, y, z, turn, ...) with their back on local +Y and their front on local -Y.
Pieces that can be used register their own interaction.
"""
from story_kit import *


def at_turn(fn):
    """fn(w, m, ...) draws at the origin. The wrapper takes zone, x, y, z, turn and places it."""
    def run(w, zone, x, y, z=0.0, turn=0.0, *a, **k):
        with w.place(x, y, z, turn):
            return fn(w, w.pen(zone), *a, **k)
    run.__name__, run.__doc__ = fn.__name__, fn.__doc__
    return run


def seat(w, x, y, z, words="Sit down", turn=180.0, reach=1.5):
    w.thing("seat", (x, y, z), words, turn=turn, reach=reach)


@at_turn
def sofa(w, m, wd=2.2, c=NAVY, pillow=AMBER, sit=True):
    m.cbox(0, 0, .28, wd, .92, .28, c, .06)
    n = max(1, round(wd / .95))
    for k in range(n):
        m.cbox(-wd / 2 + .12 + (k + .5) * (wd - .24) / n, -.08, .48, (wd - .3) / n, .72, .18, tint(c, 1.08), .05)
    m.cbox(0, .37, .66, wd, .24, .62, c, .07)
    for s in (-1, 1):
        m.cbox(s * (wd / 2 - .08), 0, .47, .2, .94, .42, c, .06)
        if pillow and wd > 1.4:
            m.cbox(s * (wd / 2 - .36), .16, .72, .4, .18, .36, pillow, .07)
        for y in (-.38, .38):
            m.cyl(s * (wd / 2 - .12), y, 0, .15, .035, TEAK, 6)
    w.hard(0, .05, 0, wd, .95, .55)
    w.hard(0, .37, 0, wd, .24, .95)
    if sit:
        seat(w, 0, -.1, .58, reach=1.7)


def armchair(w, zone, x, y, z=0.0, turn=0.0, c=BRICK, sit=True):
    sofa(w, zone, x, y, z, turn, 1.1, c, None, sit)


@at_turn
def chair(w, m, c=NAVY, frame=TEAK, sit=True):
    for x in (-.2, .2):
        m.box(x, -.2, .22, .05, .05, .44, frame)
        m.box(x, .21, .46, .05, .05, .92, frame)
    m.cbox(0, 0, .47, .48, .48, .07, c, .025)
    m.cbox(0, .22, .84, .46, .06, .46, c, .025)
    if sit:
        seat(w, 0, 0, .52, reach=1.1)


@at_turn
def table(w, m, wd=2.0, d=1.0, c=TEAK, leg=NAVY, h=.76, cloth=None):
    m.cbox(0, 0, h - .04, wd, d, .09, cloth or c, .03)
    if cloth:
        m.box(0, 0, h - .2, wd - .02, d - .02, .3, cloth)
    for x in (-1, 1):
        for y in (-1, 1):
            m.box(x * (wd / 2 - .1), y * (d / 2 - .1), h / 2 - .04, .09, .09, h - .06, leg)
    w.hard(0, 0, 0, wd, d, h)


@at_turn
def round_table(w, m, r=.6, c=TEAK, h=.75, cloth=None):
    m.cyl(0, 0, 0, .05, r * .55, NAVY, 12)
    m.cyl(0, 0, .05, h - .05, .05, GOLD, 8)
    m.cyl(0, 0, h - .06, h, r, cloth or c, 18)
    if cloth:
        m.lathe([(h - .3, r * 1.04, r * 1.04), (h - .005, r * 1.005, r * 1.005)], cloth, 18)
    w.hard(0, 0, 0, r * 1.5, r * 1.5, h)


@at_turn
def counter(w, m, wd=4.0, d=.8, c=NAVY, slat=TEAK, top=TEAK, glow=True, h=1.08, stools=0, stool=RED):
    """Slatted bar or reception front with a lit edge and brass rail. Customers stand on local -Y."""
    m.box(0, 0, h / 2, wd, d, h, c)
    n = int(wd / .2)
    for k in range(n):
        m.box(-wd / 2 + (k + .5) * wd / n, -d / 2 - .02, h * .52, .12, .05, h * .78, slat)
    m.cbox(0, -.05, h + .05, wd + .24, d + .22, .1, top, .03)
    if glow:
        m.box(0, -d / 2 - .06, h - .06, wd - .1, .03, .035, WARM)
    m.rod((-wd / 2, -d / 2 - .22, .17), (wd / 2, -d / 2 - .22, .17), .03, GOLD, 7)
    for x in (-wd / 2 + .1, 0, wd / 2 - .1):
        m.rod((x, -d / 2 - .22, .17), (x, -d / 2, .17), .02, GOLD, 5)
    w.hard(0, 0, 0, wd + .1, d + .1, h + .1)
    for k in range(stools):
        x = -wd / 2 + (k + .5) * wd / stools
        barstool(m, x, -d / 2 - .62, 0, stool)
        seat(w, x, -d / 2 - .62, .78, "Take a stool", 0.0, 1.0)


def barstool(m, x, y, z, c=RED):
    m.cyl(x, y, z, z + .04, .2, INK, 12)
    m.cyl(x, y, z + .04, z + .68, .035, CHROME, 8)
    m.cyl(x, y, z + .68, z + .76, .19, c, 14)


@at_turn
def bottles(w, m, wd=3.0, rows=3, d=.3):
    """Back-bar shelves."""
    r = random.Random(int(wd * 10))
    m.box(0, d / 2, rows * .24 + .06, wd, .06, rows * .48 + .1, CLAY)
    for j in range(rows):
        z = j * .48
        m.box(0, 0, z, wd, d, .05, TEAK)
        n = int(wd / .19)
        for k in range(n):
            h = r.uniform(.15, .21)
            m.spin(-wd / 2 + (k + .5) * wd / n, -.02, z + .025, [(0, .05), (h, .05), (h + .05, .018), (h + .12, .018)], r.choice(["s:447873", "s:bd3f2d", "s:daa445", "s:426634", "s:81513c", "s:cfe9ef"]), 7)


@at_turn
def bed(w, m, wd=2.0, c=NAVY, throw=AMBER, lie=True):
    m.cbox(0, 0, .22, wd, 2.2, .24, TEAK, .04)
    m.cbox(0, -.02, .45, wd - .08, 2.1, .28, WHITE, .08)
    m.cbox(0, -.38, .5, wd, 1.35, .24, c, .07)
    m.cbox(0, -.75, .53, wd + .02, .42, .22, throw, .06)
    m.cbox(0, 1.12, .72, wd + .16, .14, 1.2, TEAK, .05)
    for k in range(3):
        m.cbox((k - 1) * (wd / 3), 1.03, .9, wd / 3 - .06, .08, .62, c, .03)
    for s in (-1, 1):
        m.cbox(s * wd * .24, .72, .66, wd * .4, .42, .17, CREAM, .07)
    w.hard(0, 0, 0, wd, 2.2, .55)
    w.hard(0, 1.12, 0, wd, .14, 1.3)
    if lie:
        seat(w, 0, -.2, .72, "Try the bed", reach=2.0)


def lampshade(m, x, y, z, s=1.0, c=LAMP):
    m.spin(x, y, z, [(0, .1 * s), (.03 * s, .1 * s), (.05 * s, .025 * s), (.28 * s, .025 * s)], GOLD, 10)
    m.lathe([(z + .24 * s, .17 * s, .17 * s, y, x), (z + .46 * s, .1 * s, .1 * s, y, x)], c, 12)


@at_turn
def nightstand(w, m, lit=True):
    m.cbox(0, 0, .28, .5, .44, .52, TEAK, .03)
    for z in (.18, .38):
        m.box(0, -.225, z, .42, .02, .16, CLAY)
        m.ball(0, -.25, z, .022, GOLD, 6, 4)
    if lit:
        lampshade(m, 0, 0, .54)
    w.hard(0, 0, 0, .5, .44, .55)


def floor_lamp(w, zone, x, y, z=0.0, energy=.8):
    m = w.pen(zone)
    m.cyl(x, y, z, z + .04, .18, INK, 12)
    m.cyl(x, y, z, z + 1.5, .022, GOLD, 6)
    m.lathe([(z + 1.42, .24, .24, y, x), (z + 1.75, .15, .15, y, x)], LAMP, 12)
    w.light(x, y, z + 1.55, energy, 5)


def pendant(w, zone, x, y, z, drop=1.0, energy=1.4, reach=9, c=NAVY, size=.42):
    """Navy cone pendant from the story dining rooms. z is the ceiling."""
    m, b = w.pen(zone), z - drop
    m.rod((x, y, b + .3), (x, y, z), .02, INK, 5)
    m.cyl(x, y, z - .05, z, .09, INK, 10)
    m.lathe([(b, size, size, y, x), (b + .2, size * .55, size * .55, y, x), (b + .34, .07, .07, y, x)], c, 14)
    m.cyl(x, y, b - .03, b, size * .88, WARM, 14)
    w.light(x, y, b - .25, energy, reach)


def brass_lamp(w, zone, x, y, z, energy=1.6, reach=10, drop=0.0):
    """Flat brass lamp from the Quad halls."""
    m = w.pen(zone)
    z2 = z - drop
    if drop:
        m.rod((x, y, z2), (x, y, z), .025, GOLD, 6)
    m.cyl(x, y, z2 - .22, z2, .06, GOLD, 8)
    m.lathe([(z2 - .3, .62, .62, y, x), (z2 - .22, .5, .5, y, x)], GOLD, 18)
    m.cyl(x, y, z2 - .33, z2 - .29, .52, LAMP, 18)
    w.light(x, y, z2 - .6, energy, reach)


def chandelier(w, zone, x, y, z, r=1.2, drop=2.0, energy=2.6, reach=14):
    m, b = w.pen(zone), z - drop
    m.rod((x, y, b), (x, y, z), .03, GOLD, 6)
    for rr, q, n in ((r, b, 12), (r * .6, b + .45, 8)):
        m.ring(x, y, q, rr, .035, GOLD, n=24)
        for k in range(n):
            a = k * tau / n
            px, py = x + rr * cos(a), y + rr * sin(a)
            m.cyl(px, py, q, q + .14, .03, CREAM, 6)
            m.ball(px, py, q + .2, .06, LAMP, 7, 5)
            m.spin(px, py, q - .24, [(0, .004), (.1, .035), (.2, .004)], "s:cfe9ef", 6)
        for k in range(4):
            a = k * tau / 4
            m.rod((x + rr * cos(a), y + rr * sin(a), q), (x, y, q + .6), .018, GOLD, 5)
    w.light(x, y, b - .2, energy, reach)


@at_turn
def bookcase(w, m, wd=2.0, h=2.4, d=.36, c=TEAK, solid=True):
    r = random.Random(int(wd * 100))
    m.box(0, d / 2 - .02, h / 2, wd, .04, h, CLAY)
    for s in (-1, 1):
        m.box(s * (wd / 2 - .03), 0, h / 2, .06, d, h, c)
    n = int(h / .42)
    for k in range(n + 1):
        m.box(0, 0, .04 + k * (h - .08) / n, wd, d, .05, c)
    for k in range(n):
        x, z = -wd / 2 + .08, .065 + k * (h - .08) / n
        while x < wd / 2 - .14:
            t, hh = r.uniform(.05, .09), r.uniform(.22, .31)
            if r.random() < .08:
                m.ball(x + .08, 0, z + .085, .085, r.choice([GOLD, TEAL, RED]), 8, 5)
                x += .2
                continue
            m.box(x + t / 2, -.03, z + hh / 2, t - .006, d * .62, hh, r.choice([RED, NAVY, TEAL, AMBER, CREAM, MOSS, BRICK, SLATE, OLIVE]))
            x += t
    if solid:
        w.hard(0, 0, 0, wd, d, h)


@at_turn
def picture(w, m, wd=1.2, h=.9, seed=1, frame=GOLD):
    """Framed low-poly painting, centred on its height."""
    r = random.Random(seed)
    m.cbox(0, 0, 0, wd, .07, h, frame, .02)
    a, b, F = wd / 2 - .07, h / 2 - .07, -.04
    sky, land, pop = r.choice([("8fb8c4", "447873", "eba952"), ("e7a95d", "935348", "fff4da"), ("1a3958", "536663", "fff0c8"), ("c9dce0", "71813a", "bd3f2d")])
    m.box(0, F, 0, 2 * a, .012, 2 * b, sky)
    if seed % 4 == 3:                                      # portrait
        m.box(0, F - .012, b * .42, b * .74, .012, b * .5, pop)
        m.disc(0, F - .02, b * .2, b * .34, .01, r.choice(SKINS), n=12)
        m.box(0, F - .016, -b * .58, a * 1.0, .012, b * .84, land)
        for s in (-1, 1):
            m.disc(s * b * .13, F - .03, b * .22, b * .045, .01, INK, n=8)
    else:
        m.disc(a * r.uniform(-.6, .6), F - .004, b * .5, b * .2, .012, pop, n=12)
        for k in range(3):
            n, y = 6, -b + (3 - k) * b * .28
            pts = [(-a, F - .012 * (k + 1), -b)] + [(-a + 2 * a * i / n, F - .012 * (k + 1), y + r.uniform(0, b * .4)) for i in range(n + 1)] + [(a, F - .012 * (k + 1), -b)]
            m.quad(pts, tint(land, 1.15 - .14 * k))


@at_turn
def rug(w, m, wd=3.0, d=2.0, c=BRICK, c2=CREAM, c3=NAVY):
    for k, (q, col) in enumerate(((0, c), (.14, c2), (.2, c), (.5, c3), (.56, c))):
        if wd / 2 - q > .1 and d / 2 - q > .1:
            m.box(0, 0, .008 + k * .004, wd - 2 * q, d - 2 * q, .012, col)
    n = int(d / .14)
    for k in range(n):
        for s in (-1, 1):
            m.box(s * (wd / 2 + .05), -d / 2 + (k + .5) * d / n, .006, .1, .04, .01, c2)


def plant(w, zone, x, y, z=0.0, h=1.5, pot=CREAM, seed=0):
    m = w.pen(zone)
    m.spin(x, y, z, [(0, .2), (.34, .27), (.38, .3), (.42, .3)], pot, 12)
    m.cyl(x, y, z + .38, z + .425, .25, MOSS, 10)
    for k in range(10):
        a = k * 2.4 + seed
        r, t = .16 + .05 * (k % 3), h * (.62 + .1 * (k % 4))
        b = Vector((x, y, z + .4))
        mid = b + Vector((r * cos(a) * 1.3, r * sin(a) * 1.3, t * .62))
        tip = b + Vector((r * cos(a) * 3.2, r * sin(a) * 3.2, t * .82))
        sd = Vector((-sin(a), cos(a), 0)) * .13
        for tri in ((b, mid + sd, tip), (b, tip, mid - sd)):
            m.quad(tri, (OLIVE, LEAF, HEDGE)[k % 3])
    w.hard(x, y, z, .5, .5, 1.0)


@at_turn
def fireplace(w, m, name="Fire"):
    m.slabs(-1.3, 1.3, -.1, .35, 0, 1.35, CREAM)
    m.slabs(-.75, .75, -.14, .2, 0, .95, SEAL)
    for s in (-1, 1):
        column(m, s * 1.05, -.22, 0, 1.28, .11, CREAM, 10)
    m.cbox(0, -.1, 1.38, 3.0, .7, .16, TEAK, .03)
    m.slabs(-1.45, 1.45, -.75, -.1, 0, .06, STONE)
    for k in range(3):
        m.rod((-.45, -.3 + k * .07, .12 + .05 * (k % 2)), (.45, -.27 + k * .06, .14 + .06 * (k % 2)), .06, CLAY, 7)
    f = Pen()
    for k in range(7):
        h = .3 + .22 * (1 - abs(k - 3) / 3)
        f.spin((k - 3) * .14, 0, 0, [(0, .05), (h * .35, .1), (h, .005)], ("g:ff9a3c", "g:ffd24a", "g:ff7a1f")[k % 3], 6)
    w.node(name, f, (0, -.26, .2))
    w.hard(0, .1, 0, 2.6, .55, 1.5)
    w.light(0, -.8, .6, 1.2, 6, "ffae5c", node=name)
    w.thing("toggle", (0, -.6, .9), "Light the fire", off="Put out the fire", show=[name], on=True, sound="whoosh")


@at_turn
def piano(w, m):
    """Grand piano, keys on local -Y."""
    body = [(-.78, -.55), (.78, -.55), (.78, .3), (.55, .85), (.2, 1.15), (-.2, 1.5), (-.55, 1.55), (-.78, 1.3)]
    m.surface([[(x, y, z) for x, y in body] for z in (.62, .95)], "s:221d28")
    m.surface([[(x * .97, y * .97, z) for x, y in body] for z in (.95, .958)], "m:daa445")
    c, s = cos(radians(38)), sin(radians(38))
    lid = [(-.78, -.15), (.78, -.15)] + body[2:]
    m.surface([[(-.78 + (x + .78) * c - q * s, y, .97 + (x + .78) * s + q * c) for x, y in lid] for q in (0, .035)], "s:221d28")
    m.rod((.45, .3, .96), (.36, .3, 1.84), .015, GOLD, 5)
    m.box(0, -.72, .74, 1.5, .34, .07, "s:221d28")
    for k in range(21):
        m.box(-.7 + k * .07, -.74, .785, .064, .26, .02, CREAM)
        if k % 7 not in (2, 6):
            m.box(-.665 + k * .07, -.69, .8, .035, .16, .03, INK)
    m.box(0, -.5, 1.1, .9, .03, .3, "s:221d28")
    m.box(0, -.525, 1.1, .5, .01, .24, CREAM)
    for x, y in ((-.62, -.35), (.62, -.35), (-.4, 1.2)):
        m.cyl(x, y, 0, .62, .05, "s:221d28", 8)
    m.cbox(0, -1.25, .5, .9, .36, .1, BRICK, .03)
    for x in (-.36, .36):
        m.box(x, -1.25, .23, .06, .28, .45, "s:221d28")
    w.hard(0, .4, 0, 1.56, 2.2, 1.0)
    w.thing("piano", (0, -1.2, 1.0), "Play the piano", reach=1.8)


@at_turn
def screen(w, m, wd=2.0, name="TV", cabinet=True):
    """Television on a low cabinet, or hung with cabinet=False."""
    h = wd * .56
    z = .75 + h / 2 if cabinet else 0
    if cabinet:
        m.cbox(0, .08, .3, wd + .5, .46, .5, TEAK, .04)
        m.box(0, .08, .62, .5, .24, .14, INK)
        w.hard(0, .08, 0, wd + .5, .46, .6)
    m.cbox(0, .02, z, wd, .08, h, "s:221d28", .02)
    s = Pen()
    s.box(0, 0, 0, wd - .1, .01, h - .1, SCREEN)
    for k in range(5):
        s.box(-wd * .34 + k * wd * .17, -.008, -h * .1 + .05 * (k % 3), .12, .006, h * (.2 + .09 * ((k * 3) % 4)), ("g:eba952", "g:bd3f2d", "g:fff0c8")[k % 3])
    w.node(name, s, (0, -.028, z), hide=True)
    w.light(0, -.8, z, .7, 4, "7fe3ee", node=name)
    w.thing("toggle", (0, -.2, z), "Turn on the screen", off="Turn off the screen", show=[name], sound="click", reach=2.6)


@at_turn
def kitchen(w, m, wd=5.0, c=NAVY, top=CREAM, sink=True, stove=True, name="Kitchen", cups=True):
    """Run of units with wall cupboards, a working stove and tap."""
    m.box(0, .02, .46, wd, .6, .84, c)
    m.cbox(0, -.01, .92, wd + .04, .68, .07, top, .02)
    n = max(2, round(wd / .62))
    for k in range(n):
        x = -wd / 2 + (k + .5) * wd / n
        m.box(x, -.29, .5, wd / n - .05, .03, .7, tint(c, 1.12))
        m.rod((x - .12, -.33, .78), (x + .12, -.33, .78), .012, GOLD, 5)
    if cups:
        m.box(0, .31, 1.2, wd, .03, .5, PALE)
    if stove:
        x = -wd * .22
        m.box(x, -.31, .46, .8, .05, .72, "s:393f49")
        m.box(x, -.34, .42, .6, .02, .36, "s:221d28")
        for i in (-1, 1):
            for j in (-1, 1):
                m.cyl(x + i * .19, j * .15, .95, .975, .11, INK, 12)
        m.spin(x - .19, .15, .975, [(0, .14), (.2, .15), (.205, .16)], "m:b86c43", 14)
        f = Pen()
        for i in range(8):
            f.spin(.09 * cos(i * tau / 8), .09 * sin(i * tau / 8), 0, [(0, .012), (.05, .002)], "g:66c8ff", 5)
        w.node(name + "_Flame", f, (x + .19, -.15, .975), hide=True)
        m.lathe([(1.75, .5, .32, .05, x), (2.1, .2, .16, .12, x), (2.9, .16, .13, .14, x)], GOLD, 12)
        w.thing("toggle", (x, -.4, 1.0), "Light the stove", off="Turn off the stove", show=[name + "_Flame"], sound="whoosh", reach=1.6)
    if sink:
        x = wd * .22
        m.box(x, -.02, .957, .72, .46, .012, STEEL)
        m.box(x, -.02, .964, .6, .36, .01, COAL)
        m.strand([(x, .22, .95, .022), (x, .22, 1.22, .022), (x, .12, 1.3, .022), (x, .02, 1.24, .022)], GOLD, 7)
        p = Pen()
        p.cyl(0, 0, 0, .27, .014, "s:cfe9ef", 7)
        w.node(name + "_Tap", p, (x, .02, .965), hide=True)
        w.thing("toggle", (x, -.4, 1.1), "Run the tap", off="Turn off the tap", show=[name + "_Tap"], sound="water", reach=1.4)
    for s in (-1, 1) if cups else ():
        x = s * wd * .37
        if stove and s < 0:
            x = -wd * .42
        wide = wd * (.14 if stove and s < 0 else .24)
        m.box(x, .16, 2.0, wide, .34, .7, c)
        m.box(x, -.02, 2.0, wide - .06, .02, .62, tint(c, 1.12))
    w.hard(0, 0, 0, wd, .7, 1.0)


@at_turn
def fridge(w, m, name="Fridge", c="ede3c8"):
    m.cbox(0, .02, 1.0, .85, .7, 2.0, c, .04)
    m.box(0, -.335, 1.05, .74, .02, 1.75, "e9f4f6")
    for k in range(4):
        m.box(0, -.35, .42 + k * .42, .72, .03, .025, STEEL)
        for j in range(5):
            m.cyl(-.28 + j * .14, -.345, .435 + k * .42, .595 + k * .42 + .05 * (j % 2), .045, (RED, AMBER, TEAL, OLIVE, CREAM)[(j + k) % 5], 7)
    d = Pen()
    d.cbox(.41, -.04, 0, .82, .1, 1.9, c, .03)
    d.rod((.74, -.13, -.1), (.74, -.13, .5), .02, GOLD, 6)
    w.node(name, d, (-.41, -.4, 1.02))
    w.hard(0, 0, 0, .85, .72, 2.0)
    w.thing("door", (0, -.5, 1.1), "fridge", nodes=[name], swing=[-110], reach=1.6, soft=True)


@at_turn
def bath(w, m, name="Bath"):
    """Claw-foot tub along X."""
    m.lathe([(z + .16, a, b) for z, a, b in [(-.05, .62, .28), (.05, .76, .36), (.5, .86, .42), (.54, .9, .46), (.54, .82, .38), (.14, .7, .3)]], WHITE, 18)
    for x in (-.5, .5):
        for y in (-.22, .22):
            m.ball(x, y, .09, .08, GOLD, 7, 5)
    m.strand([(.7, .5, 0, .025), (.7, .5, .95, .025), (.62, .3, 1.02, .025), (.58, .2, .95, .025)], GOLD, 7)
    p = Pen()
    p.lathe([(0, .74, .33), (.04, .76, .34)], "s:9fd6dc", 18)
    for k in range(12):
        p.ball(-.5 + .09 * k, .16 * sin(k * 2.2), .06, .07 + .02 * (k % 3), WHITE, 7, 4)
    w.node(name, p, (0, 0, .54), hide=True)
    w.hard(0, 0, 0, 1.8, .9, .68)
    w.thing("toggle", (0, 0, .8), "Run a bubble bath", off="Pull the plug", show=[name], sound="water", reach=1.9)


@at_turn
def basin(w, m, mirror=True):
    m.cbox(0, 0, .42, .9, .5, .8, TEAK, .03)
    m.cbox(0, 0, .86, 1.0, .58, .07, CREAM, .02)
    m.spin(0, -.02, .88, [(0, .12), (.1, .22), (.11, .2), (.03, .1)], WHITE, 14)
    m.strand([(0, .2, .9, .018), (0, .2, 1.14, .018), (0, .05, 1.15, .018)], GOLD, 6)
    if mirror:
        m.disc(0, .25, 1.65, .4, .04, GOLD, n=22)
        m.disc(0, .23, 1.65, .36, .03, "m:c9dfe6", n=22)
    w.hard(0, 0, 0, .95, .55, .9)


@at_turn
def toilet(w, m):
    m.spin(0, -.08, 0, [(0, .16), (.2, .14), (.38, .22), (.42, .23)], WHITE, 14)
    m.cyl(0, -.08, .42, .46, .23, TEAK, 14)
    m.cbox(0, .22, .62, .46, .2, .42, WHITE, .03)
    m.cyl(0, .22, .83, .86, .04, GOLD, 8)
    w.hard(0, .05, 0, .5, .7, .8)
    w.thing("say", (0, 0, .6), "Flush", words=["Whoosh. Plumbing by appointment."], sound="water", reach=1.2)


@at_turn
def clothes_rail(w, m, wd=2.0, seed=0):
    for s in (-1, 1):
        m.rod((s * wd / 2, 0, 0), (s * wd / 2, 0, 1.75), .025, GOLD, 6)
        m.rod((s * wd / 2, -.25, .02), (s * wd / 2, .25, .02), .025, GOLD, 6)
    m.rod((-wd / 2, 0, 1.72), (wd / 2, 0, 1.72), .025, GOLD, 6)
    r = random.Random(seed)
    n = int(wd / .16)
    for k in range(n):
        x = -wd / 2 + (k + .5) * wd / n
        c, h = r.choice([NAVY, RED, TEAL, CREAM, PLUM, AMBER, INK, ROSE]), r.uniform(.75, 1.2)
        m.surface([[(x - a, -b, z), (x + a, -b, z), (x + a, b, z), (x - a, b, z)] for z, a, b in ((1.6 - h, .06, .24), (1.46, .05, .22), (1.64, .04, .06))], c)
    w.hard(0, 0, 0, wd, .5, 1.7)


def plinth(m, x, y, z, wd=.8, h=.9, c=CREAM):
    m.cbox(x, y, z + .06, wd + .12, wd + .12, .12, INK, .02)
    m.cbox(x, y, z + h / 2, wd, wd, h, c, .02)
    m.cbox(x, y, z + h - .03, wd + .1, wd + .1, .08, c, .02)


def case(w, zone, x, y, z=0.0, wd=1.2, d=.7, h=1.0, c=NAVY):
    """Glass display case with its shelf at z + .89."""
    m = w.pen(zone)
    m.cbox(x, y, z + .42, wd, d, .84, c, .03)
    m.box(x, y, z + .86, wd + .06, d + .06, .05, TEAK)
    m.box(x, y, z + .88 + h / 2, wd, d, h, CLEAR)
    for i in (-1, 1):
        for j in (-1, 1):
            m.box(x + i * wd / 2, y + j * d / 2, z + .88 + h / 2, .03, .03, h, GOLD)
    m.box(x, y, z + .9 + h, wd + .05, d + .05, .05, TEAK)
    w.hard(x, y, z, wd, d, h + .9)


def lift(w, zone, x, y, s, top, words="Call the lift"):
    """Glass lift. Board from the south at the bottom, leave to the north at the top."""
    m = w.pen(zone)
    for i in (-1, 1):
        for j in (-1, 1):
            m.box(x + i * s / 2, y + j * s / 2, (top + 2.8) / 2, .1, .1, top + 2.8, GOLD)
    m.box(x, y, top + 2.85, s + .2, s + .2, .12, NAVY)
    for i in (-1, 1):
        m.box(x + i * s / 2, y, (top + 2.6) / 2, .03, s - .1, top + 2.6, CLEAR)
        w.hard(x + i * s / 2, y, 0, .06, s, top + 2.6)
    m.box(x, y - s / 2, top / 2 + 2.6, s - .1, .03, top, CLEAR)
    w.hard(x, y - s / 2, 2.6, s, .06, top)
    m.box(x, y + s / 2, (top - .3) / 2, s - .1, .03, top - .3, CLEAR)
    w.hard(x, y + s / 2, 0, s, .06, top - .3)
    p = Pen()
    p.cbox(0, 0, -.06, s - .14, s - .14, .12, TEAK, .02)
    p.ring(0, 0, .01, s * .36, .02, GOLD, n=20)
    name = f"LiftFloor_{len(w.names)}"
    w.node(name, p, (x, y, .06))
    w.thing("lift", (x, y, 1.1), words, node=name, rise=top - .06, size=s, reach=2.2)


# ---------------------------------------------------------------- outdoors
def tree(w, zone, x, y, z=0.0, h=5.0, seed=0, greens=(OLIVE, LEAF, HEDGE)):
    """Faceted street tree from the 1928 set."""
    m = w.pen(zone)
    m.strand([(x, y, z, h * .045), (x + .1, y, z + h * .3, h * .035), (x, y, z + h * .65, h * .028)], CLAY, 7)
    a = seed * 1.3
    for k, (dx, dy, dz, r) in enumerate([(0, 0, .8, .25), (.17, .05, .66, .19), (-.17, -.06, .64, .18), (.02, -.17, .6, .17), (-.03, .16, .7, .17)]):
        m.oval(x + h * (dx * cos(a) - dy * sin(a)), y + h * (dx * sin(a) + dy * cos(a)), z + h * dz, h * r, h * r, h * r * .86, greens[(k + seed) % 3], n=8, m=5, tilt_z=k)
    w.hard(x, y, z, h * .1, h * .1, 3)


def palm(w, zone, x, y, z=0.0, h=7.0, seed=0):
    """Billa's curved palms with fewer faces."""
    m, r = w.pen(zone), random.Random(seed)
    a0 = r.uniform(0, tau)
    lean = lambda t: (x + 1.2 * t * t * cos(a0), y + 1.2 * t * t * sin(a0), z + h * t)
    for k in range(8):
        m.strand([(*lean(k / 8), .24 - .12 * k / 8), (*lean((k + 1) / 8), .2 - .12 * k / 8)], (CLAY, SAND)[k % 2], 7)
    tx, ty, tz = lean(1)
    for j in range(13):
        a, ln, up = j * 2.4 + a0, r.uniform(2.4, 3.6), r.uniform(.3, 2.0)
        sd, dn = Vector((-sin(a), cos(a), 0)), Vector((0, 0, -.16))
        c = ("3b823a", "175e44", "80b944")[j % 3]
        pts = [Vector((tx + ln * t * cos(a), ty + ln * t * sin(a), tz + up * t - 2.6 * t * t)) for t in (0, .2, .4, .6, .8, 1)]
        wide = [.42 * sin(pi * (t * .85 + .12)) for t in (0, .2, .4, .6, .8)] + [.02]
        for k in range(5):
            for s in (-1, 1):
                m.quad([pts[k], pts[k + 1], pts[k + 1] + sd * s * wide[k + 1] + dn * (k < 4), pts[k] + sd * s * wide[k] + dn], c)
    for j in range(4):
        m.ball(tx + .2 * cos(j * 1.6), ty + .2 * sin(j * 1.6), tz - .18, .15, "80b944" if j % 2 else CLAY, 7, 5)
    w.hard(x, y, z, .45, .45, 3)


def hedge(w, zone, x0, x1, y0, y1, z=0.0, h=1.1):
    m = w.pen(zone)
    m.cbox((x0 + x1) / 2, (y0 + y1) / 2, z + h / 2, x1 - x0, y1 - y0, h, HEDGE, .12)
    m.cbox((x0 + x1) / 2, (y0 + y1) / 2, z + h - .05, x1 - x0 - .2, y1 - y0 - .2, .2, "5c8a4e", .08)
    w.hard((x0 + x1) / 2, (y0 + y1) / 2, z, x1 - x0, y1 - y0, h + .3)


def flowers(m, x, y, z=0.0, r=.8, n=14, cols=(RED, "eba952", CREAM, ROSE)):
    q = random.Random(int(x * 10 + y))
    for k in range(n):
        a, d = k * 2.4, r * ((k + .5) / n) ** .5
        px, py, h = x + d * cos(a), y + d * sin(a), q.uniform(.22, .42)
        m.rod((px, py, z), (px, py, z + h), .015, OLIVE, 4)
        m.oval(px, py, z + h * .4, .11, .11, .09, LEAF, n=6, m=3)
        m.oval(px, py, z + h, .08, .08, .06, cols[k % len(cols)], n=6, m=4)


def lamppost(w, zone, x, y, z=0.0, globes=5, energy=1.2):
    """The five-globe standard from Bell Street."""
    m, iron = w.pen(zone), "2b4a42"
    m.spin(x, y, z, [(0, .26), (.3, .24), (.4, .14), (.6, .12), (3.0, .07)], iron, 8)
    m.cyl(x, y, z + .62, z + .7, .15, GOLD, 8)
    m.ball(x, y, z + 3.55, .24, LAMP, 10, 7)
    m.rod((x, y, z + 3), (x, y, z + 3.35), .05, iron, 6)
    for k in range(globes - 1):
        a = k * tau / (globes - 1)
        px, py = x + .55 * cos(a), y + .55 * sin(a)
        m.strand([(x, y, z + 2.75, .04), (x + .4 * cos(a), y + .4 * sin(a), z + 2.7, .035), (px, py, z + 2.9, .035)], iron, 5)
        m.ball(px, py, z + 3.08, .18, LAMP, 9, 6)
    w.hard(x, y, z, .35, .35, 3)
    w.light(x, y, z + 3.4, energy, 10, "ffe2a8", night=True)


@at_turn
def bench(w, m, wd=1.8):
    for k in range(4):
        m.box(0, -.22 + k * .13, .46, wd, .1, .05, TEAK)
    for k in range(3):
        m.box(0, .26 + k * .03, .62 + k * .14, wd, .045, .1, TEAK)
    for s in (-1, 1):
        x = s * (wd / 2 - .15)
        m.strand([(x, -.25, 0, .03), (x, -.25, .43, .03), (x, .24, .43, .03), (x, .34, .95, .03)], INK, 5)
        m.rod((x, .24, .43), (x, .3, 0), .03, INK, 5)
    w.hard(0, 0, 0, wd, .6, .5)
    seat(w, 0, -.05, .52)


# ---------------------------------------------------------------- in the right hand, along the forearm
def mic(m):
    m.rod((0, .03, -.3), (0, .16, -.28), .02, INK, 7)
    m.ball(0, .2, -.275, .045, STEEL, 8, 5)


def tray(m):
    m.disc(0, .07, -.33, .2, .02, CHROME, "y", 14)
    for k in range(3):
        a = k * tau / 3
        m.rod((.1 * cos(a), .08, -.33 + .1 * sin(a)), (.1 * cos(a), .23, -.33 + .1 * sin(a)), .03, "s:f1d27a", 7)


def flute(m):
    m.rod((0, .04, -.31), (0, .13, -.31), .012, CREAM, 6)
    m.rod((0, .13, -.31), (0, .25, -.31), .032, "s:f1d27a", 8)


def camera(m):
    m.box(0, .1, -.3, .2, .12, .14, INK)
    m.rod((0, .1, -.36), (0, .1, -.46), .05, SEAL, 10)
    m.box(0, .19, -.3, .08, .05, .06, STEEL)


def clipboard(m):
    m.box(0, .06, -.36, .2, .02, .27, TEAK)
    m.box(0, .075, -.36, .17, .01, .23, CREAM)


def beater(m):
    m.rod((0, .02, -.3), (0, .06, -.68), .014, TEAK, 5)
    m.ball(0, .06, -.69, .03, CREAM, 6, 4)
