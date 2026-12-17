"""Halcyon Island: a private island with two mansions, a club, a yacht dock, a pool party and six celebrities.

Every building has a furnished interior. The moving nodes and everything you can use are listed in
LuxuryIsland.layout.json, which StoryAttractions/demo reads.
Run: blender --background --factory-startup --python-exit-code 1 --python build_luxury_island.py [-- none | view names]
"""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from story_props import *

W = World("LuxuryIsland", Path(__file__).resolve().parent)
SEA = -.7
win = lambda at, w=2.0, z0=1.15, z1=3.0: dict(at=at, w=w, z0=z0, z1=z1, kind="win")


def shore(a):
    """Outline of the waterline."""
    return 1 + .035 * sin(3 * a + .6) + .03 * sin(5 * a + 2)


def edge(a, t):
    return (100 * t * shore(a) * cos(a), 72 * t * shore(a) * sin(a))


# ---------------------------------------------------------------- land and sea
def island():
    n = 72
    ring = lambda t, z: [(*edge(k * tau / n, t), z) for k in range(n)]
    land = W.pen("Island")
    levels = [(.84, 0, BEACH), (.9, -.14, BEACH), (.96, -.5, "f0dcb0"), (1.02, -1.0, "dcc490"), (1.1, -1.7, "b9b48c"), (1.22, -2.8, "7fa598"), (1.45, -4.5, "3f8590")]
    for (t0, z0, _), (t1, z1, c) in zip(levels, levels[1:]):
        for pen in (land, W.col) if t1 <= 1.11 else (land,):
            pen.surface([ring(t0, z0), ring(t1, z1)], c if pen is land else INK, caps=False)
    W.col.surface([ring(1.07, -3), ring(1.07, .12)], INK, caps=False)
    top = [edge(k * tau / n, .84) for k in range(n)]
    path = "e3d3b0"
    lawn = [edge(k * tau / n, .74 + .03 * sin(k * 1.1)) for k in range(n)]
    regions = [(rect(-10.2, 10.2, -10.2, -.8), None), (rect(-1.7, 1.7, -60.4, -20), path), (rect(-44, -24, 1, 4), path), (rect(24, 44, 2, 5), path), (rect(-1.5, 1.5, 34, 46), path),
               (ngon(0, 51, 6.4, 28), path), (ngon(50, -32, 8.5, 28), "8d979b"), (rect(34, 37, -27, 2.2), path), (rect(34, 43, -32, -29), path), (lawn, LAWN)]
    for m, c in ((W.pen("Lawn", flat=True), BEACH), (W.col, INK)):
        flat(m, top, regions if m is not W.col else regions[:1], c)
    rnd = random.Random(4)
    for k in range(70):                                    # mown patches and tufts
        x, y = rnd.uniform(-70, 70), rnd.uniform(-44, 52)
        if inside((x, y), lawn) and not (abs(x) < 28 and -22 < y < 38) and not (40 < abs(x) < 68 and -8 < y < 22) and abs(x) > 3 and not (40 < x < 60 and -42 < y < -22):
            for j in range(4):
                a = j * 1.6 + k
                land.quad([(x + .2 * cos(a), y + .2 * sin(a), 0), (x + .2 * cos(a + 1), y + .2 * sin(a + 1), 0), (x + .4 * cos(a + .5), y + .4 * sin(a + .5), .3)], (LEAF, HEDGE)[j % 2])
    sea = Pen()
    rows = [[(*edge(k * tau / n, t), SEA) for k in range(n)] for t in (.9, 1.1, 1.5, 3, 12)]
    sea.surface(rows, WATER, caps=False)
    W.node("Sea", sea)
    deep = W.pen("Seabed", flat=True)
    flat(deep, ngon(0, 0, 1200, 32), [], "1f6f80", -4.6)
    for k in range(9):                                     # reef rocks and distant islets
        a = k * .7 + .3
        x, y = edge(a, 1.16 + .05 * (k % 3))
        if abs(x) > 26 or y > 0:
            land.oval(x, y, -1.2, 2 + k % 3, 1.6, 1.3, SLATE, n=8, m=5)
            land.oval(x + 1.6, y + .8, -1.3, 1.2, 1.1, .9, "6f7a80", n=7, m=4)
    for x, y, r, h in ((-430, 380, 90, 46), (-290, 450, 60, 30), (390, 420, 110, 60), (520, 180, 60, 26)):
        land.lathe([(-3, r, r * .7, y, x), (h * .35, r * .7, r * .5, y, x), (h * .8, r * .3, r * .22, y, x), (h, r * .08, r * .07, y, x)], "5c8a74", 11)
    for x0, x1, y0, y1 in ((-34, -26, -8, -6.8), (26, 34, -8, -6.8)):
        hedge(W, "Garden", x0, x1, y0, y1)


