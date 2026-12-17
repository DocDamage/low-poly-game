"""1928 Avalon architecture and businesses.

Story places: Bell Hotel, Penny Post, Avalon Record, Union Station, Customs, Pier Seven and its
kitchen, Exchange, Lyric, Express Mail depot, signal box, bandstand, Fairhaven row house.
Filler trade: grocer, bakery and tea room, florist, drug store, barber and tailor, garage.
Run: blender --background --factory-startup --python-exit-code 1 --python tools/blender/Avalon1928/build_avalon1928_buildings.py
"""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from avalon1928_kit import *


# ---------------------------------------------------------------- parts
def window(m, x, y, z, w=1.75, h=2.24, lintel=CREAM, glass=GLASS, bars=1):
    m.box(x, y + .02, z, w + .25, .2, h + .26, CREAM)
    m.box(x, y + .06, z, w, .2, h, glass)
    for k in range(bars):
        m.box(x + (k + 1) * w / (bars + 1) - w / 2, y + .16, z, .07, .06, h, TEAK)
    m.box(x, y + .17, z + .05, w, .06, .1, TEAK)
    m.box(x, y + .14, z - h / 2 - .14, w + .42, .4, .13, CREAM)
    if lintel:
        m.box(x, y + .1, z + h / 2 + .22, w + .42, .3, .22, lintel)
        m.box(x, y + .16, z + h / 2 + .24, .24, .34, .34, lintel)


def door(m, x, y, w=1.5, h=2.45, col=CLAY, double=True, glass=GLASS):
    m.box(x, y + .02, h / 2 + .12, w + .24, .2, h + .24, CREAM)
    m.box(x, y + .08, h / 2 + .1, w, .18, h, col)
    for s in ((-1, 1) if double else (0,)):
        pw = w * (.36 if double else .66)
        m.box(x + s * w * .235, y + .16, h * .62, pw, .06, h * .5, glass)
        m.box(x + s * w * .235, y + .17, h * .2, pw, .05, h * .2, TEAK)
        hx = x + (s * .09 if double else w * .4)
        m.rod((hx, y + .23, 1.0), (hx, y + .23, 1.35), .03, GOLD, 6)
    m.box(x, y + .25, .06, w + .5, .6, .12, STONE)


def quoins(m, w, y, h):
    for s in (-1, 1):
        for k in range(int((h - .2) / .5)):
            m.box(s * (w / 2 - .17), y, .28 + .5 * k, .37 if k % 2 else .46, .28, .47, CREAM if k % 2 else TEAK)


def cornice(m, w, d, z, col=CREAM):
    y = d / 2
    m.box(0, 0, z, w + .25, d + .3, .3, INK)
    m.box(0, y + .18, z - .24, w + .2, .42, .2, col)
    m.box(0, y + .1, z - .5, w + .1, .22, .34, col)
    n = int(w / .5)
    for k in range(n):
        m.box((k + .5) * w / n - w / 2, y + .26, z - .42, .2, .18, .18, col)


def awning(m, x0, x1, y, z, a, b=CREAM, out=1.15):
    n = max(4, round((x1 - x0) / .5))
    st = (x1 - x0) / n
    for k in range(n):
        x, c = x0 + (k + .5) * st, a if k % 2 else b
        m.surface([[(x - st / 2, y, z + d), (x + st / 2, y, z + d), (x + st / 2, y + out, z - .42 + d),
                    (x - st / 2, y + out, z - .42 + d)] for d in (0, .09)], c)
        m.box(x, y + out, z - .5, st, .05, .26, c)


def signboard(p, words, w, y, z=3.95, col=NAVY, ink=GOLD, h=.9, size=.62):
    p.m.box(0, y + .1, z, w + .1, .3, h, col)
    for s in (-1, 1):
        p.m.box(0, y + .24, z + s * (h / 2 - .04), w + .16, .12, .09, AMBER)
    p.t.text(words, 0, y + .27, z, size, ink, fit=w - .9)


def goosenecks(m, xs, y, z):
    for x in xs:
        m.strand([(x, y, z, .03), (x, y + .25, z + .22, .03), (x, y + .6, z + .18, .03), (x, y + .72, z, .03)], INK, 5)
        m.cone(x, y + .72, z - .2, .2, .06, .22, INK, n=8)
        m.ball(x, y + .72, z - .2, .09, LAMPGLOW, 7, 4)


def front(p, wall, w=8.0, d=5.0, h=7.75, quoin=True):
    p.m.box(0, 0, h / 2, w, d, h, wall)
    p.m.box(0, 0, .16, w + .08, d + .1, .32, STONE)
    if quoin:
        quoins(p.m, w, d / 2 + .02, h)


def shopfront(p, dx=0.0, w=7.0, y=2.5, wood=TEAK):
    """Bulkhead, plate glass, transom lights and a double door at dx."""
    m = p.m
    m.box(0, y + .03, 1.72, w, .16, 3.2, wood)
    for a, b in ((-w / 2 + .15, dx - .95), (dx + .95, w / 2 - .15)):
        k = b - a
        if k < .7:
            continue
        c, n, t = (a + b) / 2, max(1, round(k / 1.1)), max(2, round(k / .55))
        m.box(c, y + .1, .42, k, .16, .6, CLAY)
        for i in range(n):
            m.box(a + (i + .5) * k / n, y + .19, .42, k / n - .22, .05, .36, wood)
        m.box(c, y + .1, 1.62, k - .12, .14, 1.62, GLASS)
        m.box(c, y + .16, .78, k, .34, .1, CREAM)
        m.box(c, y + .1, 2.86, k - .12, .14, .5, CANVAS)
        for i in range(1, t):
            m.box(a + i * k / t, y + .18, 2.86, .05, .05, .5, INK)
    door(m, dx, y + .04, 1.5, 2.4)


def uppers(m, y, xs=(-2.68, 0, 2.68), z=5.95, lintel=CREAM, lit=(), **kw):
    for i, x in enumerate(xs):
        window(m, x, y, z, lintel=lintel, glass=GLOW if i in lit else GLASS, **kw)


