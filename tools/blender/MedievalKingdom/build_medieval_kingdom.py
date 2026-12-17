"""The Kingdom of Olde Avalon: lists, archery butts, sword ring, costume shops, tavern, smithy and a working court.

A walled fairground in the story-mode palette. Timbered shops and the keep are furnished, and every contest is played
in StoryAttractions/demo.
Run: blender --background --factory-startup --python-exit-code 1 --python build_medieval_kingdom.py [-- none | view names]
"""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from story_fair import *

W = World("MedievalKingdom", Path(__file__).resolve().parent)
K, KR, T, TR, G = "Keep", "Keep_Roof", "Town", "Town_Roof", "Fairground"
ROCK, STRAW, IRON = "c4b794", "dcb873", "m:7c8794"
F, KH, WH = .6, 9.0, 5.0                                   # keep floor, great hall height, wing height
win = lambda at, w=1.4, z0=1.5, z1=3.6, **k: dict(at=at, w=w, z0=z0, z1=z1, kind="win", **k)


# ---------------------------------------------------------------- heads, hands and horses
def helm(plume=RED):
    def put(h):
        h.lathe([(.2, .315, .285), (.34, .315, .285), (.46, .22, .2), (.53, .03, .03)], IRON, 14)
        h.box(0, .29, .24, .035, .03, .22, IRON)
        h.band(.21, .32, .29, .035, GOLD, n=14)
        for k in range(5):
            h.ball(0, .06 - k * .075, .56 - .035 * k * (k > 2), .07 - .006 * k, plume, 7, 5)
    return put


def jester(h):
    h.lathe([(.22, .315, .285), (.34, .31, .28), (.42, .2, .18)], RED, 14)
    for s, c in ((-1, RED), (1, TEAL), (0, AMBER)):
        a = (.16 * s, -.05, .4)
        h.strand([(*a, .13), (.36 * s, -.08 - .2 * (s == 0), .52, .09), (.5 * s, -.1 - .3 * (s == 0), .36, .03)], c, 7)
        h.ball(.5 * s, -.1 - .3 * (s == 0), .33, .05, GOLD, 7, 5)


def hennin(c):
    def put(h):
        h.lathe([(.3, .25, .23, -.08), (.95, .03, .03, -.3)], c, 12)
        h.surface([[(-.03, -.3, .94), (.03, -.3, .94)], [(-.22, -.62, .35), (.22, -.62, .35)], [(-.25, -.6, -.2), (.25, -.6, -.2)]], CREAM)
    return put


def mitre(h):
    h.lathe([(.28, .27, .24), (.5, .29, .2), (.78, .03, .05)], WHITE, 10)
    h.box(0, .2, .48, .06, .03, .36, GOLD)
    h.band(.31, .28, .25, .05, GOLD, n=12)


def spear(m):
    m.rod((0, .04, -1.1), (0, .04, .95), .022, TEAK, 6)
    m.lathe([(.93, .02, .02, .04), (1.0, .06, .025, .04), (1.22, .004, .004, .04)], IRON, 6)


def horn(m):
    m.rod((0, .0, -.3), (0, .75, -.12), .018, GOLD, 7)
    m.rod((0, .75, -.12), (0, .92, -.08), .06, GOLD, 9)
    m.box(0, .4, -.36, .02, .34, .3, RED)


def lute(m):
    m.oval(-.2, .12, -.2, .17, .07, .2, "c9763f", n=10, m=6)
    m.rod((-.12, .16, -.1), (.25, .2, .25), .025, CLAY, 6)


def shield(c, c2=CREAM):
    def put(b):
        b.surface([[(-.17, y, .42), (.17, y, .42), (.17, y, .2), (0, y, -.02), (-.17, y, .2)] for y in (.2, .24)], c)
        b.disc(0, .25, .26, .07, .02, c2, n=10)
    return put


def horse(name, x, y, z=0.0, turn=0.0, c=CLAY, cloth=None, trim=CREAM):
    """Nose along local +Y. The legs are separate nodes so the joust can gallop."""
    b, mane = Pen(), INK if c != INK else CREAM
    b.oval(0, 0, 1.22, .34, .85, .36, c, n=12, m=8)
    b.oval(0, -.6, 1.28, .33, .42, .37, c, n=10, m=7)
    b.strand([(0, .6, 1.32, .27), (0, .92, 1.75, .18), (0, 1.02, 2.05, .15)], c, 9)
    b.strand([(0, .98, 2.1, .17), (0, 1.24, 1.98, .13), (0, 1.45, 1.82, .1)], c, 8)
    for s in (-1, 1):
        b.lathe([(2.2, .035, .03, .95, s * .09), (2.4, .006, .006, .95, s * .12)], c, 6)
        b.ball(s * .125, 1.16, 2.08, .028, INK, 6, 4)
    for k in range(6):
        b.ball(0, .86 - k * .055, 2.2 - k * .13, .1, mane, 7, 5)
    b.strand([(0, -1.0, 1.42, .09), (0, -1.25, 1.15, .1), (0, -1.28, .65, .03)], mane, 7)
    b.cbox(0, -.02, 1.6, .4, .5, .1, CLAY, .03)
    for q in ((0, -.28, 1.72), (0, .24, 1.7)):
        b.cbox(*q, .36, .09, .2, CLAY, .03)
    if cloth:
        for s in (-1, 1):
            for k in range(8):
                y0 = -.98 + k * .25
                b.box(s * .385, y0 + .125, 1.08 + .03 * (k % 2), .035, .25, .84, cloth if k % 2 else trim)
        b.cbox(0, -.1, 1.53, .74, 1.9, .05, cloth, .02)
    b.strand([(-.1, 1.3, 1.9, .012), (-.2, .7, 1.78, .012), (0, .25, 1.75, .012), (.2, .7, 1.78, .012), (.1, 1.3, 1.9, .012)], CLAY, 4)
    W.node(name, b, (x, y, z), turn)
    for i, (sx, sy) in enumerate(((-.2, .55), (.2, .55), (-.2, -.62), (.2, -.62))):
        q = Pen()
        q.strand([(0, 0, .1, .13), (0, .02, -.45, .075), (0, 0, -.92, .06)], c, 7)
        q.cyl(0, .01, -1.06, -.9, .085, mane, 8, .07)
        W.node(f"{name}_Leg{i}", q, (sx, sy, 1.06), parent=name)


def rider(name, hs, x, y, turn, **kw):
    person(W, name, (x, y, 1.1), turn, dict(SIT, arm=(40, 70), fore=(40, 20), leg=(62, 62), calf=-50), "still", talk=False, solid=False, **kw)
    W.lay["info"].setdefault("attach", []).append([name, hs])


# ---------------------------------------------------------------- masonry
def ashlar(m, x0, x1, y0, y1, z0, z1, seed, per=1.6, c=ROCK):
    """Scattered raised blocks, so long walls read as cut stone."""
    r = random.Random(seed)
    south, west = abs(x1 - x0) > abs(y1 - y0), None
    L, H = max(abs(x1 - x0), abs(y1 - y0)), z1 - z0
    for k in range(int(L * H / per / 2.2)):
        u, z, wd, side = r.uniform(.6, L - .6), z0 + .3 + .5 * r.randrange(int((H - .4) / .5)), r.uniform(.5, 1.1), r.choice((0, 1))
        q = tint(c, r.choice((.93, .96, 1.04, 1.07)))
        if south:
            m.box(x0 + u, (y0, y1)[side], z, wd, .09, .42, q)
        else:
            m.box((x0, x1)[side], y0 + u, z, .09, wd, .42, q)


def curtain(a, b, h=7.0, t=1.6, seed=1):
    m = W.pen(G)
    x0, x1, y0, y1 = min(a[0], b[0]), max(a[0], b[0]), min(a[1], b[1]), max(a[1], b[1])
    if x1 - x0 < .1:
        x0, x1 = x0 - t / 2, x1 + t / 2
    else:
        y0, y1 = y0 - t / 2, y1 + t / 2
    m.slabs(x0, x1, y0, y1, 0, h, ROCK)
    m.slabs(x0 - .12, x1 + .12, y0 - .12, y1 + .12, 0, .7, tint(ROCK, .88))
    m.slabs(x0 - .14, x1 + .14, y0 - .14, y1 + .14, h - .35, h - .1, CREAM)
    W.hard((x0 + x1) / 2, (y0 + y1) / 2, 0, x1 - x0, y1 - y0, h + 1)
    ashlar(m, x0, x1, y0, y1, .7, h - .5, seed)
    long = max(x1 - x0, y1 - y0)
    n = int(long / 1.9)
    for k in range(n):
        u = (k + .5) * long / n
        for s in (0, 1):
            (m.box(x0 + u, (y0 + .2, y1 - .2)[s], h + .4, 1.05, .4, .95, ROCK) if x1 - x0 > y1 - y0 else m.box((x0 + .2, x1 - .2)[s], y0 + u, h + .4, .4, 1.05, .95, ROCK))


def tower(x, y, r, h, zone=G, roof=True, c=RED, solid=True):
    m = W.pen(zone)
    m.cyl(x, y, 0, h, r, ROCK, 14)
    m.cyl(x, y, 0, .8, r + .2, tint(ROCK, .88), 14)
    m.cyl(x, y, h - .5, h, r + .35, CREAM, 14)
    q = random.Random(int(x * 3 + y))
    for k in range(int(h * r * 1.6)):
        a, z = (q.randrange(14) + .5) * tau / 14, .9 + .5 * q.randrange(int((h - 2) / .5))
        m.box(x + r * .98 * cos(a), y + r * .98 * sin(a), z, .12, r * .3, .42, tint(ROCK, q.choice((.92, 1.06))), tilt_z=a)
    for k in range(3):
        a = k * tau / 3 + .6
        for z in (h * .42, h * .72):
            m.box(x + r * .99 * cos(a), y + r * .99 * sin(a), z, .14, .22, 1.2, INK, tilt_z=a)
    for k in range(10):
        a = k * tau / 10
        m.box(x + (r + .1) * cos(a), y + (r + .1) * sin(a), h + .45, .5, r * .36, .95, ROCK, tilt_z=a)
    if roof:
        m.lathe([(h + .3, r + .1, r + .1, y, x), (h + 1.0, r + .45, r + .45, y, x), (h + r * 2.3, .08, .08, y, x)], ROOFGREEN, 14)
        flag(m, x, y, h + r * 2.3 - .1, c, size=1.7, h=1.8)
    if solid:
        W.hard(x, y, 0, r * 1.75, r * 1.75, h)
        W.hard(x, y, 0, r * 1.75, r * 1.75, h, 45)


def torch(zone, x, y, z, face="-y", energy=1.0, reach=8):
    s, m = FACES[face], W.pen(zone)
    m.rod((x, y, z - .25), (x + s[0] * .25, y + s[1] * .25, z + .12), .04, INK, 6)
    m.spin(x + s[0] * .27, y + s[1] * .27, z + .1, [(0, .05), (.14, .11), (.16, .1)], IRON, 8)
    m.spin(x + s[0] * .27, y + s[1] * .27, z + .24, [(0, .07), (.12, .1), (.36, .01)], "g:ffb04a", 7)
    W.light(x + s[0] * .6, y + s[1] * .6, z + .5, energy, reach, "ffbe78")


