"""Avalon Museum of Science: electricity theatre, robotics lab, physics hall and giant kinetic sculptures.

A civic hall in the manner of Union Station, with every room furnished and every exhibit working.
The moving nodes and controls are listed in ScienceMuseum.layout.json, which StoryAttractions/demo reads.
Run: blender --background --factory-startup --python-exit-code 1 --python build_science_museum.py [-- none | view names]
"""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from story_props import *

W = World("ScienceMuseum", Path(__file__).resolve().parent)
M, R, S = "Museum", "Museum_Roof", "Grounds"
F = .6                                                     # museum floor above the plaza
H, A = 6.0, 12.0                                           # wing and atrium heights
win = lambda at, w=2.4, z0=1.4, z1=4.4: dict(at=at, w=w, z0=z0, z1=z1, kind="win")
GOALS = []
BLUE = "g:9fd8ff"


def exhibit(kind, at, text, tick, **kw):
    GOALS.append(tick)
    return W.thing(kind, at, text, tick=tick, **kw)


def robot(name, at, turn=0, c=TEAL, act="idle", pose=STAND, scale=1.0, hat=None):
    """A workshop robot with the same pivots as a resident, so it can use the same motions."""
    W.node(name, None, at, turn)
    p = Pen(); p.cbox(0, 0, .04, .36, .26, .16, COAL, .03)
    W.node(name + "_Hips", p, (0, 0, pose["hips"] * scale), parent=name)
    W.nodes[-1]["mat"] = W.nodes[-1]["mat"] @ Matrix.Scale(scale, 4)
    p = Pen()
    p.cbox(0, 0, .3, .5, .34, .42, c, .05); p.cyl(0, 0, .1, .16, .1, STEEL, 10); p.cyl(0, 0, .5, .58, .06, STEEL, 8)
    p.cbox(0, .175, .33, .3, .03, .2, CREAM, .01)
    for k in range(3):
        p.disc(-.09 + k * .09, .195, .37, .026, .02, (RED, AMBER, LEAF)[k], n=10)
    p.box(0, .192, .28, .22, .012, .03, INK)
    for s in (-1, 1):
        p.ball(s * .29, 0, .42, .09, STEEL, 10, 6)
    W.node(name + "_Chest", p, (0, 0, 0), parent=name + "_Hips")
    p = Pen()
    p.cbox(0, 0, .2, .46, .38, .34, c, .06); p.cbox(0, .185, .2, .36, .04, .2, INK, .02)
    for s in (-1, 1):
        p.disc(s * .09, .212, .22, .055, .02, "g:8fe9f2", n=14); p.cyl(s * .245, 0, .16, .24, .05, STEEL, 8)
    p.box(0, .212, .13, .12, .012, .018, "g:8fe9f2")
    if hat:
        p.cyl(0, 0, .37, .39, .27, hat, 16); p.cyl(0, 0, .39, .6, .18, hat, 16)
    else:
        p.cyl(0, 0, .37, .52, .015, STEEL, 6); p.ball(0, 0, .55, .045, RED, 8, 6)
    W.node(name + "_Head", p, (0, 0, .56), parent=name + "_Chest")
    for i, s in enumerate((-1, 1)):
        t = "LR"[i]
        p = Pen(); p.rod((0, 0, 0), (0, 0, -.27), .05, STEEL, 8); p.ball(0, 0, -.27, .07, c, 9, 6)
        W.node(f"{name}_Arm_{t}", p, (s * .31, 0, .42), parent=name + "_Chest", rot=(radians(pose["arm"][i]), radians(-5 * s)))
        p = Pen(); p.rod((0, 0, 0), (0, 0, -.2), .055, c, 8)
        for q in (-1, 1):
            p.box(0, q * .04, -.27, .05, .025, .13, STEEL, tilt_x=.2 * q)
        W.node(f"{name}_Fore_{t}", p, (0, 0, -.27), parent=f"{name}_Arm_{t}", rot=(radians(pose["fore"][i]), 0))
        p = Pen(); p.rod((0, 0, 0), (0, 0, -.36), .055, STEEL, 8); p.ball(0, 0, -.36, .075, c, 9, 6)
        W.node(f"{name}_Leg_{t}", p, (s * .11, 0, 0), parent=name + "_Hips")
        p = Pen(); p.rod((0, 0, 0), (0, 0, -.36), .06, c, 8); p.cbox(0, .05, -.39, .17, .3, .1, COAL, .02)
        W.node(f"{name}_Calf_{t}", p, (0, 0, -.36), parent=f"{name}_Leg_{t}")
    W.lay["people"].append(dict(node=name, at=list(at), act=act, pose="stand", arm=list(pose["arm"]), fore=list(pose["fore"]), robot=True))
    W.hard(at[0], at[1], at[2], .55, .5, 1.7 * scale)


def shade(v):
    return Vector(v)


# ---------------------------------------------------------------- building
def shell():
    out = "cfc09c"
    m, r = W.pen(M), W.pen(R)
    m.slabs(-30.4, 30.4, -20.4, 20.4, -F, -.06, STONE)
    # west wing, east wing, atrium
    wall(W, M, (-30, -20), (-10, -20), h=H, out=out, holes=[win(4, 3), win(10, 3), win(16, 3)])
    wall(W, M, (10, -20), (30, -20), h=H, out=out, holes=[win(4, 3), win(10, 3), win(16, 3)])
    wall(W, M, (30, -20), (30, 20), h=H, out=out, holes=[win(8), win(14), win(28), win(36)])
    wall(W, M, (30, 20), (10, 20), h=H, out=out, holes=[win(5, 3), win(13, 3)])
    wall(W, M, (-10, 20), (-30, 20), h=H, out=out, holes=[win(5, 3), win(15, 3)])
    wall(W, M, (-30, 20), (-30, -20), h=H, out=out, holes=[win(4), win(10), win(22), win(30)])
    wall(W, M, (-10, -20), (10, -20), h=A, out=out, t=.5, holes=[dict(at=4.4, w=2.2, z0=1.2, z1=4.4, kind="win"), dict(at=10, w=3.2, z1=3.6, kind="door", name="MuseumDoor", label="museum doors", col=NAVY), dict(at=15.6, w=2.2, z0=1.2, z1=4.4, kind="win"),
                                                               dict(at=4.4, w=2.2, z0=6, z1=9.6, kind="win"), dict(at=10, w=4.4, z0=5.4, z1=9.8, kind="win"), dict(at=15.6, w=2.2, z0=6, z1=9.6, kind="win")])
    wall(W, M, (10, 20), (-10, 20), h=A, out=out, t=.5, holes=[win(10, 4.4, 6.8, 9.8)])
    for x in (-10, 10):
        wall(W, M, (x, -20), (x, 20), h=H, both=True, holes=[dict(at=11, w=4.0, z1=3.9, kind="arch"), dict(at=36, w=3.2, z1=3.6, kind="arch")])
    wall(W, M, (-30, 4), (-10, 4), h=H, both=True); wall(W, M, (10, 4), (30, 4), h=H, both=True, holes=[dict(at=17, w=2.4, z1=3.2, kind="arch")])
    for s in (-1, 1):                                      # clerestory above the wing roofs
        a, b = ((-10, 20), (-10, -20)) if s < 0 else ((10, -20), (10, 20))
        wall(W, M, a, b, z=H, h=A - H, out=out, dado=None, holes=[dict(at=5 + k * 6, w=3, z0=2.9, z1=5.0, kind="win") for k in range(6)])
    tiles(W, M, -10, 10, -20, 20, 0, CREAM, NAVY, 1.25, border=GOLD)
    m.ring(0, -14, .0, 2.4, .05, GOLD, n=40); m.cyl(0, -14, .0, .012, 2.35, TEAL, 40); m.cyl(0, -14, .012, .02, 1.7, CREAM, 40)
    for k in range(3):
        a = k * pi / 3
        pts = [Vector((1.5 * cos(q) * cos(a) - .55 * sin(q) * sin(a), -14 + 1.5 * cos(q) * sin(a) + .55 * sin(q) * cos(a), .03)) for q in (i * tau / 30 for i in range(31))]
        for p, q in zip(pts, pts[1:]):
            m.rod(p, q, .03, NAVY, 4)
    m.cyl(0, -14, .02, .05, .25, RED, 16)
    planks(W, M, -30, -10, -20, 4, c=CLAY); tiles(W, M, -30, -10, 4, 20, 0, CREAM, ROSE, .9)
    planks(W, M, 10, 30, -20, 4, across=True); tiles(W, M, 10, 30, 4, 20, 0, "dfe5e4", "c3d0cf", 1.0)
    for x0, x1, y0, y1 in ((-30, -10, -20, 4), (-30, -10, 4, 20), (10, 30, -20, 4), (10, 30, 4, 20)):
        ceiling(W, R, x0, x1, y0, y1, H, 2.2)
        for x in (x0 + 5, x1 - 5):
            for y in ((y0 + y1) / 2 - 4.2, (y0 + y1) / 2 + 4.2):
                brass_lamp(W, R, x, y, H, 1.6, 12, .9)
    for s in (-1, 1):
        hip(W, R, s * 20.2, 0, H + .12, 19.6, 40, 3.0)
    # atrium roof: plaster edges and a long glazed lantern
    ceiling(W, R, -10, -5, -20, 20, A, 2.4); ceiling(W, R, 5, 10, -20, 20, A, 2.4); ceiling(W, R, -5, 5, -20, -15, A, 2.4, along="x"); ceiling(W, R, -5, 5, 15, 20, A, 2.4, along="x")
    W.hard(0, 0, A, 10, 30, .12)
    for s in (-1, 1):
        r.slabs(*sorted((s * 10.5, s * 4.8)), -20.6, 20.6, A + .12, A + .4, ROOFGREEN); r.slabs(*sorted((s * 10.8, s * 10.1)), -20.8, 20.8, A - .1, A + .55, CREAM)
        r.surface([[(0, y, A + 2.6), (s * 5, y, A + .4), (s * 5, y, A + .44), (0, y, A + 2.64)] for y in (-15, 15)], CLEAR)
        r.slabs(*sorted((s * 5.2, s * 4.8)), -15.2, 15.2, A - .05, A + .6, CREAM)
        for k in range(11):
            y = -15 + k * 3
            r.rod((0, y, A + 2.6), (s * 5, y, A + .4), .07, TEAK, 5)
        for t in (.33, .66):
            r.rod((s * 5 * t, -15, A + 2.6 - 2.2 * t), (s * 5 * t, 15, A + 2.6 - 2.2 * t), .05, TEAK, 5)
    r.rod((0, -15.2, A + 2.65), (0, 15.2, A + 2.65), .12, GOLD, 6)
    for y in (-15, 15):
        r.surface([[(-5, y + d, A + .4), (5, y + d, A + .4), (0, y + d, A + 2.6)] for d in (-.04, .04)], CLEAR)
    for y0, y1 in ((-20.8, -15), (15, 20.8)):
        r.slabs(-5, 5, y0, y1, A + .12, A + .4, ROOFGREEN)
    quoins(W, M, [(x, y) for x in (-30, 30) for y in (-20, 20)], 0, H)
    # portico
    m.slabs(-10.6, 10.6, -26, -20, -F, 0, STONE); W.hard(0, -23, -F, 21.2, 6, F)
    for k in range(4):
        m.slabs(-10.6, 10.6, -26 - .4 * (k + 1), -26 - .4 * k, -F, -.15 * (k + .0) - .15 + .0, STONE)
    W.col.surface([[(x, -27.9, -F - .02), (x, -26, 0), (x, -26, -.5), (x, -27.9, -F - .3)] for x in (-10.6, 10.6)], INK)
    for k in range(6):
        x = -8.6 + k * 3.44
        column(m, x, -25, 0, 8.6, .45, CREAM, 16); W.hard(x, -25, 0, 1.0, 1.0, 4)
    r.slabs(-10.2, 10.2, -26, -20.2, 8.6, 9.9, CREAM); r.slabs(-10.5, 10.5, -26.3, -20.2, 9.9, 10.25, CREAM)
    r.slabs(-9.6, 9.6, -26.08, -25.9, 8.85, 9.65, NAVY)
    r.text("MUSEUM OF SCIENCE", 0, -26.1, 9.25, .78, GOLD, "-y", fit=18.4)
    for k in range(32):
        r.box(-10 + k * .645, -26.12, 9.8, .28, .2, .16, CREAM)
    r.surface([[(-10.9, y, 10.25), (10.9, y, 10.25), (0, y, 14.2)] for y in (-26.5, -15)], ROOFGREEN); r.surface([[(-9.6, y, 10.32), (9.6, y, 10.32), (0, y, 13.75)] for y in (-26.62, -26.52)], CREAM)
    r.disc(0, -26.66, 11.65, 1.0, .1, NAVY, n=24); r.ring(0, -26.72, 11.65, 1.0, .07, GOLD, "y", 24)
    for k in range(3):
        a = k * pi / 3
        pts = [Vector((.82 * cos(q) * cos(a) - .3 * sin(q) * sin(a), -26.76, 11.65 + .82 * cos(q) * sin(a) + .3 * sin(q) * cos(a))) for q in (i * tau / 20 for i in range(21))]
        for p, q in zip(pts, pts[1:]):
            r.rod(p, q, .03, GOLD, 4)
    for x, c, t in ((-22, RED, "SPARKS FLY DAILY"), (22, TEAL, "ROBOTS WELCOME")):
        board(m, t, x, -20.3, 5.3, 9, .8, c)
    for x, t, c in ((-6.0, "ELECTRICITY", RED), (6.0, "PHYSICS", TEAL)):
        m.slabs(x - 1.0, x + 1.0, -20.5, -20.42, 4.75, 5.9, c)
        m.text(t, x, -20.56, 5.3, .3, CREAM, "-y", fit=1.8)
    W.room("Museum portico", -11, 11, -28, -20, -1, 8)
    W.room("Great hall", -10, 10, -20, 20, -.5, 4.9); W.room("Kinetic gallery", -10, 10, 8, 20, 4.9, 12)
    W.room("Electricity theatre", -30, -10, -20, 4, -.5, 6); W.room("Physics hall", 10, 30, -20, 4, -.5, 6)
    W.room("Robotics lab", 10, 30, 4, 20, -.5, 6); W.room("Photon cafe", -30, -10, 4, 20, -.5, 6)


