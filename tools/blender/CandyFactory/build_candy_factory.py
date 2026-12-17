"""Unhinged Candy Factory: mad machines, belts that carry you, a ride on the line, a tour tram and a lab of risky sweets.

1 unit = 1 m, +Y is north, Z = 0 is the floor. The building is 56 x 50 m, the front door is at the south.
Rooms: lobby, gift shop, sugar store, machine hall, experiment lab, jelly room.
Nodes the game moves: Tram_*, Tin, You_Sit, Parcel_*, Goods_*, Stamp_*, Stirrer, Goo, Gear_*, Wheel, Puller_*, Arm_*, Forearm_*,
Globe, Wrapper, Pupil_*, Jelly_*, Sweet_*, Golden_*, Shutter, Button, Duck.
Nodes it reads: COL_Factory (walkable surfaces), Belt_* (scrolling shader) and CandyFactory.layout.json.
Run: blender --background --factory-startup --python-exit-code 1 --python build_candy_factory.py
"""
import sys
from math import atan2
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "MegaWaterpark"))
from park_kit import *
import random

HERE = Path(__file__).resolve().parent
random.seed(11)
PINK, ROSE, MINT, TEALS, SUN, CHOC, LILAC, CHERRY = "ec9ab3", "d4607f", "8fd0bb", "2f8f8a", "f2b93b", "6b4230", "a58cd0", "d9483f"
WHITE, CREAMY, DARK, FRAME, LIME, SKY, ORANGE, TAN = "f7f4ea", "f3e6cf", "39404c", "576875", "a6c94f", "6cc0dd", "e8834a", "c9a878"
BULB, NEON, HOT, GOLDEN = "fff0c8", "ff8fd0", "ff9a3c", "ffd24a"
CANDY = [CHERRY, SUN, MINT, LILAC, ORANGE, SKY, LIME, ROSE]
kit.EMISSIVE = (BULB, NEON, HOT, GOLDEN)
H = 12.0                                                     # hall and jelly room height
L = 5.0                                                      # low rooms
LAY = dict(belts=[], stamps=[], sweets=[], jelly=[], golden=[], lights=[], rooms=[], eyes=[], gears=[], stops=[], zones=[], arms=[])

S = Scene("CandyFactory", HERE)
shell, hall, low, lab, jellyroom, yard, roof, signs, col, line, people, glass, pipes = (Builder() for _ in range(13))


def heading(d):
    return atan2(d.y, d.x)


def hard(x, y, z, w, d, h, turn=0.0):
    col.box(x, y, z, w, d, h, INK, tilt_z=turn)


def block(m, x, y, z, w, d, h, c, b=.04, solid=True):
    m.cbox(x, y, z + h / 2, w, d, h, c, b)
    if solid:
        hard(x, y, z + h / 2, w, d, h)


def drum(m, x, y, z0, z1, r, c, n=14, solid=True, top=None):
    m.lathe([(z0, r, r, y, x), (z1, top or r, top or r, y, x)], c, n)
    if solid:
        for a in (0, pi / 4):
            hard(x, y, (z0 + z1) / 2, r * 1.75, r * 1.75, z1 - z0, a)


def both(pts, c, m):
    tri(m, pts, c)
    tri(col, pts, INK)


def stand(x, y, turn, z=0.0):
    return Matrix.Translation((x, y, z)) @ Matrix.Rotation(radians(turn), 4, "Z")


def worker(x, y, turn, pose=STAND, coat=WHITE, hat="chef", z=0.0, **more):
    who = {**random.choice(FOLK), "hat": hat, **more}
    who.update(top=coat, bottom=DARK, trim=ROSE, coat=True, legs=True, shoes=INK)
    figure(people, (x, y, z), turn, pose, **who)
    hard(x, y, z + .9, .45, .45, 1.8)


def visitor(x, y, turn, pose=STAND, z=0.0):
    who = dict(random.choice(FOLK))
    who["top"] = who.get("top") or random.choice((TEALS, SUN, ROSE, SKY))
    who.update(bottom=DARK, legs=True, sleeves=True, shoes=INK)
    figure(people, (x, y, z), turn, pose, **who)
    hard(x, y, z + .9, .45, .45, 1.8)


# ---------------------------------------------------------------- shell
def wall(a, b, h, left, right, holes=(), m=None, m2=None, dado=None, t=.3):
    """Wall from a to b. holes: (from, to, bottom, top) along it. left and right are the two face colours."""
    a, b = Vector((*a, 0)), Vector((*b, 0))
    u = (b - a).normalized()
    n, w = Vector((-u.y, u.x, 0)), (b - a).length
    us = sorted({0.0, w, *[x for q in holes for x in q[:2]]})
    ang = heading(u)
    for p, q in zip(us, us[1:]):
        z, spans = 0.0, []
        for o in sorted((o for o in holes if o[0] < q - 1e-6 and o[1] > p + 1e-6), key=lambda o: o[2]):
            if o[2] > z:
                spans.append((z, o[2]))
            z = o[3]
        if z < h:
            spans.append((z, h))
        for z0, z1 in spans:
            c = a + u * (p + q) / 2
            for s, cc, mm in ((1, left, m or shell), (-1, right, m2 or m or shell)):
                o = c + n * s * t / 4
                mm.box(o.x, o.y, (z0 + z1) / 2, q - p, t / 2, z1 - z0, cc, tilt_z=ang)
                if dado and z0 < .01 and z1 > 1.2 and cc != BRICKS:
                    o = c + n * s * (t / 2 + .01)
                    mm.box(o.x, o.y, .55, q - p, .03, 1.1, dado, tilt_z=ang)
                    mm.box(o.x, o.y, 1.13, q - p, .06, .07, WHITE, tilt_z=ang)
            hard(c.x, c.y, (z0 + z1) / 2, q - p, t, z1 - z0, ang)
    for p, q, z0, z1 in holes:
        for x in (p, q):
            c = a + u * x
            (m or shell).box(c.x, c.y, (z0 + z1) / 2, .14, t + .12, z1 - z0, WHITE, tilt_z=ang)
        c = a + u * (p + q) / 2
        for z in ((z0 - .05, z1 + .05) if z0 > .1 else (z1,)):
            (m or shell).box(c.x, c.y, z, q - p + .28, t + .18, .14, WHITE, tilt_z=ang)
        if z0 > .1:
            # Avalon window mullions & protruding outer sill
            (m or shell).box(c.x, c.y, (z0 + z1) / 2, .08, t + .04, z1 - z0, WHITE, tilt_z=ang)
            (m or shell).box(c.x, c.y, (z0 + z1) / 2, q - p, t + .04, .08, WHITE, tilt_z=ang)
            glass.box(c.x, c.y, (z0 + z1) / 2, q - p, .05, z1 - z0, GLASS, tilt_z=ang)
            hard(c.x, c.y, (z0 + z1) / 2, q - p, t, z1 - z0, ang)


BRICKS = "c9745f"


def checks(m, x0, x1, y0, y1, c, c2, step=2.0):
    nx, ny = round((x1 - x0) / step), round((y1 - y0) / step)
    for i in range(nx):
        for j in range(ny):
            a, b = x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny
            p, q = x0 + (x1 - x0) * (i + 1) / nx, y0 + (y1 - y0) * (j + 1) / ny
            tri(m, [(a, b, 0), (p, b, 0), (p, q, 0), (a, q, 0)], c if (i + j) % 2 else c2)


def lamp(x, y, z, energy, reach, c=BULB, m=None, size=1.4, drop=1.0):
    m = m or hall
    m.rod((x, y, z), (x, y, z + drop), .04, DARK, 5)
    m.lathe([(z - .25, size * .5, size * .5, y, x), (z, size * .3, size * .3, y, x), (z + .12, .08, .08, y, x)], ROSE, 12)
    m.lathe([(z - .29, size * .42, size * .42, y, x), (z - .25, size * .42, size * .42, y, x)], BULB, 12)
    LAY["lights"].append(dict(at=[x, y, z - .6], energy=energy, range=reach, color=c))


