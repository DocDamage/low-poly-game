"""1928 Avalon street furniture and dressing.

Run: blender --background --factory-startup --python-exit-code 1 --python tools/blender/Avalon1928/build_avalon1928_street.py
"""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from avalon1928_kit import *
from build_avalon1928_buildings import clock, barrel, crate


def post(m, h, r=.07, col=IRONGREEN, x=0, y=0):
    """Fluted cast-iron post on a stepped base."""
    m.lathe([(0, r * 3, r * 3, y, x), (.12, r * 3, r * 3, y, x), (.16, r * 2.2, r * 2.2, y, x), (.6, r * 1.9, r * 1.9, y, x),
             (.68, r * 1.2, r * 1.2, y, x), (h, r * .85, r * .85, y, x)], col, 8)
    m.band(.7, r * 1.6, r * 1.6, .06, GOLD, y, x, 8)


def globe(m, x, y, z, r=.17):
    m.lathe([(z - r - .08, .1, .1, y, x), (z - r + .02, .07, .07, y, x)], IRONGREEN, 8)
    m.ball(x, y, z, r, LAMPGLOW, 10, 6)
    m.cone(x, y, z + r - .02, .05, .01, .1, GOLD, n=6)


def five_globe_lamp(p):
    m = p.m
    post(m, 3.5, .08)
    for k in range(4):
        a = k * pi / 2
        x, y = .5 * cos(a), .5 * sin(a)
        m.strand([(0, 0, 3.0, .035), (x * .6, y * .6, 2.92, .035), (x, y, 3.05, .035), (x, y, 3.2, .035)], IRONGREEN, 5)
        globe(m, x, y, 3.44, .16)
    globe(m, 0, 0, 3.82, .2)


def single_lamp(p):
    post(p.m, 3.0)
    globe(p.m, 0, 0, 3.3, .2)


def letter_box(p):
    m = p.m
    for x in (-.2, .2):
        for y in (-.16, .16):
            m.box(x, y, .16, .06, .06, .32, MAILGREEN)
    m.box(0, 0, .72, .52, .44, .85, MAILGREEN)
    m.surface([[(x, .22 * cos(t * pi / 8), 1.14 + .22 * sin(t * pi / 8)) for t in range(9)] for x in (-.26, .26)], MAILGREEN)
    m.box(0, .2, 1.2, .38, .1, .13, INK)
    m.box(0, .232, .74, .36, .02, .3, CREAM)
    p.t.text("U.S. MAIL", 0, .238, 1.04, .085, CREAM, depth=.02)
    p.t.text("PICKUP\n7 AM", 0, .245, .74, .08, INK, depth=.02)


def fire_alarm(p):
    m = p.m
    post(m, 1.25, .07, RED)
    m.box(0, 0, 1.5, .34, .24, .46, RED)
    m.gable(0, 0, 1.73, .4, .3, .16, RED)
    m.box(0, .125, 1.46, .2, .02, .24, CREAM)
    m.rod((0, .13, 1.4), (0, .17, 1.4), .03, GOLD, 6)
    p.t.text("FIRE", 0, .13, 1.66, .1, CREAM, depth=.02)
    m.ball(0, 0, 1.96, .08, SAFELIGHT, 8, 5)


def police_box(p):
    m = p.m
    post(m, 1.2, .07, NAVY)
    m.box(0, 0, 1.5, .42, .3, .62, NAVY)
    m.box(0, 0, 1.83, .5, .38, .07, NAVY)
    m.box(0, .155, 1.45, .3, .02, .38, "28517a")
    p.t.text("POLICE", 0, .16, 1.73, .1, CREAM, depth=.02)
    m.ball(.1, .18, 1.45, .025, GOLD, 6, 4)
    m.ball(0, 0, 1.95, .09, LAMPGLOW, 8, 5)


def hydrant(p):
    m = p.m
    m.lathe([(0, .2, .2), (.07, .2, .2), (.09, .13, .13), (.55, .12, .12), (.57, .17, .17), (.63, .17, .17), (.76, .1, .1), (.83, .04, .04)], RED, 10)
    for s in (-1, 1):
        m.disc(s * .17, 0, .42, .06, .12, GOLD, "x", 8)
    m.disc(0, .16, .38, .085, .12, GOLD, "y", 8)