# ---------------------------------------------------------------- great hall
def timed(pts, up=1.1, flat=1.6, down=3.2):
    """Arrival times along a ball track: slow on the hoist, quick downhill."""
    t = [0.0]
    for a, b in zip(pts, pts[1:]):
        L = (b - a).length
        s = (b.z - a.z) / max(L, 1e-6)
        t.append(t[-1] + L / (up if s > .5 else flat + (down - flat) * min(1, max(0, -s * 3))))
    return t


def rails(m, pts, c=GOLD, gap=.09):
    side = []
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)])
        n = Vector((d.y, -d.x, 0))
        n = n.normalized() if n.length > 1e-4 else Vector((1, 0, 0))
        side.append((p + n * gap - Vector((0, 0, .09)), p - n * gap - Vector((0, 0, .09))))
    for (a, b), (c1, d1) in zip(side, side[1:]):
        m.rod(a, c1, .022, c, 5); m.rod(b, d1, .022, c, 5)
    for i in range(0, len(side), 5):
        m.rod(*side[i], .016, c, 4)


def hall():
    m = W.pen(M)
    # ticket desk
    counter(W, M, 0, -8.8, 0, 0, 5, .9, NAVY); board(m, "TICKETS ARE FREE", 0, -9.35, 1.62, 3.2, .42)
    for s in (-1, 1):
        m.cyl(s * 1.5, -9.3, 1.1, 1.45, .03, GOLD, 8)
    person(W, "Guide_Beatriz", (0, -7.6, 0), 180, SERVE, "idle", ["Welcome to the Avalon Museum of Science. Everything here wants to be touched.", "Work every exhibit and your badge lights up. There are twenty five.", "Sparks to the west, gravity to the east, robots behind gravity, coffee behind sparks."], "Beatriz, front desk", Shirt=7, Outer=2, OuterColor=TEAL, Coat="fff4da", Knit="bd3f2d", Leg=2, Pants=NAVY, Cut=4, Hair="302428", Skin="bf7651", Specs=1)
    for x, t in ((-4.4, "< ELECTRICITY   CAFE"), (4.4, "PHYSICS   ROBOTICS >")):
        board(m, t, x * 1.2, -8.9, 2.9, 4.2, .5, TEAL, CREAM)
        for s in (-1, 1):
            m.cyl(x * 1.2 + s * 1.9, -8.9, 0, 2.7, .05, GOLD, 8); W.hard(x * 1.2 + s * 1.9, -8.9, 0, .15, .15, 2.7)
    for s in (-1, 1):
        bench(W, M, s * 7.8, -16.5, 0, -90 * s); plant(W, M, s * 9, -18.9, 0, 2.2, NAVY); plant(W, M, s * 9, -12.4, 0, 1.8, NAVY)
    # hanging wave sculpture
    q = Pen(); q.ball(0, 0, 0, .16, GOLD, 10, 7); q.rod((0, 0, .1), (0, 0, 3.4), .006, STEEL, 4)
    mesh, names = None, []
    for i in range(14):
        for j in range(6):
            n = f"Wave_{i}_{j}"
            mesh = W.node(n, None if mesh else q, (-6.5 + i, -16.5 + j * 1.1, 7.2), mesh=mesh)
            names.append(n)
    W.run("wave", nodes=names, amp=.75, hz=.22, kx=.55, ky=.35)
    W.pen(R).slabs(-7, 7, -17, -10.5, 11.2, 11.32, TEAK); exhibit("toggle", (0, -17.8, 1.0), "Change the wave", "Wave sculpture", off="Change it back", boost=["wave", 2.4], sound="chime", reach=2.4, words="Eighty four brass spheres, one sine wave. Each hangs a moment behind its neighbour.")
    label(m, "THE SWELL", 1.6, -18.3, 0, "-y", 1.2, "84 spheres, one wave")
    # ball machine
    bx, by = -4.4, -.5
    m.cyl(bx, by, 0, .3, 2.6, NAVY, 28); m.cyl(bx, by, .3, .36, 2.45, TEAK, 28)
    for k in range(4):
        a = k * tau / 4 + .4
        m.rod((bx + 2.3 * cos(a), by + 2.3 * sin(a), .3), (bx + 2.3 * cos(a), by + 2.3 * sin(a), 8.2), .05, RED, 8)
    m.ring(bx, by, 8.2, 2.3, .06, RED, n=32); m.ring(bx, by, 4.4, 2.3, .04, RED, n=32)
    for s in (0, pi / 2):
        m.rod((bx + 2.3 * cos(s + .4), by + 2.3 * sin(s + .4), 8.2), (bx - 2.3 * cos(s + .4), by - 2.3 * sin(s + .4), 8.2), .04, RED, 6)
    for x in (.16, -.16):
        m.rod((bx + x, by, .4), (bx + x, by, 8.0), .035, STEEL, 6)
    V = Vector
    helix = [V((bx + (1.0 + .95 * min(1, k / 12)) * cos(k * .26), by + (1.0 + .95 * min(1, k / 12)) * sin(k * .26), 7.6 - k * .058)) for k in range(0, 112)]
    a = helix[-1]
    path = [V((bx, by, .62)), V((bx, by, 7.75))] + helix + [V((bx + (a.x - bx) * .6, by + (a.y - by) * .6, .85)), V((bx, by, .62))]
    rails(m, path[2:], GOLD)
    ball = Pen(); ball.ball(0, 0, 0, .11, RED, 10, 7); ball2 = Pen(); ball2.ball(0, 0, 0, .11, AMBER, 10, 7)
    m1 = m2 = None
    names = []
    for k in range(14):
        n = f"RollA_{k}"; names.append(n)
        if k % 2:
            m1 = W.node(n, None if m1 else ball, (bx, by, 1 + k * .4), mesh=m1)
        else:
            m2 = W.node(n, None if m2 else ball2, (bx, by, 1 + k * .4), mesh=m2)
    W.run("path", nodes=names, pts=[list(p) for p in path], time=timed(path), name="balls")
    for k in range(5):                                     # chime bars struck by the helix
        a = .5 + k * 1.2
        z = 7.4 - ((a + tau * (k % 3)) / .26) * .058
        m.box(bx + 2.14 * cos(a), by + 2.14 * sin(a), z - .25, .06, .3, .5, (RED, AMBER, TEAL, ROSE, OLIVE)[k], tilt_z=a)
    big = Pen(); big.ring(0, 0, 0, .75, .05, GOLD, "x", 22)
    for k in range(6):
        c = k * tau / 6
        big.rod((0, 0, 0), (0, .75 * cos(c), .75 * sin(c)), .025, GOLD, 5); big.ball(0, .75 * cos(c), .75 * sin(c), .1, (RED, TEAL)[k % 2], 8, 5)
    W.node("MachineWheel", big, (bx + 2.5, by - .2, 2.1)); W.run("spin", node="MachineWheel", axis="x", rate=1.3)
    for k in range(10):
        a = k * tau / 10
        W.hard(bx + 2.35 * cos(a), by + 2.35 * sin(a), 0, .5, 1.6, 1.2, degrees_(a))
    exhibit("toggle", (bx, by - 2.9, 1.0), "Crank the ball machine", "Ball machine", off="Ease off the crank", boost=["balls", 2.2], sound="rattle", reach=2.4, words="Fourteen balls, seven metres of climb, and gravity does the rest for nothing.")
    label(m, "PERPETUAL COMMOTION", bx - 1.6, by - 3.1, 0, "-y", 1.5, "It is not perpetual. There is a motor.")
    # Foucault pendulum
    px, py = 4.4, -.5
    m.cyl(px, py, 0, .16, 2.5, NAVY, 32); m.cyl(px, py, .16, .2, 2.3, CREAM, 32)
    for k in range(24):
        a = k * tau / 24
        m.box(px + 2.05 * cos(a), py + 2.05 * sin(a), .205, .22, .03, .012, NAVY, tilt_z=a)
    m.ring(px, py, .62, 2.42, .04, GOLD, n=36)
    for k in range(12):
        a = k * tau / 12
        m.rod((px + 2.42 * cos(a), py + 2.42 * sin(a), .16), (px + 2.42 * cos(a), py + 2.42 * sin(a), .62), .025, GOLD, 5); W.hard(px + 2.3 * cos(a), py + 2.3 * sin(a), 0, .4, 1.3, 1.2, degrees_(a))
    pen = Pen(); pen.rod((0, 0, 0), (0, 0, -10.7), .012, STEEL, 5); pen.ball(0, 0, -10.95, .32, GOLD, 18, 12); pen.lathe([(-11.45, .004, .004), (-11.25, .06, .06)], GOLD, 10)
    W.node("Foucault", pen, (px, py, 11.75)); W.pen(R).box(px, py, 11.85, .8, .8, .3, NAVY)
    peg = Pen(); peg.cyl(0, 0, 0, .26, .025, RED, 7, .015)
    mesh, pegs = None, []
    for k in range(24):
        a = (k + .5) * tau / 24
        mesh = W.node(f"Peg_{k}", None if mesh else peg, (px + 1.72 * cos(a), py + 1.72 * sin(a), .2), k * 15 + 7.5, mesh=mesh); pegs.append(f"Peg_{k}")
    W.run("foucault", node="Foucault", nodes=pegs, deg=9.0, hz=.15)
    exhibit("pegs", (px, py - 2.9, 1.0), "Stand the pegs up again", "Foucault pendulum", nodes=pegs, reach=2.4, sound="click", words="The pendulum never turns. The floor does, and the museum with it.")
    label(m, "THE EARTH TURNS", px + 1.6, py - 3.1, 0, "-y", 1.4, "Foucault, 1851")
    # balcony, stair and lift
    B = "Balcony"
    b = W.pen(B)
    b.slabs(-10, 10, 12, 20, 4.86, 5.14, CREAM); planks(W, B, -10, 10, 12, 20, 5.2); b.slabs(-10, 10, 11.85, 12.0, 4.8, 5.3, TEAK)
    for k in range(9):
        b.box(-8 + k * 2, 16, 4.77, .16, 8, .18, TEAK)
    for x in (-5, 0, 5):
        column(b, x, 12.4, 0, 4.86, .22); W.hard(x, 12.4, 0, .5, .5, 4.8)
    stairs(W, M, -8.85, 2.6, 0, 5.2, 9.4, 1.9, carpet=RED, rails=(0, 1))
    railing(W, B, (-7.8, 12.1), (7.5, 12.1), 5.2, GOLD, INK)
    lift(W, M, 8.65, 10.95, 1.9, 5.2)
    W.light(-5, 16, 3.9, 1.1, 8); W.light(5, 16, 3.9, 1.1, 8); W.light(0, 0, 9, 2.4, 16); W.light(0, -14, 5.5, 1.6, 12); W.light(0, 16, 9.5, 2.0, 12)
    # gift shop below the balcony
    counter(W, M, -4.6, 15.4, 0, 0, 3.4, .7, TEAL); board(m, "GIFT SHOP", -4.6, 14.98, 1.55, 2.2, .36, RED)
    person(W, "Shopkeeper", (-4.6, 16.3, 0), 180, SERVE, "idle", ["The glow stars are real. The freeze dried ice cream is a warning."], "Theo, gift shop", Shirt=9, Coat="eba952", Trim="1a3958", Leg=1, Cut=0, Hair="a34a28", Skin="ffc99c")
    for x in (-8, -5.6, -3.2, 3.2, 5.6, 8):
        with W.place(x, 19.4, 0, 0):
            m.box(0, .12, 1.2, 2.0, .06, 2.4, NAVY); W.hard(0, 0, 0, 2.0, .6, 2.4)
            for j in range(4):
                m.box(0, -.06, .25 + j * .6, 2.0, .4, .05, TEAK)
                for k in range(5):
                    c = (RED, AMBER, TEAL, ROSE, "e8834a")[(k + j) % 5]
                    xx = -.76 + k * .38
                    (m.ball(xx, -.06, .4 + j * .6, .12, c, 9, 6) if (k + j) % 3 == 0 else m.cbox(xx, -.06, .4 + j * .6, .2, .2, .24, c, .03) if (k + j) % 3 == 1 else m.spin(xx, -.06, .28 + j * .6, [(0, .12), (.1, .12), (.3, .02)], c, 8))
    W.thing("taste", (-4.6, 14.6, 1.1), "Browse the shop", items=["a glow in the dark star", "a pocket Newton's cradle", "freeze dried ice cream", "a tiny jar of vacuum, contents not included"], verb="You buy", sound="coin", reach=2.0)
    # kinetic gallery on the balcony
    sun, ox, oy, oz = Pen(), 0, 16.2, 7.4
    b.cyl(ox, oy, 5.2, 5.5, 1.1, NAVY, 24); b.cyl(ox, oy, 5.5, 7.2, .06, GOLD, 8); W.hard(ox, oy, 5.2, 1.8, 1.8, 1.6)
    sun.ball(0, 0, 0, .42, "g:ffd27a", 16, 10); W.node("OrrerySun", sun, (ox, oy, oz))
    W.light(ox, oy, oz, 1.2, 7, "ffd27a")
    for k, (d, rr, c, rate) in enumerate(((.75, .08, STEEL, 1.6), (1.1, .13, "e8b070", 1.15), (1.55, .14, "3f86a8", .8), (2.0, .11, RED, .6), (2.65, .28, "d9a878", .33), (3.3, .22, "e3c987", .2))):
        p = Pen(); p.rod((0, 0, 0), (d, 0, 0), .014, GOLD, 5); p.rod((d, 0, 0), (d, 0, .1), .014, GOLD, 5); p.ball(d, 0, .1, rr, c, 12, 8)
        if k == 5:
            p.lathe([(.09, .34, .34, 0, d), (.11, .46, .46, 0, d), (.12, .34, .34, 0, d)], "c9a860", 20)
        W.node(f"Planet_{k}", p, (ox, oy, oz - .55 - .06 * k), k * 57); W.run("spin", node=f"Planet_{k}", axis="y", rate=rate, name="orrery")
    moon = Pen(); moon.rod((0, 0, 0), (.28, 0, .06), .01, GOLD, 4); moon.ball(.28, 0, .06, .045, CREAM, 8, 5)
    W.node("PlanetMoon", moon, (1.55, 0, .1), parent="Planet_2"); W.run("spin", node="PlanetMoon", axis="y", rate=4.0, name="orrery")
    exhibit("toggle", (0, 14.0, 6.3), "Hurry the planets", "Orrery", off="Let them drift", boost=["orrery", 4.0], sound="chime", reach=2.4, words="A year in six seconds.")
    label(b, "ORRERY", 1.5, 14.2, 5.2, "-y", .9, "Six planets in brass")
    gears = [(-6.6, 8.2, 1.2, 16, RED), (-4.55, 7.36, 1.0, 13.33, AMBER), (-2.9, 8.6, 1.05, 14, TEAL)]
    gears = [(-7.2, 7.6, 1.2, 18, RED), (-5.45, 8.55, .8, 12, GOLD), (-4.0, 7.6, .93, 14, TEAL)]
    spins, sg = [], 1
    for side in (1, -1):
        rate = .8
        for k, (x, z, rr, n, c) in enumerate(gears):
            g = Pen()
            rows = []
            for y in (-.09, .09):
                row = []
                for t in range(n):
                    for q, rad in ((-.28, rr - .08), (-.16, rr + .09), (.16, rr + .09), (.28, rr - .08)):
                        a = (t + q) * tau / n
                        row.append((rad * cos(a), y, rad * sin(a)))
                rows.append(row)
            g.surface(rows, c); g.disc(0, -.1, 0, .16, .26, NAVY, n=12); g.ring(0, -.12, 0, rr * .62, .04, CREAM, "y", 18)
            for t in range(5):
                a = t * tau / 5; g.disc(rr * .38 * cos(a), -.1, rr * .38 * sin(a), .09, .03, CREAM, n=10)
            nm = f"Gear_{'WE'[side < 0]}_{k}"
            W.node(nm, g, (x * side, 19.35, z)); spins.append([nm, "z", side * rate * (1 if k % 2 == 0 else -1) * gears[0][3] / n])
    exhibit("toggle", (-5.6, 18.6, 6.3), "Turn the great gears", "Great gears", off="Stop the gears", spin=spins, sound="rattle", reach=2.6, words="Big wheel slow, small wheel quick. The teeth always agree.")
    label(b, "GREAT GEARS", -7.6, 18.2, 5.2, "-y", 1.2, "18 : 12 : 14")
    for x in (-3, 3):
        bench(W, B, x, 13.2, 5.2, 180)
    guest(W, "Visitor_1", (-2.4, -4.2, 0), 30, STAND, "idle"); guest(W, "Visitor_2", (-7.4, -2.6, 0), -70, WAVE, "wave", scale=.78); guest(W, "Visitor_3", (2.6, -4.0, 0), -20, HOLD, "idle"); guest(W, "Visitor_4", (2.6, 15.4, 5.2), 80, STAND, "idle"); guest(W, "Visitor_5", (6.6, -14.8, 0), 120, STAND, "idle")


