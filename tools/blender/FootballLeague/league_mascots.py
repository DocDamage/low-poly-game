"""The 22 club mascots. Heads, hands, feet and back pieces are sculpted per species on the resident rig."""
from league_kit import *


def eyes(m, x=.13, y=.255, z=.3, iris="5684b5", k=1.0, brow=None, mood=.02, white=None):
    for s in (-1, 1):
        if white:
            m.oval(s * x, y - .02, z, .085 * k, .035, .105 * k, white, n=12, m=6)
        m.oval(s * x, y, z, .06 * k, .032, .084 * k, INK, tilt_y=s * .05, n=12, m=7)
        m.oval(s * x, y + .027, z - .005, .042 * k, .011, .06 * k, iris, n=12)
        m.oval(s * x, y + .034, z + .002, .026 * k, .008, .042 * k, INK)
        m.oval(s * x - .015, y + .042, z + .03, .016 * k, .005, .018 * k, "fffaf2", n=8)
        if brow:
            m.strand([(s * (x - .075), y + .015, z + .085 * k - mood, .015), (s * x, y + .01, z + .108 * k, .02), (s * (x + .08), y - .04, z + .09 * k, .013)], brow, 6)


def grin(m, w, y, z, sag=.03, r=.012, teeth=True, curve=.04):
    m.strand([(w * t, y - curve * t * t, z + sag * t * t, r) for t in (-1, -.5, 0, .5, 1)], INK, 6)
    if teeth:
        for t in (-.35, .35):
            m.box(w * t, y - curve * t * t + .004, z - .014 + sag * t * t, .04, .016, .034, "fff8e4")


def ear(m, s, x, y, z, w, h, col, inner=None, lean=.35, tip=None):
    def blade(levels, k0, dy, depth, c):
        m.surface([[(s * (x + dx * w * k0 * k + lean * h * t), y + dy * k + d * depth * k, z + h * t) for dx, d in ((-1, 0), (0, 1), (1, 0), (0, -1))] for t, k in levels], c)
    blade(((0, 1), (.6, .62), (1, .06)), 1, 0, .05, col)
    if inner:
        blade(((.08, 1), (.75, .4)), .6, .035, .028, inner)
    if tip:
        blade(((.66, .6), (1.02, .08)), 1, 0, .054, tip)


def skull(m, col, rx=.33, ry=.285, rz=.285, z=.295, y=-.01):
    m.oval(0, y, z, rx, ry, rz, col, n=18, m=10)


def h_owl(m, f):
    skull(m, f["fur"])
    for s in (-1, 1):
        m.oval(s * .135, .19, .31, .16, .09, .175, f["pale"], n=14, m=7)
        ear(m, s, .17, .02, .49, .075, .24, f["fur"], f["pale"], .55)
        m.strand([(s * .03, .3, .41, .02), (s * .15, .27, .475, .03), (s * .3, .14, .56, .012)], f["dark"], 6)
    eyes(m, .135, .27, .31, "f2c14e", 1.25)
    m.cone(0, .3, .27, .05, .006, .13, "f2a93b", tilt_x=radians(200), n=6)


def h_lobster(m, f):
    m.oval(0, 0, .3, .31, .27, .31, f["fur"], n=16, m=10)
    for z, r in ((.1, .285), (.46, .28)):
        m.lathe([(z, r, r * .87), (z + .03, r, r * .87)], f["dark"], 18)
    m.cone(0, .18, .5, .07, .005, .24, f["fur"], tilt_x=radians(-40), n=6)
    for s in (-1, 1):
        m.rod((s * .13, .12, .48), (s * .17, .19, .63), .04, f["fur"], 8)
        m.ball(s * .17, .21, .67, .085, "fffaf2", 12, 7)
        m.ball(s * .165, .268, .672, .046, "2f6f8a", 10, 6)
        m.ball(s * .163, .292, .676, .028, INK, 8, 5)
        m.strand([(s * .06, .22, .52, .016), (s * .28, .3, .78, .012), (s * .6, .02, .9, .008), (s * .75, -.3, .78, .004)], f["dark"], 5)
        for k in range(3):
            m.strand([(s * (.04 + k * .045), .25, .14, .018), (s * (.05 + k * .06), .3, .04, .014), (s * (.03 + k * .05), .27, -.03, .006)], f["dark"], 5)
        m.oval(s * .2, .2, .28, .05, .02, .03, "f08a78", n=8)
    grin(m, .13, .285, .25)


def h_fox(m, f):
    skull(m, f["fur"])
    for s in (-1, 1):
        m.oval(s * .2, .13, .185, .16, .14, .12, f["pale"], tilt_y=.5 * s, n=10, m=6)
        m.cone(s * .27, .05, .2, .09, .004, .17, f["pale"], tilt_y=radians(-112) * s, n=5)
        ear(m, s, .2, 0, .46, .12, .3, f["fur"], "4a2b24", .18, f["dark"])
    m.oval(0, .28, .2, .11, .17, .085, f["fur"], tilt_x=.1, n=10, m=6)
    m.oval(0, .29, .165, .1, .15, .06, f["pale"], n=10, m=5)
    m.ball(0, .44, .225, .042, INK, 8, 5)
    eyes(m, .135, .24, .32, "c9912d", 1, f["dark"], .035)
    grin(m, .07, .4, .14, .02, .008, False)