def crate(m, x, y, z, fill, w=.72, tilt=14):
    m.box(x, y, z, w, .6, .3, TEAK, tilt_x=radians(-tilt))
    for i in range(3):
        for j in range(2):
            m.ball(x + (i - 1) * w * .28, y + (j - .5) * .26, z + .17 - (j - .5) * .07, .12, fill, 7, 4)


def barrel(m, x, y, z=0.0, r=.3, h=.8, col=CLAY):
    m.lathe([(z + t * h, r * k, r * k, y, x) for t, k in ((0, .82), (.25, .97), (.5, 1), (.75, .97), (1, .82))], col, 10)
    for t in (.2, .78):
        m.band(z + t * h, r * .99, r * .99, .05, INK, y, x, 10)


def clock(m, x, y, z, r, s=1, hour=7, minute=0):
    """Clock dial facing s*Y. The story's clocks stopped at seven."""
    m.disc(x, y, z, r, .12, GOLD, n=20)
    m.disc(x, y + s * .06, z, r * .88, .08, LAMPGLOW, n=20)
    for k in range(12):
        a = k * tau / 12
        m.box(x - s * sin(a) * r * .74, y + s * .115, z + cos(a) * r * .74, r * .08, .03, r * .08, INK)
    for a, l, t in ((tau * (hour + minute / 60) / 12, .48, .06), (tau * minute / 60, .7, .045)):
        m.rod((x, y + s * .13, z), (x - s * sin(a) * r * l, y + s * .13, z + cos(a) * r * l), r * t, INK, 5)


def column(m, x, y, z0, z1, r=.3, col=CREAM, n=10):
    m.lathe([(z0, r * 1.3, r * 1.3, y, x), (z0 + .25, r * 1.3, r * 1.3, y, x), (z0 + .32, r, r, y, x),
             (z1 - .32, r * .84, r * .84, y, x), (z1 - .25, r * 1.3, r * 1.3, y, x), (z1, r * 1.3, r * 1.3, y, x)], col, n)


def hip(m, z0, a0, b0, z1, a1, b1, col):
    m.surface([[(-a, -b, z), (a, -b, z), (a, b, z), (-a, b, z)] for a, b, z in ((a0, b0, z0), (a1, b1, z1))], col)


# ---------------------------------------------------------------- story places
def bell_hotel(c):
    p = Piece("A28_BellHotel", c); m = p.m
    front(p, BRICK, h=11.2)
    m.box(0, 2.56, 1.75, 7.2, .14, 3.1, CLAY)
    door(m, 0, 2.56, 1.7, 2.6)
    for x in (-2.35, 2.35):
        window(m, x, 2.6, 1.75, 1.9, 1.9, None, GLOW)
    m.cbox(0, 3.35, 3.2, 3.4, 1.7, .22, NAVY, .05)
    for s in (-1, 1):
        m.rod((s * 1.5, 4.0, 3.3), (s * 1.5, 2.6, 4.7), .03, INK, 5)
        m.ball(s * 1.2, 3.9, 3.02, .13, LAMPGLOW, 8, 5)
    signboard(p, "BELL HOTEL", 8, 2.5, 4.05)
    uppers(m, 2.5, z=6.05, lintel=TEAK)
    for i, x in enumerate((-2.68, 0, 2.68)):               # top floor: Ruth's red-lit darkroom
        window(m, x, 2.5, 9.1, lintel=TEAK, glass=SAFELIGHT if i == 0 else GLASS)
    m.box(0, 2.56, 7.62, 8.1, .24, .22, CREAM)
    cornice(m, 8, 5, 11.25)
    m.box(1.34, 3.2, 7.65, .22, 1.0, 4.5, NAVY)            # blade sign between the window bays
    m.box(1.34, 3.2, 7.65, .26, .84, 4.3, RED)
    for f, dx in (("+x", .15), ("-x", -.15)):
        for k, ch in enumerate("ROOMS"):
            p.t.text(ch, 1.34 + dx, 3.2, 9.35 - k * .83, .72, CREAM, f)
    for z in (5.8, 9.5):
        m.rod((1.34, 2.5, z), (1.34, 2.8, z), .04, INK, 5)
    for a in (-.6, .6):                                    # rooftop water tank
        for b in (-.6, .6):
            m.rod((-2.2 + a, -.6 + b, 11.3), (-2.2 + a * .9, -.6 + b * .9, 12.3), .06, INK, 5)
    m.lathe([(12.3, .95, .95, -.6, -2.2), (13.9, .9, .9, -.6, -2.2)], CLAY, 12)
    m.cone(-2.2, -.6, 13.9, 1.05, .06, .7, INK, n=12)
    return p.done()


def penny_post(c):
    p = Piece("A28_PennyPost", c); m = p.m
    front(p, TEAL)
    m.box(0, 2.52, 1.75, 7.1, .12, 3.2, MOSS)              # three-bay arcade, as rebuilt in Old Town
    for x in (-2.35, 0, 2.35):
        m.box(x, 2.6, 1.35, 1.7, .14, 2.3, GLASS if x else CLAY)
        m.surface([[(x + .85 * cos(t * pi / 8), y, 2.5 + .7 * sin(t * pi / 8)) for t in range(9)] for y in (2.56, 2.68)], CANVAS)
        for t in range(8):
            a, b = t * pi / 8, (t + 1) * pi / 8
            m.rod((x + .95 * cos(a), 2.72, 2.5 + .8 * sin(a)), (x + .95 * cos(b), 2.72, 2.5 + .8 * sin(b)), .09, CREAM, 5)
    for x in (-3.5, -1.18, 1.18, 3.5):
        column(m, x, 2.85, 0, 2.55, .15, n=8)
    for s in (-1, 1):
        m.box(s * .37, 2.7, 1.5, .58, .05, 1.5, GLASS)
        m.rod((s * .1, 2.75, .95), (s * .1, 2.75, 1.35), .03, GOLD, 6)
    for x in (-2.35, 2.35):                                # postcard racks in the windows
        for i in range(4):
            for j in range(3):
                m.box(x - .54 + i * .36, 2.69, .85 + j * .52, .24, .03, .34, (CREAM, GOLD, RED, CANVAS)[(i + j) % 4])
    signboard(p, "THE PENNY POST", 8, 2.5, 3.95)
    uppers(m, 2.5, lintel=TEAK)
    cornice(m, 8, 5, 7.85)
    m.box(0, 2.62, 8.35, 2.6, .25, .9, TEAL)
    m.box(0, 2.62, 8.85, 2.8, .4, .14, CREAM)
    p.t.text("1903", 0, 2.78, 8.35, .5, GOLD)
    return p.done()