def walls():
    m = W.pen(G)
    for a, b, k in (((-52, -46), (-6.5, -46), 1), ((6.5, -46), (52, -46), 2), ((-52, -46), (-52, 64), 3), ((52, -46), (52, 64), 4), ((-52, 64), (52, 64), 5)):
        curtain(a, b, seed=k)
    for x, y, c in ((-52, -46, RED), (52, -46, TEAL), (-52, 64, AMBER), (52, 64, RED)):
        tower(x, y, 4.2, 11, c=c)
    for s in (-1, 1):                                      # gatehouse
        tower(s * 6.6, -46.5, 3.2, 12.5, c=RED)
        banner(m, s * 6.6, -49.95, 8.2, 1.7, 4.4, (RED, TEAL)[s > 0], CREAM, emblem=(s > 0) * 1)
    m.slabs(-4, 4, -47.6, -44.6, 4.9, 8.4, ROCK); W.hard(0, -46.1, 4.9, 8, 3, 3.5)
    for k in range(4):
        m.box(-3 + k * 2, -47.4, 8.85, 1.05, .4, .95, ROCK)
    board(m, "OLDE AVALON", 0, -47.75, 6.7, 6.6, 1.2, RED, CREAM)
    m.text("EST. TUESDAY", 0, -47.85, 5.6, .34, GOLD, "-y")
    for s in (-1, 1):
        r = 1.6
        rows = [[(s * (3.4 - r * (1 - cos(k / 6 * pi / 2))), y, 4.9 - r * (1 - sin(k / 6 * pi / 2))) for y in (-47.5, -44.7)] for k in range(7)]
        for p, q in zip(rows, rows[1:]):
            m.surface([[(s * 3.5, y, 4.9), a, b] for y, a, b in ((-47.5, p[0], q[0]), (-44.7, p[1], q[1]))], CREAM)
        torch(G, s * 3.3, -49.2, 2.9, "-y", .9)
    p = Pen()
    for k in range(9):
        p.box(-2.8 + k * .7, 0, 2.3, .1, .1, 4.6, IRON); p.lathe([(-.22, .003, .003, 0, -2.8 + k * .7), (.02, .07, .07, 0, -2.8 + k * .7)], IRON, 5)
    for k in range(7):
        p.box(0, 0, .35 + k * .68, 6.2, .07, .1, IRON)
    W.node("Portcullis", p, (0, -46.4, 4.2))
    with W.place(3.0, -43.4):
        q = W.pen(G); q.cbox(0, 0, .5, .5, .5, 1.0, TEAK, .04); W.hard(0, 0, 0, .5, .5, 1)
        c = Pen(); c.rod((-.35, 0, 0), (.35, 0, 0), .09, CLAY, 9)
        for s in (-1, 1):
            for a in range(4):
                c.rod((s * .36, 0, 0), (s * .36, .38 * cos(a * pi / 2), .38 * sin(a * pi / 2)), .025, IRON, 5)
        W.node("GateWinch", c, (0, 0, 1.15))
    W.thing("toggle", (3.0, -43.6, 1.2), "Rattle the portcullis", off="Leave the portcullis alone", move=[["Portcullis", [0, 0, -.9], .12]], spin=[["GateWinch", "x", 1.6]], sound="rattle", words="It goes down a little, thinks better of it and goes up again.")
    # moat and bridge
    w = W.pen("Moat"); w.quad([(-70, -62, -.55), (70, -62, -.55), (70, -52.6, -.55), (-70, -52.6, -.55)], WATER)
    for y0, y1 in ((-62.4, -62), (-52.6, -52.2)):
        for x0, x1 in ((-70, -3.4), (3.4, 70)):
            m.slabs(x0, x1, y0, y1, -1.2, .22, tint(ROCK, .9))
            W.hard((x0 + x1) / 2, (y0 + y1) / 2, -1, x1 - x0, .4, 1.9)
    planks(W, G, -3.2, 3.2, -62.6, -49, .04, TEAK, across=True, width=.45)
    for s in (-1, 1):
        railing(W, G, (s * 3.1, -62.4), (s * 3.1, -50.4), .04, TEAK, CLAY)
        m.rod((s * 2.9, -62, .1), (s * 2.9, -47.4, 5.2), .035, INK, 5)
    for k in range(7):
        x = (-1) ** k * (9 + k * 6)
        m.cyl(x, -57 + (k % 3), -.54, -.52, .5 + .1 * (k % 2), LEAF, 9); m.ball(x + .1, -57 + (k % 3), -.46, .09, ROSE, 7, 4)
    d = Pen()                                              # the resident moat monster, in three humps and a bow tie
    for k, (x, h) in enumerate(((0, .9), (1.6, .6), (2.9, .4))):
        d.ring(x, 0, -.3, h * .75, .2 + .06 * h, LEAF, "y", 12, 0, pi)
    d.strand([(-1.2, 0, -.5, .28), (-1.3, 0, .9, .22), (-1.5, 0, 1.4, .24)], LEAF, 9); d.oval(-1.75, 0, 1.45, .42, .26, .24, LEAF, n=10, m=6)
    for s in (-1, 1):
        d.ball(-1.62, s * .17, 1.66, .09, WHITE, 8, 5); d.ball(-1.69, s * .19, 1.67, .045, INK, 6, 4); d.lathe([(.82, .02, .02, s * .14, -1.45), (.95, .12, .1, s * .22, -1.45), (1.1, .02, .02, s * .14, -1.45)], RED, 6)
    W.node("Moatilda", d, (14, -57.5, -.3), 12)
    W.run("path", nodes=["Moatilda"], pts=[[10 + 14 * cos(k * tau / 24), -57.5 + 1.6 * sin(k * tau / 24), -.35 + .18 * sin(k * tau / 6)] for k in range(25)], time=[k * 1.6 for k in range(25)], face=False)
    goal(W, "taste", (2.4, -57, 1.1), "Feed Moatilda", "Moat monster", items=["a bun. Moatilda bows", "a second bun. The bow tie is straightened", "a boot. She hands it back"], verb="You throw", sound="water", reach=1.8)
    label(m, "MOATILDA", 2.6, -55.4, .04, "-x", 1.1, "Please do not knight")


# ---------------------------------------------------------------- town
def shop(x, y, turn, sign, c, name, inner, plaster=CREAM):
    """A timbered shop 13 by 10 m. Its front faces local -Y."""
    z, h = .16, 3.7
    with W.place(x, y, 0, turn):
        m = W.pen(T)
        m.slabs(-6.7, 6.7, -5.2, 5.2, 0, z - .05, STONE)
        kw = dict(z=z, h=h, out=plaster, mull=TEAK, crown=True)
        wall(W, T, (-6.5, -5), (6.5, -5), holes=[win(2.4, 2.6, .9, 2.7), dict(at=6.5, w=1.6, z1=2.6, kind="door", name=name + "Door", label=sign.lower() + " door", col=c), win(10.6, 2.6, .9, 2.7)], **kw)
        wall(W, T, (6.5, -5), (6.5, 5), holes=[win(5, 1.8, 1.2, 2.7)], **kw); wall(W, T, (6.5, 5), (-6.5, 5), holes=[win(3, 1.8, 1.5, 2.7), win(10, 1.8, 1.5, 2.7)], **kw); wall(W, T, (-6.5, 5), (-6.5, -5), holes=[win(5, 1.8, 1.2, 2.7)], **kw)
        timbers(W, T, -6.65, 6.65, -5.15, 5.15, z, z + h, CLAY, skip=[("S", -5.7, -2.5), ("S", -1.1, 1.1), ("S", 2.5, 5.7), ("E", -1.2, 1.2), ("W", -1.2, 1.2), ("N", 2.4, 4.6), ("N", -4.6, -2.4)], gap=1.9)
        planks(W, T, -6.4, 6.4, -4.9, 4.9, z)
        ceiling(W, TR, -6.5, 6.5, -5, 5, z + h, 1.9, beam=CLAY)
        gable(W, TR, -6.5, 6.5, -5, 5, z + h + .12, 4.0, c, over=.8, end=plaster)
        for s in (-1, 1):
            TRm = W.pen(TR)
            for q in (-2.4, 0, 2.4):
                TRm.box(s * 6.62, q, z + h + 1.1 + (2.0 - abs(q) * .8) * .4, .08, .18, 2.4 - abs(q) * .75, CLAY)
            TRm.box(s * 6.62, 0, z + h + 1.3, .08, 6.2, .18, CLAY)
            brass_lamp(W, TR, s * 3, 0, z + h, 1.3, 8, .4)
        TRm.box(4, 1.8, z + h + 4, .9, .9, 2.6, BRICK); TRm.box(4, 1.8, z + h + 5.35, 1.1, 1.1, .16, CREAM)
        board(m, sign, 0, -5.42, 3.45, 6.6, .7, c, CREAM)
        awning(m, -5.9, -2.2, -5.2, 3.15, c); awning(m, 2.2, 5.9, -5.2, 3.15, c)
        for s in (-1, 1):
            m.cbox(s * 4.1, -5.45, .85, 2.7, .36, .34, CLAY, .03)
            flowers(m, s * 4.1 - .7, -5.45, .95, .22, 6); flowers(m, s * 4.1 + .5, -5.45, .95, .22, 6)
        W.room(sign.title(), -6.5, 6.5, -5, 5, 0, 4)
        with W.place(0, 0, z):
            inner(W.pen(T))


COSTUMES = [("Look_Traveller", dict(Coat="536663", Shirt=13, Knit=BRICK, Cut=3)),
            ("Look_Knight", dict(Coat="8b99a6", Trim="eba952", Shirt=8, Pants="576875", Cape=2, CapeColor=RED, crest=helm(RED), Shoe=5)),
            ("Look_Royal", dict(Coat="6d3558", Shirt=16, Trim="eba952", Cape=3, CapeColor=RED, Hat=13, Neck=2, Pants="221d28")),
            ("Look_Jester", dict(Coat="bd3f2d", Shirt=14, Trim="eba952", Knit=TEAL, Pants="447873", crest=jester)),
            ("Look_Lady", dict(Coat="447873", Shirt=1, skirt=(.68, .16, "447873"), crest=hennin(ROSE), Neck=4, Ear=4, long=True)),
            ("Look_Dragon", dict(Coat="71813a", Shirt=10, Trim="eba952", Pants="71813a", Cape=5, CapeColor=LEAF, crest=lambda h: [h.lathe([(.18, .32, .3), (.36, .31, .28), (.46, .14, .13)], LEAF, 12)] + [h.lathe([(.36, .05, .05, .02, s * .16), (.6, .005, .005, -.06, s * .22)], CREAM, 6) for s in (-1, 1)] + [h.lathe([(.4, .06, .05, -.06 - k * .12), (.56 - .05 * k, .005, .005, -.1 - k * .12)], AMBER, 4) for k in range(3)]))]


def wardrobe(m):
    looks = ["your travelling clothes", "a suit of mostly real armour", "borrowed royal purple", "motley and bells", "a gown with a very tall hat", "a dragon suit, tail optional"]
    lines = ["Travelling clothes. Sensible. Sad.", "The armour is real. The dents are from the last customer.", "Royal purple. If the King asks, it was already yours.", "Motley! Now nobody will take you seriously, which is freedom.", "Mind the hat in doorways. And near candles. And in wind.", "The dragon. It is a bold choice, and it is machine washable."]
    n = costumes(W, (-3.6, 4.0, 0), 180, COSTUMES)
    mirror(W, T, -3.6, 3.2, 0, 0, n, looks, lines, "Costume shop", "Try on a costume", "Madam Ruche")
    counter(W, T, 3.6, 2.6, 0, 0, 3.6, .8, PLUM)
    person(W, "Madam_Ruche", (3.6, 3.7, 0), 180, SERVE, "idle", ["Costumes to the left, opinions free of charge.", "The mirror shows you as the kingdom will see you. Choose with courage.", "Whatever you wear, the Herald will announce it."], "Madam Ruche, costumier", Shirt=6, Coat="6d3558", Outer=2, OuterColor=PLUM, Cut=2, Specs=6, Neck=1, Skin="ffc99c")
    for x, y, a, s in ((-5.4, -1.6, 90, 1), (-5.4, 1.0, 90, 2), (5.6, -1.4, -90, 3)):
        clothes_rail(W, T, x, y, 0, a, 2.2, s)
    for k, (x, c) in enumerate(((-.9, RED), (.4, TEAL), (1.6, AMBER))):
        m.cyl(x, 4.2, 0, .9, .05, GOLD, 8); m.cyl(x, 4.2, 0, .05, .24, INK, 12)
        m.lathe([(.8, .24, .18, 4.2, x), (1.0, .17, .13, 4.2, x), (1.35, .23, .16, 4.2, x), (1.46, .08, .07, 4.2, x)], c, 14); m.ball(x, 4.2, 1.56, .07, TEAK, 8, 5)
    rug(W, T, 0, -1.4, 0, 0, 4.6, 2.8, PLUM)
    for k in range(6):
        m.rod((-.6 + k * .34, 4.75, 2.1), (-.6 + k * .34, 4.75, 2.9), .13, (RED, AMBER, TEAL, ROSE, NAVY, CREAM)[k], 9)
    armchair(W, T, 4.8, -3.6, 0, 150, ROSE)


HELMS = [("Helm_Bare", dict(Coat="b37a43", Shirt=7, Cut=14)), ("Helm_Great", dict(Coat="b37a43", Shirt=7, crest=lambda h: (h.lathe([(-.06, .33, .31), (.4, .33, .31), (.47, .27, .25)], IRON, 14), h.box(0, .31, .2, .5, .03, .05, INK), h.box(0, .315, .12, .05, .03, .34, GOLD)))),
         ("Helm_Bucket", dict(Coat="b37a43", Shirt=7, crest=lambda h: (h.lathe([(.18, .31, .3), (.56, .37, .36)], "m:b6b1a8", 14), h.ring(0, 0, .3, .33, .015, IRON, "x", 14, 0, pi)))),
         ("Helm_Antler", dict(Coat="b37a43", Shirt=7, crest=lambda h: [helm(TEAL)(h)] + [h.strand([(s * .2, 0, .42, .04), (s * .45, 0, .62, .035), (s * .5, 0, .95, .02)], CREAM, 6) for s in (-1, 1)] + [h.rod((s * .45, 0, .62), (s * .66, 0, .8), .025, CREAM, 5) for s in (-1, 1)])),
         ("Helm_Chicken", dict(Coat="b37a43", Shirt=7, crest=lambda h: (helm(AMBER)(h), h.oval(0, -.02, .68, .19, .24, .17, WHITE, n=10, m=7), h.ball(0, .2, .86, .1, WHITE, 8, 6), h.lathe([(.9, .04, .05, .2), (1.02, .01, .02, .2)], RED, 6), h.rod((0, .29, .86), (0, .37, .84), .025, AMBER, 5), [h.ball(s * .07, .26, .89, .018, INK, 5, 4) for s in (-1, 1)])))]