def degrees_(a):
    return a * 180 / pi


# ---------------------------------------------------------------- electricity theatre
def electricity():
    m = W.pen(M)
    m.slabs(-28, -13, -19.4, -12.6, 0, .35, NAVY); m.slabs(-28.06, -12.94, -19.4, -12.54, .33, .4, GOLD); W.hard(-20.5, -16, 0, 15, 6.8, .4)
    railing(W, M, (-28, -12.6), (-13, -12.6), .4, GOLD, INK)
    for x in (-28, -13):
        railing(W, M, (x, -19.5), (x, -12.6), .4, GOLD, INK)
    for k, x in enumerate((-25, -16)):                     # the twin coils
        m.cyl(x, -16, .4, .75, 1.0, TEAK, 20)
        for j in range(6):
            m.ring(x, -16, .85 + j * .07, .55 + j * .07, .025, "m:c9763f", n=28)
        m.cyl(x, -16, .75, 3.3, .24, "m:c9763f", 18)
        for j in range(16):
            m.cyl(x, -16, .9 + j * .145, .925 + j * .145, .248, "s:7a3f28", 16)
        m.ring(x, -16, 3.55, .58, .2, CHROME, n=24); m.cyl(x, -16, 3.3, 3.6, .3, CHROME, 14); m.ball(x, -16, 3.75, .14, CHROME, 10, 7)
        W.light(x, -16, 3.6, 2.2, 10, "b9a8ff", node="TeslaGlow")
    W.node("TeslaGlow", _glow([(-25, -16, 3.55), (-16, -16, 3.55)]), (0, 0, 0), hide=True)
    for x in (-22.4, -20.5, -18.6):
        m.cyl(x, -18, .4, 1.5, .05, STEEL, 8); m.ball(x, -18, 1.6, .16, CHROME, 12, 8)
    counter(W, M, -20.5, -10.9, 0, 180, 1.8, .6, RED, glow=False, h=.95)
    m.cyl(-20.5, -10.95, 1.02, 1.1, .16, INK, 14); m.spin(-20.5, -10.95, 1.1, [(0, .12), (.08, .12), (.12, .05)], RED, 14)
    exhibit("tesla", (-20.5, -10.6, 1.1), "Press the big red button", "Tesla coils", pts=[[-25, -16, 3.55], [-16, -16, 3.55]], ends=[[-22.4, -18, 1.6], [-20.5, -18, 1.6], [-18.6, -18, 1.6], [-27.6, -18.9, 4.6], [-13.4, -18.6, 4.4], [-20.5, -15, 5.7]], show=["TeslaGlow"], reach=2.0, sound="zap", words="One million volts, mostly showing off.")
    person(W, "Dr_Amara_Volt", (-18.3, -13.6, .4), 180, SERVE, "idle", ["Stay behind the rail. Lightning is friendly but it does not look where it is going.", "Resistance is not futile. Resistance is voltage divided by current."], "Dr. Amara Volt", Shirt=4, Outer=2, OuterColor=WHITE, Coat="369981", Leg=2, Pants=NAVY, Cut=13, Hair="241f28", Skin="73432f", Specs=1, scale=1.0)
    for x in (-25, -16):
        for y in (-8.6, -6.9):
            bench(W, M, x, y, 0, 0)
    guest(W, "Audience_1", (-25.4, -8.65, .02), 180, SIT, "clap"); guest(W, "Audience_2", (-16.3, -6.95, .02), 180, SIT, "clap"); guest(W, "Audience_3", (-24.4, -6.95, .02), 180, SIT, "idle")
    board(m, "ELECTRICITY THEATRE", -20.5, -19.75, 4.95, 9, .9, RED, face="+y")
    # Jacob's ladder
    m.cbox(-28.8, -2.6, .5, .8, 1.2, 1.0, NAVY, .04); W.hard(-28.8, -2.6, 0, .9, 1.3, 2.9)
    for s in (-1, 1):
        m.rod((-28.8, -2.6 + s * .06, 1.0), (-28.8, -2.6 + s * .34, 2.7), .022, "m:c9763f", 7); m.cyl(-28.8, -2.6 + s * .06, .98, 1.12, .06, CREAM, 10)
    m.box(-28.38, -2.6, 1.9, .02, 1.1, 1.7, CLEAR)
    exhibit("ladder", (-28.0, -2.6, 1.2), "Feed the Jacob's ladder", "Jacob's ladder", base=[-28.8, -2.6, 1.15], top=[-28.8, -2.6, 2.65], off="Switch it off", gap=[.06, .33], sound="buzz", reach=1.9, words="Hot air rises and carries the spark with it.")
    label(m, "JACOB'S LADDER", -28.6, -1.2, 0, "+x", 1.2, "Hot air climbs")
    # Van de Graaff with a volunteer
    m.cyl(-26.6, 1.8, 0, .5, .55, NAVY, 18); m.cyl(-26.6, 1.8, .5, 1.5, .14, CREAM, 14); m.ball(-26.6, 1.8, 1.85, .46, CHROME, 20, 14); W.hard(-26.6, 1.8, 0, 1, 1, 2.2)
    m.cbox(-25.5, 1.8, .12, .8, .8, .24, TEAK, .03)
    person(W, "Volunteer_Pip", (-25.5, 1.8, .24), 180, dict(STAND, arm=(-4, 30), fore=(11, 30)), "idle", [], "Pip", Shirt=9, Coat="df9030", Leg=4, Pants="345784", Cut=17, Hair="a34a28", Skin="ffc99c", Shoe=5)
    hair, rnd = Pen(), random.Random(3)
    for k in range(46):
        a, t = k * 2.4, .25 + .75 * (k / 46)
        d = Vector((sin(t * 1.9) * cos(a), sin(t * 1.9) * sin(a) * .95 - .12, cos(t * 1.5))).normalized()
        hair.rod(d * .28 + Vector((0, 0, .18)), d * (.62 + rnd.random() * .12) + Vector((0, 0, .18)), .011, "a34a28", 4)
    W.node("StaticHair", hair, (0, 0, 0), parent="Volunteer_Pip_Head", hide=True)
    exhibit("toggle", (-26.0, .9, 1.2), "Charge up Pip", "Van de Graaff", off="Let Pip go", show=["StaticHair"], sound="buzz", reach=2.1, words="Every hair has the same charge, so every hair wants to leave.")
    label(m, "VAN DE GRAAFF", -24.4, 1.4, 0, "-y", 1.2, "400,000 volts, no harm")
    # plasma globe
    plinth(m, -21.6, 1.6, 0, .9, .9); W.hard(-21.6, 1.6, 0, 1, 1, 1.8); m.ball(-21.6, 1.6, 1.4, .5, "c:b7a3d8", 20, 14); m.ball(-21.6, 1.6, 1.4, .1, CHROME, 10, 7)
    exhibit("plasma", (-21.6, .9, 1.3), "Touch the plasma globe", "Plasma globe", base=[-21.6, 1.6, 1.4], radius=.48, sound="buzz", reach=1.9, words="The glow follows your hand because you are the easiest way to the ground.")
    # hand crank
    table(W, M, -17, 1.7, 0, 0, 2.6, .9, TEAK, NAVY, .9)
    m.cbox(-17.9, 1.7, 1.15, .5, .5, .42, RED, .04); m.rod((-18.2, 1.7, 1.2), (-18.1, 1.7, 1.2), .1, STEEL, 10)
    c = Pen(); c.rod((0, 0, 0), (0, -.14, 0), .03, STEEL, 7); c.rod((0, -.14, 0), (0, -.14, .26), .025, STEEL, 7); c.rod((0, -.14, .26), (0, -.3, .26), .035, TEAK, 8)
    W.node("CrankHandle", c, (-17.9, 1.44, 1.2))
    bulbs = []
    for k in range(6):
        x = -17.3 + k * .26
        m.cyl(x, 1.7, .95, 1.06, .045, GOLD, 8); m.ball(x, 1.7, 1.15, .085, "s:efe6cf", 10, 7)
        g = Pen(); g.ball(0, 0, 0, .1, "g:ffe08a", 10, 7); W.node(f"CrankBulb_{k}", g, (x, 1.7, 1.15), hide=True); bulbs.append(f"CrankBulb_{k}")
    exhibit("crank", (-17.4, .9, 1.1), "Crank the dynamo", "Hand dynamo", node="CrankHandle", nodes=bulbs, sound="rattle", reach=1.9, words="Six bulbs. That is what your breakfast can do.")
    label(m, "HAND DYNAMO", -15.1, 1.4, 0, "-y", 1.1, "Keep pressing")
    # circuit table
    table(W, M, -12.2, -1.4, 0, 90, 2.8, 1.0, CREAM, NAVY, .9)
    for k in range(3):
        y = -2.3 + k * .6
        m.box(-12.4, y, .96, .34, .16, .04, TEAK); m.box(-12.53, y, 1.0, .04, .1, .1, GOLD); m.box(-12.27, y, 1.0, .04, .1, .1, GOLD)
        q = Pen(); q.rod((0, 0, 0), (.27, 0, 0), .018, "m:c9763f", 6); q.ball(.29, 0, 0, .035, INK, 7, 5)
        W.node(f"Knife_{k}", q, (-12.53, y, 1.04), rot=(0, -1.0))
        W.thing("switch", (-12.5, y, 1.1), "Close switch " + "ABC"[k], off="Open switch " + "ABC"[k], node=f"Knife_{k}", swing=57.3, group="circuit", reach=.85)
        m.rod((-12.27, y, .96), (-12.27, y + .6, .96) if k < 2 else (-12.1, -.4, .96), .012, RED, 4)
    m.cyl(-12.1, -.35, .95, 1.08, .07, GOLD, 10); m.ball(-12.1, -.35, 1.22, .13, "s:efe6cf", 12, 8)
    g = Pen(); g.ball(0, 0, 0, .15, "g:ffe08a", 12, 8); W.node("CircuitLamp", g, (-12.1, -.35, 1.22), hide=True); W.light(-12.1, -.6, 1.5, 1.2, 5, node="CircuitLamp")
    GOALS.append("Circuit table")
    W.lay["info"]["groups"] = dict(circuit=dict(need=3, show=["CircuitLamp"], tick="Circuit table", words="All three closed: the current has a way round, so the lamp lights."))
    label(m, "MAKE A CIRCUIT", -13.2, .5, 0, "-y", 1.2, "Close all three")