def avalon_record(c):
    p = Piece("A28_AvalonRecord", c); m = p.m
    front(p, SLATE, h=9.2)
    shopfront(p, dx=-2.3, w=7.1)
    for x in (.4, 1.4, 2.4):                               # press rollers behind the glass
        m.disc(x, 2.69, 1.35, .42, .06, BLACK, n=12)
        m.disc(x, 2.73, 1.35, .14, .05, GOLD, n=8)
    m.box(1.4, 2.69, 1.86, 2.8, .05, .16, CREAM)
    signboard(p, "AVALON RECORD", 8, 2.5, 3.95, INK, CREAM)
    for x in (-2.68, 0, 2.68):
        window(m, x, 2.5, 6.55, 1.9, 3.3, CREAM, bars=2)
        for z in (5.7, 7.4):
            m.box(x, 2.67, z, 1.9, .05, .06, TEAK)
    cornice(m, 8, 5, 9.3)
    for x in (-3, -1, 1, 3):                               # roof sign
        m.rod((x, 1.2, 9.4), (x, 1.2, 11.2), .05, INK, 5)
        m.rod((x, .2, 9.4), (x, 1.2, 10.8), .04, INK, 5)
    for z in (9.9, 11.1):
        m.rod((-3.4, 1.2, z), (3.4, 1.2, z), .04, INK, 5)
    p.t.text("RECORD", 0, 1.3, 10.5, 1.35, RED, fit=6.4, depth=.1)
    for x, n in ((1.0, 4), (1.6, 3), (2.5, 5)):            # bundles for the newsboys
        for k in range(n):
            m.box(x, 3.1, .09 + k * .17, .5, .38, .15, CREAM if k % 2 else CANVAS)
        m.box(x, 3.1, n * .085, .05, .4, n * .17 + .02, CLAY)
    return p.done()


def union_station(c):
    p = Piece("A28_UnionStation", c); m = p.m
    front(p, RUST, w=18, d=9, h=7.2, quoin=False)
    m.box(0, 4.6, 4.6, 7.2, 1.0, 9.2, CANVAS)
    for x in (-2.35, 0, 2.35):
        m.box(x, 5.1, 1.9, 1.75, .16, 3.4, CLAY if x == 0 else GLASS)
        m.surface([[(x + .87 * cos(t * pi / 8), y, 3.6 + .87 * sin(t * pi / 8)) for t in range(9)] for y in (5.05, 5.2)], GLASS)
        for k in (-1, 0, 1):
            m.box(x + k * .44, 5.2, 2.4, .05, .05, 2.6, TEAK)
    for x in (-3.45, -1.17, 1.17, 3.45):
        column(m, x, 5.45, 0, 5.3, .25)
    m.box(0, 5.3, 5.75, 7.7, 1.0, .9, NAVY)
    p.t.text("UNION STATION", 0, 5.83, 5.75, .68, GOLD, fit=6.9)
    m.box(0, 5.2, 6.3, 8, 1.3, .22, CREAM)
    clock(m, 0, 5.16, 7.75, 1.0)
    m.box(0, 4.6, 9.25, 7.6, 1.3, .26, CREAM)
    m.surface([[(-3.8, y, 9.38), (3.8, y, 9.38), (0, y, 10.7)] for y in (4.1, 5.2)], CANVAS)
    m.rod((0, 4.6, 10.6), (0, 4.6, 13), .05, STEEL, 6)
    m.box(-.62, 4.6, 12.6, 1.15, .04, .65, NAVY)
    p.t.text("7", -.62, 4.63, 12.6, .5, GOLD)
    for s, words in ((-1, "TICKETS"), (1, "BAGGAGE")):
        for x in (4.9, 7.2):
            window(m, s * x, 4.5, 1.95, 1.5, 2.3, None)
            window(m, s * x, 4.5, 5.35, 1.5, 1.9)
        m.box(s * 6.3, 5.35, 3.72, 5.3, 1.9, .16, INK)
        m.box(s * 6.3, 6.3, 3.72, 2.4, .06, .5, NAVY)
        p.t.text(words, s * 6.3, 6.35, 3.72, .34, CREAM)
        for x in (4.1, 8.5):
            m.rod((s * x, 6.1, 0), (s * x, 6.1, 3.65), .07, IRONGREEN, 6)
            m.rod((s * x, 6.1, 3.0), (s * x, 5.4, 3.65), .04, IRONGREEN, 5)
    quoins(m, 18, 4.52, 6.6)
    cornice(m, 18, 9, 7.3)
    hip(m, 7.45, 8.6, 4.1, 9.2, 6.2, 1.2, SLATE)
    return p.done()