def horse_trough(p):
    m = p.m
    m.box(0, 0, .3, 1.9, .7, .6, STONE)
    m.box(0, 0, .63, 2.0, .8, .1, STONE)
    m.box(0, 0, .67, 1.7, .5, .04, GLASS)
    m.box(0, -.42, .75, .5, .16, 1.5, STONE)
    m.surface([[(.25 * cos(t * pi / 6), y, 1.5 + .2 * sin(t * pi / 6)) for t in range(7)] for y in (-.5, -.34)], STONE)
    m.rod((0, -.34, 1.0), (0, -.14, .96), .035, GOLD, 6)
    p.t.text("1891", 0, -.33, 1.35, .15, INK, depth=.02)


def hitching_post(p):
    m = p.m
    m.lathe([(0, .13, .13), (.1, .13, .13), (.14, .06, .06), (1.0, .05, .05), (1.05, .09, .09)], INK, 8)
    m.oval(0, .04, 1.17, .075, .14, .12, INK, n=8)
    ring = [(0, .14 + .07 * cos(t * tau / 8), 1.07 + .07 * sin(t * tau / 8), .012) for t in range(9)]
    m.strand(ring, GOLD, 4)


def bench(p):
    m = p.m
    for s in (-1, 1):
        x = s * .82
        m.strand([(x, .28, 0, .035), (x, .24, .42, .035), (x, -.2, .4, .035), (x, -.34, .92, .035)], IRONGREEN, 5)
        m.strand([(x, -.2, .4, .035), (x, -.3, 0, .035)], IRONGREEN, 5)
        m.strand([(x, .24, .42, .025), (x, .26, .64, .03), (x, -.24, .64, .025)], IRONGREEN, 5)
    for k in range(4):
        m.box(0, .2 - k * .12, .46, 1.9, .1, .05, TEAK)
    for k in range(3):
        m.box(0, -.25 - k * .035, .6 + k * .14, 1.9, .045, .11, TEAK)


def newsstand(p):
    m = p.m
    m.box(0, -.1, .5, 2.3, .9, 1.0, IRONGREEN)
    for x in (-1.08, 1.08):
        for y in (-.5, .3):
            m.box(x, y, 1.6, .1, .1, 1.3, TEAK)
    m.box(0, -.52, 1.6, 2.2, .06, 1.3, CLAY)
    m.box(0, .05, 2.32, 2.7, 1.5, .1, INK, tilt_x=radians(-9))
    m.box(0, .42, 1.06, 2.4, .34, .06, TEAK)
    for k in range(5):
        m.box(-.9 + k * .45, .42, 1.13 + .02 * (k % 3), .34, .26, .1 + .04 * (k % 3), CREAM if k % 2 else CANVAS)
        for r in range(2):
            m.box(-.9 + k * .45, -.46, 1.38 + r * .42, .28, .03, .36, (RED, TEAL, AMBER, CREAM, NAVY)[(k + r * 2) % 5])
            m.box(-.9 + k * .45, -.44, 1.36 + r * .42, .16, .03, .16, (CREAM, GOLD)[r])
    m.box(0, .8, 2.06, 2.4, .06, .3, NAVY)
    p.t.text("AVALON RECORD", 0, .84, 2.06, .2, CREAM, fit=2.2)
    m.box(0, .37, .55, 1.5, .04, .6, CREAM)
    p.t.text("No. 7 RUNS\nONE HOUR LATE", 0, .4, .55, .2, INK, fit=1.35)