def _glow(pts):
    g = Pen()
    for p in pts:
        g.ring(*p, .6, .23, "g:c9b8ff", n=24)
    return g


# ---------------------------------------------------------------- physics hall
def physics():
    m = W.pen(M)
    board(m, "PHYSICS HALL", 20, -19.75, 4.95, 7, .9, TEAL, face="+y")
    # Newton's cradle, three metres tall
    cx, cy = 15.2, -16
    m.cbox(cx, cy, .15, 4.6, 2.4, .3, NAVY, .05); W.hard(cx, cy, 0, 4.6, 2.4, 1.1)
    for j in (-1, 1):
        m.strand([(cx - 2.0, cy + j * .9, .3, .07), (cx - 2.0, cy + j * .9, 3.5, .07), (cx + 2.0, cy + j * .9, 3.5, .07), (cx + 2.0, cy + j * .9, .3, .07)], GOLD, 8)
    names, mesh = [], None
    for k in range(5):
        p = Pen()
        p.ball(0, 0, -2.5, .33, CHROME, 18, 12)
        for j in (-1, 1):
            p.rod((0, j * .9, 0), (0, 0, -2.2), .008, INK, 4)
        mesh = W.node(f"Cradle_{k}", None if mesh else p, (cx - 1.32 + k * .66, cy, 3.45), mesh=mesh); names.append(f"Cradle_{k}")
    exhibit("cradle", (cx, cy + 1.7, 1.0), "Swing a ball", "Newton's cradle", nodes=names, period=3.2, reach=2.4, words="Press again for two balls, then three. The same number always comes out the other side.")
    label(m, "NEWTON'S CRADLE", cx + 1.9, cy + 1.7, 0, "+y", 1.3, "Momentum in, momentum out")
    # pendulum wave
    cx, cy = 22.6, -17.6
    for s in (-1, 1):
        m.rod((cx + s * 2.7, cy - .5, 0), (cx + s * 2.7, cy, 3.8), .06, TEAK, 7); m.rod((cx + s * 2.7, cy + .5, 0), (cx + s * 2.7, cy, 3.8), .06, TEAK, 7)
    m.rod((cx - 2.8, cy, 3.8), (cx + 2.8, cy, 3.8), .07, TEAK, 8); W.hard(cx, cy, 0, 5.6, 1.6, 1.2)
    names, hz = [], []
    for k in range(13):
        f = (22 + k) / 60
        L = 9.81 / (tau * f) ** 2
        p = Pen(); p.rod((0, 0, 0), (0, 0, -L), .006, INK, 4); p.ball(0, 0, -L, .14, (RED, "e8834a", AMBER, LEAF, TEAL, "3f86a8", PLUM)[k % 7], 12, 8)
        W.node(f"PWave_{k}", p, (cx - 2.4 + k * .4, cy, 3.75)); names.append(f"PWave_{k}"); hz.append(f)
    exhibit("pendulums", (cx, cy + 1.5, 1.0), "Release the pendulums", "Pendulum wave", off="Catch them", nodes=names, hz=hz, reach=2.6, sound="chime", words="Thirteen lengths, thirteen tempos. In sixty seconds they all agree again.")
    label(m, "PENDULUM WAVE", cx + 2.4, cy + 1.6, 0, "+y", 1.3, "Meet again in 60 seconds")
    # drop tower
    tx, ty = 28.6, -17.4
    m.cyl(tx, ty, 0, .5, .6, NAVY, 18); m.cyl(tx, ty, 5.2, 5.5, .6, NAVY, 18); m.cyl(tx, ty, .5, 5.2, .5, CLEAR, 20); W.hard(tx, ty, 0, 1.1, 1.1, 5.5)
    for k in range(3):
        a = k * tau / 3 + .5
        m.rod((tx + .55 * cos(a), ty + .55 * sin(a), .5), (tx + .55 * cos(a), ty + .55 * sin(a), 5.2), .035, GOLD, 6)
    b = Pen(); b.ball(0, 0, 0, .15, INK, 12, 8); W.node("DropBall", b, (tx - .2, ty, .66))
    f = Pen(); f.surface([[(x * .09, y, .0 + .02 * x) for x in (-1, 1)] if abs(y) < .2 else [(x * .03, y, 0) for x in (-1, 1)] for y in (-.24, -.15, 0, .15, .24)], WHITE, closed=False, caps=False); f.rod((0, -.3, 0), (0, .24, 0), .008, TEAK, 4)
    W.node("DropFeather", f, (tx + .2, ty, .58))
    exhibit("drop", (tx - .2, ty + 1.0, 1.1), "Drop them in a vacuum", "Drop tower", nodes=["DropBall", "DropFeather"], rise=4.3, reach=2.0, words=["With air: the feather dawdles.", "No air: they land together. Try it again with the pump off."], sound="whoosh")
    label(m, "FEATHER AND BALL", tx - 1.2, ty + 1.2, 0, "+y", 1.2, "Who wins without air?")
    # gravity well
    gx, gy = 26.4, -9.6
    rows = [(.95 - .16 / max(.09, t) + .16, 1.7 * t) for t in (1, .85, .7, .55, .42, .3, .21, .15, .11)]
    m.surface([[(gx + rr * cos(k * tau / 32), gy + rr * sin(k * tau / 32), z) for k in range(32)] for z, rr in rows], "s:3d4f86", caps=False)
    m.ring(gx, gy, .97, 1.72, .07, GOLD, n=36)
    for t in (.85, .7, .55, .42, .3):
        z = .95 - .16 / t + .16
        m.ring(gx, gy, z + .015, 1.7 * t, .01, CREAM, n=32)
    m.cyl(gx, gy, 0, .9, 1.62, NAVY, 28, 1.7); W.hard(gx, gy, 0, 2.5, 2.5, 1.0); W.hard(gx, gy, 0, 2.5, 2.5, 1.0, 45)
    names = []
    for k in range(4):
        b = Pen(); b.ball(0, 0, 0, .07, (RED, AMBER, CREAM, LEAF)[k], 10, 7); W.node(f"Well_{k}", b, (gx + 1.5, gy, 1.06), hide=True); names.append(f"Well_{k}")
    exhibit("well", (gx - 1.9, gy, 1.0), "Roll a ball into the well", "Gravity well", nodes=names, base=[gx, gy, .95], radius=1.6, reach=2.2, sound="rattle", words="Closer means faster. Planets know this already.")
    label(m, "GRAVITY WELL", gx - 1.9, gy + 1.5, 0, "-x", 1.2, "Orbits, hurried")
    # brachistochrone race
    ry, x0, x1, zt, zb = 2.6, 12.2, 18.2, 2.7, .9
    tracks = []
    for k in range(3):
        y = ry - .55 + k * .5
        if k == 0:
            pts = [Vector((x0 + (x1 - x0) * t / 24, y, zt + (zb - zt) * t / 24)) for t in range(25)]
        elif k == 1:                                       # cycloid fitted to the same two ends
            lo, hi = 1.0, 6.2
            for _ in range(40):
                q = (lo + hi) / 2
                if (q - sin(q)) / (1 - cos(q)) < (x1 - x0) / (zt - zb): lo = q
                else: hi = q
            a = (zt - zb) / (1 - cos(lo))
            pts = [Vector((x0 + a * (p - sin(p)), y, zt - a * (1 - cos(p)))) for p in (lo * t / 24 for t in range(25))]
        else:
            pts = [Vector((x0 + (x1 - x0) * (t / 24) ** 2.2, y, zt + (zb - zt) * (1 - (1 - min(1, t / 14)) ** 2))) for t in range(25)]
        rails(m, pts, (RED, GOLD, TEAL)[k], .07)
        t = [0.0]
        for p, q in zip(pts, pts[1:]):                     # true sliding times from the energy equation
            v = lambda z: (2 * 9.81 * max(0, zt + .004 - z)) ** .5
            t.append(t[-1] + (q - p).length / max(.15, (v(p.z) + v(q.z)) / 2))
        tracks.append(t)
        b = Pen(); b.ball(0, 0, 0, .1, (RED, AMBER, TEAL)[k], 10, 7); W.node(f"Racer_{k}", b, pts[0])
        W.lay["runs"].append(dict(kind="track", name=f"race{k}", node=f"Racer_{k}", pts=[list(p) for p in pts], time=t))
        for p in pts[::6]:
            m.rod((p.x, y, 0), (p.x, y, p.z - .1), .02, STEEL, 5)
        m.box(x1 + .3, y, .9, .05, .36, .5, (RED, GOLD, TEAL)[k])
    W.hard((x0 + x1) / 2, ry, 0, 6.6, 1.7, 1.4)
    exhibit("race", ((x0 + x1) / 2, ry - 1.2, 1.1), "Start the race", "Fastest curve", names=["Straight", "Cycloid", "Dive"], runs=["race0", "race1", "race2"], reach=2.6, sound="rattle", words="The shortest way is not the quickest. Dive first, coast later.")
    label(m, "THE FASTEST CURVE", 19.3, 1.6, 0, "-y", 1.3, "Straight line or swoop?")
    # spinning chair
    sx, sy = 21.4, -4
    m.cyl(sx, sy, 0, .06, 1.1, AMBER, 28); m.cyl(sx, sy, .06, .3, .1, STEEL, 10)
    p = Pen(); p.cyl(0, 0, 0, .06, .3, NAVY, 16); p.cbox(0, 0, .15, .5, .5, .12, RED, .03); p.cbox(0, .24, .5, .5, .08, .6, RED, .03)
    W.node("SpinChair", p, (sx, sy, .3), 180)
    exhibit("spinner", (sx, sy, .9), "Sit on the spinning chair", "Spinning chair", node="SpinChair", turn=0.0, reach=1.9, words="Pull your arms in and you speed up. Nobody pushed you.")
    label(m, "SPIN SEAT", sx + 1.5, sy - .6, 0, "-y", .9, "Arms in, arms out")
    # hovering ball
    hx, hy = 14.6, -5
    m.cyl(hx, hy, 0, .8, .45, TEAL, 18, .3); m.cyl(hx, hy, .8, 1.0, .2, INK, 14, .14); W.hard(hx, hy, 0, .9, .9, 1.0)
    b = Pen()
    for k in range(6):
        b.strand([(.22 * cos(a) * sin(k * pi / 6 + .26), .22 * sin(a) * sin(k * pi / 6 + .26), -.22 * cos(k * pi / 6 + .26), .004) for a in (q * tau / 12 for q in range(13))], WHITE, 3)
    b.ball(0, 0, 0, .215, RED, 16, 10); W.node("HoverBall", b, (hx, hy, 1.24))
    exhibit("toggle", (hx, hy + .9, 1.0), "Blow the ball up", "Floating ball", off="Stop the fan", hover=["HoverBall", 1.3], sound="whoosh", reach=2.0, words="Fast air has low pressure, so the ball stays in the middle of it.")
    label(m, "FLOATING BALL", hx + 1.1, hy + .6, 0, "+y", 1.1, "Bernoulli holds it up")
    # lever and car
    lx, ly = 26.6, 1.2
    m.cyl(lx + .9, ly - .0, 0, .55, .3, GOLD, 4, .05)
    lv = Pen(); lv.box(-.9, 0, 0, 6.0, .22, .12, TEAK); lv.cbox(1.75, 0, .08, 1.3, 1.5, .08, STEEL, .02)
    with_car = lv
    c = (1.75, 0, .12)
    for i in (-1, 1):
        for j in (-1, 1):
            with_car.rod((c[0] + i * .55, j * .62, .34), (c[0] + i * .55, j * .74, .34), .22, INK, 14)
    with_car.cbox(c[0], 0, .52, 1.9, 1.2, .36, RED, .08); with_car.cbox(c[0] - .05, 0, .86, 1.0, 1.05, .36, "s:8fc3d6", .1); with_car.cbox(c[0] - .05, 0, 1.06, .9, 1.0, .06, RED, .02)
    for j in (-1, 1):
        with_car.disc(c[0] + .96, 0 + j * .4, .55, .1, .04, LAMP, axis="x", n=10)
    with_car.rod((-3.8, -.3, .12), (-3.8, .3, .12), .04, RED, 8)
    W.node("Lever", lv, (lx + .9, ly, .58), rot=(0, .12)); W.hard(lx + 2.4, ly, 0, 1.6, 1.7, 1.4)
    exhibit("lever", (lx - 2.9, ly - .3, 1.0), "Lean on the lever", "Car lever", node="Lever", swing=-13.5, axis="z", reach=1.9, sound="clunk", words="One hand, one car. Archimedes only asked for a place to stand.")
    label(m, "LIFT A CAR", lx - 1.4, ly - 1.4, 0, "-y", 1.0, "Give me a lever long enough")
    person(W, "Prof_Gustav_Lind", (18.4, -9.4, 0), 150, SERVE, "idle", ["Physics is the art of being surprised by a ball.", "The wall text lies a little. The exhibits never do."], "Prof. Gustav Lind", Shirt=7, Outer=2, OuterColor=WHITE, Coat="fff4da", Knit="953a42", Leg=8, Pants="4c3d43", Cut=22, Hair="ded2c4", beard=1, Skin="f2b98f", Specs=1)
    guest(W, "Physics_1", (13.2, -13.2, 0), 160, STAND, "idle"); guest(W, "Physics_2", (24, -14.4, 0), 170, WAVE, "wave", scale=.8); guest(W, "Physics_3", (23.6, -10.8, 0), -70, STAND, "idle")