def build_shell():
    checks(low, -28, 28, 0, 9, CREAMY, "e2cfae")
    checks(hall, -28, 28, 9, 38, "d8d3c6", "c6bfb0", 2.4)
    checks(lab, -28, -6, 38, 50, WHITE, "bfe0d6")
    checks(jellyroom, -6, 28, 38, 50, "f3c6d2", WHITE)
    tri(col, [(-28, 0, 0), (28, 0, 0), (28, 50, 0), (-28, 50, 0)], INK)
    win = lambda xs, z0, z1, w=2.2: [(x - w / 2, x + w / 2, z0, z1) for x in xs]
    # outside walls: brick outside, painted inside
    wall((-28, 0), (28, 0), L, CREAMY, BRICKS, [(25.5, 30.5, 0, 3.7)] + win((4, 9, 14, 20, 36, 42, 47, 52), 1.5, 3.6), m=low, m2=shell, dado=ROSE)
    wall((28, 0), (28, 9), L, CREAMY, BRICKS, win((4.5,), 1.5, 3.6), m=low, m2=shell, dado=ROSE)
    wall((-28, 9), (-28, 0), L, CREAMY, BRICKS, win((4.5,), 1.5, 3.6), m=low, m2=shell, dado=ROSE)
    wall((28, 9), (28, 38), H, CREAMY, BRICKS, win((5, 10.5, 16, 21.5), 5.5, 9.5, 3), m=hall, m2=shell, dado=TEALS)
    wall((-28, 38), (-28, 9), H, CREAMY, BRICKS, win((5, 10.5, 16, 21.5), 5.5, 9.5, 3), m=hall, m2=shell, dado=TEALS)
    wall((28, 38), (28, 50), H, "f7dde4", BRICKS, win((4,), 2.0, 5.0, 3), m=jellyroom, m2=shell, dado=ROSE)
    wall((28, 50), (-6, 50), H, "f7dde4", BRICKS, win((8, 16, 24), 5.5, 9.5, 3), m=jellyroom, m2=shell, dado=ROSE)
    wall((-6, 50), (-28, 50), L, WHITE, BRICKS, m=lab, m2=shell, dado=MINT)
    wall((-28, 50), (-28, 38), L, WHITE, BRICKS, win((4,), 1.8, 3.6), m=lab, m2=shell, dado=MINT)
    # partitions. tram doors are 3.8 wide and 3.7 high
    wall((28, 9), (-28, 9), H, CREAMY, CREAMY, [(18.9, 22.9, 0, 3.7), (32.9, 36.9, 0, 3.7), (5.5, 8.5, 0, 3.7)], m=low, m2=hall, dado=None)
    wall((-28, 38), (28, 38), H, WHITE, CREAMY, [(3.9, 8.1, 0, 3.7), (49.9, 54.1, 0, 3.7), (32, 35, 0, 3.7)], m=jellyroom, m2=hall, dado=None)
    wall((-10, 0), (-10, 9), L, CREAMY, CREAMY, [(2.4, 6.4, 0, 3.4)], m=low, dado=ROSE)
    wall((10, 0), (10, 9), L, CREAMY, CREAMY, [(2.4, 6.4, 0, 3.4)], m=low, dado=ROSE)
    wall((-6, 38), (-6, 50), H, "f7dde4", WHITE, [(5.2, 9.4, 0, 3.7)], m=lab, dado=None)
    # roofs, kept apart so they can be lifted off (including skylight opening over the Experiment Lab)
    roof.box(0, 4.35, L + .15, 56.6, 9.3, .3, FRAME)
    for rx, ry, rw, rd in ((-24.5, 44.15, 7.6, 12.3), (-9.0, 44.15, 6.6, 12.3), (-16.5, 39.6, 8.6, 3.2), (-16.5, 48.7, 8.6, 3.2)):
        roof.box(rx, ry, L + .15, rw, rd, .3, FRAME)
    glass.box(-16.5, 44.15, L + .15, 8.6, 6.2, .06, GLASS)
    for kx in (-19.0, -16.5, -14.0):
        roof.box(kx, 44.15, L + .18, .16, 6.2, .22, WHITE)
    for m, x, y, w, d, c in ((low, 0, 4.5, 55.4, 8.7, "fbf3e2"),):
        m.box(x, y, L - .03, w, d, .05, c)
    for m, x, y, w, d, c in ((lab, -24.3, 44.0, 7.0, 11.8, WHITE), (lab, -9.2, 44.0, 6.0, 11.8, WHITE),
                             (lab, -16.5, 39.6, 8.4, 3.0, WHITE), (lab, -16.5, 48.7, 8.4, 3.0, WHITE)):
        m.box(x, y, L - .03, w, d, .05, c)
    # Avalon roofline cornice & corner quoins
    for x0, x1, y, z, w_face in ((-28.2, 28.2, -.22, L, 56.6),):
        shell.box(0, y, z - .14, w_face, .22, .18, WHITE)
        shell.box(0, y, z + .14, w_face + .2, .32, .16, ROSE)
    for cx, cy, z_top in ((-27.95, 0.05, L), (27.95, 0.05, L), (-27.95, 8.95, H), (27.95, 8.95, H), (-27.95, 49.95, L), (27.95, 49.95, H)):
        for k in range(int((z_top - .3) / .55)):
            shell.box(cx, cy, .32 + k * .55, .36 if k % 2 else .46, .36 if k % 2 else .46, .48, WHITE if k % 2 else CREAMY)
    hard(0, 4.5, L + .15, 56, 9, .3)
    hard(-17, 44, L + .15, 22, 12, .3)
    for x0, x1, ya, yb in ((-28.3, 28.3, 8.8, 38.15), (-6.3, 28.3, 38.15, 50.3)):
        slots = [(-19.5, -15.5), (-2, 2), (15.5, 19.5)] if ya < 10 else [(3, 6), (14, 17)]
        x = x0
        for a, b in slots + [(x1, x1)]:
            roof.box((x + a) / 2, (ya + yb) / 2, H + .2, a - x, yb - ya, .4, "6f7a86")
            if b > a:
                for y0, y1 in ((ya, ya + 2), (yb - 2, yb)):
                    roof.box((a + b) / 2, (y0 + y1) / 2, H + .2, b - a, y1 - y0, .4, "6f7a86")
                glass.box((a + b) / 2, (ya + yb) / 2, H + .2, b - a, yb - ya - 4, .06, GLASS)
                for k in range(6):
                    y = ya + 2 + (yb - ya - 4) * k / 5
                    roof.box((a + b) / 2, y, H + .25, b - a, .18, .22, WHITE)
            x = b
        hard((x0 + x1) / 2, (ya + yb) / 2, H + .2, x1 - x0, yb - ya, .4)
    for y in (14.5, 23.5, 32.5):                             # trusses
        for z in (H - .25, H - 1.3):
            hall.box(0, y, z, 55.4, .16, .16, LILAC)
        for k in range(22):
            x = -27.5 + k * 2.5
            hall.rod((x, y, H - (.25 if k % 2 else 1.3)), (x + 2.5, y, H - (1.3 if k % 2 else .25)), .05, LILAC, 5)
    for x, y in ((-15, 15), (0, 15), (14, 19), (-15, 29.5), (0, 29.5), (22, 31)):
        lamp(x, y, 9.2, 2.6, 17, drop=1.5)
    for x in (-19, 0, 19):
        lamp(x, 4.6, 3.9, 1.7, 10.5, m=low)
    for x in (-22, -12):
        lamp(x, 44.5, 4.0, 1.7, 9.5, "f4fbff", m=lab)
    for x in (2, 18):
        lamp(x, 44.5, 8.6, 2.4, 15, "ffe3ee", m=jellyroom, drop=3.0)
    LAY["rooms"] = [dict(name=n, min=a, max=b) for n, a, b in (("Lobby", [-10, 0], [10, 9]), ("Gift shop", [-28, 0], [-10, 9]), ("Sugar store", [10, 0], [28, 9]), ("Machine hall", [-28, 9], [28, 38]),
                                                               ("Experiment lab", [-28, 38], [-6, 50]), ("Jelly room", [-6, 38], [28, 50]), ("Factory yard", [-40, -24], [40, 0]))]


def catwalk():
    """Walkway along the south side of the hall with stairs at the west end."""
    z = 5.0
    hall.box(2, 10.75, z - .08, 50, 2.9, .16, "c58fb0")
    hard(2, 10.75, z - .08, 50, 2.9, .16)
    for k in range(25):
        hall.box(-22 + k * 2, 10.75, z + .004, .06, 2.8, .012, WHITE)
    segs = [(-23, 18.4), (21.6, 27)]
    for a, b in segs:
        for q in (.55, 1.05):
            hall.rod((a, 12.15, z + q), (b, 12.15, z + q), .04, SUN if q > 1 else WHITE, 6)
        for k in range(round((b - a) / 1.8) + 1):
            x = a + (b - a) * k / round((b - a) / 1.8)
            hall.rod((x, 12.15, z), (x, 12.15, z + 1.05), .035, WHITE, 5)
        hard((a + b) / 2, 12.15, z + .7, b - a, .08, 1.4)
    for x in (-18, -10, -2, 6, 14, 26.6):
        hall.rod((x, 12.0, 0), (x, 12.0, z - .1), .13, LILAC, 8)
        hall.rod((x, 12.0, z - 1.2), (x, 9.2, z - .15), .07, LILAC, 6)
        hard(x, 12.0, 2.4, .26, .26, 4.8)
    # stairs run north along the west wall, arriving at the catwalk's west end
    x0, x1, n = -27.8, -26.0, 20
    ya, yb = 21.0, 12.2
    for i in range(n):
        y = ya + (yb - ya) * (i + .5) / n
        hall.box((x0 + x1) / 2, y, (i + 1) * z / n - .05, x1 - x0, .48, .1, "c58fb0" if i % 2 else PINK)
    col.surface([[(x, ya + .45, -.06), (x, yb, z), (x, yb, z - .2), (x, ya, -.1)] for x in (x0, x1)], INK)
    hall.box(-25.4, 10.75, z - .08, 4.9, 2.9, .16, "c58fb0")
    hard(-25.4, 10.75, z - .08, 4.9, 2.9, .16)
    hall.surface([[(x, ya + .1, -.02), (x, yb, z - .3), (x, yb, z + .05), (x, ya + .1, .3)] for x in (x1, x1 + .07)], LILAC)
    hall.rod((x1 + .03, ya, 1.0), (x1 + .03, yb, z + 1.05), .04, SUN, 6)
    for f in (0, .25, .5, .75, 1):
        y, q = ya + (yb - ya) * f, z * f
        hall.rod((x1 + .03, y, q), (x1 + .03, y, q + 1.02), .035, WHITE, 5)
    tri(col, [(x1 + .03, ya, 0), (x1 + .03, yb, z), (x1 + .03, yb, z + 1.4), (x1 + .03, ya, 1.4)], INK)
    for q in (.55, 1.05):
        hall.rod((x1, 12.15, z + q), (-23, 12.15, z + q), .04, SUN if q > 1 else WHITE, 6)
    hard((x1 - 23) / 2, 12.15, z + .7, 3.0, .08, 1.4)


# ---------------------------------------------------------------- the ride on the line
VAT = (18.0, 27.0)
GUM = (-19.5, 26.0)
TRAM = [(0, 4.4), (-5, 4.8), (-6.9, 7.5), (-7.1, 11), (-9.5, 14.4), (-16, 16), (-23, 17.6), (-24.9, 21), (-25.8, 26), (-25.2, 32), (-22.6, 35.6), (-22, 38), (-21.6, 41), (-18.5, 44.2), (-12, 45.2), (-6, 45.3),
        (0, 45.2), (8, 45), (16, 44.8), (22, 42.8), (24, 38), (25.2, 33), (25.4, 26), (24.6, 18), (20, 13.6), (12, 13.25), (7.8, 12), (6.9, 9), (6.6, 6.8), (4.6, 4.8)]


def near_tram(x, y, r=1.75):
    return any((Vector((x, y)) - Vector((p.x, p.y))).length < r for p in TRAMLINE)


def on_belt(x, y):
    return -14.8 < x < 11.8 and 20.4 < y < 29.1