def poster_column(p):
    m = p.m
    m.lathe([(0, .62, .62), (.25, .62, .62), (.3, .5, .5), (2.4, .5, .5), (2.45, .66, .66), (2.6, .66, .66), (2.95, .3, .3), (3.1, .08, .08)], IRONGREEN, 12)
    m.ball(0, 0, 3.15, .09, GOLD, 8, 5)
    m.band(.5, .515, .515, 1.75, CANVAS, n=12)
    m.box(0, .5, 1.4, .58, .05, 1.1, RED)
    p.t.text("LYRIC\nTONIGHT", 0, .53, 1.6, .19, CREAM, fit=.5)
    m.disc(0, .53, 1.12, .16, .03, GOLD, n=10)
    m.box(-.5, 0, 1.4, .05, .58, 1.1, TEAL)
    p.t.text("CONCERT\nON THE\nGREEN", -.53, 0, 1.4, .18, CREAM, "-x", fit=.5)
    m.box(.5, 0, 1.4, .05, .58, 1.1, GOLD)
    p.t.text("EXCURSION\nBY RAIL\n$1", .53, 0, 1.4, .18, INK, "+x", fit=.5)


def stop_sign(p):
    """Black on yellow. Red and white came in 1954."""
    m = p.m
    m.rod((0, 0, 0), (0, 0, 2.3), .04, CREAM, 6)
    for r, y, c in ((.36, .05, INK), (.33, .07, STOPYELLOW)):
        m.surface([[(r * cos((t + .5) * tau / 8), y + d, 2.2 + r * sin((t + .5) * tau / 8)) for t in range(8)] for d in (-.02, .01)], c)
    p.t.text("STOP", 0, .09, 2.2, .24, INK, fit=.54, depth=.02)


def traffic_signal(p):
    """Four-way, three-color signal for the busiest corner."""
    m = p.m
    post(m, 2.6, .08, IRONGREEN)
    m.box(0, 0, 3.05, .36, .36, .95, IRONGREEN)
    m.cone(0, 0, 3.52, .3, .05, .22, IRONGREEN, n=8)
    m.ball(0, 0, 3.78, .06, GOLD, 6, 4)
    for a in range(4):
        c, s = cos(a * pi / 2), sin(a * pi / 2)
        stop = a % 2
        for z, col in ((3.35, SAFELIGHT if stop else "6e2a24"), (3.05, "8a6a2a"), (2.75, "2d4a3a" if stop else "4fbf7a")):
            m.disc(c * .19, s * .19, z, .105, .05, col, "x" if c * c > .5 else "y", 10)
            m.box(c * .25, s * .25, z + .11, .14 if c * c > .5 else .24, .24 if c * c > .5 else .14, .03, INK)


def street_sign(p, a="BELL ST", b="WATERFRONT"):
    m = p.m
    post(m, 2.6, .055)
    m.box(0, 0, 2.74, 1.15, .05, .24, NAVY)
    m.box(0, 0, 3.0, .05, 1.35, .24, NAVY)
    m.ball(0, 0, 3.2, .07, GOLD, 7, 4)
    for f, d in (("+y", .03), ("-y", -.03)):
        p.t.text(a, 0, d, 2.74, .16, CREAM, f, depth=.02)
    for f, d in (("+x", .03), ("-x", -.03)):
        p.t.text(b, d, 0, 3.0, .16, CREAM, f, depth=.02, fit=1.2)


def telegraph_pole(p):
    m = p.m
    m.lathe([(0, .16, .16), (8.2, .1, .1)], CLAY, 8)
    for z in (7.1, 7.75):
        m.box(0, .12, z, 2.2, .1, .12, TEAK)
        for k in (-3, -2, -1, 1, 2, 3):
            m.lathe([(z + .06, .03, .03, .12, k * .33), (z + .1, .05, .05, .12, k * .33), (z + .2, .04, .04, .12, k * .33)], "7fc0b0", 6)
        for s in (-1, 1):
            m.rod((s * .7, .12, z), (0, .1, z - .42), .025, INK, 4)


def tram_pole(p):
    """Bracket pole for the trolley wire. The bracket reaches along +Y."""
    m = p.m
    post(m, 6.2, .09)
    m.rod((0, 0, 5.6), (0, 3.4, 5.6), .04, IRONGREEN, 6)
    m.strand([(0, 0, 6.15, .025), (0, 1.5, 5.85, .025), (0, 3.0, 5.6, .025)], IRONGREEN, 5)
    m.strand([(0, .0, 4.9, .025), (0, .5, 5.05, .025), (0, .9, 5.58, .025)], IRONGREEN, 5)
    m.ball(0, 0, 6.28, .1, GOLD, 8, 5)
    m.rod((0, 3.2, 5.6), (0, 3.2, 5.42), .03, CREAM, 5)


