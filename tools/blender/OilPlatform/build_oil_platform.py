"""Avalon Deep: a giant offshore platform with a working derrick, crane, two helipads, crew quarters and the sea floor.

Four decks on four legs in 34 m of water. Drilling, lifting, firefighting, the rescue flights, the dive and the
lifeboat are played in StoryAttractions/demo.
Run: blender --background --factory-startup --python-exit-code 1 --python build_oil_platform.py [-- none | view names]
"""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from story_works import *

W = World("OilPlatform", Path(__file__).resolve().parent)
ST, CE, MA, DR, HE = "Structure", "Cellar_Rooms", "Main_Deck", "Derrick", "Helideck"
LAND, CEL, TOP, FL, BED = 3.0, 14.0, 21.0, 27.0, -34.0       # landing, cellar deck, main deck, drill floor, sea bed
F1, F2, F3, ROOF, PAD = 21.0, 25.0, 29.0, 33.0, 34.5         # crew block floors, its roof, the helideck
win = lambda at, w=1.8, z0=1.0, z1=2.6, **k: dict(at=at, w=w, z0=z0, z1=z1, kind="win", **k)
arch = lambda at, w=2.0, z1=2.6: dict(at=at, w=w, z1=z1, kind="arch")
way = lambda at, w=1.8, name="", col=RED, text="door", z1=2.5: dict(at=at, w=w, z1=z1, kind="door", name=name, label=text, col=col)


def box4(zone, x0, x1, y0, y1, z, h, s=(), e=(), n=(), west=(), **kw):
    """Four outside walls. Hole positions are measured from the left as seen from outside."""
    for a, b, q in (((x0, y0), (x1, y0), s), ((x1, y0), (x1, y1), e), ((x1, y1), (x0, y1), n), ((x0, y1), (x0, y0), west)):
        wall(W, zone, a, b, z=z, h=h, holes=list(q), **kw)