def customs(c):
    p = Piece("A28_CustomsHouse", c); m = p.m
    front(p, SAND, h=6.6)
    m.box(0, 2.56, 1.8, 3.4, .16, 3.4, MOSS)
    for s in (-1, 1):                                      # wagon doors
        m.box(s * .83, 2.66, 1.7, 1.55, .08, 3.1, CLAY)
        m.rod((s * .15, 2.72, .3), (s * 1.5, 2.72, 3.1), .06, TEAK, 4)
        for z in (.3, 1.7, 3.1):
            m.box(s * .83, 2.72, z, 1.5, .05, .12, TEAK)
        window(m, s * 2.8, 2.5, 1.8, 1.1, 1.5, CREAM)
    signboard(p, "CUSTOMS", 8, 2.5, 4.05, h=.8)
    for x in (-2.7, 0, 2.7):
        window(m, x, 2.5, 5.45, 1.3, 1.2, None)
    m.gable(0, 0, 6.6, 8, 5, 2.3, INK, .35)
    m.gable(0, 2.8, 6.55, 7.6, .2, 2.0, SAND)
    m.disc(0, 2.9, 7.35, .48, .1, CREAM, n=12)
    p.t.text("1928", 0, 2.97, 7.35, .32, INK)
    m.rod((0, 2.2, 8.35), (0, 3.9, 8.35), .08, INK, 6)     # hoist beam
    m.rod((0, 3.8, 8.35), (0, 3.8, 6.5), .02, CLAY, 4)
    m.box(0, 3.8, 6.4, .16, .16, .24, INK)
    barrel(m, -3.2, 3.2)
    barrel(m, 3.3, 3.1)
    barrel(m, -2.5, 3.5, r=.26, h=.7)
    return p.done()


def pier_kitchen(c):
    p = Piece("A28_PierKitchen", c); m = p.m
    w, d = 5.4, 3.8
    m.box(0, 0, 1.5, w, d, 3.0, CANVAS)
    for k in range(7):
        m.box(0, 0, .35 + k * .42, w + .07, d + .07, .05, TEAK)
    for x in (-1, 1):
        for y in (-1, 1):
            m.box(x * (w / 2 - .05), y * (d / 2 - .05), 1.5, .24, .24, 3.0, TEAL)
    m.gable(0, 0, 3.0, w, d, 1.7, BRICK, .4)
    m.box(.75, d / 2 + .04, 1.85, 2.9, .12, 1.35, INK)
    m.box(.75, d / 2 + .3, 1.12, 3.1, .62, .1, TEAK)
    m.box(.75, d / 2 + .06, 2.2, 2.6, .12, .06, TEAK)
    for x, col in ((-.1, CREAM), (.25, GOLD), (.6, CREAM), (1.5, RED), (1.8, CREAM)):
        m.lathe([(1.17, .09, .09, d / 2 + .3, x), (1.34, .12, .12, d / 2 + .3, x)], col, 8)
    awning(m, -.85, 2.35, d / 2 + .05, 2.95, RED)
    door(m, -1.75, d / 2, 1.0, 2.1, TEAL, False)
    m.box(0, d / 2 + .5, 3.65, 3.5, .12, .66, NAVY)
    p.t.text("KITCHEN", 0, d / 2 + .58, 3.65, .46, CREAM, fit=3)
    m.box(1.7, -.7, 4.4, .6, .6, 2.2, BRICK)
    m.box(1.7, -.7, 5.5, .75, .75, .16, CREAM)
    m.box(-1.95, d / 2 + 1.0, .5, .8, .06, 1.0, INK)
    p.t.text("CHOWDER\n5¢", -1.95, d / 2 + 1.04, .55, .19, CREAM, fit=.7)
    for x in (.1, .8, 1.5):
        m.rod((x, d / 2 + 1.05, 0), (x, d / 2 + 1.05, .66), .05, INK, 6)
        m.disc(x, d / 2 + 1.05, .7, .2, .09, RED, "z", 10)
    return p.done()


def pier_seven(c):
    """Origin at the shore end, deck top at Z = 0, running out along +Y."""
    p = Piece("A28_PierSeven", c); m = p.m
    L, W = 26.0, 7.0
    for k in range(52):
        m.box(0, .25 + k * .5, -.08, W, .47, .16, (TEAK, "a8713d", "9c6a3c")[k * 7 % 3])
    for x in (-W / 2 + .3, 0, W / 2 - .3):
        m.box(x, L / 2, -.32, .3, L, .32, CLAY)
        for y in range(1, 27, 5):
            m.rod((x, y, -4), (x, y, -.2), .2, CLAY, 8)
    for s in (-1, 1):
        spans = ((.5, 25.5),) if s < 0 else ((.5, 11.6), (18.4, 25.5))   # gap for the launch
        for a, b in spans:
            n = round((b - a) / 3)
            for k in range(n + 1):
                m.box(s * 3.3, a + k * (b - a) / n, .55, .16, .16, 1.15, CLAY)
            for z in (.6, 1.08):
                m.box(s * 3.3, (a + b) / 2, z, .1, b - a, .12, TEAK)
    for x in (-1.1, 1.1):
        m.box(x, 25.7, .55, .16, .16, 1.15, CLAY)
    for z in (.6, 1.08):
        m.box(0, 25.7, z, 6.7, .1, .12, TEAK)
    for k in range(7):                                     # seven nails, the seventh in brass
        for y in (25.63, 25.77):
            m.disc(2.0 - k * .35, y, 1.08, .035 if k < 6 else .055, .04, INK if k < 6 else GOLD, n=8)
    m.box(-.62, 25.64, 1.08, .42, .04, .03, CREAM, tilt_y=radians(12))   # the scar on the rail
    for y in (2.5, 12, 18.0, 24.4):
        m.lathe([(0, .2, .2, y, 2.95), (.35, .14, .14, y, 2.95), (.5, .24, .24, y, 2.95), (.58, .16, .16, y, 2.95)], INK, 8)
    for x in (-3.3, 3.3):
        m.box(x, .4, 1.9, .3, .3, 3.8, NAVY)
        m.ball(x, .4, 3.95, .2, LAMPGLOW, 8, 5)
    m.box(0, .4, 3.4, 6.6, .2, .85, NAVY)
    for f, dy in (("-y", -.13), ("+y", .13)):
        p.t.text("PIER No. 7", 0, .4 + dy, 3.4, .62, CREAM, f)
    for y in (9, 21):
        m.rod((-3.1, y, 0), (-3.1, y, 3.3), .07, INK, 6)
        m.ball(-3.1, y, 3.25, .15, LAMPGLOW, 8, 5)
        m.cone(-3.1, y, 3.34, .26, .06, .16, INK, n=8)
    return p.done()