def hatter(m):
    n = costumes(W, (-3.6, 4.0, 0), 180, HELMS)
    mirror(W, T, -3.6, 3.2, 0, 0, n, ["bare-headed defiance", "a great helm with a view of nothing", "a bucket, worn with conviction", "antlers of office", "a helm with a live-looking chicken"],
           ["Bare-headed. Very brave. Very draughty.", "The great helm. You can see one daisy, if it is directly in front.", "It is a bucket. We stopped pretending last summer.", "Antlers. You will need to enter rooms sideways.", "The chicken came with the helm. We do not ask."], "Helm shop", "Try on a helm", "Odo, hatter")
    counter(W, T, 3.4, 2.6, 0, 0, 3.6, .8, TEAL)
    person(W, "Odo_Hatter", (3.4, 3.7, 0), 180, SERVE, "idle", ["A good helm says three things: rank, courage and please do not hit this.", "Moatilda the moat monster ordered a bow tie from me. Splendid customer. Damp."], "Odo, hatter", Shirt=12, Coat="ede3c8", Hat=6, HatColor=TEAL, beard=1, Skin="bf7651")
    for j in range(3):
        m.box(5.95, -1.2, .7 + j * .7, .5, 4.4, .06, TEAK)
        for k in range(6):
            y, z, c = -3.1 + k * .76, .73 + j * .7, (IRON, RED, TEAL, AMBER, PLUM, CREAM)[(j * 2 + k) % 6]
            if (j + k) % 3 == 0:
                m.lathe([(z, .17, .17, y, 5.95), (z + .16, .17, .17, y, 5.95), (z + .28, .03, .03, y, 5.95)], IRON, 10); m.ball(5.95, y, z + .33, .06, c, 7, 5)
            elif (j + k) % 3 == 1:
                m.cyl(5.95, y, z, z + .02, .24, c, 12); m.cyl(5.95, y, z, z + .2, .14, c, 12)
            else:
                m.lathe([(z, .14, .14, y, 5.95), (z + .42, .01, .01, y, 5.95)], c, 9)
    W.hard(5.95, -1.2, 0, .6, 4.6, 2.3)
    for x, c in ((-1.0, RED), (.6, AMBER)):
        plinth(m, x, 4.1, 0, .6, .9, CREAM); m.lathe([(.95, .24, .22, 4.1, x), (1.2, .24, .22, 4.1, x), (1.36, .05, .05, 4.1, x)], IRON, 12); m.ball(x, 4.0, 1.44, .09, c, 8, 5); W.hard(x, 4.1, 0, .7, .7, 1)
    case(W, T, -5.5, -2.2, 0, .8, 2.2, .7, TEAL)
    for k in range(3):
        m.ring(-5.5, -2.9 + k * .7, 1.0, .16, .03, GOLD, n=14); [m.lathe([(1.0, .03, .03, -2.9 + k * .7 + .16 * sin(a), -5.5 + .16 * cos(a)), (1.16, .005, .005, -2.9 + k * .7 + .16 * sin(a), -5.5 + .16 * cos(a))], GOLD, 5) for a in (j * tau / 5 for j in range(5))]
    rug(W, T, 0, -1.4, 0, 0, 4.4, 2.6, TEAL); bench(W, T, 2.6, -3.9, 0, 0, 1.8)


def smithy(m):
    m.slabs(-6.3, -3.2, 2.4, 4.8, 0, 1.0, BRICK); m.slabs(-5.8, -3.7, 2.7, 4.5, 1.0, 1.06, "g:ff7a1f"); W.hard(-4.75, 3.6, 0, 3.1, 2.4, 1.1)
    for k in range(14):
        m.ball(-5.6 + (k * .37) % 1.8, 2.9 + (k * .53) % 1.4, 1.1, .12, (INK, "g:ffb04a")[k % 3 == 0], 6, 4)
    m.lathe([(2.1, 1.7, 1.2, 3.7, -4.75), (3.0, .5, .5, 3.9, -4.75), (3.7, .5, .5, 3.9, -4.75)], IRON, 10); W.light(-4.75, 2.2, 1.5, 1.8, 7, "ff9a4c")
    b = Pen(); b.surface([[(0, y, 0), (.9, y, .35 * s), (1.5, y, .3 * s), (1.5, y, -.3 * s), (.9, y, -.35 * s)] for y, s in ((-.18, 1), (.18, 1))], CLAY); W.node("Bellows", b, (-3.1, 3.6, .95))
    W.thing("toggle", (-2.4, 2.6, 1.1), "Pump the bellows", off="Let the fire rest", rock=[["Bellows", "x", 12, .8]], sound="whoosh", words="The coals sulk, then glow.")
    m.cyl(0, 1.6, 0, .6, .36, CLAY, 10); m.cbox(0, 1.6, .72, .8, .3, .24, IRON, .04); m.rod((.35, 1.6, .74), (.8, 1.6, .76), .1, IRON, 7); m.cbox(0, 1.6, .62, .4, .24, .1, IRON, .02); W.hard(0, 1.6, 0, 1.0, .6, .85)
    st = []
    for k in range(5):
        p = Pen()
        if k == 0:
            p.cbox(0, 0, .04, .5, .1, .07, "g:ff8a3a", .01)
        else:
            c = "g:ff8a3a" if k < 3 else "m:dce2ec"
            p.surface([[(-.45, y, .05), (.5 + .06 * k, y, .05 + .04), (.75 + .04 * k, 0, .05), (.5 + .06 * k, y, .05 - .04)] for y in (-.045, .045)], c)
            if k > 2:
                p.box(-.46, 0, .05, .05, .3, .06, GOLD); p.rod((-.48, 0, .05), (-.7, 0, .05), .025, CLAY, 7); p.ball(-.74, 0, .05, .045, GOLD, 8, 5)
            if k == 4:
                p.ball(-.46, 0, .09, .035, RED, 7, 5); p.box(.1, 0, .05, .8, .012, .085, GOLD)
        st.append(f"Forge_{k}"); W.node(st[-1], p, (-.05, 1.6, .85), hide=k > 0)
    goal(W, "carve", (0, .6, 1.1), "Hammer the iron", "Smithy", nodes=st, title="Brenna, smith", reach=2.0, stages=["Fresh iron. Hit it like it owes you money.", "Good. Now it is long, which is most of a sword.", "Turn it. Hit the side that is laughing.", "Quenched and hilted. It looks at you with respect.", "A ruby and a gold fuller. Finished! Name it something frightening. Mine is called Colin."])
    person(W, "Brenna_Smith", (1.6, 2.3, 0), 130, HOLD, "idle", ["Hammer until it looks like a sword. If it looks like a spoon, the kitchen will take it.", "Win the joust and I will beat your dents out for nothing."], "Brenna, smith", hold=lambda q: (q.rod((0, .05, -.3), (0, .4, -.3), .02, TEAK, 6), q.cbox(0, .42, -.3, .1, .12, .2, IRON, .02)), apron=CLAY, Shirt=5, Coat="935348", Cut=13, Hair="a34a28", Skin="f2b98f")
    for k in range(6):                                     # sword rack
        x = 2.6 + k * .55
        m.box(x, 4.72, 1.7, .07, .02, 1.2, "m:dce2ec"); m.box(x, 4.7, 1.06, .3, .05, .06, GOLD); m.rod((x, 4.7, .82), (x, 4.7, 1.06), .025, CLAY, 6)
    m.box(4.0, 4.78, 2.2, 3.6, .06, .14, TEAK); m.box(4.0, 4.78, 1.2, 3.6, .06, .14, TEAK)
    for k, c in enumerate((RED, TEAL, AMBER)):
        m.surface([[(6.28 + d, -3.4 + k * 1.5 - .4, 2.5), (6.28 + d, -3.4 + k * 1.5 + .4, 2.5), (6.28 + d, -3.4 + k * 1.5 + .4, 1.9), (6.28 + d, -3.4 + k * 1.5, 1.35), (6.28 + d, -3.4 + k * 1.5 - .4, 1.9)] for d in (-.05, .05)], c); m.disc(6.21, -3.4 + k * 1.5, 2.1, .16, .04, CREAM, "x", 10)
    barrel(W, T, -5.6, -3.8); barrel(W, T, -4.8, -4.2); crates(W, T, 4.8, -4.0, 0, 3, 4); table(W, T, 4.6, 1.6, 0, 0, 2.0, .8)
    for k in range(4):
        m.ring(4.0 + k * .42, 1.6, .82, .12, .025, IRON, n=12, a0=.5, a1=5.8)


def tavern(m):
    counter(W, T, -2.6, 2.6, 0, 0, 6.0, .8, BRICK, stools=5, stool=TEAL); bottles(W, T, -2.6, 4.75, 1.2, 0, 5.6, 3)
    person(W, "Hob_Landlord", (-2.6, 3.8, 0), 180, SERVE, "cook", ["Ale, stew or pie. The pie is also stew.", "We had a dragon in once. Lovely manners. Terrible tipper.", "They say the King practises his speeches in here. Badly."], "Hob, landlord", apron=CREAM, Shirt=4, Coat="935348", beard=2, Cut=17, Skin="e7a777")
    goal(W, "taste", (-4.6, 1.4, 1.2), "Order at the bar", "Tavern feast", items=["the dragon stew (no dragons, one carrot)", "a turkey leg the size of a lute", "mead, warm, with a straw", "a pie that sighs when you cut it"], verb="You are served", reach=2.0)
    for k in range(3):
        m.rod((-5 + k * .5, 4.2, .5), (-5 + k * .5, 3.5, .5), .22, CLAY, 10)
    fireplace(W, T, 6.0, .6, 0, -90, "TavernFire")
    for x, y in ((-4.4, -2.6), (0, -2.9), (3.6, -2.4)):
        table(W, T, x, y, 0, 0, 2.4, .9, CLAY, CLAY); feast(m, x, y, .77, 2.1, int(x * 3))
        for s in (-1, 1):
            m.cbox(x, y + s * .8, .42, 2.3, .34, .08, TEAK, .02); W.hard(x, y + s * .8, 0, 2.3, .34, .46); [m.box(x + q, y + s * .8, .2, .1, .28, .4, CLAY) for q in (-.9, .9)]
            seat(W, x, y + s * .8, .5, turn=0 if s < 0 else 180)
    for n, x, y, a, c in (("Regular_1", -5.0, -1.8, 180, "447873"), ("Regular_2", -3.9, -3.4, 0, "935348"), ("Regular_3", .5, -3.7, 0, "6d3558"), ("Regular_4", 4.1, -1.6, 180, "71813a")):
        guest(W, n, (x, y, 0), a, SIT, "sip", hold=lambda q: q.cyl(0, .06, -.36, -.22, .06, TEAK, 9), solid=False, Coat=c, Shirt=7)
    with W.place(3.4, 3.2):
        q = W.pen(T); q.cyl(0, 0, 0, .3, 1.2, TEAK, 16); W.hard(0, 0, 0, 1.9, 1.9, .3)
        person(W, "Minstrel_Finch", (0, .1, .3), 170, dict(STAND, arm=(50, 40), fore=(60, 70)), "strum", ["I know one song. It has forty verses. They know where the door is."], "Finch, minstrel", hold=lute, Shirt=14, Coat="71813a", Hat=7, HatColor=TEAL, Trim="eba952")
        goal(W, "show", (0, -1.4, 1.2), "Ask for a song", "Minstrel", off="Pay the minstrel to stop", nodes=["Minstrel_Finch"], inst="pluck", notes=[57, 0, 60, 62, 64, 0, 64, 62, 60, 62, 57, 0, 55, 0, 57, 0, 57, 0, 60, 62, 64, 0, 67, 64, 62, 60, 62, 64, 57, 0, 0, 0], beat=.21, words="Verse one of forty: Sir Cuthbert and the Unreasonable Goose.", reach=2.2)