def build_line():
    vx, vy = VAT
    gx, gy = GUM
    pts = [(20, 12.75, 5.06), (20, 15.5, 5.06), (20, 19, 5.3), (19.6, 21.6, 6.3), (19.2, 23.6, 5.9), (19.6, 25.0, 4.7)]
    for k in range(7):                                       # a lap round the inside of the vat
        a = radians(-30 + 35 * k)
        pts.append((vx + 2.3 * cos(a), vy + 2.3 * sin(a), 4.35))
    pts += [(14.3, 27.6, 5.4), (12.6, 30.4, 6.2), (10.6, 32.6, 5.9), (8, 33, 5.5), (3, 33, 5.5), (-2, 33, 5.6), (-8, 33, 6.0), (-14, 32.6, 6.5)]
    for k in range(19):                                      # one and a half turns down round the gumball machine
        a = radians(90 + 540 * k / 18)
        pts.append((gx + 5.2 * cos(a), gy + 5.2 * sin(a), 6.6 - 3.3 * k / 18))
    pts += [(-15, 18.9, 3.3), (-11, 18, 3.35), (-6, 18, 3.5), (-1, 18, 3.6), (3, 18, 3.7), (5.2, 17.9, 3.4), (7.4, 17.6, 2.2), (9.4, 17.3, 1.35), (11.2, 17.1, 1.1), (12.8, 17, 1.0)]
    pts = spline(pts, .5)
    fr = frames(pts)
    sweep(line, fr, [(-.72, 0), (.72, 0), (.72, -.14), (-.72, -.14)], [DARK, "4a525f"], closed=True, every=1)
    for s in (-1, 1):
        sweep(line, fr, [(s * .72, -.2), (s * .84, -.2), (s * .84, .16), (s * .72, .16)], [ROSE, WHITE], closed=True, every=3)
    for p, s, u in fr[6:-6:11]:
        if not near_tram(p.x, p.y) and not on_belt(p.x, p.y) and (Vector((p.x, p.y)) - Vector(VAT)).length > 4.6 and abs(p.y - 33) > .8:
            line.rod((p.x, p.y, 0), (p.x, p.y, p.z - .2), .14, LILAC, 8)
            line.lathe([(0, .34, .34, p.y, p.x), (.12, .28, .28, p.y, p.x)], DARK, 8)
            hard(p.x, p.y, 1.2, .3, .3, 2.4)
    LAY["ride"] = dict(pts=rounded(pts), start=[20, 11.2, 5], end=[10.2, 15.6, 0])
    dist, total = [0.0], 0.0
    for a, b in zip(pts, pts[1:]):
        total += (b - a).length
        dist.append(total)
    floor_ = 0
    for name, at, speed, words in (("start", (20, 13.5, 5.1), 3.0, "Please keep your arms inside the recipe."), ("vat", (19.4, 24.2, 5.4), 3.4, "Mixing.  You are now 4% strawberry."), ("climb", (14.3, 27.8, 5.5), 3.2, ""),
                                   ("oven", (9.8, 33, 5.6), 2.6, "Baking.  Please rise."), ("sprinkle", (-1, 33, 5.6), 3.2, "Sprinkles!"), ("stamp", (-6.6, 33, 5.9), 3.0, "Stamping.  Mind your hat."),
                                   ("spiral", (-17, 31.4, 6.5), 6.0, "Round the gumball machine."), ("wrap", (-11.6, 18.1, 3.4), 2.4, "Wrapping."), ("scan", (-3, 18, 3.55), 1.6, "Quality control..."),
                                   ("reject", (1.6, 18, 3.65), 2.6, "REJECTED.  Contains one visitor."), ("chute", (4.6, 18, 3.5), 8.5, "")):
        k = min(range(floor_, len(pts)), key=lambda i: (pts[i] - Vector(at)).length)
        floor_ = k
        LAY["zones"].append(dict(name=name, s=round(dist[k], 2), speed=speed, words=words))
    LAY["zones"][0]["s"] = 0
    # station on the catwalk
    for x in (18.5, 21.5):
        line.rod((x, 12.2, 5), (x, 12.2, 8.2), .09, WHITE, 8)
    line.cbox(20, 12.2, 8.0, 3.8, .24, .8, ROSE, .06)
    for f, o in (("-y", -.14), ("+y", .14)):
        signs.text("RIDE THE LINE", 20, 12.2 + o, 8.0, .42, WHITE, f, fit=3.4)
    # machines the line runs through: oven, sprinkler, two stamps, wrapper, scanner
    for s in (-1, 1):
        line.cbox(5.5, 33 + s * 1.45, 6.2, 8, .5, 3.0, ORANGE, .1)
    line.cbox(5.5, 33, 7.85, 8, 3.4, .5, ORANGE, .1)
    line.cbox(5.5, 33, 5.0, 8, 3.2, .34, "b8562e", .06)
    for k in range(5):
        for s in (-1, 1):
            line.box(2.7 + k * 1.4, 33 + s * 1.18, 6.2, .9, .05, .5, HOT)
            line.box(2.7 + k * 1.4, 33 + s * 1.72, 6.2, .8, .06, .6, HOT)
    for x in (3, 8):
        line.lathe([(8.1, .5, .5, 33, x), (9.6, .4, .4, 33, x), (9.7, .6, .6, 33, x), (10, .6, .6, 33, x)], "b8562e", 10)
        for s in (-1, 1):
            line.rod((x, 33 + s * 1.5, 0), (x, 33 + s * 1.5, 4.9), .2, FRAME, 8)
            hard(x, 33 + s * 1.5, 1.2, .4, .4, 2.4)
    signs.text("OVEN 451", 5.5, 31.26, 7.55, .6, WHITE, "-y")
    for x, c in ((-2.4, LILAC), (-4.2, MINT)):               # sprinkle hoppers over the line
        line.lathe([(7.6, .22, .22, 33, x), (8.4, .9, .9, 33, x), (9.6, .9, .9, 33, x)], c, 10)
        for k in range(12):
            line.box(x + .6 * cos(k * 2.4), 33 + .6 * sin(k * 2.4), 9.65, .26, .1, .1, CANDY[k % 8], tilt_z=k)
        for s in (-1, 1):
            line.rod((x, 33 + s * 1.2, 5.2), (x, 33 + s * .8, 8.6), .07, WHITE, 6)
    for k, x in enumerate((-8, -11)):                        # stamps above the line
        z = 6.0 + k * .25
        for s in (-1, 1):
            line.cbox(x, 33 + s * 1.15, z + 1.2, .5, .3, 3.2, TEALS, .05)
        line.cbox(x, 33, z + 2.9, .9, 2.8, .7, TEALS, .08)
        m = Builder()
        m.lathe([(0, .62, .62), (.3, .7, .7), (.45, .3, .3), (1.7, .16, .16)], CHERRY, 12)
        S.add(m, f"LineStamp_{k + 1}", (x, 33, z + 1.75))
    for s in (-1, 1):                                        # wrapper drum frame
        line.cbox(-9.6, 18 + s * 1.5, 3.9, .7, .3, 3.0, LILAC, .06)
    line.cbox(-9.6, 18, 5.5, .9, 3.4, .5, LILAC, .08)
    m = Builder()
    for k in range(16):
        a, b = k * tau / 16, (k + 1) * tau / 16
        q = lambda t, r, x: (x, r * cos(t), r * sin(t))
        m.surface([[q(a, 1.15, -.5), q(b, 1.15, -.5), q(b, 1.28, -.5), q(a, 1.28, -.5)], [q(a, 1.15, .5), q(b, 1.15, .5), q(b, 1.28, .5), q(a, 1.28, .5)]], (ROSE, WHITE)[k % 2])
    S.add(m, "Wrapper", (-9.6, 18, 4.1))
    for x in (-1.9, .3):                                     # quality control arch
        for s in (-1, 1):
            line.cbox(x, 18 + s * 1.25, 4.0, .34, .3, 3.0, WHITE, .05)
        line.cbox(x, 18, 5.6, .34, 2.8, .4, WHITE, .05)
        line.box(x, 18, 5.37, .2, 2.0, .06, NEON)
    line.cbox(-.8, 18, 6.2, 2.6, .3, .8, DARK, .05)
    for f, o in (("-y", -.18), ("+y", .18)):
        signs.text("QUALITY?", -.8, 18 + o, 6.2, .5, GOLDEN, f)
    line.lathe([(0, 2.5, 2.5, 17, 13.4), (.35, 2.6, 2.6, 17, 13.4), (.5, 2.3, 2.3, 17, 13.4)], DARK, 16)   # marshmallow pit
    for k in range(46):
        a, r = k * 2.4, 2.2 * ((k + .5) / 46) ** .5
        line.lathe([(.3, .2, .2, 17 + r * sin(a), 13.4 + r * cos(a)), (.62 + .12 * (k % 3), .22, .22, 17 + r * sin(a), 13.4 + r * cos(a))], (WHITE, PINK, "fbe3ea", "dff1ea")[k % 4], 8)
    hard(13.4, 17, .3, 3.6, 3.6, .6)
    hard(13.4, 17, .3, 3.6, 3.6, .6, pi / 4)
    line.cbox(15.8, 19.6, 1.6, .16, 2.6, 1.0, CHERRY, .04)
    line.rod((15.8, 19.6, 0), (15.8, 19.6, 1.2), .08, WHITE, 6)
    signs.text("REJECTS", 15.7, 19.6, 1.6, .5, WHITE, "-x")
    m = Builder()                                            # the sweet tin you ride in
    m.lathe([(.04, .58, .58), (.1, .62, .62), (.62, .66, .66), (.66, .72, .72), (.72, .72, .72), (.7, .6, .6), (.16, .56, .56)], SUN, 14)
    m.lathe([(.24, .655, .655), (.46, .67, .67)], CHERRY, 14)
    S.add(m, "Tin", (20, 13.2, 5.07))
    m = Builder()
    figure(m, (0, -.1, .16), 0, SIT, skin="e7a777", hair="5e3a2e", top=TEALS, bottom=DARK, sleeves=True, legs=True, shoes=INK)
    S.add(m, "You_Sit", (0, -60, 0))
    for k in range(8):
        m = Builder()
        c = CANDY[k]
        if k % 2:
            m.cbox(0, 0, .32, .8, .8, .56, c, .06)
            m.box(0, 0, .33, .84, .18, .6, WHITE)
            m.box(0, 0, .33, .18, .84, .6, WHITE)
        else:
            sweet(m, 0, 0, .34, .34, c)
        S.add(m, f"Parcel_{k + 1}", (20, 14 + k, 5.1))


