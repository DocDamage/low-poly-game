"""Indoor Snow Mountain: a 26 m ski hill, board park, snowmobile oval and ice festival under one glazed roof.

An alpine lodge in the story-mode style opens onto the snow. The chairlift, courses and carving are played in
StoryAttractions/demo.
Run: blender --background --factory-startup --python-exit-code 1 --python build_snow_mountain.py [-- none | view names]
"""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from story_fair import *

W = World("SnowMountain", Path(__file__).resolve().parent)
L, LR, H, HR, S = "Lodge", "Lodge_Roof", "Hall_Walls", "Hall_Roof", "Snowfield"
SNOW, SNOW2, ICE, ICEC, PINE = "e8eff3", "d5e2ea", "s:b5dcea", "c:bfe6f2", "2f5d4a"
TOP, X1, Y0, Y1 = 26.0, 45.0, -30.0, 130.0
win = lambda at, w=2.0, z0=1.0, z1=3.2, **k: dict(at=at, w=w, z0=z0, z1=z1, kind="win", **k)
FUR = dict(Cut=8, Outer=7)                                # knitted hat and fleece collar


def base(y):
    t = min(1, max(0, (y - 20) / 90))
    return TOP * (t - .55 * sin(tau * t) / tau)


def ground(x, y):
    """Height of the snow. Two groomed runs with soft banks between them."""
    z, on = base(y), min(1, max(0, (y - 26) / 12)) * min(1, max(0, (106 - y) / 8))
    for c, h in ((-15.5, 1.5), (16.5, 1.6), (40.5, 1.3), (-40, 1.6)):
        z += h * on * 2.718 ** (-((x - c) / 2.4) ** 2)
    if -38 < x < -18:
        z += on * .35 * sin(x * .9) * cos(y * .4)
    if -11 < x < 11:
        z += on * .22 * sin(y * .42)
    return z


def looped(pts, v):
    t = [0.0]
    for a, b in zip(pts, pts[1:]):
        t.append(t[-1] + (Vector(b) - Vector(a)).length / v)
    return t


# ---------------------------------------------------------------- hill and hall
def hill():
    m, r = W.pen(S), random.Random(5)
    xs, ys = [-45 + 2.5 * k for k in range(37)], [-30 + 2 * k for k in range(81)]
    P = [[(x, y, ground(x, y)) for x in xs] for y in ys]
    for j in range(len(ys) - 1):
        for i in range(len(xs) - 1):
            a, b, c, d = P[j][i], P[j][i + 1], P[j + 1][i + 1], P[j + 1][i]
            groomed = abs(a[0]) < 12 or 19 < a[0] < 38
            for tri in ((a, b, c), (a, c, d)):
                m.quad(tri, tint(SNOW if groomed else SNOW2, r.uniform(.985, 1.015)) if ys[j] > 18 or not groomed else tint(SNOW, r.uniform(.98, 1.0)))
                W.col.quad(tri, INK)
    for k in range(14):                                    # corduroy
        for x0 in (-11, 20):
            for q in range(9):
                x, y = x0 + 1 + q * (2.5 if x0 < 0 else 2.0), 26 + k * 6
                m.quad([(x + d, yy, ground(x + d, yy) + .03) for d, yy in ((0, y), (.07, y), (.07, y + 3), (0, y + 3))], SNOW2)


def hall():
    m, g = W.pen(H), W.pen(HR)
    n = 16
    secs = [Y0 + (Y1 - Y0) * k / n for k in range(n + 1)]
    eave = lambda y: 13 + base(y) * .96
    arch = lambda y: [(X1 * cos(pi * k / 10) * 1.005, y, eave(y) + 10 * sin(pi * k / 10)) for k in range(11)]
    for a, b in zip(secs, secs[1:]):
        A, B = arch(a), arch(b)
        for k in range(10):
            quad = [A[k], A[k + 1], B[k + 1], B[k]]
            up = [(p[0] * 1.004, p[1], p[2] + .22) for p in quad]
            if 2 <= k <= 7:
                g.surface([quad, [(p[0], p[1], p[2] + .05) for p in quad]], CLEAR)
            else:
                g.surface([quad, up], (ROOFGREEN, tint(ROOFGREEN, 1.06))[k % 2])
        for s in (-1, 1):                                  # side walls with the painted range
            x = s * X1
            m.surface([[(x + d, a, 0), (x + d, b, 0), (x + d, b, eave(b)), (x + d, a, eave(a))] for d in (0, s * .35)], "a9cfe0")
            W.hard(x + s * .4, (a + b) / 2, 0, .8, b - a, eave(b))
            for q, (hh, c, o) in enumerate(((.86, "8fb6cb", .05), (.62, "6f9bb5", .1), (.4, "4d7f8f", .15))):
                r = random.Random(int(a * 10) + q * 7 + (s > 0))
                pk = (eave(a) - base(a)) * hh * r.uniform(.8, 1.1)
                mid = (a + b) / 2 + r.uniform(-2, 2)
                for f, e in ((x - s * o, -s), (x + s * (.35 + o), s)):   # inside and outside
                    lo = (base(a) - 1, base(b) - 1) if e == -s else (0, 0)
                    m.quad([(f, a - 3, lo[0]), (f, b + 3, lo[1]), (f, mid, base(mid) + pk)], c)
                    m.quad([(f + e * .02, mid - 1.3, base(mid) + pk - 2.6), (f + e * .02, mid + 1.3, base(mid) + pk - 2.4), (f + e * .02, mid, base(mid) + pk)], WHITE)
            m.box(x - s * .3, a, (eave(a)) / 2, .5, .5, eave(a), TEAK)
        for p, q in zip(A, A[1:]):                         # trusses
            g.rod(p, q, .26, TEAK, 6)
        for k in range(1, 10):
            g.rod(A[k], B[k], .12, CREAM, 5)
        mids = [(p[0] * .93, p[1], p[2] - 1.5) for p in A]
        for k in range(10):
            g.rod(mids[k], mids[k + 1], .1, CREAM, 5); g.rod(mids[k], A[k + 1 if k % 2 else k], .07, CREAM, 4)
    for y, t in ((Y0, -1), (Y1, 1)):                       # gable ends
        pts = [(X1, 0), *[(p[0], p[2]) for p in arch(y)], (-X1, 0)]
        m.surface([[(x, y + d, z) for x, z in pts] for d in ((0, .4) if t > 0 else (-.4, 0))], "a9cfe0") if t > 0 else None
    front = arch(Y0)
    m.slabs(-X1, -30, Y0 - .3, Y0 + .1, 0, 13, CREAM); m.slabs(30, X1, Y0 - .3, Y0 + .1, 0, 13, CREAM); m.slabs(-30, 30, Y0 - .3, Y0 + .1, 7.0, 13, CREAM)
    for k in range(10):
        a, b = front[k], front[k + 1]
        m.surface([[(a[0], Y0 + d, 13), (b[0], Y0 + d, 13), (b[0], Y0 + d, b[2]), (a[0], Y0 + d, a[2])] for d in (-.3, .1)], "c:8fc3d6" if 1 < k < 8 else CREAM)
    for s in (-1, 1):
        W.hard(s * 37.5, Y0 - .1, 0, 15, .5, 12)
        for k in range(3):
            m.box(s * (33 + k * 4.5), Y0 - .34, 6, .4, .1, 12, TEAK)
    W.hard(0, Y1 + .2, 0, 92, .6, 45); W.hard(0, 129.8, TOP, 92, .4, 6)
    for k in range(7):
        g.ball(-30 + k * 10, 128.8, TOP + 12 - abs(k - 3), 2.2 + (k % 3) * .5, WHITE, 10, 6) if k % 2 == 0 else None
    for y in range(-24, 128, 20):                          # floodlights on the trusses
        for s in (-1, 1):
            x, z = s * 30, eave(y) + 4.2
            g.cbox(x, y, z, 1.6, .8, .5, NAVY, .05); g.box(x, y, z - .28, 1.4, .6, .05, LAMP)
            W.light(x, y, z - 3, 2.2, 30, "eaf4ff")
    W.lay["info"]["airy"] = [H, HR]


def pine(x, y, h, k=0):
    m, z = W.pen(S), ground(x, y)
    m.cyl(x, y, z - .3, z + h * .25, h * .045, CLAY, 7)
    for j in range(4):
        a, b, q = h * (.14 + .2 * j), h * (.46 + .18 * j), h * (.27 - .055 * j)
        m.lathe([(z + a, q, q, y, x), (z + b, .03, .03, y, x)], tint(PINE, 1 + .05 * ((j + k) % 3)), 9)
        m.lathe([(z + a + (b - a) * .45, q * .6, q * .6, y, x), (z + b + .03, .02, .02, y, x)], SNOW, 9)
    W.hard(x, y, z, h * .12, h * .12, 3)


def skier(name, kind, c, cc):
    """A wrapper node with skis, board or sled, and a rider who follows it. Both stay hidden until the run."""
    m, y = Pen(), -6
    if kind == "ski":
        for s in (-1, 1):
            m.surface([[(s * .13 + w, yy, zz) for w in (-.05, .05)] + [(s * .13 + w, yy, zz + .025) for w in (.05, -.05)] for yy, zz in ((-.75, .02), (.7, .02), (.88, .06), (.98, .16))], c)
            m.cbox(s * .13, 0, .08, .1, .34, .1, INK, .02); m.rod((s * .42, .32, .95), (s * .55, -.45, .12), .012, STEEL, 5); m.disc(s * .54, -.4, .17, .07, .01, INK, "z", 8)
        pose = dict(STAND, arm=(30, 30), fore=(55, 55), leg=(28, 28), calf=-48, hips=.72)
        turn, z = 0, .1
    elif kind == "board":
        m.surface([[(w, yy, zz) for w in (-.14, .14)] + [(w, yy, zz + .03) for w in (.14, -.14)] for yy, zz in ((-.86, .16), (-.7, .04), (.7, .04), (.86, .16))], c); m.box(0, 0, .075, .2, .9, .01, cc)
        pose = dict(STAND, arm=(62, 62), fore=(22, 22), leg=(32, 32), calf=-52, hips=.71)
        turn, z = -90, .08
    W.node(name, m, (0, y, 0), hide=True)
    person(W, name + "_Who", (0, y, z), turn, pose, "still", talk=False, solid=False, Coat=cc, OuterColor=cc, Pants="221d28", Specs=13, **FUR)
    W.hidden.add(name + "_Who")
    W.lay["info"].setdefault("attach", []).append([name + "_Who", name])