# ---------------------------------------------------------------- Villa Halcyon
def villa():
    V, U, R = "Villa", "Villa_Upper", "Villa_Roof"
    out, H = CANVAS, 4.2
    m = W.pen(V)
    # ground floor shell, walked anticlockwise
    wall(W, V, (-18, -10), (18, -10), h=H, out=out, holes=[win(3), win(6.5), win(10), dict(at=18, w=2.4, z1=3.0, kind="door", name="FrontDoor", label="front door", col=NAVY), win(26), win(29.5), win(33)])
    wall(W, V, (18, -10), (18, 10), h=H, out=out, holes=[win(1.7, 1.5), win(8.3, 1.5), win(13), win(17)])
    wall(W, V, (18, 10), (-18, 10), h=H, out=out, holes=[win(4.95), win(10.9, 1.6), dict(at=18, w=2.2, z1=2.8, kind="door", name="GardenDoor", label="garden door", col=NAVY), win(26.5), win(30)])
    wall(W, V, (-18, 10), (-18, -10), h=H, out=out, holes=[win(13), win(17)])
    wall(W, V, (-5, -10), (-5, 10), h=H, both=True, holes=[dict(at=3.6, w=2.8, z1=3.1, kind="arch")])
    wall(W, V, (5, -10), (5, 10), h=H, both=True, holes=[dict(at=3.6, w=2.8, z1=3.1, kind="arch")])
    wall(W, V, (-18, 0), (-5, 0), h=H, both=True, holes=[dict(at=9.5, w=1.2, z1=2.5, kind="door", name="LibraryDoor", label="library door")])
    wall(W, V, (5, 0), (18, 0), h=H, both=True, holes=[dict(at=3.5, w=1.2, z1=2.5, kind="door", name="KitchenDoor", label="kitchen door")])
    wall(W, V, (-14.5, 0), (-14.5, 10), h=H, both=True, dado=None, holes=[dict(at=5, w=1.5, z1=2.5)])
    tiles(W, V, -5, 5, -10, 10, 0, CREAM, NAVY, 1.0, border=TEAK)
    planks(W, V, -18, -5, -10, 0)
    planks(W, V, -18, -5, 0, 10, across=True, c=CLAY)
    planks(W, V, 5, 18, -10, 0, across=True)
    tiles(W, V, 5, 18, 0, 10, 0, CREAM, TEAL, .8)
    # grand stairs up both sides of the foyer
    for s in (-1, 1):
        stairs(W, V, s * 4.0, -1.5, 0, 4.2, 7.5, 1.6, rails=(s > 0, s < 0), carpet=RED)
    for s in (-1, 1):
        ceiling(W, U, *sorted((s * 5, s * 18)), -10, 10, 4.0 - .02, 1.6)
    ceiling(W, U, -5, 5, 6, 10, 3.98, 1.6)
    # upper floor
    planks(W, U, -18, -5, -10, 10, 4.2)
    planks(W, U, 5, 18, -10, 10, 4.2)
    planks(W, U, -5, 5, 6, 10, 4.2, across=True)
    railing(W, U, (-3.2, 6), (3.2, 6), 4.2)
    up = dict(z=4.2, h=3.4)
    w2 = lambda at, wd=2.0: win(at, wd, 1.0, 2.6)
    wall(W, U, (-18, -10), (18, -10), out=out, holes=[w2(3), w2(6.5), w2(10), w2(18, 3), w2(26), w2(29.5), w2(33)], **up)
    wall(W, U, (18, -10), (18, 10), out=out, holes=[w2(11.5, 1.4), w2(18.5, 1.4)], **up)
    wall(W, U, (18, 10), (-18, 10), out=out, holes=[w2(4), w2(9), w2(18, 3), w2(26.6, 1.8), w2(33.2, 1.8)], **up)
    wall(W, U, (-18, 10), (-18, -10), out=out, holes=[w2(3), w2(7), w2(15)], **up)
    for s, nm in ((-1, "Master"), (1, "Screening")):
        wall(W, U, (s * 5, -10), (s * 5, 10), both=True, holes=[dict(at=18, w=1.3, z1=2.4, kind="door", name=nm + "Door", label={"Master": "master suite", "Screening": "games room"}[nm])], **up)
    wall(W, U, (-18, 0), (-5, 0), both=True, holes=[dict(at=3.5, w=1.2, z1=2.4, kind="door", name="BathDoor", label="bathroom"), dict(at=10, w=1.2, z1=2.4, kind="door", name="DressingDoor", label="dressing room")], **up)
    wall(W, U, (-11, -10), (-11, 0), both=True, **up)
    wall(W, U, (5, 0), (18, 0), both=True, holes=[dict(at=3, w=1.4, z1=2.4, kind="door", name="CinemaDoor", label="cinema")], **up)
    tiles(W, U, -17.8, -11.2, -9.8, -.2, 4.215, CREAM, TEAL, .7, base=False)
    ceiling(W, R, -18, 18, -10, 10, 7.6, 1.8)
    hip(W, R, 0, 0, 7.72, 36, 20, 3.6)
    quoins(W, V, [(x, y) for x in (-18, 18) for y in (-10, 10)], 0, 4.2)
    quoins(W, U, [(x, y) for x in (-18, 18) for y in (-10, 10)], 4.2, 7.6)
    m2 = W.pen(U)
    for a, b, c, d in ((-18.2, 18.2, -10.3, -10.1), (-18.2, 18.2, 10.1, 10.3), (-18.3, -18.1, -10.2, 10.2), (18.1, 18.3, -10.2, 10.2)):
        m2.slabs(a, b, c, d, 4.1, 4.36, CREAM)
    # portico and pediment
    m.slabs(-6.2, 6.2, -13.4, -10, -.3, 0, STONE)
    W.hard(0, -11.7, -.3, 12.4, 3.4, .3)
    for x in (-5.4, -2.6, 2.6, 5.4):
        column(m, x, -12.7, 0, 7.2, .36, CREAM, 14)
        W.hard(x, -12.7, 0, .8, .8, 3)
    r = W.pen(R)
    r.slabs(-6.3, 6.3, -13.5, -9.7, 7.2, 7.75, CREAM)
    r.surface([[(-6.6, y, 7.75), (6.6, y, 7.75), (0, y, 10.2)] for y in (-13.7, -8)], ROOFGREEN)
    r.surface([[(-5.6, y, 7.85), (5.6, y, 7.85), (0, y, 9.75)] for y in (-13.76, -13.68)], CREAM)
    r.disc(0, -13.78, 8.55, .55, .08, GOLD, n=20)
    r.text("H", 0, -13.84, 8.55, .7, NAVY, "-y")
    r.text("VILLA HALCYON", 0, -13.52, 7.47, .42, NAVY, "-y")
    for x in (-13, 13):
        awning(m, x - 4.6, x + 4.6, -10.16, 3.75, TEAL, CREAM, 1.0)
    for x in (-12.8, 12.8):
        for k in range(5):
            flowers(m, x + (k - 2) * 1.8, -10.9, 0, .5, 9)
    W.room("Villa Halcyon foyer", -5, 5, -10, 10, -.5, 4)
    W.room("Salon", -18, -5, -10, 0); W.room("Library", -14.5, -5, 0, 10); W.room("The vault", -18, -14.5, 0, 10)
    W.room("Dining room", 5, 18, -10, 0); W.room("Kitchen", 5, 18, 0, 10)
    W.room("Gallery landing", -5, 5, 5, 10, 4, 8); W.room("Master bedroom", -18, -5, 0, 10, 4, 8); W.room("Bathroom", -18, -11, -10, 0, 4, 8)
    W.room("Dressing room", -11, -5, -10, 0, 4, 8); W.room("Games room", 5, 18, 0, 10, 4, 8); W.room("Cinema", 5, 18, -10, 0, 4, 8)

    # foyer
    chandelier(W, R, 0, 0, 7.6, 1.5, 2.3)
    W.light(0, -6, 3.4, 1.4, 9); W.light(0, 8, 3.2, 1.2, 8)
    round_table(W, V, 0, 1.5, 0, 0, .8)
    m.spin(0, 1.5, .75, [(0, .12), (.2, .18), (.35, .1), (.42, .14)], "s:447873", 12)
    flowers(m, 0, 1.5, 1.12, .34, 16)
    rug(W, V, 0, -5.5, 0, 90, 6, 3, RED)
    for x in (-1, 1):
        plant(W, V, x * 4.3, -9.2, 0, 1.7)
        picture(W, V, x * 4.78, 8.2, 2.2, -90 * x, 1.6, 1.1, 5 + x)
    person(W, "Butler", (-1.9, -7.4, 0), -160, HOLD, "idle", ["Welcome to Villa Halcyon. Wipe your feet, then your calendar.", "The library has a book that is not a book.", "Dinner is at eight. The party is at whenever you tell the DJ."], "Mr. Pell, butler",
           Shirt=6, Outer=6, OuterColor=INK, Coat="fff4da", Leg=3, Pants=INK, Cut=16 if False else 22, Hair="a8a2a1", Skin="f2b98f", hold=tray, gloves=WHITE, Trim="f4eee1")
    # salon
    fireplace(W, V, -17.6, -5, 0, 90, "SalonFire")
    sofa(W, V, -13.6, -5.2, 0, -90, 2.6, NAVY); sofa(W, V, -15.4, -8.5, 0, 180, 2.2, TEAL); armchair(W, V, -15.3, -1.5, 0, 0, RED)
    rug(W, V, -15.5, -5, 0, 90, 4.6, 2.8)
    table(W, V, -15.5, -5, 0, 0, .9, 1.4, TEAK, GOLD, .42)
    piano(W, V, -8.3, -4.6, 0, 180)
    picture(W, V, -10.4, -.22, 2.4, 0, 2.2, 1.3, 9); picture(W, V, -17.0, -.22, 2.3, 0, 1.0, 1.2, 7)
    plant(W, V, -5.8, -9.2, 0, 1.8, NAVY); floor_lamp(W, V, -17.2, -9.2)
    pendant(W, U, -14.5, -5, 3.98, 1.0); pendant(W, U, -8.5, -5, 3.98, 1.0)
    guest(W, "SalonGuest1", (-13.7, -5.8, 0), 90, SIT, formal=True); guest(W, "SalonGuest2", (-10.8, -7.6, 0), 40, HOLD, "sip", True, hold=flute)
    # library and vault
    for x in (-12.9, -10.6):
        bookcase(W, V, x, 9.6, 0, 0, 2.2, 3.2)
    bookcase(W, V, -13.3, .38, 0, 180, 1.9, 3.2); bookcase(W, V, -14.12, 1.9, 0, 90, 2.4, 3.2); bookcase(W, V, -14.12, 8.0, 0, 90, 2.6, 3.2)
    bookcase(W, "_case", 0, 0, 0, 0, 1.9, 2.75, .3, solid=False)
    W.node("SecretCase", W.pens.pop("_case"), (-14.14, 5, 0), 90)
    W.thing("slide", (-13.7, 5, 1.3), "Pull the red book", off="Close the bookcase", node="SecretCase", by=[0, 0, -2.7], sound="rumble", words="Click. The bookcase sinks into the floor.", secret="vault")
    table(W, V, -9, 5, 0, 90, 2.2, 1.1, TEAK, NAVY); lampshade(m, -9, 5.6, .76, 1.1)
    m.box(-9, 4.6, .8, .34, .46, .03, CREAM); m.box(-9.2, 5, .81, .5, .36, .06, RED)
    chair(W, V, -8, 4.8, 0, -90); armchair(W, V, -6.4, 8.6, 0, -35, MOSS); rug(W, V, -9, 5, 0, 90, 4, 3, MOSS); brass_lamp(W, U, -9, 5, 3.98); floor_lamp(W, V, -5.7, 9.4)
    person(W, "Sir_Alder_Finch", (-6.5, 3.1, 0), 60, HOLD, "idle", ["I have written forty mysteries. The killer is always the person holding the canapes.", "Take this. It says: to my dearest interruption, A. F."], "Sir Alder Finch, novelist", star="Sir Alder Finch",
           Shirt=7, Outer=2, OuterColor="664633", Coat="f4eee1", Knit="953a42", Leg=8, Pants="4c3d43", Cut=22, Hair="ded2c4", beard=1, Specs=1, Skin="ffc99c", hold=clipboard)
    for k in range(5):                                     # the vault
        for j in range(5 - k):
            m.box(-17.1 + (j + k / 2) * .36, 8.7, .62 + k * .13, .32, .7, .12, GOLD)
    table(W, V, -16.4, 8.7, 0, 0, 2.4, .9, NAVY, NAVY, .56)
    for k, y in enumerate((1.6, 3.4)):
        case(W, V, -17.2, y, 0, .8, .8, .8)
        m.spin(-17.2, y, .9, [(0, .14), (.04, .14), (.06, .03), (.22, .03), (.3, .13), (.48, .16)], GOLD, 12)
    picture(W, V, -17.8, 6, 2.2, 90, 1.6, 1.2, 3)
    W.light(-16.3, 5, 3.0, 1.5, 8, "ffd98a")
    W.thing("say", (-16.4, 8.2, 1.0), "Count the gold", words=["Fifteen bars. You put all fifteen back."], sound="coin")
    # dining
    table(W, V, 11.5, -5, 0, 0, 6.2, 1.5, TEAK, NAVY, cloth=WHITE)
    for k in range(5):
        x = 9.1 + k * 1.2
        chair(W, V, x, -6.2, 0, 180, RED); chair(W, V, x, -3.8, 0, 0, RED)
        for y in (-5.5, -4.5):
            m.cyl(x, y, .77, .785, .15, CREAM, 14); m.cyl(x, y, .785, .8, .1, GOLD, 12); m.spin(x + .24, y, .77, [(0, .04), (.01, .012), (.1, .012), (.2, .045)], "s:cfe9ef", 8)
    for x in (9.8, 11.5, 13.2):
        m.cyl(x, -5, .77, .82, .07, GOLD, 8); m.cyl(x, -5, .82, 1.15, .025, CREAM, 6); m.ball(x, -5, 1.19, .035, LAMP, 6, 4)
    chandelier(W, U, 11.5, -5, 3.98, .9, 1.4, 1.8, 9)
    bottles(W, V, 17.6, -5, 1.2, -90, 3.2, 3); counter(W, V, 17.4, -5, 0, -90, 3.4, .5, NAVY, glow=False, h=.95)
    picture(W, V, 14.5, -.22, 2.4, 0, 2.2, 1.3, 13); plant(W, V, 17.2, -9.2, 0, 1.6); plant(W, V, 5.9, -.9, 0, 1.6)
    W.thing("taste", (11.5, -5.7, .9), "Try a canape", items=["smoked trout blini", "fig and goat cheese tart", "saffron arancino", "lobster roll, two bites, one regret"], reach=2.2)
    # kitchen
    kitchen(W, V, 11.5, 9.55, 0, 0, 7, TEAL, name="VillaKitchen", cups=False); fridge(W, V, 16.8, 9.5, 0, 0, "VillaFridge")
    counter(W, V, 11.5, 5.2, 0, 0, 4.4, 1.1, TEAL, CREAM, CREAM, False, .92, 4)
    for k in range(4):
        m.lathe([(1.02, .16, .16, 5.3, 10 + k), (1.07, .19, .19, 5.3, 10 + k)], CREAM, 12)
        for j in range(5):
            m.ball(10 + k + .09 * cos(j * 1.3), 5.3 + .09 * sin(j * 1.3), 1.12, .06, (RED, AMBER, LEAF, "e8834a")[k], 7, 4)
    for x in (10, 13):
        pendant(W, U, x, 5.2, 3.98, 1.4, 1.2, 7, RED)
    person(W, "Chef_Paloma_Reyes", (11.5, 7.2, 0), 180, SERVE, "cook", ["Nine restaurants, and I still burn toast at home.", "Here, I signed a napkin. Do not wash it."], "Chef Paloma Reyes", star="Chef Paloma Reyes",
           Shirt=4, Coat=WHITE, Trim="bd3f2d", Leg=1, Pants=INK, apron=RED, chefhat=True, Hair="302428", Skin="bf7651", long=True, Ear=3)
    # master bedroom, bath and dressing room
    bed(W, U, -12, 8.5, 4.2, 0, 2.4, NAVY, AMBER)
    for x in (-14, -10):
        nightstand(W, U, x, 9.4, 4.2)
    rug(W, U, -12, 5.6, 4.2, 0, 4.4, 2.6, TEAL); sofa(W, U, -16.8, 4.6, 4.2, 90, 2.2, ROSE); screen(W, U, -12, .5, 4.2, 180, 2.0, "MasterTV")
    picture(W, U, -12, 9.82, 6.6, 0, 2.0, .9, 17); plant(W, U, -17.3, 9.2, 4.2, 1.5); pendant(W, R, -12, 4.6, 7.6, 1.0); floor_lamp(W, U, -5.8, 2, 4.2)
    bath(W, U, -15, -4.4, 4.2, 90, "VillaBath"); basin(W, U, -11.5, -6, 4.2, -90); basin(W, U, -11.5, -7.4, 4.2, -90); toilet(W, U, -16.9, -9.2, 4.2, 180)
    mu = W.pen(U)
    mu.box(-13.0, -9.0, 5.3, .05, 1.7, 2.2, CLEAR); W.hard(-13.0, -9.0, 4.2, .06, 1.7, 2.2)
    mu.strand([(-11.3, -9.2, 4.3, .025), (-11.3, -9.2, 6.4, .025), (-11.8, -9.2, 6.5, .025)], GOLD, 7); mu.cyl(-11.85, -9.2, 6.4, 6.46, .16, GOLD, 14)
    spray = Pen()
    for k in range(18):
        a = k * 2.4
        spray.rod((.13 * cos(a) * (k % 3) / 2, .13 * sin(a) * (k % 3) / 2, 0), (.24 * cos(a) * (k % 3) / 2, .24 * sin(a) * (k % 3) / 2, -2.1), .008, "s:cfe9ef", 4)
    W.node("VillaShower", spray, (-11.85, -9.2, 6.4), hide=True)
    W.thing("toggle", (-12.2, -8.8, 5.3), "Start the shower", off="Stop the shower", show=["VillaShower"], sound="water", reach=1.5)
    brass_lamp(W, R, -14.5, -5, 7.6); brass_lamp(W, R, -8, -5, 7.6)
    clothes_rail(W, U, -9.9, -5.2, 4.2, 90, 3.2, 3); clothes_rail(W, U, -6.1, -5.2, 4.2, 90, 3.2, 8); clothes_rail(W, U, -8, -9.4, 4.2, 0, 3.0, 5)
    mu.cbox(-5.35, -1.6, 5.4, .1, 1.1, 2.2, GOLD, .03); mu.box(-5.42, -1.6, 5.4, .02, .96, 2.04, "m:c9dfe6")
    W.thing("wardrobe", (-8, -8.6, 5.2), "Change clothes", looks=["black tie", "poolside linen", "captain's blazer", "something feathered"], sound="cloth", reach=2.2)
    # games room and cinema
    table(W, U, 11.5, 5.6, 4.2, 0, 2.6, 1.4, OLIVE, TEAK, .86)
    for x0, x1, y0, y1 in ((10.1, 12.9, 4.78, 4.92), (10.1, 12.9, 6.28, 6.42), (10.08, 10.22, 4.8, 6.4), (12.78, 12.92, 4.8, 6.4)):
        mu.slabs(x0, x1, y0, y1, 5.04, 5.13, TEAK)
    for k in range(10):
        b = Pen(); b.ball(0, 0, 0, .05, (AMBER, RED, NAVY, PLUM, "e8834a", LEAF, CLAY, INK, CREAM, WHITE)[k], 10, 7)
        row, i = [(0, 0), (1, 0), (1, 1), (2, 0), (2, 1), (2, 2), (3, 0), (3, 1), (3, 2), (-9, 0)][k]
        W.node(f"Ball_{k}", b, (12.0 + row * .09 if row >= 0 else 10.9, 5.6 + (i - row / 2) * .1 if row >= 0 else 5.6, 5.115))
    W.thing("billiards", (10.4, 4.4, 5.2), "Break", nodes=[f"Ball_{k}" for k in range(10)], to=[11.5, 5.6, 5.115], size=[1.25, .65], reach=2.4)
    counter(W, U, 16.9, 5, 4.2, -90, 4, .7, PLUM, stools=3); bottles(W, U, 17.7, 5, 5.3, -90, 3.4, 3, .2)
    pendant(W, R, 11.5, 5.6, 7.6, 1.3); armchair(W, U, 6.2, 5, 4.2, 90, MOSS); picture(W, U, 11.5, 9.82, 6.2, 0, 1.6, 1.1, 21)
    for j in range(3):
        mu.slabs(7.4 + j * 3.0, 10.4 + j * 3.0 if j < 2 else 17.8, -9.8, -.2, 4.2, 4.2 + .18 * j + .01, (PLUM, .9 + .05 * j))
        W.hard(8.9 + j * 3.0, -5, 4.2, 3.0, 9.6, .18 * j + .01)
        for k in range(3):
            armchair(W, U, 9.3 + j * 2.9, -8 + k * 2.6, 4.21 + .18 * j, -90, RED)
    screen(W, U, 5.35, -5, 5.9, 90, 4.0, "CinemaScreen", False)
    brass_lamp(W, R, 11.5, -5, 7.6, .8)
    guest(W, "GamesGuest", (9.4, 6.6, 4.2), -120, HOLD, "sip", True, hold=flute); guest(W, "FilmGuest", (12.2, -5.5, 4.4), 90, SIT, formal=True)