def sweet(m, x, y, z, r, c, c2=WHITE):
    """Wrapped sweet lying along X."""
    for k in range(6):
        a, b = -r + k * r / 3, -r + (k + 1) * r / 3
        f = lambda q: r * max(.35, (1 - (q / r) ** 2 * .75) ** .5)
        m.surface([[(x + q, y + f(q) * cos(t * tau / 10), z + f(q) * sin(t * tau / 10)) for t in range(10)] for q in (a, b)], c if k % 2 else c2)
    for s in (-1, 1):
        m.surface([[(x + s * q, y + h * cos(t * tau / 8) * .4, z + h * sin(t * tau / 8)) for t in range(8)] for q, h in ((r, r * .3), (r * 1.7, r * .85))], c)


# ---------------------------------------------------------------- belts to walk on, with stamps
BZ = .5


def build_belts():
    """Four belts in a ring, 2 m wide. Each one owns the corner it starts in, so nobody gets pinned in a corner."""
    for k, (x0, x1, y0, y1, vx, vy) in enumerate(((-14.4, 9.4, 26.6, 28.6, 2.2, 0), (9.4, 11.4, 22.9, 28.6, 0, -2.2), (-12.4, 11.4, 20.9, 22.9, -2.2, 0), (-14.4, -12.4, 20.9, 26.6, 0, 2.2))):
        m = Builder()
        m.box((x0 + x1) / 2, (y0 + y1) / 2, BZ - .05, x1 - x0, y1 - y0, .1, DARK)
        S.add(m, f"Belt_{k + 1}")
        hall.box((x0 + x1) / 2, (y0 + y1) / 2, .2, x1 - x0 - .1, y1 - y0 - .1, .4, "7b6a86")
        LAY["belts"].append(dict(node=f"Belt_{k + 1}", min=[x0, y0], max=[x1, y1], top=BZ, flow=[vx, vy]))
    for a, b, c, d in ((-14.45, 11.45, 28.68, .16), (-12.3, 9.3, 26.5, .16), (-12.3, -3.3, 23.0, .16), (-.7, 9.3, 23.0, .16), (-14.45, -3.6, 20.8, .16), (-.4, 11.45, 20.8, .16)):
        hall.cbox((a + b) / 2, c, .36, b - a, d, .72, ROSE, .03)
        hard((a + b) / 2, c, .36, b - a, d, .72)
    for x, a, b in ((-14.5, 20.8, 28.68), (11.5, 20.8, 28.68), (-12.28, 23, 26.5), (9.28, 23, 26.5)):
        hall.cbox(x, (a + b) / 2, .36, .16, b - a, .72, ROSE, .03)
        hard(x, (a + b) / 2, .36, .16, b - a, .72)
    for y0, y1 in ((19.2, 20.9), (24.4, 22.9)):              # ramps on and off: outside and into the middle
        for m, c in ((hall, SUN), (col, INK)):
            m.surface([[(x, y0, 0), (x, y1, BZ - .01), (x, y1, 0)] for x in (-3.4, -.6)], c)
    for k in range(3):
        hall.box(-2, 19.5 + k * .45, .13 + k * .132, 1.4 - k * .4, .1, .05, WHITE, tilt_x=.287)
    for k, x in enumerate((-8.5, -3.5, 1.5)):                # stamps over the north belt
        for y in (26.2, 29.0):
            hall.cbox(x, y, 2.4, .7, .4, 4.8, (TEALS, LILAC, ORANGE)[k], .06)
            hard(x, y, 1.5, .7, .4, 3.0)
        hall.cbox(x, 27.6, 4.6, 1.5, 3.4, .9, (TEALS, LILAC, ORANGE)[k], .1)
        for y in (25.95, 29.25):
            hall.disc(x, y, 4.6, .3, .1, SUN, "y", 12)
        m = Builder()
        m.cbox(0, 0, .2, 1.5, 1.7, .4, CHERRY, .06)
        m.lathe([(.4, .5, .5), (.7, .22, .22), (2.2, .2, .2)], "c3c9cc", 10)
        for s in (-1, 1):
            m.box(0, s * .87, .2, 1.3, .03, .16, SUN)
        S.add(m, f"Stamp_{k + 1}", (x, 27.6, 2.5))
        LAY["stamps"].append(dict(node=f"Stamp_{k + 1}", at=[x, 27.6], phase=k * 2.0, low=BZ + .42, high=2.5))
    hall.lathe([(3.2, .2, .2, 21.9, 5), (4.0, 1.0, 1.0, 21.9, 5), (5.2, 1.0, 1.0, 21.9, 5)], MINT, 12)      # sprinkle hopper over the south belt
    LAY["hopper"] = [5, 21.9, 3.1]
    for y in (20.6, 23.2):
        hall.rod((5, y, 0), (5, 21.9 + (y - 21.9) * .7, 4.6), .1, WHITE, 7)
    for k in range(14):
        hall.box(5 + .7 * cos(k * 2.4), 21.9 + .7 * sin(k * 2.4), 5.22, .3, .12, .12, CANDY[k % 8], tilt_z=k)
    for k in range(9):                                       # goods riding round with you
        m = Builder()
        if k % 3 == 0:
            sweet(m, 0, 0, .26, .26, CANDY[k % 8])
        elif k % 3 == 1:
            m.lathe([(0, .3, .3), (.36, .32, .32)], (PINK, WHITE, MINT)[k // 3], 10)
        else:
            m.cbox(0, 0, .18, .62, .42, .36, CHOC, .05)
            m.box(0, 0, .37, .5, .06, .03, "8a5a3c")
        S.add(m, f"Goods_{k + 1}", (-10 + k * 2, 27.6, BZ))
    # the middle: taffy puller and two robot arms
    hall.cbox(1.2, 24.75, .5, 3.0, 1.6, 1.0, LILAC, .1)
    hard(1.2, 24.75, 1.2, 3.0, 1.6, 2.4)
    hall.cbox(1.2, 25.3, 1.9, 2.6, .4, 1.9, LILAC, .08)
    for k, x in enumerate((.5, 1.9)):
        m = Builder()
        m.disc(0, 0, 0, .3, .2, SUN, "y", 10)
        for s in (-1, 1):
            m.rod((0, -.1, 0), (s * .62, -.1, 0), .07, "c3c9cc", 6)
            m.rod((s * .62, .0, 0), (s * .62, -.75, 0), .07, "c3c9cc", 6)
        m.strand([(-.62, -.45, 0, .13), (-.2, -.45, .12, .1), (.2, -.45, -.12, .1), (.62, -.45, 0, .13)], PINK, 7)
        S.add(m, f"Puller_{k + 1}", (x, 25.05, 2.2))
    for k, (x, c) in enumerate(((-8.6, MINT), (6.6, SUN))):
        drum(hall, x, 24.7, 0, .8, .7, DARK, 12)
        m = Builder()
        m.lathe([(0, .55, .55), (.3, .5, .5)], c, 12)
        m.cbox(0, .1, 1.1, .36, .4, 1.9, c, .08)
        m.disc(0, .1, 2.0, .34, .5, DARK, "x", 12)
        S.add(m, f"Arm_{k + 1}", (x, 24.7, .8))
        m = Builder()
        m.cbox(0, .8, 0, .28, 1.7, .3, c, .07)
        m.ball(0, 1.65, 0, .24, DARK, 8, 5)
        for s in (-1, 1):
            m.rod((s * .12, 1.7, 0), (s * .3, 2.0, -.1), .06, "c3c9cc", 6)
            m.rod((s * .3, 2.0, -.1), (s * .12, 2.25, -.14), .06, "c3c9cc", 6)
        sweet(m, 0, 2.15, -.14, .16, CHERRY)
        S.add(m, f"Forearm_{k + 1}", (x, 24.8, 2.8))
        LAY["arms"].append([x, 24.7, 2.0])


# ---------------------------------------------------------------- the big machines
def googly(x, y, z, r, face):
    """An eye on a machine. Its pupil follows the player."""
    k = len(LAY["eyes"]) + 1
    d = Vector((*face, 0)).normalized()
    hall.oval(x, y, z, r, r, r, WHITE, n=12, m=8)
    m = Builder()
    m.oval(0, 0, 0, r * .5, r * .5, r * .5, INK, n=10, m=6)
    S.add(m, f"Pupil_{k}", tuple(Vector((x, y, z)) + d * r * .62))
    LAY["eyes"].append(dict(node=f"Pupil_{k}", at=[x, y, z], r=r * .62))


def gear(name, x, y, z, r, c, teeth, rate, axis="y"):
    m = Builder()
    n = teeth * 4
    row = [r * (1.0 if k % 4 in (0, 1) else .84) for k in range(n)]
    P = lambda k, q, d: (row[k] * q * cos(k * tau / n), d, row[k] * q * sin(k * tau / n))
    m.surface([[P(k, 1, d) for k in range(n)] for d in (-.16, .16)], c)
    m.disc(0, 0, 0, r * .55, .42, WHITE, "y", 14)
    m.disc(0, 0, 0, r * .4, .5, c, "y", 14)
    m.disc(0, 0, 0, r * .14, .66, DARK, "y", 8)
    for k in range(5):
        a = k * tau / 5
        m.disc(r * .27 * cos(a), 0, r * .27 * sin(a), r * .07, .54, WHITE, "y", 7)
    S.add(m, name, (x, y, z))
    LAY["gears"].append(dict(node=name, rate=rate))


def build_machines():
    # the Mixer: an open vat with a face
    x, y = VAT
    for k in range(20):
        a, b = k * tau / 20, (k + 1) * tau / 20
        for r0, r1, z0, z1, c in ((3.1, 3.8, .6, 2.0, ROSE), (3.8, 3.8, 2.0, 4.3, PINK if k % 4 < 2 else WHITE), (3.8, 4.0, 4.3, 4.4, SUN), (4.0, 4.0, 4.4, 4.7, SUN), (4.0, 3.6, 4.7, 4.7, SUN), (3.6, 3.6, 4.7, 3.4, "f7dde4")):
            tri(hall, [(x + r0 * cos(a), y + r0 * sin(a), z0), (x + r0 * cos(b), y + r0 * sin(b), z0), (x + r1 * cos(b), y + r1 * sin(b), z1), (x + r1 * cos(a), y + r1 * sin(a), z1)], c)
    hall.lathe([(0, 2.4, 2.4, y, x), (.7, 3.15, 3.15, y, x), (2.4, 3.55, 3.55, y, x)], DARK, 16)
    for k in range(18):
        a = k * 2.1
        r = .7 + 2.4 * ((k % 6) / 6.0)
        hall.ball(x + r * cos(a), y + r * sin(a), 3.35 + .08 * (k % 3), .26, (WHITE, CHERRY, SUN, MINT)[k % 4], 7, 5)
    for a in (0, pi / 4):
        hard(x, y, 2.35, 6.9, 6.9, 4.7, a)
    m = Builder()
    rings = [[(r * cos(t * tau / 24), r * sin(t * tau / 24), .02 * sin(r * 2.4 - t * .5)) for t in range(24)] for r in (.3, 1.0, 1.8, 2.7, 3.56)]
    m.surface(rings, ROSE, closed=True, caps=False)
    m.lathe([(0, .3, .3), (.01, .3, .3)], ROSE, 16)
    S.add(m, "Goo", (x, y, 3.92), see_through=(ROSE, .72))
    m = Builder()
    m.rod((0, 0, 0), (0, 0, 6.3), .18, "c3c9cc", 8)
    for s in (-1, 1):
        m.rod((0, 0, 3.4), (s * 1.0, 0, 3.2), .12, "c3c9cc", 7)
        m.strand([(s * 1.0, 0, 3.2, .1), (s * 1.25, 0, 1.6, .1), (s * .9, 0, .25, .1), (0, 0, .02, .1)], "c3c9cc", 7)
    S.add(m, "Stirrer", (x, y, 3.7))
    hall.cbox(x, y, 10.2, 1.6, 1.6, 1.0, TEALS, .12)
    hall.rod((x, y, 10.6), (x, y, 11.9), .3, DARK, 8)
    for s in (-1, 1):
        a = radians(-128 + s * 13)
        googly(x + 3.95 * cos(a), y + 3.95 * sin(a), 3.3, .62, (cos(a), sin(a)))
    smile = [radians(-128 + d) for d in range(-18, 19, 6)]
    hall.strand([(x + 3.86 * cos(a), y + 3.86 * sin(a), 2.0 + .4 * abs((a - radians(-128)) / radians(18)) ** 2, .1) for a in smile], INK, 6)
    signs.text("MIXER", x, y - 4.02, 4.55, .2, INK, "-y")
    # gumball machine
    x, y = GUM
    drum(hall, x, y, 0, .5, 2.5, DARK, 18)
    drum(hall, x, y, .5, 2.6, 2.0, CHERRY, 16, top=1.5)
    hall.lathe([(2.6, 1.9, 1.9, y, x), (2.85, 2.2, 2.2, y, x), (3.0, 1.9, 1.9, y, x)], SUN, 16)
    hall.lathe([(8.3, 1.5, 1.5, y, x), (8.6, 1.8, 1.8, y, x), (9.0, 1.3, 1.3, y, x), (9.5, .3, .3, y, x), (9.9, .3, .3, y, x)], CHERRY, 16)
    glass.oval(x, y, 5.65, 2.95, 2.95, 2.95, GLASS, n=18, m=12)
    m = Builder()
    for k in range(120):
        u, t = 1 - 2 * (k + .5) / 120, k * 2.39996
        r = 2.45 * (1 - u * u) ** .5
        if u < .55:
            m.ball(r * cos(t), r * sin(t), 2.45 * u, .33, CANDY[k % 8], 7, 5)
    m.lathe([(1.15, 2.1, 2.1), (1.32, 1.7, 1.7)], ROSE, 14)
    S.add(m, "Globe", (x, y, 5.6))
    hall.cbox(x + 1.0, y - 1.75, 1.2, .9, .5, 1.0, "c3c9cc", .08)
    hall.disc(x + 1.0, y - 2.05, 1.4, .22, .12, SUN, "y", 8)
    for s in (-1, 1):
        googly(x - .2 + s * .5 - .4, y - 1.75, 2.1, .4, (0, -1))
    # gears and a wheel of lollipops on the north wall
    for n, x, z, r, c, t, v in (("Gear_1", -14.6, 8.2, 2.0, SUN, 12, .5), ("Gear_2", -11.28, 9.6, 1.5, ROSE, 9, -.667), ("Gear_3", -11.6, 6.55, 1.2, MINT, 7, -.857), ("Gear_4", -8.55, 8.15, 1.4, LILAC, 8, .75)):
        gear(n, x, 37.45, z, r, c, t, v)
    m = Builder()
    m.disc(0, 0, 0, .6, .5, DARK, "y", 12)
    for k in range(8):
        a = k * tau / 8
        m.rod((.5 * cos(a), 0, .5 * sin(a)), (2.3 * cos(a), 0, 2.3 * sin(a)), .08, WHITE, 6)
        lolly(m, 2.6 * cos(a), 0, 2.6 * sin(a), .62, CANDY[k])
    S.add(m, "Wheel", (14, 37.2, 8.2))
    # sugar boilers under the oven
    for k, x in enumerate((-1.2, 1.6, 10.6)):
        c = (MINT, SKY, LILAC)[k]
        hall.lathe([(.3, .7, .7, 36.2, x), (.7, 1.1, 1.1, 36.2, x), (2.9, 1.1, 1.1, 36.2, x), (3.5, .5, .5, 36.2, x), (4.0, .3, .3, 36.2, x)], c, 14)
        hard(x, 36.2, 1.8, 1.9, 1.9, 3.6)
        for s in (-1, 1):
            hall.rod((x + s * .7, 35.7, 0), (x + s * .7, 35.7, .9), .09, DARK, 6)
        hall.lathe([(1.7, 1.13, 1.13, 36.2, x), (1.9, 1.13, 1.13, 36.2, x)], WHITE, 14)
        hall.disc(x, 35.08, 2.4, .34, .12, WHITE, "y", 12)
        hall.box(x + .08, 35.0, 2.48, .05, .03, .26, CHERRY, tilt_y=-.5)
    # pipes that go nowhere sensible
    for path, c in (([(-1.2, 36.2, 4, .2), (-1.2, 36.2, 10.6, .2), (-6, 36.2, 10.9, .2), (-6, 30.5, 10.6, .2), (-6, 24, 10.8, .2), (-19.5, 24, 10.8, .2), (-19.5, 26, 9.9, .2)], ROSE),
                    ([(1.6, 36.2, 4, .16), (1.6, 36.2, 11.2, .16), (12, 36, 11.2, .16), (18, 32, 11.2, .16), (21, 28, 11.0, .16), (21, 27, 10.3, .16), (18.6, 27, 10.3, .16)], MINT),
                    ([(10.6, 36.2, 4, .18), (10.6, 36.2, 10.4, .18), (3, 35.6, 10.4, .18), (3, 33, 10, .18)], SUN),
                    ([(27.6, 14, 1, .2), (27.6, 14, 8, .2), (27.6, 20, 8.6, .2), (27.6, 20, 10.8, .2), (10, 20, 10.8, .2), (5, 21.9, 10.6, .2), (5, 21.9, 5.2, .2)], LILAC),
                    ([(-27.6, 36, .5, .2), (-27.6, 36, 4.6, .2), (-27.6, 31, 4.9, .2), (-27.6, 24, 4.6, .2), (-27.6, 24, 10.6, .2), (-14.6, 24.5, 11.2, .2), (-8.5, 27.6, 11, .2), (-8.5, 27.6, 5, .2)], SKY)):
        pipe(path, c)
    worker(15.2, 21.4, 40, PRESENT)
    worker(-6.0, 24.6, 0, WAVE, MINT)
    worker(-11, 31.2, 200, STAND)
    worker(22.6, 33.8, 150, STAND, SUN, "hardhat")
    worker(4, 10.8, 0, WAVE, WHITE, z=5.0)
    visitor(-12, 10.6, 10, STAND, z=5.0)
    visitor(-18.8, 19.0, 330, WAVE)
    visitor(-4.6, 18.6, 350, STAND)


def pipe(path, c):
    pts = [Vector(p[:3]) for p in path]
    for p, q, r in zip(pts, pts[1:], (p[3] for p in path)):
        pipes.rod(tuple(p), tuple(q), r, c, 8)
        d = (q - p).normalized()
        for k in range(1, int((q - p).length / 3) + 1):
            o = p + d * k * 3
            if (o - q).length > .5:
                pipes.rod(tuple(o - d * .12), tuple(o + d * .12), r * 1.35, WHITE, 8)
    for p, r in zip(pts[1:-1], (p[3] for p in path[1:-1])):
        pipes.ball(*p, r * 1.4, c, 8, 6)


def lolly(m, x, y, z, r, c, axis="y"):
    for k in range(12):                                      # swirl of alternating wedges
        a, b = k * tau / 12, (k + 1) * tau / 12
        for s in (-1, 1):
            tri(m, [(x, y + s * .16, z), (x + r * cos(a), y + s * .1, z + r * sin(a)), (x + r * cos(b), y + s * .1, z + r * sin(b))], c if k % 2 else WHITE)
        tri(m, [(x + r * cos(a), y - .1, z + r * sin(a)), (x + r * cos(b), y - .1, z + r * sin(b)), (x + r * cos(b), y + .1, z + r * sin(b)), (x + r * cos(a), y + .1, z + r * sin(a))], c)


# ---------------------------------------------------------------- tour tram
def build_tram():
    fr = [(Vector((p.x, p.y, .014)), s, u) for p, s, u in frames(TRAMLINE, closed=True)]
    for m, a, b, c in ((pipes, -1.0, 1.0, "b08fa8"), (pipes, -.62, -.5, WHITE), (pipes, .5, .62, WHITE)):
        lift = 0 if c != WHITE else .012
        rows = [[tuple(p + s * q + UP * lift) for q in (a, b)] for p, s, u in fr]
        for k in range(len(rows)):
            q, w = rows[k], rows[(k + 1) % len(rows)]
            tri(m, [q[0], q[1], w[1], w[0]], c)
    LAY["tram"] = dict(pts=rounded(TRAMLINE), gap=2.7)
    LAY["tour"] = []
    dist, total = [0.0], 0.0
    for a, b in zip(TRAMLINE, TRAMLINE[1:]):
        total += (b - a).length
        dist.append(total)
    last = 0
    for at, stop, words in (((0, 4.4), 6.0, "All aboard the factory tour.  Anything that licks you is staff."), ((-7.1, 10.5), 0, "The machine hall.  Nine machines.  We only understand two of them."), ((-16, 16), 3.5, "Above you, the line.  If a visitor goes past in a tin, do wave."),
                            ((-25.8, 25), 3.5, "The gumball machine.  It has been watching you since the car park."), ((-22, 39), 0, "The experiment lab.  Every sweet here is legal in at least one country."), ((-15, 44.9), 5.0, "Hop off and taste something.  Effects wear off.  They always have so far."),
                            ((-3, 45.3), 0, "The jelly room.  Please do not tell the jelly it is dessert."), ((12, 44.9), 4.0, "Bounce on the cubes.  Something golden sits on the high ledge."), ((25.4, 28), 3.5, "The Mixer.  Nine tonnes of strawberry and one very good hat."),
                            ((13, 13.9), 3.0, "The reject pit.  Soft landings since last Tuesday."), ((6.8, 8), 0, "Back to the lobby.  Please count your fingers and your children.")):
        k = min(range(last, len(TRAMLINE)), key=lambda i: (TRAMLINE[i] - Vector((*at, 0))).length)
        last = k
        LAY["tour"].append(dict(s=round(dist[k], 2), wait=stop, words=words))
    m = Builder()                                            # engine: a bonbon on wheels. nose along +Y
    m.cbox(0, 0, .34, 1.5, 2.2, .3, DARK, .06)
    m.lathe([(.5, .72, .95), (.75, .8, 1.05), (1.0, .74, .98), (1.25, .5, .7), (1.36, .2, .3)], CHERRY, 14)
    m.lathe([(.5, .74, .97), (.6, .8, 1.03)], WHITE, 14)
    m.rod((0, .5, 1.2), (0, .5, 1.8), .12, SUN, 8)
    m.lathe([(1.75, .12, .12, .5), (2.0, .28, .28, .5), (2.05, .2, .2, .5)], SUN, 10)
    for s in (-1, 1):
        m.ball(s * .34, .88, .98, .16, WHITE, 8, 6)
        m.ball(s * .34, 1.01, 1.0, .08, INK, 7, 5)
        m.ball(s * .5, 1.0, .5, .1, BULB, 7, 5)
        for y in (-.7, .7):
            m.disc(s * .72, y, .26, .25, .14, SUN, "x", 12)
            m.disc(s * .72, y, .26, .1, .18, DARK, "x", 8)
    figure(m, (0, -.62, 1.02), 0, DRIVE, skin="bf7651", hair="221d24", top=ROSE, bottom=DARK, trim=WHITE, coat=True, legs=True, shoes=INK, hat="porkpie")
    S.add(m, "Tram_1", (0, 4.4, .03), 90)
    for k in range(2, 5):
        m = Builder()
        c = (None, None, SUN, MINT, LILAC)[k]
        m.cbox(0, 0, .34, 1.5, 2.2, .24, DARK, .06)
        m.cbox(0, 0, .56, 1.6, 2.2, .22, c, .06)
        for s in (-1, 1):
            m.cbox(s * .76, 0, .86, .1, 2.2, .5, c, .04)
            for y in (-1.0, 1.0):
                m.rod((s * .72, y, 1.0), (s * .72, y, 2.35), .04, WHITE, 6)
            for y in (-.7, .7):
                m.disc(s * .72, y, .26, .25, .14, WHITE, "x", 12)
                m.disc(s * .72, y, .26, .1, .18, DARK, "x", 8)
        for y in (-.75, .35):
            m.cbox(0, y, .74, 1.36, .5, .2, WHITE, .05)
            m.cbox(0, y - .28, 1.06, 1.36, .1, .6, WHITE, .04)
        for j in range(8):
            y0, y1 = -1.15 + j * .2875, -1.15 + (j + 1) * .2875
            m.surface([[(x, y, z) for x, z in ((-.85, 2.32), (0, 2.6), (.85, 2.32), (0, 2.52))] for y in (y0, y1)], c if j % 2 else WHITE)
        m.rod((0, 1.0, .34), (0, 1.6, .34), .05, "c3c9cc", 6)
        if k > 2:
            for s in (-1, 1):
                if (k + s) % 4:
                    who = dict(FOLK[(k * 2 + s) % 8])
                    who.update(top=who.get("top") or TEALS, bottom=DARK, legs=True, sleeves=True, shoes=INK)
                    figure(m, (s * .36, .3, .8), 0, SIT, **who)
        S.add(m, f"Tram_{k}", (2.7 * (k - 1), 4.4, .03), 90)


# ---------------------------------------------------------------- lobby, shop, store
def build_low():
    block(low, 0, 7.6, 0, 5.2, .9, 1.1, ROSE, .08)            # desk
    low.box(0, 7.6, 1.13, 5.5, 1.2, .08, WHITE)
    worker(0, 8.45, 180, WAVE, ROSE, "porkpie")
    low.cbox(0, 8.78, 3.72, 7.2, .12, 1.25, TEALS, .04)
    signs.text("FACTORY TOURS", 0, 8.7, 3.95, .62, WHITE, "-y")
    signs.text("HOP ON. HOLD ON.", 0, 8.7, 3.38, .3, SUN, "-y")
    for k in range(4):                                       # portraits of great sweets
        x = (-5.4, -4.2, 4.2, 5.4)[k]
        low.cbox(x, 8.8, 2.1, .9, .08, 1.1, GOLD, .03)
        low.box(x, 8.75, 2.1, .74, .04, .94, (MINT, PINK, SUN, SKY)[k])
        sub = Builder()
        sweet(sub, 0, 0, 0, .18, CANDY[k])
        graft(low, sub, Matrix.Translation((x, 8.7, 2.1)), {})
    for x in (-8.9, 8.9):                                    # gumdrop seats
        for y, c in ((1.2, MINT), (2.0, LILAC)):
            low.lathe([(0, .42, .42, y, x), (.3, .4, .4, y, x), (.5, .28, .28, y, x), (.56, .1, .1, y, x)], c, 12)
            hard(x, y, .25, .7, .7, .5)
    visitor(3.6, 2.0, 60)
    visitor(4.4, 2.6, 80, WAVE)
    # gift shop
    for y, x0, x1 in ((.5, -27, -19.6), (8.5, -26, -19.8)):
        shelf(x0, x1, y)
    shelf_y(-27.5, 2.0, 7.0)
    block(low, -13, 1.6, 0, 3.4, .9, 1.0, MINT, .06)
    low.box(-13, 1.6, 1.03, 3.6, 1.1, .07, WHITE)
    low.cbox(-13.6, 1.6, 1.28, .5, .4, .4, DARK, .05)
    worker(-13, .8, 0, WAVE, MINT, "cap")
    for x, y, c in ((-21.5, 4.6, CHERRY), (-16.6, 5.2, SUN)):
        low.lathe([(0, .9, .9, y, x), (.1, .9, .9, y, x), (.12, .15, .15, y, x), (.7, .15, .15, y, x), (.72, .95, .95, y, x), (.8, .95, .95, y, x)], WHITE, 14)
        hard(x, y, .4, 1.5, 1.5, .8)
        for k in range(16):
            a, r = k * 2.4, .7 * ((k + .5) / 16) ** .5
            low.ball(x + r * cos(a), y + r * sin(a), .93 + .16 * (k < 6) + .12 * (k < 3), .15, CANDY[(k + (c == SUN) * 3) % 8], 7, 5)
    signs.text("GIFT SHOP", -10.17 + .34, 4.4, 3.95, .55, ROSE, "+x")
    signs.text("SUGAR STORE", 9.83, 4.4, 3.95, .55, ROSE, "-x")
    visitor(-19.2, 6.8, 200)
    # sugar store: sacks, barrels, a crate maze and a duck nobody will explain
    for x, y, n in ((13, 7.6, 3), (15.2, 7.7, 2), (26.6, 2.0, 4), (26.7, 6.2, 2), (13, 1.3, 2)):
        for k in range(n):
            low.oval(x + .08 * (k % 2), y, .28 + k * .46, .78, .5, .3, (WHITE, CREAMY, "fbe3ea")[k % 3], n=10, m=6)
            low.box(x + .08 * (k % 2), y - .46, .3 + k * .46, .4, .08, .2, (ROSE, TEALS)[k % 2])
        hard(x, y, n * .24, 1.5, .9, n * .48)
    for k, (x, y) in enumerate(((17.4, 1.2), (18.6, 1.1), (18.0, 2.2), (24, 7.8))):
        c = (CHOC, CHERRY, SUN, MINT)[k]
        low.lathe([(0, .42, .42, y, x), (.15, .5, .5, y, x), (.95, .5, .5, y, x), (1.1, .42, .42, y, x)], c, 12)
        low.lathe([(.5, .515, .515, y, x), (.62, .515, .515, y, x)], WHITE, 12)
        hard(x, y, .55, .85, .85, 1.1)
    block(low, 22.6, 1.3, 0, 1.6, 1.4, 1.2, TAN, .05)
    block(low, 22.4, 1.4, 1.2, 1.1, 1.1, .9, "b58c5c", .05)
    m = Builder()
    m.oval(0, 0, .34, .38, .52, .32, GOLDEN, n=12, m=7)
    m.ball(0, .36, .82, .28, GOLDEN, 10, 7)
    m.surface([[(-.16, .58, .76), (.16, .58, .76), (.12, .86, .74), (-.12, .86, .74)], [(-.14, .58, .86), (.14, .58, .86), (.1, .84, .78), (-.1, .84, .78)]], ORANGE)
    for s in (-1, 1):
        m.ball(s * .15, .56, .92, .06, INK, 6, 4)
    S.add(m, "Duck", (22.4, 1.4, 2.1), 180)
    worker(20.4, 6.8, 220, STAND, SUN, "hardhat")


def jars(x, y, z, k, m):
    c = CANDY[k % 8]
    m.lathe([(z, .15, .15, y, x), (z + .3, .15, .15, y, x)], c, 8)
    m.lathe([(z + .3, .1, .1, y, x), (z + .36, .17, .17, y, x), (z + .42, .15, .15, y, x)], WHITE, 8)


def shelf(x0, x1, y):
    low.box((x0 + x1) / 2, y, 1.2, x1 - x0, .06, 2.4, TEALS)
    hard((x0 + x1) / 2, y, 1.2, x1 - x0, .6, 2.4)
    for j in range(4):
        z = .25 + j * .62
        low.box((x0 + x1) / 2, y, z, x1 - x0, .55, .06, WHITE)
        for k in range(int((x1 - x0) / .46)):
            jars(x0 + .3 + k * .46, y, z + .03, k * 3 + j * 5, low) if (k + j) % 4 else low.cbox(x0 + .3 + k * .46, y, z + .18, .34, .34, .3, CANDY[(k + j) % 8], .03)


def shelf_y(x, y0, y1):
    low.box(x, (y0 + y1) / 2, 1.2, .06, y1 - y0, 2.4, TEALS)
    hard(x, (y0 + y1) / 2, 1.2, .6, y1 - y0, 2.4)
    for j in range(4):
        z = .25 + j * .62
        low.box(x, (y0 + y1) / 2, z, .55, y1 - y0, .06, WHITE)
        for k in range(int((y1 - y0) / .46)):
            jars(x, y0 + .3 + k * .46, z + .03, k * 5 + j * 3, low)


# ---------------------------------------------------------------- experiment lab
SWEETS = [("float", "FLOATMALLOW", WHITE, "You weigh about as much as a sock."), ("shrink", "SHRINKLE", MINT, "Everything got bigger.  Or."), ("grow", "BIG CHEW", CHERRY, "Mind the lamps."), ("zoom", "ZOOM FIZZ", SUN, "Your shoes are filing a complaint."),
          ("back", "BACKWARDS TOFFEE", CHOC, "Forwards is now a suggestion."), ("boing", "BOING BAR", LIME, "You are the ball."), ("flip", "TOPSY DROP", SKY, "The ceiling sends its regards."), ("rainbow", "RAINBOW ROCK", LILAC, "You can taste Tuesday.")]


def build_lab():
    for k, (kind, name, c, words) in enumerate(SWEETS):
        x, y = -25.4 + k * 2.3, 48.6
        lab.lathe([(0, .5, .5, y, x), (.12, .5, .5, y, x), (.16, .34, .34, y, x), (.95, .34, .34, y, x), (1.0, .5, .5, y, x), (1.08, .5, .5, y, x)], WHITE, 12)
        lab.lathe([(.4, .36, .36, y, x), (.6, .36, .36, y, x)], c, 12)
        hard(x, y, .55, .8, .8, 1.1)
        for s in (-1, 1):
            lab.rod((x + s * .46, y + .1, 1.06), (x + s * .46, y + .1, 2.0), .025, WHITE, 5)
        lab.disc(x, y + .1, 2.0, .5, .08, NEON, "z", 14)
        lab.cbox(x, 49.75, 2.6, 2.0, .08, .5, c if c != WHITE else PINK, .03)
        signs.text(name, x, 49.69, 2.6, .26, INK if c in (SUN, LIME, MINT, SKY, WHITE) else WHITE, "-y", fit=1.8)
        m = Builder()
        if kind == "float":
            m.lathe([(-.16, .17, .17), (-.12, .2, .2), (.12, .2, .2), (.16, .17, .17)], WHITE, 12)
        elif kind == "shrink":
            m.ball(0, 0, 0, .09, MINT, 9, 6)
        elif kind == "grow":
            sweet(m, 0, 0, 0, .24, CHERRY)
        elif kind == "zoom":
            m.surface([[(a, d, b) for a, b in ((-.06, .26), (.14, .26), (.02, .04), (.14, .04), (-.1, -.26), (-.02, -.02), (-.14, -.02))] for d in (-.06, .06)], SUN)
        elif kind == "back":
            m.cbox(0, 0, 0, .34, .24, .2, CHOC, .04)
            m.cbox(0, 0, .1, .2, .14, .06, "8a5a3c", .02)
        elif kind == "boing":
            m.strand([(.14 * cos(j * .9), .14 * sin(j * .9), -.2 + j * .02, .035) for j in range(21)], LIME, 6)
        elif kind == "flip":
            m.lathe([(-.18, .03, .03), (0, .17, .17), (.06, .18, .18), (.18, .08, .08)], SKY, 10)
        else:
            for j in range(6):
                m.lathe([(-.24 + j * .08, .1, .1), (-.16 + j * .08, .1, .1)], (CHERRY, ORANGE, SUN, LIME, SKY, LILAC)[j], 10)
        S.add(m, f"Sweet_{k + 1}", (x, y, 1.42))
        LAY["sweets"].append(dict(node=f"Sweet_{k + 1}", kind=kind, name=name, at=[x, y, 1.42], words=words))
    # chemistry benches
    for x0 in (-18.6, -14.2):
        block(lab, x0, 40.4, 0, 3.0, 1.1, .95, WHITE, .05)
        lab.box(x0, 40.4, .98, 3.2, 1.3, .07, MINT)
        for k in range(5):
            x, c = x0 - 1.2 + k * .6, CANDY[(k + int(-x0)) % 8]
            if k % 2:
                lab.lathe([(1.02, .06, .06, 40.4, x), (1.3, .06, .06, 40.4, x)], c, 7)
            else:
                lab.lathe([(1.02, .17, .17, 40.4, x), (1.2, .14, .14, 40.4, x), (1.32, .05, .05, 40.4, x)], c, 9)
                lab.lathe([(1.32, .05, .05, 40.4, x), (1.5, .05, .05, 40.4, x)], WHITE, 8)
    worker(-16.4, 41.6, 160, PRESENT, WHITE, "crop", glasses="round")
    worker(-20.4, 40.0, 250, STAND, WHITE, "bun", glasses="round")
    # tiny door: only a shrunken visitor fits
    X, Y0, Y1 = -25.0, 38.15, 42.0
    for y0, y1, z0, z1 in ((Y0, 39.7, 0, 2.8), (40.3, Y1, 0, 2.8), (39.7, 40.3, .75, 2.8)):
        lab.box(X, (y0 + y1) / 2, (z0 + z1) / 2, .2, y1 - y0, z1 - z0, PINK)
        hard(X, (y0 + y1) / 2, (z0 + z1) / 2, .2, y1 - y0, z1 - z0)
    lab.box(-26.5, Y1, 1.4, 3.1, .2, 2.8, PINK)
    hard(-26.5, Y1, 1.4, 3.1, .2, 2.8)
    lab.box(-26.5, 40.05, 2.85, 3.2, 4.0, .12, WHITE)
    for a, b, w, h in ((39.66, .4, .08, .8), (40.34, .4, .08, .8), (40.0, .8, .76, .08)):
        lab.box(X + .11, a, b, .06, w, h, SUN)
    signs.text("MICE ONLY", X + .13, 40.0, 1.1, .22, WHITE, "+x")
    for k in range(5):
        lab.box(-27.0 + k * .35, 41.2, .06 + .03 * k, .2, .2, .12 + .06 * k, CANDY[k])
    golden(1, (-26.3, 40.0, .38), "shrink", .55)
    # heavy button and the tall Big-People shutter it opens (3.6m tall so grown Big Chew visitors fit cleanly!)
    lab.lathe([(0, 1.1, 1.1, 40.6, -11.4), (.08, 1.1, 1.1, 40.6, -11.4)], DARK, 16)
    m = Builder()
    m.lathe([(0, .85, .85), (.16, .85, .85), (.2, .78, .78)], CHERRY, 16)
    S.add(m, "Button", (-11.4, 40.6, .08))
    LAY["button"] = [-11.4, 40.6]
    lab.cbox(-11.4, 38.25, 3.75, 2.8, .1, .7, SUN, .03)
    signs.text("BIG PEOPLE ONLY", -11.4, 38.33, 3.75, .28, INK, "+y")
    X, Y1 = -8.9, 41.8
    for y0, y1, z0, z1 in ((38.15, 38.8, 0, 4.1), (41.2, Y1, 0, 4.1), (38.8, 41.2, 3.6, 4.1)):
        lab.box(X, (y0 + y1) / 2, (z0 + z1) / 2, .2, y1 - y0, z1 - z0, LILAC)
        hard(X, (y0 + y1) / 2, (z0 + z1) / 2, .2, y1 - y0, z1 - z0)
    lab.box(-7.5, Y1, 2.05, 2.9, .2, 4.1, LILAC)
    hard(-7.5, Y1, 2.05, 2.9, .2, 4.1)
    lab.box(-7.5, 39.95, 4.15, 3.0, 3.9, .12, WHITE)
    m = Builder()
    for k in range(8):
        m.box(0, 0, .22 + k * .44, .12, 2.4, .40, (WHITE, ROSE)[k % 2])
    S.add(m, "Shutter", (X, 40.0, 0))
    LAY["shutter"] = dict(at=[X, 40.0], size=[2.4, 3.6])
    golden(2, (-7.4, 40.0, 1.35), "grow", 1.0)


def golden(k, at, kind, size):
    m = Builder()
    sweet(m, 0, 0, 0, .3 * size, GOLDEN, "fff0c8")
    S.add(m, f"Golden_{k}", at)
    LAY["golden"].append(dict(node=f"Golden_{k}", at=list(at), need=kind))


# ---------------------------------------------------------------- jelly room
def build_jelly():
    for k, (x, y, c) in enumerate(((-2.6, 48.2, ROSE), (3, 41, LIME), (8, 48.2, SKY), (11.5, 41, ORANGE), (15, 48.2, LILAC), (19.6, 48.0, CHERRY), (23.4, 47.6, MINT))):
        m = Builder()
        w, h = 1.35, 1.0
        m.surface([[(sx * q, sy * q, z) for sx, sy in ((-1, -.8), (-.8, -1), (.8, -1), (1, -.8), (1, .8), (.8, 1), (-.8, 1), (-1, .8))] for z, q in ((0, w), (.12, w * 1.02), (h * .86, w * .9), (h, w * .78))], c)
        S.add(m, f"Jelly_{k + 1}", (x, y, 0), see_through=(c, .78))
        jellyroom.lathe([(0, 1.75, 1.75, y, x), (.06, 1.75, 1.75, y, x)], WHITE, 16)
        LAY["jelly"].append(dict(node=f"Jelly_{k + 1}", at=[x, y], half=w, top=h))
    block(jellyroom, 26.6, 47.2, 6.6, 2.6, 5.4, .4, WHITE, .06)
    for y in (44.8, 49.4):
        jellyroom.rod((27.8, y, 4.8), (25.6, y, 6.6), .1, ROSE, 6)
    golden(3, (26.9, 47.2, 7.7), "float", 1.0)
    jellyroom.cbox(27.8, 47.2, 9.2, .1, 4.2, .9, ROSE, .04)
    signs.text("HOW HIGH?", 27.72, 47.2, 9.2, .6, WHITE, "-x")
    for k in range(9):                                       # height marks up the north wall
        jellyroom.box(17.2, 49.8, 1 + k, 1.0 if k % 2 else .6, .04, .06, ROSE)
    for x, z, w, c in ((1, 8, 1.4, PINK), (9.6, 9.4, 1.8, MINT), (21, 8.6, 1.5, SUN)):   # hanging candy clouds
        for j in range(4):
            jellyroom.ball(x + (j - 1.5) * w * .55, 46.5 + (j % 2) * .5, z + (j % 2) * .3, w * .55, c if j % 2 else WHITE, 8, 6)
        jellyroom.rod((x, 46.7, z), (x, 46.7, H), .03, WHITE, 5)
    worker(5.6, 48.6, 200, WAVE, PINK, "cap")
    visitor(0.4, 40.2, 20, WAVE)


# ---------------------------------------------------------------- outside
def build_yard():
    for t, c in ground([(-40, -24), (40, -24), (40, 56), (-40, 56)], [([(-28.1, -.1), (28.1, -.1), (28.1, 50.1), (-28.1, 50.1)], None), ([(-3.4, -24), (3.4, -24), (4.4, -10), (4.4, 0), (-4.4, 0), (-4.4, -10)], "e9d3dc"),
                                                                        ([(10, -24), (28, -24), (28, 0), (18, 0), (14, -6), (10, -12)], "8d949c")], "9bbf7a"):
        both([(x, y, 0) for x, y in t], c, yard)
    shell.box(0, 8.81, 8.65, 56.6, .08, 6.7, BRICKS)          # brick face of the hall above the front rooms
    shell.cbox(0, 8.55, 9.6, 30, .3, 4.0, ROSE, .12)
    for s in (-1, 1):
        shell.box(0, 8.36, 9.6 + s * 1.82, 29, .06, .12, SUN)
    signs.text("UNHINGED", 0, 8.36, 10.55, 1.5, WHITE, "-y", depth=.12)
    signs.text("CANDY FACTORY", 0, 8.36, 8.75, 1.7, SUN, "-y", depth=.12)
    for s in (-1, 1):
        lolly(shell, s * 12.8, 8.3, 9.7, 1.3, CHERRY if s < 0 else TEALS)
    for k, (x, y, h) in enumerate(((-23, 35, 22), (-17.5, 35.5, 19), (24, 35.5, 24))):     # candy-striped chimneys, the middle one bent
        for j in range(8):
            z0, z1 = H + (h - H) * j / 8, H + (h - H) * (j + 1) / 8
            r0, r1 = 1.5 - .06 * j, 1.5 - .06 * (j + 1)
            bend = lambda z: 1.6 * sin((z - H) / (h - H) * pi * 1.4) if k == 1 else 0
            shell.lathe([(z0, r0, r0, y, x + bend(z0)), (z1, r1, r1, y, x + bend(z1))], (CHERRY, TEALS, LILAC)[k] if j % 2 else WHITE, 12)
        LAY.setdefault("smoke", []).append([x + (1.6 * sin(pi * 1.4) if k == 1 else 0), y, h])
    shell.surface([[(x, y, z) for y, z in ((-3.2, 4.2), (0, 4.6), (0, 4.8), (-3.2, 4.4))] for x in (-3.6, 3.6)], SUN)   # porch
    for s in (-1, 1):
        cane(s * 3.3, -3.0, 4.3)
        hard(s * 3.3, -3.0, 1.5, .4, .4, 3)
    for k in range(6):
        for s in (-1, 1):
            cane(s * 5.2, -7 - k * 3.0, 2.8, .1, s)
            hard(s * 5.2, -7 - k * 3.0, 1.2, .25, .25, 2.4)
    for x, y, h, c in ((-14, -8, 4.2, ROSE), (-20, -14, 5.2, MINT), (-27, -8, 4.6, SUN), (-33, -16, 5.6, LILAC), (-12, -18, 3.8, SKY), (-34, 4, 5, CHERRY), (-34, 22, 4.4, LIME), (34, 10, 5, ROSE), (34, 30, 4.6, SUN), (33, -6, 5.2, MINT), (-33, 40, 5, ORANGE), (35, 46, 4.8, LILAC)):
        yard.rod((x, y, 0), (x, y, h), .13, WHITE, 8)
        lolly(yard, x, y, h + .9, 1.2, c)
        hard(x, y, 1.2, .3, .3, 2.4)
    for x, y, c in ((-9, -13, CHERRY), (-17, -19, SUN), (-24, -19.5, MINT), (-8.6, -6, LILAC), (8.4, -17, LIME), (-30, -12, PINK), (31, -16, ORANGE)):
        yard.lathe([(0, .9, .9, y, x), (.6, .8, .8, y, x), (1.0, .5, .5, y, x), (1.15, .15, .15, y, x)], c, 12)
        hard(x, y, .5, 1.5, 1.5, 1.0)
    truck(22, -10)
    for a, b in (((-40, -24), (-5, -24)), ((5, -24), (40, -24)), ((40, -24), (40, 56)), ((40, 56), (-40, 56)), ((-40, 56), (-40, -24))):
        a, b = Vector((*a, 0)), Vector((*b, 0))
        d, n = b - a, round((b - a).length / 2.5)
        for k in range(n):
            p = a + d * k / n
            yard.box(p.x, p.y, .8, .18, .18, 1.6, ROSE if k % 2 else WHITE)
            yard.ball(p.x, p.y, 1.7, .18, SUN, 7, 5)
        for z in (.5, 1.2):
            yard.box(*((a + b) / 2).xy, z, d.length, .07, .12, WHITE, tilt_z=heading(d))
        hard(*((a + b) / 2).xy, 3, d.length, .3, 6, heading(d))
    hard(0, -24.3, 3, 11, .3, 6)
    visitor(-2, -11, 20)
    visitor(2.4, -6.4, 340, WAVE)
    visitor(1.6, -15.4, 0)


def cane(x, y, h, r=.16, s=1):
    pts = [Vector((x, y, h * k / 8)) for k in range(9)] + [Vector((x - s * .55 * (1 - cos(a)), y, h + .55 * sin(a))) for a in (radians(30 * k) for k in range(1, 8))]
    for k, (a, b) in enumerate(zip(pts, pts[1:])):
        shell.rod(tuple(a), tuple(b), r, CHERRY if k % 2 else WHITE, 8)


def truck(x, y):
    yard.cbox(x, y, 1.9, 2.4, 5.0, 2.5, PINK, .12)
    yard.box(x - 1.22, y, 1.9, .03, 4.4, .5, WHITE)
    signs.text("UNHINGED CANDY", x - 1.25, y, 1.92, .46, ROSE, "-x", fit=4.2)
    yard.cbox(x, y - 3.4, 1.35, 2.2, 1.7, 1.7, ROSE, .2)
    yard.box(x, y - 4.18, 1.75, 1.8, .2, .7, GLASS)
    for sx in (-1, 1):
        for yy in (-3.3, 1.5):
            yard.disc(x + sx * 1.05, y + yy, .48, .48, .34, TIRE, "x", 12)
            yard.disc(x + sx * 1.05, y + yy, .48, .22, .38, SUN, "x", 8)
        yard.ball(x + sx * .75, y - 4.28, .95, .14, BULB, 7, 5)
    hard(x, y - .8, 1.5, 2.4, 7, 3)


TRAMLINE = spline([(x, y, 0) for x, y in TRAM], .8, True)


def main():
    build_shell()
    catwalk()
    build_line()
    build_belts()
    build_machines()
    build_tram()
    build_low()
    build_lab()
    build_jelly()
    build_yard()
    for m, n in ((shell, "Outside"), (hall, "Hall"), (low, "FrontRooms"), (lab, "Lab"), (jellyroom, "JellyRoom"), (yard, "Yard"), (roof, "Roof"), (signs, "Signs"), (line, "Line"), (people, "People"), (pipes, "Pipes")):
        S.add(m, n)
    S.add(glass, "Glass", see_through=("8fc4d4", .22))
    S.add(col, "COL_Factory", hidden=True)
    S.finish(LAY)
    if "--no-renders" not in sys.argv:
        renders()


def renders():
    stage(sun=(40, 0, 28), strength=3.0, sky="b9d0dc", sky_strength=.9)
    bpy.context.scene.eevee.use_raytracing = False
    floor("9bbf7a", 900).location.z = -.2
    S.made["You_Sit"].hide_render = True
    big = (1800, 1000)
    shoot("factory_front.png", (-20, -46, 11), (0, 8, 7), 30, big)
    for n in ("Roof", "Glass"):
        S.made[n].hide_render = True
    for n in ("FrontRooms", "Lab"):                          # lift the ceilings off with the roof
        me = S.made[n].data
        bm = __import__("bmesh").new()
        bm.from_mesh(me)
        __import__("bmesh").ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().z > L - .12 and abs(f.normal.z) > .9 and f.calc_area() > 20], context="FACES")
        bm.to_mesh(me)
        bm.free()
    shoot("factory_open.png", (-34, -30, 62), (0, 24, 0), 36, big)
    for q in LAY["lights"]:
        l = bpy.data.lights.new("Lamp", "POINT")
        l.energy, l.color, l.shadow_soft_size = q["energy"] * 160, npcs.hex_to_linear(q["color"]), .5
        o = bpy.data.objects.new("Lamp", l)
        o.location = q["at"]
        bpy.context.scene.collection.objects.link(o)
    shoot("inside_hall.png", (26, 11, 8.4), (-6, 28, 3.4), 20, big)
    shoot("inside_gumball.png", (-7, 13, 3), (-20, 27, 4.8), 22, big)
    shoot("inside_lab.png", (-7.2, 43, 2.6), (-22, 47.5, 1.4), 20, big)
    shoot("inside_jelly.png", (-4.6, 42, 3.2), (18, 47.6, 3.2), 20, big)
    shoot("inside_shop.png", (-11, 7.4, 2.4), (-24, 3.4, 1.2), 20, big)


if __name__ == "__main__":
    main()