def gas_pump(p):
    """Visible gravity pump: ten gallons in the glass, then down the hose."""
    m = p.m
    m.lathe([(0, .34, .34), (.1, .34, .34), (.14, .24, .24), (1.5, .2, .2), (1.56, .27, .27), (1.64, .27, .27)], RED, 12)
    m.lathe([(1.64, .2, .2), (2.1, .2, .2)], AMBER, 12)
    m.lathe([(2.1, .2, .2), (2.5, .2, .2)], ICE, 12)
    for k in range(4):
        a = (k + .5) * pi / 2
        m.rod((.23 * cos(a), .23 * sin(a), 1.6), (.23 * cos(a), .23 * sin(a), 2.55), .02, GOLD, 5)
    m.lathe([(2.5, .27, .27), (2.58, .27, .27), (2.66, .12, .12)], RED, 12)
    m.ball(0, 0, 2.88, .24, LAMPGLOW, 12, 7)
    p.t.text("7", 0, .25, 2.88, .28, RED)
    m.strand([(.2, .05, 1.5, .03), (.42, .12, 1.2, .03), (.4, .18, .6, .03), (.28, .2, .9, .03)], INK, 6)
    m.strand([(-.2, .02, .9, .025), (-.36, .05, 1.0, .025), (-.36, .3, 1.02, .025)], GOLD, 5)
    m.disc(0, .22, 1.15, .13, .04, CREAM, n=12)


def shoeshine(p):
    m = p.m
    m.box(0, -.2, .3, 1.1, 1.0, .6, CLAY)
    m.box(0, .42, .14, 1.1, .34, .28, CLAY)
    m.box(0, -.25, .85, .6, .6, .08, RED)
    m.box(0, -.52, 1.25, .6, .08, .8, RED)
    for s in (-1, 1):
        m.box(s * .34, -.22, 1.02, .07, .56, .07, TEAK)
        m.rod((s * .34, .02, .6), (s * .34, .02, 1.02), .03, TEAK, 5)
        m.rod((s * .16, .14, .6), (s * .16, .14, .76), .02, GOLD, 5)
        m.oval(s * .16, .18, .78, .05, .13, .02, GOLD, n=8, m=4)
    m.box(0, .605, .3, .9, .03, .22, CREAM)
    p.t.text("SHINE 5¢", 0, .625, .3, .15, INK, depth=.02)


def baggage_truck(p):
    m = p.m
    m.box(0, 0, .62, 1.2, 2.4, .1, TEAK)
    for y in (-1.2, 1.2):
        for x in (-.5, 0, .5):
            m.rod((x, y, .62), (x, y, 1.5), .03, CLAY, 5)
        m.rod((-.55, y, 1.5), (.55, y, 1.5), .035, CLAY, 5)
    for s in (-1, 1):
        for y in (-.75, .75):
            m.disc(s * .62, y, .3, .3, .07, INK, "x", 14)
            m.disc(s * .64, y, .3, .23, .07, RED, "x", 14)
            m.disc(s * .66, y, .3, .06, .08, GOLD, "x", 8)
    for x, y, z, w, d, h, c in ((-.1, -.6, .97, .9, .6, .6, CLAY), (.05, .15, .88, .7, .5, .42, NAVY), (-.05, .12, 1.22, .6, .42, .26, TEAK), (.0, .75, .95, .8, .5, .56, OLIVE)):
        m.box(x, y, z, w, d, h, c)
        for s in (-1, 1):
            m.box(x + s * w * .3, y, z, .05, d + .02, h + .02, GOLD if c != TEAK else INK)


def sandwich_board(p, words="TEA\n& CAKE\n10¢"):
    m = p.m
    for s in (-1, 1):
        m.box(0, s * .2, .55, .68, .05, 1.1, TEAK, tilt_x=radians(14) * s)
        m.box(0, s * .225, .58, .58, .04, .88, INK, tilt_x=radians(14) * s)
    p.t.text(words, 0, .28, .6, .14, CREAM, fit=.5, depth=.09)