# ---------------------------------------------------------------- pool, party and garden
def cabana(x, y, c, z=.3):
    m = W.pen("Garden")
    for s in (-1, 1):
        lounger(m, x + s, y, z, c)
        W.hard(x + s, y, z, .8, 1.9, .4)
        W.thing("seat", (x + s, y - .2, z + .48), "Lie back", turn=180.0, reach=1.5)
    m.cyl(x, y, z, z + 2.5, .05, TEAK, 8)
    W.hard(x, y, z, .2, .2, 2.5)
    for i in range(12):
        a, b = i * tau / 12, (i + 1) * tau / 12
        m.quad([(x, y, z + 2.85), (x + 1.8 * cos(a), y + 1.8 * sin(a), z + 2.25), (x + 1.8 * cos(b), y + 1.8 * sin(b), z + 2.25)], CREAM if i % 2 else c)


def lounger(m, x, y, z, c):
    m.cbox(x, y, z + .24, .76, 1.9, .1, TEAK, .02)
    m.cbox(x, y - .1, z + .34, .7, 1.6, .12, WHITE, .04)
    m.cbox(x, y + .68, z + .46, .7, .5, .3, WHITE, .06)
    m.cbox(x, y - .6, z + .4, .72, .4, .05, c, .02)
    for i in (-.3, .3):
        for j in (-.8, .8):
            m.box(x + i, y + j, z + .1, .07, .07, .2, CLAY)