def h_moose(m, f):
    m.oval(0, -.02, .35, .26, .25, .25, f["fur"], n=16, m=9)
    m.oval(0, .22, .17, .2, .2, .165, f["pale"], n=14, m=8)
    for s in (-1, 1):
        m.oval(s * .075, .4, .22, .03, .02, .026, INK, n=7, m=4)
        m.oval(s * .3, -.02, .4, .12, .04, .055, f["fur"], tilt_y=.35 * s, n=8)
        m.strand([(s * .14, -.02, .56, .04), (s * .3, -.04, .68, .036), (s * .42, -.04, .72, .03)], f["horn"], 7)
        m.surface([[(s * x, y, z) for x, z in ((.36, .68), (.5, .62), (.68, .68), (.78, .82), (.7, .86), (.72, 1.02), (.6, .9), (.56, 1.08), (.47, .9), (.38, .98), (.36, .8))] for y in (-.065, -.015)], f["horn"])
    grin(m, .13, .41, .115, .03, .012)
    eyes(m, .1, .2, .4, "75564b", .88, f["dark"], 0)
    m.oval(0, .12, .005, .05, .045, .1, f["dark"], n=7)


def h_hammer(m, f):
    m.oval(0, 0, .25, .27, .27, .25, f["fur"], n=16, m=9)
    m.oval(0, .07, .41, .57, .17, .105, f["fur"], n=20, m=8)
    m.oval(0, .12, .17, .22, .18, .15, f["pale"], n=14, m=7)
    for s in (-1, 1):
        m.oval(s * .5, .12, .41, .1, .1, .12, f["fur"], n=10, m=6)
        m.ball(s * .5, .185, .42, .078, "fffaf2", 12, 7)
        m.ball(s * .495, .238, .42, .046, "e0a52e", 10, 6)
        m.ball(s * .492, .262, .423, .027, INK, 8, 5)
        m.strand([(s * .4, .235, .5, .016), (s * .57, .2, .54, .016)], f["dark"], 6)
        for k in range(3):
            m.box(s * .252, .05 - k * .06, .22, .03, .022, .08, f["dark"])
        m.oval(s * .09, .235, .43, .02, .012, .012, f["dark"], n=6, m=4)
    m.strand([(x, .296 - 1.1 * x * x, .2 + 1.2 * x * x, .034) for x in (-.17, -.085, 0, .085, .17)], "7d2030", 6)
    for k in range(6):
        x = (k - 2.5) * .056
        m.cone(x, .325 - 1.1 * x * x, .225 + 1.2 * x * x, .024, .003, .05, "fff8e4", tilt_x=pi, n=4)


def h_frog(m, f):
    m.oval(0, 0, .25, .37, .28, .225, f["fur"], n=18, m=9)
    m.oval(0, .08, .12, .31, .225, .13, f["pale"], n=16, m=7)
    for s in (-1, 1):
        m.ball(s * .19, .06, .47, .135, f["fur"], 12, 7)
        m.ball(s * .19, .13, .48, .1, "fffaf2", 12, 7)
        m.oval(s * .187, .222, .48, .05, .02, .06, f["iris"], n=10)
        m.oval(s * .187, .236, .48, .042, .012, .02, INK, n=10)
        m.oval(s * .27, .16, .27, .045, .02, .03, "e58a5a", n=8)
        m.oval(s * .045, .28, .3, .012, .012, .01, f["dark"], n=6, m=4)
        for x, y, z in ((.3, -.1, .33), (.12, -.2, .4), (.3, -.17, .2)):
            m.ball(s * x, y, z, .04, f["dark"], 7, 4)
    m.strand([(x, .283 - .95 * x * x, .2 + .55 * x * x, .015) for x in (-.27, -.18, -.09, 0, .09, .18, .27)], f["dark"], 6)
    m.oval(.07, .3, .165, .05, .035, .06, "d9536b", n=8)


def h_rhino(m, f):
    m.oval(0, -.02, .33, .29, .27, .26, f["fur"], n=16, m=9)
    m.oval(0, .2, .17, .215, .22, .16, f["pale"], n=14, m=7)
    m.strand([(0, .34, .28, .085), (0, .42, .42, .06), (0, .43, .56, .032), (0, .38, .68, .006)], "efe6d2", 8)
    m.strand([(0, .2, .42, .05), (0, .26, .52, .028), (0, .26, .6, .005)], "efe6d2", 7)
    for s in (-1, 1):
        m.oval(s * .1, .38, .2, .028, .02, .02, INK, n=7, m=4)
        m.oval(s * .23, -.06, .58, .055, .04, .11, f["fur"], tilt_y=-.4 * s, n=8)
        m.oval(s * .235, -.02, .585, .03, .015, .075, "c98f8a", tilt_y=-.4 * s, n=7)
    m.lathe([(.06, .2, .17), (.09, .21, .18)], f["dark"], 14)
    eyes(m, .165, .2, .37, "8a5a2c", .85, f["dark"], .05)
    grin(m, .13, .405, .1, .025)


def h_turtle(m, f):
    skull(m, f["fur"], .28, .27, .27)
    m.oval(0, .2, .2, .18, .15, .13, f["pale"], n=12, m=6)
    m.cone(0, .335, .23, .06, .008, .1, f["horn"], tilt_x=radians(190), n=6)
    for s in (-1, 1):
        m.strand([(0, .345, .165, .012), (s * .1, .3, .16, .012), (s * .19, .2, .19, .01)], f["dark"], 6)
        for x, y, z in ((.2, .02, .48), (.26, -.06, .33), (.1, -.1, .56)):
            m.oval(s * x, y, z, .05, .05, .035, f["dark"], n=6, m=4)
    eyes(m, .13, .225, .34, "d08a2c", .95, f["dark"], .05)
    for k in range(3):
        m.cone(0, .02 - k * .1, .55 - k * .04, .035, .004, .08, f["horn"], tilt_x=radians(30 + 15 * k), n=5)