def exchange(c):
    p = Piece("A28_Exchange", c); m = p.m
    m.box(0, 0, 3.9, 10, 6, 7.8, CANVAS)
    for k in range(3):
        m.box(0, 3.7 - k * .18, .1 + k * .2, 10.4, 1.9 - k * .36, .2, STONE)
    m.box(0, 3.02, 3.0, 8.8, .12, 4.8, SAND)
    door(m, 0, 3.1, 1.9, 3.1, MOSS)
    for s in (-1, 1):
        window(m, s * 3.1, 3.1, 2.6, 1.5, 2.6, CREAM, bars=2)
    for x in (-4.4, -1.65, 1.65, 4.4):
        column(m, x, 3.75, .6, 5.35, .33)
    m.box(0, 3.6, 5.8, 10.3, 1.4, .9, CANVAS)
    p.t.text("EXCHANGE", 0, 4.34, 5.8, .62, INK)
    m.box(0, 3.6, 6.35, 10.7, 1.7, .22, CREAM)
    m.surface([[(-5.2, y, 6.46), (5.2, y, 6.46), (0, y, 8.2)] for y in (2.9, 4.35)], CREAM)
    m.surface([[(-4.2, y, 6.62), (4.2, y, 6.62), (0, y, 7.95)] for y in (4.3, 4.4)], SAND)
    m.disc(0, 4.42, 7.1, .36, .1, GOLD, n=14)
    m.box(0, 0, 7.9, 10.3, 6.2, .24, INK)
    return p.done()


def lyric(c):
    p = Piece("A28_LyricTheatre", c); m = p.m
    wall, y = "7c4363", 3.5
    front(p, wall, w=10, d=7, h=9.0)
    m.box(0, y + .05, 1.7, 8.6, .14, 3.3, INK)
    for x in (-2.4, 2.4):
        door(m, x, y + .06, 1.8, 2.5, RED)
    for col, a, b, z0, z1 in ((RED, .75, .62, 0, 1.05), (GLASS, .68, .56, 1.05, 2.2)):    # box office
        m.surface([[(a * cos(t * tau / 8), y + .55 + b * sin(t * tau / 8), z) for t in range(8)] for z in (z0, z1)], col)
    m.cone(0, y + .55, 2.2, .85, .5, .3, GOLD, n=8)
    for x in (-4.05, 4.05):
        m.box(x, y + .12, 1.75, .85, .12, 1.5, GOLD)
        m.box(x, y + .17, 1.75, .68, .08, 1.3, CREAM)
        m.oval(x, y + .22, 1.9, .2, .02, .28, RED if x < 0 else TEAL, n=8)
    m.cbox(0, y + 1.2, 3.75, 8.2, 2.5, 1.0, RED, .08)      # marquee
    m.box(0, y + 2.47, 3.75, 7.4, .06, .68, CREAM)
    p.t.text("7 JULY  •  GRAND MATINEE", 0, y + 2.53, 3.75, .42, INK, fit=6.9)
    for s in (-1, 1):
        m.box(s * 4.12, y + 1.2, 3.75, .06, 1.9, .68, CREAM)
    for k in range(21):
        for z in (3.24, 4.26):
            m.ball(-4 + k * .4, y + 2.46, z, .06, LAMPGLOW, 6, 4)
    m.box(0, y + .04, 6.1, 5.2, .16, 2.4, CREAM)
    for x in (-1.65, 0, 1.65):
        m.box(x, y + .1, 6.1, 1.4, .14, 2.0, GLASS)
        m.box(x, y + .18, 6.1, .06, .05, 2.0, TEAK)
    cornice(m, 10, 7, 9.1)
    m.surface([[(-3, j, 9.2), (3, j, 9.2), (2.2, j, 10.1), (.9, j, 10.5), (-.9, j, 10.5), (-2.2, j, 10.1)] for j in (y - .2, y + .2)], wall)
    p.t.text("LYRIC", 0, y + .24, 9.75, .72, GOLD)
    m.box(3.8, y + .75, 6.8, .24, 1.0, 4.2, NAVY)
    for f, dx in (("+x", .14), ("-x", -.14)):
        for k, ch in enumerate("LYRIC"):
            p.t.text(ch, 3.8 + dx, y + .75, 8.35 - k * .78, .66, GLOW, f)
    return p.done()


def express_mail(c):
    p = Piece("A28_ExpressMail", c); m = p.m
    front(p, MOSS, w=9, d=6, h=5.2)
    m.box(0, 3.9, .5, 9.4, 1.8, 1.0, CLAY)
    m.box(0, 3.9, 1.02, 9.5, 1.9, .1, TEAK)
    for x in (-2.6, 2.6):
        m.box(x, 3.06, 2.45, 2.5, .14, 2.8, CREAM)
        m.box(x, 3.12, 2.45, 2.2, .14, 2.6, OLIVE)
        for z in (1.6, 2.4, 3.2):
            m.box(x, 3.2, z, 2.2, .05, .08, CANVAS)
    m.box(0, 3.06, 2.2, 1.2, .16, 2.3, CREAM)
    m.box(0, 3.12, 2.15, 1.0, .16, 2.2, CLAY)
    m.box(0, 3.2, 2.6, .7, .06, .9, GLASS)
    m.box(0, 3.95, 3.98, 9.6, 2.0, .12, INK)
    signboard(p, "EXPRESS MAIL", 9, 3.0, 4.5, OLIVE, CREAM, .75, .52)
    m.gable(0, 0, 5.2, 9, 6, 2.0, INK, .4)
    m.gable(0, 3.35, 5.15, 8.6, .2, 1.75, MOSS)
    m.disc(0, 3.45, 5.95, .42, .1, CREAM, n=12)
    p.t.text("07", 0, 3.52, 5.95, .4, INK)
    for x, y, r in ((-3.8, 4.2, .0), (-3.2, 4.3, .2), (1.1, 4.4, .1)):
        m.lathe([(1.07, .27, .22, y, x), (1.35, .3, .25, y, x), (1.62, .2, .17, y, x + r), (1.74, .09, .08, y, x + r), (1.88, .16, .14, y, x + r)], CANVAS, 8)
        m.band(1.71, .11, .1, .07, RED, y, x + r, 8)
    for k in range(3):
        m.box(5.1, 3.9, .86 - k * .3 - .05, .5 + k * .5, 1.0, .12, TEAK)
    return p.done()