def fruit_cart(p):
    m = p.m
    m.box(0, 0, .82, 1.9, 1.0, .12, TEAK)
    for i, f in enumerate((RED, AMBER, LEAF, MARIGOLD, "7c4363", GOLD)):
        crate(m, -.62 + (i % 3) * .62, .24 if i < 3 else -.26, 1.02, f, .58)
    for x in (-.9, .9):
        for y in (-.45, .45):
            m.rod((x, y, .85), (x, y, 2.2), .03, CLAY, 5)
    for k in range(6):
        m.box(-.85 + k * .34, 0, 2.28, .34, 1.4, .06, OLIVE if k % 2 else CREAM)
        m.box(-.85 + k * .34, .7, 2.18, .34, .04, .2, OLIVE if k % 2 else CREAM)
    for s in (-1, 1):
        m.disc(s * 1.02, -.1, .45, .45, .05, GOLD, "x", 16)
        m.disc(s * 1.03, -.1, .45, .36, .06, CLAY, "x", 16)
        for j in range(4):
            a = j * pi / 4
            m.rod((s * 1.07, -.1 - .4 * cos(a), .45 - .4 * sin(a)), (s * 1.07, -.1 + .4 * cos(a), .45 + .4 * sin(a)), .02, GOLD, 4)
        m.rod((s * .7, -.5, .8), (s * .7, -1.15, .95), .03, TEAK, 5)
        m.rod((s * .8, .4, 0), (s * .8, .4, .8), .035, TEAK, 5)


def waste_basket(p):
    m = p.m
    for k in range(14):
        a = k * tau / 14
        m.rod((.2 * cos(a), .2 * sin(a), .06), (.28 * cos(a), .28 * sin(a), .8), .014, IRONGREEN, 4)
    for z, r in ((.06, .21), (.45, .255), (.8, .29)):
        ring = [(r * cos(t * tau / 14), r * sin(t * tau / 14), z, .02) for t in range(15)]
        m.strand(ring, IRONGREEN, 4)
    m.ball(.05, .02, .55, .16, CREAM, 6, 4)
    m.ball(-.08, -.05, .5, .14, CANVAS, 6, 4)


def tree(p):
    m = p.m
    m.box(0, 0, .03, 1.5, 1.5, .06, INK)
    m.box(0, 0, .045, 1.3, 1.3, .06, CLAY)
    m.strand([(0, 0, 0, .16), (.04, .02, 1.4, .12), (0, 0, 2.9, .09)], CLAY, 7)
    m.strand([(.02, 0, 1.9, .07), (.5, .2, 2.9, .04)], CLAY, 5)
    for x, y, z, r, c in ((0, 0, 3.7, 1.15, OLIVE), (.65, .25, 3.2, .75, LEAF), (-.6, -.2, 3.25, .8, "557a3c"), (.1, -.3, 4.5, .75, LEAF)):
        m.oval(x, y, z, r, r, r * .85, c, n=8, m=5)
    for k in range(8):                                     # iron guard
        a = k * tau / 8
        m.rod((.32 * cos(a), .32 * sin(a), 0), (.32 * cos(a), .32 * sin(a), 1.3), .015, INK, 4)
    for z in (.5, 1.25):
        ring = [(.32 * cos(t * tau / 8), .32 * sin(t * tau / 8), z, .015) for t in range(9)]
        m.strand(ring, INK, 4)


def street_clock(p):
    m = p.m
    post(m, 3.2, .1)
    m.disc(0, 0, 3.75, .56, .3, IRONGREEN, n=20)
    clock(m, 0, .12, 3.75, .5, 1)
    clock(m, 0, -.12, 3.75, .5, -1)
    m.cone(0, 0, 4.28, .16, .02, .3, GOLD, n=8)