def h_goat(m, f):
    m.oval(0, -.01, .33, .26, .25, .25, f["fur"], n=16, m=9)
    m.oval(0, .2, .18, .15, .19, .15, f["pale"], n=12, m=7)
    for s in (-1, 1):                                         # horns curl back, down and forward again
        m.strand([(s * (.14 + .024 * k), -.08 + (.17 - .009 * k) * cos(radians(60 + 42 * k)), .44 + (.17 - .009 * k) * sin(radians(60 + 42 * k)), .062 - .0055 * k) for k in range(9)], f["horn"], 8)
        m.oval(s * .31, .02, .3, .12, .035, .05, f["fur"], tilt_y=.45 * s, n=8)
        m.oval(s * .045, .375, .22, .016, .012, .016, INK, n=6, m=4)
    m.oval(0, .375, .25, .05, .02, .025, "d99a94", n=8)
    grin(m, .09, .37, .14, .02, .01, False)
    m.strand([(0, .2, .06, .06), (0, .24, -.04, .05), (0, .26, -.15, .008)], f["pale"], 7)
    for k in range(5):
        m.oval((k - 2) * .055, .17, .53 - .03 * abs(k - 2), .04, .05, .07, f["pale"], n=7, m=4)
    eyes(m, .12, .205, .37, "c9a227", .9, "8d8371", -.01)


def h_wolf(m, f):
    skull(m, f["fur"], .31, .27, .275)
    for s in (-1, 1):
        for k in range(3):
            m.cone(s * (.2 + .02 * k), .07 - .05 * k, .24 - .07 * k, .085, .004, .19, f["pale"] if k % 2 == 0 else f["fur"], tilt_y=radians(-105 - 12 * k) * s, n=5)
        ear(m, s, .17, -.02, .48, .1, .27, f["fur"], f["dark"], .15)
        m.oval(s * .13, .17, .42, .09, .07, .05, f["pale"], tilt_y=-.2 * s, n=8)
        m.cone(s * .065, .37, .145, .016, .002, .05, "fff8e4", tilt_x=pi, n=4)
    m.oval(0, .25, .19, .13, .19, .095, f["pale"], n=12, m=6)
    m.oval(0, .24, .255, .075, .17, .05, f["dark"], n=10, m=5)
    m.ball(0, .425, .25, .046, INK, 8, 5)
    grin(m, .1, .395, .145, .03, .01, False)
    eyes(m, .13, .235, .34, "f0c43c", .95, f["dark"], .05)


def h_raccoon(m, f):
    skull(m, f["fur"])
    for s in (-1, 1):
        m.oval(s * .16, .2, .29, .16, .08, .105, f["dark"], tilt_y=.35 * s, n=12, m=6)
        m.strand([(s * .04, .27, .41, .022), (s * .16, .245, .44, .026), (s * .3, .1, .4, .02)], f["pale"], 6)
        m.oval(s * .22, .14, .15, .12, .09, .06, f["pale"], tilt_y=.4 * s, n=9, m=5)
        m.oval(s * .22, -.02, .54, .09, .05, .1, f["fur"], n=9)
        m.oval(s * .22, .02, .54, .055, .025, .065, f["dark"], n=8)
    m.oval(0, .26, .18, .115, .13, .08, f["pale"], n=12, m=6)
    m.oval(0, .25, .25, .04, .12, .03, f["dark"], n=8)
    m.ball(0, .385, .215, .042, INK, 8, 5)
    grin(m, .09, .365, .14, .03, .009, True, .03)
    eyes(m, .14, .265, .3, "6fae3c", .92)


def h_rooster(m, f):
    skull(m, f["fur"], .28, .25, .28)
    for k, (y, z, r) in enumerate(((.18, .57, .075), (.07, .65, .1), (-.06, .64, .095), (-.17, .56, .075))):
        m.oval(0, y, z, .035, r * .75, r * 1.25, "d3302a", tilt_x=.1 + .15 * k, n=9, m=6)
    m.cone(0, .22, .24, .085, .006, .22, "f2a33a", tilt_x=radians(-95), n=7)
    for s in (-1, 1):
        m.oval(s * .05, .25, .1, .04, .035, .09, "d3302a", n=8)
        m.oval(s * .25, .06, .22, .03, .05, .06, WHITE, n=8)
        for k in range(4):
            m.cone(s * (.1 + .05 * k), .12 - .08 * k, .1, .06, .004, .15, f["pale"], tilt_y=radians(-160) * s, n=5)
    eyes(m, .125, .205, .34, "d9782a", 1, f["dark"], .05)


def h_bee(m, f):
    skull(m, f["fur"], .31, .27, .28)
    m.lathe([(.46, .262, .232), (.52, .2, .175)], f["dark"], 18)
    m.lathe([(.07, .23, .205), (.12, .268, .238)], f["dark"], 18)
    for s in (-1, 1):
        m.strand([(s * .09, .04, .55, .015), (s * .15, .1, .7, .013), (s * .24, .2, .76, .012)], f["dark"], 6)
        m.ball(s * .25, .21, .77, .045, f["dark"], 8, 5)
        m.oval(s * .22, .19, .2, .05, .02, .03, "ee8f5f", n=8)
    eyes(m, .135, .245, .32, "4a3a8a", 1.2, f["dark"], .045)
    grin(m, .1, .285, .18)