def sled(name, x, y, turn, c, who, hide=False):
    m = Pen()
    m.surface([[(-.3, -.95, .5), (.3, -.95, .5), (.3, -.95, .8), (-.3, -.95, .8)], [(-.32, .1, .42), (.32, .1, .42), (.3, .1, .8), (-.3, .1, .8)], [(-.42, .55, .4), (.42, .55, .4), (.36, .5, 1.02), (-.36, .5, 1.02)], [(-.3, 1.35, .42), (.3, 1.35, .42), (.16, 1.3, .62), (-.16, 1.3, .62)]], c)
    m.cbox(0, -.42, .88, .42, 1.0, .18, INK, .05); m.box(0, -.35, .26, .42, 1.7, .36, COAL); m.surface([[(-.3, .62, 1.0), (.3, .62, 1.0), (.2, .38, 1.4), (-.2, .38, 1.4)], [(-.3, .66, 1.0), (.3, .66, 1.0), (.2, .42, 1.4), (-.2, .42, 1.4)]], CLEAR)
    for s in (-1, 1):
        m.cbox(s * .52, 1.1, .08, .16, 1.0, .06, RED if c != RED else CREAM, .02); m.rod((s * .52, 1.0, .1), (s * .28, .8, .5), .035, STEEL, 6); m.box(s * .38, -.1, .34, .18, 1.0, .05, STEEL); m.ball(s * .16, 1.32, .6, .06, LAMP, 8, 5)
    m.rod((-.34, .3, 1.16), (.34, .3, 1.16), .025, INK, 6); m.box(0, -1.0, .66, .4, .06, .08, "g:ff6a4a"); m.disc(0, .95, .84, .16, .04, CREAM, "z", 12)
    W.node(name, m, (x, y, 0), turn, hide=hide)
    with W.place(x, y, 0, turn):
        person(W, who, (0, -.35, .42), 0, dict(SIT, arm=(58, 58), fore=(25, 25), leg=(72, 72), calf=-70), "still", talk=False, solid=False, Coat=c, OuterColor=c, Pants="221d28", Specs=13, crest=lambda h: (h.lathe([(.12, .31, .3), (.34, .32, .31), (.5, .12, .12), (.53, .02, .02)], c, 14), h.box(0, .29, .2, .4, .05, .1, INK)), Cut=17, Outer=7)
    if hide:
        W.hidden.add(who)
    W.lay["info"].setdefault("attach", []).append([who, name])


def runs():
    m = W.pen(S)
    pole = lambda x, y, c: (m.rod((x, y, ground(x, y) - .2), (x, y, ground(x, y) + 1.5), .03, c, 6), m.quad([(x, y, ground(x, y) + 1.45), (x + .5, y, ground(x, y) + 1.35), (x, y, ground(x, y) + 1.0)], c), m.quad([(x, y + .01, ground(x, y) + 1.45), (x, y + .01, ground(x, y) + 1.0), (x + .5, y + .01, ground(x, y) + 1.35)], c))
    # slalom
    skier("Skis", "ski", RED, "bd3f2d")
    pts = []
    for k in range(9):
        y, x = 100 - k * 9.4, (3.9 if k % 2 else -3.9) * (1 if k else 0)
        c = (RED, "3f7fb5")[k % 2]
        for s in (-1, 1):
            pole(x + s * 2.9, y, c)
        pts.append([x, y, ground(x, y)])
    pts.append([0, 13, 0])
    for s in (-1, 1):
        m.cyl(s * 4.2, 13, 0, 3.6, .14, NAVY, 8); W.hard(s * 4.2, 13, 0, .3, .3, 3.6); m.cyl(s * 3.0, 110.5, TOP, TOP + 2.9, .1, NAVY, 8)
    board(m, "FINISH", 0, 13, 3.9, 8.8, .9, RED, CREAM, "-y"); m.text("FINISH", 0, 13.12, 3.9, .5, CREAM, "+y")
    board(m, "SLALOM", 0, 110.5, TOP + 3.1, 6.4, .7, NAVY, GOLD, "+y")
    goal(W, "course", (1.8, 113, TOP + 1.0), "Ski the slalom", "Skiing", node="Skis", rider="Skis_Who", ride="ski", base=[0, 112, TOP], pts=pts, width=6.4, par=[17, 28], bot=12, exit=[-3, 8, .1], title="Race control", words="Nine gates and a finish. A and D carve. Leaning costs speed, so lean late.", reach=2.2)
    # board park
    skier("Board", "board", TEAL, "447873")
    pts2 = []
    for k, y in enumerate((94, 74, 54)):
        z0, z1 = ground(29, y), ground(29, y) + .25
        lo, hi = [(29 - 2.6, y + .3, z0 - .6), (29 + 2.6, y + .3, z0 - .6), (29 + 2.6, y - 4.4, ground(29, y - 4.4) - .5), (29 - 2.6, y - 4.4, ground(29, y - 4.4) - .5)], [(29 - 2.6, y + .3, z0 + .1), (29 + 2.6, y + .3, z0 + .1), (29 + 2.6, y - 4.4, z1 - .2), (29 - 2.6, y - 4.4, z1 - .2)]
        m.surface([lo, hi], SNOW2); W.col.surface([lo, hi], INK)
        for s in (-1, 1):
            m.rod((29 + s * 2.6, y + .3, z0 + .13), (29 + s * 2.6, y - 4.4, z1 - .16), .06, ("e8834a", TEAL, "c85f9a")[k], 6)
            m.quad([(29 + s * 2.65, y - 4.4, z1 - .2), (29 + s * 2.65, y + .3, z0 + .1), (29 + s * 2.65, y - 4.4, ground(29, y - 4.4))], ("e8834a", TEAL, "c85f9a")[k])
        pts2 += [[29, y + 7, ground(29, y + 7)], [29, y - 3.5, z1]]
        x = 35.2 if k % 2 else 22.6                       # rails and a box to slide
        a, b = (x, y - 8, ground(x, y - 8) + .5), (x, y - 13, ground(x, y - 13) + .5)
        m.rod(a, b, .06, STEEL, 8); [m.rod(q, (q[0], q[1], q[2] - .7), .05, STEEL, 6) for q in (a, b)]; W.hard(x, y - 10.5, ground(x, y - 13), .2, 5, 1.6)
    pts2.append([29, 22, ground(29, 22)])
    for s in (-1, 1):
        m.cyl(29 + s * 4.2, 22, 0, 3.8, .14, TEAL, 8); W.hard(29 + s * 4.2, 22, 0, .3, .3, 3.6); m.cyl(29 + s * 3.0, 110.5, TOP, TOP + 2.9, .1, TEAL, 8)
    board(m, "BOARD PARK", 29, 110.5, TOP + 3.1, 6.4, .7, TEAL, CREAM, "+y"); board(m, "THAT WAS GREAT", 29, 22, 4.0, 8.8, .8, TEAL, CREAM)
    m.text("FINISH", 29, 22.12, 4.0, .5, CREAM, "+y")
    goal(W, "course", (30.8, 113, TOP + 1.0), "Ride the board park", "Snowboarding", node="Board", rider="Board_Who", ride="board", base=[29, 112, TOP], pts=pts2, width=7, par=[14, 28], bot=14, exit=[34, 19.5, .2], title="Park crew", words="Three kickers. Hold A or D in the air to spin. Every clean 180 takes a second off.", reach=2.2)
    # snowmobile oval
    cx, cy, ra, rb = 22.5, -8, 15.5, 14.5
    oval = lambda q, k, n: (cx + (ra + q) * cos(k * tau / n - pi / 2), cy + (rb + q) * sin(k * tau / n - pi / 2))
    for k in range(48):
        a, b, c, d = oval(-3.4, k, 48), oval(3.4, k, 48), oval(3.4, k + 1, 48), oval(-3.4, k + 1, 48)
        m.quad([(*p, .02) for p in (a, b, c, d)], tint("c3d3de", (1, 1.03)[k % 2]))
        for q, col in ((-3.8, RED), (3.8, "3f7fb5")):
            p = oval(q, k + .5, 48)
            if q > 0 and k in (44, 45, 46):
                continue
            an = atan2(*[v for v in reversed([oval(q, k + 1, 48)[0] - oval(q, k, 48)[0], oval(q, k + 1, 48)[1] - oval(q, k, 48)[1]])])
            wd = hypot(oval(q, k + 1, 48)[0] - oval(q, k, 48)[0], oval(q, k + 1, 48)[1] - oval(q, k, 48)[1])
            m.box(*p, .35, wd, .45, .7, col if k % 2 else CREAM, tilt_z=an); W.hard(*p, 0, wd + .1, .5, .9, degrees(an))
    for k in range(8):
        for j in range(2):
            m.slabs(cx - .0 + (j % 2) * .5, cx + .5 + (j % 2) * .5, cy - rb - 3.4 + k * .85, cy - rb - 2.97 + k * .85, .025, .035, INK); m.slabs(cx - .0 + (j % 2) * .5, cx + .5 + (j % 2) * .5, cy - rb - 2.97 + k * .85, cy - rb - 2.55 + k * .85, .025, .035, WHITE) if j else m.slabs(cx, cx + .5, cy - rb - 2.97 + k * .85, cy - rb - 2.55 + k * .85, .025, .035, WHITE)
    for k, (n, c) in enumerate((("Blaze", AMBER), ("Comet", "6d3558"))):
        q = -1.3 + k * 2.5
        path = [[*oval(q, j, 40), 0] for j in range(41)]
        sled("Sled_" + n, *path[0][:2], -90, c, "Racer_" + n)
        W.run("path", nodes=["Sled_" + n], pts=path, time=looped(path, 9.6 + k * .8), name="race" + n, face=True)
    sled("Sled_Yours", cx - 4, cy - rb + .2, -90, RED, "Racer_You", hide=True)
    gx = [[*oval(0, k, 10), 0] for k in range(1, 11)]
    goal(W, "course", (cx - 9.6, cy - rb - 1.6, 1.0), "Race a snowmobile", "Snowmobile race", node="Sled_Yours", rider="Racer_You", ride="sled", base=[cx - 4, cy - rb + .2, 0], pts=gx, width=8.4, laps=3, par=[26, 34], bot=12.5, rivals=["raceBlaze", "raceComet"], exit=[cx - 13.5, cy - rb - 1.0, .1], title="Race control", words="Three laps against Blaze and Comet. Ease off before the corners.", reach=2.4)
    W.light(cx, cy, 6, 1.6, 16)
    # infield: flags, a snow cannon, a cup
    m.cyl(cx, cy, 0, .5, 3.2, SNOW, 20); m.cyl(cx, cy, .5, 1.1, 1.0, NAVY, 14); m.spin(cx, cy, 1.1, [(0, .5), (.15, .15), (.7, .12), (1.0, .6), (1.9, .85), (1.95, .75), (1.2, .4)], GOLD, 16); W.hard(cx, cy, 0, 5, 5, .5)
    for s in (-1, 1):
        m.ring(cx + s * .85, cy, 2.5, .34, .06, GOLD, "y", 12)
    for k in range(6):
        a = k * tau / 6; flag(m, cx + 6.5 * cos(a), cy + 5.5 * sin(a), 0, (RED, AMBER, TEAL)[k % 3], WHITE, 4, 1.3)
    stand(W, S, cx, cy + rb + 8.4, 0, 0, 17, 3, TEAK, "3f7fb5", None, 18, "RaceFan", **FUR)
    person(W, "Race_Marshal", (cx - 10.8, cy - rb - 2.6, 0), 30, WAVE, "wave", ["Throttle out of the corners, not into them.", "Comet cuts the inside every lap. Every lap. I have a whistle about it."], "Ingrid, marshal", Coat="daa445", OuterColor="daa445", Specs=13, Skin="ffc99c", **FUR)