def dock_cargo(p):
    m = p.m
    for x, y, z, w, d, h in ((0, 0, .35, .9, .7, .7), (.1, .0, .98, .7, .6, .55), (.95, .1, .3, .8, .7, .6)):
        m.box(x, y, z, w, d, h, TEAK)
        for s in (-1, 1):
            m.box(x + s * (w / 2 - .05), y, z, .1, d + .03, h + .02, CLAY)
        m.box(x, y + d / 2 + .01, z, w, .03, .08, CLAY)
    barrel(m, -.95, .05)
    barrel(m, -.75, .7, r=.26, h=.7)
    for k in range(4):                                     # coiled rope
        ring = [(.5 + (.3 - k * .02) * cos(t * tau / 12), .85 + (.3 - k * .02) * sin(t * tau / 12), .05 + k * .07, .04) for t in range(13)]
        m.strand(ring, CANVAS, 5)


def campaign_board(p):
    """Railway notice, 7 July 1928."""
    m = p.m
    for s in (-1, 1):
        m.box(s * .85, 0, 1.1, .1, .1, 2.2, TEAK)
    m.box(0, 0, 1.6, 1.8, .08, 1.0, NAVY)
    m.gable(0, 0, 2.15, .3, .3, .01, TEAK)
    m.box(0, 0, 2.2, 2.0, .28, .07, TEAK)
    m.box(-.45, .05, 1.6, .7, .03, .82, CREAM)
    m.box(.45, .05, 1.6, .7, .03, .82, CANVAS)
    p.t.text("TRAIN\nNo. 7\nDELAYED", -.45, .07, 1.6, .18, RED, fit=.6, depth=.02)
    p.t.text("HIGH\nWATER\nWARNING", .45, .07, 1.6, .18, INK, fit=.6, depth=.02)


def iron_railing(p):
    m = p.m
    for z in (.18, .92):
        m.box(0, 0, z, 2.0, .05, .05, IRONGREEN)
    for k in range(9):
        m.rod((-1 + k * .25, 0, 0), (-1 + k * .25, 0, 1.0), .018 if k % 8 else .04, IRONGREEN, 5)
        m.cone(-1 + k * .25, 0, 1.0, .035, .004, .1, GOLD if k % 8 == 0 else IRONGREEN, n=5)


ITEMS = {
    "A28_Lamp_FiveGlobe": five_globe_lamp, "A28_Lamp_Single": single_lamp, "A28_StreetClock": street_clock,
    "A28_TrafficSignal": traffic_signal, "A28_StopSign": stop_sign, "A28_StreetSign": street_sign,
    "A28_TelegraphPole": telegraph_pole, "A28_TramPole": tram_pole, "A28_StreetTree": tree,
    "A28_LetterBox": letter_box, "A28_FireAlarm": fire_alarm, "A28_PoliceBox": police_box, "A28_Hydrant": hydrant,
    "A28_HorseTrough": horse_trough, "A28_HitchingPost": hitching_post, "A28_Bench": bench, "A28_WasteBasket": waste_basket,
    "A28_GasPump": gas_pump, "A28_IronRailing": iron_railing, "A28_SandwichBoard": sandwich_board,
    "A28_Newsstand": newsstand, "A28_PosterColumn": poster_column, "A28_ShoeshineStand": shoeshine,
    "A28_BaggageTruck": baggage_truck, "A28_FruitCart": fruit_cart, "A28_DockCargo": dock_cargo, "A28_RailwayNotice": campaign_board,
}


def build(coll):
    out = {}
    for name, fn in ITEMS.items():
        p = Piece(name, coll)
        fn(p)
        out[name] = p.done()
    return out


def main():
    coll = fresh("Avalon1928_StreetFurniture")
    obs = build(coll)
    report(obs.values())
    export("Avalon1928_StreetFurniture")
    paint([k for o in obs.values() for k in family(o)])
    ids = list(ITEMS)
    stage(sun=(-48, 0, 25))
    floor()
    gallery("1928_street", [[obs[n] for n in ids[a:b]] for a, b in ((0, 9), (9, 20), (20, 27))], gap=.7, eye=(4, 46, 9), z=(4.1, 1.5, 1.5), lens=55, spacing=40, size=(1800, 1040))
    save("Avalon1928_StreetFurniture")


if __name__ == "__main__":
    main()