# ---------------------------------------------------------------- robotics lab
def robotics():
    m = W.pen(M)
    board(m, "ROBOTICS LAB", 20, 19.75, 4.95, 7, .9, NAVY)
    # stacking arm
    ax, ay = 15.4, 17
    m.cbox(ax, ay, .35, 4.2, 2.6, .7, CREAM, .05); m.slabs(ax - 2.1, ax + 2.1, ay - 1.3, ay + 1.3, .68, .72, NAVY); W.hard(ax, ay, 0, 4.2, 2.6, 2.6)
    for x in (-2.05, 2.05):
        m.box(ax + x, ay, 1.6, .04, 2.5, 1.7, CLEAR)
    m.box(ax, ay - 1.27, 1.6, 4.1, .04, 1.7, CLEAR)
    m.cyl(ax, ay + .5, .72, .95, .34, COAL, 18)
    p = Pen(); p.cyl(0, 0, 0, .3, .26, AMBER, 16); p.cbox(0, 0, .4, .3, .34, .3, AMBER, .04); W.node("Arm_Base", p, (ax, ay + .5, .95))
    p = Pen(); p.cbox(0, 0, .5, .2, .22, 1.0, AMBER, .04); p.rod((-.18, 0, 0), (.18, 0, 0), .13, COAL, 12); p.rod((-.16, 0, 1.0), (.16, 0, 1.0), .12, COAL, 12); W.node("Arm_Upper", p, (0, 0, .45), parent="Arm_Base")
    p = Pen(); p.cbox(0, 0, .45, .15, .17, .9, AMBER, .03); p.rod((-.12, 0, .9), (.12, 0, .9), .09, COAL, 12); W.node("Arm_Fore", p, (0, 0, 1.0), parent="Arm_Upper", rot=(-1.6, 0))
    p = Pen(); p.cyl(0, 0, -.16, 0, .06, COAL, 10)
    for s in (-1, 1):
        p.box(s * .14, 0, -.2, .03, .12, .2, STEEL)
    p.box(0, 0, -.11, .32, .12, .04, STEEL); W.node("Arm_Hand", p, (0, 0, .9), parent="Arm_Fore")
    blocks, pads = [], [[ax - 1.1, ay - .5, .72], [ax, ay - .75, .72], [ax + 1.1, ay - .5, .72]]
    for k in range(3):
        m.box(pads[k][0], pads[k][1], .725, .4, .4, .012, (RED, AMBER, TEAL)[k])
        b = Pen(); b.cbox(0, 0, .12, .24, .24, .24, (RED, AMBER, TEAL)[k], .03); b.text("ABC"[k], 0, -.125, .12, .14, CREAM, "-y"); W.node(f"Block_{k}", b, pads[k]); blocks.append(f"Block_{k}")
    exhibit("arm", (ax, ay - 1.8, 1.1), "Tell the arm to stack", "Stacking arm", nodes=["Arm_Base", "Arm_Upper", "Arm_Fore", "Arm_Hand"], blocks=blocks, pads=pads, reach=2.6, sound="servo", words="It works out three joint angles for every point. You do the same thing reaching for toast.")
    label(m, "PATIENCE, THE ARM", ax + 1.5, ay - 1.75, 0, "-y", 1.3, "Stacks. Unstacks. Never sighs.")
    # mirror robot
    m.cyl(21.4, 17, 0, .35, 1.1, TEAL, 24); m.cyl(21.4, 17, .35, .4, 1.1, GOLD, 24); W.hard(21.4, 17, 0, 1.8, 1.8, .4)
    robot("Echo", (21.4, 17, .4), 180, TEAL)
    m.cyl(21.4, 14, .0, .015, .8, AMBER, 24); [m.oval(21.4 + i * .16, 14 + .03 * i, .02, .08, .19, .01, NAVY, n=12, m=4) for i in (-1, 1)]
    exhibit("mirror", (21.4, 14, 1.0), "Ask Echo to copy you", "Mirror robot", off="Thank Echo", node="Echo", reach=2.2, sound="servo", words="Turn, walk and jump. Echo does what you do.")
    label(m, "ECHO", 22.8, 15.6, 0, "-y", .8, "Copies you")
    # band
    m.cyl(27.4, 16.8, 0, .3, 2.0, RED, 28); m.cyl(27.4, 16.8, .3, .35, 2.0, GOLD, 28); W.hard(27.4, 16.8, 0, 2.9, 2.9, .35)
    robot("Tick", (27.9, 17.4, .35), 160, AMBER, "still", SERVE); robot("Tock", (26.2, 17.2, .35), 190, ROSE, "still", SERVE, hat=INK)
    for x, y, r, z, c in ((27.5, 16.3, .3, .75, NAVY), (28.2, 16.5, .24, .85, CREAM), (27.75, 15.9, .34, .5, TEAL)):
        m.cyl(x, y, .35, z - .2, .03, STEEL, 6); m.cyl(x, y, z - .2, z, r, c, 16); m.cyl(x, y, z, z + .02, r + .01, WHITE, 16)
    m.cyl(28.75, 16.7, .35, 1.3, .02, STEEL, 6); m.cyl(28.75, 16.7, 1.3, 1.32, .3, GOLD, 16)
    m.cbox(26.1, 16.35, 1.05, 1.0, .36, .12, INK, .03); m.rod((26.1, 16.35, .35), (26.1, 16.35, 1.0), .04, STEEL, 6)
    for k in range(9):
        m.box(25.67 + k * .107, 16.28, 1.12, .09, .2, .03, WHITE)
    exhibit("band", (27.2, 14.7, 1.1), "Start the band", "Robot band", off="Stop the band", nodes=["Tick", "Tock"], reach=2.6, words="Tick keeps time. Tock has opinions about jazz.")
    label(m, "TICK AND TOCK", 25.0, 15.2, 0, "-y", 1.1, "Perfect rhythm, no groove")
    # line followers
    lx, ly = 21.5, 9
    loop = [Vector((lx + 4.4 * cos(a) + .7 * cos(3 * a), ly + 2.3 * sin(a) + .35 * sin(2 * a), .01)) for a in (k * tau / 64 for k in range(65))]
    for p, q in zip(loop, loop[1:]):
        d = (q - p).normalized(); n = Vector((-d.y, d.x, 0)) * .05
        m.quad([p - n - d * .02, q - n + d * .02, q + n + d * .02, p + n - d * .02], INK)
    names = []
    for k in range(4):
        b = Pen(); b.cbox(0, 0, .14, .3, .42, .14, (RED, AMBER, TEAL, ROSE)[k], .04)
        for i in (-1, 1):
            b.rod((i * .15, -.08, .09), (i * .2, -.08, .09), .09, INK, 12); b.ball(i * .07, .2, .22, .045, "g:8fe9f2", 8, 5)
        b.cyl(0, -.1, .2, .42, .012, STEEL, 5); b.ball(0, -.1, .44, .035, RED, 7, 5)
        W.node(f"LineBot_{k}", b, loop[k * 16]); names.append(f"LineBot_{k}")
    L = [0.0]
    for p, q in zip(loop, loop[1:]):
        L.append(L[-1] + (q - p).length / .9)
    W.run("path", nodes=names, pts=[list(p) for p in loop], time=L, name="linebots", face=True)
    exhibit("toggle", (21.5, 5.9, .8), "Set the line bots to fast", "Line followers", off="Back to walking pace", boost=["linebots", 2.6], sound="servo", reach=2.4, words="Two eyes look at the floor. Dark on the left? Turn left. That is the whole brain.")
    label(m, "LINE FOLLOWERS", 19.6, 5.7, 0, "-y", 1.2, "Two eyes, one rule")
    # robot dog
    with W.place(13.2, 8.6, 0, 200):
        d = Pen()
        d.cbox(0, 0, .5, .34, .8, .28, AMBER, .05); d.cbox(0, .5, .72, .28, .3, .26, AMBER, .05); d.cbox(0, .66, .72, .2, .04, .12, INK, .01)
        for s in (-1, 1):
            d.ball(s * .05, .685, .74, .025, "g:8fe9f2", 7, 5); d.box(s * .12, .42, .9, .05, .1, .12, COAL)
            for y in (-.3, .3):
                d.rod((s * .16, y, .46), (s * .2, y - .1, .24), .04, STEEL, 7); d.rod((s * .2, y - .1, .24), (s * .2, y, .04), .035, COAL, 7)
        d.strand([(0, -.4, .6, .03), (0, -.55, .75, .025), (0, -.6, .9, .02)], COAL, 6)
        W.node("Sprocket", d, (0, 0, 0)); W.hard(0, 0, 0, .5, 1.0, .8)
        exhibit("pet", (0, .5, .8), "Pat Sprocket", "Robot dog", node="Sprocket", reach=1.8, sound="servo", words="Tail wag engaged. No fleas, one firmware update.")
    person(W, "Engineer_Mina_Park", (17.8, 13.4, 0), -120, HOLD, "idle", ["I built Patience in a garage. The garage did not survive.", "Echo is shy. Stand on the yellow dot and wave."], "Mina Park, engineer", hold=clipboard, Shirt=4, Outer=0, Layer=3, Coat="5e5093", Knit="664633", Leg=2, Pants="4c3d43", Cut=24, Hair="241f28", Skin="ffc99c", Specs=6)
    guest(W, "Lab_1", (24.8, 12.6, 0), -30, STAND, "idle", scale=.8); guest(W, "Lab_2", (25.6, 12.9, 0), 10, STAND, "clap")
    for x in (12, 13.6):
        table(W, M, x + .6, 5.0, 0, 0, 1.5, .8, TEAK, NAVY, .9); m.cbox(x + .6, 5.1, 1.1, .4, .24, .3, (RED, TEAL)[x > 12.5], .03); m.box(x + .3, 4.95, .96, .2, .16, .05, STEEL)