def h_pigeon(m, f):
    skull(m, f["fur"], .27, .25, .26, .32)
    m.lathe([(-.02, .16, .15), (.04, .22, .2), (.1, .23, .21)], "3fa98f", 16)
    m.lathe([(.1, .235, .215), (.16, .25, .23)], "7a4fa3", 16)
    m.cone(0, .22, .27, .055, .008, .19, "4a4038", tilt_x=radians(-105), n=6)
    for s in (-1, 1):
        m.oval(s * .03, .27, .315, .035, .045, .03, "fffaf2", n=8)
    eyes(m, .13, .205, .355, "ee6c22", 1, None, 0, "c9d2de")
    m.oval(0, 0, .51, .3, .29, .085, "6b4a34", n=16, m=6)       # newsboy cap
    m.oval(0, .25, .47, .19, .11, .02, "5a3c29", n=12, m=4)
    m.ball(0, 0, .595, .03, "5a3c29", 6, 4)


def h_robot(m, f):
    m.cbox(0, 0, .3, .58, .48, .48, f["fur"], .07)
    m.cbox(0, .225, .31, .46, .06, .3, "1c2029", .04)
    for s in (-1, 1):
        m.cbox(s * .11, .262, .35, .11, .02, .13, "7ff0ff", .03)
        m.disc(s * .31, 0, .3, .1, .08, f["dark"], "x", 10)
        m.disc(s * .36, 0, .3, .055, .05, f["pale"], "x", 8)
        m.strand([(s * .05, .262, .455, .014), (s * .18, .262, .435, .014)], f["pale"], 5)
        for z in (.1, .5):
            m.ball(s * .22, .24, z, .02, f["dark"], 6, 4)
    for k in range(6):
        m.box((k - 2.5) * .05, .262, .22, .034, .02, .045 if k in (0, 5) else .03, "7ff0ff")
    m.cbox(0, 0, .58, .2, .2, .08, f["dark"], .03)
    m.rod((0, 0, .6), (0, 0, .78), .014, f["dark"], 6)
    m.ball(0, 0, .8, .05, f["pale"], 8, 5)


def h_dragon(m, f):
    skull(m, f["fur"], .29, .27, .27)
    m.oval(0, .26, .19, .17, .2, .105, f["fur"], n=12, m=7)
    m.oval(0, .25, .13, .15, .18, .07, f["pale"], n=12, m=5)
    for s in (-1, 1):
        m.ball(s * .075, .42, .255, .038, f["fur"], 8, 5)
        m.oval(s * .078, .452, .262, .015, .01, .012, INK, n=6, m=4)
        m.strand([(s * .15, -.04, .5, .05), (s * .23, -.14, .66, .038), (s * .22, -.2, .82, .006)], f["horn"], 7)
        m.surface([[(s * x, y, z) for x, z in ((.24, .4), (.48, .52), (.4, .36), (.46, .24), (.25, .2))] for y in (-.05, -.02)], f["dark"])
        m.cone(s * .1, .41, .14, .02, .002, .06, "fff8e4", tilt_x=pi, n=4)
    for k in range(4):
        m.cone(0, .12 - k * .11, .555 - k * k * .02, .045, .004, .12, f["dark"], tilt_x=radians(5 + 20 * k), n=4)
    eyes(m, .13, .225, .36, "f0c43c", 1, f["dark"], .05)
    grin(m, .12, .42, .14, .03, .01, False)


def h_cactus(m, f):
    n = 16
    m.surface([[((r + .022 * (-1) ** j) * cos(j * tau / n), (r + .022 * (-1) ** j) * .88 * sin(j * tau / n), z) for j in range(n)]
               for z, r in ((0, .2), (.06, .27), (.45, .28), (.58, .22), (.66, .08))], f["fur"])
    for s in (-1, 1):
        z = .34 if s > 0 else .24
        m.strand([(s * .24, 0, z, .07), (s * .4, 0, z + .01, .075), (s * .44, 0, z + .12, .075), (s * .44, 0, z + .24, .06), (s * .44, 0, z + .28, .02)], f["fur"], 8)
    for k in range(18):
        a, z = k * 2.4, .1 + (k * .37 % 1) * .42
        if not 40 < degrees(a) % 360 < 140:
            m.cone(.29 * cos(a), .255 * sin(a), z, .01, .001, .05, "fff8e4", tilt_y=-radians(80) * cos(a), tilt_x=-radians(80) * sin(a), n=4)
    for k in range(6):
        a = k * tau / 6
        m.oval(.07 + .055 * cos(a), .055 * sin(a), .675, .038, .038, .022, "e25c8a", n=7, m=4)
    m.ball(.07, 0, .695, .03, "f2c14e", 7, 4)
    eyes(m, .11, .255, .33, "2f7d4f", .95, f["dark"], 0)
    for s in (-1, 1):                                         # droopy moustache
        m.strand([(0, .3, .205, .026), (s * .08, .3, .205, .032), (s * .16, .26, .15, .008)], "6b4a34", 6)
    grin(m, .06, .285, .145, .015, .009, False)


def h_cloud(m, f):
    for x, y, z, r in ((0, 0, .3, .27), (-.24, -.02, .24, .19), (.24, -.02, .24, .19), (-.16, -.03, .46, .18), (.15, -.02, .48, .2), (0, -.12, .4, .22), (0, .04, .14, .2)):
        m.ball(x, y, z, r, f["fur"] if z > .2 else f["pale"], 12, 7)
    for s in (-1, 1):
        m.surface([[(s * (.4 + u), y, .34 + v) for u, v in ((0, 0), (.1, .03), (.06, .13), (.17, .15), (.01, .38), (.04, .2), (-.06, .18))] for y in (-.03, .03)], "ffd23e")
        m.oval(s * .2, .19, .2, .05, .03, .03, "d98aa0", n=8)
    eyes(m, .115, .255, .33, "ffd23e", 1.05, f["dark"], .06)
    grin(m, .1, .275, .19, -.02, .012)