def signal_box(c):
    p = Piece("A28_SignalBox", c); m = p.m
    m.box(0, 0, 1.5, 3.6, 3, 3, BRICK)
    m.box(0, 0, 3.1, 4.2, 3.6, .2, TEAK)
    m.box(0, 0, 3.55, 3.7, 3.1, .8, TEAL)
    m.box(0, 0, 4.6, 3.5, 2.9, 1.4, GLASS)
    m.box(0, 0, 5.35, 3.7, 3.1, .16, CREAM)
    for x in (-1.78, -.6, .6, 1.78):
        for y in (-1.5, 1.5):
            m.box(x, y, 4.6, .12, .12, 1.4, CREAM)
    hip(m, 5.42, 2.2, 1.9, 6.6, 1.0, .1, SLATE)
    for k in range(9):
        m.box(2.3, 1.2 - k * .3, .2 + k * .36, .8, .32, .08, TEAK)
    for x in (1.95, 2.65):
        m.rod((x, 1.35, .05), (x, -1.35, 3.1), .05, CLAY, 5)
    m.rod((2.7, 1.2, 1.1), (2.7, -1.4, 4.1), .04, INK, 5)
    m.box(0, 1.85, 3.1, 2.4, .1, .5, NAVY)
    p.t.text("UNION", 0, 1.92, 3.1, .36, CREAM)
    door(m, 0, 1.5, 1.0, 2.1, TEAL, False)
    for k in range(7):                                     # seven signal levers
        m.rod((-1.2 + k * .4, 1.47, 4.0), (-1.2 + k * .4, 1.5, 4.5), .035, RED if k == 6 else CHROME, 5)
    m.rod((-3, 0, 0), (-3, 0, 7), .1, CREAM, 8)            # semaphore signal
    m.box(-3.75, .12, 6.4, 1.4, .06, .32, RED)
    m.box(-4.1, .16, 6.4, .14, .04, .32, CREAM)
    m.ball(-2.8, .14, 6.35, .13, SAFELIGHT, 8, 5)
    m.cone(-3, 0, 7, .14, .02, .3, RED, n=8)
    return p.done()


def bandstand(c):
    p = Piece("A28_Bandstand", c); m = p.m

    def ring(r, z):
        return [(r * cos((t + .5) * tau / 8), r * sin((t + .5) * tau / 8), z) for t in range(8)]
    m.surface([ring(3.6, 0), ring(3.6, .9)], STONE)
    m.surface([ring(3.8, .9), ring(3.8, 1.02)], TEAK)
    pts = ring(3.4, 0)
    for i, (x, y, _) in enumerate(pts):
        u, v, _ = pts[(i + 1) % 8]

        def at(q, z):
            return (x + (u - x) * q, y + (v - y) * q, z)
        m.rod((x, y, 1), (x, y, 4.0), .09, CREAM, 8)
        if i != 1:
            for z in (1.35, 1.95):
                m.rod(at(0, z), at(1, z), .045, IRONGREEN, 5)
            for k in range(1, 6):
                m.rod(at(k / 6, 1.35), at(k / 6, 1.95), .025, IRONGREEN, 4)
        m.rod(at(0, 3.85), at(1, 3.85), .08, CREAM, 5)
        for k in range(1, 5):
            m.ball(*at(k / 5, 3.72 - .1 * sin(k / 5 * pi)), .06, LAMPGLOW, 6, 4)
    m.surface([ring(4.1, 3.95), ring(2.4, 5.0), ring(.75, 5.6)], TEAL)
    m.surface([ring(.6, 5.55), ring(.6, 6.1)], CREAM)
    m.surface([ring(.9, 6.1), ring(.05, 7.0)], TEAL)
    m.ball(0, 0, 7.05, .14, GOLD, 8, 5)
    for k in range(4):
        m.box(0, 3.6 + k * .32, (.82 - k * .22) / 2, 2.2, .36, .82 - k * .22, STONE)
    return p.done()