def murals():
    """Painted science panels on the plaster, so no wall is blank."""
    m = W.pen(M)

    def panel(x, y, z, turn, wd, h, c, kind, words):
        with W.place(x, y, z, turn):
            p = W.pen(M)
            p.box(0, 0, 0, wd, .05, h, c)
            p.box(0, -.01, -h / 2 + .24, wd, .05, .48, NAVY); p.text(words, 0, -.05, -h / 2 + .24, .26, CREAM, "-y", fit=wd - .4)
            for s in (-1, 1):
                p.box(s * wd / 2, 0, 0, .07, .09, h + .07, TEAK); p.box(0, 0, s * h / 2, wd + .07, .09, .07, TEAK)
            q = lambda *a: p.strand([(X, -.05, Z + .2, t) for X, Z, t in a], CREAM, 4)
            if kind == "wave":
                for j, cc in enumerate((CREAM, AMBER, TEAL)):
                    p.strand([(-wd * .44 + wd * .88 * k / 40, -.05, .2 + (.5 - .1 * j) * sin(k * (.3 + .16 * j)), .03) for k in range(41)], cc, 4)
            elif kind == "bolt":
                for j in (-1, 0, 1):
                    q((j * wd * .28 + .16, .8, .05), (j * wd * .28 - .16, .1, .05), (j * wd * .28 + .12, .1, .05), (j * wd * .28 - .14, -.7, .012))
            elif kind == "orbit":
                for j, rr in enumerate((.3, .55, .85)):
                    p.ring(0, -.04, .2, rr, .016, CREAM, "y", 30); p.ball(rr * cos(j * 2.2), -.05, .2 + rr * sin(j * 2.2), .08 + .03 * j, (RED, AMBER, CREAM)[j], 10, 7)
                p.ball(0, -.04, .2, .15, AMBER, 12, 8)
            elif kind == "fall":
                for k in range(9):
                    t = k / 8
                    p.ball(-wd * .4 + wd * .8 * t, -.05, .95 - 1.5 * t * t, .07, (CREAM, AMBER)[k % 2], 9, 6)
            elif kind == "gear":
                for X, rr, cc in ((-.75, .55, CREAM), (.12, .38, AMBER), (.86, .5, TEAL)):
                    p.ring(X, -.04, .22, rr, .05, cc, "y", 22)
                    for k in range(12):
                        p.box(X + (rr + .06) * cos(k * tau / 12), -.04, .22 + (rr + .06) * sin(k * tau / 12), .1, .04, .1, cc, tilt_y=-k * tau / 12)
            elif kind == "robot":
                for k in range(4):
                    X = (k - 1.5) * wd * .22
                    cc = (TEAL, AMBER, ROSE, RED)[k]
                    p.box(X, -.04, .5, .4, .05, .34, cc); p.box(X, -.04, .02, .5, .05, .5, cc); p.rod((X, -.04, .67), (X, -.04, .85), .015, CREAM, 4)
                    for s in (-1, 1):
                        p.disc(X + s * .09, -.07, .52, .05, .02, CREAM, n=10); p.rod((X + s * .25, -.04, .2), (X + s * .38, -.04, (.5, -.2)[(k + (s > 0)) % 2]), .03, cc, 5)
    panel(-25.5, 3.75, 3.1, 0, 4.4, 2.6, RED, "bolt", "LIGHTNING IS ONLY IMPATIENT CHARGE"); panel(-17, 3.75, 3.1, 0, 4.4, 2.6, "3f86a8", "wave", "SIXTY TIMES A SECOND")
    panel(15, 3.75, 3.6, 0, 4.4, 2.6, NAVY, "orbit", "EVERYTHING IS FALLING ROUND SOMETHING"); panel(21.8, 3.75, 3.1, 0, 3.8, 2.6, TEAL, "fall", "ONE, FOUR, NINE, SIXTEEN")
    panel(15.2, 4.25, 3.1, 180, 4.4, 2.6, "e8834a", "robot", "A HUNDRED YEARS OF HELPERS"); panel(21.9, 4.25, 3.1, 180, 3.8, 2.6, OLIVE, "gear", "SENSE, THINK, MOVE")
    panel(-10.25, 1.6, 3.2, -90, 3.8, 2.6, PLUM, "bolt", "MIND THE GAP"); panel(10.25, -15.6, 3.2, 90, 4, 2.6, RED, "fall", "GRAVITY NEVER TAKES A DAY OFF"); panel(10.25, -2.6, 3.2, 90, 4, 2.6, "3f86a8", "wave", "EVERY SWING KEEPS TIME")
    panel(-10.25, -15.8, 3.2, -90, 4, 2.6, TEAL, "gear", "TURN A MAGNET, LIGHT A CITY"); panel(10.25, 10, 3.2, 90, 4.6, 2.6, NAVY, "gear", "MADE IN AVALON"); panel(-10.25, 9.4, 3.2, -90, 4.4, 2.6, AMBER, "orbit", "COFFEE, BLACK AS SPACE")
    for x, y, rr, c in ((15.2, -15.4, 3.2, TEAL), (26.4, -9.6, 2.9, AMBER), (14.6, -5, 1.5, RED), (28.4, -17, 1.5, RED)):
        m.cyl(x, y, 0, .012, rr, c, 36); m.cyl(x, y, .012, .018, rr - .18, "c9975a", 36)
    rug(W, M, -20.5, -6.6, 0, 0, 15, 5.4, RED)