def chairlift():
    m = W.pen(S)
    xa, xb, yb, yt = -30.0, -26.0, 6.0, 111.0
    cable = lambda y: (3.1 if y < 10 else 3.1 + (min(1, (y - 10) / 10)) * 4.0) + max(0, base(y)) if y < 100 else base(y) + 7.1 - 4.0 * min(1, (y - 100) / 7)
    pts = [[xa, y, cable(y)] for y in [yb + (yt - yb) * k / 42 for k in range(43)]]
    for k in range(1, 8):
        a = pi - pi * k / 8; pts.append([(xa + xb) / 2 + 2 * cos(a), yt + 2 * sin(a), cable(yt)])
    pts += [[xb, p[1], p[2]] for p in reversed(pts[:43])]
    for k in range(1, 8):
        a = -pi * k / 8; pts.append([(xa + xb) / 2 + 2 * cos(a), yb + 2 * sin(a), cable(yb)])
    pts.append(pts[0])
    for a, b in zip(pts, pts[1:]):
        m.rod(a, b, .035, INK, 5)
    for y in (18, 34, 50, 66, 82, 97):                     # pylons
        z, c = ground(-28, y), cable(y)
        m.cyl(-28, y, z - .5, c + .5, .24, TEAL, 10, .16); W.hard(-28, y, z, .5, .5, 4); m.box(-28, y, c + .45, 5.0, .3, .22, TEAL)
        for x in (xa, xb):
            m.box(x, y, c + .22, .2, 1.3, .14, STEEL); [m.disc(x, y + q, c + .06, .12, .08, INK, "x", 10) for q in (-.45, 0, .45)]
    for y, z, t in ((yb - .6, 0, "CHAIRLIFT"), (yt + .8, TOP, "SUMMIT")):   # stations
        c = z + 3.1
        m.disc(-28, y + (.6 if z == 0 else -.8), c, 1.95, .16, RED, "z", 22); m.cyl(-28, y, z, c, .3, NAVY, 10); W.hard(-28, y, z, .7, .7, 3)
        yy = y + (-2.2 if z == 0 else 2.2)
        for s in (-1, 1):
            m.cyl(-28 + s * 4.4, yy, z, z + 4.4, .14, TEAK, 8); W.hard(-28 + s * 4.4, yy, z, .3, .3, 4)
        with W.place(0, 0):
            gable(W, S, -32.8, -23.2, yy - 1.6, yy + 2.6, z + 4.4, 1.6, RED, over=.5, end=CREAM)
        board(m, t, -28, yy - (1.85 if z == 0 else -2.95), z + 4.5, 6, .8, NAVY, GOLD, "-y" if z == 0 else "+y")
    names, mesh = [], None
    for k in range(16):
        p = Pen()
        if mesh is None:
            p.rod((0, 0, 0), (0, .0, -.5), .035, INK, 6); p.strand([(0, 0, -.5, .035), (0, -.42, -1.0, .035), (0, -.42, -2.1, .035)], INK, 6)
            p.cbox(0, 0, -2.36, 1.5, .5, .08, RED, .02); p.cbox(0, -.28, -2.0, 1.5, .07, .56, RED, .02); p.rod((-.8, -.05, -2.36), (.8, -.05, -2.36), .035, INK, 6)
            for s in (-1, 1):
                p.strand([(s * .78, -.3, -1.75, .03), (s * .78, .15, -1.95, .03), (s * .78, .1, -2.36, .03)], INK, 5)
        n = f"Chair_{k}"; names.append(n)
        mesh = W.node(n, None if mesh else p, pts[(k * 5) % len(pts)], mesh=mesh)
    W.run("path", nodes=names, pts=pts, time=looped(pts, 3.6), name="lift", face=True, level=True)
    goal(W, "chair", (-30, 3.4, 1.0), "Ride the chairlift", "Chairlift", nodes=names, base=[xa, yb + 1, cable(yb + 1)], to=[xa, yt - 2, cable(yt - 2)], seat=[0, 0, -2.25], exit=[-21.5, 112.5, TOP + .1], face=-90, turn=0, words="Bar down, skis up. Twenty six metres of indoor altitude.", reach=2.4, sound="servo")
    person(W, "Liftie_Bo", (-32.6, 3.6, 0), -60, WAVE, "wave", ["Stand on the mat, sit when it hits you. That is the whole training course.", "If you drop a glove, wave at it. It is gone."], "Bo, lift crew", Coat="bd3f2d", OuterColor="bd3f2d", beard=1, Skin="ad6849", **FUR)
    m.slabs(-30.9, -29.1, 2.6, 4.6, 0, .03, RED)
    for k in range(5):
        guest(W, f"Queue_{k}", (-30 + .3 * (-1) ** k, 1.2 - k * 1.3, 0), 0, STAND, "idle", solid=False, **FUR, OuterColor=(TEAL, AMBER, "3f7fb5", ROSE, PLUM)[k])
    W.room("Chairlift station", -34, -22, -2, 10, -1, 5)


# ---------------------------------------------------------------- ice festival
def ice_swan(p, c=ICE):
    p.oval(0, 0, .75, .5, .9, .5, c, n=10, m=7); p.strand([(0, .7, .9, .2), (0, 1.05, 1.5, .15), (0, .75, 2.1, .13), (0, .95, 2.45, .12)], c, 8); p.lathe([(2.4, .07, .12, 1.12), (2.5, .04, .25, 1.1)], c, 6)
    for s in (-1, 1):
        for k in range(4):
            p.surface([[(s * .42, -.5 + k * .2, .8 + k * .08), (s * (.95 - k * .08), -1.1 + k * .22, 1.7 + k * .1), (s * .5, .1 + k * .1, 1.2)], [(s * .36, -.5 + k * .2, .8 + k * .08), (s * (.89 - k * .08), -1.1 + k * .22, 1.7 + k * .1), (s * .44, .1 + k * .1, 1.2)]], c)


def ice_bear(p, c=ICE):
    p.oval(0, 0, 1.0, .62, .5, .95, c, n=10, m=7); p.ball(0, .1, 2.15, .42, c, 10, 7); p.oval(0, .5, 2.05, .2, .24, .16, c, n=8, m=5)
    for s in (-1, 1):
        p.ball(s * .3, 0, 2.5, .13, c, 8, 5); p.strand([(s * .5, .1, 1.6, .2), (s * .85, .3, 2.0, .17), (s * .95, .35, 2.5, .15)], c, 8); p.oval(s * .32, .25, .22, .26, .42, .22, c, n=9, m=5)


def ice_dragon(p, c=ICE):
    p.strand([(1.6, -.6, .3, .06), (1.2, -.2, .35, .2), (.5, .1, .55, .36), (-.3, 0, .8, .42), (-.8, .2, 1.4, .3), (-.75, .5, 2.0, .2), (-.6, .9, 2.35, .18)], c, 9); p.oval(-.55, 1.15, 2.4, .18, .36, .17, c, n=9, m=5)
    for s in (-1, 1):
        p.surface([[(-.2, s * .2 + d, 1.1), (.1, s * 1.2 + d, 2.6), (.6, s * 1.0 + d, 1.9), (.9, s * 1.3 + d, 2.0), (.7, s * .2 + d, .9)] for d in (-.04, .04)], c); p.lathe([(2.5, .05, .05, 1.0, -.62 + s * .1), (2.85, .005, .005, .85, -.62 + s * .16)], c, 5)
    for k in range(7):
        t = k / 6; p.lathe([(1.2 - t * .8, .1, .05, .1 * (1 - t), -.5 + 1.7 * t), (1.6 - t * .95, .005, .005, .1 * (1 - t), -.45 + 1.7 * t)], c, 4)