def h_light(m, f):
    for k in range(4):
        r = .27 - k * .022
        m.lathe([(k * .11, r, r), (k * .11 + .11, r - .022, r - .022)], (f["fur"], f["pale"])[k % 2], 18)
    m.lathe([(.44, .25, .25), (.475, .25, .25)], f["dark"], 18)
    for k in range(10):
        a = k * tau / 10
        m.rod((.235 * cos(a), .235 * sin(a), .47), (.235 * cos(a), .235 * sin(a), .55), .009, f["dark"], 4)
    m.strand([(.235 * cos(k * tau / 20), .235 * sin(k * tau / 20), .55, .011) for k in range(21)], f["dark"], 5)
    m.lathe([(.47, .15, .15), (.65, .15, .15)], "ffe89a", 10)
    for k in range(5):
        a = k * tau / 5 + .3
        m.rod((.155 * cos(a), .155 * sin(a), .47), (.155 * cos(a), .155 * sin(a), .65), .012, f["dark"], 4)
    m.lathe([(.65, .2, .2), (.68, .19, .19), (.8, .03, .03)], f["pale"], 12)
    m.ball(0, 0, .82, .03, "f2c14e", 7, 4)
    eyes(m, .1, .232, .285, "3a6fb0", .95, "3a2f2a", -.01)
    grin(m, .09, .268, .145, .02, .011, True, .03)
    m.oval(0, .255, .205, .035, .035, .03, "e9b08a", n=8)


def h_astro(m, f):
    m.oval(0, -.01, .31, .37, .33, .34, f["fur"], n=20, m=11)
    m.oval(0, .12, .32, .29, .24, .24, "f2b23c", n=18, m=9)
    m.oval(0, .145, .32, .262, .235, .212, "141a35", n=18, m=9)
    for s in (-1, 1):
        m.oval(s * .1, .36, .345, .045, .025, .07, "7ff0ff", n=10, m=6)
        m.disc(s * .36, -.02, .3, .1, .07, f["dark"], "x", 12)
        m.disc(s * .4, -.02, .3, .055, .04, f["pale"], "x", 8)
    m.strand([(x, .378 - .6 * x * x, .235 + 2.2 * x * x, .012) for x in (-.09, -.045, 0, .045, .09)], "7ff0ff", 5)
    m.lathe([(-.02, .24, .22), (.04, .25, .23)], f["dark"], 18)
    m.rod((.22, -.05, .56), (.3, -.08, .78), .012, f["dark"], 5)
    m.ball(.3, -.08, .8, .04, f["pale"], 8, 5)


def h_walrus(m, f):
    skull(m, f["fur"], .33, .28, .28)
    for s in (-1, 1):
        m.oval(s * .1, .25, .17, .13, .12, .1, f["pale"], n=12, m=6)
        m.strand([(s * .1, .31, .1, .04), (s * .115, .34, -.04, .032), (s * .1, .33, -.18, .005)], "fff8e4", 7)
        for k in range(3):
            for j in range(2):
                m.ball(s * (.06 + .05 * k), .365 - .012 * k * k, .15 + .05 * j, .009, f["dark"], 5, 3)
            m.strand([(s * .16, .33, .16 + .03 * k, .006), (s * .34, .28, .12 + .06 * k, .003)], "fff8e4", 4)
    m.oval(0, .35, .25, .055, .04, .038, INK, n=9)
    eyes(m, .14, .235, .34, "4b86a8", .9, f["dark"], -.01)


def h_octo(m, f):
    m.oval(0, -.04, .4, .34, .32, .34, f["fur"], n=20, m=11)
    m.oval(0, .03, .2, .28, .25, .17, f["fur"], n=16, m=7)
    for k in range(7):
        a = radians(-10 + k * 200 / 6)
        c, s = cos(a), sin(a)
        m.strand([(.2 * c, .16 * s, .14, .07), (.32 * c, .27 * s + .02, .02, .055), (.4 * c, .34 * s + .04, 0, .04), (.45 * c, .38 * s + .05, .08, .024), (.41 * c, .36 * s + .04, .13, .008)], f["fur"], 7)
        m.ball(.36 * c, .31 * s + .05, .05, .025, f["pale"], 6, 4)
    for x, z in ((-.2, .6), (.22, .55), (-.27, .45)):
        m.oval(x, .15, z, .045, .06, .045, f["dark"], n=7, m=4)
    eyes(m, .125, .275, .34, "f2c14e", 1.2, f["dark"], 0)
    grin(m, .07, .29, .195, .03, .012, False)
    m.lathe([(.69, .17, .17, -.06), (.73, .19, .19, -.06), (.74, .12, .12, -.06)], WHITE, 14)     # sailor cap
    m.lathe([(.73, .12, .12, -.06), (.79, .1, .1, -.06)], WHITE, 12)