# ---------------------------------------------------------------- cafe
def cafe():
    m = W.pen(M)
    counter(W, M, -23, 16.4, 0, 0, 8, .9, TEAL, CREAM, TEAK); bottles(W, M, -23, 19.75, 1.5, 0, 4.6, 3); kitchen(W, M, -23, 19.45, 0, 0, 7, NAVY, cups=False, name="CafeKitchen")
    board(m, "PHOTON CAFE", -23, 15.85, 2.95, 5.4, .7, RED)
    for s in (-1, 1):
        m.cyl(-23 + s * 3.6, 16.1, 1.1, 3.1, .05, GOLD, 8)
    m.cbox(-24.8, 16.4, 1.42, .9, .5, .6, RED, .05); m.cyl(-24.8, 16.4, 1.72, 1.95, .16, GOLD, 12)
    for s in (-1, 1):
        m.cyl(-24.8 + s * .2, 16.1, 1.18, 1.3, .05, CREAM, 10)
    for k in range(6):
        m.cyl(-22.6 + k * .36, 16.3, 1.14, 1.16, .15, CREAM, 12); m.spin(-22.6 + k * .36, 16.3, 1.16, [(0, .07), (.06, .1), (.1, .09), (.16, .03)], ("c9763f", ROSE, "8a5a3a")[k % 3], 9)
    W.thing("taste", (-23, 15.6, 1.2), "Order at the cafe", items=["an atom bun (mostly empty space)", "a flat white at 93.2 degrees", "pi, sold by the slice, never finished", "a Schrodinger sandwich, unopened"], reach=2.4, sound="coin")
    person(W, "Barista_Joule", (-23, 17.4, 0), 180, SERVE, "cook", ["One joule is an apple lifted one metre. One espresso is a Tuesday lifted five hours."], "Jules, barista", apron=RED, Shirt=12, Coat="fff4da", Knit=INK, Leg=1, Pants=INK, Cut=6, Hair="61372b", Skin="e7a777")
    for x, y in ((-27, 8), (-22.6, 7.4), (-18.2, 8), (-14, 7.4), (-15.4, 11.6), (-27.4, 12.2)):
        round_table(W, M, x, y, 0, 0, .6, CREAM)
        m.spin(x + .1, y, .78, [(0, .05), (.09, .07)], RED, 10)
        for a in (30, 150, 270):
            chair(W, M, x + 1.05 * cos(radians(a)), y + 1.05 * sin(radians(a)), 0, a - 90, (TEAL, RED)[int(x) % 2])
    guest(W, "Cafe_1", (-27 + .91, 8.525, 0), 120, SIT, "sip", hold=flute); guest(W, "Cafe_2", (-22.6, 6.35, 0), 0, SIT, "idle"); guest(W, "Cafe_3", (-18.2 - .91, 8.525, 0), -120, SIT, "idle", scale=.9)
    els = ["H", "He", "Li", "Be", "B", "C", "N", "O", "F", "Ne", "Na", "Mg", "Al", "Si", "P", "S", "Cl", "Ar"]
    spots = [(0, 0), (17, 0)] + [(c, 1) for c in (0, 1, 12, 13, 14, 15, 16, 17)] + [(c, 2) for c in (0, 1, 12, 13, 14, 15, 16, 17)]
    for c in range(18):
        spots += [(c, 3), (c, 4)]
    for k, (c, r) in enumerate(spots):                     # periodic table mural over the booths
        x, z = -27.8 + c * .62, 4.6 - r * .58
        m.box(x, 4.2, z, .56, .04, .52, (RED, AMBER, TEAL, ROSE, OLIVE, "3f86a8")[(c // 3) % 6])
        if k < 18:
            m.text(els[k], x, 4.23, z, .26, CREAM, "+y", depth=.015)
    for k in range(4):
        plant(W, M, (-29.2, -10.8, -29.2, -12)[k], (19, 13.6, 5, 19.2)[k], 0, 1.7, NAVY, k)


# ---------------------------------------------------------------- plaza
def grounds():
    g = W.pen("Plaza", flat=True)
    path = "dccfae"
    regions = [(ngon(0, -44, 5.0, 40), STONE), (ngon(0, -44, 11, 40), path), (rect(-4, 4, -72, -27), path), (rect(-12, 12, -33, -27.4), path), (rect(-46, 46, -71, -66), path), (rect(-38, -34, -66, 30), path), (rect(34, 38, -66, 30), path), (rect(-38, 38, 26, 30), path), (rect(-70, 70, -90, -74), "4a4f58"), (rect(-70, 70, -74, -71), STONE)]
    flat(g, rect(-70, 70, -90, 50), regions, LAWN)
    W.hard(0, -20, -.5, 140, 140, .5)
    for x, y, w2, d in ((-58, -20, .4, 140), (58, -20, .4, 140), (0, 46, 116, .4), (0, -73.5, 116, .4)):
        W.hard(x, y, 0, w2, d, 4)
    m = W.pen(S)
    for k in range(23):
        m.slabs(-66 + k * 6, -63 + k * 6, -82.2, -81.8, .005, .02, CREAM)
    hedge(W, S, -57, -6, -72, -71); hedge(W, S, 6, 57, -72, -71); hedge(W, S, -57, 57, 44, 45)
    for s in (-1, 1):
        hedge(W, S, *sorted((s * 56, s * 57)), -71, 45)
        for y in (-62, -52, -36):
            lamppost(W, S, s * 5.4, y)
        for k, y in enumerate((-60, -48, -34, -18, 0, 18, 36)):
            tree(W, S, s * 46, y, 0, 5.5 + k % 3, k + (s > 0) * 9)
        for y in (-58, -30):
            tree(W, S, s * 22, y, 0, 6, int(y) % 7)
        for k in range(8):
            flowers(m, s * (12.6 + k * 2.1), -22, 0, .6, 9)
        bench(W, S, s * 8.6, -44, 0, -90 * s); bench(W, S, s * 8, -56, 0, -90 * s)
        for k in range(3):
            c = (RED, TEAL, AMBER)[k]
            x = s * (14 + k * 6)
            m.cyl(x, -34, 0, 5.4, .06, NAVY, 8); W.hard(x, -34, 0, .2, .2, 4); m.slabs(x + .08, x + 1.3, -34.03, -33.97, 2.4, 5.2, c); m.text(("SPARK", "ORBIT", "ROBOT")[k], x + .68, -34.05, 4.3, .3, CREAM, "-y", fit=1.1); m.disc(x + .68, -34.06, 3.4, .32, .03, CREAM, n=18)
    # wind sculpture: gimbal rings inside counter-rotating vanes
    m.cyl(0, -44, 0, .7, 1.9, NAVY, 28); m.cyl(0, -44, .7, .78, 1.95, GOLD, 28); m.cyl(0, -44, .7, 4.2, .12, STEEL, 12); W.hard(0, -44, 0, 3.2, 3.2, 1.2)
    parent = None
    for k, (rr, c, ax, rate) in enumerate(((2.5, GOLD, "y", .6), (2.1, RED, "x", .9), (1.7, TEAL, "z", 1.2), (1.3, AMBER, "x", 1.6))):
        p = Pen(); p.ring(0, 0, 0, rr, .09, c, ("y", "x", "y", "x")[k], 36)
        for j in range(8):
            a = j * tau / 8
            q = (rr * cos(a), 0, rr * sin(a)) if k % 2 == 0 else (0, rr * cos(a), rr * sin(a))
            p.ball(*q, .14, c, 8, 6)
        W.node(f"Gimbal_{k}", p, (0, -44, 6.8) if not parent else (0, 0, 0), parent=parent); W.run("spin", node=f"Gimbal_{k}", axis=ax, rate=rate, name="wind"); parent = f"Gimbal_{k}"
    p = Pen(); p.ball(0, 0, 0, .55, CHROME, 20, 14); W.node("GimbalCore", p, (0, -44, 6.8))
    for q, (z, sgn) in enumerate(((2.0, 1), (3.2, -1))):
        p = Pen()
        for k in range(10):
            a = k * tau / 10
            p.box(1.5 * cos(a), 1.5 * sin(a), 0, .06, .7, .9, (GOLD, RED)[k % 2] if q == 0 else (TEAL, CREAM)[k % 2], tilt_z=a + .5 * sgn); p.rod((0, 0, 0), (1.5 * cos(a), 1.5 * sin(a), 0), .025, STEEL, 5)
        W.node(f"Vane_{q}", p, (0, -44, z)); W.run("spin", node=f"Vane_{q}", axis="y", rate=sgn * 1.1, name="wind")
    exhibit("toggle", (0, -47.4, 1.0), "Call the wind", "Wind sculpture", off="Let it calm", boost=["wind", 3.0], sound="whoosh", reach=2.8, words="Four rings, each turning inside the last. No two moments repeat.")
    label(m, "FOUR WINDS", 2.4, -47.6, 0, "-y", 1.1, "Kinetic sculpture, 9 metres")
    for k, (x, y, a) in enumerate(((-3.4, -55, 20), (6.4, -40, 100), (-7.6, -38, -60), (2.2, -30.5, 180))):
        guest(W, f"Plaza_{k}", (x, y, 0), a, (STAND, WAVE)[k == 1], ("idle", "wave")[k == 1])
    W.room("Museum plaza", -57, 57, -73, -28, -1, 5)


def main():
    with W.place(0, 0, F):
        shell(); hall(); electricity(); physics(); robotics(); cafe(); murals()
    grounds()
    W.lay["info"].update(title="Avalon Museum of Science", spawn=[0, -64, .1], turn=0.0, goal="exhibits", goals=GOALS, goal_done="Your badge lights up: Friend of Physics. Beatriz saw everything.")
    print(len(GOALS), "exhibits")
    W.finish()
    W.shots([
        ("museum_front", (-30, -68, 13), (0, -18, 5), 28, []),
        ("museum_cutaway", (0, -38, 46), (0, -1.5, 0), 28, [R]),
        ("great_hall", (0, -19, 3.2), (0, 6, 4.2), 17, []),
        ("ball_machine", (.6, -7.4, 2.6), (-5, 1, 4.4), 18, []),
        ("electricity_theatre", (-11.5, 2.6, 3.4), (-23, -12, 2.2), 17, []),
        ("physics_hall", (11, 2.8, 4.2), (22, -10, 1.2), 17, []),
        ("robotics_lab", (11.5, 5.2, 3.4), (22, 14, 1.2), 17, []),
        ("photon_cafe", (-11, 5, 3), (-22, 13.5, 1.4), 17, []),
        ("kinetic_gallery", (8.6, 12.8, 7.4), (-3, 17.5, 7.0), 17, []),
        ("wind_sculpture", (-9, -56, 2.2), (0, -42, 5), 24, []),
    ])


main()