def row_house(c):
    """Fairhaven. The brass seven beside the door is June's."""
    p = Piece("A28_FairhavenRowHouse", c); m = p.m
    front(p, BRICK, w=6, d=7, h=9.2, quoin=False)
    y = 3.5
    m.box(0, y + .04, 1.2, 6.1, .16, .2, CREAM)
    for k in range(6):
        h = .2 + k * .2
        m.box(-1.6, y + 1.75 - k * .3, h / 2, 1.7, .34, h, STONE)
    for s in (-1, 1):
        x = -1.6 + s * .8
        m.rod((x, y + 1.85, .1), (x, y + 1.85, 1.15), .05, INK, 6)
        m.ball(x, y + 1.85, 1.2, .09, INK, 7, 4)
        m.rod((x, y + 1.85, 1.05), (x, y + .2, 2.15), .035, INK, 5)
        m.box(x, y + .25, 3.95, .16, .4, .4, CREAM)
    m.box(-1.6, y + .06, 2.55, 1.55, .2, 2.7, CREAM)
    m.box(-1.6, y + .13, 2.4, 1.15, .16, 2.3, TEAL)
    m.box(-1.6, y + .18, 3.72, 1.15, .1, .3, GLOW)
    for z in (1.75, 2.95):
        m.box(-1.6, y + .22, z, .8, .04, .6, CLAY)
    p.t.text("7", -1.6, y + .24, 2.35, .42, GOLD, depth=.06)
    m.ball(-1.15, y + .26, 2.2, .05, GOLD, 6, 4)
    m.box(-1.6, y + .5, 4.2, 2.0, .9, .16, CREAM)

    def bay(z, g):
        return [(1.4 - 1.35 - g, y, z), (1.4 - .8 - g, y + .85 + g, z), (1.4 + .8 + g, y + .85 + g, z), (1.4 + 1.35 + g, y, z)]
    m.surface([bay(0, 0), bay(8.0, 0)], BRICK)
    m.surface([bay(8.0, .15), bay(8.25, .15)], CREAM)
    for z in (2.6, 5.9):
        m.surface([bay(z - 1.2, .05), bay(z - 1.06, .05)], CREAM)
        m.surface([bay(z + 1.1, .05), bay(z + 1.25, .05)], CREAM)
        m.box(1.4, y + .86, z, 1.25, .1, 2.0, CREAM)
        m.box(1.4, y + .9, z, 1.05, .1, 1.8, GLASS)
        m.box(1.4, y + .95, z, 1.05, .06, .08, TEAK)
    window(m, -1.6, y, 6.3, 1.2, 1.9)
    cornice(m, 6, 7, 9.3)
    m.box(1.4, y + 1.0, 1.42, 1.4, .3, .22, TEAK)
    for x in (.95, 1.4, 1.85):
        m.ball(x, y + 1.02, 1.62, .17, MARIGOLD, 7, 4)
    m.box(-2.2, -1.5, 9.9, .7, 1.2, 1.3, CLAY)
    for k in (-.3, .3):
        m.cone(-2.2, -1.5 + k, 10.5, .15, .12, .4, SAND, n=8)
    return p.done()


# ---------------------------------------------------------------- everyday trade
def shop(c, key, words, wall, awn, sign, ink, w=8, dx=0.0, h=7.75, wood=TEAK, **kw):
    p = Piece(key, c)
    front(p, wall, w=w, h=h)
    shopfront(p, dx, w=w - .9, wood=wood)
    awning(p.m, -w / 2 + .4, w / 2 - .4, 2.62, 3.48, awn)
    signboard(p, words, w, 2.5, 4.0, sign, ink)
    uppers(p.m, 2.5, **kw)
    cornice(p.m, w, 5, h + .1)
    return p


def grocer(c):
    p = shop(c, "A28_Grocer", "FAIRHAVEN GROCER", SAND, OLIVE, OLIVE, CREAM, lit=(2,)); m = p.m
    for i, f in enumerate((RED, AMBER, LEAF)):
        m.box(-3.1 + i * .8, 3.15, .25, .66, .5, .5, CLAY)
        crate(m, -3.1 + i * .8, 3.2, .68, f)
    barrel(m, 1.6, 3.15)
    barrel(m, 2.3, 3.2)
    for x in (2.95, 3.3):
        m.lathe([(0, .15, .15, 3.15, x), (.42, .15, .15, 3.15, x), (.54, .08, .08, 3.15, x), (.62, .1, .1, 3.15, x)], CHROME, 8)
    for j, x in enumerate((-2.7, -2.1, -1.5, 1.5, 2.1, 2.7)):
        for k in range(3 - j % 2):
            m.lathe([(.86 + k * .26, .1, .1, 2.74, x), (1.08 + k * .26, .1, .1, 2.74, x)], (RED, GOLD, CREAM)[(k + j) % 3], 8)
    return p.done()


def bakery(c):
    p = shop(c, "A28_BakeryTeaRoom", "BAKERY & TEA ROOM", "b98a5a", BRICK, BRICK, CREAM, dx=2.1, lintel=TEAK); m = p.m
    for j, x in enumerate((-3.0, -2.2, -1.4, -.6, .2)):
        m.lathe([(.84, .2, .2, 2.78, x), (.98, .24, .24, 2.78, x), (1.06, .1, .1, 2.78, x)], (AMBER, CREAM)[j % 2], 10)
        m.oval(x, 2.76, 1.5, .24, .1, .12, AMBER, n=8)
    m.box(-1.4, 2.74, 1.36, 3.8, .16, .05, TEAK)
    m.rod((-3.95, 2.6, 5.3), (-3.95, 3.5, 5.3), .035, INK, 5)     # teapot trade sign
    m.oval(-3.95, 3.2, 4.92, .08, .28, .22, GOLD, n=8)
    m.rod((-3.95, 3.4, 4.92), (-3.95, 3.62, 5.1), .04, GOLD, 5)
    return p.done()


def florist(c):
    p = Piece("A28_Florist", c); m = p.m
    front(p, "6f8a5b", w=6, h=7.2)
    shopfront(p, 1.3, w=5.2)
    awning(m, -2.6, 2.6, 2.62, 3.48, MARIGOLD)
    signboard(p, "FLOWERS", 6, 2.5, 4.0, IRONGREEN, CREAM)
    for x in (-1.5, 1.5):
        window(m, x, 2.5, 5.75, 1.75, 1.8)
    cornice(m, 6, 5, 7.3)
    for x, y, col in ((-2.5, 3.1, MARIGOLD), (-1.9, 3.15, CREAM), (-1.3, 3.1, MARIGOLD), (-.7, 3.15, RED), (-2.2, 3.6, GOLD), (-1.5, 3.65, MARIGOLD)):
        m.lathe([(0, .16, .16, y, x), (.38, .22, .22, y, x)], STEEL, 8)
        for k in range(6):
            a = k * tau / 6
            m.rod((x, y, .35), (x + .16 * cos(a), y + .16 * sin(a), .7), .015, LEAF, 4)
            m.ball(x + .18 * cos(a), y + .18 * sin(a), .74, .09, col, 7, 4)
        m.ball(x, y, .82, .1, col, 7, 4)
    return p.done()