def thatch(zone, x, y, z, wd, d, h):
    """Billa's pandanus roof in five courses."""
    m = W.pen(zone)
    for k in range(5):
        t0, t1 = k / 5, (k + 1) / 5
        row = lambda t, lip, zz: [(x + i * (wd / 2 * (1 - t) + .4 * t + lip), y + j * (d / 2 * (1 - t) + .3 * t + lip), zz) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        m.surface([row(t0, .5, z + h * t0 - .12), row(t0, .5, z + h * t0), row(t1, .42, z + h * t1 + .08)], ("c89150", "e1ad64", "b98245")[k % 3])


def grounds():
    m = W.pen("Garden")
    # terrace round the pool
    for x0, x1, y0, y1 in ((-25, 25, -.8, 14.1), (-25, 25, -20, -10.2), (-25, -10.2, -10.2, -.8), (10.2, 25, -10.2, -.8)):
        tiles(W, "Garden", x0, x1, y0, y1, .3, CREAM, CANVAS, 1.6)
        m.slabs(x0, x1, y0, y1, -.1, .1, STONE)
    stairs(W, "Garden", 0, -20.8, 0, .3, .8, 5, rails=(0, 0), c=STONE, side=STONE)
    stairs(W, "Garden", -25.8, 2.5, 0, .3, .8, 4, -90, rails=(0, 0), c=STONE, side=STONE); stairs(W, "Garden", 25.8, 3.5, 0, .3, .8, 4, 90, rails=(0, 0), c=STONE, side=STONE)
    for x0, x1 in ((-25, -3), (3, 25)):
        railing(W, "Garden", (x0, -19.9), (x1, -19.9), .3, CREAM, CREAM)
    # pool with steps at the west end
    tiles(W, "Garden", -10.2, 10.2, -10.2, -.8, -1.3, "8fd0cf", "6fbcc0", 1.0)
    for x0, x1, y0, y1 in ((-10.5, 10.5, -10.5, -10.2), (-10.5, 10.5, -.8, -.5), (-10.5, -10.2, -10.5, -.5), (10.2, 10.5, -10.5, -.5)):
        m.slabs(x0, x1, y0, y1, -1.4, .34, "6fbcc0"); m.slabs(x0 - .1, x1 + .1, y0 - .1, y1 + .1, .3, .36, CREAM)
        W.hard((x0 + x1) / 2, (y0 + y1) / 2, -1.4, x1 - x0, y1 - y0, 1.74)
    stairs(W, "Garden", -6.2, -5.5, -1.3, 1.64, 4.2, 8.8, 90, "8fd0cf", "6fbcc0", rails=(0, 0))
    p = Pen(); p.slabs(-10.2, 10.2, -10.2, -.8, 0, .02, WATER); W.node("PoolWater", p, (0, 0, .1))
    for x, y, c in ((4, -3.2, RED), (6.5, -7.5, AMBER), (1, -7, ROSE)):
        r = Pen(); r.lathe([(-.1, .4, .4), (-.1, .62, .62), (.1, .66, .66), (.12, .36, .36)], c, 16); W.node(f"Float_{len(W.names)}", r, (x, y, .14))
    W.lay["info"]["floats"] = [n for n in W.names if n.startswith("Float_")]
    W.room("Pool terrace", -25, 25, -20, 14, -2, 3)
    for k, x in enumerate((-7.5, -3, 3, 7.5)):
        cabana(x, -13.2, (TEAL, RED)[k % 2])
    # thatched bar
    B = "PoolBar"
    bm = W.pen(B)
    planks(W, B, -22.5, -14.5, -9, -2, .42, across=True)
    for x in (-22.2, -14.8):
        for y in (-8.7, -2.3):
            bm.cyl(x, y, .42, 3.5, .11, CLAY, 8); W.hard(x, y, .4, .25, .25, 3)
    thatch("PoolBar_Roof", -18.5, -5.5, 3.5, 8, 7, 2.4)
    counter(W, B, -18.5, -5, .42, 0, 5, .8, TEAL, stools=4); bottles(W, B, -18.5, -2.5, 1.4, 0, 4.4, 3)
    bm.slabs(-21, -16, -2.4, -2.2, .4, 3.0, CLAY); counter(W, B, -18.5, -2.7, .42, 0, 4.6, .5, CLAY, glow=False, h=.9)
    pendant(W, "PoolBar_Roof", -20, -5, 3.9, 1.1, 1.0, 6, RED); pendant(W, "PoolBar_Roof", -17, -5, 3.9, 1.1, 1.0, 6, RED)
    W.thing("taste", (-19.4, -5.4, 1.5), "Order a drink", items=["Halcyon Sour", "Virgin Coconut", "Blue Marlowe", "Sparkling water, 40 dollars"], sound="shake", reach=2.2)
    person(W, "Bartender", (-18.2, -3.9, .42), 180, PLAY, "shake", ["Shaken, stirred or photographed?", "The club past the east hedge has a wheel that has never once let me win."], "Tomas, bartender", Shirt=12, Coat="fff4da", Knit="221d28", Trim="bd3f2d", Leg=3, Pants=INK, Cut=7, Hair="241f28", Skin="ad6849", beard=1)
    board(bm, "WET BAR", -18.5, -9.0, 2.95, 3.4, .62, RED)
    guest(W, "BarGuest", (-19.4, -6.05, .62), 0, dict(SIT, calf=-60), "sip", hold=flute, Shirt=8, Leg=5)
    # dance floor, DJ and string lights
    m.slabs(12.7, 21.3, -14.3, -5.7, .3, .4, INK); W.hard(17, -10, .3, 8.6, 8.6, .1)
    cols = ("g:ff6fb0", "g:ffd24a", "g:5fd8e8", "g:b78cff")
    for g in range(4):
        q = Pen()
        for i in range(8):
            for j in range(8):
                if (i + 2 * j) % 4 == g:
                    q.slabs(13.04 + i, 13.96 + i, -13.96 + j, -13.04 + j, .4, .415, cols[g])
        W.node(f"Disco_{g}", q, hide=True)
    for i in range(8):
        for j in range(8):
            m.slabs(13.04 + i, 13.96 + i, -13.96 + j, -13.04 + j, .395, .408, ("s:39404c", .9 + .12 * ((i + j) % 2)))
    m.cbox(17, -4.2, .95, 4.2, 1.1, 1.3, NAVY, .05); W.hard(17, -4.2, .3, 4.2, 1.1, 1.3)
    m.text("JUNO VALE", 17, -4.78, 1.0, .46, GOLD, "-y")
    for s in (-1, 1):
        m.cyl(17 + s * .9, -4.2, 1.6, 1.64, .38, INK, 18); m.cyl(17 + s * .9, -4.2, 1.64, 1.65, .12, RED, 12)
        m.cbox(17 + s * 3.4, -4.2, 1.5, 1.1, .9, 2.4, INK, .05); W.hard(17 + s * 3.4, -4.2, .3, 1.1, .9, 2.4)
        for z in (.95, 1.8, 2.4):
            m.disc(17 + s * 3.4, -4.67, z, .38 if z < 2.3 else .18, .06, COAL, n=16); m.disc(17 + s * 3.4, -4.71, z, .16, .05, STEEL, n=10)
    m.box(17, -4.2, 1.67, .5, .5, .08, STEEL)
    person(W, "Juno_Vale", (17, -3.0, .3), 180, PLAY, "dj", ["Headliner, three festivals, one island. Press the big button and I will make it night.", "Signed on the back of a setlist. The setlist is just the word LOUD."], "Juno Vale, DJ", star="Juno Vale",
           Shirt=14, Coat="6d3558", Knit="fff4da", Trim="eba952", Leg=2, Pants=INK, Cut=13, Hair="e25ca8", Skin="73432f", Hat=5, HatColor=INK, Specs=11, Shoe=2)
    W.thing("party", (17, -5.1, 1.5), "Start the party", off="Let everyone rest", reach=2.4, floor=[f"Disco_{g}" for g in range(4)])
    spots = [(14.4, -12.6), (16.2, -11.2), (18.2, -12.4), (19.8, -10.8), (14.8, -8.8), (17.2, -8.4), (19.6, -7.4)]
    for k, (x, y) in enumerate(spots):
        guest(W, f"Dancer_{k}", (x, y, .4), k * 67, STAND, "dance", formal=k % 2 == 0)
    posts = [(12.3, -14.8), (21.7, -14.8), (21.7, -5.2), (12.3, -5.2)]
    for k, (x, y) in enumerate(posts):
        m.cyl(x, y, .3, 4.1, .06, TEAK, 7); W.hard(x, y, .3, .2, .2, 3.5)
        x2, y2 = posts[(k + 1) % 4]
        for i in range(12):
            t = (i + .5) / 12
            z = 4.0 - 1.1 * sin(pi * t) * .8
            m.ball(x + (x2 - x) * t, y + (y2 - y) * t, z - .08, .07, LAMP, 7, 5)
            t2 = (i + 1) / 12; t0 = i / 12
            m.rod((x + (x2 - x) * t0, y + (y2 - y) * t0, 4.0 - .88 * sin(pi * t0)), (x + (x2 - x) * t2, y + (y2 - y) * t2, 4.0 - .88 * sin(pi * t2)), .012, INK, 4)
    W.light(17, -10, 3.2, 1.6, 10, "ff9fd0", night=True)
    person(W, "Kit_Okafor", (9.6, -12.4, .3), 140, WAVE, "wave", ["I scored from the halfway line once. Once is enough if you keep mentioning it.", "Signed the ball. The ball is in the pool. Good luck."], "Kit Okafor, footballer", star="Kit Okafor",
           Shirt=5, Coat="c84936", Trim="fff4da", Leg=4, Pants="1a3958", Shoe=5, Cut=23, Hair="241f28", Skin="73432f", Mouth=3)
    for k, (x, y, a) in enumerate(((-9, -15.8, 30), (-1.6, -15.6, -60), (-13, 4, 120), (6, 6.4, 200))):
        guest(W, f"PoolGuest_{k}", (x, y, .3), a, HOLD, "sip", k % 2 == 1, hold=flute)
    for x in (-24, 24):
        for y in (-18.8, 12.5):
            plant(W, "Garden", x, y, .3, 2.0, NAVY)
    for x, y in ((-12, 9), (12, 9), (-24, -10), (24, -2), (-3.2, -24), (3.2, -38), (-3.2, -52)):
        lamppost(W, "Garden", x, y, .3 if abs(x) > 4 else 0)
    # red carpet from the dock
    m.slabs(-1.2, 1.2, -60, -20.8, .005, .03, RED)
    for k in range(9):
        for s in (-1, 1):
            y = -55 + k * 3.6
            m.cyl(s * 1.6, y, 0, .04, .16, GOLD, 12); m.cyl(s * 1.6, y, .04, .95, .03, GOLD, 8); m.ball(s * 1.6, y, .99, .06, GOLD, 8, 5)
            if k < 8:
                m.strand([(s * 1.6, y, .88, .03), (s * 1.6, y + 1.2, .66, .03), (s * 1.6, y + 2.4, .66, .03), (s * 1.6, y + 3.6, .88, .03)], RED, 6)
            W.hard(s * 1.6, y + 1.8, 0, .12, 3.6, .9)
    for s in (-1, 1):
        column(m, s * 3.4, -57.5, 0, 4.2, .28); W.hard(s * 3.4, -57.5, 0, .7, .7, 3)
    board(m, "HALCYON ISLAND", 0, -57.5, 4.6, 8.4, 1.0)
    m.text("PRIVATE. YOU ARE ON THE LIST.", 0, -57.6, 5.35, .3, RED, "-y")
    person(W, "Vivienne_Marlowe", (0, -38, 0), 180, WAVE, "wave", ["Darling, the left side. The left side is the one with the awards.", "Sign this? I sign everything. I once signed a mortgage by accident."], "Vivienne Marlowe, film star", star="Vivienne Marlowe",
           Shirt=1, Coat="bd3f2d", Trim="eba952", skirt=(.7, .2, "bd3f2d"), Cape=5, CapeColor="f7f1dc", Cut=20, Hair="a34a28", Skin="ffc99c", Ear=4, Neck=4, Gaze=1, Brow=2, gloves=WHITE)
    for k, (x, y, a) in enumerate(((-2.6, -40, -60), (2.6, -39, 60), (-2.6, -36, -115), (2.7, -42.5, 45))):
        guest(W, f"Press_{k}", (x, y, 0), a, dict(STAND, arm=(60, 60), fore=(100, 100)), "flash", hold=camera, Shirt=4, Hat=1 if k % 2 else 10, Bag=3)
    W.room("Red carpet", -8, 8, -60, -20.8, -1, 4)
    # fountain garden
    for rr, h in ((3.4, .55), (1.5, 1.35), (.7, 2.0)):
        m.lathe([(0 if rr > 3 else h - .5, rr * (.96 if rr > 3 else .2), rr * (.96 if rr > 3 else .2), 51, 0), (h - .1, rr, rr, 51, 0), (h, rr, rr, 51, 0), (h, rr - .22, rr - .22, 51, 0), (h - .2, rr - .3, rr - .3, 51, 0)], STONE, 24)
        W.pen("FountainWater").cyl(0, 51, h - .12, h - .08, rr - .22, "s:6fc3cf", 24)
    m.cyl(0, 51, 0, 2.1, .2, STONE, 10)
    W.hard(0, 51, 0, 6, 6, .8); W.hard(0, 51, 0, 6, 6, .8, 45)
    jets = Pen()
    for k in range(10):
        a = k * tau / 10
        jets.strand([(0, 0, 0, .05), (.6 * cos(a), .6 * sin(a), .5, .05), (1.3 * cos(a), 1.3 * sin(a), .1, .05), (2.2 * cos(a), 2.2 * sin(a), -1.5, .04)], "s:cfe9ef", 5)
    W.node("FountainJets", jets, (0, 51, 2.0))
    W.thing("toggle", (0, 47.2, .9), "Turn on the fountain", off="Turn off the fountain", show=["FountainJets"], on=True, sound="water", reach=2.4)
    for s in (-1, 1):
        hedge(W, "Garden", *sorted((s * 8, s * 9.2)), 40, 60)
        hedge(W, "Garden", *sorted((s * 2.4, s * 8)), 58.8, 60)
        bench(W, "Garden", s * 6.6, 51, 0, -90 * s)
        for k in range(4):
            flowers(m, s * 7, 42 + k * 1.8 + (6 if k > 1 else 0), 0, .7, 12)
    for k in range(7):
        a = k * tau / 7
        m.cyl(0 + 5.2 * cos(a), 51 + 5.2 * sin(a), 0, .25, .12, STONE, 8); m.ball(5.2 * cos(a), 51 + 5.2 * sin(a), .36, .14, LAMP, 8, 5)
    W.room("Fountain garden", -10, 10, 36, 62, -1, 4)
    # telescope on the east beach
    tx, ty = 74, 8
    for k in range(3):
        a = k * tau / 3
        m.rod((tx, ty, 1.25), (tx + .5 * cos(a), ty + .5 * sin(a), 0), .03, TEAK, 6)
    m.rod((tx - .45, ty, 1.35), (tx + .55, ty, 1.5), .09, GOLD, 10); m.rod((tx + .4, ty, 1.48), (tx + .7, ty, 1.525), .12, NAVY, 10)
    W.hard(tx, ty, 0, .6, .6, 1.4)
    W.thing("scope", (tx, ty, 1.4), "Look through the telescope", turn=-90.0, reach=1.8)
    # helipad
    for a0, a1, c in ((7.6, 8.0, WHITE), (4.2, 4.5, AMBER)):
        m.surface([[(50 + r * cos(k * tau / 36), -32 + r * sin(k * tau / 36), .02) for k in range(36)] for r in (a0, a1)], c, caps=False)
    for x0, x1, y0, y1 in ((48.4, 49.1, -34, -30), (50.9, 51.6, -34, -30), (49, 51, -32.35, -31.65)):
        m.slabs(x0, x1, y0, y1, .01, .03, WHITE)
    helicopter(50, -32)


def helicopter(x, y):
    with W.place(x, y, .05, 30):
        m = W.pen("Helicopter")
        m.oval(0, .6, 1.5, 1.15, 2.1, 1.1, NAVY, n=14, m=8)
        m.oval(0, 1.35, 1.62, 1.0, 1.5, .9, "s:3d6f86", n=14, m=8)
        m.strand([(0, -1, 1.8, .55), (0, -2.6, 1.95, .28), (0, -5, 2.2, .14)], NAVY, 9)
        m.strand([(0, -1, 1.86, .56), (0, -1.3, 1.88, .5)], GOLD, 9)
        m.surface([[(q, -4.6, 2.2), (q, -5.4, 2.3), (q, -5.6, 3.4), (q, -5.1, 3.4)] for q in (-.05, .05)], GOLD)
        m.cyl(0, .2, 2.4, 2.95, .2, STEEL, 10); m.cbox(0, -.2, 2.5, .8, 1.6, .35, NAVY, .08)
        for s in (-1, 1):
            m.strand([(s * .95, 2.2, .25, .05), (s * .95, 1.8, .12, .05), (s * .95, -1.4, .12, .05)], STEEL, 6)
            for q in (-.6, 1.2):
                m.rod((s * .95, q, .12), (s * .55, q, .9), .04, STEEL, 6)
        W.hard(0, .4, 0, 2.2, 4.2, 2.4); W.hard(0, -3.4, 1.4, .6, 3.6, 1.4)
        b = Pen()
        for k in range(4):
            a = k * tau / 4
            b.box(2.1 * cos(a), 2.1 * sin(a), 0, 4.2, .24, .04, COAL, tilt_z=a)
        b.cyl(0, 0, -.06, .12, .2, STEEL, 10)
        W.node("Rotor", b, (0, .2, 3.0))
        b = Pen()
        for k in range(3):
            a = k * tau / 3
            b.box(.02, .4 * cos(a), .4 * sin(a), .03, .12, .8, COAL, tilt_x=-a)
        W.node("TailRotor", b, (.2, -5.3, 2.45))
        W.thing("toggle", (1.4, 1.4, 1.3), "Start the rotors", off="Stop the rotors", spin=[["Rotor", "y", 18], ["TailRotor", "x", 30]], sound="rumble", reach=2.6)
    person(W, "Pilot", (56.4, -29, 0), 115, STAND, "idle", ["Weather is clear, fuel is full, and nobody has ever asked to leave."], "Capt. Ines Duarte, pilot", Shirt=3, Outer=8, OuterColor=CLAY, Coat="fff4da", Leg=2, Pants="344662", Specs=5, Cut=4, Hair="302428", Skin="bf7651", Shoe=3)


# ---------------------------------------------------------------- Casa Marlowe, the painter's house
def casa():
    C, R = "Casa", "Casa_Roof"
    m = W.pen(C)
    m.slabs(-10.5, 10.5, -10.5, 8.2, -.3, -.07, STONE); W.hard(0, -8.8, -.3, 21, 3.4, .3)
    stairs(W, C, 0, -11.3, -.3, .3, .8, 4, rails=(0, 0), c=STONE, side=STONE)
    stairs(W, C, 11.3, -4.5, -.3, .3, .8, 5, 90, rails=(0, 0), c=STONE, side=STONE); W.hard(9.8, 0, -.3, 1.4, 16, .3)
    out = TEAL
    wall(W, C, (-9, -7), (9, -7), out=out, holes=[win(2.4, 2.6, .6), dict(at=6.5, w=2.2, z1=2.8, kind="door", name="CasaDoor", label="front door", col=RED), win(10, 1.6), win(14.5, 2.0, 1.6)])
    wall(W, C, (9, -7), (9, 7), out=out, holes=[win(3.5, 1.6, 1.6), win(10.5, 2.6)])
    wall(W, C, (9, 7), (-9, 7), out=out, holes=[win(4, 2.2), win(12.5, 2.4, 1.4)])
    wall(W, C, (-9, 7), (-9, -7), out=out, holes=[win(4, 2.6, .6), win(10, 2.6, .6)])
    wall(W, C, (2.5, -7), (2.5, 7), both=True, holes=[dict(at=3, w=1.2, z1=2.4, kind="door", name="CasaBathDoor", label="bathroom"), dict(at=10, w=1.2, z1=2.4, kind="door", name="CasaBedDoor", label="bedroom")])
    wall(W, C, (2.5, 0), (9, 0), both=True)
    planks(W, C, -9, 2.5, -7, 7, c=SAND); tiles(W, C, 2.5, 9, -7, 0, 0, CREAM, ROSE, .65); planks(W, C, 2.5, 9, 0, 7)
    ceiling(W, R, -9, 9, -7, 7, 4.0); parapet(W, R, -9, 9, -7, 7, 4.12)
    quoins(W, C, [(x, y) for x in (-9, 9) for y in (-7, 7)], 0, 4)
    board(m, "CASA MARLOWE", -2.5, -7.2, 3.55, 5.4, .66)
    awning(m, -8, -5, -7.16, 3.3, RED, CREAM, .9)
    W.room("Casa Marlowe studio", -9, 2.5, -7, 7); W.room("Casa Marlowe bath", 2.5, 9, -7, 0); W.room("Casa Marlowe bedroom", 2.5, 9, 0, 7)
    # studio: easels, paintings and a spinning mobile
    for k, (x, y, t, s) in enumerate(((-5.2, 6.8, 0, 6), (-2.4, 6.8, 0, 11), (2.3, -1.6, -90, 14))):
        picture(W, C, x, y, 2.1, t, 1.7, 1.2, s)
    for x, y, t, s in ((-7, 1.4, 60, 19), (-6.6, -1.6, 100, 22)):
        with W.place(x, y, 0, t):
            for q in (-.45, .45):
                m.rod((q, 0, 0), (q * .2, .1, 2.0), .025, TEAK, 5)
            m.rod((0, .7, 0), (0, .1, 1.9), .025, TEAK, 5); m.box(0, -.04, .85, 1.1, .1, .04, TEAK)
            W.hard(0, .2, 0, 1, .8, 1.9)
        picture(W, C, x, y, 1.45, t, 1.2, 1.0, s, TEAK)
    for k, (x, y) in enumerate(((-1.2, 3.6), (-3.6, 3.6))):
        plinth(m, x, y, 0, .7, .9); W.hard(x, y, 0, .8, .8, 1.7)
        if k:
            m.ring(x, y, 1.45, .42, .1, GOLD, "y", 18); m.ball(x, y, 1.45, .17, RED, 10, 6)
        else:
            m.strand([(x - .2, y, .95, .12), (x + .18, y, 1.25, .14), (x - .1, y, 1.6, .12), (x + .1, y, 1.95, .07)], "s:447873", 9)
    mob = Pen()
    for k, (x, c, z) in enumerate(((-1.3, RED, -.5), (-.7, AMBER, -.9), (.1, NAVY, -.45), (.8, CREAM, -.8), (1.3, TEAL, -.5))):
        mob.rod((x, 0, 0), (x, 0, z + .2), .008, INK, 4); mob.surface([[(x + .26 * cos(q * tau / 7), y, z + .18 * sin(q * tau / 7)) for q in range(7)] for y in (-.012, .012)], c)
    mob.rod((-1.35, 0, 0), (1.35, 0, 0), .014, INK, 5); mob.rod((0, 0, 0), (0, 0, .7), .01, INK, 4)
    W.node("CasaMobile", mob, (-3, -2.6, 3.3)); W.run("spin", node="CasaMobile", axis="y", rate=.35)
    sofa(W, C, -4.2, -4.6, 0, 180, 2.4, RED, CREAM); rug(W, C, -3.8, -2.6, 0, 0, 3.6, 2.4, AMBER, CREAM, TEAL); round_table(W, C, -3.8, -2.6, 0, 0, .5, h=.42)
    kitchen(W, C, -.2, 6.5, 0, 0, 4.4, RED, name="CasaKitchen"); fridge(W, C, 1.0, -6.4, 0, 180, "CasaFridge", "81c0b4")
    plant(W, C, -8.3, -6.3, 0, 1.8); pendant(W, R, -5.5, -3, 4, .9); pendant(W, R, -1, 2.5, 4, .9)
    person(W, "Otis_Marlowe", (-5.6, .6, 0), -60, HOLD, "paint", ["This one is called Tuesday. Tuesday sold for more than the house.", "My sister gets the cameras. I get the good light."], "Otis Marlowe, painter", hold=beater, Shirt=4, Coat="f4eee1", Trim="447873", Layer=3, Knit="664633", Leg=2, Pants="4c3d43", Cut=24, Hair="a34a28", Skin="ffc99c", Specs=6)
    bed(W, C, 6.6, 5.7, 0, 0, 2.0, PLUM, ROSE); nightstand(W, C, 5.1, 6.5); nightstand(W, C, 8.1, 6.5); rug(W, C, 6.2, 2.8, 0, 0, 3, 1.8, PLUM); clothes_rail(W, C, 4, .7, 0, 0, 2.0, 12); brass_lamp(W, R, 5.8, 3.4, 4)
    bath(W, C, 7.4, -1.3, 0, 180, "CasaBath"); basin(W, C, 5, -.45, 0, 0); toilet(W, C, 8.3, -5.6, 0, -90); plant(W, C, 3.2, -6.4, 0, 1.2); brass_lamp(W, R, 5.8, -3.4, 4)


# ---------------------------------------------------------------- The Tidewater club
def club():
    C, R = "Club", "Club_Roof"
    m = W.pen(C)
    m.slabs(-10.5, 10.5, -10.5, 8.2, -.3, -.07, STONE); W.hard(0, -8.8, -.3, 21, 3.4, .3); W.hard(-9.8, 0, -.3, 1.4, 16, .3)
    stairs(W, C, 0, -11.3, -.3, .3, .8, 4, rails=(0, 0), c=STONE, side=STONE); stairs(W, C, -11.3, -6.5, -.3, .3, .8, 5, -90, rails=(0, 0), c=STONE, side=STONE)
    H = 4.4
    wall(W, C, (-9, -7), (9, -7), h=H, out=PLUM, dado="4c2742", holes=[win(3, 2.4), dict(at=9, w=2.4, z1=2.9, kind="door", name="ClubDoor", label="club door", col=RED), win(15, 2.4)])
    wall(W, C, (9, -7), (9, 7), h=H, out=PLUM, dado="4c2742", holes=[win(3.5, 2.2)])
    wall(W, C, (9, 7), (-9, 7), h=H, out=PLUM, dado="4c2742")
    wall(W, C, (-9, 7), (-9, -7), h=H, out=PLUM, dado="4c2742", holes=[win(7, 2.2), win(11, 2.2)])
    planks(W, C, -9, 9, -7, 7, across=True, c=CLAY)
    ceiling(W, R, -9, 9, -7, 7, H); parapet(W, R, -9, 9, -7, 7, H + .12, h=1.0)
    quoins(W, C, [(x, y) for x in (-9, 9) for y in (-7, 7)], 0, H)
    m.cbox(0, -8.1, 3.4, 5.4, 2.0, .7, RED, .06)
    for k in range(15):
        m.ball(-2.5 + k * .357, -9.14, 3.12, .06, LAMP, 7, 4); m.ball(-2.5 + k * .357, -9.14, 3.68, .06, LAMP, 7, 4)
    m.text("TONIGHT  NOVA QUILL", 0, -9.12, 3.4, .36, CREAM, "-y", fit=4.8)
    board(W.pen(R), "THE TIDEWATER", 0, -7.15, 5.0, 8, 1.0)
    W.room("The Tidewater club", -9, 9, -7, 7, -.5, 4.4)
    # stage
    m.slabs(-4.5, 4.5, 4.0, 6.8, 0, .5, TEAK); W.hard(0, 5.4, 0, 9, 2.8, .5); stairs(W, C, 5.3, 5.4, 0, .5, .85, 1.6, 90, rails=(0, 0))
    for k in range(18):
        m.cyl(-4.6 + k * .54, 6.6, .5, 4.2, .27, (RED, .86 + .14 * (k % 2)), 7)
    m.slabs(-5, 5, 6.2, 6.8, 3.9, 4.35, (RED, .9))
    for k in range(9):
        m.ball(-4 + k, 4.05, .55, .09, LAMP, 7, 5)
    piano(W, C, -2.8, 5.2, .5, 90)
    guest(W, "ClubPianist", (-1.6, 5.2, .5), 90, SITPLAY, "keys", Shirt=6, Outer=6, OuterColor=INK, Coat="fff4da", Leg=3, Pants=INK, Cut=7, solid=False)
    person(W, "Nova_Quill", (1.4, 4.9, .5), 180, dict(STAND, arm=(-4, 52), fore=(11, 92)), "sing", ["Three octaves, two encores, one very small dressing room.", "Signed your napkin. It is a love letter to the sound engineer."], "Nova Quill, singer", star="Nova Quill", hold=mic,
           Shirt=1, Coat="1a3958", Trim="cfe9ef", skirt=(.7, .14, "1a3958"), Cut=21, Hair="e1ae5e", Skin="935940", Ear=4, Neck=5, Knit="cfe9ef", Gaze=4)
    W.light(1.4, 4, 3.6, 1.8, 7, "ffd0e4")
    # bar, roulette, slots and tables
    counter(W, C, 7.0, 0, 0, -90, 5.4, .8, "4c2742", stools=5, stool=AMBER); bottles(W, C, 8.7, 0, 1.2, -90, 5, 4, .24)
    W.thing("taste", (6.4, 1.2, 1.2), "Order at the bar", items=["Tidewater Fizz", "Old Harbor", "Ginger Quill", "Olives. Just olives."], sound="shake", reach=2.0)
    guest(W, "ClubBarman", (7.95, .6, 0), 90, PLAY, "shake", Shirt=12, Coat="fff4da", Knit=INK, Trim=RED, Leg=3, Pants=INK)
    m.cbox(-4.6, -2.4, .78, 3.4, 1.5, .16, TEAK, .05); m.box(-4.6, -2.4, .87, 3.2, 1.3, .02, OLIVE); W.hard(-4.6, -2.4, 0, 3.4, 1.5, .9)
    for x in (-5.9, -3.3):
        m.cyl(x, -2.4, 0, .72, .22, NAVY, 10)
    for i in range(8):
        for j in range(3):
            m.box(-4.35 + i * .24, -2.72 + j * .3, .885, .21, .26, .012, RED if (i + j) % 2 else INK)
    for k in range(9):
        m.cyl(-4.9 + (k % 3) * .12, -1.95, .88, .9 + .03 * (k % 4 + 1), .05, (RED, NAVY, AMBER)[k % 3], 10)
    m.lathe([(.86, .56, .56, -2.4, -5.7), (1.0, .6, .6, -2.4, -5.7), (1.0, .5, .5, -2.4, -5.7), (.94, .44, .44, -2.4, -5.7)], TEAK, 24)
    wheel = Pen()
    for k in range(24):
        a, b = k * tau / 24, (k + 1) * tau / 24
        wheel.surface([[(r * cos(q), r * sin(q), z) for r, z in ((.2, .05), (.44, 0))] for q in (a, b)], "2f7a4a" if k == 0 else (RED if k % 2 else INK), closed=False, caps=False)
    wheel.spin(0, 0, 0, [(.04, .2), (.1, .07), (.2, .05)], GOLD, 12)
    W.node("RouletteWheel", wheel, (-5.7, -2.4, .96))
    b = Pen(); b.ball(0, 0, 0, .025, WHITE, 8, 5); W.node("RouletteBall", b, (-5.3, -2.4, 1.0))
    W.thing("roulette", (-5.2, -3.5, 1.1), "Spin the wheel", node="RouletteWheel", ball="RouletteBall", to=[-5.7, -2.4, .99], reach=2.2)
    person(W, "Croupier", (-4.2, -1.1, 0), 180, SERVE, "idle", ["No more bets, unless they are large.", "Red has come up nine times. That means nothing, and it ruins people anyway."], "Delphine, croupier", Shirt=7, Coat="fff4da", Knit=INK, Layer=2, Leg=3, Pants=INK, Cut=6, Hair="302428", Skin="d88e61", Trim="eba952")
    for k in range(3):
        y = 1.8 + k * 1.1
        m.cbox(-8.45, y, .85, .7, .86, 1.7, (RED, NAVY, TEAL)[k], .06); m.box(-8.08, y, 1.2, .04, .66, .42, INK); m.cyl(-8.5, y, 1.7, 1.86, .2, LAMP, 12)
        W.hard(-8.45, y, 0, .7, .86, 1.7)
        m.rod((-8.2, y + .46, 1.0), (-8.1, y + .5, 1.5), .02, STEEL, 6); m.ball(-8.1, y + .5, 1.53, .05, RED, 8, 5)
        names = []
        for j in range(3):
            q = Pen()
            q.rod((0, -.09, 0), (0, .09, 0), .17, WHITE, 8)
            for i in range(8):
                a = (i + .5) * tau / 8
                q.box(.162 * cos(a), 0, .162 * sin(a), .02, .12, .07, (RED, AMBER, LEAF, NAVY)[i % 4], tilt_y=a)
            names.append(f"Reel_{k}_{j}"); W.node(names[-1], q, (-8.2, y - .2 + j * .2, 1.2))
        W.thing("slots", (-7.7, y, 1.2), "Pull the lever", nodes=names, reach=1.3)
    for x, y in ((-1.2, -4.6), (2.8, -4.4), (1.4, -.8)):
        round_table(W, C, x, y, 0, 0, .55, cloth=CREAM); lampshade(m, x, y, .76, .7)
        for k in range(3):
            a = k * 120 + 30
            chair(W, C, x + 1.0 * cos(radians(a)), y + 1.0 * sin(radians(a)), 0, a - 90, PLUM)
    guest(W, "ClubGuest1", (-1.2 + cos(radians(30)), -4.6 + .5, 0), 120, SIT, "clap", True); guest(W, "ClubGuest2", (2.8, -3.4, 0), 180, SIT, "sip", True, hold=flute); guest(W, "ClubGuest3", (-6.8, -1.2, 0), 130, STAND, "clap", True)
    for x, y in ((-5, -2.4), (1.2, -2.6), (6, 0)):
        pendant(W, R, x, y, H, 1.4, 1.3, 8, "4c2742")


# ---------------------------------------------------------------- dock, boats and the yacht
def dock():
    D = "Dock"
    m = W.pen(D)
    stairs(W, D, 0, -59.2, 0, .4, 1.2, 3.4, 180, rails=(0, 0), side=CLAY)
    for x0, x1, y0, y1 in ((-1.7, 1.7, -100, -60.4), (-21, 21, -103.6, -100), (-13, -1.7, -86, -83.6), (1.7, 13, -86, -83.6)):
        planks(W, D, x0, x1, y0, y1, .4, across=y1 - y0 > x1 - x0, width=.34)
        for i in range(max(2, round((x1 - x0) / 5)) + 1):
            for j in range(max(1, round((y1 - y0) / 5)) + 1):
                px, py = x0 + (x1 - x0) * i / max(2, round((x1 - x0) / 5)), y0 + (y1 - y0) * j / max(1, round((y1 - y0) / 5))
                if abs(px) < 1.6 and x1 - x0 < 4:
                    continue
                m.cyl(px, py, -4.4, .62, .16, CLAY, 8); m.cyl(px, py, .62, .7, .18, INK, 8)
    for s in (-1, 1):
        for a, b in ((-82.5, -61), (-99.5, -87)):
            railing(W, D, (s * 1.62, a), (s * 1.62, b), .4, TEAK, CLAY)
    for x in (-20, -9, 4, 20):
        lamppost(W, D, x, -100.5, .4, 1, 1.0)
    for x in (-16, -5, 8, 16):
        m.cyl(x, -103.2, .4, .62, .12, INK, 8); m.box(x, -103.2, .66, .5, .14, .1, INK)
    for x, y in ((-12.2, -85.6), (12.2, -85.6), (6, -100.6)):
        m.cbox(x, y, .66, .9, .6, .5, (RED, AMBER, TEAL)[int(x) % 3], .04); W.hard(x, y, .4, .9, .6, .5)
    board(m, "YACHT DOCK", 0, -61.2, 3.7, 4.6, .7)
    for s in (-1, 1):
        m.cyl(s * 1.95, -61.2, -.6, 4.1, .12, TEAK, 8); m.ball(s * 1.95, -61.2, 4.2, .2, LAMP, 8, 6)
    person(W, "Harbormaster", (3.4, -101.6, .4), 160, HOLD, "idle", ["The Calliope is thirty six metres. The bill is longer.", "The little launch on the west float is free to take out. Bring back the same launch."], "Harbormaster Ruiz", hold=clipboard, Shirt=3, Outer=2, OuterColor=NAVY, Coat="fff4da", Leg=1, Pants="4c3d43", Hat=1, HatColor=WHITE, beard=1, Hair="a8a2a1", Skin="ad6849")
    W.room("Yacht dock", -21, 21, -104, -60, -.5, 4)
    launch(-8, -81.4)
    sailboat(8.5, -81)


def launch(x, y):
    """The boat you can drive. Bow along +X of the model, seat amidships."""
    m = Pen()
    rows = []
    for sx, b, k in ((-3.0, 1.05, .0), (-1, 1.15, .0), (1.2, 1.0, .05), (2.6, .5, .18), (3.4, .05, .3)):
        rows.append([(sx, -b, .55 + k), (sx, -b * .8, -.1 + k), (sx, 0, -.35 + k * 1.6), (sx, b * .8, -.1 + k), (sx, b, .55 + k)])
    m.surface(rows, "s:7a3f28")
    m.surface([[(sx, -b * .98, .57 + k), (sx, b * .98, .57 + k)] for sx, b, k in ((1.1, 1.0, .05), (2.6, .5, .18), (3.4, .06, .3))], TEAK, closed=False, caps=False)
    m.surface([[(sx, -b * .98, .57), (sx, b * .98, .57)] for sx, b in ((-3.0, 1.05), (-2.1, 1.1))], TEAK, closed=False, caps=False)
    for s in (-1, 1):
        m.strand([(-3, s * 1.05, .58, .05), (-1, s * 1.15, .58, .05), (1.2, s * 1.0, .63, .05), (2.6, s * .5, .75, .05), (3.4, 0, .87, .05)], GOLD, 6)
    for sx in (-1.6, -.1):
        m.cbox(sx, 0, .45, .6, 1.7, .2, CREAM, .05); m.cbox(sx - .3, 0, .72, .16, 1.7, .45, RED, .05)
    m.box(1.05, 0, .85, .05, 1.7, .45, CLEAR, tilt_y=.35); m.ring(.55, .4, .8, .2, .025, TEAK, "x", 12); m.cbox(.85, 0, .62, .3, 1.8, .3, TEAK, .04)
    W.node("Launch", m, (x, y, SEA + .25), 180)
    W.thing("boat", (x, y - 2.1, 1.0), "Take the launch out", node="Launch", reach=3.2, exit=[x, y - 3.2, .5])


def sailboat(x, y):
    with W.place(x, y, SEA, 0):
        m = W.pen("Sailboat")
        rows = []
        for sx, b, k in ((-4.2, .9, .0), (-2, 1.3, .0), (1, 1.3, .05), (3.4, .7, .2), (5, .05, .4)):
            rows.append([(sx, -b, .8 + k), (sx, -b * .75, 0), (sx, 0, -.6), (sx, b * .75, 0), (sx, b, .8 + k)])
        m.surface(rows, WHITE)
        m.surface([[(sx, -b, .82 + k), (sx, b, .82 + k)] for sx, b, k in ((-4.2, .9, 0), (-2, 1.28, 0), (1, 1.28, .05), (3.4, .7, .2), (5, .05, .4))], TEAK, closed=False, caps=False)
        m.cbox(0, 0, 1.1, 3.4, 1.5, .6, WHITE, .1); m.box(0, 0, 1.15, 2.6, 1.54, .22, "s:3d6f86")
        m.cyl(.8, 0, .8, 11, .07, STEEL, 8, .04); m.rod((.8, 0, 1.9), (-3.6, 0, 1.9), .05, TEAK, 7)
        m.surface([[(.72, d, 2.0), (-3.5, d * 4, 2.0), (-1.2, d * 4, 6), (.74, d, 10.6)] for d in (-.015, .015)], CREAM)
        m.surface([[(.9, d, 9.4), (4.8, d, 1.3), (1.1, d * 5, 1.8)] for d in (-.015, .015)], TEAL)


def yacht():
    Y, U, R = "Yacht", "Yacht_Upper", "Yacht_Roof"
    m = W.pen(Y)
    st = [(-17, 3.7), (-12, 4.0), (0, 4.0), (8, 3.8), (13, 2.8), (17, 1.3), (19.4, .1)]

    def beam(x):
        for (a, p), (b, q) in zip(st, st[1:]):
            if x <= b:
                return p + (q - p) * max(0, (x - a) / (b - a))
        return .1
    xs = [-17, -15, -12, -6, 0, 4, 8, 10.5, 13, 15, 17, 18.4, 19.4]
    sheer = lambda x: .75 + .6 * max(0, (x - 6) / 13) ** 1.5
    m.surface([[(x, -beam(x), 0), (x - .3 * (x > 12), -beam(x) * .84, -1.7), (x - 1.2 * (x > 12), 0, -2.7), (x - .3 * (x > 12), beam(x) * .84, -1.7), (x, beam(x), 0)] for x in xs], "s:1a3958")
    for s in (-1, 1):
        m.surface([[(x, s * beam(x), -.02), (x, s * (beam(x) + .03), sheer(x)), (x, s * (beam(x) - .1), sheer(x)), (x, s * (beam(x) - .12), -.02)] for x in xs if not (s > 0 and -12.6 < x < -11.4)], WHITE)
        m.strand([(x, s * (beam(x) + .03), -.12, .06) for x in xs], GOLD, 5)
        m.strand([(x, s * (beam(x) - .03), sheer(x) + .03, .06) for x in xs], TEAK, 6)
        for k in range(7):
            x = -9 + k * 3
            m.disc(x, s * (beam(x) * .955), -.8, .24, .12, "s:8fc3d6", n=14); m.ring(x, s * (beam(x) * .965), -.8, .26, .035, GOLD, "y", 14)
        for a, b in zip(xs, xs[1:]):
            if s > 0 and a < -11 and b > -13.5 and not b <= -13:
                # the boarding gap on the dock side, x -13 to -11
                for p, q in ((a, -13.0), (-11.0, b)):
                    if q > p:
                        W.col.box((p + q) / 2, s * beam((p + q) / 2), .6, q - p, .2, 1.2, INK)
                continue
            L = hypot(b - a, beam(b) - beam(a))
            W.col.box((a + b) / 2, s * (beam(a) + beam(b)) / 2, .65, L, .2, 1.3, INK, tilt_z=s * atan2(beam(b) - beam(a), b - a))
    m.slabs(-17.1, -16.95, -3.7, 3.7, 0, .78, WHITE); W.hard(-17, 0, 0, .2, 7.4, 1.2)
    for k in range(23):                                    # teak deck, clipped to the hull
        y = -3.85 + k * .35
        top = max((x / 10 for x in range(-170, 194, 2) if beam(x / 10) > abs(y) + .25), default=-17)
        m.slabs(-17, top, y - .165, y + .165, -.03, .02, tint(TEAK, 1 + .03 * (k % 3)))
    W.hard(-2, 0, -.25, 30, 8, .27); W.hard(15, 0, -.25, 4.6, 5, .27)
    for s in (-1, 1):                                      # lettering on the transom and bow
        m.text("CALLIOPE", 11, s * 3.5, .4, .42, GOLD, "+y" if s > 0 else "-y")
    m.text("CALLIOPE", -17.14, 0, .42, .5, NAVY, "-x"); m.text("NEW AVALON", -17.14, 0, .12, .22, NAVY, "-x")
    # main cabin
    kw = dict(h=2.75, t=.16, out=WHITE, inn=PALE, dado=TEAK, trim=GOLD, mull=WHITE, rail=GOLD, crown=False, keys=False)
    hole = lambda at, w=2.2: dict(at=at, w=w, z0=1.05, z1=2.1, kind="win")
    wall(W, Y, (-8, -3), (9, -3), holes=[hole(2.2), hole(5.2), hole(8.2), hole(13.8, 2.6)], **kw)
    wall(W, Y, (9, -3), (9, 3), holes=[hole(3, 3)], **kw)
    wall(W, Y, (9, 3), (-8, 3), holes=[hole(3.2, 2.6), hole(6.2, 1.2), hole(11.6), hole(14.2)], **kw)
    wall(W, Y, (-8, 3), (-8, -3), holes=[dict(at=3, w=2.2, z1=2.3, kind="door", name="SaloonDoor", label="saloon doors", col="s:3d6f86")], **kw)
    wall(W, Y, (3.2, -3), (3.2, 3), both=True, holes=[dict(at=4.6, w=1.1, z1=2.2, kind="door", name="CabinDoor", label="owner's cabin")], **{**kw, "out": PALE})
    planks(W, Y, -8, 9, -3, 3, .03, c=CLAY, across=True, width=.4, base=False)
    W.room("Calliope saloon", -8, 3.2, -3, 3, -.5, 2.8); W.room("Calliope owner's cabin", 3.2, 9, -3, 3, -.5, 2.8); W.room("Calliope main deck", -17, 19, -4, 4, -.5, 2.8)
    sofa(W, Y, -4.2, -2.35, .03, 180, 3.2, CREAM, NAVY); table(W, Y, -4.2, -1.0, .03, 0, 1.6, .8, TEAK, GOLD, .42); rug(W, Y, -4.2, -.8, .03, 0, 3.4, 2.0, NAVY, CREAM, GOLD)
    counter(W, Y, .2, 1.1, .03, 0, 2.6, .6, NAVY, GOLD, TEAK, stools=3, stool=CREAM); bottles(W, Y, .2, 2.75, 1.1, 0, 2.6, 3, .22)
    screen(W, Y, 3.05, -1.4, 1.5, -90, 1.5, "YachtTV", False); plant(W, Y, -7.4, 2.4, .03, 1.2, NAVY); plant(W, Y, -7.4, -2.4, .03, 1.2, NAVY)
    W.thing("taste", (-.2, .6, 1.2), "Pour a drink", items=["Harbor Spritz", "Captain's Tonic", "A very cold lemonade"], sound="shake", reach=1.6)
    guest(W, "Steward", (.3, 2.0, .03), 180, PLAY, "shake", Shirt=12, Coat=WHITE, Knit=NAVY, Trim="eba952", Leg=3, Pants=NAVY)
    guest(W, "YachtGuest", (-5, -2.45, .03), 0, SIT, "sip", True, hold=flute)
    bed(W, Y, 7.0, 1.7, .03, 0, 1.9, NAVY, CREAM); nightstand(W, Y, 5.6, 2.6, .03); picture(W, Y, 3.3, -.4, 1.7, 90, 1.1, .7, 8); basin(W, Y, 8.4, -2.55, .03, 180); armchair(W, Y, 4.4, -2.2, .03, 180, RED); rug(W, Y, 5.8, -.9, .03, 0, 2.8, 1.6, TEAL)
    for x, z in ((-5, 2.72), (0, 2.72), (6, 2.72)):
        W.pen(U).cyl(x, 0, z - .04, z + .03, .3, LAMP, 14); W.light(x, 0, 2.4, 1.2, 6)
    # aft deck
    sofa(W, Y, -15.9, 1.0, .02, 90, 3.0, WHITE, NAVY); round_table(W, Y, -14.2, 1.0, .02, 0, .6)
    # upper deck, reached by the aft stair
    stairs(W, Y, -15.0, -2.45, .02, 2.9, 5.0, 1.1, -90, TEAK, WHITE)
    up = W.pen(U)
    up.slabs(-10, 9.6, -3.5, 3.5, 2.75, 2.88, WHITE)
    planks(W, U, -10, 9.6, -3.5, 3.5, 2.95, width=.35, across=True); W.hard(-.2, 0, 2.68, 19.6, 7, .25)
    for a, b in (((-10, -3.4), (9.4, -3.4)), ((9.4, -3.4), (9.4, 3.4)), ((9.4, 3.4), (-10, 3.4)), ((-9.95, -1.8), (-9.95, 3.4))):
        railing(W, U, a, b, 2.93, GOLD, WHITE, True, .95)
    bk = dict(z=2.93, h=2.35, t=.14, out=WHITE, inn=PALE, dado=TEAK, trim=WHITE, mull=WHITE, rail=GOLD, crown=False, keys=False)
    g = lambda at, w=2.0: dict(at=at, w=w, z0=1.0, z1=2.05, kind="win")
    wall(W, U, (2.4, -2.3), (8, -2.3), holes=[g(1.6), g(4.2)], **bk); wall(W, U, (8, -2.3), (8, 2.3), holes=[g(2.3, 4)], **bk); wall(W, U, (8, 2.3), (2.4, 2.3), holes=[g(1.4), g(4)], **bk)
    wall(W, U, (2.4, 2.3), (2.4, -2.3), holes=[dict(at=2.3, w=1.1, z1=2.18, kind="door", name="BridgeDoor", label="bridge door", col=NAVY)], **bk)
    W.room("Calliope bridge", 2.4, 8, -2.3, 2.3, 2.8, 5.4); W.room("Calliope sun deck", -10, 9.6, -3.5, 3.5, 2.8, 6)
    up.cbox(7.1, 0, 3.45, .9, 3.6, 1.0, NAVY, .05); W.hard(7.1, 0, 2.93, .9, 3.6, 1.0)
    for k in range(4):
        up.box(6.95, -1.35 + k * .9, 4.0, .4, .7, .1, INK, tilt_y=-.3); up.box(6.94, -1.35 + k * .9, 4.06, .32, .58, .03, ("g:7fe3ee", "g:8fe3a0")[k % 2], tilt_y=-.3)
    wh = Pen()
    wh.ring(0, 0, 0, .42, .03, TEAK, "x", 18)
    for k in range(8):
        a = k * tau / 8
        wh.rod((0, 0, 0), (0, .56 * cos(a), .56 * sin(a)), .02, TEAK, 6)
    wh.rod((-.05, 0, 0), (.16, 0, 0), .07, GOLD, 8)
    W.node("Helm", wh, (6.42, 0, 4.0))
    W.thing("helm", (6.1, 0, 4.0), "Sound the horn", node="Helm", sound="horn", reach=1.7, words="Every gull on the island leaves.")
    person(W, "Captain_Sorrel", (4.2, 1.3, 2.93), 180, STAND, "idle", ["We are moored for the party, so I polish the wheel and look serious.", "Pull the horn cord. I am not allowed to. You are a guest."], "Captain Sorrel", Shirt=7, Outer=6, OuterColor=NAVY, Coat="fff4da", Leg=3, Pants=NAVY, Hat=1, HatColor=WHITE, Hair="61372b", beard=1, Skin="e7a777", Trim="eba952")
    # hot tub
    up.lathe([(2.93, 1.3, 1.3, 1.5, -6.6), (3.6, 1.35, 1.35, 1.5, -6.6), (3.6, 1.1, 1.1, 1.5, -6.6), (3.15, 1.05, 1.05, 1.5, -6.6)], TEAK, 20); up.cyl(-6.6, 1.5, 3.4, 3.46, 1.1, "s:6fc3cf", 20)
    W.hard(-6.6, 1.5, 2.93, 2, 2, .6); W.hard(-6.6, 1.5, 2.93, 2, 2, .6, 45)
    f = Pen()
    for k in range(40):
        a, r = k * 2.4, 1.0 * ((k + .5) / 40) ** .5
        f.ball(r * cos(a), r * sin(a), 0, .07 + .03 * (k % 3), WHITE, 6, 4)
    W.node("TubBubbles", f, (-6.6, 1.5, 3.47), hide=True)
    W.thing("toggle", (-6.6, 1.5, 3.7), "Start the bubbles", off="Stop the bubbles", show=["TubBubbles"], sound="water", reach=2.3)
    for x in (-2.8, -1.2):
        lounger(up, x, -2.0, 2.93, NAVY); W.hard(x, -2, 2.93, .8, 1.9, .4); W.thing("seat", (x, -2.2, 3.4), "Lie back", turn=180.0, reach=1.4)
    r = W.pen(R)
    r.cbox(5.2, 0, 5.36, 6.6, 5.4, .18, WHITE, .05); W.hard(5.2, 0, 5.28, 6, 5, .18)
    r.rod((4.4, -1.5, 5.4), (3.6, -1.2, 7.4), .09, WHITE, 8); r.rod((4.4, 1.5, 5.4), (3.6, 1.2, 7.4), .09, WHITE, 8); r.box(3.6, 0, 7.4, .5, 2.6, .12, WHITE); r.ball(3.6, -.8, 7.75, .32, WHITE, 12, 7)
    bar = Pen(); bar.box(0, 0, 0, .14, 1.7, .16, WHITE); W.node("Radar", bar, (3.6, .5, 7.65)); W.run("spin", node="Radar", axis="y", rate=1.4)
    r.strand([(3.6, 0, 7.4, .03), (3.6, 0, 9.4, .02)], STEEL, 5); r.surface([[(3.6, d, 9.3), (3.6, d, 8.8), (2.7, d, 8.95), (2.7, d, 9.15)] for d in (-.01, .01)], RED)
    W.light(5.2, 0, 5.1, 1.0, 6)


def main():
    island()
    with W.place(0, 24, .3):
        villa()
    grounds()
    with W.place(-54, 6, .3):
        casa()
    with W.place(54, 10, .3):
        club()
    dock()
    with W.place(0, -108.4, 1.1):
        yacht()
        stairs(W, "Yacht", -12, 5.15, -.7, .72, 1.5, 1.7, 180, rails=(1, 1), side=WHITE)
    rnd = random.Random(8)
    n = 0
    for k in range(120):
        a = k * 2.399
        t = rnd.choice((.8, .77, .86, .7))
        x, y = edge(a, t)
        if abs(x) < 9 and y < 0 or abs(x - 74) < 4 and abs(y - 8) < 5 or (abs(x) > 41 and abs(x) < 68 and -8 < y < 22) or hypot(x - 50, y + 32) < 12:
            continue
        n += 1
        if n > 44:
            break
        palm(W, "Palms", x, y, -.05, rnd.uniform(5.5, 8.5), k)
    for k, (x, y) in enumerate(((-30, -30), (-22, -44), (26, -44), (30, 30), (-30, 30), (-40, 40), (40, 42), (-66, -20), (24, 46), (-22, 46))):
        tree(W, "Palms", x, y, 0, 5.5 + k % 3, k)
    for x, y, a in ((-40, -46, 20), (-58, -38, -10), (38, -50, 10), (70, -16, 60)):
        with W.place(x, y, 0, a):
            cabana(0, 0, AMBER if x < 0 else TEAL, -.02)
    W.lay["info"].update(title="Halcyon Island", spawn=[0, -66, .5], turn=0.0, sea=SEA, rescue=[0, -62.5, .6], shore=[[*edge(k * tau / 48, 1.06)] for k in range(48)], goal="autographs",
                         blocks=[[-2.4, 2.4, -104, -60], [-21.5, 21.5, -113, -99.4], [-13.4, 13.4, -86.6, -83]],
                         stars=["Vivienne Marlowe", "Kit Okafor", "Juno Vale", "Chef Paloma Reyes", "Sir Alder Finch", "Nova Quill"])
    W.finish()
    up, vr = "Villa_Upper", "Villa_Roof"
    UP = [up, vr, "Master", "Screening", "BathDoor", "DressingDoor", "CinemaDoor", "Ball_", "VillaBath", "GamesGuest", "FilmGuest"]
    W.shots([
        ("island_overview", (70, -175, 88), (0, -18, 0), 34, []),
        ("island_dock_yacht", (-34, -134, 15), (0, -106, 2), 34, []),
        ("villa_front", (-21, -40, 11), (0, 8, 4), 28, []),
        ("villa_ground_cutaway", (0, -6, 33), (0, 22, 0), 30, UP),
        ("villa_upper_cutaway", (0, -3, 33), (0, 23, 4), 30, [vr]),
        ("villa_foyer", (0, 15.3, 2.2), (0, 27, 2.6), 17, []),
        ("villa_salon", (-5.8, 15.2, 2.2), (-15, 21, 1.2), 18, []),
        ("villa_kitchen", (6, 25.2, 2.3), (14, 32, 1.1), 18, []),
        ("casa_interior", (-52.2, .2, 2.6), (-61, 8, 1.3), 16, []),
        ("club_interior", (46, 3.8, 2.7), (56, 13, 1.2), 16, []),
        ("yacht_saloon", (-7.4, -110.8, 2.7), (1, -107.5, 1.8), 16, []),
        ("yacht_bridge", (2.9, -110.2, 5.8), (8, -107.6, 4.9), 16, []),
        ("pool_party", (30, -26, 8), (12, -6, .8), 28, []),
        ("red_carpet", (-2.2, -47, 2.1), (.2, -37, 1.2), 26, []),
    ])


main()