# ---------------------------------------------------------------- sea, legs and decks
def sea():
    out = [240 + 60 * 1.6 ** k for k in range(8)]
    xs = [-v for v in reversed(out)] + [-240 + 12 * k for k in range(41)] + out
    p = Pen()
    p.surface([[(x, y, 0) for x in xs] for y in xs], WATER, closed=False)
    W.node("Sea", p)
    b, r = W.pen("Seabed", flat=True), random.Random(7)
    hill = lambda x, y: BED + (1.1 * sin(x * .09) * cos(y * .07) + .5 * sin(x * .31 + y * .2) if max(abs(x), abs(y)) < 170 else 0)
    n = [-900, -400] + [-170 + 10 * k for k in range(35)] + [400, 900]
    for i in range(len(n) - 1):
        for j in range(len(n) - 1):
            q = [(x, y, hill(x, y)) for x, y in ((n[i], n[j]), (n[i + 1], n[j]), (n[i + 1], n[j + 1]), (n[i], n[j + 1]))]
            for t in ((q[0], q[1], q[2]), (q[0], q[2], q[3])):
                b.quad(t, tint("4f8f8c", r.uniform(.92, 1.06)))
                if max(abs(v) for p in t for v in p[:2]) < 180:
                    W.col.quad(t, INK)
    m = W.pen("Deep")
    for k in range(70):                                    # kelp, coral and rocks
        x, y = r.uniform(-75, 75), r.uniform(-70, 70)
        z = hill(x, y)
        if k % 3 == 0:
            for j in range(4):
                a = j * 1.6 + k
                h = r.uniform(4, 10)
                m.strand([(x + .5 * cos(a), y + .5 * sin(a), z, .16), (x + .9 * cos(a), y + .6 * sin(a), z + h * .5, .13), (x + .3 * cos(a + 1), y + .9 * sin(a), z + h, .02)], (HEDGE, OLIVE)[j % 2], 4)
        elif k % 3 == 1:
            m.oval(x, y, z + .3, r.uniform(.8, 2.4), r.uniform(.8, 2), r.uniform(.6, 1.6), (SLATE, "6d7f7f")[k % 2], n=7, m=4)
        else:
            for j in range(6):
                a = j * tau / 6
                m.rod((x, y, z), (x + .7 * cos(a), y + .7 * sin(a), z + r.uniform(.7, 1.6)), .13, (ROSE, AMBER, "c85f9a")[k // 3 % 3], 5)
    for k in range(5):                                     # shoals
        f, c = Pen(), ("e8834a", "7fd0d8", "f0c75a", "c85f9a", "8fb6cb")[k]
        for j in range(16):
            x, y, z = r.uniform(-2, 2), r.uniform(-2.4, 2.4), r.uniform(-1, 1)
            f.oval(x, y, z, .07, .3, .16, c, n=6, m=4)
            f.quad([(x, y - .25, z), (x, y - .5, z + .16), (x, y - .5, z - .16)], c)
        W.node(f"Shoal_{k}", f, (0, 0, -20))
        a0, rr = k * 1.3, 18 + k * 9
        pts = [[rr * cos(a0 + j * tau / 24), rr * .8 * sin(a0 + j * tau / 24), -12 - k * 4 + 2 * sin(j * 1.0)] for j in range(25)]
        W.run("path", nodes=[f"Shoal_{k}"], pts=pts, time=[j * (2.4 + .4 * k) for j in range(25)], name=f"shoal{k}", face=True)
    # a wreck, a chest, and the giant squid
    m.cbox(-38, -44, BED + 1.2, 4, 9, 2.4, CLAY, .5); m.cbox(-38, -46, BED + 3.1, 3, 3, 1.6, CREAM, .1); m.cyl(-38, -46, BED + 3.9, BED + 5.8, .5, RED, 10)
    m.cbox(-18, -34, BED + .9, 1.7, 1.1, .9, TEAK, .06); m.lathe([(BED + 1.35, .75, .5, -33.8, -18), (BED + 1.8, .4, .3, -33.5, -18)], GOLD, 8); W.light(-18, -34, BED + 3, 2.4, 9, "ffd98a")
    q = Pen()
    q.lathe([(0, .9, .9), (1.2, 1.5, 1.5), (3.6, 1.3, 1.3), (5.6, .5, .5), (6.2, .05, .05)], ROSE, 12)
    for s in (-1, 1):
        q.ball(s * 1.0, .9, .7, .42, CREAM, 10, 7); q.ball(s * 1.12, 1.22, .72, .22, INK, 8, 6); q.surface([[(s * .7, d, 4.2), (s * 2.6, d, 4.6), (s * .5, d, 6.0)] for d in (-.08, .08)], "a95560")
    for k in range(8):
        a = k * tau / 8; q.strand([(.7 * cos(a), .7 * sin(a), .2, .3), (2.0 * cos(a), 2.0 * sin(a), -.9, .22), (3.1 * cos(a + .3), 3.1 * sin(a + .3), -.4, .13), (3.8 * cos(a + .6), 3.8 * sin(a + .6), .5, .04)], ROSE, 6)
    q.cyl(0, 0, 5.5, 5.62, 1.0, INK, 14); q.cyl(0, 0, 5.6, 6.9, .62, INK, 14); q.cyl(0, 0, 5.7, 5.9, .65, RED, 14)
    W.node("Squid", q, (-14, 40, BED + 4), 200); W.light(-14, 36, BED + 6, 2, 12, "ffb0d0")
    for k, (y, z) in enumerate(((-38, BED + 1.6), (36, BED + 1.6))):   # pipeline
        pipe(m, [(-160, y, z), (-60, y, z), (0, y, z), (60, y, z), (160, y, z)], .7, AMBER if k == 0 else STEEL, 10)
        for x in range(-150, 160, 20): m.box(x, y, BED + .6, 1.6, 2.4, 1.6, STONE)
        W.hard(0, y, BED, 320, 1.4, 2.4)


def bubbles(name, x, y, z, c="g:cfe9ef", hide=False):
    p, r = Pen(), random.Random(name)
    for k in range(26):
        h = k * .22
        p.ball(r.uniform(-.2, .2) * (1 + h * .4), r.uniform(-.2, .2) * (1 + h * .4), h, r.uniform(.06, .2), c, 6, 4)
    W.node(name, p, (x, y, z), hide=hide)


def structure():
    m = W.pen(ST)
    for x in (-30, 30):
        for y in (-21, 21):
            m.cyl(x, y, BED - 1, -3, 4.2, "5b7d72", 18); m.cyl(x, y, -3, 3, 3.8, "8a6a3f", 18); m.cyl(x, y, 3, CEL - .5, 3.6, AMBER, 18)
            for z in (4.5, 9.5):
                m.cyl(x, y, z, z + 1.1, 3.66, RED, 18)
            for k in range(6):
                a = k * 1.05; m.oval(x + 4.0 * cos(a), y + 4.0 * sin(a), -6 - k * 4, .7, .7, .9, (OLIVE, ROSE, LEAF)[k % 3], n=7, m=4)
            W.hard(x, y, BED, 7, 7, CEL - BED - .5)
            m.cyl(x, y, CEL - 2.2, CEL - .5, 4.6, CREAM, 18)
    for a, b in (((-30, -21), (30, -21)), ((30, -21), (30, 21)), ((30, 21), (-30, 21)), ((-30, 21), (-30, -21))):
        for z0, z1 in ((4, 12.4), (-29, -8)):
            m.rod((*a, z0), (*b, z1), .55, AMBER if z0 > 0 else "5b7d72", 9); m.rod((*b, z0), (*a, z1), .55, AMBER if z0 > 0 else "5b7d72", 9)
        m.rod((*a, 5.5), (*b, 5.5), .5, AMBER, 9)
    for dx, dy in ((0, 0), (-1.3, 1.3), (1.3, 1.3), (-1.3, -1.3), (1.3, -1.3)):   # conductors
        m.cyl(6 + dx, 4 + dy, BED, TOP - .4 if dx == 0 else CEL + 1.2, .55 if dx == 0 else .34, (RED if dx == 0 else STEEL), 10)
    W.hard(6, 4, BED, 3.4, 3.4, CEL - BED + 1)
    m.cbox(6, 4, BED + 1.4, 5, 5, 2.8, AMBER, .2); [valve(W, ST, f"Wellhead_{k}", 6 + 2.8 * c, 4 + 2.8 * s, BED + 2.2, (c, s), .5) for k, (c, s) in enumerate(((1, 0), (-1, 0), (0, 1)))]
    deck(W, ST, -44, 44, -30, 30, CEL, .5, [(1, 11, -1, 9), (-9.2, -6.8, -26.7, -24.3)], SLATE)
    deck(W, ST, -44, 44, -30, 30, TOP, .5, [(-14.1, -11.9, 13.8, 24), (10.9, 13.1, -24, -13.8), (4.4, 7.6, 2.4, 5.6)], "5f7672")
    for x in range(-42, 43, 6):                            # girders
        m.box(x, 0, TOP - .85, .4, 59.6, .7, CREAM); m.box(x, 0, CEL - .95, .4, 59.6, .8, CREAM)
    for y in (-30, -15, 0, 15, 30):
        yy = max(-29.7, min(29.7, y)); m.box(0, yy, TOP - 1.0, 88, .5, 1.0, NAVY); m.box(0, yy, CEL - 1.1, 88, .5, 1.1, NAVY)
    for x in (-44, -17, 17, 44):
        for y in (-29.6, -2, 2, 29.6):
            xx = max(-43.6, min(43.6, x)); m.box(xx, y, (CEL + TOP) / 2 - .5, .6, .6, TOP - CEL - 1, AMBER); W.hard(xx, y, CEL, .6, .6, 6)
    loop = [(-44, -30), (44, -30), (44, 30), (-44, 30)]
    rails(W, ST, loop, CEL, closed=True)
    rails(W, ST, [(-44, 30), (-44, -30), (-35, -30)], TOP); rails(W, ST, [(-29, -30), (44, -30), (44, 30), (-6.2, 30)], TOP); rails(W, ST, [(-9.8, 30), (-44, 30)], TOP)
    rails(W, ST, [(1, -1), (11, -1), (11, 9), (1, 9)], CEL, closed=True)
    rails(W, ST, [(-14.1, 24), (-14.1, 13.8), (-11.9, 13.8), (-11.9, 24)], TOP); rails(W, ST, [(10.9, -24), (10.9, -13.8), (13.1, -13.8), (13.1, -24)], TOP)
    grate_stairs(W, ST, -13, 14, CEL, TOP - CEL, 10, 1.8); grate_stairs(W, ST, 12, -14, CEL, TOP - CEL, 10, 1.8, 180)
    # boat landing, reached by lift
    deck(W, ST, -22, 6, -35, -24.4, LAND, .4, (), SLATE); rails(W, ST, [(-22, -24.4), (-22, -35), (6, -35), (6, -24.4)], LAND)
    for x in (-21, 5):
        for y in (-34, -25): m.cyl(x, y, -8, LAND - .3, .5, AMBER, 10)
    for x in (-19, -11, -3, 4): m.rod((x, -35.2, -2), (x, -35.2, LAND), .28, INK, 8)
    with W.place(-8, -25.5, LAND):
        lift(W, ST, 0, 0, 2.2, CEL - LAND, "Call the cellar lift")
    board(m, "AVALON DEEP", 0, -30.3, 17.6, 30, 3.0, NAVY, GOLD, "-y"); m.text("POPULATION 148   SEAGULLS 1", 0, -30.34, 15.3, .8, CREAM, "-y")
    for s, f in ((-1, "-x"), (1, "+x")): board(m, "AVALON DEEP", s * 44.3, 0, 17.6, 26, 2.8, NAVY, GOLD, f)
    W.room("Cellar deck", -44, 44, -30, 30, CEL - .5, CEL + 6); W.room("Boat landing", -22, 6, -35, -24.3, LAND - .5, LAND + 5)


def landing():
    m = W.pen(ST)
    z = LAND
    bench(W, ST, -18, -25.4, z, 0); bench(W, ST, 2, -25.4, z, 0)
    m.cbox(-13.5, -33.6, z + .5, 2.2, .7, 1.0, RED, .08); m.ring(-14, -33.2, z + 1.15, .38, .1, "e8834a", "z", 14); m.ring(-13.2, -33.2, z + 1.15, .38, .1, "e8834a", "z", 14); W.hard(-13.5, -33.6, z, 2.2, .7, 1.2)
    p = Pen(); p.ring(0, 0, 0, .34, .09, "e8834a", "y", 14); [p.ring(0, 0, 0, .34, .1, WHITE, "y", 2, k * pi / 2, k * pi / 2 + .35) for k in range(4)]; W.node("LifeRing", p, (-13.5, -33.2, z - 6), hide=True)
    names, ends = [], []
    for k in range(5):                                     # the overboard drill uses dummies in very good hats
        x, y, q = -17 + k * 4, -43 - (k % 3) * 4, Pen()
        q.lathe([(-.5, .25, .2), (.2, .36, .26), (.55, .3, .22), (.62, .1, .1)], (RED, AMBER, "e8834a")[k % 3], 12); q.ball(0, 0, .86, .26, SAND if k % 2 else "f2b98f", 10, 7); q.cyl(0, 0, 1.0, 1.04, .42, INK, 14); q.cyl(0, 0, 1.0, 1.4, .24, INK, 12)
        for s in (-1, 1): q.strand([(s * .3, 0, .4, .1), (s * .6, .1, .8, .09), (s * .62, .1, 1.3, .08)], (RED, AMBER, "e8834a")[k % 3], 6); q.ball(s * .1, .24, .9, .04, INK, 6, 4)
        n = f"Dummy_{k}"; W.node(n, q, (x, y, 0), 0); names.append(n); ends.append([x, y, .7])
        W.run("wave", nodes=[n], amp=.16, hz=.28, kx=.7 * k, ky=.4 * k) if k < 0 else None
    goal(W, "shoot", (-11, -33.9, z + 1.0), "Man overboard drill", "Man overboard", turn=180.0, node="LifeRing", ends=ends, nodes=names, r=1.15, speed=15, drop=9.8, ammo=9, need=4, what="life rings", rings=False, below=5.0, tip=.3, title="Bosun Marge", splat=["cfe9ef", "fff8ea"],
         words="Five dummies, nine rings. They cannot swim. They cannot do anything.", cheer=["%d saved! Their families, who are also dummies, are delighted.", "Only %d. The dummies have asked for a different bosun."], reach=2.2)
    person(W, "Bosun_Marge", (-15.6, -32, z), -140, WAVE, "wave", ["Throw long. The ring is meant to land round them, not on them.", "I have pulled eleven people and one piano out of this water."], "Marge, bosun", Coat="bd3f2d", Outer=1, OuterColor=NAVY, Hat=2, HatColor=NAVY, Skin="e7a777", Hair="a8a2a1", Cut=6)
    # Kevin, and a seal with a season ticket
    g = Pen(); g.oval(0, 0, .3, .2, .34, .2, WHITE, n=10, m=6); g.ball(0, .26, .56, .13, WHITE, 9, 6); g.rod((0, .36, .55), (0, .54, .51), .035, AMBER, 6)
    for s in (-1, 1): g.oval(s * .17, -.08, .34, .06, .34, .13, "a7b3ba", n=8, m=4); g.ball(s * .07, .35, .61, .022, INK, 5, 4); g.rod((s * .07, .02, .14), (s * .07, .04, 0), .016, AMBER, 4)
    g.cyl(0, .26, .66, .68, .16, NAVY, 12); g.cyl(0, .24, .67, .78, .1, NAVY, 10)
    W.node("Kevin", g, (3.8, -33.8, z + 1.1), 150); m.cyl(3.8, -33.8, z, z + 1.1, .2, TEAK, 9); W.hard(3.8, -33.8, z, .4, .4, 1.2)
    goal(W, "pet", (3.8, -33.5, z + 1.4), "Salute Kevin", "Kevin", node="Kevin", words="Kevin the seagull returns the salute. He is Head of Security.", sound="chime", reach=2.0)
    s = Pen(); s.oval(0, 0, 0, .5, 1.1, .42, "6d7f7f", n=12, m=7); s.ball(0, .95, .42, .33, "6d7f7f", 10, 7); s.ball(0, 1.22, .36, .13, COAL, 8, 5); [s.ball(q * .14, 1.17, .55, .05, INK, 6, 4) for q in (-1, 1)]; [s.surface([[(q * .4, .4 + d, 0), (q * 1.0, .1 + d, -.2), (q * .42, .0 + d, -.05)] for d in (0, .06)], COAL) for q in (-1, 1)]
    W.node("Seal", s, (-4, -40, 0), 10); W.run("path", nodes=["Seal"], pts=[[-4 + 5 * cos(k * tau / 20), -41 + 3 * sin(k * tau / 20), .12 * sin(k * 1.9)] for k in range(21)], time=[k * .9 for k in range(21)], name="seal", face=True, level=True)
    W.light(-8, -30, z + 4, 1.4, 10)


# ---------------------------------------------------------------- cellar deck rooms
def shell(x0, x1, y0, y1, side, name, col, hue, dado):
    """One cellar room. side is the x of the wall that faces the moonpool."""
    z, h = CEL + .04, 5.1
    west = side == x0
    d = [way(12, 2.4, name + "Door", col, "doors", 2.7), win(5, 3, 1, 3), win(19, 3, 1, 3)]
    sea_w = [win(5, 3.4, 1.1, 3.4), win(12, 3.4, 1.1, 3.4), win(19, 3.4, 1.1, 3.4)]
    kw = dict(out=hue, inn=CREAM, mull=NAVY, dado=dado)
    box4(CE, x0, x1, y0, y1, z, h, s=[win(7, 3, 1.1, 3.4), win(20, 3, 1.1, 3.4)], n=[win(7, 3, 1.1, 3.4), win(20, 3, 1.1, 3.4)], e=sea_w if west else d, west=d if west else sea_w, **kw)
    ceiling(W, "Cellar_Ceil", x0, x1, y0, y1, z + h - .3, 2.4, along="x")
    W.room(name, x0, x1, y0, y1, CEL - .5, CEL + 5)
    return z


def pub():
    z = shell(-44, -17, -28, -4, -17, "The Rusty Anchor", TEAL, BRICK, NAVY)
    m = W.pen(CE)
    planks(W, CE, -43.85, -17.15, -27.85, -4.15, z + .01, TEAK, base=False)
    with W.place(0, 0, z):
        board(m, "THE RUSTY ANCHOR", -16.7, -16, 3.5, 7, .8, NAVY, GOLD, "+x")
        counter(W, CE, -33, -8.2, 0, 180, 8, .8, NAVY, stools=0); counter_stools(-36, -10.1, 4); bottles(W, CE, -33, -4.6, 1.1, 0, 6, 3); board(m, "LAST ORDERS: NEVER", -33, -4.35, 3.4, 6, .6, RED, CREAM)
        person(W, "Barkeep_Dot", (-33, -6.4, 0), 180, SERVE, "shake", ["No alcohol offshore. Company rule. So I invented forty kinds of ginger beer.", "The house special is called The Blowout. It comes with a lid."], "Dot, landlady", Shirt=4, Coat="447873", apron=WHITE, Cut=11, Hair="a34a28", Skin="f2b98f")
        goal(W, "taste", (-33, -9.4, 1.2), "Order a ginger beer", "The Rusty Anchor", items=["The Blowout. The lid hits the ceiling", "a Number Six, which is mostly steam", "a Quiet Tuesday. It is a glass of milk"], verb="You get", reach=2.2)
        # stage and the crew band
        m.cbox(-40.6, -20, .2, 5.6, 9, .4, TEAK, .05); W.hard(-40.6, -20, 0, 5.6, 9, .4); m.box(-43.7, -20, 2.6, .1, 8.6, 4.0, PLUM); board(m, "THE LEAKY VALVES", -43.5, -20, 4.2, 6, .7, NAVY, GOLD, "+x")
        for k in range(8): m.ball(-37.9, -24 + k * 1.14, .3, .09, (LAMP, "g:ff6a4a")[k % 2], 7, 5)
        band_ = [("Valve_Bass", (-41.6, -22.6, .4), "strum", dict(Coat="6d3558", Cut=4, Skin="73432f")), ("Valve_Drums", (-42, -20, .4), "drum", dict(Coat="bd3f2d", Cut=13, Skin="ffc99c", beard=1)), ("Valve_Singer", (-40.4, -17.6, .4), "sing", dict(Coat="daa445", Cut=23, Skin="935940"))]
        guitar = lambda q: (q.oval(0, .16, -.1, .2, .09, .24, RED, n=10, m=6), q.rod((0, .2, 0), (-.5, .24, .5), .03, TEAK, 5))
        for n, at, act, look in band_:
            person(W, n, at, -90, PLAY, act, talk=False, solid=False, hold=guitar if act == "strum" else mic if act == "sing" else beater, crest=hardhat(AMBER), **look)
        for dx, dy, r_, h_ in ((1.1, 0, .42, .8), (.7, .75, .26, .7), (.7, -.75, .26, .7)): m.cyl(-42 + dx, -20 + dy, .42, .42 + h_, r_, RED, 14); m.cyl(-42 + dx, -20 + dy, .42 + h_, .45 + h_, r_, CREAM, 14)
        for n in ("A", "B", "C"): guest(W, "PubFan_" + n, (-31 + "ABC".index(n) * 1.2, -19 - "ABC".index(n) * 1.5, 0), 90, STAND, "clap", solid=False, crest=hardhat((RED, AMBER, TEAL)["ABC".index(n)]))
        goal(W, "rhythm", (-38.8, -22.6, 1.4), "Sit in with the band", "Crew band", turn=-90.0, inst="pluck", beat=.36, notes=[55, 0, 59, 62, 0, 64, 62, 59, 55, 0, 60, 64, 67, 0, 64, 60, 62, 0, 66, 69, 0, 66, 62, 59, 55, 59, 62, 67], crowd=["PubFan_A", "PubFan_B", "PubFan_C"], title="The Leaky Valves", words="We need a guitarist. Ours is on the crane.", cheer=["%d of %d! They want you on every rig in the sea.", "%d of %d! Dot has stopped covering her ears.", "%d of %d. The crane driver would like his guitar back."], reach=2.2)
        # snug, darts, pool table
        for x, y in ((-24, -23), (-20.6, -17.6)):
            round_table(W, CE, x, y, 0, 0, .65, TEAK); [chair(W, CE, x + 1.05 * cos(a), y + 1.05 * sin(a), 0, a * 180 / pi - 90, BRICK) for a in (0, 2.1, 4.2)]; m.spin(x + .2, y, .76, [(0, .06), (.16, .07)], AMBER, 9); m.spin(x - .2, y + .1, .76, [(0, .06), (.16, .07)], AMBER, 9)
        guest(W, "PubSit_1", (-22.95, -23, 0), 90, SIT, "sip", solid=False, crest=hardhat()); guest(W, "PubSit_2", (-20.6 + 1.05 * cos(2.1), -17.6 + 1.05 * sin(2.1), 0), 30, SIT, "idle", solid=False, crest=hardhat(RED))
        m.cbox(-23, -14, .42, 1.5, 2.8, .84, TEAK, .06); m.box(-23, -14, .86, 1.3, 2.6, .05, "3f7048"); W.hard(-23, -14, 0, 1.6, 2.9, .95)
        names = []
        for k in range(8):
            b = Pen(); b.ball(0, 0, 0, .05, (RED, AMBER, NAVY, TEAL, PLUM, "e8834a", INK, WHITE)[k], 8, 5)
            i = k if k < 7 else 0; row = (0, 1, 1, 2, 2, 2, 3)[i]; col_ = (0, -.5, .5, -1, 0, 1, 0)[i]
            names.append(f"Pool_{k}"); W.node(names[-1], b, (-23 + (col_ * .11 if k < 7 else 0), -14 + (.4 + row * .1 if k < 7 else -.8), .935))
        W.thing("say", (-23, -12.2, 1.0), "Look at the pool table", words=["The platform leans by one degree. Local knowledge is everything.", "Whoever is playing has potted the same ball four times."], reach=2.0)
        m.disc(-17.25, -25, 1.7, .34, .06, INK, "x", 20); m.disc(-17.29, -25, 1.7, .26, .05, CREAM, "x", 20); m.disc(-17.33, -25, 1.7, .06, .04, RED, "x", 10)
        W.thing("say", (-18.4, -25, 1.6), "Throw a dart", words=["Treble twenty! On the board next to this one, but still.", "Bounces off. Lands in a ginger beer. Two points.", "Bullseye. Nobody saw."], sound="whoosh", reach=1.8)
        fireplace(W, CE, -24, -27.4, 0, 180, "PubFire"); rug(W, CE, -30, -20, .01, 0, 5, 4, RED); plant(W, CE, -18.2, -9, 0)
        for x in (-38, -30, -22):
            for y in (-21, -11): pendant(W, "Cellar_Ceil", x, y, 4.8, 1.5, 1.5, 9, RED)


def counter_stools(x, y, n):
    for k in range(n):
        barstool(W.pen(CE), x + k * 1.9, y, 0, RED); seat(W, x + k * 1.9, y, .78, "Take a stool", 0.0, 1.0)


def dive():
    z = shell(17, 44, -28, -4, 17, "Dive centre", RED, CREAM, TEAL)
    m = W.pen(CE)
    tiles(W, CE, 17.15, 43.85, -27.85, -4.15, z + .01, "dfe9e6", "8fb6b8", 1.3, base=False)
    with W.place(0, 0, z):
        board(m, "DIVE CENTRE", 16.7, -16, 3.5, 5.6, .8, TEAL, CREAM, "-x")
        # decompression chamber, walk-in
        hull(m, [(-26.6, 1.75, 1.75, 1.6), (-26.2, 1.95, 1.95, 1.7), (-21.0, 1.95, 1.95, 1.7)], AMBER, 18, 38)
        for y in (-25.4, -23.6, -21.8): m.ring(38, y, 1.7, 2.0, .09, RED, "y", 20)
        m.ring(38, -20.95, 1.7, 1.2, .16, STEEL, "y", 18); m.disc(38, -20.96, 1.7, 1.15, .1, "s:141b24", "y", 18); W.hard(38, -23.8, 0, 4, 5.6, 3.6)
        for s in (-1, 1): m.box(38 + s * 1.3, -23.8, .12, .5, 5, .24, COAL)
        d = Pen(); d.disc(0, 0, 0, 1.1, .14, STEEL, "y", 18); d.ring(0, .12, 0, .4, .04, RED, "y", 12); d.disc(0, .05, .0, .24, .16, "s:3d6f86", "y", 12); W.node("ChamberDoor", d, (38, -20.8, 1.7)); console(W, CE, 34.6, -21.4, 0, 180, 1.8, NAVY, seed=3)
        goal(W, "quiz", (36.6, -19.6, 1.2), "Run the decompression chamber", "Decompression", title="Dr Bubbles", need=2, words="Somebody has come up too quickly. Help me bring them down slowly.", reach=2.2, cheer=["Perfect. Your patient walks out and asks for a sandwich.", "Never mind. The patient is now a very good tenor."],
             asks=[["How fast do we drop the pressure?", ["Pop it like a cork", "Slowly, with stops", "Ask Kevin"], 1, ["The door is now in Norway.", "Slowly, with stops. Textbook.", "Kevin says fast. Kevin is a gull."]], ["The patient is bored. What do we pass through the hatch?", ["A trumpet", "A fizzy drink", "A crossword"], 2, ["In there? Have you no pity?", "Absolutely not. That is the whole problem.", "A crossword. Seven hours, seven across."]], ["Last stop. Open the door when?", ["When the needle says zero", "When the tea is ready"], 0, ["Zero it is. Well done.", "The tea is ready now. The patient is not."]]])
        person(W, "Dr_Bubbles", (32.6, -19.8, 0), 60, HOLD, "idle", ["The bends is only funny in a spoon.", "That chamber has the best acoustics on the platform. Please do not sing in it."], "Dr Bubbles, dive medic", hold=clipboard, Shirt=4, Outer=2, OuterColor=WHITE, Coat="447873", Cut=2, Hair="302428", Skin="935940", Specs=6)
        # hard-hat suits and the dressing mirror
        suits = [("Dive_Plain", dict(Coat="536663", Shirt=13, Cut=3)), ("Dive_Brass", dict(Coat="b37a43", Pants="b37a43", gloves=TEAK, Cut=17, crest=lambda h: (h.lathe([(-.16, .3, .3), (-.1, .4, .4), (.3, .42, .42), (.52, .24, .24), (.56, .05, .05)], GOLD, 16), h.disc(0, .4, .12, .2, .08, "s:3d6f86", "y", 14), [h.disc(s * .4, .05, .14, .13, .08, "s:3d6f86", "x", 12) for s in (-1, 1)]))),
                 ("Dive_Frog", dict(Coat="2f6b57", Pants="2f6b57", Specs=13, Cut=8, gloves=INK, ShoeColor=INK)), ("Dive_Shark", dict(Coat="6d7f7f", Pants="6d7f7f", gloves=SLATE, crest=lambda h: (h.lathe([(-.1, .36, .34, -.04), (.25, .38, .42, 0), (.5, .2, .34, .1), (.58, .02, .1, .2)], "6d7f7f", 12), h.surface([[(d, -.3, .4), (d, .05, .5), (d, -.25, .85)] for d in (-.04, .04)], SLATE), [h.lathe([(.3, .03, .02, .4, -.2 + k * .1), (.2, .002, .002, .4, -.2 + k * .1)], WHITE, 4) for k in range(5)])))]
        n = costumes(W, (22, -27.1, 0), 0, suits)
        mirror(W, CE, 22, -26.3, 0, 180, n, ["dry clothes", "a brass diving suit", "a frogman suit", "a shark costume"], ["Dry clothes. They will not stay that way.", "Copper and brass, ninety kilos. Please do not take the stairs.", "A frogman. Flippers not included, dignity not included.", "A shark. Do not wear this to the moonpool. We mean it."], "Dive suits", "Try on a dive suit", "Dive locker")
        for k in range(5):
            x = 27 + k * 1.2; m.rod((x, -27.6, 1.95), (x, -27.2, 1.95), .03, GOLD, 5); m.lathe([(.5, .26, .16, -27.3, x), (1.5, .32, .2, -27.3, x), (1.8, .2, .14, -27.3, x)], (INK, NAVY, TEAL)[k % 3], 10); [m.cyl(x + s * .12, -27.15, .9, 1.5, .09, AMBER, 9) for s in (-1, 1)]
        bench(W, CE, 29.5, -25.8, 0, 180)
        # touch tank
        m.cbox(25, -12, .5, 6, 3, 1.0, TEAL, .08); m.box(25, -12, .98, 5.6, 2.6, .05, WATER); m.box(25, -12, .7, 5.5, 2.5, .05, BEACH); W.hard(25, -12, 0, 6, 3, 1.05)
        for k in range(9):
            x, y = 22.7 + (k * 1.7) % 4.7, -13 + (k * .77) % 2
            [m.rod((x, y, 1.0), (x + .25 * cos(a * tau / 5), y + .25 * sin(a * tau / 5), .98), .05, (RED, AMBER, ROSE)[k % 3], 5) for a in range(5)]
        for k in range(3):
            f = Pen(); f.oval(0, 0, 0, .1, .28, .12, ("e8834a", AMBER, RED)[k], n=8, m=5); f.quad([(0, -.24, 0), (0, -.44, .13), (0, -.44, -.13)], CREAM); W.node(f"TankFish_{k}", f, (25, -12, .97)); W.run("path", nodes=[f"TankFish_{k}"], pts=[[25 + (1.2 + .6 * k) * cos(j * tau / 16), -12 + (.5 + .25 * k) * sin(j * tau / 16), CEL + .04 + 1.0] for j in range(17)], time=[j * (.5 + .1 * k) for j in range(17)], name=f"tank{k}", face=True)
        W.thing("say", (25, -10, 1.2), "Put a hand in the touch tank", words=["A starfish shakes your hand. With which arm, nobody can say.", "Something with a lot of legs is pleased to meet you.", "The crab has taken your watch. It is later than you think."], sound="water", reach=2.4)
        for k in range(3): m.cbox(42.8, -17 + k * 3.2, 1.0, 1.4, 2.6, 2.0, (NAVY, RED, TEAL)[k], .06); m.disc(42.06, -17 + k * 3.2, 1.4, .5, .06, "s:3d6f86", "x", 14)
        W.hard(42.9, -13.8, 0, 1.5, 9.2, 2); picture(W, CE, 30.5, -4.3, 2.6, 0, 2.2, 1.4, 5)
        for x in (24, 33, 40):
            for y in (-21, -10): brass_lamp(W, "Cellar_Ceil", x, y, 4.8, 1.5, 10, .9)


def generators():
    z = shell(17, 44, 4, 28, 17, "Generator hall", AMBER, "c9d6d2", SLATE)
    m = W.pen(CE)
    tiles(W, CE, 17.15, 43.85, 4.15, 27.85, z + .01, "8d999b", "7b888b", 1.5, base=False)
    with W.place(0, 0, z):
        board(m, "POWER", 16.7, 16, 3.5, 4, .8, AMBER, NAVY, "-x")
        for k, c in enumerate((TEAL, RED, NAVY)):
            x, y = 33, 8.6 + k * 7.2
            m.cbox(x, y, .25, 14, 3.0, .5, STONE, .05); W.hard(x, y, 0, 14, 3.0, 2.9)
            m.lathe([(0, 1, 1)], c) if False else None
            for a, b, r0, r1 in ((-6.6, -5.6, .9, 1.35), (-5.6, -1.4, 1.35, 1.35), (-1.4, -.2, 1.0, 1.0), (-.2, 2.4, 1.2, 1.2), (2.4, 3.2, .55, .55), (3.2, 6.4, 1.25, 1.25)):
                m.surface([[(x + u, y + r * cos(t * tau / 18), 1.75 + r * sin(t * tau / 18)) for t in range(18)] for u, r in ((a, r0), (b, r1))], c if a in (-5.6, 3.2, -6.6) else CREAM if a == -.2 else STEEL)
            for u in (-4.6, -2.4, 4.0, 5.6): m.ring(x + u, y, 1.75, 1.4 if u < 0 else 1.3, .07, GOLD, "x", 18)
            p = Pen(); p.disc(0, 0, 0, .6, .5, GOLD, "x", 12); [p.box(0, .75 * cos(a), .75 * sin(a), .12, .12, .8, CHROME, tilt_x=a - pi / 2) for a in [j * tau / 8 for j in range(8)]]
            W.node(f"Turbine_{k}", p, (x + 2.8, y, 1.75))
            p = Pen(); [p.box(0, .55 * cos(a), .55 * sin(a), .1, .16, 1.0, STEEL, tilt_x=a - pi / 2) for a in [j * tau / 9 for j in range(9)]]; p.ball(0, 0, 0, .26, RED, 9, 6); W.node(f"Intake_{k}", p, (x - 6.7, y, 1.75))
            pipe(m, [(x + 5, y, 2.9), (x + 5, y, 4.6), (43.6, y, 4.6)], .34, STEEL); m.text(f"No {k + 1}", x - 3.5, y - 1.38, 1.8, .8, CREAM, "-y")
            W.run("spin", node=f"Turbine_{k}", axis="x", rate=5 + k, name="power"); W.run("spin", node=f"Intake_{k}", axis="x", rate=7 + k, name="power")
        # switchboard: three breakers bring up the lights
        m.cbox(20.4, 24.6, 1.3, 4.6, .6, 2.6, NAVY, .05); W.hard(20.4, 24.6, 0, 4.6, .6, 2.6)
        for k in range(3):
            x = 19 + k * 1.4; m.box(x, 24.27, 1.5, .9, .05, 1.3, CREAM); m.disc(x, 24.24, 2.3, .26, .04, WHITE, "y", 14); m.rod((x, 24.2, 2.3), (x + .12, 24.2, 2.46), .012, RED, 4)
            p = Pen(); p.rod((0, 0, 0), (0, -.05, .42), .04, STEEL, 6); p.ball(0, -.05, .46, .085, RED, 8, 6); W.node(f"Breaker_{k}", p, (x, 24.2, 1.2))
            goal(W, "switch", (x, 23.6, 1.4), ("Close breaker one", "Close breaker two", "Close breaker three")[k], "Main power", node=f"Breaker_{k}", swing=120, group="power", sound="clunk", reach=1.3)["tick"] = ""
        g = Pen(); g.text("FULL POWER", 0, 0, 0, .55, "g:8fe9d2", "-y"); [g.ball(-2.1 + k * .6, -.02, -.5, .1, "g:ffd98a", 7, 5) for k in range(8)]; W.node("PowerOn", g, (20.4, 24.2, 3.2), hide=True)
        W.lay["info"].setdefault("groups", {})["power"] = dict(need=3, show=["PowerOn"], tick="Main power", words="Three breakers closed. Somewhere upstairs forty kettles start at once.")
        goal(W, "toggle", (24.6, 11.2, 1.2), "Run the turbines up", "Turbines", off="Let the turbines idle", boost=["power", 4.0], sound="rumble", words="Thirty megawatts. Please keep hold of your hat.", reach=2.0); console(W, CE, 24.6, 12.2, 0, 0, 2, NAVY, seed=9)
        person(W, "Engineer_Olu", (22, 13.4, 0), 120, HOLD, "idle", ["Number two sings in B flat. If she goes sharp, run.", "We make enough power for a town. We use most of it on toast."], "Olu, power engineer", hold=clipboard, crest=hardhat(WHITE), **{**HIVIS, "Skin": "73432f", "Specs": 1})
        crew(W, "Fitter_1", (25.2, 20, 0), -90, SERVE, "cook", RED, hold=beater); crates(W, CE, 19, 6, 0, 4, 3)
        for x in (22, 30, 38):
            for y in (12.2, 19.4): brass_lamp(W, "Cellar_Ceil", x, y, 4.8, 1.5, 10, .5)


def mudroom():
    z = shell(-44, -17, 4, 28, -17, "Mud and pump room", RED, "d7c9a8", BRICK)
    m = W.pen(CE)
    tiles(W, CE, -43.85, -17.15, 4.15, 27.85, z + .01, "a59a86", "978c79", 1.5, base=False)
    with W.place(0, 0, z):
        board(m, "MUD ROOM", -16.7, 16, 3.5, 5, .8, CLAY, CREAM, "+x")
        for k in range(3):                                 # bubbling mud pits
            x = -39.5 + k * 6; m.cbox(x, 24.4, .55, 5, 5, 1.1, STEEL, .08); m.box(x, 24.4, 1.02, 4.6, 4.6, .1, CLAY); W.hard(x, 24.4, 0, 5, 5, 1.2)
            b = Pen(); [b.ball(1.6 * cos(j * 2.4) * (j % 3 + 1) / 3, 1.6 * sin(j * 2.4) * (j % 3 + 1) / 3, 0, .2 + .07 * (j % 3), tint(CLAY, 1.15), 8, 5) for j in range(9)]
            W.node(f"Mud_{k}", b, (x, 24.4, 1.0)); W.run("wave", nodes=[f"Mud_{k}"], amp=.09, hz=.7 + .2 * k, kx=0, ky=0)
            p = Pen(); p.rod((0, 0, 0), (0, 0, 2.6), .07, STEEL, 6); [p.box(.5 * cos(a), .5 * sin(a), .1, .9, .2, .08, RED, tilt_z=a) for a in (0, pi)]; W.node(f"Stirrer_{k}", p, (x, 24.4, 1.0)); W.run("spin", node=f"Stirrer_{k}", axis="y", rate=1.6 + k * .4, name="stir")
        m.box(-33.5, 24.4, 3.7, 18, .4, .4, NAVY)
        for k in range(3):                                 # triplex pumps
            y = 7 + k * 4.2; m.cbox(-40, y, .9, 5, 2.4, 1.8, (RED, AMBER, TEAL)[k], .12); m.cbox(-36.6, y, .6, 2.0, 1.8, 1.2, STEEL, .08); W.hard(-39.2, y, 0, 6.8, 2.4, 1.9)
            p = Pen(); p.disc(0, 0, 0, .95, .16, INK, "y", 18); p.disc(0, 0, 0, .7, .2, GOLD, "y", 12); [p.rod((0, 0, 0), (.85 * cos(a), 0, .85 * sin(a)), .06, INK, 5) for a in (0, pi / 3, 2 * pi / 3)]; W.node(f"Fly_{k}", p, (-41, y - 1.3, 1.2)); W.run("spin", node=f"Fly_{k}", axis="z", rate=3 + k, name="pumps")
            pipe(m, [(-35.7, y, .7), (-33.6, y, .7), (-33.6, y, 4.2), (-27, y, 4.2)], .15, (RED, AMBER, TEAL)[k])
        m.box(-26.6, 11.4, 2.2, .5, 10.6, .5, NAVY)
        for k in range(3):                                 # three valves in a row open the kill line
            y = 7.4 + k * 3.6; pipe(m, [(-27, y, 4.2), (-25.6, y, 4.2), (-25.6, y, 0)], .18, (RED, AMBER, TEAL)[k]); W.hard(-25.6, y, 0, .5, .5, 3)
            n = valve(W, CE, f"MudValve_{k}", -24.9, y, 1.3, (1, 0), .36, (RED, AMBER, TEAL)[k])
            W.thing("switch", (-24.4, y, 1.4), "Open the " + ("red", "amber", "green")[k] + " valve", node=n, swing=170, group="mud", sound="servo", reach=1.5)
        GOALS.append("Mud valves")
        g = Pen(); g.cbox(0, 0, 0, 3.2, .1, .7, INK, .03); g.text("MUD FLOWING", 0, -.08, 0, .34, "g:8fe9d2", "-y"); W.node("MudFlow", g, (-27, 27.6, 3.4), hide=True)
        W.lay["info"].setdefault("groups", {})["mud"] = dict(need=3, show=["MudFlow"], tick="Mud valves", words="All three open. The mud goes down, comes round and arrives back looking refreshed.")
        person(W, "Mudman_Gil", (-28.6, 18.6, 0), -50, WAVE, "wave", ["People laugh at mud. Then the well coughs, and who do they ask for?", "We do facials on Sundays. Pit three. Bring a towel."], "Gil, mud engineer", crest=hardhat("b37a43"), Coat="81513c", Pants="664633", Skin="ad6849", beard=1)
        W.thing("say", (-27.5, 21.2, 1.2), "Try the mud", words=["Warm, smooth, faintly of digestive biscuits.", "Your hand looks ten years younger than the other one."], sound="water", reach=1.9)
        shelves = [bookcase(W, CE, -20 - k * 0, 27.4, 0, 0, 3, 2.2) for k in range(1)]
        crates(W, CE, -20, 6.4, 0, 5, 5); [barrel(W, CE, -22.4 + k * .8, 5.4, 0, .95, (RED, AMBER, NAVY)[k]) for k in range(3)]
        for x in (-38, -30, -22):
            for y in (11, 20): brass_lamp(W, "Cellar_Ceil", x, y, 4.8, 1.4, 10, .5)


def moonpool():
    m = W.pen(CE)
    z = CEL
    # ROV on its cradle, and the pilot's hut
    p = Pen()
    p.cbox(0, 0, 1.05, 1.5, 2.2, .6, AMBER, .12); p.text("NIGEL", -.77, 0, 1.06, .36, NAVY, "-x"); p.text("NIGEL", .77, 0, 1.06, .36, NAVY, "+x")
    for s in (-1, 1):
        p.box(s * .62, 0, .34, .1, 2.0, .68, INK); p.rod((s * .62, 1.0, .5), (s * .5, 1.6, .55), .05, STEEL, 6); p.rod((s * .5, 1.6, .55), (s * .22, 1.9, .5), .045, STEEL, 6); p.ball(s * .45, 1.1, .95, .14, LAMP, 8, 6); p.disc(s * .5, -1.1, .6, .26, .16, INK, "y", 12)
    p.disc(0, 1.12, 1.0, .28, .1, "s:3d6f86", "y", 14); p.ring(0, 1.16, 1.0, .29, .04, GOLD, "y", 14); p.box(0, 0, .12, 1.4, 1.8, .08, COAL)
    W.node("Nigel", p, (-4, -6, z + .3), 0); m.box(-4, -6, z + .15, 2.4, 2.8, .3, RED); W.hard(-4, -6, z, 2.4, 2.8, 1.6)
    m.box(-4, -6, z + 5.1, .3, 5, .4, NAVY); m.rod((-4, -6, z + 1.7), (-4, -6, z + 5), .03, INK, 5)
    console(W, CE, -8.8, -8, z, -90, 2.6, TEAL, seed=12); monitor_wall(m, -10.2, -8, z + 2.1, 2.6, 1.5, 2, 2, 5, "+x"); m.box(-10.3, -8, z + 1.4, .1, 2.9, 2.8, NAVY); W.hard(-10.3, -8, z, .2, 2.9, 2.8)
    for k, (x, y, zz) in enumerate(((22, -38, BED + 2.6), (9.8, 2, BED + 2.6))): bubbles(f"Leak_{k}", x, y, zz, hide=True)
    tasks = [[22, -38, BED + 3.6, "fix", "Patch the pipeline", "Leak_0"], [12, 1, BED + 3.6, "fix", "Close the wellhead valve", "Leak_1"], [-14, 34.5, BED + 5, "fix", "Wish the squid happy birthday"], [-18, -32, BED + 3.4, "fix", "Open the chest"], [16, -10, -4, "fix", "Bring Nigel home"]]
    goal(W, "fly", (-7.4, -8, z + 1.2), "Pilot Nigel the submarine", "Nigel's dive", node="Nigel", ride="rov", base=[16, -12, -4], turn=-160.0, tasks=tasks, fat=[.8, 1.7], limit=75.0, back=6.5, exit=[-6.6, -8, z + .05], title="Pearl, submarine pilot", reach=2.2,
         words="Two leaks, one birthday and something shiny. Follow the marker.", cheer=["Home in %time seconds. The chest held forty years of lost spoons.", ""])
    person(W, "Pilot_Pearl", (-8, -10.6, z), -20, PLAY, "keys", ["He is called Nigel because he goes down and does not complain.", "The squid is a hundred today. He does not look it. He looks like a squid."], "Pearl, submarine pilot", Coat="447873", Shirt=13, Cut=20, Hair="302428", Skin="d88e61", Specs=1)
    for x, y, zz in ((-14, 0, 2.6), (14, 0, 2.6), (0, 20, 2.6), (0, -18, 2.6), (-30, 0, 2), (30, 0, 2)): W.light(x, y, z + zz + 2, 1.3, 12); m.cbox(x, y, z + 5.6, 1.2, .3, .16, LAMP, .03)
    board(m, "MIND THE SEA", 6, -1.15, z + 1.5, 4, .6, AMBER, NAVY)
    W.thing("say", (6, -2.2, z + 1.2), "Look down the moonpool", words=["Fourteen metres of air, then thirty four of water. Hold on to your sandwich.", "Something down there is wearing a top hat."], reach=2.0)
    for k, (x, y, a) in enumerate(((13, 10, 140), (-1, 11.4, 190), (14, -7, 60), (-30, 0, 90))): crew(W, f"Cellar_{k}", (x, y, z), a, (STAND, HOLD)[k % 2], "idle", (AMBER, RED, WHITE)[k % 3], **(dict(hold=clipboard) if k % 2 else {}))
    for x, y in ((-2, 24), (8, 26), (2, -26.5), (14.6, 26)): crates(W, CE, x, y, z, 3, int(x))
    W.room("Moonpool", -10, 14, -11, 11, z - .5, z + 6)


def pillar(zone, x, y, z, h, c=AMBER, ring_=True):
    m = W.pen(zone)
    m.box(x, y, z + h / 2, .42, .42, h, c); m.box(x, y, z + .3, .6, .6, .6, NAVY); m.box(x, y, z + h - .2, .7, .7, .4, c); W.hard(x, y, z, .6, .6, h)
    if ring_:
        m.ring(x, y - .26, z + 1.75, .32, .085, "e8834a", "y", 14); [m.ring(x, y - .26, z + 1.75, .32, .095, WHITE, "y", 2, k * pi / 2, k * pi / 2 + .35) for k in range(4)]


def furnish():
    """What makes the big rooms lived in."""
    m, z = W.pen(CE), CEL + .05
    with W.place(0, 0, z):
        # the pub: pillars, booths along the sea windows, bunting, a jukebox, a ship's wheel lamp
        for x in (-36, -27): pillar(CE, x, -15.6, 0, 4.8, TEAK)
        for k in range(3):
            x = -36.5 + k * 4.4; table(W, CE, x, -26, 0, 0, 1.8, .9, TEAK, NAVY)
            for s in (-1, 1): sofa(W, CE, x + s * 1.55, -26, 0, -90 * s, 1.6, RED, None)
            m.spin(x, -26, .78, [(0, .07), (.17, .08)], AMBER, 9); lampshade(m, x + .4, -26, .78, .8, "g:ff9a6a")
        guest(W, "Booth_1", (-35.0, -26, 0), 90, SIT, "sip", solid=False, crest=hardhat(TEAL)); guest(W, "Booth_2", (-30.6, -26, 0), 90, SIT, "idle", solid=False)
        for k in range(22):
            t = k / 21; q = (-43 + 25 * t, -16 + .4 * sin(k), 4.3 - .5 * sin(pi * ((t * 3) % 1)))
            m.quad([(q[0] - .24, q[1], q[2]), (q[0] + .24, q[1], q[2]), (q[0], q[1], q[2] - .42)], (RED, AMBER, TEAL, CREAM)[k % 4])
        m.ring(-30, -19.5, 3.5, 1.1, .08, TEAK, "z", 20); [m.rod((-30, -19.5, 3.5), (-30 + 1.4 * cos(a), -19.5 + 1.4 * sin(a), 3.5), .05, TEAK, 5) for a in (j * tau / 8 for j in range(8))]; [m.ball(-30 + 1.1 * cos(a), -19.5 + 1.1 * sin(a), 3.7, .12, LAMP, 7, 5) for a in (j * tau / 8 for j in range(8))]; m.rod((-30, -19.5, 3.5), (-30, -19.5, 4.8), .03, INK, 4); W.light(-30, -19.5, 3.0, 1.6, 9)
        m.cbox(-18, -21.6, .9, 1.0, 1.4, 1.8, PLUM, .2); m.ring(-18.5, -21.6, 1.1, .55, .07, "g:ffd98a", "x", 16); m.ring(-18.5, -21.6, 1.1, .42, .05, "g:7fe3ee", "x", 16); m.box(-18.52, -21.6, .5, .04, .9, .4, GOLD); W.hard(-18, -21.6, 0, 1.0, 1.4, 1.8)
        W.thing("toggle", (-19.2, -21.6, 1.2), "Play the jukebox", off="Unplug the jukebox", words="It has one record. It is a recording of the sea.", sound="fanfare", reach=1.8)
        for k in range(4): barrel(W, CE, -42.8 + (k % 2) * .9, -12 + (k // 2) * .9, 0, 1.1, TEAK)
        for k, x in enumerate((-40.6, -24.6, -19.4)): picture(W, CE, x, -4.45, 2.6, 0, 1.3, .9, k * 2 + 1)
        # dive centre: pillars, a whale overhead, benches, racks of tanks, a mural
        for x in (27, 35): pillar(CE, x, -15.6, 0, 4.8, TEAL)
        p = Pen(); p.oval(0, 0, 0, 1.1, 3.4, 1.0, "4d7f8f", n=14, m=9); p.oval(0, .5, -.25, .95, 2.6, .85, CREAM, n=14, m=8); p.strand([(0, -2.8, .1, .5), (0, -4.2, .4, .22), (0, -4.8, .6, .12)], "4d7f8f", 8)
        for s in (-1, 1): p.surface([[(0, -4.6, .5 + d), (s * 1.3, -5.5, .8 + d), (s * .3, -5.0, .7 + d)] for d in (0, .1)], "4d7f8f"); p.surface([[(s * .9, 1.2, -.3 + d), (s * 2.2, .3, -.8 + d), (s * .9, .4, -.35 + d)] for d in (0, .1)], "4d7f8f"); p.ball(s * .93, 1.9, .05, .1, INK, 7, 5)
        W.node("HangingWhale", p, (31, -9.5, CEL + 3.7 - CEL), 60); m.rod((31, -9.5, 4.4), (31, -9.5, 4.8), .03, INK, 4)
        for k in range(6): x = 18.2; y = -26 + k * 1.15; m.cyl(x, y, .1, 1.3, .24, (AMBER, RED, TEAL)[k % 3], 12); m.cyl(x, y, 1.3, 1.5, .08, STEEL, 8)
        m.box(18.2, -23.1, .9, .7, 7, .08, NAVY); W.hard(18.2, -23.1, 0, .7, 7, 1.5); bench(W, CE, 31, -15.8, 0, 0); bench(W, CE, 21, -18.4, 0, 90)
        for k in range(3): m.cbox(40 - k * 2.2, -5.1, 1.1, 1.9, 1.4, 2.2, CREAM, .05); m.surface([[(39.2 - k * 2.2 + j * .2, -5.86 + .06 * (j % 2), q) for j in range(9)] for q in (.3, 2.0)], (RED, TEAL, AMBER)[k], closed=False)
        W.hard(37.8, -5.1, 0, 6.4, 1.4, 2.2); m.cbox(40.6, -14.2, .0 + .7, .2, .2, 1.4, NAVY, .03)
        crew(W, "Diver_Tam", (24, -20.6, 0), 40, HOLD, "idle", AMBER, hold=tray, Coat="2f6b57", sash=None); guest(W, "Diver_Uma", (29.4, -13, 0), -150, WAVE, "wave", Coat="2f6b57", Pants="2f6b57", Specs=13)
        # tool bench and pipework in the halls
        table(W, CE, 20.6, 18, 0, 90, 4, .9, TEAK, NAVY); [m.box(20.5 + .2 * (k % 2), 16.4 + k * .5, .84, .1, .36, .08, (STEEL, RED, GOLD)[k % 3], tilt_z=k) for k in range(7)]; m.box(17.3, 18, 2.2, .08, 4, 1.4, NAVY); [m.rod((17.38, 16.4 + k * .45, 1.8), (17.38, 16.4 + k * .45, 2.5), .04, (STEEL, RED)[k % 2], 5) for k in range(8)]
        for x in (-33, -23): pillar(CE, x, 13.4, 0, 4.8, RED)
    # cellar corridor: pipe racks overhead
    for k, c in enumerate((RED, TEAL, AMBER, CREAM)):
        pipe(m, [(-15.4 + k * .5, -29, CEL + 5.2), (-15.4 + k * .5, 29, CEL + 5.2)], .16, c); pipe(m, [(13.6 + k * .5, -29, CEL + 5.2), (13.6 + k * .5, 29, CEL + 5.2)], .16, c)
    for x, y in ((-12, -12), (-12, 8), (4, 18), (4, -14)): m.cbox(x, y, CEL + .6, 1.6, 1.6, 1.2, (AMBER, TEAL, RED, NAVY)[int(x + y) % 4], .1); m.cyl(x, y, CEL + 1.2, CEL + 1.7, .5, STEEL, 12); m.ring(x, y, CEL + 1.75, .4, .05, RED, "z", 14); W.hard(x, y, CEL, 1.6, 1.6, 1.8)
    # lounge and control room
    m = W.pen("Block2")
    with W.place(0, 0, F2 + .02):
        for x in (-38, -28): pillar("Block2", x, 17.4, 0, 3.5, TEAK, False)
        table(W, "Block2", -35.2, 16.2, 0, 0, 2.0, 1.1, TEAK, NAVY); m.box(-35.2, 16.2, .9, 1.9, 1.0, .24, TEAK); m.box(-35.2, 16.2, 1.02, 1.7, .8, .02, "3f7048")
        for k in range(4): m.rod((-35.9 + k * .46, 15.3, 1.08), (-35.9 + k * .46, 17.1, 1.08), .015, CHROME, 5); [m.box(-35.9 + k * .46, 15.9 + j * .3, 1.06, .05, .08, .2, (RED, NAVY)[k % 2]) for j in range(3)]
        W.thing("say", (-35.2, 14.9, 1.1), "Play table football", words=["Goal! Everyone on the table falls over with joy.", "Nil nil, after extra time. The goalkeeper has rusted."], sound="rattle", reach=1.7)
        rug(W, "Block2", -33, 22.6, .01, 0, 8, 2.4, NAVY); plant(W, "Block2", -23, 25, 0); plant(W, "Block2", -43, 25.2, 0); bookcase(W, "Block2", -27, 11.35, 0, 180, 3, 2.2); picture(W, "Block2", -37, 11.2, 2.2, 180, 1.6, 1.1, 4); armchair(W, "Block2", -42.4, 17.4, 0, 90, AMBER); floor_lamp(W, "Block2", -42.9, 19, 0)
    m = W.pen("Block3")
    with W.place(0, 0, F3 + .02):
        for x in (-38, -25): pillar("Block3", x, -2.6, 0, 3.5, TEAL, False)
        console(W, "Block3", -36.6, -4.4, 0, 0, 3, TEAL, seed=41); console(W, "Block3", -24.6, 1.0, 0, 0, 3, TEAL, seed=42); table(W, "Block3", -39.4, 5, 0, 0, 3.6, 1.8, TEAK, NAVY); m.box(-39.4, 5, .82, 3.2, 1.5, .02, "9fc6cf"); [m.box(-40.6 + k * .8, 4.8 + .3 * (k % 2), .835, .5, .35, .02, (BEACH, LEAF)[k % 2], tilt_z=k) for k in range(4)]; m.cyl(-38.2, 5.4, .83, .95, .07, RED, 8)
        W.thing("say", (-39.4, 3.6, 1.1), "Read the chart", words=["HERE BE US, it says, with an arrow. The rest is blue.", "Somebody has drawn a whale and labelled it 'Geoffrey, retired'."], reach=1.8); rug(W, "Block3", -31, 1.6, .005, 0, 6.4, 6, NAVY)
        m.cbox(-42.8, 9.8, .9, .9, 1.2, 1.8, RED, .1); m.box(-42.3, 9.8, 1.2, .05, .8, .5, SCREEN); m.cyl(-42.2, 9.8, .6, .72, .06, WHITE, 8); W.hard(-42.8, 9.8, 0, .9, 1.2, 1.8); W.thing("taste", (-41.7, 9.6, 1.2), "Use the coffee machine", items=["a coffee, strong enough to stand on", "tea, by mistake", "soup, by a bigger mistake"], verb="It gives you", reach=1.7)
        plant(W, "Block3", -43, -11, 0); plant(W, "Block3", -19, 10, 0); picture(W, "Block3", -24, 10.8, 2.0, 0, 2.4, 1.4, 2); crew(W, "Ctrl_C", (-36.6, -5.6, 0), 0, PLAY, "keys", WHITE)


# ---------------------------------------------------------------- main deck
def derrick():
    m = W.pen(DR)
    z = FL
    deck(W, DR, -4, 16, -6, 14, z, .5, [(5.2, 6.8, 3.2, 4.8)], "6b6f72", cell=2.5)
    for x in (-3.4, 15.4):
        for y in (-5.4, 13.4): m.box(x, y, (TOP + z) / 2 - .3, .7, .7, z - TOP - .4, AMBER); W.hard(x, y, TOP, .7, .7, 5.4)
    for y in (-5.4, 13.4): m.rod((-3.4, y, TOP), (15.4, y, z - .5), .18, AMBER, 6); m.rod((15.4, y, TOP), (-3.4, y, z - .5), .18, AMBER, 6)
    m.cyl(6, 4, TOP - .4, TOP + 1.2, 1.2, RED, 14); m.cyl(6, 4, TOP + 1.2, TOP + 3.4, .9, NAVY, 14); m.cyl(6, 4, TOP + 3.4, z - .4, .6, RED, 12); W.hard(6, 4, TOP, 2.4, 2.4, 5)
    for k in range(4): a = k * pi / 2 + .4; m.disc(6 + 1.1 * cos(a), 4 + 1.1 * sin(a), TOP + 2.3, .5, .5, AMBER, "x" if k % 2 == 0 else "y", 12)
    rails(W, DR, [(-4, -3.1), (-4, -6), (16, -6), (16, 14), (-4, 14), (-4, -.9)], z); grate_stairs(W, DR, -12.4, -2, TOP, z - TOP, 8.4, 2.0, -90)
    # mast
    truss(m, (6, 4, z), (6, 4, z + 40), 5.0, 1.5, 13, CREAM, .2)
    for x in (-5, 5):
        for y in (-5, 5): W.hard(6 + x, 4 + y, z, .5, .5, 4)
    m.box(6, 4, z + 40.2, 4, 4, .5, RED); m.cbox(6, 4, z + 41.3, 2.4, 2.4, 1.8, NAVY, .1); flag(m, 6, 4, z + 42, RED, GOLD, 4, 2.6); m.ball(7.6, 5.6, z + 41, .3, "g:ff6a4a", 8, 6); W.light(6, 4, z + 43, 2.4, 22, "ff8a6a", night=True)
    p = Pen(); p.cbox(0, 0, 1.2, 1.6, 1.1, 2.2, AMBER, .1); p.disc(0, 0, 1.6, .7, 1.2, RED, "y", 14); p.cyl(0, 0, -.5, .2, .25, STEEL, 10); p.cbox(0, 0, -1.4, .9, .8, 1.5, NAVY, .08); [p.rod((s * .3, 0, 2.2), (s * .3, 0, 24), .03, INK, 4) for s in (-1, 1)]; W.node("TopDrive", p, (6, 4, z + 15))
    p = Pen(); p.cyl(0, 0, -3, 13.6, .16, STEEL, 10); [p.cyl(0, 0, h, h + .5, .24, GOLD, 10) for h in (-2, 3, 8, 13)]; W.node("DrillPipe", p, (6, 4, z))
    p = Pen(); p.cyl(0, 0, 0, .14, 1.5, NAVY, 20); p.cyl(0, 0, .14, .26, .8, RED, 8); [p.box(1.1 * cos(a), 1.1 * sin(a), .16, .3, .3, .06, GOLD, tilt_z=a) for a in (j * pi / 3 for j in range(6))]; W.node("Rotary", p, (6, 4, z)); W.hard(6, 4, z, 2.2, 2.2, 2)
    g = Pen(); g.lathe([(0, .5, .5), (14, .9, .9), (22, 2.4, 2.4), (25, 4.4, 4.4), (26.5, 3.0, 3.0), (27.4, .3, .3)], "s:221d28", 14); r = random.Random(2)
    for k in range(40): a, d = k * 2.4, r.uniform(2, 7); g.ball(d * cos(a), d * sin(a), r.uniform(8, 26), r.uniform(.1, .34), "s:221d28", 6, 4)
    W.node("Gusher", g, (6, 4, z), hide=True)
    for k in range(9): m.cyl(-2.4 + (k % 3) * .34, 6 + (k // 3) * .34, z, z + 13.6, .13, STEEL, 8)   # stands of pipe
    W.hard(-2.0, 6.4, z, 1.2, 1.2, 3); m.box(-2, 6.4, z + 12, 1.6, 1.6, .2, AMBER)
    # driller's cabin
    with W.place(12.2, 9.6, z):
        kw = dict(out=TEAL, inn=CREAM, mull=NAVY, dado=NAVY, h=3.0, z=.02)
        box4(DR, -3.2, 3.2, -2.8, 2.8, kw.pop("z"), kw.pop("h"), s=[win(2.0, 2.6, .9, 2.4), way(4.9, 1.2, "DogHouseDoor", RED, "cabin door", 2.2)], west=[win(2.8, 4.2, .9, 2.4)], e=[win(2.8, 3, .9, 2.4)], **kw)
        ceiling(W, "Derrick_Roof", -3.2, 3.2, -2.8, 2.8, 2.9, 1.6); parapet(W, "Derrick_Roof", -3.2, 3.2, -2.8, 2.8, 3.04, h=.4); planks(W, DR, -3.05, 3.05, -2.65, 2.65, .03, TEAK, base=False)
        q = W.pen(DR); console(W, DR, -2.3, .5, .03, 90, 2.6, NAVY, seed=21); armchair(W, DR, 1.6, 1.8, .03, -30, RED); pendant(W, "Derrick_Roof", 0, 0, 2.9, .6, 1.3, 7, RED); picture(W, DR, .4, 2.55, 1.9, 0, 1.4, .9, 3); m.box(0, 0, 0, .01, .01, .01, INK)
        W.room("Driller's cabin", -3.2, 3.2, -2.8, 2.8, -.5, 3.2)
    goal(W, "gauge", (11.1, 10.1, z + 1.2), "Drill for oil", "Struck oil", turn=90.0, dial="MUD PRESSURE", need=9.0, width=.12, spin=[["Rotary", "y", 7.0], ["DrillPipe", "y", 7.0]], sink=[["DrillPipe", [0, 0, -7]], ["TopDrive", [0, 0, -9]]], show=["Gusher"], fx=[["blast", 0]], spots=[[6, 4, z + 2]], title="Big Sal, driller",
         words="Keep her in the green. Too low and she floods, too high and we lose the hats.", cheer="OIL! Also somebody's car keys. Nobody on this platform has a car.", reach=2.0)
    person(W, "Driller_Sal", (12.8, 8.4, z), 30, HOLD, "idle", ["I can feel the rock through my boots. Today it feels like Thursday.", "Four kilometres down and I have never once seen the bottom."], "Big Sal, driller", hold=clipboard, crest=hardhat(RED), **{**HIVIS, "Skin": "ffc99c", "Hair": "e1ae5e", "Cut": 2})
    for k, (x, y, a) in enumerate(((1.6, 1, -50), (9.6, -.6, 30), (1.8, 8.6, 220))): crew(W, f"Roughneck_{k}", (x, y, z), a, PLAY, ("shake", "idle", "cook")[k], (AMBER, TEAL, RED)[k])
    # monkey board
    with W.place(13.2, -2.6, z):
        lift(W, DR, 0, 0, 2.2, 22, "Call the mast lift")
    zz = z + 22
    deck(W, DR, 9.4, 15.6, -1.48, 8, zz, .25, (), TEAK, cell=1.6); rails(W, DR, [(12.0, -1.48), (9.4, -1.48), (9.4, 8), (15.6, 8), (15.6, -1.48), (14.4, -1.48)], zz)
    for y in (0, 7): m.rod((15.2, y, zz - .2), (8.6, y, zz - 5), .12, AMBER, 6)
    m.rod((14.9, 5, zz), (14.9, 5, zz + 1.2), .05, GOLD, 7); m.rod((14.6, 5, zz + 1.18), (15.4, 5, zz + 1.32), .08, GOLD, 9); W.thing("scope", (14.6, 5, zz + 1.2), "Look through the telescope", turn=-90.0, reach=1.6)
    W.zone("enter", 9.6, 15.4, 0, 7.8, zz - .4, zz + 2.4, tick="Monkey board", words="The monkey board. Forty nine metres above the sea, and still no monkey."); GOALS.append("Monkey board")
    b = Pen(); b.lathe([(-.1, .05, .05), (-.2, .2, .2), (-.5, .27, .27), (-.66, .37, .37), (-.7, .32, .32), (-.4, .2, .2)], GOLD, 14); b.ball(0, 0, -.74, .06, INK, 7, 5); W.node("ShiftBell", b, (10.2, 7.2, zz + 2.5)); m.rod((9.5, 7.2, zz + 2.5), (10.9, 7.2, zz + 2.5), .05, TEAK, 6); [m.rod((x, 7.2, zz), (x, 7.2, zz + 2.5), .05, TEAK, 6) for x in (9.6, 10.8)]
    W.thing("bell", (10.2, 6.4, zz + 1.3), "Ring the shift bell", node="ShiftBell", reach=1.8, words="DONG. A hundred and forty eight people put their boots on. Sorry.")
    W.room("Drill floor", -4, 16, -6, 14, z - .4, z + 8); W.room("Monkey board", 9.4, 15.6, -1.5, 8, zz - .5, zz + 4)


def yard():
    m = W.pen(MA)
    z = TOP
    # pedestal crane and the supply ship
    cx, cy, cz = 36, -22, 33
    m.cyl(cx, cy, z, z + 1, 2.6, NAVY, 18); m.cyl(cx, cy, z + 1, cz - .8, 1.6, AMBER, 16); [m.cyl(cx, cy, z + 3 + k * 3, z + 3.8 + k * 3, 1.65, RED, 16) for k in range(3)]; W.hard(cx, cy, z, 4, 4, 11)
    rig = jib(W, MA, "Crane", cx, cy, cz, 34, AMBER, RED, 1.2, 60)
    loads, tops, spots = [], [], []
    ship(40, -52)
    for k, (x, y, c, t) in enumerate(((31, -51, RED, "TEA"), (39, -51, TEAL, "BISCUITS"), (47, -51, AMBER, "TROMBONES"))):
        p = Pen(); container(p, 0, 0, 0, c); p.text(t, 0, -1.28, 1.3, .7, CREAM, "-y", fit=5); p.text(t, 0, 1.28, 1.3, .7, CREAM, "+y", fit=5); [p.rod((i * 2.8, j * 1.1, 2.5), (0, 0, 3.9), .03, INK, 4) for i in (-1, 1) for j in (-1, 1)]
        n = f"Cargo_{k}"; W.node(n, p, (x, y, 3.3)); loads.append(n); tops.append(3.9); spots.append([19.5 + 0 * k, -27 + k * 3.4, z])
    m.box(19.5, -23.6, z + .02, 7.4, 10.6, .03, "8a9a96"); [m.box(19.5, -28.8 + k * 3.46, z + .035, 7.4, .12, .03, WHITE) for k in range(4)]
    goal(W, "crane", (32.6, -19.2, z + 1.2), "Unload the supply ship", "Crane operator", **rig, loads=loads, tops=tops, spots=spots, span=[9.0, 33.0], carry=30.0, turn=170.0, eye=5.0, title="Crane control", words="Three boxes on the ship, three bays on the deck. Swing, reach, lower. No juggling.", cheer="All aboard! Tea, biscuits and trombones. That is everything a platform needs.", reach=2.3)
    console(W, MA, 32.6, -20.4, z, 180, 1.8, RED, seed=31)
    person(W, "Crane_Boss", (30.2, -19.4, z), 150, WAVE, "wave", ["I used to play guitar in the band. Then I found a bigger instrument.", "Wind from the west, ego from the crane cab. Adjust for both."], "Tibor, crane boss", crest=hardhat(WHITE), **{**HIVIS, "Skin": "e7a777", "beard": 1, "Specs": 13})
    # separators that catch fire for the drill
    for k, c in enumerate((TEAL, ROSE, NAVY)):
        y = 9 + k * 6.5
        hull_x(m, 25, 41, y, z + 2.6, 1.5, c); [m.box(x, y, z + .6, .7, 2.4, 1.2, STONE) for x in (27.5, 38.5)]; W.hard(33, y, z, 16, 3, 4.2)
        pipe(m, [(30, y, z + 4.1), (30, y, z + 5.6), (23, y, z + 5.6), (23, y, z)], .2, CREAM); pipe(m, [(36, y, z + 4.1), (36, y, z + 6.2), (42.6, y, z + 6.2), (42.6, y, z)], .26, (AMBER, RED, TEAL)[k]); W.hard(23, y, z, .5, .5, 3); W.hard(42.6, y, z, .5, .5, 3)
        valve(W, MA, f"SepValve_{k}", 24.6, y - .6, z + 2.3, (-1, 0), .34); m.text(("OIL", "GAS", "GRAVY")[k], 33, y - 1.56, z + 2.6, 1.3, CREAM, "-y")
        W.run("spin", node=f"SepValve_{k}", axis="z", rate=.0, name="none")
    names, ends = [], []
    for k, (x, y, zz) in enumerate(((27, 7.2, z), (33, 7.0, z), (39, 7.2, z), (30, 9, z + 4.1), (36.5, 15.5, z + 4.1))):
        n = f"DeckFire_{k}"; W.node(n, flames(9 + k, .8), (x, y, zz), hide=True); names.append(n); ends.append([x, y, zz + .7]); W.light(x, y, zz + 1.4, 1.6, 9, "ffae5c", node=n)
    p = Pen(); p.rod((0, 0, -.25), (0, 0, .3), .05, GOLD, 9); p.cyl(0, 0, -.45, -.25, .075, RED, 10); p.rod((0, 0, -.15), (0, -.16, -.2), .03, INK, 6); W.node("Nozzle", turned_pen(p), (28, -6, z - 4), hide=True)
    m.cbox(26, -6.6, z + .7, 1.6, .6, 1.4, RED, .06); m.ring(26, -6.2, z + .8, .42, .09, CREAM, "y", 14); m.cyl(24.6, -6.6, z, z + 1.1, .16, RED, 9); m.ball(24.6, -6.6, z + 1.15, .2, RED, 8, 5); W.hard(25.6, -6.6, z, 2.6, .6, 1.5)
    goal(W, "hose", (28.6, -5.6, z + 1.0), "Sound the fire drill", "Fire drill", turn=-12.0, nodes=names, ends=ends, hold="Nozzle", r=1.6, title="Fire team", words="Five fires, one hose. Aim at the bottom of the flames and stay on it.", cheer="Out in %d seconds! The gravy separator may never be the same.", reach=2.3)
    person(W, "Chief_Ember", (30.6, -7, z), 30, HOLD, "idle", ["It is a drill. The fire does not know that.", "If the gravy goes up, we use mash."], "Chief Ember", hold=clipboard, crest=hardhat(RED), Coat="bd3f2d", Pants="221d28", sash=AMBER, Skin="935940", Cut=2, Hair="302428")
    # flare boom
    truss(m, (43, 29, z + .6), (78, 60, 50), 1.6, .7, 12, RED, .16); m.cyl(78, 60, 49, 52, .5, INK, 10); m.strand([(43, 28, z, .22), (44, 30, z + 1, .22), (78, 60, 51, .18)], STEEL, 6)
    W.node("Flare", flames(12, 2.6), (78, 60, 52), hide=True); W.light(78, 60, 55, 4, 60, "ffae5c", node="Flare")
    p = flames(7, .8); W.node("FlarePilot", p, (78, 60, 52))
    # lifeboat on its ramp
    for s in (-1, 1): m.rod((-8 + s * 1.2, 29.6, z + 2.2), (-8 + s * 1.2, 38.5, z - 3.4), .2, AMBER, 7); [m.rod((-8 + s * 1.2, y, z - .4 if y < 31 else CEL), (-8 + s * 1.2, y, zz), .16, AMBER, 6) for y, zz in ((29.8, z + 2.1), (38, z - 3.1))]
    for k in range(6): m.rod((-9.2, 30 + k * 1.6, z + 2.0 - k * 1.0), (-6.8, 30 + k * 1.6, z + 2.0 - k * 1.0), .07, STEEL, 5)
    p = Pen(); hull(p, [(-3.6, .5, .5, 1.1), (-3.2, 1.1, 1.0, 1.15), (0, 1.35, 1.25, 1.25), (2.4, 1.15, 1.05, 1.15), (3.8, .3, .3, .95)], "e8834a", 14); p.cbox(0, -1.4, 2.5, 1.5, 1.8, .8, "e8834a", .14); p.box(0, -.48, 2.55, 1.2, .04, .4, "s:3d6f86"); [p.disc(s * 1.3, y, 1.4, .2, .14, "s:3d6f86", "x", 10) for s in (-1, 1) for y in (-1, .4, 1.8)]; p.text("No 1", -1.4, 1.0, .9, .6, CREAM, "-x"); p.disc(0, -3.7, .6, .4, .1, GOLD, "y", 8)
    W.node("Lifeboat", p, (-8, 32.6, z + .2)); W.nodes[-1]["mat"] = W.nodes[-1]["mat"] @ Matrix.Rotation(radians(-32), 4, "X")
    pts = [[-8, 32.6, z + .2], [-8, 32.8, z + .1], [-8, 38.4, z - 3.3], [-8, 45, z - 10], [-8, 51, 1], [-8, 56, -2.4], [-8, 62, .2], [-8, 72, .0], [-22, 88, .1], [-48, 92, 0], [-74, 74, .1], [-82, 44, 0], [-74, 20, .1]]
    goal(W, "trip", (-5.4, 28.6, z + 1.2), "Launch the lifeboat", "Lifeboat", node="Lifeboat", pts=pts, time=[0, 3.0, 4.6, 5.5, 6.3, 7.0, 8.4, 11, 14.4, 18, 21.8, 25.5, 28.5], face=True, out=[7, -10, 4.4], sound="bell", title="Coxswain", words="Doors shut. Belts on. Three, two, one...", spots=[[-8, 53, .5]], steps=[[3.0, "sound", "rumble"], [6.4, "fx", "splash", 0], [6.4, "sound", "water"], [8.6, "say", "Coxswain", "And up she comes! Everyone still has the same number of teeth."], [15, "say", "Coxswain", "Nobody needs rescuing, so we will take the scenic way round."], [24, "sound", "horn"]], cheer="Winched back up and put away. The boat wants to go again.", exit=[-4, 27.4, z + .05], face_after=180.0, reach=2.4)
    board(m, "LIFEBOAT 1", -3.2, 29.6, z + 2.4, 3.4, .6, "e8834a", CREAM, "-y"); [m.cyl(-3.2 + s * 1.5, 29.6, z, z + 2.1, .06, TEAK, 6) for s in (-1, 1)]
    # arrivals plaza with planting
    board(m, "WELCOME TO AVALON DEEP", -31, -16.6, z + 3.3, 11, 1.0, NAVY, GOLD); [(m.cyl(-31 + s * 5, -16.6, z, z + 2.8, .12, TEAK, 8), W.hard(-31 + s * 5, -16.6, z, .3, .3, 3)) for s in (-1, 1)]; m.text("DAYS SINCE LAST INCIDENT: 0", -31, -16.72, z + 2.5, .34, RED, "-y")
    for s in (-1, 1):
        for k in range(2): m.cbox(-31 + s * (8 + 0 * k), -27 + k * 8, z + .35, 2.2, 2.2, .7, CREAM, .06); m.box(-31 + s * 8, -27 + k * 8, z + .7, 1.9, 1.9, .06, MOSS); flowers(m, -31 + s * 8, -27 + k * 8, z + .7, .8); W.hard(-31 + s * 8, -27 + k * 8, z, 2.2, 2.2, .9)
        lamppost(W, MA, -31 + s * 4.4, -24, z)
    palm(W, MA, -42, -14.6, z, 5, 3); m.cyl(-42, -14.6, z, z + .5, 1.0, TEAL, 12)
    for k in range(5): container(m, 34 + (k % 2) * 6.4 - 4, 27.4 - 0 * k, z + (k // 2) * 2.5, (RED, TEAL, AMBER, NAVY, CREAM)[k]) if k < 4 else None
    W.hard(33.2, 27.4, z, 12.6, 2.4, 5)
    for k, (x, y, a) in enumerate(((-12, -10, 40), (4, -18, 200), (22, -12, 100), (-14, 27, 60), (18, 24, 220), (-22, -20, -30))): crew(W, f"Deck_{k}", (x, y, z), a, (STAND, HOLD, WAVE)[k % 3], ("idle", "idle", "wave")[k % 3], (AMBER, RED, TEAL)[k % 3], **(dict(hold=clipboard) if k % 3 == 1 else {}))
    for x, y in ((-16, -20), (18, -4), (20, 28), (2, 24)): m.cyl(x, y, z, z + 5, .09, AMBER, 7); m.cbox(x, y, z + 5.1, 1.1, .4, .24, LAMP, .04); W.hard(x, y, z, .3, .3, 4); W.light(x, y, z + 4.6, 2.2, 16, "ffe2a8", night=True)
    W.room("Main deck", -44, 44, -30, 30, z - .4, z + 6); W.room("Process deck", 22, 44, 4, 30, z - .4, z + 8); W.room("Crane bay", 14, 44, -30, -12, z - .4, z + 8); W.room("Arrivals plaza", -44, -18, -30, -12.3, z - .4, z + 6)


def turned_pen(p):
    """Lay an upright piece along +Y."""
    p.verts = [(x, z, -y) for x, y, z in p.verts]
    return p


def hull_x(m, x0, x1, y, z, r, c):
    rows = [(x0 - .7, r * .5), (x0, r), (x1, r), (x1 + .7, r * .5)]
    m.surface([[(x, y + q * cos(t * tau / 18), z + q * sin(t * tau / 18)) for t in range(18)] for x, q in rows], c)
    for x in (x0 + 1, (x0 + x1) / 2, x1 - 1): m.ring(x, y, z, r + .03, .09, GOLD, "x", 18)


def ship(x, y):
    m = W.pen("Ship")
    with W.place(x, y, 0):
        rows = [(-24, 0, 5.4, .6), (-22, 0, 6.2, 0), (14, 0, 6.2, 0), (21, 0, 4.0, .6), (26, 0, .4, 1.6)]
        m.surface([[(u, -b, 3 + up), (u, -b * .7, -2), (u, b * .7, -2), (u, b, 3 + up)] for u, _, b, up in rows], "bd3f2d"); m.surface([[(u, -b - .05, 3 + up), (u, -b - .05, 3.5 + up), (u, b + .05, 3.5 + up), (u, b + .05, 3 + up)] for u, _, b, up in rows], NAVY)
        m.slabs(-22, 13, -5.8, 5.8, 3.1, 3.3, TEAK); m.cbox(17, 0, 6.0, 7, 8, 5, CREAM, .2); m.cbox(17.4, 0, 9.6, 5, 9, 2.4, WHITE, .2); m.box(14.86, 0, 9.8, .1, 8.2, 1.1, "s:3d6f86"); m.box(19.96, 0, 9.8, .1, 8.2, 1.1, "s:3d6f86"); m.cyl(17.5, 0, 10.8, 13.4, .9, RED, 12); m.cyl(17.5, 0, 12.4, 13.0, .95, NAVY, 12)
        for s in (-1, 1): m.text("PUNCTUAL IV", 4, s * 6.3, 1.6, 1.4, CREAM, "+y" if s > 0 else "-y")
        container(m, -19, -3, 3.3, NAVY); container(m, -19, 3, 3.3, CREAM)
        guest(W, "Deckhand_1", (-13, 4.6, 3.3), 180, WAVE, "wave", solid=False, crest=hardhat(RED), **HIVIS)


# ---------------------------------------------------------------- crew block
def block():
    m = W.pen("Block1")
    X0, X1, Y0, Y1, HX = -44 + .6, -18, -12, 26, -22
    kw = dict(out=CREAM, trim=TEAL, mull=NAVY, inn=CREAM)
    row = lambda n, L, w=1.9, skip=(): [win(L * (k + .5) / n, w) for k in range(n) if k not in skip]
    for i, z in enumerate((F1, F2, F3)):
        zn = f"Block{i + 1}"
        s = row(6, 25.4) if i != 2 else [win(6.4, 11, .7, 3.0, bars=6), win(19, 11, .7, 3.0, bars=6)]
        e = row(8, 38)
        if i == 0: s = [win(2.5), win(6.5), way(12.7, 2.6, "MessDoor", RED, "mess doors", 2.7), win(19), win(23)]; e = [*[win(3 + 3.6 * k) for k in range(3)], way(24.2, 1.6, "SideDoor", TEAL, "side door"), win(29.5), win(34)]
        if i == 2: e = [win(6, 10, .7, 3.0, bars=6), win(15, 4, .7, 3.0, bars=3), win(28.5), win(34)]
        box4(zn, X0, X1, Y0, Y1, z + .02, 3.98, s=s, e=e, n=row(6, 25.4), west=row(8, 38), **kw)
        m2 = W.pen(zn)
        for a, b, p, q in ((X0 - .3, X1 + .3, Y0 - .3, Y0), (X0 - .3, X1 + .3, Y1, Y1 + .3), (X0 - .3, X0, Y0, Y1), (X1, X1 + .3, Y0, Y1)): m2.slabs(a, b, p, q, z + 3.8, z + 4.06, TEAL if i < 2 else CREAM)
        quoins(W, zn, [(x, y) for x in (X0, X1) for y in (Y0, Y1)], z, z + 3.8, CREAM, RED)
    awning(m, -34, -27.4, Y0 - .2, F1 + 3.3, RED, CREAM, 1.6); board(m, "MESS", -30.7, Y0 - .5, F1 + 3.75, 4, .6, NAVY, GOLD)
    A, B = (HX + .05, -20.05, 13.4, 19.58), (-20.05, X1 - .15, 13.52, 19.6)     # stair wells
    # floors and ceilings
    ix0, ix1, iy0, iy1 = X0 + .15, X1 - .15, Y0 + .15, Y1 - .15
    hall_floor = lambda z, hole, zn: [planks(W, zn, *r, z + .02, CLAY) for r in ((HX, ix1, 11, 13.52), (HX, ix1, 19.58, iy1), ((-20.05, ix1, 13.52, 19.58) if hole is A else (HX, -20.05, 13.52, 19.58)))]
    tiles(W, "Block1", ix0, ix1, iy0, 2, F1 + .02, CREAM, "c9b48a", 1.3, base=False); planks(W, "Block1", ix0, ix1, 2, 11, F1 + .02, TEAK, base=False); tiles(W, "Block1", ix0, -33, 11, iy1, F1 + .02, "c3cdca", "9fb0ae", 1, base=False); tiles(W, "Block1", -33, HX, 11, iy1, F1 + .02, WHITE, "a9d3cb", 1, base=False); planks(W, "Block1", HX, ix1, 11, iy1, F1 + .02, CLAY, base=False)
    planks(W, "Block2", ix0, HX, 15, iy1, F2 + .02, TEAK); planks(W, "Block2", ix0, HX, 11, 15, F2 + .02, TEAK); planks(W, "Block2", ix0, ix1, iy0, 11, F2 + .02, CLAY); hall_floor(F2, A, "Block2")
    planks(W, "Block3", ix0, HX, 11, iy1, F3 + .02, TEAK); tiles(W, "Block3", ix0, ix1, iy0, 11, F3 + .02, "8fa3a6", "7d9195", 1.3); hall_floor(F3, B, "Block3")
    for i, z in enumerate((F1, F2, F3)):
        zn = f"Block{i + 1}_Ceil"; ceiling(W, zn, ix0, HX, iy0, iy1, z + 3.55, 2.4, along="x"); ceiling(W, zn, HX, ix1, iy0, 11, z + 3.55, 2.4, along="x"); ceiling(W, zn, HX, ix1, 19.75, iy1, z + 3.55, 0)
    # partitions
    pk = dict(h=3.6, both=True, t=.2)
    wall(W, "Block1", (X0, 2), (X1, 2), z=F1 + .02, holes=[arch(6, 2.4), arch(19, 2.4)], **pk)
    wall(W, "Block1", (X0, 11), (X1, 11), z=F1 + .02, holes=[way(5, 1.6, "LockerDoor", TEAL, "locker room"), way(15.6, 1.6, "SickDoor", "5fa08f", "sick bay"), arch(23.4, 2.2)], **pk)
    wall(W, "Block1", (-33, 11), (-33, Y1), z=F1 + .02, **pk); wall(W, "Block1", (HX, 11), (HX, Y1), z=F1 + .02, **pk)
    wall(W, "Block2", (HX, 11), (HX, Y1), z=F2 + .02, holes=[arch(11.8, 2)], **pk); wall(W, "Block2", (X0, 11), (X1, 11), z=F2 + .02, holes=[arch(10.4, 1.8)], **pk)
    wall(W, "Block2", (-34, Y0), (-34, 11), z=F2 + .02, holes=[way(2.9 + 5.75 * k, 1.1, f"Cabin{k}Door", (RED, TEAL, AMBER, PLUM)[k], f"cabin {k + 1}", 2.2) for k in range(4)], **pk)
    for k in range(1, 4): wall(W, "Block2", (X0, Y0 + 5.75 * k), (-34, Y0 + 5.75 * k), z=F2 + .02, **pk)
    wall(W, "Block2", (-32, Y0), (-32, 11), z=F2 + .02, holes=[arch(5.4, 2), arch(17, 2)], **pk); wall(W, "Block2", (-32, 0), (X1, 0), z=F2 + .02, **pk)
    wall(W, "Block3", (X0, 11), (X1, 11), z=F3 + .02, holes=[way(5, 1.5, "ManagerDoor", PLUM, "manager's office"), way(15.6, 1.5, "RadioDoor", TEAL, "radio room"), arch(23.4, 2.2, 2.6)], **pk)
    wall(W, "Block3", (-33, 11), (-33, Y1), z=F3 + .02, **pk); wall(W, "Block3", (HX, 11), (HX, Y1), z=F3 + .02, **pk)
    # stairs: up the west side, back down the east, up the west again
    stairs(W, "Block1", -21, 13.5, F1 + .02, 4.0, 6.1, 1.7, 0, CLAY, rails=(0, 1), carpet=RED)
    stairs(W, "Block2", -19.1, 19.6, F2 + .02, 4.0, 6.1, 1.7, 180, CLAY, rails=(0, 1), carpet=RED)
    stairs(W, "Block3", -21, 13.5, F3 + .02, 4.0, 6.1, 1.7, 0, CLAY, rails=(0, 1), carpet=RED)
    railing(W, "Block2", (-20.05, 13.4), (-20.05, 19.7), F2 + .02); railing(W, "Block2", (-22, 13.35), (-20.05, 13.35), F2 + .02)
    railing(W, "Block3", (-20.05, 19.65), (X1, 19.65), F3 + .02)
    for z in (F1, F2, F3): pendant(W, "Block1" if z == F1 else "Block2" if z == F2 else "Block3", -20, 23, z + 3.5, .7, 1.4, 8, TEAL); picture(W, f"Block{1 + int((z - F1) / 4)}", -20, 25.8, z + 1.9, 0, 1.5, 1.0, int(z) + 1)


def lamps(zone, z, pts, c=NAVY, e=1.4):
    for x, y in pts: pendant(W, zone, x, y, z + 3.5, .8, e, 9, c)


def floor1():
    m = W.pen("Block1")
    with W.place(0, 0, F1 + .02):
        # mess
        for k, (x, y) in enumerate(((-38.6, -8.6), (-38.6, -5), (-23, -8.6), (-23, -5), (-23, -1.4))):
            table(W, "Block1", x, y, 0, 0, 5, .9, TEAK, NAVY, cloth=(RED, CREAM)[k % 2]); feast(m, x, y, .78, 4.4, k)
            for s in (-1, 1): bench_(x, y + s * .85, s)
        for k in range(7): x, y, s = ((-40.2, -8.6, -1), (-38, -8.6, 1), (-37, -5, -1), (-24.6, -8.6, 1), (-22, -5, -1), (-23.4, -1.4, 1), (-40, -5, 1))[k]; guest(W, f"Mess_{k}", (x, y + s * .85, 0), 0 if s < 0 else 180, SIT, ("sip", "idle", "clap")[k % 3], solid=False, **(dict(crest=hardhat((AMBER, RED, TEAL)[k % 3])) if k % 2 else {}))
        counter(W, "Block1", -31, -2.4, 0, 0, 6, .8, RED); kitchen(W, "Block1", -31, 1.45, 0, 0, 6.4, NAVY, name="Galley", cups=False); fridge(W, "Block1", -35.2, 1.3, 0, 0, "GalleyFridge")
        person(W, "Chef_Barnacle", (-31, -1.2, 0), 180, SERVE, "cook", ["Five meals a day. Six if the helicopter is late.", "It is called Force Ten Stew because of what it does to the table."], "Chef Barnacle", apron=WHITE, chefhat=True, Shirt=4, Coat="f7f1dc", beard=2, Skin="ffc99c", Hair="a8a2a1")
        goal(W, "taste", (-31, -3.6, 1.2), "Queue for dinner", "Dinner", items=["Force Ten Stew. It moves by itself", "fish, caught this morning, still surprised", "sticky toffee pudding the size of a lifebelt"], verb="You are handed", reach=2.2); board(m, "TODAY: STEW. TOMORROW: STEW.", -31, 1.85, 3.0, 6.4, .5, NAVY, GOLD)
        # lobby and induction
        counter(W, "Block1", -31, 8.6, 0, 0, 4, .8, NAVY); board(m, "INDUCTION", -31, 10.85, 2.95, 4, .55, RED, CREAM); rug(W, "Block1", -31, 5.4, .01, 0, 5, 3, RED); sofa(W, "Block1", -41, 7, 0, 90, 2.4, TEAL, CREAM); armchair(W, "Block1", -38.6, 3.2, 0, 180, RED); plant(W, "Block1", -42.4, 3.2, 0); plant(W, "Block1", -19, 3, 0); bookcase(W, "Block1", -24.6, 10.7, 0, 0, 2.2, 2.2)
        goal(W, "quiz", (-31, 7.4, 1.2), "Take the safety induction", "Safety induction", title="Safety Officer Plumb", need=2, words="Three questions. Then you may touch things.", reach=2.2, cheer=["Certified! Here is a badge that says you read the booklet.", "Not quite. Walk nowhere, touch nothing, and come back."],
             asks=[["The alarm sounds. What do you do?", ["Walk to the lifeboat", "Film it", "Finish the stew"], 0, ["Correct. Walking, not cartwheeling.", "The alarm has better lighting than you do.", "Understandable. Wrong."]], ["What goes on your head?", ["A hard hat", "A soft hat", "A seagull"], 0, ["Correct! Hard side out.", "It is in the name of the other one.", "Kevin does not do hats. Kevin has a hat."]], ["Who may press the big red button?", ["Anyone", "Nobody", "The manager, once"], 1, ["No. No. No.", "Correct. Not even a little.", "She has had her once."]]])
        person(W, "Officer_Plumb", (-31, 9.6, 0), 180, SERVE, "idle", ["Zero days since the last incident. It was a small incident. It was a Tuesday.", "Hold the handrail. Hold it like you mean it."], "Plumb, safety officer", crest=hardhat(WHITE), Shirt=4, Outer=1, OuterColor="df9030", Coat="fff4da", Skin="ad6849", Specs=1)
        # lockers
        for k in range(7): x = -42 + k * 1.1; m.cbox(x, 25.5, 1.0, 1.0, .6, 2.0, (RED, AMBER, TEAL, NAVY)[k % 4], .03); m.box(x, 25.18, 1.5, .5, .02, .1, INK); m.ball(x + .35, 25.17, 1.0, .03, GOLD, 5, 4)
        W.hard(-38.7, 25.5, 0, 7.8, .6, 2); bench(W, "Block1", -38, 22.4, 0, 0)
        suit = [("Rig_Plain", dict(Coat="536663", Shirt=13, Cut=3, Knit=BRICK)), ("Rig_Hivis", dict(crest=hardhat(AMBER), **HIVIS)), ("Rig_Survival", dict(Coat="e8834a", Pants="e8834a", gloves=INK, ShoeColor=INK, Specs=13, sash="f4eee1", Cut=8)), ("Rig_Sou", dict(Coat="daa445", OuterColor="daa445", Outer=2, Pants="daa445", ShoeColor=INK, crest=lambda h: (h.lathe([(.16, .5, .56, -.1), (.2, .34, .36), (.44, .28, .28), (.52, .05, .05)], AMBER, 14)))), ("Rig_Tux", dict(Shirt=6, Outer=6, OuterColor="221d28", Coat="fff4da", Leg=3, Pants="221d28", crest=hardhat(INK)))]
        n = costumes(W, (-42.0, 17, 0), -90, suit)
        mirror(W, "Block1", -41.2, 17, 0, 90, n, ["shore clothes", "hi-vis orange", "a survival suit", "yellow oilskins", "a dinner jacket and hard hat"], ["Shore clothes. The sea has noticed.", "Orange. Visible from orbit and from the canteen.", "A survival suit. Warm, buoyant, squeaks when you walk.", "Yellow oilskins. You now know eleven shanties.", "Black tie, black hat. For formal leaks."], "Work gear", "Try on your work gear", "Locker room")
        clothes_rail(W, "Block1", -35, 13, 0, 0, 3, 7); [m.ball(-36.4 + k * .5, 11.5, 1.9, .16, (AMBER, RED, WHITE, TEAL)[k % 4], 9, 5) for k in range(7)]
        # sick bay
        for k in range(2): bed(W, "Block1", -31.6 + 0 * k, 15 + k * 5, 0, 90, 1.3, TEAL, WHITE)
        guest(W, "Patient_Reg", (-31.4, 20, .58), -90, LIE, "still", solid=False); m.box(-32.8, 12.2, 1.8, .1, 1.5, 1.2, WHITE); m.box(-32.72, 12.2, 1.8, .03, .9, .26, RED); m.box(-32.72, 12.2, 1.8, .03, .26, .9, RED)
        basin(W, "Block1", -24, 25.3, 0, 0); bookcase(W, "Block1", -27, 25.6, 0, 0, 2, 2.1, c=WHITE); counter(W, "Block1", -25.6, 15, 0, 90, 2.4, .7, "5fa08f")
        goal(W, "quiz", (-29.2, 20, 1.1), "Treat the patient", "Sick bay", title="Nurse Halyard", need=2, words="This is Reg. He says it hurts everywhere. He is pointing with a broken finger.", reach=2.0, cheer=["Cured! Reg points at things with joy.", "Reg is now bandaged to the bed. It is a start."], asks=[["What is wrong with Reg?", ["Everything", "His finger", "His hat"], 1, ["That is what he thinks.", "The finger! Very good, doctor.", "The hat is fine. The hat is magnificent."]], ["What do we use?", ["A splint", "A lifeboat", "More stew"], 0, ["A splint. He can hold a fork again.", "A bit much. Hold that thought.", "Stew caused this."]]])
        person(W, "Nurse_Halyard", (-26.6, 18.4, 0), 70, HOLD, "idle", ["Splinters, sunburn and one man who swallowed a whistle. He is easy to find.", "The sea is good for you. The stairs are not."], "Nurse Halyard", hold=clipboard, Shirt=4, Coat="5fa08f", Outer=2, OuterColor=WHITE, Cut=6, Hair="61372b", Skin="f2b98f")
        for q in (("Mess hall", -44, -18, -12, 2), ("Induction lobby", -44, -18, 2, 11), ("Locker room", -44, -33, 11, 26), ("Sick bay", -33, -22, 11, 26), ("Stair hall", -22, -18, 11, 26)): W.room(*q, -.3, 3.6)
    lamps("Block1_Ceil", F1, ((-38, -6), (-31, -8), (-24, -6), (-38, 6.5), (-29, 5), (-22, 6.5), (-38, 15), (-38, 21), (-28, 15), (-28, 22)), RED)


def bench_(x, y, s):
    m = W.pen("Block1"); m.cbox(x, y, .44, 4.8, .4, .08, TEAK, .02); [m.box(x + q * 2, y, .2, .1, .34, .4, NAVY) for q in (-1, 1)]; W.hard(x, y, 0, 4.8, .4, .48); seat(W, x - .9 * s, y, .54, turn=0 if s < 0 else 180)


def floor2():
    m = W.pen("Block2")
    with W.place(0, 0, F2 + .02):
        who = (("Captain's fishing cabin", RED), ("The poet's cabin", TEAL), ("The twins' cabin", AMBER), ("Your cabin", PLUM))
        for k, (name, c) in enumerate(who):
            y = -12 + 5.75 * k + 2.87
            bed(W, "Block2", -42.0, y - .6, 0, 90, 1.5, c, CREAM, lie=k != 3); nightstand(W, "Block2", -42.9, y + 1.0, 0, 90); rug(W, "Block2", -38.4, y, .01, 90, 2.2, 1.6, c); picture(W, "Block2", -38.6, y + 2.72, 1.9, 0, 1.1, .8, k * 3 + 2); table(W, "Block2", -36, y + 2.2, 0, 0, 1.6, .7, TEAK, NAVY); clothes_rail(W, "Block2", -36.4, y - 2.3, 0, 0, 1.8, k); pendant(W, "Block2_Ceil", -38.8, y, 3.5, .6, 1.2, 6, c)
            W.room(name, -44, -34, y - 2.87, y + 2.87, -.3, 3.6)
        y = lambda k: -12 + 5.75 * k + 2.87
        for j in range(5): m.rod((-38.6 + j * .2, y(0) + 2.6, .02), (-39.4 + j * .3, y(0) + 2.7, 2.2), .02, TEAK, 5)
        [m.box(-36.5 + j * .24, y(1) + 2.2, .8 + j * .02, .2, .28, .02 + .04 * j, CREAM) for j in range(4)]; W.thing("say", (-36, y(1) + 1.6, 1.0), "Read the poem", words=["\"Oh sea, you are extremely wide. I had a sandwich. Then I cried.\"", "\"The gull came down. The gull went up. The gull has taken my good cup.\""], reach=1.6)
        bed(W, "Block2", -36.2, y(2) - 1.6, 0, 180, 1.2, c=AMBER, throw=RED, lie=False)
        goal(W, "seat", (-42.0, y(3) - .8, .72), "Try your bunk", "Your bunk", turn=180.0, reach=2.2); m.text("WELCOME", -43.2, y(3) + 2.0, 2.6, .3, RED, "+x")
        guest(W, "Twin_A", (-38.6, y(2) + .6, 0), 120, STAND, "idle", Coat="df9030", Cut=13); guest(W, "Twin_B", (-39.8, y(2) + .9, 0), -110, STAND, "idle", Coat="df9030", Cut=13)
        # gym
        for k in range(3):
            x = -28 + k * 3; m.cbox(x, -9, .18, 1.0, 2.2, .3, INK, .05); b = Pen(); [b.box(0, -1 + j * .25, 0, .8, .1, .02, CREAM) for j in range(9)]; W.node(f"Belt_{k}", b, (x, -9, .345)); [m.rod((x + s * .5, -8, .3), (x + s * .5, -7.9, 1.2), .035, STEEL, 6) for s in (-1, 1)]; m.box(x, -7.9, 1.25, 1.1, .12, .3, NAVY); m.box(x, -7.97, 1.27, .7, .02, .16, SCREEN); W.hard(x, -9, 0, 1.0, 2.2, .34)
        crew(W, "Runner_Jo", (-25, -9, .34), 0, STAND, "dance", AMBER); W.thing("say", (-28, -9.6, 1.0), "Step on the treadmill", words=["You run four hundred metres and remain exactly here.", "The treadmill faces the sea. The sea is winning."], reach=1.7)
        m.rod((-21, -10.6, 1.0), (-21, -7.6, 1.0), .03, CHROME, 7); [m.disc(-21, y_, 1.0, .42, .16, RED, "y", 16) for y_ in (-10.3, -7.9)]; m.cbox(-21.9, -9.1, .42, .5, 1.6, .12, NAVY, .04); [m.rod((-21, y_, 0), (-21, y_, 1.0), .05, STEEL, 6) for y_ in (-9.8, -8.4)]; W.hard(-21, -9.1, 0, .9, 3.2, 1.1)
        W.thing("say", (-22.6, -9.1, 1.1), "Lift the weights", words=["Up it goes! It says 200 kg. It is painted balsa.", "Somebody has written 'well done' on the underside."], sound="clunk", reach=1.7); m.lathe([(1.0, .3, .3, -4, -20), (2.2, .34, .34, -4, -20), (2.3, .1, .1, -4, -20)], RED, 12); m.rod((-20, -4, 2.3), (-20, -4, 3.5), .02, INK, 4); W.hard(-20, -4, .9, .6, .6, 1.4); W.thing("say", (-20.8, -4, 1.4), "Hit the punchbag", words=["Biff. It swings. It swings back.", "The bag has a small drawing of a spreadsheet on it."], sound="clunk", reach=1.6); tiles(W, "Block2", -31.8, -18.2, -11.8, -.1, .03, "3f7fb5", "4c8cc0", 1.5, base=False)
        # laundry
        for k in range(5):
            x = -29.6 + k * 1.5; m.cbox(x, 10.4, .55, 1.2, .9, 1.1, WHITE, .05); d = Pen(); d.disc(0, 0, 0, .4, .06, "s:3d6f86", "y", 16); [d.ball(.2 * cos(j * 2.1), -.04, .2 * sin(j * 2.1), .11, (RED, AMBER, TEAL)[j], 7, 5) for j in range(3)]; d.ring(0, -.04, 0, .42, .04, CHROME, "y", 16); W.node(f"Washer_{k}", d, (x, 9.93, .56)); W.run("spin", node=f"Washer_{k}", axis="z", rate=2 + k, name="wash")
        W.hard(-26.6, 10.4, 0, 7.4, .9, 1.1); [m.rod((-31, 3 + k * 1.6, 2.5), (-19, 3 + k * 1.6, 2.5), .012, INK, 4) for k in range(2)]; [m.surface([[(-30 + j * 1.4, 3 + (j % 2) * 1.6 + d, 2.5), (-29.2 + j * 1.4, 3 + (j % 2) * 1.6 + d, 2.5), (-29.2 + j * 1.4, 3 + (j % 2) * 1.6 + d, 1.75), (-30 + j * 1.4, 3 + (j % 2) * 1.6 + d, 1.75)] for d in (0, .03)], (RED, CREAM, AMBER, TEAL, ROSE, NAVY)[j % 6]) for j in range(8)]
        W.thing("toggle", (-26.6, 9.2, 1.0), "Spin cycle", off="Back to delicates", boost=["wash", 5.0], words="One hundred and forty eight people. Two hundred and ninety five socks.", reach=2.0, sound="rumble"); person(W, "Laundry_Vi", (-22, 7, 0), 100, SERVE, "idle", ["Everything comes back pink. It is a red platform.", "Found a fish in a pocket once. Clean fish."], "Vi, laundry", apron=WHITE, Coat="6d3558", Cut=16, Hair="a8a2a1", Skin="ffc99c")
        # lounge and cinema
        screen(W, "Block2", -33, 25.2, 0, 0, 4.4, "LoungeScreen")
        for k in range(3): sofa(W, "Block2", -37 + k * 4, 20.6, 0, 180, 2.8, (RED, NAVY, TEAL)[k], CREAM)
        guest(W, "Film_1", (-37.5, 20.6, 0), 0, SIT, "idle", solid=False); guest(W, "Film_2", (-32.4, 20.6, 0), 0, SIT, "clap", solid=False); bookcase(W, "Block2", -42.9, 22, 0, 90, 3, 2.3); piano(W, "Block2", -41, 13.4, 0, 90); rug(W, "Block2", -31, 16.4, .01, 0, 5, 2.6, RED); round_table(W, "Block2", -25, 16, 0, 0, .7, TEAK); [chair(W, "Block2", -25 + 1.1 * cos(a), 16 + 1.1 * sin(a), 0, a * 180 / pi - 90, TEAL) for a in (0, 1.57, 3.14, 4.71)]
        W.thing("say", (-25, 15, 1.0), "Finish the jigsaw", words=["Four thousand pieces, all sea. The last piece is a seagull. Kevin took it.", "You place one blue piece. There is applause from the sofas."], reach=1.7)
        for q in (("Crew corridor", -34, -32, -12, 11), ("Gym", -32, -18, -12, 0), ("Laundry", -32, -18, 0, 11), ("Crew lounge", -44, -22, 11, 26)): W.room(*q, -.3, 3.6)
        [m.box(-33, y_, .03, 1.1, 4.8, .02, RED) for y_ in (-8, -2, 4)]
    lamps("Block2_Ceil", F2, ((-33, -8), (-33, 0), (-33, 7), (-26, -8), (-21, -5), (-26, 5), (-21, 5), (-38, 18), (-31, 18), (-25, 22)), TEAL)


def floor3():
    m = W.pen("Block3")
    with W.place(0, 0, F3 + .02):
        # control room looks out at the mast
        for x in (-36, -31, -26): console(W, "Block3", x, -9.4, 0, 0 + 180 * 0, 4, NAVY, seed=int(-x))
        console(W, "Block3", -20.6, -3, 0, -90, 5, NAVY, seed=77); monitor_wall(m, -33, 10.75, 2.0, 7, 2.2, 5, 2, 8, "-y")
        with W.place(-31, 1.6, 0):
            q = W.pen("Block3"); q.cyl(0, 0, 0, .9, 1.7, TEAK, 24); q.cyl(0, 0, .9, .96, 1.8, NAVY, 24); q.cyl(0, 0, .96, 1.0, 1.5, WATER, 24); W.hard(0, 0, 0, 3, 3, 1.1)
            for i in (-1, 1):
                for j in (-1, 1): q.cyl(i * .5, j * .34, .96, 1.3, .07, AMBER, 8)
            q.box(0, 0, 1.32, 1.5, 1.0, .06, SLATE); q.box(-.5, .05, 1.5, .4, .6, .3, CREAM); q.lathe([(1.35, .16, .16, 0, .1), (2.1, .04, .04, 0, .1)], CREAM, 4)
            W.thing("say", (0, -1.9, 1.2), "Look at the model", words=["The whole platform, one to a hundred. There is a tiny you in the control room.", "Somebody has put a tiny Kevin on it. Kevin approves."], reach=2.2)
        goal(W, "toggle", (-26, -8.0, 1.2), "Light the flare", "Flare", off="Turn the flare down", show=["Flare"], sound="whoosh", words="Whoomph! Ships can set their clocks by it. Marshmallows are forbidden.", reach=1.9)
        goal(W, "storm", (-36, -8.0, 1.2), "Run the storm drill", "Storm drill", title="Control room", words="Force ten. Nothing to worry about. The stew is worse.", calm="All clear. The sea apologises.", reach=1.9)
        m.cyl(-31, -8.9, 1.05, 1.2, .2, AMBER, 14); m.cyl(-31, -8.9, 1.2, 1.3, .14, "g:ff6a4a", 14); m.box(-31, -8.9, 1.36, .42, .42, .3, CLEAR)
        goal(W, "scene", (-31, -7.9, 1.2), "Press the big red button", "Big red button", length=8.5, spots=[[-31, -4, F3 + 3]], title="", reach=1.9, steps=[[0, "sound", "clunk"], [.3, "say", "Platform", "YOU HAVE PRESSED THE BUTTON."], [.4, "sound", "horn"], [2.6, "say", "Control room", "Nobody panic. Plumb, sit down."], [3.0, "act", "Ctrl_A", "cheer"], [3.0, "act", "Ctrl_B", "fume"], [5.0, "say", "Platform", "THANK YOU. THE COFFEE MACHINE IS NOW ON."], [5.1, "sound", "fanfare"], [5.1, "fx", "confetti", 0]])
        person(W, "Ctrl_A", (-33.6, -7.4, 0), 190, PLAY, "keys", talk=False, crest=None, Coat="447873", Cut=20, Skin="ffc99c", Specs=1); person(W, "Ctrl_B", (-23, -3.4, 0), -90, PLAY, "keys", talk=False, Coat="6d3558", Cut=7, Skin="73432f"); [armchair(W, "Block3", x, 4.8, 0, 180, NAVY) for x in (-25, -22)]
        person(W, "Controller_Faye", (-28.4, -3.6, 0), 60, HOLD, "idle", ["From here I can see everything that is about to be my problem.", "Green is good. Amber is Tuesday. Red is the gravy again."], "Faye, shift controller", hold=clipboard, Shirt=4, Coat="fff4da", Outer=1, OuterColor=NAVY, Cut=2, Hair="302428", Skin="bf7651")
        # radio room
        table(W, "Block3", -27.5, 24.6, 0, 0, 5, 1.0, TEAK, NAVY)
        for k in range(4): m.cbox(-29.4 + k * 1.2, 24.8, 1.06, 1.0, .6, .6, (NAVY, TEAK, TEAL, RED)[k], .05); m.disc(-29.6 + k * 1.2, 24.48, 1.1, .16, .04, GOLD, "y", 12); m.box(-29.15 + k * 1.2, 24.48, 1.15, .3, .03, .14, LAMP)
        p = Pen(); p.rod((0, 0, 0), (0, 0, .28), .03, INK, 6); p.ball(0, 0, .32, .07, STEEL, 8, 5); W.node("RadioMic", p, (-27.4, 24.2, .8)); monitor_wall(m, -27.5, 25.75, 2.3, 5, 1.0, 5, 1, 4)
        goal(W, "scene", (-27.5, 23.4, 1.2), "Answer the radio", "Radio room", length=15, spots=[[-27, 23, F3 + 2.4]], title="", reach=2.0, steps=[[0, "sound", "buzz"], [.6, "say", "Radio", "Avalon Deep, this is the pleasure boat Wobbly Duchess. We are sinking. Over."], [4.6, "say", "Radio", "Correction. We are in a bath. There are three of us. One has a piano. Over."], [8.8, "say", "Sparks", "Hold on, Duchess. A helicopter is on the roof and a brave idiot is on the stairs."], [12.4, "say", "Radio", "How brave? Over."], [12.4, "sound", "chime"]])
        person(W, "Sparks", (-24.2, 22.6, 0), 60, STAND, "idle", ["Every mayday gets an answer. Every wrong number gets a song.", "The helideck is up the last flight of stairs. Take the red one."], "Sparks, radio operator", Coat="daa445", Shirt=13, Cut=13, Hair="a34a28", Skin="f2b98f", Ear=1); sofa(W, "Block3", -30.5, 14, 0, 90, 2, TEAL, AMBER); rug(W, "Block3", -27, 18, .01, 0, 4, 3, TEAL); picture(W, "Block3", -32.85, 19, 2, 90, 1.8, 1.2, 9)
        # manager's office
        table(W, "Block3", -38.4, 20, 0, 0, 2.8, 1.2, CLAY, NAVY); armchair(W, "Block3", -38.4, 21.7, 0, 0, RED, sit=False); person(W, "Manager_Quill", (-38.4, 21.5, 0), 180, SIT, "idle", ["Welcome to Avalon Deep. We have not sunk once. It is in the brochure.", "I pressed it. The button. I will not be taking questions."], "Ms Quill, platform manager", solid=False, Shirt=6, Outer=6, OuterColor="6d3558", Coat="fff4da", Cut=19, Hair="a8a2a1", Skin="935940", Ear=4)
        [chair(W, "Block3", x, 18.4, 0, 180, NAVY) for x in (-39.2, -37.4)]; lampshade(m, -39.5, 20.1, .78); bookcase(W, "Block3", -36, 25.6, 0, 0, 3, 2.3); case(W, "Block3", -41.6, 13.4, 0); m.spin(-41.6, 13.4, .9, [(0, .14), (.06, .05), (.2, .05), (.3, .16), (.5, .2)], GOLD, 12); W.thing("say", (-41.6, 14.6, 1.2), "Read the trophy", words=["BEST KEPT PLATFORM, 1928. Runner up: a different photograph of this platform."], reach=1.8); picture(W, "Block3", -43.1, 20, 2.0, 90, 1.5, 1.6, 7); rug(W, "Block3", -38.4, 17.4, .01, 0, 5, 3.4, PLUM); plant(W, "Block3", -34, 24.8, 0)
        for q in (("Control room", -44, -18, -12, 11), ("Radio room", -33, -22, 11, 26), ("Manager's office", -44, -33, 11, 26)): W.room(*q, -.3, 3.6)
    lamps("Block3_Ceil", F3, ((-38, -5), (-31, -5), (-24, -5), (-38, 5), (-25, 5), (-38, 15), (-38, 21), (-28, 15), (-28, 21)), NAVY)


def roof():
    m = W.pen(HE)
    z = ROOF + .04
    deck(W, HE, -43.6, -17.8, -12.2, 26.2, z, .3, [(-21.95, -20.05, 13.4, 19.58)], "7b8f8a", edge=CREAM)
    rails(W, HE, [(-43.5, 12.5), (-43.5, 26.1), (-17.9, 26.1), (-17.9, -12.1), (-21, -12.1)], z, c=CREAM); railing(W, HE, (-21.95, 13.4), (-21.95, 19.7), z); railing(W, HE, (-20.05, 13.4), (-20.05, 19.7), z); railing(W, HE, (-21.95, 13.4), (-20.05, 13.4), z)
    cx, cy, R = -33, 0, 12.6
    P = [(cx + R * cos(pi / 8 + k * pi / 4), cy + R * sin(pi / 8 + k * pi / 4)) for k in range(8)]
    m.surface([[(x, y, q) for x, y in P] for q in (PAD - .4, PAD)], "3f5f5a"); W.col.surface([[(x, y, q) for x, y in P] for q in (PAD - .4, PAD)], INK)
    for r_, c in ((9.4, AMBER),):
        for k in range(40): a = k * tau / 40; m.box(cx + r_ * cos(a), cy + r_ * sin(a), PAD + .012, .5, 1.5, .02, c, tilt_z=a)
    for q in ((-1.5, 0, .7, 5), (1.5, 0, .7, 5), (0, 0, 3, .7)): m.box(cx + q[0], cy + q[1], PAD + .012, q[2], q[3], .02, WHITE)
    for k in range(8):                                     # net round the edge, and lights
        a, b = P[k], P[(k + 1) % 8]
        if k == 1: continue
        o = lambda p, d: (cx + (p[0] - cx) * d, cy + (p[1] - cy) * d)
        m.quad([(*a, PAD - .1), (*b, PAD - .1), (*o(b, 1.1), PAD + .25), (*o(a, 1.1), PAD + .25)], "c:cfe9ef"); m.rod((*o(a, 1.1), PAD + .25), (*o(b, 1.1), PAD + .25), .05, AMBER, 5)
        mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); ang = atan2(b[1] - a[1], b[0] - a[0]); W.col.box(*o(mid, 1.0), PAD + .4, hypot(b[0] - a[0], b[1] - a[1]), .1, .8, INK, tilt_z=ang)
    for k in range(16): a = k * tau / 16; m.ball(cx + 11.4 * cos(a), cy + 11.4 * sin(a), PAD + .06, .12, ("g:8fe9d2", LAMP)[k % 2], 7, 5)
    for x in (-41, -33, -25):
        for y in (-8, 0, 8): m.rod((x, y, z), (x, y, PAD - .4), .16, AMBER, 7)
    grate_stairs(W, HE, -33, 15.2, z, PAD - z, 3.4, 2.4, 180); m.box(-33, 11.75, PAD - .2, 2.4, .7, .4, "3f5f5a"); W.hard(-33, 11.75, PAD - .4, 2.4, .8, .4)
    spin = heli(W, "Rescue", cx, cy, PAD, 90, RED, CREAM, ("Pilot_Ace", dict(Coat="bd3f2d", Skin="935940", crest=hardhat(WHITE), Specs=13)), "RESCUE")
    surv = survivors()
    tasks = [[*surv[0][1], "lift", "Winch up the bather", surv[0][0]], [*surv[1][1], "lift", "Winch up the sunbather", surv[1][0]], [*surv[2][1], "lift", "Winch up the pianist", surv[2][0]], [cx, cy, PAD, "land", "Back to the helideck"]]
    goal(W, "fly", (-29.2, 4.4, PAD + 1.2), "Fly the rescue", "Sea rescue", node="Rescue", ride="heli", base=[cx, cy, PAD], turn=90.0, spin=spin, tasks=tasks, cruise=44.0, limit=210.0, back=17.0, exit=[-27, 7, PAD + .05], title="Coastguard", words="Three people adrift to the west. Hover above each one and the winch does the rest.", cheer=["All three aboard in %time seconds. The piano says thank you, in C.", ""], reach=3.2)
    person(W, "Marshal_Wick", (-27, 8.2, PAD), 130, WAVE, "wave", ["Red one is for rescues. The blue one by the plaza does tours.", "Keep low, keep left, keep hold of your hat."], "Wick, deck marshal", crest=hardhat(WHITE), **{**HIVIS, "Skin": "d88e61", "Specs": 13})
    # roof garden behind the pad
    for k in range(4):
        x = -41.6 + k * 2.6; m.cbox(x, 22.6, z + .35, 1.5, 5.4, .7, TEAK, .04); m.box(x, 22.6, z + .7, 1.3, 5.2, .05, MOSS); W.hard(x, 22.6, z, 1.5, 5.4, .8)
        for j in range(8): y = 20.4 + j * .62; m.rod((x, y, z + .7), (x, y, z + 1.5), .025, OLIVE, 4); m.oval(x, y, z + 1.25, .22, .22, .28, (LEAF, HEDGE)[j % 2], n=7, m=4); [m.ball(x + .18 * cos(a), y + .18 * sin(a), z + 1.1 + .15 * a / 4, .07, (RED, AMBER)[k % 2], 6, 4) for a in (0, 2, 4)]
    goal(W, "taste", (-36.5, 18.4, z + 1.1), "Pick a tomato", "Roof garden", items=["a tomato, slightly salted by the weather", "a strawberry. The helicopter has blown the rest to Iceland", "a radish with opinions"], verb="You pick", reach=2.6); label(m, "ROOF GARDEN", -32.8, 19, z, "-y", 1.3, "Crops, downwash permitting"); bench(W, HE, -27, 23.4, z, 0); person(W, "Gardener_Sol", (-31.6, 21.6, z), 110, HOLD, "idle", ["They said nothing grows on steel. They had not met my courgettes.", "Every landing is a hurricane. I plant everything lying down."], "Sol, cook's gardener", hold=tray, Shirt=13, Coat="71813a", apron="b37a43", Hat=7, HatColor=CANVAS, Skin="73432f")
    p = Pen(); p.rod((0, 0, 0), (0, 0, .3), .04, STEEL, 6); [p.rod((0, 0, .3), (.6 * cos(a), .6 * sin(a), .3), .02, STEEL, 4) for a in (0, 2.09, 4.19)]; [p.ball(.6 * cos(a), .6 * sin(a), .3, .12, RED, 8, 5) for a in (0, 2.09, 4.19)]; m.rod((-18.6, 25, z), (-18.6, 25, z + 4), .06, CREAM, 6); W.node("WindCups", p, (-18.6, 25, z + 4)); W.run("spin", node="WindCups", axis="y", rate=4.0, name="wind")
    W.room("Block roof", -44, -17.8, 12.6, 26.2, z - .4, z + 4); W.room("Rescue helideck", -46, -20, -12.6, 12.6, PAD - .6, PAD + 5)


def survivors():
    """Adrift: a bath, an inflatable flamingo and a grand piano."""
    m = W.pen("Adrift")
    out = []
    with W.place(-118, -46, .1): bath(W, "Adrift", 0, 0, 0, 20, name="SeaBath"); W.lay["things"].pop()
    person(W, "Adrift_Bather", (-118, -46, .3), -60, dict(SIT, arm=(150, 150), fore=(20, 20)), "cheer", talk=False, solid=False, Coat="5fa08f", Shirt=14, Cut=17, Skin="ffc99c", crest=lambda h: h.lathe([(.2, .33, .32), (.4, .3, .29), (.5, .12, .12)], ROSE, 12)); out.append(("Adrift_Bather", [-118, -46, .3]))
    x, y = -112, 62
    m.ring(x, y, .25, 1.6, .42, "e58aa6", "z", 18); m.strand([(x, y + 1.6, .4, .34), (x, y + 2.1, 1.4, .26), (x, y + 1.6, 2.4, .22), (x, y + 2.2, 2.7, .22)], "e58aa6", 8); m.rod((x, y + 2.3, 2.68), (x, y + 2.8, 2.35), .12, INK, 7); m.cyl(x, y, .0, .12, 1.3, "e58aa6", 14)
    person(W, "Adrift_Sunbather", (x, y, .15), -70, WAVE, "wave", talk=False, solid=False, Coat="eba952", Shirt=14, Specs=13, Hat=7, HatColor=CANVAS, Skin="bf7651", Cut=11); out.append(("Adrift_Sunbather", [x, y, .15]))
    x, y = -34, 118
    with W.place(x, y, -.3): piano(W, "Adrift", 0, 0, 0, 160); W.lay["things"].pop()
    person(W, "Adrift_Pianist", (x - .5, y - .3, .68), 200, WAVE, "bow", talk=False, solid=False, Shirt=6, Outer=6, OuterColor="221d28", Coat="fff4da", Leg=3, Pants="221d28", Cut=7, Skin="73432f"); out.append(("Adrift_Pianist", [x - .5, y - .3, .68]))
    return out


def arrivals():
    """The second pad, hung off the south-west corner, with the tour helicopter."""
    m = W.pen(MA)
    z, cx, cy, R = TOP, -32, -42.4, 11.4
    P = [(cx + R * cos(pi / 8 + k * pi / 4), cy + R * sin(pi / 8 + k * pi / 4)) for k in range(8)]
    m.surface([[(x, y, q) for x, y in P] for q in (z - .5, z)], "41627a"); W.col.surface([[(x, y, q) for x, y in P] for q in (z - .5, z)], INK)
    m.slabs(-36, -28, -33, -30, z - .5, z, "41627a"); W.hard(-32, -31.5, z - .5, 8, 3, .5)
    for k in range(36): a = k * tau / 36; m.box(cx + 8.4 * cos(a), cy + 8.4 * sin(a), z + .012, .45, 1.46, .02, CREAM, tilt_z=a)
    for q in ((-1.4, 0, .6, 4.6), (1.4, 0, .6, 4.6), (0, 0, 2.8, .6)): m.box(cx + q[0], cy + q[1], z + .012, q[2], q[3], .02, WHITE)
    for k in range(8):
        a, b = P[k], P[(k + 1) % 8]
        if k != 1: rails(W, MA, [a, b], z, c=CREAM)
        m.rod((*a, z - .4), (cx + (a[0] - cx) * .4, -31, CEL + .5), .2, AMBER, 7)
    rails(W, MA, [P[1], (-27.8, -30.1)], z, c=CREAM); rails(W, MA, [P[2], (-36.2, -30.1)], z, c=CREAM)
    spin = heli(W, "Tour", cx, cy, z, 120, NAVY, AMBER, ("Pilot_Bea", dict(Coat="1a3958", Skin="f2b98f", crest=goggles(), Cut=16)), "TOURS")
    pts = [[cx, cy, z], [cx, cy, z + .6], [cx, cy, 34], [-70, -60, 42], [-100, -10, 44], [-84, 62, 42], [-20, 104, 46], [58, 106, 58], [118, 62, 58], [112, -20, 46], [70, -84, 34], [10, -92, 30], [-30, -72, 34], [cx, cy, 33], [cx, cy, z + .5], [cx, cy, z]]
    t = [0, 2.5]
    for a, b in zip(pts[1:], pts[2:]): t.append(t[-1] + max(1.5, (Vector(b) - Vector(a)).length / (17 if len(t) < 13 else 7)))
    goal(W, "trip", (-36, -38.6, z + 1.2), "Take the helicopter tour", "Helicopter tour", node="Tour", pts=pts, time=t, spin=spin, seat=[-.45, 1.5, 2.0], tilt=-.3, face=True, level=True, sound="propeller", title="Bea, tour pilot", words="Seat belt, headset, boiled sweet. Off we go.", steps=[[9, "say", "Bea, tour pilot", "On your right, the roof. On your left, the rest of the planet."], [17, "say", "Bea, tour pilot", "That is the mast. Sixty seven metres. They let a person sit up there."], [26, "sound", "propeller"], [27, "say", "Bea, tour pilot", "The big candle is the flare. Please do not make a wish."], [37, "say", "Bea, tour pilot", "And the supply ship Punctual. She is late."]], cheer="Down, soft as a cushion. Tips are accepted in biscuits.", exit=[-38, -37, z + .05], reach=3.0)
    person(W, "Greeter_Moss", (-34.4, -27.2, z), 190, WAVE, "wave", ["Welcome aboard! That is the crew block, that is the mast, and that noise is normal.", "Cellar deck down the yellow stairs. Rescues off the roof. Dinner any time."], "Moss, deck host", crest=hardhat(AMBER), **{**HIVIS, "Skin": "ffc99c", "beard": 1, "Hair": "a34a28"})
    W.room("Arrivals helipad", -44, -20, -54, -30, z - .6, z + 5)


def main():
    sea(); structure(); landing(); pub(); dive(); generators(); mudroom(); moonpool(); derrick(); yard(); block(); floor1(); floor2(); floor3(); furnish(); roof(); arrivals()
    W.lay["info"].update(title="Avalon Deep", spawn=[-25.8, -36.2, TOP + .1], turn=14.0, sea=0.0, rescue=[-8, -30, LAND + .1], goal="Platform duties", goals=GOALS, intro="Welcome to Avalon Deep, forty miles from the nearest anything. There are %d duties on your card." % len(GOALS), goal_done="Every duty done! Kevin salutes first. It is a great honour.", bottom=-40.0,
                         walks=[["into the mess", [-30.7, -14.6, TOP + .1], 0, 2.4, 1, -11, 1], ["up the crew stairs", [-21, 12.2, TOP + .1], 0, 3.4, 2, F2 - .2, 1], ["up to the helideck", [-33, 16.6, ROOF + .1], 180, 2.4, 2, PAD - .2, 1], ["down to the cellar deck", [-13, 25.4, TOP + .1], 180, 4.4, 2, CEL + .4, -1]],
                         shots=[["arrival", [-25.8, -37, TOP + 1.7], [-18, 0, 30], []], ["control", [-19, 9, F3 + 2.4], [-33, -8, F3 + 1], []], ["mess", [-19, 1, F1 + 2.6], [-36, -8, F1 + .8], []], ["drill", [9, 0, 0], [0, 0, 0], ["Drill for oil"]], ["crane", [5, 0, 0], [0, 0, 0], ["crane"]], ["hose", [3.4, 0, 0], [0, 0, 0], ["hose"]], ["rescue", [13, 0, 0], [0, 0, 0], ["Fly the rescue"]], ["dive", [12, 0, 0], [0, 0, 0], ["Pilot Nigel the submarine"]], ["lifeboat", [5.2, 0, 0], [0, 0, 0], ["Launch the lifeboat"]], ["tour", [24, 0, 0], [0, 0, 0], ["Take the helicopter tour"]], ["pub", [-18, -6, CEL + 3.4], [-38, -20, CEL + 1], []], ["power", [18, 5, CEL + 3.4], [34, 18, CEL + 1], []], ["storm", [-60, -70, 12], [0, 0, 26], ["storm"]]])
    print(len(GOALS), "goals")
    W.finish()
    W.shots([
        ("platform", (-96, -112, 50), (2, 0, 22), 30, []),
        ("platform_low", (74, -98, 6), (0, 0, 24), 26, []),
        ("arrivals", (-24, -50, 27), (-27, 0, 28), 22, []),
        ("main_deck_cutaway", (-70, -62, 92), (-6, 0, 22), 30, ["Block3", "Block2", "Block1_Ceil", HE, "Rescue", "Pilot_Ace", "Derrick_Roof"]),
        ("mess_hall", (-19, 1, 24), (-35, -9, 21.6), 17, []),
        ("crew_lounge", (-23, 12, 28), (-37, 23, 25.8), 17, []),
        ("control_room", (-19, 10, 32), (-34, -9, 30), 17, []),
        ("rusty_anchor", (-18, -5, 18), (-38, -20, 15), 17, []),
        ("dive_centre", (18, -5, 18), (36, -22, 15), 17, []),
        ("generator_hall", (18, 5, 18), (36, 18, 15), 17, []),
        ("mud_room", (-18, 27, 18), (-38, 12, 15), 17, []),
        ("moonpool", (-9, -14, 18.4), (6, 4, 14), 18, []),
        ("drill_floor", (-2.6, -4.6, 30), (9, 6, 30), 18, []),
        ("helideck", (-15, -20, 42), (-34, 4, 34), 24, []),
        ("sea_bed", (30, -60, -24), (-10, 10, -28), 22, ["Sea"]),
    ])


main()