def drugstore(c):
    p = shop(c, "A28_DrugStore", "DRUGS • SODA", "8d6a7d", TEAL, IRONGREEN, GOLD, wood=IRONGREEN); m = p.m
    for x, col in ((-2.8, RED), (-1.6, OLIVE), (1.6, AMBER), (2.8, TEAL)):   # show globes
        m.lathe([(z, r, r * .7, 2.76, x) for z, r in ((.84, .12), (.95, .05), (1.1, .2), (1.35, .24), (1.6, .08), (1.75, .1), (1.85, .03))], col, 10)
    m.rod((-3.95, 2.6, 5.3), (-3.95, 3.5, 5.3), .035, INK, 5)                # mortar and pestle
    m.lathe([(4.6, .14, .14, 3.2, -3.95), (4.7, .1, .1, 3.2, -3.95), (5.05, .24, .24, 3.2, -3.95)], GOLD, 10)
    m.rod((-3.95, 3.2, 4.95), (-3.95, 3.42, 5.3), .035, GOLD, 5)
    return p.done()


def barber_tailor(c):
    p = Piece("A28_BarberTailor", c); m = p.m
    front(p, "5d6f86")
    m.box(0, 2.54, 1.72, 7.1, .14, 3.2, TEAK)
    for s, words in ((1, "BARBER"), (-1, "TAILOR")):
        door(m, s * .85, 2.56, 1.0, 2.3, CLAY, False)
        m.box(s * 2.5, 2.6, 1.7, 1.9, .14, 1.9, GLASS)
        m.box(s * 2.5, 2.62, .5, 1.9, .14, .5, CLAY)
        m.box(s * 2.5, 2.66, .76, 2.0, .3, .08, CREAM)
        m.box(s * 2.0, 2.64, 3.95, 3.7, .3, .8, NAVY if s > 0 else MOSS)
        p.t.text(words, s * 2.0, 2.81, 3.95, .52, CREAM, fit=3.1)
    for k in range(10):
        m.lathe([(1.2 + k * .12, .11, .11, 2.95, 3.72), (1.32 + k * .12, .11, .11, 2.95, 3.72)], (RED, CREAM, NAVY, CREAM)[k % 4], 10)
    m.ball(3.72, 2.95, 2.55, .15, LAMPGLOW, 8, 5)
    for z in (1.16, 2.42):
        m.box(3.72, 2.78, z, .24, .4, .07, GOLD)
    for x, col in ((-3.0, NAVY), (-2.1, MOSS)):            # suits on forms
        m.rod((x, 2.76, .8), (x, 2.76, 1.1), .03, INK, 5)
        m.lathe([(1.1, .17, .08, 2.76, x), (1.35, .15, .08, 2.76, x), (1.75, .23, .09, 2.76, x), (1.9, .06, .05, 2.76, x)], col, 10)
        m.box(x, 2.85, 1.66, .08, .04, .3, CREAM)
    uppers(m, 2.5, lintel=TEAK)
    cornice(m, 8, 5, 7.85)
    return p.done()


def garage(c):
    p = Piece("A28_MotorRowGarage", c); m = p.m
    front(p, STONE, w=10, d=7, h=4.9, quoin=False)
    y = 3.5
    m.box(-1.9, y + .03, 1.75, 4.2, .14, 3.4, NAVY)
    m.box(-1.9, y + .08, 1.65, 3.8, .12, 3.2, INK)
    for s in (-1, 1):
        m.box(-1.9 + s * 2.1, y + .9, 1.65, .12, 1.7, 3.1, TEAL)
        for z in (.5, 1.65, 2.8):
            m.box(-1.9 + s * 2.1, y + .9, z, .16, 1.6, .12, CREAM)
    m.box(2.9, y + .04, 1.7, 2.6, .16, 1.9, CREAM)
    m.box(2.9, y + .1, 1.7, 2.3, .14, 1.6, GLASS)
    for k in (-.4, .4):
        m.box(2.9 + k, y + .19, 1.7, .05, .05, 1.6, TEAK)
    signboard(p, "MOTOR ROW GARAGE", 10, y, 4.0, NAVY, CREAM, .8, .55)
    m.surface([[(-5.1, j, 4.9), (5.1, j, 4.9), (5.1, j, 5.3), (2.6, j, 5.3), (2.6, j, 6.1), (-2.6, j, 6.1), (-2.6, j, 5.3), (-5.1, j, 5.3)] for j in (y - .25, y + .12)], STONE)
    m.box(0, 0, 4.95, 10.2, 7.1, .16, INK)
    p.t.text("GASOLINE", 0, y + .15, 5.6, .6, RED)
    for k in range(4):
        m.lathe([(k * .22, .42, .42, y + .55, 4.5), (.2 + k * .22, .42, .42, y + .55, 4.5)], TIRE, 14)
    goosenecks(m, (-3.6, 3.6), y + .2, 4.75)
    return p.done()


BUILDERS = [bell_hotel, penny_post, avalon_record, union_station, customs, pier_kitchen, pier_seven, exchange, lyric,
            express_mail, signal_box, bandstand, row_house, grocer, bakery, florist, drugstore, barber_tailor, garage]


def build(coll):
    return {o.name: o for o in (f(coll) for f in BUILDERS)}


def main():
    coll = fresh("Avalon1928_Buildings")
    obs = build(coll)
    report(obs.values())
    export("Avalon1928_Buildings")
    paint([k for o in obs.values() for k in family(o)])
    rows = [["A28_BellHotel", "A28_PennyPost", "A28_AvalonRecord", "A28_LyricTheatre", "A28_Exchange"],
            ["A28_Grocer", "A28_BakeryTeaRoom", "A28_Florist", "A28_DrugStore", "A28_BarberTailor", "A28_MotorRowGarage"],
            ["A28_UnionStation", "A28_ExpressMail", "A28_SignalBox", "A28_Bandstand"],
            ["A28_FairhavenRowHouse", "A28_CustomsHouse", "A28_PierKitchen", "A28_PierSeven"]]
    obs["A28_PierSeven"].location.z = .5
    stage(sun=(-48, 0, 25))
    floor()
    gallery("1928_buildings", [[obs[n] for n in r] for r in rows])
    save("Avalon1928_Buildings")


if __name__ == "__main__":
    main()