def ice_harp(p, c=ICE):
    p.strand([(-.7, 0, .1, .16), (-.75, 0, 1.4, .13), (-.6, 0, 2.5, .14), (0, 0, 2.35, .13), (.6, 0, 2.7, .12), (.8, 0, 2.4, .12), (.1, 0, .3, .16), (-.7, 0, .1, .16)], c, 8)
    for k in range(7):
        x = -.45 + k * .16; p.rod((x, 0, .35 + k * .28), (x, 0, 2.38 + .03 * k), .012, WHITE, 4)


def plaza():
    m = W.pen(S)
    for k, (x, y, f, n, t) in enumerate(((-38, -23, ice_swan, "Swan", "THE SWAN"), (-38, -14, ice_dragon, "Dragon", "THE DRAGON"), (-21, -25, ice_bear, "Bear", "BEAR, SURPRISED"), (-12, -25, ice_harp, "Harp", "PLAYABLE HARP"))):
        m.cyl(x, y, 0, .5, 1.7, SNOW, 14); m.cyl(x, y, .5, .56, 1.55, "3f7fb5", 14); W.hard(x, y, 0, 2.6, 2.6, 2.4)
        p = Pen(); f(p); W.node("Ice_" + n, p, (x, y, .56), 0 if y < -20 else -90); W.light(x, y - 1.6, 1.0, 1.0, 5, ("9fd8ff", "c9a4ff", "8fe9d2", "ffb0d0")[k])
        label(m, t, x + (1.9 if x > -30 else 2.0), y - 1.6 if y < -20 else y - 1.9, 0, "+y" if y < -20 else "+x", 1.3, "Ice, patience, chainsaw")
    goal(W, "piano", (-12, -22.9, 1.1), "Play the ice harp", "Ice harp", reach=2.0)
    # a hall of ice arches
    for k in range(4):
        y = -20 + k * 4.2
        m.ring(-27, y, 0, 2.3, .34, ICE, "y", 12, 0, pi); [W.hard(-27 + s * 2.3, y, 0, .7, .7, 2.5) for s in (-1, 1)]
        for j in range(5):
            a = pi * (j + .5) / 5; m.lathe([(2.3 * sin(a) - .35, .005, .005, y, -27 + 2.3 * cos(a)), (2.3 * sin(a), .07, .07, y, -27 + 2.3 * cos(a))], ICE, 5)
    # carving stand
    cx, cy = -18, -14
    m.slabs(cx - 2.4, cx + 2.4, cy - 2.2, cy + 2.2, 0, .04, "3f7fb5")
    st = []
    for k in range(5):
        p = Pen()
        if k == 0:
            p.cbox(0, 0, 1.1, 1.3, 1.3, 2.2, ICE, .06)
        elif k == 1:
            p.lathe([(0, .65, .65), (.9, .65, .65), (1.0, .5, .5), (1.7, .5, .5), (2.2, .35, .35)], ICE, 8)
        elif k == 2:
            p.oval(0, 0, .75, .55, .6, .6, ICE, n=8, m=5); p.strand([(0, .35, 1.1, .24), (0, .45, 1.9, .2)], ICE, 7)
        else:
            p.oval(0, -.1, .75, .5, .78, .5, ICE, n=11, m=7); p.strand([(0, .4, 1.0, .19), (0, .62, 1.6, .13), (0, .62, 1.95, .13)], ICE, 9); p.oval(0, .74, 2.05, .17, .25, .16, ICE, n=10, m=6); p.rod((0, .95, 2.03), (0, 1.2, 1.98), .06, ICE, 6)
            for s in (-1, 1):
                p.oval(s * .45, -.2, .85, .12, .55, .32, ICE, n=9, m=5); p.box(s * .22, .3, .12, .3, .45, .1, ICE)
            if k == 4:
                p.lathe([(2.2, .12, .12, .7), (2.42, .17, .17, .7)], GOLD, 7); p.box(0, .52, 1.5, .34, .06, .1, RED); p.ball(-.1, .93, 2.12, .03, INK, 6, 4); p.ball(.1, .93, 2.12, .03, INK, 6, 4)
        st.append(f"Carve_{k}"); W.node(st[-1], p, (cx, cy, .04), 180, hide=k > 0)
    W.hard(cx, cy, 0, 1.3, 1.5, 2.2)
    goal(W, "carve", (cx, cy - 1.7, 1.1), "Carve the ice block", "Ice carving", nodes=st, title="Sunniva, ice carver", reach=2.2, stages=["A fresh block. It is already a goose. You just remove the other bits.", "Corners off. Very modern. Do not stop here.", "Now it has a neck. Or it is a bottle. Keep going.", "A goose! Round the wings, thin the beak.", "Crown, bow tie and eyes. The Unreasonable Goose, in ice. The crowd is uneasy."])
    person(W, "Sunniva_Carver", (cx + 2.0, cy - .6, 0), 110, HOLD, "idle", ["Every sculpture melts. Not in here, though. We are very smug about that.", "Chainsaw for the idea, chisel for the apology."], "Sunniva, ice carver", hold=lambda q: (q.rod((0, .03, -.3), (0, .3, -.3), .02, TEAK, 6), q.box(0, .36, -.3, .06, .14, .02, STEEL)), Coat="3f7fb5", OuterColor="3f7fb5", Knit=RED, Skin="ffc99c", Hair="e1ae5e", **FUR)
    # snowmen
    sx, sy, sm = -35, -5, []
    for k in range(5):
        p = Pen(); p.ball(0, 0, .5, .62, WHITE, 12, 8)
        if k > 0: p.ball(0, 0, 1.32, .45, WHITE, 12, 8)
        if k > 1: p.ball(0, 0, 1.95, .32, WHITE, 12, 8)
        if k > 2:
            p.rod((0, -.28, 1.95), (0, -.62, 1.92), .05, "e8834a", 7); [p.ball(s * .12, -.29, 2.04, .04, INK, 6, 4) for s in (-1, 1)]; [p.ball(0, -.45 + .02 * j, 1.2 + j * .16, .04, INK, 6, 4) for j in range(3)]; [p.rod((s * .4, 0, 1.4), (s * .95, -.1, 1.75), .03, CLAY, 5) for s in (-1, 1)]
        if k > 3:
            p.cyl(0, 0, 2.18, 2.22, .4, INK, 14); p.cyl(0, 0, 2.2, 2.62, .26, INK, 14); p.cyl(0, 0, 2.24, 2.32, .27, RED, 14); p.ring(0, 0, 1.68, .33, .07, RED, n=14)
        sm.append(f"Snowman_{k}"); W.node(sm[-1], p, (sx, sy, 0), hide=k > 0)
    W.hard(sx, sy, 0, 1.0, 1.0, 1.5)
    goal(W, "carve", (sx, sy - 1.5, 1.1), "Build a snowman", "Snowman", nodes=sm, title="", reach=2.0, stages=["Start with a big one.", "Roll another. Lift with the knees.", "A head! It looks worried. Everyone does without a face.", "Carrot, coal, sticks. He can see you now.", "The hat! He would like it known that he is called Gerald and that he is cold."])
    for k, (x, y, h) in enumerate(((-38.6, -3.4, 1.0), (-32, -2.6, .8))):
        m.ball(x, y, .5 * h, .6 * h, WHITE, 10, 7); m.ball(x, y, 1.28 * h, .44 * h, WHITE, 10, 7); m.ball(x, y, 1.9 * h, .32 * h, WHITE, 10, 7); m.rod((x, y - .28 * h, 1.9 * h), (x, y - .6 * h, 1.9 * h), .05, "e8834a", 6); [m.ball(x + s * .11 * h, y - .29 * h, 2.0 * h, .04, INK, 6, 4) for s in (-1, 1)]; m.lathe([(2.1 * h, .34 * h, .34 * h, y, x), (2.5 * h, .1 * h, .1 * h, y, x)], (TEAL, AMBER)[k], 12); W.hard(x, y, 0, 1, 1, 2)
    # snowball range
    tx, ty = -10, -14
    p = Pen(); p.ball(0, 0, 0, .1, WHITE, 8, 6); W.node("Snowball", p, (tx, ty, -4), hide=True)
    names, e2 = [], []
    for k in range(6):
        x, y, z = tx - 3 + k * 1.2, ty + 7 + (k % 2) * 1.2, .9 + .5 * ((k * 2) % 3) * .6
        q = Pen(); q.box(0, 0, z / 2, .08, .08, z, TEAK)
        q.disc(0, 0, z + .36, .4, .08, (RED, AMBER, TEAL)[k % 3], n=16); q.disc(0, -.05, z + .36, .2, .04, WHITE, n=14); q.rod((0, -.06, z + .36), (0, -.3, z + .34), .05, "e8834a", 6); [q.disc(s * .13, -.06, z + .48, .04, .03, INK, n=7) for s in (-1, 1)]; [q.ball(s * .33, 0, z + .74, .1, (RED, AMBER, TEAL)[k % 3], 7, 5) for s in (-1, 1)]
        n = f"Yeti_{k}"; W.node(n, q, (x, y, 0)); names.append(n); e2.append([x, y, z + .36])
    m.cbox(tx, ty + 1.0, .45, 5.4, .8, .9, SNOW, .12); W.hard(tx, ty + 1, 0, 5.4, .8, .9); [m.ball(tx - 2.2 + (k % 10) * .49, ty + .9 + .2 * (k // 10), .98, .1, WHITE, 7, 5) for k in range(20)]
    m.slabs(tx - 4, tx + 4, ty + 9.6, ty + 9.8, 0, 2.9, "3f7fb5"); W.hard(tx, ty + 9.7, 0, 8, .3, 3); board(m, "SNOWBALL GALLERY", tx, ty + 9.5, 3.1, 7, .7, RED, CREAM)
    goal(W, "shoot", (tx, ty, 1.0), "Throw snowballs", "Snowball gallery", turn=0, node="Snowball", ends=e2, nodes=names, r=.42, speed=19, drop=9.8, ammo=9, need=5, what="snowballs", rings=False, title="Otto, gallery", words="Six cardboard yetis. Nine snowballs. Aim for the surprised ones.", cheer=["%d yetis down! Conservationists are writing to us.", "%d down. The yetis are building a wall."], reach=2.2)
    person(W, "Otto_Gallery", (tx + 3.6, ty + .4, 0), 60, STAND, "idle", ["Pack them round. Not icy! This is a family mountain."], "Otto, gallery", Coat="6d3558", OuterColor="6d3558", Skin="73432f", **FUR)
    # igloo
    gx, gy, R = -39, 7.6, 3.1
    for j in range(7):
        a0, a1 = j * pi / 2 / 7, (j + 1) * pi / 2 / 7
        for k in range(16):
            b0, b1 = (k + .5 * (j % 2)) * tau / 16, (k + 1 + .5 * (j % 2)) * tau / 16
            if j < 4 and min(abs((b0 + b1) / 2 - 3 * pi / 2), 9) < .34:
                continue
            q = lambda r, a, b: (gx + r * cos(a) * cos(b), gy + r * cos(a) * sin(b), r * sin(a))
            m.surface([[q(r, a0, b0), q(r, a0, b1), q(r, a1, b1), q(r, a1, b0)] for r in (R, R + .3)], tint(SNOW, (1.0, .96, 1.02)[(j + k) % 3]))
            if j < 4: W.col.surface([[q(r, a0, b0), q(r, a0, b1), q(r, a1, b1), q(r, a1, b0)] for r in (R, R + .3)], INK)
    m.ring(gx, gy - R - .5, 0, 1.15, .3, SNOW2, "y", 10, 0, pi); [W.hard(gx + s * 1.2, gy - R - .4, 0, .4, 1.2, 1.5) for s in (-1, 1)]
    m.cyl(gx, gy, 0, .03, 2.9, "3f7fb5", 20)
    for k in range(5):
        a = pi * (.02 + k * .24); x, y = gx + 2.2 * cos(a), gy + 2.2 * sin(a); m.cbox(x, y, .22, .8, .7, .44, ICE, .06); m.cbox(x, y, .47, .7, .6, .08, CREAM, .03); W.hard(x, y, 0, .7, .7, .46)
        if k in (1, 3): W.thing("seat", (x, y, .56), "Sit in the igloo", turn=degrees(a) + 90, reach=1.4)
    m.cyl(gx, gy, 0, .5, .4, ICE, 10); m.spin(gx, gy, .5, [(0, .2), (.2, .24), (.5, .01)], "g:9fe9ff", 7); W.hard(gx, gy, 0, .8, .8, .6); W.light(gx, gy, 1.3, 1.5, 5, "a9e2ff")
    W.zone("enter", gx - 2, gx + 2, gy - 2, gy + 2, -.5, 2, tick="Igloo", words="Minus four outside, minus three in here. Practically the tropics."); GOALS.append("Igloo")
    W.room("Igloo", gx - 2.6, gx + 2.6, gy - 2.6, gy + 2.6, -.5, 3)
    # ice bar and the judges
    with W.place(-18.5, 1.2, 0, 0):
        q = W.pen(S); q.cbox(0, 0, .55, 5, .9, 1.1, ICE, .05); q.cbox(0, 0, 1.12, 5.3, 1.1, .1, ICE, .03); W.hard(0, 0, 0, 5.2, 1.0, 1.2); q.box(0, -.47, .5, 4.4, .02, .5, "g:9fe9ff"); W.light(0, -1.4, 1.2, 1.1, 6, "a9e2ff")
        for s in (-1, 1):
            q.cyl(s * 2.5, .1, 0, 2.9, .16, ICE, 10)
        board(q, "BAR FRAPPE", 0, .1, 3.1, 5.6, .7, "3f7fb5", WHITE)
        for k in range(6):
            q.spin(-2 + k * .5, .1, 1.17, [(0, .05), (.2, .06)], (RED, "g:8fe9d2", AMBER)[k % 3], 8)
        W.thing("taste", (0, -.8, 1.2), "Order at the ice bar", items=["a hot chocolate in a glass made of ice. You have ninety seconds", "a snow cone, locally sourced", "cocoa with a marshmallow the size of a hat"], verb="You sip", reach=2.2)
        person(W, "Bartender_Frappe", (.6, 1.2, 0), 180, SERVE, "shake", ["Everything on the rocks. The rocks are the glasses.", "Please do not lick the bar. Ask Gerald why."], "Frankie, ice bar", Coat="447873", OuterColor="447873", Skin="bf7651", **FUR)
    goal(W, "quiz", (-24, -15.6, 1.1), "Judge the sculptures", "Festival judge", title="Festival jury", need=2, words="We are short one judge. You have eyes. You are hired.", reach=2.0, cheer=["Your votes are in. The bear wept, though that may be the lamp.", ""],
         asks=[["Best in show?", ["The Swan", "The Dragon", "The Bear"], -1, ["The Swan! Elegant. Slightly smug.", "The Dragon! Bold. It has not moved all week.", "The Bear! He had no idea he was being carved."]], ["And the prize?", ["A golden ice pick", "A warm bath", "A bigger freezer"], -1, ["The ice pick! Traditional.", "A warm bath? For an ice sculpture? You are a monster. Approved.", "A bigger freezer! Finally, a practical judge."]]])
    table(W, S, -24, -14.4, 0, 0, 3.0, .8, "3f7fb5", NAVY, cloth="3f7fb5"); [guest(W, f"Judge_{k}", (-24.9 + k * 1.8, -13.6, 0), 180, SIT, ("idle", "clap")[k], solid=False, **FUR, OuterColor=(PLUM, TEAL)[k]) for k in range(2)]; [m.cbox(-24.9 + k * 1.8, -13.65, .42, .5, .5, .1, TEAK, .03) for k in range(2)]
    for k, (x, y, a) in enumerate(((-33, -19.6, 140), (-32, -11.6, 70), (-16.6, -21.6, 160), (-5, -5, 20), (-24, -7, -30), (-8.5, -19, 10))):
        guest(W, f"Festival_{k}", (x, y, 0), a, (STAND, WAVE)[k == 3], ("idle", "wave")[k == 3], scale=(1, .8)[k % 3 == 1], **FUR, OuterColor=(RED, AMBER, "3f7fb5", TEAL, ROSE, PLUM)[k])
    for k in range(9):                                     # bulbs across the plaza
        x = -42 + k * 4; [m.ball(x, yy, 4.2 + .5 * sin(x), .1, (LAMP, "g:9fd8ff")[k % 2], 6, 4) for yy in (-28, -10)]
    for yy in (-28, -10):
        for x in (-42, -10):
            m.cyl(x, yy, 0, 4.4, .07, TEAK, 7); W.hard(x, yy, 0, .2, .2, 4)
        m.rod((-42, yy, 4.3), (-10, yy, 4.3), .015, INK, 4)
    board(m, "ICE FESTIVAL", -8.0, -27.5, 4.6, 7, 1.0, "3f7fb5", WHITE, "+y"); [(m.cyl(-8 + s * 3.2, -27.5, 0, 4.2, .1, TEAK, 8), W.hard(-8 + s * 3.2, -27.5, 0, .25, .25, 4)) for s in (-1, 1)]
    W.room("Ice festival", -44, -5, -30, 3, -1, 8); W.room("Snowmobile track", 2, 44, -29, 14, -1, 8)
    W.room("Slalom", -14, 14, 20, 106, -1, 34); W.room("Board park", 18, 40, 20, 106, -1, 34); W.room("Summit", -44, 44, 106, 129, 20, 40)


def summit():
    m = W.pen(S)
    hx, hy = -12, 121.5
    with W.place(hx, hy, TOP):
        q = W.pen(L)
        q.slabs(-5.2, 5.2, -3.7, 3.7, 0, .13, STONE)
        kw = dict(z=.15, h=3.0, out=TEAK, mull=NAVY, dado=None)
        wall(W, L, (-5, -3.5), (5, -3.5), holes=[win(2, 2.0, .9, 2.3), dict(at=5, w=1.5, z1=2.3, kind="door", name="HutDoor", label="hut door", col=RED), win(8, 2.0, .9, 2.3)], **kw); wall(W, L, (5, -3.5), (5, 3.5), holes=[win(3.5, 2, .9, 2.3)], **kw); wall(W, L, (5, 3.5), (-5, 3.5), **kw); wall(W, L, (-5, 3.5), (-5, -3.5), holes=[win(3.5, 2, .9, 2.3)], **kw)
        planks(W, L, -5, 5, -3.5, 3.5, .15, CLAY); ceiling(W, LR, -5, 5, -3.5, 3.5, 3.15, 1.7, c="dcb98a"); gable(W, LR, -5, 5, -3.5, 3.5, 3.27, 2.6, SNOW, over=.8, end=TEAK, trim=RED)
        for k in range(6):
            for s in (-1, 1): q.rod((-5.2 , s * 3.68, .4 + k * .48), (5.2, s * 3.68, .4 + k * .48), .05, CLAY, 6) if s > 0 else None
        counter(W, L, -2.2, 1.0, .15, 0, 3.6, .7, RED); kitchen(W, L, -2.2, 3.05, .15, 0, 3.8, NAVY, cups=False, name="HutStove"); fireplace(W, L, 4.4, .4, .15, -90, "HutFire"); pendant(W, LR, 0, 0, 3.15, .9, 1.5, 8, RED)
        person(W, "Heidi_Hut", (-2.6, 1.75, .15), 180, SERVE, "cook", ["Highest cocoa in the building.", "From up here you can see the car park and, on a clear day, the other car park."], "Greta, summit hut", apron=WHITE, Shirt=4, Coat="bd3f2d", Cut=16, Hair="e1ae5e", Skin="ffc99c")
        goal(W, "taste", (-2.2, .2, 1.3), "Order cocoa", "Summit cocoa", items=["cocoa with a small paper mountain in it", "a cheese toastie with a flag in it. You claim the toastie", "soup, at altitude"], verb="You get", reach=1.9)
        round_table(W, L, 2.2, -1.4, .15, 0, .55); [chair(W, L, 2.2 + s * .95, -1.4, .15, -90 * s, NAVY) for s in (-1, 1)]; rug(W, L, 2.4, .4, .16, 0, 2, 1.4, NAVY)
        board(q, "SUMMIT HUT", 0, -3.95, 3.1, 4.6, .6, RED, CREAM)
        W.room("Summit hut", -5, 5, -3.5, 3.5, 0, 4)
    m.rod((10, 120, TOP), (10, 120, TOP + 1.3), .05, GOLD, 7); m.rod((9.9, 120.4, TOP + 1.25), (10.1, 119.3, TOP + 1.45), .08, GOLD, 9); W.hard(10, 120, TOP, .3, .3, 1.2)
    W.thing("scope", (10, 120.4, TOP + 1.2), "Look through the telescope", turn=180.0, reach=1.6)
    b = Pen(); b.lathe([(-.1, .05, .05), (-.2, .25, .25), (-.6, .34, .34), (-.8, .46, .46), (-.84, .4, .4), (-.5, .26, .26)], GOLD, 16); b.rod((0, 0, -.4), (0, 0, -.85), .03, INK, 5); b.ball(0, 0, -.88, .07, INK, 7, 5)
    for s in (-1, 1): m.cyl(15 + s * .9, 121, TOP, TOP + 2.9, .1, TEAK, 8); W.hard(15 + s * .9, 121, TOP, .25, .25, 3)
    m.cbox(15, 121, TOP + 2.95, 2.4, .3, .2, TEAK, .03); W.node("SummitBell", b, (15, 121, TOP + 2.85))
    goal(W, "bell", (15, 119.8, TOP + 1.2), "Ring the summit bell", "Summit bell", node="SummitBell", reach=2.0, words="DONG. Somewhere below, a snowman loses his hat.")
    ym = Pen(); ym.cyl(0, 0, 0, .05, .6, RED, 16); W.node("YodelSpot", ym, (20, 118, TOP))
    goal(W, "scene", (20, 118, TOP + 1.1), "Yodel", "Yodel", length=9, spots=[[0, 60, 22]], title="", reach=1.8, steps=[[0, "tune", "voice", [60, 64, 67, 76, 72, 76, 72, 67], .16], [.1, "say", "You", "Yodel-ay-hee-hoo!"], [2.6, "tune", "voice", [60, 64, 67, 76, 72, 76], .2], [2.6, "say", "The echo", "Yodel-ay-hee-hoo..."], [5.2, "say", "The echo", "...who is this?"], [5.4, "fx", "snow", 0], [5.4, "sound", "rumble"]])
    label(m, "YODEL HERE", 21.4, 117.6, TOP, "-y", 1.1, "Echo replies within 2 seconds")
    for k, (x, a) in enumerate(((-4.5, 160), (-5.8, 190), (24.5, 190), (34, 170), (4.5, 200))):
        guest(W, f"Summit_{k}", (x, 115 + k % 2, TOP), a, STAND, "idle", **FUR, OuterColor=(TEAL, RED, AMBER, PLUM, "3f7fb5")[k])
    person(W, "Coach_Nils", (4.4, 113.4, TOP), 150, HOLD, "idle", ["Look at the next gate, not at your skis. Your skis know where they are.", "Missed a gate? Two seconds. Hit a tree? Considerably more."], "Nils, ski coach", hold=clipboard, Coat="1a3958", OuterColor="1a3958", beard=1, Hair="a8a2a1", Skin="f2b98f", **FUR)
    person(W, "Park_Zadie", (33.2, 113.2, TOP), 200, WAVE, "wave", ["Spin early, land late, look like you meant it."], "Zadie, park crew", Coat="daa445", OuterColor="daa445", Skin="73432f", Specs=13, **FUR)
    for y in (127, ):
        for k in range(9): pine(-40 + k * 10 + (k % 2) * 3, 126.4, 4.5 + k % 3, k) if abs(-40 + k * 10 + (k % 2) * 3 + 12) > 7 else None
    r = random.Random(3)
    for k in range(34):
        s = k % 3
        x = (-16 + r.uniform(-1.5, 1), 16.5 + r.uniform(-1, 1), -38.5 + r.uniform(-4, 3.5))[s]
        pine(x, 30 + (k // 3) * 6.4 + r.uniform(-2, 2), r.uniform(3.2, 5.6), k)
    for x in (42.4, ):
        for k in range(10): pine(x, 28 + k * 8, 3.5 + k % 3, k)


# ---------------------------------------------------------------- lodge
SUITS = [("Suit_Plain", dict(Coat="536663", Shirt=13, Cut=3, Knit=BRICK)), ("Suit_Racer", dict(Coat="bd3f2d", OuterColor="bd3f2d", Pants="221d28", Specs=13, **FUR)), ("Suit_Parka", dict(Coat="daa445", OuterColor="daa445", Pants="1a3958", Specs=13, **FUR)),
         ("Suit_Yeti", dict(Coat="f7f1dc", OuterColor="f7f1dc", Outer=7, Pants="f7f1dc", ShoeColor="f7f1dc", crest=lambda h: (h.lathe([(-.1, .34, .24, -.05), (.2, .38, .3, -.04), (.45, .3, .28), (.56, .1, .1)], WHITE, 12), [h.lathe([(.46, .06, .06, 0, s * .2), (.68, .005, .005, 0, s * .28)], AMBER, 6) for s in (-1, 1)]))),
         ("Suit_Twenties", dict(Coat="ede3c8", Shirt=9, Hat=7, HatColor=RED, Pants="825c49", Knit=RED, Neck=1))]


def lodge():
    m, r = W.pen(L), W.pen(LR)
    x1, y0, y1, yc, z, h = 30, -52, -30.4, -41, .16, 5.0
    m.slabs(-x1 - .3, x1 + .3, y0 - .3, y1 + .3, 0, z - .05, STONE)
    stone = "a89f90"
    kw = dict(z=z, h=h, out=CREAM, mull=NAVY)
    ww = lambda at, w=2.4: win(at, w, 1.2, 3.3)
    wall(W, L, (-x1, y0), (-10, y0), holes=[ww(4), ww(10), ww(16)], **kw); wall(W, L, (10, y0), (x1, y0), holes=[ww(4), ww(10), ww(16)], **kw)
    wall(W, L, (-10, y0), (10, y0), holes=[win(4, 2.6, 1.0, 3.6), dict(at=10, w=3.2, z1=3.2, kind="door", name="LodgeDoor", label="lodge doors", col=RED), win(16, 2.6, 1.0, 3.6)], **kw)
    wall(W, L, (x1, y0), (x1, y1), holes=[ww(5), ww(16)], **kw); wall(W, L, (-x1, y1), (-x1, y0), holes=[ww(5), ww(16)], **kw)
    wall(W, L, (x1, y1), (-x1, y1), holes=[win(5, 5, .9, 3.8), win(14, 5, .9, 3.8), win(23.5, 3, .9, 3.6), dict(at=30, w=3.4, z1=3.3, kind="door", name="SnowDoor", label="doors to the snow", col=TEAL), win(36.5, 3, .9, 3.6), win(46, 5, .9, 3.8), win(55, 5, .9, 3.8)], **kw)
    for s in (-1, 1):
        wall(W, L, (s * 10, y0), (s * 10, y1), z=z, h=h, both=True, holes=[dict(at=6, w=2.4, z1=3.0, kind="arch"), dict(at=16.5, w=2.4, z1=3.0, kind="arch")])
        a, b = sorted((s * 10, s * x1)); wall(W, L, (a, yc), (b, yc), z=z, h=h, both=True, holes=[dict(at=10, w=2.4, z1=3.0, kind="arch")] if s > 0 else [])
        timbers(W, L, a if s > 0 else -x1 - .15, b if s < 0 else x1 + .15, y0 - .15, y1 + .0, z + 3.7, z + h, CLAY, gap=2.2)
        hip(W, LR, s * 20.2, (y0 + y1) / 2, z + h + .12, 19.6, y1 - y0, 4.2, SNOW, over=.8)
        for k in range(9):
            r.lathe([(z + h + .1, .005, .005, y0 - 1.1, s * (11.5 + k * 2.1)), (z + h + .5, .06, .06, y0 - 1.1, s * (11.5 + k * 2.1))], ICE, 5)
    for x0, xx, a, b, c in ((-10, 10, y0, y1, TEAK), (-x1, -10, y0, yc, CLAY), (-x1, -10, yc, y1, "8f9ba3"), (10, x1, y0, yc, TEAK), (10, x1, yc, y1, CLAY)):
        planks(W, L, x0, xx, a, b, z, c); ceiling(W, LR, x0, xx, a, b, z + h, 2.0, beam=CLAY, c="efe2c4")
    gable(W, LR, -10, 10, y0 - 2.6, y1, z + h + .1, 6.2, SNOW, along="y", over=1.1, end=CREAM, trim=RED)
    for s in (-1, 1):
        m.box(s * 8.6, y0 - 2.3, (z + h) / 2, .5, .5, z + h, TEAK); m.cbox(s * 8.6, y0 - 2.3, .6, 1.1, 1.1, 1.2, stone, .08); W.hard(s * 8.6, y0 - 2.3, 0, 1.1, 1.1, 4)
        m.rod((s * 8.6, y0 - 2.3, 3.6), (s * 6.4, y0 - 2.3, z + h), .12, TEAK, 6)
        for q in range(3):
            r.box(s * (2.2 + q * 2.4), y0 - 2.75, z + h + 2.2 - q * .75, .26, .1, 4.2 - q * 1.5, CLAY)
    m.box(0, y0 - 2.3, z + h - .1, 18, .5, .5, TEAK); r.box(0, y0 - 2.76, z + h + 1.0, 14.5, .1, .26, CLAY)
    board(r, "INDOOR SNOW MOUNTAIN", 0, y0 - 2.95, z + h + .1, 16.6, 1.3, RED, CREAM)
    r.disc(0, y0 - 2.85, z + h + 3.4, 1.25, .14, NAVY, n=24)
    for k in range(6):
        a = k * pi / 3; p, e = (0, y0 - 2.95, z + h + 3.4), (1.0 * cos(a), y0 - 2.95, z + h + 3.4 + 1.0 * sin(a)); r.rod(p, e, .05, WHITE, 5)
        for s in (-1, 1): r.rod((.6 * cos(a), y0 - 2.95, p[2] + .6 * sin(a)), (.6 * cos(a) + .3 * cos(a + s * .9), y0 - 2.95, p[2] + .6 * sin(a) + .3 * sin(a + s * .9)), .035, WHITE, 4)
    planks(W, L, -10, 10, y0 - 2.8, y0, .12, CLAY); quoins(W, L, [(x, y) for x in (-x1, x1) for y in (y0,)], z, z + h)
    # thermometer joke by the door
    for x, t, c, f in ((-13.2, "OUTSIDE  31", RED, .86), (13.2, "INSIDE  -4", "3f7fb5", .24)):
        m.cbox(x, y0 - .4, 2.9, .0 + 1.2, .14, 4.2, CREAM, .04); m.cyl(x, y0 - .55, 1.35, 1.36 + 3.0 * f, .08, c, 9); m.ball(x, y0 - .55, 1.25, .2, c, 10, 7); [m.box(x + .3, y0 - .49, 1.6 + k * .4, .24, .03, .04, INK) for k in range(7)]; m.text(t, x, y0 - .5, 4.72, .2, INK, "-y", fit=1.1)
    with W.place(0, 0, z):
        q = W.pen(L)
        # lobby: round hearth, desk, trophies
        q.cyl(0, -42, 0, .5, 1.9, stone, 12); q.cyl(0, -42, .5, .58, 2.0, TEAK, 12); W.hard(0, -42, 0, 3.2, 3.2, .6); q.lathe([(2.6, 1.7, 1.7, -42), (3.6, .5, .5, -42), (h, .5, .5, -42)], "m:b86c43", 14)
        f = Pen(); [f.spin(.5 * cos(k * 1.3) * (k > 0), .5 * sin(k * 1.3) * (k > 0), 0, [(0, .12), (.3, .2), (.9 - .08 * k, .01)], ("g:ff9a3c", "g:ffd24a", "g:ff7a1f")[k % 3], 6) for k in range(6)]; W.node("LobbyFire", f, (0, -42, .6)); W.light(0, -44.6, 1.6, 2.0, 9, "ffae5c", node="LobbyFire")
        W.thing("toggle", (0, -44.2, 1.1), "Light the hearth", off="Let the hearth die down", show=["LobbyFire"], on=True, sound="whoosh", reach=2.2)
        for a in (0, 90, 180, 270):
            sofa(W, L, 3.9 * cos(radians(a + 45)), -42 + 3.9 * sin(radians(a + 45)), 0, a - 45, 2.2, (RED, NAVY)[a % 180 == 0], CREAM)
        rug(W, L, 0, -48.2, 0, 0, 5.4, 3.4, RED); rug(W, L, 0, -34, 0, 0, 5.4, 3.0, NAVY); bench(W, L, 5.4, -32.2, 0, 180); bench(W, L, -5.4, -32.2, 0, 180)
        counter(W, L, -6.6, -48.4, 0, 90, 3.4, .8, RED); person(W, "Host_Ilse", (-7.9, -48.4, 0), -90, SERVE, "idle", ["Welcome to winter! It is always winter. Summer is next door, at the gift shop.", "Coats in the west wing, cheese in the east, mountain straight ahead.", "Take the chairlift up. The mountain takes you down."], "Ilse, host", Shirt=6, Coat="bd3f2d", Outer=3, OuterColor=NAVY, Cut=2, Hair="e1ae5e", Skin="ffc99c")
        board(q, "LIFT PASSES: FREE", -9.75, -48.4, 3.2, 3.8, .5, NAVY, GOLD, "+x")
        for s in (-1, 1):
            chandelier(W, LR, 0, -42 + s * 6.6, h, 1.1, 1.5, 1.8, 11) if s else None; plant(W, L, s * 9, -51, 0, 1.6, CREAM); bookcase(W, L, s * 9.7, -41.2, 0, -90 * s, 2.2, 2.2)
        for k in range(5):
            x = 4.2 + k * 1.1; q.box(x, -51.6, 1.9, .09, .06, 2.2, (RED, TEAL, AMBER, NAVY, CREAM)[k]); q.box(x + .22, -51.6, 1.9, .09, .06, 2.2, (RED, TEAL, AMBER, NAVY, CREAM)[k])
        # hire shop with the mirror
        n = costumes(W, (-25.6, -50.6, 0), 0, SUITS)
        mirror(W, L, -25.6, -49.8, 0, 180, n, ["street clothes", "a racing suit", "a parka the colour of mustard", "a yeti costume", "a 1928 ski outfit"], ["Street clothes. You will last four minutes.", "Racing red. Adds speed. Adds nothing to ability.", "The mustard parka. They can find you in an avalanche and possibly from space.", "Yeti. Please warn the snowball gallery before you go near it.", "Wool, tie and a beret. Your great-grandmother won medals in this."], "Ski suits", "Try on a ski suit", "Hire shop")
        counter(W, L, -17, -45.2, 0, 0, 4.4, .8, NAVY); person(W, "Hire_Tomas", (-17, -44.1, 0), 180, SERVE, "idle", ["Boot size? Ego size? We stock both.", "These skis have done the mountain more times than I have. Let them lead."], "Tomas, ski hire", Shirt=13, Coat="447873", Cut=15, Skin="bf7651")
        for j in range(3):
            q.box(-17, -41.6, .5 + j * .75, 7, .5, .06, TEAK)
            for k in range(10):
                q.cbox(-20 + k * .66, -41.65, .68 + j * .75, .3, .3, .24, (RED, NAVY, CREAM, TEAL)[(j + k) % 4], .04); q.cbox(-20 + k * .66, -41.52, .86 + j * .75, .28, .2, .3, (RED, NAVY, CREAM, TEAL)[(j + k) % 4], .04)
        W.hard(-17, -41.6, 0, 7, .6, 2.2)
        for k in range(12):
            y = -50.8 + k * .5; c = (RED, "3f7fb5", AMBER, TEAL)[k % 4]
            q.surface([[(-29.75 + d, y - .06, .2), (-29.75 + d, y + .06, .2), (-29.75 + d, y + .06, 2.0), (-29.75 + d, y, 2.15), (-29.75 + d, y - .06, 2.0)] for d in (0, .04)], c)
        q.box(-29.7, -48, 1.4, .14, 6.4, .1, TEAK); bench(W, L, -22, -51, 0, 180); rug(W, L, -19, -48.6, 0, 0, 4.4, 2.6, NAVY); clothes_rail(W, L, -12.6, -50.8, 0, 0, 3, 4)
        # weather room
        for k in range(3):
            x = -27 + k * 4.4; q.cbox(x, -31.6, 1.1, 2.6, 1.5, 2.2, ("3f7fb5", CREAM, TEAL)[k], .1); q.disc(x, -32.4, 1.4, .5, .08, STEEL, n=18); q.box(x + .9, -32.4, 1.5, .3, .06, .6, SCREEN); q.cyl(x, -31.6, 2.2, h, .3, STEEL, 10); W.hard(x, -31.6, 0, 2.6, 1.5, 2.2)
            g = Pen(); [g.box(.3 * cos(a), 0, .3 * sin(a), .34, .05, .12, INK, tilt_y=-a) for a in (j * tau / 5 for j in range(5))]; g.disc(0, 0, 0, .09, .08, GOLD, n=10); W.node(f"SnowFan_{k}", g, (x, -32.47, 1.4)); W.run("spin", node=f"SnowFan_{k}", axis="z", rate=4 + k, name="fans")
        q.cbox(-20, -36.6, .5, 4, 1.1, 1.0, NAVY, .05); q.box(-20, -36.75, 1.06, 3.8, .9, .06, CREAM, tilt_x=.15); W.hard(-20, -36.6, 0, 4, 1.1, 1.1)
        for k in range(14): q.ball(-21.6 + k * .25, -36.8 + .25 * (k % 2), 1.13, .04, ("g:ff6a4a", "g:8fe9d2", "g:ffd98a")[k % 3], 6, 4)
        goal(W, "toggle", (-20, -37.7, 1.2), "Make it snow", "Snow machine", off="Stop the snow", boost=["fans", 3.0], snow=[0, 40, 34, 44, 72], sound="whoosh", reach=2.2, words="Flakes away! Each one is unique, according to a man who has not checked.")
        W.thing("hour", (-17.2, -37.9, 1.2), "Turn the sky forward", words="", reach=1.8, sound="servo")
        person(W, "Weather_Professor", (-22.8, -37.2, 0), -70, HOLD, "idle", ["I make four tonnes of weather before breakfast.", "We had a Tuesday of hail once. Never again."], "Professor Flurry", hold=clipboard, Shirt=4, Outer=2, OuterColor=WHITE, Coat="1a3958", Cut=17, Hair="a8a2a1", Specs=6, beard=1, Skin="f2b98f")
        q.cbox(-12.6, -31.2, 1.9, 3, .1, 1.8, NAVY, .03); q.text("TODAY: SNOW", -12.6, -31.28, 2.5, .24, WHITE, "-y"); q.text("TOMORROW: SNOW", -12.6, -31.28, 2.0, .24, WHITE, "-y"); q.text("JULY: SNOW", -12.6, -31.28, 1.5, .24, WHITE, "-y"); crates(W, L, -12.4, -38.8, 0, 3, 8)
        # fondue restaurant
        for k, (x, y) in enumerate(((14, -50), (19.5, -50), (25, -50), (14, -46), (25.6, -45.6))):
            round_table(W, L, x, y, 0, 0, .7, TEAK, cloth=(RED, CREAM)[k % 2]); q.spin(x, y, .76, [(0, .12), (.06, .05), (.1, .17), (.24, .2)], RED, 12); q.cyl(x, y, .96, .985, .18, "f0c75a", 12); [q.rod((x + .1 * cos(a), y + .1 * sin(a), .95), (x + .3 * cos(a), y + .3 * sin(a), 1.2), .008, STEEL, 4) for a in (0, 2, 4)]
            for a in (45, 225): chair(W, L, x + 1.1 * cos(radians(a)), y + 1.1 * sin(radians(a)), 0, a - 90, NAVY)
        guest(W, "Diner_1", (14 + .78, -49.22, 0), 135, SIT, "sip", solid=False, **dict(FUR, Cut=3), OuterColor=TEAL); guest(W, "Diner_2", (19.5 - .78, -50.78, 0), -45, SIT, "idle", solid=False); guest(W, "Diner_3", (25.6 + .78, -44.82, 0), 135, SIT, "idle", solid=False)
        kitchen(W, L, 20, -41.6, 0, 0, 5, RED, name="FondueStove"); counter(W, L, 20, -43.4, 0, 0, 5, .7, TEAL); person(W, "Chef_Emmental", (20, -42.5, 0), 180, SERVE, "cook", ["Stir in a figure of eight, or the cheese knows.", "If you lose your bread you must sing. The house rule is very old and very loud."], "Chef Emmenthal", apron=WHITE, chefhat=True, Shirt=4, Coat="f7f1dc", beard=1, Skin="f2b98f")
        goal(W, "taste", (20, -44.2, 1.2), "Order the fondue", "Fondue", items=["fondue. Your bread is lost. You sing a short song", "fondue again. The bread survives", "chocolate fondue, which is a soup with ambition"], verb="You have", reach=2.2)
        board(q, "THE MELTING POINT", 20, -51.6, 4.1, 7, .6, RED, CREAM, "+y")
        # games lounge
        sofa(W, L, 14, -33.4, 0, 0, 2.6, RED, CREAM); sofa(W, L, 14, -37.6, 0, 180, 2.6, NAVY, AMBER); table(W, L, 14, -35.5, 0, 0, 1.6, .8, TEAK, NAVY, .5); fireplace(W, L, 29.2, -35.6, 0, -90, "LoungeFire"); piano(W, L, 22, -38.2, 0, 180); armchair(W, L, 26.4, -33.6, 0, 70, TEAL); armchair(W, L, 26.4, -37.6, 0, 110, TEAL); rug(W, L, 21, -34.8, 0, 0, 4, 2.4, BRICK); picture(W, L, 14, -40.7, 3.0, 180, 1.7, 1.2, 6)
        for x in (-25, -15, 15, 25):
            for y in (-46.5, -35.5): brass_lamp(W, LR, x, y, h, 1.5, 10, .9)
        W.room("Lodge lobby", -10, 10, y0, y1, -.5, 6); W.room("Ski hire", -x1, -10, y0, yc, -.5, 5); W.room("Weather room", -x1, -10, yc, y1, -.5, 5); W.room("The Melting Point", 10, x1, y0, yc, -.5, 5); W.room("Games lounge", 10, x1, yc, y1, -.5, 5)


def outside():
    g = W.pen("Lawn", flat=True)
    flat(g, rect(-90, 90, -112, 150), [(rect(-45.4, 45.4, -30.2, 130.4), None), (ngon(0, -68, 12, 32), "dccfae"), (rect(-5, 5, -100, -54), "dccfae"), (rect(-90, 90, -100, -92), COAL), (rect(-44, -14, -90, -62), "8d949a"), (rect(14, 44, -90, -62), "8d949a")], LAWN)
    W.hard(0, -71, -.5, 180, 82, .5); [W.hard(s * 60, 50, -.5, 29, 160, .5) for s in (-1, 1)]
    for x, y, a, b in ((-52, -71, .4, 82), (52, -71, .4, 82), (0, -101, 104, .4), (-41, -30.4, 22, .4), (41, -30.4, 22, .4)): W.hard(x, y, 0, a, b, 4)
    m = W.pen("Outside")
    for s in (-1, 1):
        for k in range(3): palm(W, "Outside", s * (9.5 + k * 1.4), -60 - k * 9, 0, 7 + k, k + (s > 0) * 5)
        for k in range(4): tree(W, "Outside", s * (48.5), -88 + k * 15, 0, 5.6 + k % 2, k)
        for k in range(5):
            x, y, c = s * (19 + k * 5), -70, (RED, TEAL, AMBER, CREAM, NAVY)[(k + (s > 0)) % 5]
            m.cbox(x, y, .55, 1.8, 4.0, .6, c, .12); m.cbox(x, y - .2, 1.1, 1.6, 2.1, .6, "s:3d6f86", .12); m.cbox(x, y - .2, 1.42, 1.5, 1.9, .08, c, .03); [m.disc(x + i * .85, y + j * 1.3, .36, .36, .22, INK, "x", 12) for i in (-1, 1) for j in (-1, 1)]; [m.ball(x + i * .6, y + 2.0, .6, .13, LAMP, 8, 5) for i in (-1, 1)]; m.box(x, y, 1.52, .1, 2.6, .05, STEEL) if k % 2 else None; m.box(x + .3, y, 1.56, .1, 2.8, .05, RED) if k % 2 else None; W.hard(x, y, 0, 1.9, 4.1, 1.5)
            m.slabs(x + 2.4, x + 2.5, -73.5, -66.5, .003, .02, WHITE)
        lamppost(W, "Outside", s * 6.4, -62); lamppost(W, "Outside", s * 6.4, -80); hedge(W, "Outside", *sorted((s * 11, s * 29)), -55.6, -54.8); bench(W, "Outside", s * 7.4, -70, 0, -90 * s)
    m.cyl(0, -68, 0, .5, 2.6, STONE, 20); m.cyl(0, -68, .5, .56, 2.3, WATER, 20); W.hard(0, -68, 0, 4.4, 4.4, .7)
    p = Pen(); ice_bear(p, WHITE); p.rod((.9, .35, 2.4), (.9, .35, 3.5), .03, TEAK, 5); p.lathe([(3.3, .9, .9, .35, .9), (3.75, .05, .05, .35, .9)], RED, 12); W.node("ParasolBear", p, (0, -68, .5), 180); m.cyl(0, -68, .3, .62, .9, SNOW, 12)
    W.thing("say", (0, -71.2, 1.1), "Look at the bear", words=["A polar bear with a parasol. It is thirty one degrees out here.", "He looks at the doors with longing."], reach=2.2)
    for k, (x, y, a) in enumerate(((-3, -78, 10), (3.6, -58, 190), (-6.4, -64.6, 60))): guest(W, f"Arrival_{k}", (x, y, 0), a, (WAVE, STAND, STAND)[k], ("wave", "idle", "idle")[k])
    W.room("Forecourt", -50, 50, -100, -54, -1, 6)


def degrees(a):
    return a * 180 / pi


def main():
    hill(); hall(); runs(); chairlift(); plaza(); summit(); lodge(); outside()
    W.lay["info"].update(title="Indoor Snow Mountain", spawn=[0, -84, .1], turn=0.0, goal="Winter badges", goals=GOALS, intro="It is 31 degrees out here. Earn all %d winter badges inside." % len(GOALS), goal_done="Every winter badge! The yeti at reception salutes you. It is not a costume.", bottom=-1.0,
                         walks=[["into the lodge", [0, -58, .2], 0, 2.6, 1, -51, 1], ["out onto the snow", [0, -38, .3], 0, 3.2, 1, -29, 1], ["up the piste", [13, 22, .6], 0, 5, 2, 2.4, 1]],
                         shots=[["front", [-14, -86, 3], [0, -50, 6], []], ["lobby", [6, -50.6, 2.4], [-2, -40, 1.4], []], ["hall", [-2, -27, 3.6], [0, 60, 14], ["Make it snow"]], ["ski", [5.4, 0, 0], [0, 0, 0], ["Ski the slalom"]], ["board", [5.6, 0, 0], [0, 0, 0], ["Ride the board park"]], ["sled", [7.5, 0, 0], [0, 0, 0], ["Race a snowmobile"]], ["festival", [-29, -6, 2.4], [-26, -24, 1.4], []], ["chair", [16, 0, 0], [0, 0, 0], ["chair"]], ["summit", [3, 126, 29.4], [0, 60, 14], []], ["hire", [-13, -44.4, 2.5], [-25, -50, 1.2], ["dress"]]])
    print(len(GOALS), "goals")
    W.finish()
    W.shots([
        ("mountain", (-70, -110, 48), (6, 10, 8), 30, []),
        ("mountain_cutaway", (-74, -78, 74), (2, 40, 6), 30, [HR, H, LR]),
        ("lodge_front", (-5, -86, 4), (1, -52, 5), 24, []),
        ("lodge_lobby", (8.6, -51, 3.2), (-3, -40, 1.2), 17, []),
        ("ski_hire", (-11, -42, 3.2), (-24, -50, 1.2), 17, []),
        ("weather_room", (-11, -40, 3.2), (-23, -33, 1.2), 17, []),
        ("melting_point", (11, -42.4, 3.4), (22, -49, 1.0), 17, []),
        ("games_lounge", (11, -39.8, 3.2), (23, -34, 1.0), 17, []),
        ("from_the_snow", (-4, -27, 3), (0, 50, 12), 20, []),
        ("ice_festival", (-6, -6, 5), (-28, -20, 1), 22, []),
        ("snowmobile_track", (4, 13, 7), (24, -10, .5), 22, []),
        ("board_park", (36, 108, 30), (28, 60, 11), 24, []),
        ("summit", (8, 127.6, 30), (-8, 80, 18), 20, []),
        ("summit_hut", (-7.6, 118.8, 28.6), (-14, 123.4, 27.2), 17, []),
    ])


main()