def town():
    shop(-16.6, -31, 90, "ROYAL WARDROBE", PLUM, "Ward", wardrobe, "efe2c4")
    shop(-16.6, -13, 90, "HATS AND HELMS", TEAL, "Hat", hatter, CREAM)
    shop(16.6, -31, -90, "THE HOT ANVIL", BRICK, "Smith", smithy, "ead9b4")
    shop(16.6, -13, -90, "THE TIPSY DRAGON", "a5402c", "Inn", tavern, CREAM)
    m = W.pen(G)
    for k in range(4):                                     # bunting across the street
        y = -38 + k * 10
        for j in range(16):
            x0 = -11 + j * 22 / 16; x1 = x0 + 22 / 16
            zz = lambda x: 4.6 - 1.1 * (1 - (x / 11) ** 2)
            m.rod((x0, y, zz(x0)), (x1, y, zz(x1)), .015, INK, 4)
            xm = (x0 + x1) / 2
            for d in (0, .02):
                m.quad([(xm - .28, y + d, zz(xm)), (xm + .28, y + d, zz(xm)), (xm, y + d, zz(xm) - .55)], (RED, AMBER, TEAL, CREAM)[j % 4])
    # market stalls
    for x, y, a, c, what in ((-6.4, -22, 90, RED, "fruit"), (6.4, -22, -90, TEAL, "bread")):
        with W.place(x, y, 0, a):
            q = W.pen(G)
            q.cbox(0, 0, .45, 2.8, 1.1, .9, TEAK, .03); W.hard(0, 0, 0, 2.8, 1.1, .95)
            for sx in (-1.35, 1.35):
                q.rod((sx, .6, 0), (sx, .6, 2.6), .05, CLAY, 6); q.rod((sx, -.6, 0), (sx, -.6, 2.3), .05, CLAY, 6)
            for k in range(6):
                x0 = -1.5 + k * .5
                q.surface([[(x0, -.8, 2.25 + d), (x0 + .5, -.8, 2.25 + d), (x0 + .5, .7, 2.65 + d), (x0, .7, 2.65 + d)] for d in (0, .05)], c if k % 2 else CREAM)
            for k in range(12):
                px, py = -1.15 + (k % 6) * .46, -.3 + (k // 6) * .5
                if what == "fruit":
                    for j in range(4):
                        q.ball(px + .08 * cos(j * 1.6), py + .08 * sin(j * 1.6), .97, .075, (RED, "e8834a", LEAF, AMBER)[k % 4], 7, 5)
                else:
                    q.oval(px, py, .98, .17, .09, .08, ("c9763f", "dcb873")[k % 2], n=9, m=5)
            W.thing("taste", (0, -.9, 1.1), "Buy some " + what, items=["a slightly royal apple", "a plum with opinions", "a turnip, which was not asked for"] if what == "fruit" else ["a trencher you can eat", "a loaf shaped like the King", "yesterday's bread, knighted for long service"], reach=1.8)
        guest(W, "Stall_" + what, (x - 1.1 * cos(radians(a - 90)), y - 1.1 * sin(radians(a - 90)), 0), a + 180, SERVE, "idle", apron=CANVAS)
    # the cheese, the stocks and the fountain
    m.cyl(0, 4, 0, .5, 2.6, ROCK, 8); m.cyl(0, 4, .5, .6, 2.75, CREAM, 8); m.cyl(0, 4, .55, .62, 2.3, WATER, 16); m.cyl(0, 4, .5, 2.2, .3, ROCK, 8); m.spin(0, 4, 1.5, [(0, .3), (.2, 1.1), (.3, 1.1), (.2, .9)], CREAM, 12)
    W.hard(0, 4, 0, 4.4, 4.4, .65); W.hard(0, 4, 0, 4.4, 4.4, .65, 45)
    g = Pen(); g.oval(0, 0, .42, .3, .5, .3, WHITE, n=12, m=8); g.strand([(0, .35, .55, .12), (0, .5, .95, .08), (0, .52, 1.25, .08)], WHITE, 8); g.oval(0, .6, 1.33, .11, .17, .1, WHITE, n=9, m=6); g.lathe([(1.3, .05, .04, .8)], AMBER, 5); g.rod((0, .72, 1.31), (0, .92, 1.27), .045, AMBER, 6); g.lathe([(1.42, .09, .09, .58), (1.55, .12, .12, .58)], GOLD, 6)
    W.node("Goose", g, (0, 4, 2.15)); W.run("watch", nodes=["Goose"])
    W.thing("say", (0, .6, 1.1), "Read the fountain", words=["The Unreasonable Goose. Defeated nobody. Was never defeated. It is looking at you.", "Wherever you stand, it is still looking at you."], reach=2.2)


# ---------------------------------------------------------------- contests
def lists():
    m = W.pen(G)
    lx, y0, y1 = -38, -36, 22
    m.slabs(lx - 4.2, lx + 4.2, y0 - 4, y1 + 4, .0, .03, "d8bd8a")
    for k in range(int((y1 - y0 - 8) / 2)):                # the tilt
        y = y0 + 4 + k * 2
        m.box(lx, y + 1, .85, .1, 1.96, .8, (RED, CREAM)[k % 2]); m.box(lx, y, .7, .16, .16, 1.4, TEAK)
    m.box(lx, (y0 + y1) / 2, 1.32, .18, y1 - y0 - 8, .1, GOLD); W.hard(lx, (y0 + y1) / 2, 0, .3, y1 - y0 - 8, 1.4)
    for s in (-1, 1):
        for k in range(int((y1 - y0 + 8) / 3)):
            y = y0 - 4 + k * 3
            if s > 0 and 24 < y - y0 + 4 < 31:
                continue
            m.box(lx + s * 4.4, y, .55, .14, .14, 1.1, TEAK); m.box(lx + s * 4.4, y + 1.5, .95, .08, 3, .1, TEAK); m.box(lx + s * 4.4, y + 1.5, .5, .08, 3, .1, TEAK)
            W.hard(lx + s * 4.4, y + 1.5, 0, .14, 3, 1.1)
    stand(W, G, -44.0, -7, 0, 90, 26, 5, TEAK, RED, RED, 34, "Lists")
    with W.place(-31.4, -7, 0, -90):                       # royal box
        q = W.pen(G); q.slabs(-4, 4, -1.6, 1.8, 0, .9, TEAK); W.hard(0, .1, 0, 8, 3.4, .9); planks(W, G, -4, 4, -1.6, 1.8, .95, base=False)
        for x in (-3.9, 3.9):
            for y in (-1.5, 1.7):
                q.rod((x, y, .9), (x, y, 3.7), .06, GOLD, 7)
        for k in range(8):
            q.surface([[(-4.2 + k * 1.05, -1.9, 3.5 + d), (-3.15 + k * 1.05, -1.9, 3.5 + d), (-3.15 + k * 1.05, 2, 4.2 + d), (-4.2 + k * 1.05, 2, 4.2 + d)] for d in (0, .07)], (PLUM, GOLD)[k % 2]); q.box(-3.675 + k * 1.05, -1.9, 3.35, 1.05, .05, .34, (PLUM, CREAM)[k % 2])
        q.box(0, -1.62, 1.35, 8, .08, .85, PLUM)
        for x in (-2.6, -.9, .9, 2.6):
            armchair(W, G, x, .4, .95, 0, RED, sit=False)
        for k, x in enumerate((-2.6, .9, 2.6)):
            guest(W, f"Noble_{k}", (x, .35, .92), 180, SIT, ("wave", "clap", "idle")[k], formal=True, solid=False)
        for s in (-1, 1):
            banner(q, s * 4.2, -1.9, 3.1, .8, 2.0, RED, GOLD, emblem=k)
    horse("Horse_Player", lx + .95, y0 + 1.5, 0, 0, "ede3c8", NAVY, GOLD)
    horse("Horse_Foe", lx - .95, y1 - 1.5, 0, 180, INK, RED, CREAM)
    rider("Sir_Bertrand", "Horse_Foe", lx - .95, y1 - 1.5, 180, Coat="8b99a6", Shirt=10, Trim="eba952", Pants="576875", Cape=3, CapeColor=RED, crest=helm(RED), extra=shield(RED), hold=lambda q: (q.rod((0, -.6, -.3), (0, 2.5, -.1), .04, CREAM, 7), q.lathe([(-.31, .1, .1, .2)], GOLD, 8)))
    ln = Pen(); ln.rod((0, -.4, 0), (0, 2.9, 0), .05, CREAM, 8, ) ; ln.rod((0, 2.9, 0), (0, 3.15, 0), .07, GOLD, 7)
    for k in range(9):
        ln.ring(0, .5 + k * .27, 0, .053, .012, RED, "y", 8)
    for k in range(5):
        ln.disc(0, .12 - .03 * k, 0, .17 - .028 * k, .03, GOLD, n=12)
    W.node("Lance", ln, (lx, y0, -3), hide=True)
    goal(W, "joust", (lx + 3.2, y0 + 4, 1.0), "Mount up and joust", "Jousting", node="Horse_Player", foe="Horse_Foe", rider="Sir_Bertrand", hold="Lance", base=[lx + .95, y0 + 1.5, 0], to=[lx + .95, y1 - 1.5, 0], exit=[lx + 3.2, y0 + 4, .1], title="Herald", reach=2.4,
         words="Three tilts against Sir Bertrand the Reasonably Bold! Keep your lance on his red shield as he passes.", cheer=["Victory, %d to %d! Sir Bertrand would like his teeth back.", "Sir Bertrand keeps the day, %d to %d. His horse seems embarrassed for you."])
    person(W, "Squire_Wren", (lx + 3.4, y0 + 6.4, 0), 100, HOLD, "idle", ["Eyes on the red shield all the way in. The horse knows the rest.", "Sir Bertrand has never lost. He has also never won outdoors."], "Wren, squire", hold=spear, Shirt=14, Coat="1a3958", Cut=7, Skin="935940")
    for y in (y0 - 3, y1 + 3):
        for s in (-1, 1):
            flag(m, lx + s * 4.4, y, 0, (RED, NAVY)[s > 0], h=4.6, size=1.5)
    board(m, "THE LISTS", lx + 4.6, y0 - 3, 3.0, 4.2, .8, RED, CREAM, "+x"); [m.rod((lx + 4.5, y0 - 3 + s * 1.9, 0), (lx + 4.5, y0 - 3 + s * 1.9, 2.8), .07, TEAK, 7) for s in (-1, 1)]
    W.room("The lists", -50, -27, -42, 27, -1, 8)


def bow(m):
    for s in (-1, 1):
        m.strand([(0, -.02, 0, .022), (0, .03, s * .35, .018), (0, -.08, s * .68, .012)], CLAY, 6)
        m.rod((0, -.08, s * .68), (0, -.26, 0), .004, CREAM, 4)


def arrow(m):
    m.rod((0, -.35, 0), (0, .45, 0), .011, TEAK, 5); m.rod((0, .45, 0), (0, .55, 0), .02, IRON, 5)
    for k in range(3):
        a = k * tau / 3
        m.surface([[(d * sin(a), -.33, -d * cos(a)), (.05 * cos(a) + d * sin(a), -.33, .05 * sin(a) - d * cos(a)), (.05 * cos(a) + d * sin(a), -.2, .05 * sin(a) - d * cos(a)), (d * sin(a), -.14, -d * cos(a))] for d in (-.002, .002)], RED)


def butts():
    m = W.pen(G)
    ax, ay = 37, -36
    p = Pen(); bow(p); W.node("Bow", p, (ax, ay, -3), hide=True); p = Pen(); arrow(p); W.node("Arrow", p, (ax, ay, -4), hide=True)
    ends = []
    for x, y, z in ((31.5, -18, 1.5), (37, -12, 1.7), (42.5, -16, 1.5), (34.4, -8, 2.2)):
        for s in (-1, 1):
            m.rod((x + s * .75, y + .3, 0), (x + s * .3, y + .25, z + .7), .05, TEAK, 6)
        m.rod((x, y + 1.0, 0), (x, y + .25, z + .5), .05, TEAK, 6)
        m.disc(x, y + .12, z, .86, .24, STRAW, n=20)
        for k, c in enumerate((WHITE, INK, "3f86a8", RED, "eba952")):
            m.disc(x, y - .012 * k, z, .78 - k * .155, .02, c, n=20)
        W.hard(x, y + .3, 0, 1.6, .5, 2.4); ends.append([x, y, z])
    m.slabs(28, 47, -4.6, -3.6, 0, 3.2, STRAW); W.hard(37.5, -4.1, 0, 19, 1, 3.2)
    for k in range(9):
        for j in range(3):
            m.cbox(29 + k * 2.1, -4.7, .5 + j * 1.05, 2.0, .3, .98, tint(STRAW, (.94, 1.04, 1.0)[(k + j) % 3]), .04)
    m.slabs(30, 44, ay + 1.2, ay + 1.35, 0, .02, CREAM)
    for k in range(5):
        x = 31 + k * 3
        m.box(x, ay + 1.5, .5, .1, .1, 1.0, TEAK)
    m.box(37, ay + 1.5, .95, 12.2, .1, .1, TEAK); W.hard(37, ay + 1.5, 0, 12.2, .15, 1)
    goal(W, "shoot", (ax, ay, 1.0), "Take up the bow", "Archery", turn=0, node="Arrow", hold="Bow", ends=ends, r=.78, speed=44, drop=9.8, ammo=6, need=24, what="arrows", title="Marian, archer", words="Six arrows. Aim a little high at the far butts. Twenty four points wins the Golden Arrow.", cheer=["%d points! The Golden Arrow is yours. Please point it at the floor.", "%d points. The straw bales send their thanks."], reach=2.2)
    person(W, "Marian_Archer", (ax + 2.6, ay - .2, 0), 70, STAND, "idle", ["Breathe out, aim above the gold, let go. Do not aim at the gold. The gold expects that.", "The far butt is twenty eight metres. The near one is a confidence builder."], "Marian, archer", extra=lambda b: (b.rod((.12, -.2, .02), (-.12, -.22, .5), .06, CLAY, 8), [b.rod((-.12 + q * .03, -.22, .5), (-.15 + q * .03, -.23, .66), .008, TEAK, 4) for q in range(4)]), Shirt=13, Coat="426634", Knit=LEAF, Cut=16, Hair="a34a28")
    for k in range(3):
        guest(W, f"Archer_{k}", (31.4 + k * 2 + (k > 1) * 6, ay - 1.2 - .5 * (k % 2), 0), 8, STAND, ("idle", "clap", "idle")[k])
    board(m, "ARCHERY", 37, ay - 5.6, 3.1, 5, .8, "426634", CREAM); [m.rod((37 + s * 2.3, ay - 5.5, 0), (37 + s * 2.3, ay - 5.5, 2.8), .07, TEAK, 7) for s in (-1, 1)]; [W.hard(37 + s * 2.3, ay - 5.5, 0, .2, .2, 3) for s in (-1, 1)]
    barrel(W, G, 43.4, ay - .6); [m.rod((43.4 + .12 * cos(k), ay - .6 + .12 * sin(k), .8), (43.4 + .2 * cos(k), ay - .6 + .2 * sin(k), 1.5), .012, (TEAK, RED)[k % 2], 4) for k in range(8)]
    W.room("Archery butts", 26, 50, -43, -3, -1, 8)
    # pelt the tax collector
    tx, ty = 30, 7
    p = Pen(); p.ball(0, 0, 0, .09, RED, 8, 6); p.ball(0, 0, .08, .03, LEAF, 5, 4); W.node("Tomato", p, (tx, ty, -4), hide=True)
    names, e2 = [], []
    for k in range(5):
        x, y, z = tx - 3.2 + k * 1.6, ty + 8 + (k % 2) * 1.3, 0
        q = Pen(); c = (NAVY, PLUM, TEAL, CLAY, INK)[k]
        q.box(0, 0, .75, .8, .06, 1.5, c); q.disc(0, -.0, 1.75, .36, .07, SKINS[k], n=14); q.box(0, -.01, 2.16, .62, .08, .14, INK); q.box(0, -.01, 2.36, .42, .08, .36, INK)
        for s in (-1, 1):
            q.disc(s * .13, -.05, 1.8, .05, .03, INK, n=8); q.rod((s * .05, -.05, 1.62), (s * .18, -.05, 1.66), .03, INK, 5)
        q.box(0, -.05, .8, .34, .03, .4, CREAM); q.text("TAX", 0, -.08, .85, .14, RED, "-y")
        n = f"Taxman_{k}"; W.node(n, q, (x, y, z)); names.append(n); e2.append([x, y, 1.45])
    m.cbox(tx, ty + 1.1, .45, 5, .7, .9, TEAK, .04); W.hard(tx, ty + 1.1, 0, 5, .7, .9)
    for k in range(18):
        m.ball(tx - 2.1 + (k % 9) * .5, ty + .95 + .25 * (k // 9), .98, .09, RED, 7, 5)
    m.slabs(tx - 5, tx + 5, ty + 11, ty + 11.2, 0, 3.4, CANVAS); W.hard(tx, ty + 11.1, 0, 10, .3, 3.4); board(m, "PELT THE TAX COLLECTOR", tx, ty + 10.9, 2.9, 7, .7, RED, CREAM)
    goal(W, "shoot", (tx, ty, 1.0), "Throw tomatoes", "Tomato stall", turn=0, node="Tomato", ends=e2, nodes=names, r=.62, speed=19, drop=9.8, ammo=8, need=5, what="tomatoes", rings=False, splat=["bd3f2d", "c46a6a"], title="Pip, stallholder", words="Five tax collectors, eight tomatoes. No refunds, obviously.", cheer=["All %d down! The treasury wishes to speak to you.", "%d down. The others have raised your taxes."], reach=2.2)
    person(W, "Pip_Stall", (tx + 3.4, ty + .6, 0), 40, WAVE, "wave", ["Fresh tomatoes! Well. Tomatoes!"], "Pip, stallholder", Shirt=11, Coat="ede3c8", Knit=RED, Cut=13, scale=.82, Skin="ffc99c")


def ring():
    m = W.pen(G)
    x, y, r = 40, 30, 6.5
    m.cyl(x, y, 0, .04, r, "d8bd8a", 24)
    for k in range(16):
        a, b = k * tau / 16, (k + 1) * tau / 16
        p, q = (x + r * cos(a), y + r * sin(a)), (x + r * cos(b), y + r * sin(b))
        m.rod((*p, 0), (*p, 1.15), .09, TEAK, 7); m.ball(*p, 1.2, .12, GOLD, 8, 5)
        if k in (11, 12):
            continue
        for z in (.55, 1.0):
            m.rod((*p, z), (*q, z), .05, (RED, CREAM)[z > .6], 6)
        c = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2); W.hard(*c, 0, hypot(p[0] - q[0], p[1] - q[1]), .15, 1.1, (a + b) * 90 / pi + 90)
    p = Pen(); p.surface([[(-.035, 0, .12), (0, .01, .12), (.035, 0, .12), (0, -.01, .12)], [(-.028, 0, .95), (0, .008, .95), (.028, 0, .95), (0, -.008, .95)], [(-.002, 0, 1.08), (0, .001, 1.08), (.002, 0, 1.08), (0, -.001, 1.08)]], "m:dce2ec"); p.box(0, 0, .1, .26, .05, .04, GOLD); p.rod((0, 0, -.1), (0, 0, .1), .018, CLAY, 7); p.ball(0, 0, -.12, .035, GOLD, 7, 5)
    W.node("Blade", p, (x, y, -3), hide=True)
    person(W, "Dame_Ottoline", (x, y + 1.9, .04), 180, dict(STAND, arm=(-4, 40), fore=(11, 70)), "still", ["Left, right and high. That is all of swordplay. The rest is hats.", "Parry when you see my arm move, then strike before I finish laughing."], "Dame Ottoline", hold=lambda q: (q.box(0, .5, -.3, .05, .9, .02, "m:dce2ec"), q.box(0, .06, -.3, .24, .05, .05, GOLD)), Shirt=8, Coat="8b99a6", Trim="eba952", Pants="576875", Cape=4, CapeColor=TEAL, Cut=2, Hair="e1ae5e", solid=False)
    goal(W, "duel", (x, y - .6, 1.04), "Duel Dame Ottoline", "Sword fighting", turn=0, foe="Dame_Ottoline", hold="Blade", title="Dame Ottoline", words="First to three, if you please. Watch my sword arm.", jeers=["One for me! You parried beautifully, just somewhere else.", "Ha! The other left.", "Touch! I shall write to your mother."], yelps=["Oof! Rather good.", "Ow! Yes. That counts.", "A hit! Do that again and I shall be cross."], cheer=["Enough! The ring is yours, and so is my second best sword.", "Mine, I think. Same time after lunch?"], reach=1.9)
    stand(W, G, x, y + 8.4, 0, 0, 13, 3, TEAK, TEAL, TEAL, 14, "Ring")
    board(m, "SWORD RING", x + 5.4, y - 8, 2.9, 4.4, .8, TEAL, CREAM); [(m.rod((x + 5.4 + s * 2, y - 7.9, 0), (x + 5.4 + s * 2, y - 7.9, 2.6), .07, TEAK, 7), W.hard(x + 5.4 + s * 2, y - 7.9, 0, .2, .2, 3)) for s in (-1, 1)]
    W.room("Sword ring", 32, 50, 22, 43, -1, 6)


def catapult():
    m = W.pen(G)
    with W.place(-38, 34):
        q = W.pen(G)
        for s in (-1, 1):
            q.cbox(s * .8, 0, .55, .22, 3.6, .24, TEAK, .03); q.rod((s * .8, -1.0, .6), (s * .8, .2, 1.9), .09, TEAK, 6); q.rod((s * .8, 1.1, .6), (s * .8, .2, 1.9), .09, TEAK, 6)
            for y in (-1.4, 1.4):
                q.disc(s * 1.05, y, .5, .5, .14, CLAY, "x", 14); q.disc(s * 1.13, y, .5, .14, .06, GOLD, "x", 10)
        q.rod((-.9, .2, 1.85), (.9, .2, 1.85), .1, IRON, 8); W.hard(0, 0, 0, 2.3, 3.8, 1.5)
        a = Pen(); a.rod((0, .9, 0), (0, -2.3, 0), .09, TEAK, 7); a.spin(0, -2.35, -.02, [(0, .1), (.16, .34), (.18, .3), (.06, .1)], CLAY, 10); a.cbox(0, .95, -.1, .6, .5, .5, STONE, .04); W.node("CatapultArm", a, (0, .2, 1.85), rot=(.32, 0))
        p = Pen(); p.oval(0, 0, .2, .3, .3, .24, "e8834a", n=12, m=7); p.cyl(0, 0, .4, .52, .04, OLIVE, 6); W.node("Pumpkin", p, (0, -2.0, 1.3))
    for k in range(5):
        for j in range(3 - k % 2):
            m.cbox(-41 + k * 1.5, 57, .5 + j, 1.45, 1.0, .98, tint(STRAW, (.95, 1.05)[(k + j) % 2]), .05)
    W.hard(-38, 57, 0, 7.6, 1.2, 3); m.disc(-38, 56.3, 2.0, 1.3, .1, RED, n=20); m.disc(-38, 56.24, 2.0, .85, .1, CREAM, n=20); m.disc(-38, 56.18, 2.0, .4, .1, RED, n=16)
    goal(W, "scene", (-36.2, 33, 1.1), "Pull the catapult pin", "Pumpkin catapult", length=8, spots=[[-38, 56, 2.0]], title="Catapult", reach=2.2, steps=[[0, "say", "Guy of Sling", "Stand clear! Further. Further. Are you attached to that foot?"], [1.8, "sound", "clunk"], [1.9, "turn", "CatapultArm", "x", -105, .35], [1.9, "move", "Pumpkin", [0, 9, 7], .7], [2.6, "drop", "Pumpkin", [0, 15, -6.2], .9], [3.5, "fx", "foam", 0], [3.5, "fx", "confetti", 0], [3.5, "sound", "boom"], [3.5, "hide", "Pumpkin"], [4.0, "say", "Guy of Sling", "Soup! Glorious, distant soup!"]])
    person(W, "Guy_of_Sling", (-35.0, 35.6, 0), 130, STAND, "idle", ["It throws a pumpkin twenty four metres. We have never needed it to.", "The last one is still up there somewhere. Wear a hat."], "Guy of Sling", Shirt=5, Coat="576875", crest=helm(AMBER), beard=1)
    crates(W, G, -42.5, 33, 0, 3, 9); [m.oval(-42 + .7 * cos(k * 2.1), 30.6 + .5 * sin(k * 2.1), .22, .28, .28, .22, "e8834a", n=10, m=6) for k in range(4)]
    W.hard(-42, 30.6, 0, 1.6, 1.4, .5)
    # stables
    with W.place(-30, 51, 0, 0):
        q = W.pen(G); q.slabs(-7, 7, 3.4, 3.7, 0, 3.4, TEAK); W.hard(0, 3.55, 0, 14, .3, 3.4)
        for k in range(5):
            x = -7 + k * 3.5; q.slabs(x - .12, x + .12, -1.4, 3.5, 0, 1.7, TEAK); q.box(x, -1.4, 1.6, .24, .24, 3.2, CLAY); W.hard(x, 1, 0, .24, 5, 1.8)
        for k in range(4):
            q.slabs(-6.8 + k * 3.5, -3.7 + k * 3.5, -1.2, 3.3, .0, .04, STRAW)
        gable(W, G, -7, 7, -1.6, 3.8, 3.3, 1.8, BRICK, over=.6, end=TEAK)
        for k, (n, c) in enumerate((("Biscuit", "c9763f"), ("Duchess", "ede3c8"), ("Gravy", "5a4238"))):
            x = -5.25 + k * 3.5
            horse(n, x, .9, 0, 180, c); W.hard(x, 1.2, 0, .7, 2.0, 1.8)
            goal(W, "pet", (x, -1.4, 1.6), "Pat " + n, "Stables", node=n, reach=1.8, sound="hoof", words=n + [" snorts. From a horse that is practically a hug.", " accepts this as her due.", " eats your sleeve. Politely."][k])
        person(W, "Groom_Ana", (5.4, .6, 0), 170, STAND, "idle", ["Duchess outranks me. She has papers."], "Ana, groom", Shirt=7, Coat="71813a", Hat=10, HatColor=AMBER, Skin="ad6849")
        board(q, "ROYAL STABLES", 0, -1.75, 3.0, 6, .7, BRICK, CREAM)
    W.room("Royal stables", -37.5, -22.5, 47, 56, -1, 5)


# ---------------------------------------------------------------- the keep
def keep():
    m, r = W.pen(K), W.pen(KR)
    y0, y1, yc = 26, 54, 40
    m.slabs(-20.6, 20.6, y0 - .6, y1 + .6, 0, F - .06, tint(ROCK, .88))
    kw = dict(z=F, out=ROCK, keys=True)
    wall(W, K, (-20, y0), (-10, y0), h=WH, holes=[win(5, 2.2)], **kw); wall(W, K, (10, y0), (20, y0), h=WH, holes=[win(5, 2.2)], **kw)
    wall(W, K, (20, y0), (20, y1), h=WH, holes=[win(5), win(10), win(18), win(23)], **kw); wall(W, K, (20, y1), (10, y1), h=WH, holes=[win(5, 2.2)], **kw)
    wall(W, K, (-10, y1), (-20, y1), h=WH, holes=[win(5, 2.2)], **kw); wall(W, K, (-20, y1), (-20, y0), h=WH, holes=[win(5), win(10), win(18), win(23)], **kw)
    wall(W, K, (-10, y0), (10, y0), h=KH, t=.5, holes=[dict(at=10, w=3.4, z1=3.9, kind="door", name="KeepDoor", label="great doors", col=CLAY, glass=False), win(4, 1.6, 1.6, 4.4), win(16, 1.6, 1.6, 4.4), win(10, 3.0, 5.4, 8.0)], **kw)
    wall(W, K, (10, y1), (-10, y1), h=KH, t=.5, holes=[win(4.5, 1.6, 4.6, 8), win(15.5, 1.6, 4.6, 8)], **kw)
    for s in (-1, 1):
        wall(W, K, (s * 10, y0), (s * 10, y1), z=F, h=WH, both=True, holes=[dict(at=8, w=2.2, z1=3.0, kind="arch"), dict(at=21, w=2.2, z1=3.0, kind="arch")])
        wall(W, K, *(((-10, y1), (-10, y0)) if s < 0 else ((10, y0), (10, y1))), z=F + WH, h=KH - WH, out=ROCK, dado=None, holes=[dict(at=4 + k * 5, w=1.5, z0=1.2, z1=3.2, kind="win") for k in range(5)])
        wall(W, K, *(((-20, yc), (-10, yc)) if s < 0 else ((10, yc), (20, yc))), z=F, h=WH, both=True)
        x0, x1 = sorted((s * 10, s * 20))
        for a, b in ((y0, yc), (yc, y1)):
            ceiling(W, KR, x0, x1, a, b, F + WH, 1.8, beam=CLAY); brass_lamp(W, KR, s * 15, (a + b) / 2 - 2.6, F + WH, 1.4, 9, .7); brass_lamp(W, KR, s * 15, (a + b) / 2 + 3.2, F + WH, 1.2, 9, .7)
        parapet(W, KR, x0, x1, y0, y1, F + WH + .12, ROCK, CREAM, .8)
        for k in range(8):
            r.box(s * 20, y0 + 2 + k * 3.4, F + WH + 1.5, .42, 1.3, .9, ROCK)
        tower(s * 20, y0 + .4, 2.3, 10.5, K, c=(RED, TEAL)[s > 0]); tower(s * 20, y1, 2.3, 10.5, K, c=(AMBER, RED)[s > 0])
    ceiling(W, KR, -10, 10, y0, y1, F + KH, 2.3, beam=CLAY, along="x")
    gable(W, KR, -10, 10, y0, y1, F + KH + .12, 5.2, ROOFGREEN, along="y", over=.7, end=ROCK)
    flag(r, 0, y0 + 1, F + KH + 5.2, RED, h=3, size=2.2); r.disc(0, y0 - .2, F + KH + 2.1, 1.2, .16, NAVY, n=24); r.ring(0, y0 - .3, F + KH + 2.1, 1.2, .08, GOLD, "y", 24)
    for k in range(5):
        r.lathe([(F + KH + 1.75, .12, .1, y0 - .34, -.56 + k * .28), (F + KH + 2.5 + .12 * (2 - abs(k - 2)), .01, .01, y0 - .34, -.56 + k * .28)], GOLD, 5)
    r.box(0, y0 - .34, F + KH + 1.72, 1.4, .14, .22, GOLD)
    for x in (-13, 13):                                    # steps, banners, guards
        banner(m, x - .0, y0 - .45, 5.1, 1.5, 3.4, PLUM, GOLD, emblem=1)
    for x, e in ((-7.8, 0), (7.8, 1)):
        banner(m, x, y0 - .5, 8.6, 1.7, 4.0, RED, GOLD, emblem=e)
    stairs(W, K, 0, y0 - 2.4, 0, F, 2.1, 7, rails=(0, 0), c=CREAM, side=ROCK, carpet=RED)
    m.slabs(-3.6, 3.6, y0 - .7, y0 + .3, 0, F, CREAM); W.hard(0, y0 - .2, 0, 7.2, 1.1, F)
    for s in (-1, 1):
        person(W, f"Guard_{'LR'[s > 0]}", (s * 2.9, y0 - .9 - 2.0, 0), 180, HOLD, "still", [("Nobody may enter. Except visitors. And cheese.", "I have stood here nine years. I have a favourite pigeon.")[s > 0]], ("Guard on the left", "Guard on the right")[s > 0], hold=spear, Shirt=10, Coat="8b99a6", Trim="bd3f2d", Pants="576875", crest=helm((RED, TEAL)[s > 0]))
        torch(K, s * 4.6, y0 - .3, F + 2.6)
    # great hall
    tiles(W, K, -10, 10, y0 + .25, y1 - .25, F, CREAM, tint(ROCK, .8), 1.25, border=BRICK)
    for x0, x1, a, b, c in ((-20, -10.0, y0, yc, TEAK), (-20, -10.0, yc, y1, CLAY), (10.0, 20, y0, yc, "a98a63"), (10.0, 20, yc, y1, TEAK)):
        planks(W, K, x0, x1, a, b, F, c)
    with W.place(0, 0, F):
        q = W.pen(K)
        q.slabs(-1.5, 1.5, y0 + .4, 48.8, 0, .02, RED)
        for s in (-1, 1):
            q.slabs(*sorted((s * 1.36, s * 1.5)), y0 + .4, 48.8, .02, .03, GOLD)
            for k in range(4):
                y = y0 + 4 + k * 5
                column(q, s * 8.2, y, 0, KH - .2, .42, CREAM, 12); W.hard(s * 8.2, y, 0, .9, .9, 5)
                banner(q, s * 7.72, y, 6.6, 1.1, 2.6, (RED, TEAL, PLUM, AMBER)[k], CREAM, "-x" if s > 0 else "+x", k)
            for k in range(2):
                chandelier(W, KR, 0, y0 + 8 + k * 10, KH, 1.5, 3.2, 2.2, 15) if s > 0 else None
            # banquet tables down each side
            table(W, K, s * 5.0, 36, 0, 90, 11, 1.1, CLAY, CLAY, cloth=CREAM)
            with W.place(s * 5.0, 36, 0, 90):
                feast(W.pen(K), 0, 0, .78, 10.4, 3 + s)
            for j, x in enumerate((s * 6.1, s * 3.9)):
                q.cbox(x, 36, .42, .4, 10.6, .08, TEAK, .02); W.hard(x, 36, 0, .4, 10.6, .46); [q.box(x, 36 + e, .2, .3, .12, .4, CLAY) for e in (-4.6, 0, 4.6)]
            seat(W, s * 3.9, 33, .5, "Join the banquet", 90 * -s)
            for j in range(4):
                guest(W, f"Court_{'LR'[s > 0]}{j}", (s * 6.1, 32.2 + j * 2.5, 0), 90 * s, SIT, ("sip", "idle", "clap", "idle")[j], hold=flute if j == 0 else None, solid=False, **({"crest": hennin((ROSE, TEAL)[j % 4 == 1])} if j % 2 else {"Hat": 7, "HatColor": (PLUM, RED)[s > 0]}), Coat=(PLUM, TEAL, RED, AMBER)[j])
        # dais, thrones, canopy
        for k, (w2, yy) in enumerate(((6.4, 48.0), (5.8, 48.6))):
            q.slabs(-w2, w2, yy, 53.7, k * .2, (k + 1) * .2, (ROCK, CREAM)[k]); W.hard(0, (yy + 53.7) / 2, k * .2, 2 * w2, 53.7 - yy, .2)
        q.slabs(-1.5, 1.5, 47.95, 52.8, .4, .42, RED); q.slabs(-1.5, 1.5, 47.95, 48.6, .2, .22, RED)
        for x, c, sc in ((-1.35, RED, 1.15), (1.35, PLUM, 1.0)):
            q.cbox(x, 52.0, .4 + .25, 1.15, 1.0, .5, GOLD, .05); q.cbox(x, 51.95, .95, .95, .85, .16, c, .05); q.cbox(x, 52.5, .4 + sc, 1.15, .2, 2.0 * sc, GOLD, .05); q.box(x, 52.38, .55 + sc, .85, .04, 1.5 * sc, c)
            for s in (-1, 1):
                q.cbox(x + s * .55, 52.0, 1.15, .14, .9, .14, GOLD, .03); q.ball(x + s * .52, 52.5, .5 + 2 * sc, .13, GOLD, 8, 6)
            W.hard(x, 52.1, .4, 1.2, 1.1, .6); W.hard(x, 52.5, .4, 1.2, .25, 2.2)
        goal(W, "seat", (1.35, 51.9, 1.12), "Sit on the spare throne", "Throne", turn=180.0, reach=2.0)
        for s in (-1, 1):
            q.rod((s * 3.2, 53.4, .4), (s * 3.2, 53.4, 5.6), .07, GOLD, 7); q.rod((s * 3.2, 50.6, 5.2), (s * 3.2, 53.4, 5.6), .05, GOLD, 6)
            for k in range(5):
                a0, a1 = s * (1.9 + k * .28), s * (1.9 + (k + 1) * .28)
                q.box((a0 + a1) / 2, 53.45, 3.0, .28, .08 + .06 * (k % 2), 5.2, tint(RED, (.9, 1.1)[k % 2]))
        q.slabs(-3.4, 3.4, 50.5, 53.6, 5.5, 5.75, PLUM); q.slabs(-3.5, 3.5, 50.4, 50.55, 5.2, 5.8, GOLD)
        q.box(0, 53.5, 3.2, 3.8, .06, 4.4, PLUM); q.disc(0, 53.44, 4.2, .8, .04, GOLD, n=20)
        court(q)
        regalia(); bedchamber(); armoury(); royal_kitchen()
    for n, b in (("Great hall", (-10, 10, y0, y1, 0, 10)), ("Regalia room", (-20, -10, y0, yc, 0, 5)), ("King's bedchamber", (-20, -10, yc, y1, 0, 5)), ("Armoury", (10, 20, y0, yc, 0, 5)), ("Royal kitchen", (10, 20, yc, y1, 0, 5))):
        W.room(n, *b)


def court(q):
    """King, queen, chancellor and the four ridiculous ceremonies."""
    person(W, "King_Osric", (-1.35, 50.7, .4), 180, HOLD, "idle", ["We are the King. We are told this means a lot of standing about.", "Choose a ceremony from the Chancellor's book. We recommend the cheese.", "Is it lunch? Is there a ceremony for lunch?"], "King Osric the Adequate", hold=lambda p: (p.rod((0, .04, -.75), (0, .04, .25), .02, GOLD, 7), p.ball(0, .04, .3, .07, RED, 8, 6)), Shirt=16, Coat="bd3f2d", Trim="eba952", Pants="6d3558", Cape=3, CapeColor=RED, Hat=13, beard=2, Hair="a8a2a1", Neck=2, Skin="f2b98f", scale=1.06)
    person(W, "Queen_Maude", (3.0, 50.4, .4), 170, STAND, "idle", ["I run the kingdom on Mondays. He does the waving.", "If he sneezes, bow. Everybody bows. It is easier."], "Queen Maude", skirt=(.7, .2, "447873"), Coat="447873", Trim="eba952", Shirt=1, Hat=13, Cut=19, long=True, Neck=4, Ear=4, Cape=2, CapeColor=PLUM, Skin="73432f", Hair="302428")
    person(W, "Chancellor_Pym", (-5.0, 46.6, 0), 120, HOLD, "idle", ["Four ceremonies are scheduled today, none of them necessary.", "First see the Herald by the door. One cannot be knighted without a title."], "Chancellor Pym", hold=clipboard, Shirt=6, Coat="221d28", Outer=2, OuterColor=INK, Neck=2, Specs=6, Cut=17, Skin="ffc99c")
    person(W, "Jester_Quill", (4.8, 46.4, 0), 200, WAVE, "dance", ["Knock knock. No, really, somebody is at the drawbridge."], "Quill, jester", Shirt=14, Coat="447873", Trim="eba952", Knit=RED, Pants="bd3f2d", crest=jester, scale=.92)
    person(W, "Bishop_Bunn", (-3.4, 50.2, .4), 165, STAND, "idle", ["Bless you. Bless this. Bless the cheese, twice."], "Bishop Bunn", skirt=(.66, .08, CREAM), Shirt=1, Coat="f7f1dc", Trim="eba952", crest=mitre, Cape=1, CapeColor=PLUM, beard=1, Hair="a8a2a1")
    for s in (-1, 1):
        person(W, f"Trumpet_{'LR'[s > 0]}", (s * 6.9, 47.0, 0), 180, dict(STAND, arm=(-4, 70), fore=(11, 50)), "still", talk=False, hold=horn, Shirt=8, Coat="bd3f2d", Trim="eba952", Pants="f7f1dc", Hat=7, HatColor=RED)
    person(W, "Herald_Gwil", (-2.6, 28.4, 0), 70, HOLD, "idle", ["Have you a title? Everybody has a title. I have seven."], "Gwil, herald", hold=horn, Shirt=9, Coat="1a3958", Trim="eba952", Hat=7, HatColor=NAVY, Pants="f7f1dc", Skin="935940")
    goal(W, "quiz", (-1.2, 28.6, 1.1), "Choose your title", "Herald", title="Gwil, herald", words="Nobody passes untitled! By what name shall I bellow you?", save="title", need=1, cheer=["Make way for {title}, arriving in {look}!", ""], reach=1.7,
         asks=[["Pick one. They are all available, for reasons.", ["Sir Loin of Beef", "Dame of Thrones", "Baron Wasteland", "The Grand Fromage"], -1, ["Sir Loin! Rare. Well done.", "Dame of Thrones! Mind the stairs.", "Baron Wasteland! Rather a lot of land, I am told.", "The Grand Fromage! The cheese will be jealous."]]])
    q.rod((-4.1, 45.6, 0), (-4.1, 45.6, 1.0), .05, GOLD, 8); q.cyl(-4.1, 45.6, 0, .05, .26, GOLD, 12); q.box(-4.1, 45.6, 1.08, .75, .5, .08, TEAK, tilt_x=-.3); q.box(-4.1, 45.58, 1.14, .62, .4, .04, CREAM, tilt_x=-.3); W.hard(-4.1, 45.6, 0, .6, .5, 1.1)
    sw = Pen(); sw.box(0, .45, 0, .07, .95, .02, "m:dce2ec"); sw.box(0, 0, 0, .3, .05, .05, GOLD); sw.rod((0, 0, 0), (0, -.2, 0), .022, CLAY, 7); W.node("StateSword", sw, (-.5, 48.9, 1.5), hide=True)
    courtiers = [f"Court_{a}{j}" for a in "LR" for j in range(4)]
    everybody = lambda t, act, who: [[t, "act", n, act] for n in who]
    fan = ["Trumpet_L", "Trumpet_R"]
    tune = [67, 67, 67, 72, 0, 72, 76, 0, 79, 0, 76, 79, 84]
    goal(W, "scene", (-.1, 47.2, 1.1), "Kneel to be knighted", "Knighting", length=17, spots=[[0, 47, 3.2]], title="Knighting", reach=1.7, steps=[[0, "tune", "organ", tune, .16], [2.4, "say", "Chancellor Pym", "Pray silence for {title}, who has come in {look}. Nobody is to laugh."], [5.4, "show", "StateSword"], [5.4, "move", "King_Osric", [1.0, -.9, 0], 1.0], [6.6, "say", "King Osric", "One shoulder."], [6.6, "turn", "StateSword", "y", 50, .5], [8.0, "say", "King Osric", "The other shoulder."], [8.0, "turn", "StateSword", "y", -90, .7], [9.6, "say", "King Osric", "And the hat. Sorry. Was that attached?"], [9.6, "sound", "clang"], [11.8, "say", "King Osric", "Arise, {title}, Knight of the Slightly Rectangular Table!"]] + everybody(11.8, "cheer", courtiers[:6] + ["Jester_Quill"]) + [[12.0, "fx", "confetti", 0], [12.0, "sound", "fanfare"]])
    ch = Pen(); ch.disc(0, 0, .62, .62, .34, "eba952", "x", 24); ch.disc(0, 0, .62, .64, .26, "dcb04a", "x", 24)
    for k in range(5):
        ch.disc(.175, .34 * cos(k * 1.3), .62 + .34 * sin(k * 1.3), .07 + .02 * (k % 2), .02, "b98a2a", "x", 9); ch.disc(-.175, .3 * cos(k * 1.5 + 1), .62 + .3 * sin(k * 1.5 + 1), .08, .02, "b98a2a", "x", 9)
    W.node("RoyalCheese", ch, (0, 30.2, .02), hide=True)
    goal(W, "scene", (-4.1, 44.6, 1.1), "Begin the Blessing of the Cheese", "Blessing of the Cheese", length=19, spots=[[0, 46.4, 2.6]], title="", reach=1.4, steps=[[0, "say", "Chancellor Pym", "All rise for the Cheese. Sir, you are standing in its way."], [.2, "show", "RoyalCheese"], [1.0, "tune", "organ", [60, 64, 67, 64, 60, 64, 67, 64, 59, 62, 67, 62, 60, 0, 60], .34], [1.2, "move", "RoyalCheese", [0, 15.6, 0], 6.5], [1.2, "turn", "RoyalCheese", "x", -1440, 6.5]] + everybody(3.0, "bow", courtiers[:4] + ["Guard_L"]) + [[7.8, "move", "Bishop_Bunn", [2.4, -2.6, -.4], 1.2], [8.2, "say", "Bishop Bunn", "O Cheese. Firm in body. Full of holes, like our finances."], [11.4, "act", "King_Osric", "bow"], [11.4, "act", "Queen_Maude", "bow"], [11.6, "say", "King Osric", "It looked at Us."], [14.2, "say", "Bishop Bunn", "Go in cheese."], [14.4, "fx", "confetti", 0], [14.4, "sound", "fanfare"]])
    cu = Pen(); cu.cbox(0, 0, .12, .7, .7, .24, PLUM, .1); [cu.ball(a * .34, b * .34, .12, .06, GOLD, 7, 5) for a in (-1, 1) for b in (-1, 1)]; W.node("Cushion_Old", cu, (5.9, 49.6, 1.0))
    cu = Pen(); cu.cbox(0, 0, .12, .7, .7, .24, PLUM, .1); [cu.ball(a * .34, b * .34, .12, .06, GOLD, 7, 5) for a in (-1, 1) for b in (-1, 1)]; W.node("Cushion_New", cu, (5.9, 46.0, 1.0), hide=True)
    plinth(q, 5.9, 49.6, .2, .8, .8, CREAM); W.hard(5.9, 49.6, .2, .8, .8, .8)
    goal(W, "scene", (4.0, 47.0, 1.1), "Begin the Changing of the Cushion", "Changing of the Cushion", length=17, spots=[[5.9, 49.4, 2.2]], title="", reach=1.4, steps=[[0, "say", "Chancellor Pym", "The Changing of the Cushion. The old cushion has served for one whole day."], [.2, "tune", "organ", [55, 0, 55, 0, 60, 0, 62, 0, 64, 0, 62, 0, 60], .3], [3, "show", "Cushion_New"], [3, "move", "Cushion_Old", [0, 0, 1.0], 1.6], [4.8, "move", "Cushion_New", [0, 0, 1.0], 1.2], [6.2, "move", "Cushion_New", [0, 3.6, -1.0], 2.2], [6.2, "move", "Cushion_Old", [0, -3.6, 0], 2.2], [8.8, "say", "King Osric", "They are the same cushion."], [11.2, "say", "Chancellor Pym", "Majesty, that is what makes it a ceremony."]] + everybody(11.4, "clap", courtiers) + [[13.4, "fx", "confetti", 0], [13.4, "sound", "fanfare"]])
    goal(W, "scene", (-1.4, 48.4, 1.5), "Offer the King some pepper", "The Royal Sneeze", length=14, spots=[[-1.35, 50.2, 1.9]], title="", reach=1.5, steps=[[0, "say", "King Osric", "Pepper? How thoughtf... how though... ah..."], [1.5, "act", "King_Osric", "fume"], [3.2, "say", "King Osric", "AH..."], [4.8, "say", "King Osric", "CHOO!"], [4.8, "sound", "boom"], [4.8, "fx", "foam", 0], [4.8, "turn", "King_Osric", "x", -24, .15], [5.1, "turn", "King_Osric", "x", 24, .5]] + everybody(5.4, "bow", courtiers + ["Queen_Maude", "Chancellor_Pym", "Jester_Quill", "Bishop_Bunn"]) + [[6.4, "say", "The entire court", "Long live the King!"], [9.0, "say", "Chancellor Pym", "That is the seventh this week. It is now technically a public holiday."], [9.2, "sound", "fanfare"]])


def regalia():
    with W.place(-15, 33):
        q = W.pen(K)
        for x, y, a in ((-3.2, 3.6, 0), (0, 3.6, 0), (3.2, 3.6, 0), (-3.2, -1, 0), (0, -1, 0)):
            case(W, K, x, y, 0, 1.3, .9, .9, PLUM)
        for k, c in enumerate((GOLD, GOLD, "m:dce2ec")):
            x = -3.2 + k * 3.2
            q.cyl(x, 3.6, .9, 1.0, .24, RED, 14); q.ring(x, 3.6, 1.08, .19, .035, c, n=16)
            for j in range(6):
                a = j * tau / 6; q.lathe([(1.08, .04, .04, 3.6 + .19 * sin(a), x + .19 * cos(a)), (1.3 + .06 * k, .006, .006, 3.6 + .2 * sin(a), x + .2 * cos(a))], c, 5); q.ball(x + .2 * cos(a), 3.6 + .2 * sin(a), 1.31 + .06 * k, .025, (RED, TEAL, AMBER)[k], 6, 4)
        q.rod((-3.6, -1, 1.0), (-2.8, -1, 1.0), .025, GOLD, 7); q.ball(-2.75, -1, 1.0, .07, RED, 8, 6); q.ball(0, -1, 1.06, .15, GOLD, 12, 8); q.box(0, -1, 1.28, .04, .04, .16, GOLD); q.box(0, -1, 1.3, .12, .04, .04, GOLD)
        goal(W, "say", (-1.6, 2.3, 1.2), "Read the regalia cards", "Regalia", words=["Coronation Crown. Worn once. Too big.", "Second Crown. Worn for gardening.", "Silver Crown. For when the gold one is in the wash.", "The Sceptre of Pointing. Used mainly for maps.", "The Orb. Nobody remembers what it is for. Polished daily."], reach=2.2)
        person(W, "Keeper_Nell", (2.6, 1.2, 0), 150, STAND, "idle", ["Please do not breathe on the Orb.", "The Queen's crown has a pocket. For biscuits."], "Nell, keeper of shiny things", Shirt=12, Coat="ede3c8", Knit=PLUM, Cut=11, Specs=1, Skin="bf7651")
        picture(W, K, 0, 6.7, 2.6, 0, 2.2, 1.5, 3); picture(W, K, -4.75, 2, 2.6, 90, 1.6, 1.3, 7); rug(W, K, 0, 1.3, 0, 0, 5, 2.4, PLUM); bench(W, K, 2.6, -5.6, 0, 180); plant(W, K, -4.2, -6.2, 0, 1.6, CREAM)


def bedchamber():
    with W.place(-15, 47):
        q = W.pen(K)
        bed(W, K, -1.2, 4.9, 0, 0, 2.6, RED, GOLD)
        for x in (-2.7, .3):
            for y in (3.7, 6.2):
                q.rod((x, y, 0), (x, y, 2.9), .07, TEAK, 8); q.ball(x, y, 2.95, .1, GOLD, 8, 5)
        q.slabs(-2.9, .5, 3.5, 6.4, 2.8, 2.95, PLUM); q.slabs(-2.95, .55, 3.45, 3.55, 2.45, 2.95, GOLD)
        nightstand(W, K, 1.0, 6.2); fireplace(W, K, -4.6, -1.0, 0, 90, "KingFire"); armchair(W, K, -2.6, -.2, 0, 60, RED); bookcase(W, K, 4.5, 4.2, 0, -90, 2.4, 2.6)
        bath(W, K, 2.6, -4.6, 0, 0, "RoyalBath"); basin(W, K, -2.6, -6.55, 0, 180); rug(W, K, -1.2, 1.2, 0, 0, 4.4, 2.6, NAVY)
        d = Pen(); d.oval(0, 0, .18, .16, .12, .13, "eba952", n=10, m=7); d.ball(.14, 0, .34, .1, "eba952", 9, 6); d.rod((.22, 0, .33), (.31, 0, .31), .035, "e8834a", 6); d.lathe([(.42, .05, .05, 0, .14), (.5, .07, .07, 0, .14)], GOLD, 6); W.node("RoyalDuck", d, (2.6, -4.6, .6))
        goal(W, "pet", (2.6, -3.7, .9), "Salute the royal duck", "Royal duck", node="RoyalDuck", reach=1.7, sound="chime", words="Admiral Quack returns the salute. He outranks the Navy.")
        person(W, "Valet_Hugh", (2.2, 1.2, 0), 130, SERVE, "idle", ["His Majesty's slippers are announced before they are worn."], "Hugh, valet", Shirt=6, Outer=6, OuterColor=INK, Coat="fff4da", Cut=15)
        picture(W, K, 2.6, 6.7, 2.7, 0, 1.3, 1.6, 3)


def armoury():
    with W.place(15, 33):
        q = W.pen(K)
        for k, (x, y, a, c) in enumerate(((-3.4, 5.6, 180, RED), (0, 5.6, 180, TEAL), (3.4, 5.6, 180, AMBER))):
            q.cyl(x, y, 0, .2, .55, TEAK, 14); person(W, f"Armour_{k}", (x, y, .2), a, HOLD, "still", talk=False, hold=spear, Shirt=10, Coat="8b99a6", Trim="eba952", Pants="576875", Skin="576875", Hair="576875", gloves="576875", crest=lambda h, c=c: (helm(c)(h), h.lathe([(-.08, .28, .26), (.2, .315, .29)], IRON, 14), h.box(0, .3, .16, .4, .03, .04, INK)))
        for k in range(8):
            y = -5 + k * 1.1; q.rod((4.72, y, .4), (4.72, y, 3.4), .03, TEAK, 6); q.lathe([(3.4, .09, .03, y, 4.72), (3.75, .004, .004, y, 4.72)], IRON, 6)
        for z in (.8, 2.6):
            q.box(4.8, -1.2, z, .1, 9, .12, CLAY)
        W.hard(4.75, -1.2, 0, .3, 9, 3)
        for k in range(4):
            y = -5 + k * 2.2; q.disc(-4.75, y - .0, 3.6, .55, .08, (RED, TEAL, AMBER, PLUM)[k], "x", 18) if k != 2 else None
        goal(W, "wardrobe", (0, 4.2, 1.2), "Borrow a suit of armour", "Armoury", looks=["plate armour, one size too brave", "chain mail that jingles the national anthem", "a breastplate with somebody's lunch in it"], reach=2.2, sound="clang")
        table(W, K, -.4, -1.6, 0, 0, 3.2, 1.1, CLAY, CLAY)
        for k in range(4):
            q.box(-1.6 + k * .8, -1.6, .8, .07, .9, .03, "m:dce2ec"); q.box(-1.6 + k * .8, -1.95, .8, .26, .05, .05, GOLD)
        person(W, "Armourer_Tib", (-2.8, -2.6, 0), -50, STAND, "idle", ["This one belonged to Sir Percy the Small. It fits a cat."], "Tib, armourer", Shirt=5, Coat="935348", apron=CLAY, Cut=7, beard=1, Skin="935940")
        crates(W, K, 2.6, -5.6, 0, 3, 12); barrel(W, K, -4.0, -5.8)


def royal_kitchen():
    with W.place(15, 47):
        q = W.pen(K)
        kitchen(W, K, 1.0, 6.35, 0, 0, 7, BRICK, name="RoyalStove", cups=False); fridge(W, K, -4.0, 6.0, 0, 0, "RoyalFridge")
        table(W, K, .4, 1.6, 0, 0, 4.4, 1.5, TEAK, CLAY, .9); feast(q, .4, 1.6, .92, 3.8, 21)
        person(W, "Cook_Marrow", (.4, 3.4, 0), 180, SERVE, "cook", ["Forty pies a day. He eats the lids.", "The Cheese is NOT food. I have been told twice."], "Marrow, royal cook", apron=WHITE, chefhat=True, Shirt=4, Coat="c46a6a", Skin="73432f")
        q.slabs(4.0, 4.9, -5.6, -2.6, 0, 1.0, BRICK); q.slabs(4.1, 4.9, -5.2, -3.0, 1.0, 2.2, SEAL); q.slabs(4.0, 4.9, -5.6, -2.6, 2.2, 2.6, BRICK); [q.slabs(4.0, 4.9, a, b, 1.0, 2.2, BRICK) for a, b in ((-5.6, -5.2), (-3.0, -2.6))]; W.hard(4.45, -4.1, 0, .9, 3, 2.6)
        q.spin(4.5, -4.1, 1.0, [(0, .5), (.2, .6), (.5, .3)], "g:ff8a3a", 8); W.light(3.6, -4.1, 1.8, 1.2, 5, "ff9a4c")
        sp = Pen(); sp.rod((0, -1.1, 0), (0, 1.1, 0), .03, IRON, 6); sp.oval(0, 0, 0, .24, .42, .22, "c9763f", n=11, m=7); [sp.rod((0, s * .34, 0), (.16, s * .5, .05), .06, "c9763f", 6) for s in (-1, 1)]; W.node("RoyalSpit", sp, (3.7, -4.1, 1.25))
        goal(W, "toggle", (2.8, -4.1, 1.2), "Turn the spit", "Royal kitchen", off="Leave the roast", spin=[["RoyalSpit", "z", 1.4]], sound="whoosh", reach=1.8, words="Four hours at a slow turn. You have done three seconds. Well done.")
        barrel(W, K, -4.2, -5.6); barrel(W, K, -3.4, -6.1); crates(W, K, -4.2, -2.4, 0, 2, 5)
        for k in range(7):
            q.rod((-2 + k * .6, -6.6, 2.9), (-2 + k * .6, -6.6, 2.5), .01, INK, 4); q.spin(-2 + k * .6, -6.6, 2.2, [(0, .06), (.1, .12), (.3, .1)], ("m:b86c43", CREAM, RED)[k % 3], 9)
        q.box(-.2, -6.6, 2.92, 4.6, .08, .08, TEAK)


# ---------------------------------------------------------------- ground
def grounds():
    g = W.pen("Meadow", flat=True)
    path = "dccfae"
    regions = [(rect(-70, 70, -62, -52.6), None), (ngon(0, 4, 8, 28), path), (rect(-11, 11, -46, 10), path), (rect(-4, 4, -100, -62), path), (rect(-4, 4, 4, 26), path), (rect(-27, 27, -3.5, 1.5), path), (rect(24, 27, -42, 46), path), (rect(-27, -24, -42, 47), path), (ngon(37, -36, 5.5, 20, 3.4), path), (rect(27, 34, 22, 26), path)]
    flat(g, rect(-90, 90, -100, 90), regions, LAWN)
    W.hard(0, -81, -.5, 180, 38, .5); W.hard(0, 19, -.5, 180, 143.2, .5); W.hard(0, -57, -3.2, 180, 12, .4)
    for x, y, a, b in ((-60, -81, .4, 40), (60, -81, .4, 40), (0, -96, 120, .4)):
        W.hard(x, y, 0, a, b, 4)
    m = W.pen(G)
    for k in range(11):                                    # tents and trees outside
        s = (-1) ** k
        tree(W, G, s * (14 + k * 4.2), -70 - (k * 7) % 20, 0, 5 + k % 3, k)
    for x, y, c in ((-16, -70, RED), (15, -68, TEAL), (-27, -82, AMBER)):
        m.lathe([(0, 2.5, 2.5, y, x), (1.9, 2.3, 2.3, y, x), (3.6, .06, .06, y, x)], c, 10); m.lathe([(1.85, 2.5, 2.5, y, x), (2.15, 2.42, 2.42, y, x)], CREAM, 10); flag(m, x, y, 3.5, c, h=1.2, size=.9); W.hard(x, y, 0, 4.2, 4.2, 3); m.box(x, y - 2.36, .9, 1.0, .1, 1.8, SEAL, tilt_x=-.08)
    for s in (-1, 1):
        lamppost(W, G, s * 5.6, -66); lamppost(W, G, s * 9.6, -41.5); lamppost(W, G, s * 9.4, 10); lamppost(W, G, s * 12, 20)
        for y in (14, 22):
            hedge(W, G, *sorted((s * 5, s * 10.6)), y - .5, y + .5); flowers(m, s * 7.5, y - 1.5, 0, .9, 14)
        for k, (x, y) in enumerate(((28.6, 58), (46, 57), (48, 8), (22.6, 57))):
            tree(W, G, s * x, y, 0, 5.5 + k % 2, k + (s > 0) * 3)
        bench(W, G, s * 6.2, 7.8, 0, 130 * -s)
    gate = [("Kid_Knight", (-3.0, -36, 0), 160, WAVE, "wave", dict(scale=.78, crest=helm(AMBER))), ("Townie_1", (3.4, -30, 0), 40, STAND, "idle", {}), ("Townie_2", (4.4, -29.4, 0), 190, STAND, "idle", dict(skirt=(.62, .08, TEAL), Coat="447873")), ("Townie_3", (-4.2, -8, 0), -60, STAND, "idle", dict(Cape=2, CapeColor=NAVY)), ("Townie_4", (5.0, -4.6, 0), 120, HOLD, "sip", dict(hold=flute)), ("Townie_5", (-6.0, 12.4, 0), 200, STAND, "idle", {}), ("Townie_6", (2.4, 17, 0), 15, STAND, "idle", dict(crest=hennin(AMBER), skirt=(.66, .1, PLUM), Coat="6d3558"))]
    for n, at, a, pose, act, kw in gate:
        guest(W, n, at, a, pose, act, **kw)
    person(W, "Gatekeeper_Moll", (-2.2, -64.6, 0), 60, HOLD, "wave", ["Welcome to Olde Avalon! Costumes on the left, weapons on the right, court at the end.", "Finish everything on the card and the King will remember your name until supper."], "Moll, gatekeeper", hold=clipboard, Shirt=13, Coat="935348", Knit=AMBER, Hat=10, HatColor=RED, Skin="e7a777")
    board(m, "JOUST < > ARCHERY", 0, -1.2, 3.2, 5.6, .6, NAVY); [(m.rod((s * 2.7, -1.1, 0), (s * 2.7, -1.1, 3.0), .06, GOLD, 7), W.hard(s * 2.7, -1.1, 0, .15, .15, 3)) for s in (-1, 1)]
    W.room("Market street", -11, 11, -45, 2, -1, 6); W.room("Goose square", -12, 12, 2, 25, -1, 6); W.room("Drawbridge", -3.2, 3.2, -63, -49, -1, 5); W.room("Meadow", -60, 60, -96, -62, -1, 6)


def main():
    walls(); town(); lists(); butts(); ring(); catapult(); keep(); grounds()
    W.lay["info"].update(title="Olde Avalon", spawn=[0, -72, .1], turn=0.0, goal="Royal favours", goals=GOALS, intro="Earn all %d royal favours: contests, costumes and ceremonies." % len(GOALS), goal_done="Every favour in the kingdom is yours. The King has declared tomorrow a Tuesday in your honour.",
                         rescue=[0, -66, .2], airy=[],
                         walks=[["over the drawbridge", [0, -64, .1], 0, 6.5, 1, -44, 1], ["up to the keep", [0, 20, .1], 0, 2.6, 2, .5, 1]],
                         shots=[["street", [0, -42, 2], [0, 10, 4], []], ["lists", [1.0 + 4.2, 0, 0], [0, 0, 0], ["joust"]], ["archery", [1.6, 0, 0], [0, 0, 0], ["Take up the bow"]], ["duel", [2.6, 0, 0], [0, 0, 0], ["duel"]], ["wardrobe", [-13.2, -33.4, 1.9], [-20.6, -27.4, 1.3], ["dress"]], ["tavern", [12.8, -8, 2.2], [20, -16, 1.2], ["Ask for a song"]], ["smithy", [12.6, -27, 2.0], [19, -33, 1.0], []], ["hall", [0, 28, 2.4], [0, 50, 2.6], []], ["cheese", [-3, 40.5, 2.4], [.3, 47, 1.4], ["Begin the Blessing of the Cheese"]]])
    print(len(GOALS), "goals")
    W.finish()
    W.shots([
        ("castle", (-36, -92, 20), (2, -14, 5), 30, []),
        ("kingdom_cutaway", (0, -62, 62), (0, 8, 0), 28, [KR, TR]),
        ("market_street", (0, -43, 3), (0, 4, 4), 20, []),
        ("royal_wardrobe", (-12.6, -35.8, 2.6), (-19, -29, 1.2), 17, []),
        ("hats_and_helms", (-12.6, -17.8, 2.6), (-19, -11, 1.2), 17, []),
        ("hot_anvil", (12.6, -26.4, 2.6), (19, -33, 1.0), 17, []),
        ("tipsy_dragon", (12.6, -8.4, 2.6), (19, -15, 1.0), 17, []),
        ("the_lists", (-31, -40, 4.5), (-39.5, -12, 1.2), 24, []),
        ("archery", (32, -42, 3), (38, -14, 1.5), 24, []),
        ("sword_ring", (34, 20, 3.4), (41, 31, 1.2), 22, []),
        ("great_hall", (0, 27, 3.4), (0, 50, 2.8), 18, []),
        ("royal_court", (-4.8, 43, 2.6), (.4, 51, 1.8), 24, []),
        ("armoury", (11, 27.4, 3.0), (16, 36, 1.4), 17, []),
        ("kings_bedchamber", (-10.8, 41, 3.0), (-16.4, 50, 1.2), 17, []),
    ])


main()