# head builder, fur, pale, dark, extra colours, hands, feet, back pieces
LOOKS = {
    "Owls": (h_owl, "6a4a35", "e9d7b4", "3d2a22", {}, "wing", "bird", ["tailfan"]),
    "Lobsters": (h_lobster, "d8452f", "f0a27a", "8e2620", {}, "pincer", "boot", ["lobstertail"]),
    "Foxes": (h_fox, "dc6b28", "f7ead2", "3b2a26", {}, "paw", "paw", ["brush"]),
    "Moose": (h_moose, "6b452d", "a77a52", "3a251a", {"horn": "d9bd8a"}, "hoof", "hoof", ["stub"]),
    "Hammerheads": (h_hammer, "4f7f99", "dfeaec", "2c4c60", {}, "fin", "flipper", ["sharktail", "dorsal"]),
    "Bullfrogs": (h_frog, "5f9f3c", "d9dd8c", "2f5a2c", {"iris": "e0a52e"}, "web", "web", []),
    "Rhinos": (h_rhino, "858c97", "a8aeb8", "59606b", {}, "hoof", "hoof", ["cord"]),
    "Snappers": (h_turtle, "5f8f4e", "cfd08c", "38582f", {"horn": "d8b866"}, "claw", "claw", ["shell"]),
    "Billies": (h_goat, "ebe5d6", "fffaf0", "8d8371", {"horn": "a88a5c"}, "hoof", "hoof", ["stub"]),
    "Wolves": (h_wolf, "77818e", "dfe4e8", "434b57", {}, "paw", "paw", ["brush"]),
    "Raccoons": (h_raccoon, "8b8b92", "e6e2da", "26262c", {}, "paw", "paw", ["ringtail"]),
    "Roosters": (h_rooster, "f1e6cf", "d98a34", "8a3b22", {}, "wing", "bird", ["plumes"]),
    "Stingers": (h_bee, "f5c32a", "fff0b8", "26222a", {}, "mitt", "boot", ["beewings", "sting"]),
    "Pigeons": (h_pigeon, "8896ad", "c9d2de", "4d586c", {}, "wing", "bird", ["tailfan"]),
    "Ironworks": (h_robot, "b4bac3", "e06a1f", "4a505c", {}, "grip", "block", ["pack"]),
    "Dragons": (h_dragon, "2f9c8c", "f3d28a", "7a1f5c", {"horn": "f0e2c0"}, "claw", "claw", ["dragonwings", "dragontail"]),
    "Saguaros": (h_cactus, "4c9a58", "7fc07a", "2b5f39", {}, "mitt", "boot", []),
    "Thunderheads": (h_cloud, "8fa1ba", "c7d3e3", "3c4a63", {}, "mitt", "boot", ["bolttail"]),
    "Beacons": (h_light, WHITE, "cf3b34", "2b313d", {}, "mitt", "boot", []),
    "Moonshots": (h_astro, "eceef3", "ff6b3d", "6d7686", {}, "mitt", "block", ["lifepack"]),
    "Walruses": (h_walrus, "8a5f49", "c79a7c", "573a2d", {}, "fin", "flipper", ["sharktail"]),
    "Octopi": (h_octo, "c25a9e", "f2c3dc", "7c2f6b", {}, "curl", "web", ["tentacles"]),
}


def hand(m, kind, s, f):
    fur, pale, dark = f["fur"], f["pale"], f["dark"]
    if kind == "pincer":
        m.oval(0, 0, -.29, .085, .1, .1, fur, n=10, m=6)
        m.surface([[(x, y, z) for y, z in ((-.07, -.3), (.03, -.36), (.05, -.48), (.01, -.6), (-.1, -.52), (-.14, -.38))] for x in (-.05, .05)], fur)
        m.surface([[(x, y, z) for y, z in ((.05, -.3), (.13, -.36), (.14, -.46), (.06, -.56), (.07, -.44), (.03, -.36))] for x in (-.04, .04)], dark)
        return
    if kind in ("wing", "fin"):
        m.oval(0, 0, -.29, .06, .085, .11, fur, n=10, m=6)
        for k in range(4 if kind == "wing" else 1):
            m.oval(0, -.07 + .05 * k, -.36 - .03 * (k % 3), .022 if kind == "wing" else .035, .035 if kind == "wing" else .09, .11, dark if k % 2 else fur, tilt_x=.25 - .15 * k, n=8)
        m.oval(-s * .045, .055, -.27, .028, .034, .05, fur, n=8)
        return
    if kind == "curl":
        m.strand([(0, 0, -.2, .065), (0, .02, -.34, .055), (0, .1, -.43, .045), (0, .2, -.4, .034), (0, .2, -.3, .022), (0, .14, -.3, .01)], fur, 8)
        for k in range(3):
            m.ball(-s * .045, .05 + .05 * k, -.4 + .012 * k * k, .02, pale, 6, 4)
        return
    if kind == "grip":
        m.cbox(0, 0, -.27, .12, .13, .1, dark, .02)
        for y in (-.07, .07):
            m.cbox(0, y, -.37, .08, .04, .13, fur, .015)
        return
    col = {"paw": dark, "mitt": "fffaf0", "web": fur, "hoof": dark, "claw": fur}[kind]
    m.oval(0, 0, -.29, .074, .08, .095, col, n=12, m=7)
    m.oval(-s * .046, .055, -.27, .036, .042, .056, col, n=10, m=5)
    if kind == "paw":
        m.oval(-s * .05, 0, -.3, .035, .045, .05, pale, n=8)
    for k in range(3):
        if kind == "claw":
            m.cone(0, -.045 + k * .045, -.365, .018, .002, .07, "f0e2c0", tilt_x=pi, n=5)
        elif kind == "web":
            m.strand([(0, -.03 + k * .03, -.34, .016), (0, -.07 + k * .07, -.41, .014)], col, 5)
            m.ball(0, -.07 + k * .07, -.42, .028, pale, 7, 4)


def foot(m, kind, f, A):
    fur, pale, dark = f["fur"], f["pale"], f["dark"]
    if kind == "bird":
        for a in (-28, 0, 28):
            t = radians(a)
            m.strand([(0, 0, -.375, .05), (.15 * sin(t), .15 * cos(t), -.385, .042), (.25 * sin(t), .25 * cos(t), -.4, .02)], "f2a33a", 7)
        m.strand([(0, 0, -.375, .045), (0, -.11, -.4, .018)], "f2a33a", 6)
        m.oval(0, 0, -.35, .07, .075, .06, "f2a33a", n=10)
    elif kind == "hoof":
        for s in (-1, 1):
            m.oval(s * .045, .06, -.37, .058, .14, .062, dark, n=10, m=6)
        m.oval(0, 0, -.31, .1, .11, .06, fur, n=12)
    elif kind in ("flipper", "web"):
        toes = {"flipper": ((-.06, -.06), (.06, -.06), (.12, .22), (.06, .26), (0, .23), (-.06, .26), (-.12, .22)),
                "web": ((-.05, -.06), (.05, -.06), (.15, .2), (.07, .18), (0, .26), (-.07, .18), (-.15, .2))}[kind]
        m.surface([[(x, y, z) for x, y in toes] for z in (-.43, -.38)], fur)
        m.oval(0, 0, -.35, .085, .09, .065, fur, n=10)
    elif kind == "block":
        m.cbox(0, .06, -.365, .2, .34, .13, pale, .03)
        m.cbox(0, .06, -.415, .22, .36, .04, dark, .015)
    else:
        m.oval(0, .072, -.365, .106, .178, .068, {"paw": dark, "boot": DARK, "claw": fur}[kind], n=14, m=8)
        if kind == "boot":
            m.oval(0, .074, -.408, .11, .184, .022, A, n=14, m=5)
        for k in (-1, 0, 1):
            if kind == "claw":
                m.cone(k * .055, .21, -.4, .022, .002, .08, "f0e2c0", tilt_x=radians(-95), n=5)
            elif kind == "paw":
                m.ball(k * .055, .225, -.385, .035, pale, 7, 4)


def back(m, kind, f, P, S):
    """Tails, wings and shells, in hips space. Negative tilt_x swings the lower end backwards."""
    fur, pale, dark = f["fur"], f["pale"], f["dark"]
    if kind == "brush":
        m.strand([(0, -.14, 0, .04), (0, -.3, -.08, .07), (.05, -.46, .02, .11), (.1, -.52, .2, .1), (.12, -.5, .32, .07)], fur, 9)
        m.strand([(.12, -.505, .3, .082), (.13, -.46, .42, .05), (.13, -.42, .5, .005)], pale, 9)
    elif kind == "ringtail":
        path = [(0, -.14, 0), (0, -.28, -.07), (.04, -.42, -.02), (.08, -.5, .1), (.1, -.52, .23), (.1, -.5, .36), (.09, -.45, .46)]
        for k, (a, b) in enumerate(zip(path, path[1:])):
            m.strand([(*a, .05 + .009 * k), (*b, .055 + .009 * k)], dark if k % 2 else fur, 9)
    elif kind == "stub":
        m.oval(0, -.18, .02, .05, .07, .06, pale, n=8)
    elif kind == "cord":
        m.strand([(0, -.14, .02, .025), (0, -.25, -.08, .02), (0, -.3, -.24, .016)], fur, 6)
        m.ball(0, -.31, -.28, .04, dark, 7, 4)
    elif kind == "tailfan":
        for k in range(5):
            t = radians((k - 2) * 17)
            m.oval(.17 * sin(t), -.25, -.13 + .02 * abs(k - 2), .045, .025, .16, dark if k % 2 else fur, tilt_x=-.75, tilt_y=t, n=8)
    elif kind == "plumes":
        for k in range(6):
            x = (k - 2.5) * .05
            m.strand([(x * .4, -.14, 0, .035), (x, -.32, .2, .05), (x * 1.6, -.5, .28, .04), (x * 2, -.62, .12 + .04 * (k % 2), .008)], (dark, "234f3c", "d98a34")[k % 3], 6)
    elif kind == "lobstertail":
        for k in range(4):
            m.oval(0, -.17 - .055 * k, -.03 - .07 * k, .12 - .015 * k, .07, .055, dark if k % 2 else fur, tilt_x=-.65, n=10)
        for k in range(3):
            m.oval((k - 1) * .07, -.4, -.32, .045, .03, .09, fur, tilt_x=-.5, tilt_y=(k - 1) * .4, n=8)
    elif kind == "sharktail":
        m.strand([(0, -.13, 0, .08), (0, -.28, -.1, .055), (0, -.38, -.16, .03)], fur, 8)
        m.surface([[(x, y, z) for y, z in ((-.33, -.16), (-.5, .1), (-.42, -.14), (-.5, -.32))] for x in (-.018, .018)], fur)
    elif kind == "dorsal":
        m.surface([[(x, y, z) for y, z in ((-.15, .42), (-.15, .18), (-.4, .2))] for x in (-.025, .025)], fur)
    elif kind == "shell":
        m.oval(0, -.19, .2, .25, .13, .28, "8a6a35", n=14, m=8)
        for x, z in ((0, .2), (.12, .3), (-.12, .3), (.12, .1), (-.12, .1), (0, .38), (0, .02)):
            m.oval(x, -.29 + .9 * (x * x + (z - .2) ** 2), z, .055, .03, .055, "c98f3a", n=6, m=4)
    elif kind == "beewings":
        for s in (-1, 1):
            m.oval(s * .24, -.24, .42, .11, .014, .24, "cfe9ef", tilt_y=-.75 * s, n=10, m=6)
            m.oval(s * .2, -.23, .2, .08, .014, .16, "b5dbe6", tilt_y=-1.3 * s, n=10, m=6)
    elif kind == "sting":
        for k in range(3):
            m.oval(0, -.17 - .06 * k, -.04 - .04 * k, .13 - .03 * k, .06, .1 - .02 * k, dark if k % 2 else fur, tilt_x=-.6, n=10)
        m.cone(0, -.34, -.15, .035, .002, .14, DARK, tilt_x=radians(120), n=6)
    elif kind in ("pack", "lifepack"):
        m.cbox(0, -.23, .24, .3, .14, .34, fur, .04)
        for s in (-1, 1):
            m.lathe([(.04, .05, .05, -.32, s * .08), (.36, .05, .05, -.32, s * .08), (.4, .02, .02, -.32, s * .08)], pale if kind == "pack" else dark, 10)
        m.box(0, -.31, .36, .1, .02, .05, "7ff0ff")
    elif kind == "dragonwings":
        for s in (-1, 1):
            m.surface([[(s * x, y - .18 * (x > .3), z) for x, z in ((.06, .4), (.3, .68), (.62, .7), (.52, .5), (.56, .34), (.38, .34), (.34, .16), (.2, .24))] for y in (-.17, -.145)], S)
            m.strand([(s * .06, -.17, .4, .022), (s * .3, -.17, .68, .02), (s * .62, -.34, .7, .008)], fur, 6)
    elif kind == "dragontail":
        m.strand([(0, -.13, 0, .09), (0, -.3, -.16, .07), (.1, -.48, -.2, .05), (.22, -.56, -.08, .03)], fur, 8)
        m.cone(.22, -.56, -.1, .07, .004, .14, dark, n=4)
    elif kind == "bolttail":
        m.surface([[(x, y, z) for y, z in ((-.13, .06), (-.3, 0), (-.26, -.06), (-.46, -.12), (-.2, -.16), (-.24, -.08), (-.13, -.06))] for x in (-.025, .025)], "ffd23e")
    elif kind == "tentacles":
        for k in range(4):
            x = (k - 1.5) * .1
            m.strand([(x, -.13, 0, .045), (x * 1.6, -.28, -.16, .04), (x * 2.2, -.4, -.2, .03), (x * 2.6, -.46, -.08, .012)], fur, 7)
            m.ball(x * 1.8, -.335, -.2, .02, pale, 6, 4)


# right arm, left arm (x, y degrees; y changes sign once an arm is above the shoulder), then forearm bends
POSES = [dict(R=(160, -40), L=(160, 40)), dict(R=(150, -48), L=(20, -38), l=55), dict(R=(30, 34), L=(155, 34), r=60), dict(R=(48, 30), L=(48, -30), r=50, l=50),
         dict(R=(6, 46), L=(168, 30), r=75), dict(R=(75, 26), L=(12, -30), l=30), dict(R=(128, -58), L=(128, 58), r=35, l=35)]


def mascot(coll, team, i):
    key, (P, S, A) = team[0], team[4]
    build, fur, pale, dark, more, hands, feet, backs = LOOKS[key]
    f = dict(fur=fur, pale=pale, dark=dark, **more)
    pants = S if P == WHITE or i % 3 == 0 else WHITE
    tag, m, parts = f"FL_Mascot_{key}", M(), {}
    jersey(m, team, "mascot")
    m.lathe([(.47, .105, .098), (.575, .095, .09)], fur, 16)
    m.lathe([(-.065, .205, .145), (-.018, .22, .16), (.035, .216, .16)], pants, 22)
    m.band(-.032, .227, .169, .06, A, n=22)
    parts["Chest"] = m.build_mesh(tag + "_Chest", coll)
    build(m, f)
    parts["Head"] = m.build_mesh(tag + "_Head", coll)
    for s, L in ((1, "L"), (-1, "R")):
        sleeve(m, team, s, fur)
        parts["Arm_" + L] = m.build_mesh(f"{tag}_Arm_{L}", coll)
        m.lathe([(.015, .064, .068), (-.105, .068, .074), (-.23, .058, .064)], fur, 14)
        m.band(-.232, .064, .07, .036, A, n=14)
        hand(m, hands, s, f)
        parts["Hand_" + L] = m.build_mesh(f"{tag}_Hand_{L}", coll)
        m.lathe([(.025, .112, .13), (-.055, .116, .132), (-.23, .11, .12), (-.376, .098, .102)], pants, 18)
        for k, c in ((0, P if pants != P else S), (-.022, A)):
            m.strand([(s * .113, k, .05, .011), (s * .116, k, -.05, .011), (s * .104, k, -.365, .011)], c, 6)
        parts["Thigh_" + L] = m.build_mesh(f"{tag}_Thigh_{L}", coll)
        m.lathe([(.036, .098, .102), (-.075, .098, .1)], pants, 18)
        m.lathe([(-.068, .098, .098), (-.345, .09, .09)], P if P != WHITE else S, 18)
        m.band(-.105, .102, .1, .025, A, n=18)
        foot(m, feet, f, A)
        parts["Calf_" + L] = m.build_mesh(f"{tag}_Calf_{L}", coll)
    hips = fb.assemble_character(tag, parts, (0, 0), 0, coll, arm_x=.238)
    if backs:
        for b in backs:
            back(m, b, f, P, S)
        m.build_mesh(tag + "_Back", coll).parent = hips
    p = POSES[i % len(POSES)]
    for L in "RL":
        parts["Arm_" + L].rotation_euler = (radians(p[L][0]), radians(p[L][1]), 0)
        parts["Hand_" + L].rotation_euler = (radians(p.get(L.lower(), 10)), 0, 0)
    parts["Head"].rotation_euler.z = radians((i % 3 - 1) * 7)
    return hips
