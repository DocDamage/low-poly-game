"""Museum of Impossible Things: illusions, a room that turns over, a stair that never ends, a shrinking chamber.

Every trick is real geometry: the Ames room is a projective map of an ordinary room, the triangle is three loose
pieces on one set of sight lines, and the stair is a helix with a seam. Playable in StoryAttractions/demo.
Run: blender --background --factory-startup --python-exit-code 1 --python build_impossible_museum.py [-- none | view names]
"""
import sys
from contextlib import contextmanager
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from story_fair import *

W = World("ImpossibleMuseum", Path(__file__).resolve().parent)
B, R, G, A = "Museum", "Museum_Roof", "Garden", "AmesRoom"
F, LH, NH = .16, 5.0, 8.6                                  # floor, south rooms, north rooms
AWAY = 260                                                 # the far side of the broom cupboard
VIOLET, MINT, INDIGO = "5b3f86", "9fd0c4", "2f3566"
win = lambda at, w=2.4, z0=1.2, z1=3.5, **k: dict(at=at, w=w, z0=z0, z1=z1, kind="win", **k)
arch = lambda at, w=2.6, z1=3.2: dict(at=at, w=w, z1=z1, kind="arch")


@contextmanager
def warp(fn, *zones):
    """Build something ordinary, then bend every corner of it."""
    marks = {z: len(W.pen(z).verts) for z in zones}
    yield
    for z in zones:
        v = W.pen(z).verts; v[marks[z]:] = [tuple(fn(Vector(p))) for p in v[marks[z]:]]


def across(x, *ys, w=2.6, h=LH, y0=-30, y1=-12, **k):
    wall(W, B, (x, y0), (x, y1), z=F, h=h, both=True, holes=[arch(y - y0, w) for y in ys], **k)


def shell():
    m, r = W.pen(B), W.pen(R); m.slabs(-36.3, 36.3, -30.3, 20.3, 0, F - .05, STONE)
    out = "efe6d2"; lo, hi = dict(z=F, h=LH, out=out, mull=VIOLET, dado=VIOLET), dict(z=F, h=NH, out=out, mull=VIOLET, dado=VIOLET)
    wall(W, B, (-36, -30), (-8, -30), holes=[win(4), win(10), win(18.5), win(24.5)], **lo); wall(W, B, (8, -30), (36, -30), holes=[win(2.2, 1.6), win(17), win(23.4)], **lo)
    wall(W, B, (-8, -30), (8, -30), holes=[win(3, 2.4, .6, 3.6), dict(at=8, w=3.2, z1=3.4, kind="door", name="MuseumDoor", label="museum doors", col=VIOLET), win(13, 2.4, .6, 3.6)], **lo)
    wall(W, B, (36, -30), (36, -12), holes=[win(4), win(14)], **lo); wall(W, B, (-36, -12), (-36, -30), holes=[win(2.6), win(15.4)], **lo)
    wall(W, B, (36, -12), (36, 20), holes=[win(5, 2.4, 2, 5.6), win(27, 2.4, 2, 5.6), dict(at=16, w=2.2, z1=3, kind="door", name="GardenDoor", label="garden door", col=VIOLET)], **hi); wall(W, B, (-36, 20), (-36, -12), holes=[win(5, 2.4, 2, 5.6), win(27, 2.4, 2, 5.6)], **hi)
    wall(W, B, (36, 20), (-36, 20), holes=[], **hi)
    for x, ys in ((-21, (-27.5,)), (-8, (-21,)), (8, (-28,)), (21, (-28,))):
        across(x, *ys, w=2.2 if x > 0 else 2.6, dado=VIOLET)
    wall(W, B, (-36, -12), (36, -12), z=F, h=LH, both=True, dado=VIOLET, holes=[arch(7.5), arch(21.5), arch(36, 5, 3.9), arch(64.5)]); wall(W, B, (-36, -12), (36, -12), z=F + LH, h=NH - LH, out=out, dado=None, crown=False)
    for x, ys in ((-21, (-9.5,)), (-8, (-8, 7)), (8, (-9.2,)), (21, (17,))):
        across(x, *ys, h=NH, y0=-12, y1=20, dado=VIOLET)
    wall(W, B, (-21, 2), (-8, 2), z=F, h=NH, both=True, dado=VIOLET, holes=[arch(6.5)])
    for x0, x1, c in ((-36, -21, TEAK), (-21, -8, "6a5a7a"), (8, 21, "5a5f73"), (21, 36, TEAK)):
        planks(W, B, x0, x1, -30, -12, F, c)
    tiles(W, B, -8, 8, -30, -12, F, CREAM, VIOLET, 1.0, border=GOLD); tiles(W, B, -8, 8, -12, 10, F, CREAM, INDIGO, 1.0)
    planks(W, B, -8, 8, 10, 20, F, TEAK)
    for x0, x1, y0, y1, c in ((-36, -21, -12, 20, "5a5f73"), (-21, -8, -12, 2, TEAK), (-21, -8, 2, 20, "6a5a7a"), (8, 21, -12, 20, "3a4054"), (21, 36, -12, 20, "8f7a66")):
        planks(W, B, x0, x1, y0, y1, F, c, width=.8)
    for x0, x1 in ((-36, -21), (-21, -8), (-8, 8), (8, 21), (21, 36)):
        ceiling(W, R, x0, x1, -30, -12, F + LH, 2.2)
        if x0 not in (-8, 8): [brass_lamp(W, R, (x0 + x1) / 2, y, F + LH, 1.5, 9, .6) for y in (-25.5, -16.5)]
    for x0, x1, y0, y1 in ((-36, -21, -12, 20), (-21, -8, -12, 2), (-21, -8, 2, 20), (-8, 8, -12, 9.9), (21, 36, -12, 20)):
        ceiling(W, R, x0, x1, y0, y1, F + NH, 3.2)
        [brass_lamp(W, R, (x0 + x1) / 2 + (2.8 if x0 == -8 else 0), y0 + (y1 - y0) * t, F + NH, 1.7, 11, 2.6) for t in ((.25, .75) if x0 not in (-36, 21) else (.12, .88))]
    ceiling(W, R, 8, 21, -12, 20, F + NH, 3.2, c="2c3244", beam=COAL)
    for s in (-1, 1): ceiling(W, R, *sorted((s * 4, s * 8)), 9.9, 20, F + NH, 3.2)
    parapet(W, R, -36, 36, -30, -12, F + LH + .12, CREAM, VIOLET, .9)
    for x0, x1, y0, y1 in ((-36, -8, -12, 20), (8, 36, -12, 20), (-8, 8, -12, 9.9)): parapet(W, R, x0, x1, y0, y1, F + NH + .12, CREAM, VIOLET, .9)
    for s in (-1, 1): r.slabs(*sorted((s * 4.1, s * 8)), 9.9, 20, F + NH + .12, F + NH + .3, COAL)
    quoins(W, B, [(x, -30) for x in (-36, 36)], F, F + LH); quoins(W, B, [(x, 20) for x in (-36, 36)], F, F + NH)
    # a portico in which one column does not trouble to reach the ground
    r.slabs(-8, 8, -34.4, -30, F + 4.6, F + 5.1, CREAM); r.surface([[(-8.2, y, F + 5.1), (8.2, y, F + 5.1), (3.0, y, F + 7.8)] for y in (-34.5, -30)], CREAM); r.surface([[(-7.3, y, F + 5.3), (6.9, y, F + 5.3), (2.8, y, F + 7.4)] for y in (-34.6, -34.4)], VIOLET)
    board(r, "MUSEUM OF IMPOSSIBLE THINGS", 0, -34.46, F + 4.85, 13, .62, VIOLET, GOLD)
    for k, x in enumerate((-7.2, -4.2, 4.2, 7.2)):
        z0 = 1.9 if k == 1 else 0
        column(m, x, -33.8, z0, F + 4.6, .32, CREAM, 14)
        if z0: m.cyl(x, -33.8, 0, .12, .5, CREAM, 14); m.lathe([(1.9, .28, .28, -33.8, x), (1.62, .12, .12, -33.8, x), (1.5, .02, .02, -33.8, x)], CREAM, 9)
        W.hard(x, -33.8, 0, .7, .7, 4.5)
    m.slabs(-8.2, 8.2, -34.7, -30.2, 0, .1, STONE)
    # the house that fell up
    hx, hy, top = -28, -21, F + LH + 1.0
    with warp(lambda p: Vector((hx + (p.x - hx) * 1 + .16 * (2 * top + 8.8 - p.z - top), p.y, 2 * top + 8.8 - p.z)), R):
        r.slabs(hx - 3.2, hx + 3.2, hy - 2.6, hy + 2.6, top, top + 4.2, "c46a6a"); r.slabs(hx - 3.3, hx + 3.3, hy - 2.7, hy + 2.7, top - .3, top, CLAY)
        r.surface([[(hx - 3.8, y, top + 4.2), (hx + 3.8, y, top + 4.2), (hx, y, top + 7.6)] for y in (hy - 3.1, hy + 3.1)], TEAL)
        r.surface([[(hx - 3.0, y, top + 4.4), (hx + 3.0, y, top + 4.4), (hx, y, top + 7.1)] for y in (hy - 3.16, hy - 3.1)], CREAM)
        r.slabs(hx + 1.6, hx + 2.3, hy - .4, hy + .3, top + 4.6, top + 7.6, BRICK); r.slabs(hx - .6, hx + .6, hy - 2.72, hy - 2.6, top, top + 2.3, GOLD); r.ball(hx + .35, hy - 2.76, top + 1.1, .08, INK, 7, 5)
        for x in (-2.0, 2.0): r.slabs(hx + x - .7, hx + x + .7, hy - 2.7, hy - 2.6, top + 1.1, top + 2.7, CREAM); r.slabs(hx + x - .55, hx + x + .55, hy - 2.74, hy - 2.7, top + 1.25, top + 2.55, "g:ffd98a"); r.slabs(hx + x - .04, hx + x + .04, hy - 2.78, hy - 2.74, top + 1.25, top + 2.55, CREAM)
    for n, b, z1 in (("Entrance hall", (-8, 8, -30, -12), LH), ("Illusion gallery", (-21, -8, -30, -12), LH), ("The Upside Down Tea Room", (-36, -21, -30, -12), LH), ("The Honest Room", (8, 21, -30, -12), LH), ("Shrinking parlour", (21, 36, -30, -12), LH), ("Triangle court", (-8, 8, -12, 10), NH), ("Vortex tunnel", (8, 21, -12, 20), NH), ("The room that turns over", (-36, -21, -12, 20), NH), ("The leaning room", (-21, -8, -12, 2), NH), ("Uncertain objects", (-21, -8, 2, 20), NH), ("Things that go up", (21, 36, -12, 20), NH)):
        W.room(n, *b, -.2, z1 + .4)


def hall():
    with W.place(0, 0, F):
        m = W.pen(B)
        counter(W, B, 4.4, -21, 0, -90, 4.2, .8, VIOLET); person(W, "Curator_Nell", (5.5, -21, 0), 90, SERVE, "idle", ["Welcome. Everything here is impossible and the toilets are to the left. Usually.", "If you meet yourself, be polite. You were here first.", "The stair at the back goes up. I would not say how far."], "Nell Möbius, curator", Shirt=9, Outer=3, OuterColor=VIOLET, Coat="fff4da", Specs=6, Cut=2, Hair="a8a2a1", Neck=1)
        with warp(lambda p: Vector((p.x, p.y, 2 * F + LH - p.z)), B):     # a stair for somebody else
            m.slabs(-6.6, -4.4, -21.4, -21.0, F, F + .02, CREAM)
            for k in range(8): m.slabs(-6.6, -4.4, -21 + k * .42, -20.58 + k * .42, F, F + .2 * (k + 1), TEAK); m.slabs(-5.9, -5.1, -21.02 + k * .42, -20.57 + k * .42, F, F + .2 * (k + 1) + .02, RED)
            for s in (-6.55, -4.45): m.rod((s, -21, F + 1.0), (s, -17.7, F + 2.6), .04, GOLD, 7); [m.rod((s, -20.8 + k * .84, F + .2 + k * .4), (s, -20.8 + k * .84, F + 1.1 + k * .4), .025, INK, 5) for k in range(4)]
            m.slabs(-6.7, -4.3, -17.66, -17.2, F, F + 1.62, TEAK)
        for k, (x, y) in enumerate(((-7.82, -26), (-7.82, -15.4))):
            m.disc(x + .06, y, 2.7, .8, .1, CREAM, "x", 28); m.ring(x + .1, y, 2.7, .82, .06, GOLD, "x", 28)
            for q in range(12): a = q * tau / 12; m.box(x + .13, y + .66 * sin(a), 2.7 + .66 * cos(a), .02, .05, .14, VIOLET, tilt_x=-a)
            for nm, l, w2, rt in (("Hour", .4, .05, 5), ("Minute", .62, .03, 1)):
                h = Pen(); h.box(0, 0, l / 2, .03, w2 * 2, l, INK); n = f"{nm}_{k}"; W.node(n, h, (x + .16 + .02 * rt / 5, y, 2.7)); W.run("spin", node=n, axis="x", rate=.5 / rt * (1 if k else 3))
        label(m, "THE TIME", -7.4, -27.6, 0, "+x", 1.3, "Backwards, and late")
        chandelier(W, R, 0, -21, LH, 1.2, 1.4, 2.2, 12)
        for s in (-1, 1): plant(W, B, s * 7.1, -29, 0, 1.7, CREAM)
        bench(W, B, -2.8, -25.6, 0, 90); rug(W, B, 0, -26.4, 0, 0, 3.6, 4.2, VIOLET)
        board(m, "LOOK TWICE", 0, -12.24, 4.36, 4, .55, VIOLET, GOLD)
        for s, t in ((-1, "< ILLUSIONS   TEA"), (1, "ROOMS >")): board(m, t, s * 5.2, -12.24, 3.0, 3.6, .46, NAVY, CREAM)
        # the fork with two prongs or three
        case(W, B, -5.6, -14.0, 0, 1.6, .8, 1.0, VIOLET)
        for k in range(3): m.rod((-6.1 + .0, -14.0 + (k - 1) * .0, .98 + k * .12), (-5.3 - (k == 1) * .16, -14.0, .98 + k * .12), .04, STEEL, 10)
        m.rod((-5.25, -14.0, .98), (-5.0, -14.0, 1.1), .04, STEEL, 8); m.rod((-5.25, -14.0, 1.22), (-5.0, -14.0, 1.1), .04, STEEL, 8); label(m, "A FORK", -4.3, -14.3, 0, "-y", 1.1, "Count the prongs. Again.")
    guest(W, "Visitor_Hall", (-1.6, -16.4, F), 20, HOLD, "idle", hold=clipboard)


# ---------------------------------------------------------------- flat illusions, each with its proof
def pac(m, x, z, r, a0, a1, c, y=-.1):
    pts = [(x, z)] + [(x + r * cos(a0 + (a1 - a0) * k / 22), z + r * sin(a0 + (a1 - a0) * k / 22)) for k in range(23)]
    m.surface([[(a, yy, b) for a, b in pts] for yy in (y, y + .03)], c)


def illusions():
    def panel(x, y, turn, name, words, tick, draw, text, off, **kw):
        with W.place(x, y, F, turn):
            m = W.pen(B); m.cbox(0, .06, 2.1, 3.1, .12, 2.5, GOLD, .04); m.box(0, -.02, 2.1, 2.9, .08, 2.3, WHITE)
            show, swap = draw(m); label(m, name, 0, -.02, .5, "-y", 1.5, "Then press for the proof")
            (lambda **q: goal(W, "toggle", (0, -.5, 1.5), text, tick, **q) if tick else W.thing("toggle", (0, -.5, 1.5), text, **q))(off=off, words=words, sound="chime", reach=2.2, **({"show": show} if show else {}), **({"swap": swap} if swap else {}))

    def cafe_wall(m):
        for j in range(8):
            z = 1.1 + j * .28
            for k in range(8):
                x = -1.26 + k * .36 + (0, .09, .18, .09)[j % 4]; m.box(x, -.075, z, .18, .03, .25, INK)
            m.box(0, -.07, z + .14, 2.9, .03, .02, "8f8f8f")
        p = Pen(); [p.box(0, -.11, 1.24 + j * .28, 2.9, .03, .035, RED) for j in range(7)]; W.node("Proof_cafe", p, hide=True); return ["Proof_cafe"], None

    def two_lines(m):
        for z, s in ((2.6, 1), (1.6, -1)):
            m.rod((-.7, -.09, z), (.7, -.09, z), .025, INK, 6)
            for e in (-1, 1): [m.rod((e * .7, -.09, z), (e * (.7 + s * .3), -.09, z + q * .24), .025, INK, 6) for q in (-1, 1)]
        p = Pen(); [p.box(x, -.12, 2.1, .03, .03, 1.7, RED) for x in (-.7, .7)]; W.node("Proof_lines", p, hide=True); return ["Proof_lines"], None

    def shadow(m):
        lite, dark, sh = "cbcbc2", "84847d", .652                # a light square in shadow is a dark square in light
        for j in range(5):
            for k in range(6):
                c, z = (lite, dark)[(j + k) % 2], 1.2 + j * .4; u = -1.1 + k * .44; inn = (k + j) in (4, 5, 6) and k > 0
                m.box(u, -.075, z, .44, .03, .4, {(0, 0): lite, (1, 0): dark, (0, 1): dark, (1, 1): "565652"}[((j + k) % 2, int(inn))])
        m.cyl(1.0, -.2, 1.0, 1.9, .26, "71a06a", 18); m.text("A", -1.1 + 1 * .44, -.1, 1.2, .2, RED, "-y"); m.text("B", -1.1 + 2 * .44, -.1, 1.2 + 2 * .4, .2, RED, "-y")
        p = Pen(); p.surface([[(-1.1 + .44 - .09, y, 1.3), (-1.1 + .44 + .09, y, 1.3), (-1.1 + .88 + .09, y, 1.9), (-1.1 + .88 - .09, y, 1.9)] for y in (-.12, -.1)], dark); W.node("Proof_shadow", p, hide=True); return ["Proof_shadow"], None

    def rings(m):
        p = Pen()
        for x, n, r, d in ((-.72, 6, .24, .5), (.8, 9, .09, .34)):
            m.disc(x, -.08, 2.1, .2, .03, "e8834a", n=28); [p.disc(x + d * cos(k * tau / n), -.08, 2.1 + d * sin(k * tau / n), r, .03, INDIGO, n=20) for k in range(n)]
        W.node("Proof_rings", p); return None, ["Proof_rings"]

    def hatch(m):
        p = Pen()
        for j in range(7):
            u = -1.2 + j * .4; m.rod((u, -.09, 1.1), (u, -.09, 3.1), .02, INK, 5)
            for k in range(10): z = 1.2 + k * .2; s = .1 * (1 if j % 2 else -1); p.rod((u - .1, -.095, z - s), (u + .1, -.095, z + s), .014, INK, 5)
        W.node("Proof_hatch", p); return None, ["Proof_hatch"]

    def ghost(m):
        pts = [(1.0 * cos(a), 2.0 + 1.0 * sin(a)) for a in (pi / 2, pi * 7 / 6, pi * 11 / 6)]; p = Pen()
        for k, (x, z) in enumerate(pts):
            a = (pi / 2, pi * 7 / 6, pi * 11 / 6)[k] + pi; pac(m, x, z, .34, a + pi / 6, a + tau - pi / 6, INDIGO); p.disc(x, -.1, z, .345, .03, INDIGO, n=28)
        W.node("Proof_ghost", p, hide=True); return ["Proof_ghost"], None

    panel(-20.8, -21.4, 90, "CAFE WALL", "Every one of those slanting lines is perfectly level. The wall is sorry.", "Cafe wall", cafe_wall, "Lay a ruler on the slopes", "Take the ruler away")
    panel(-20.8, -17.7, 90, "TWO LINES", "Same length. Exactly. Measure them again if it helps. It will not help.", "Two lines", two_lines, "Measure the longer line", "Stop measuring")
    panel(-20.8, -14.0, 90, "CHESS WEATHER", "Square A and square B are the same grey. Your eye corrected for a shadow nobody asked about.", "Chess weather", shadow, "Compare squares A and B", "Separate the squares")
    panel(-8.2, -26.2, -90, "BIG DISC, SMALL DISC", "They are the same size. It was the company they kept.", None, rings, "Send the neighbours away", "Bring the neighbours back")
    panel(-8.2, -17.2, -90, "LEANING FENCE", "All seven posts are parallel. The little ones were gossiping.", None, hatch, "Remove the small lines", "Restore the small lines")
    panel(-8.2, -13.7, -90, "THE THING THAT IS NOT THERE", "There was never a triangle. Only three discs with their mouths open.", None, ghost, "Close the mouths", "Open the mouths")
    m = W.pen(B); cx, cy = -14.5, -21; m.cbox(cx, cy, F + .35, 1.6, .9, .7, VIOLET, .05); m.rod((cx, cy, F + .6), (cx, cy, F + 2.4), .07, STEEL, 8); W.hard(cx, cy, F, 1.6, .9, 2.6)
    for s in (-1, 1):
        p = Pen(); p.disc(0, 0, 0, 1.5, .05, WHITE, n=40)
        for arm in range(4):
            for k in range(26):
                a, b = arm * tau / 4 + k * .2, arm * tau / 4 + (k + 1) * .2; r0, r1 = 1.45 * k / 26, 1.45 * (k + 1) / 26
                p.surface([[((r0 + e) * cos(a), y, (r0 + e) * sin(a)) for e in (0, .16)] + [((r1 + e) * cos(b), y, (r1 + e) * sin(b)) for e in (.16, 0)] for y in (s * .03, s * .045)], INK)
        n = f"Spiral_{s}"; W.node(n, p, (cx, cy + s * .12, F + 2.5)); W.run("spin", node=n, axis="z", rate=1.5 * s)
    label(m, "IT GOES ON", cx - 1.5, cy - .48, F, "-y", 1.2, "Stare, then look at a friend")
    guest(W, "Gallery_1", (-18.6, -21.0, F), 85, HOLD, "idle", hold=clipboard); guest(W, "Gallery_2", (-13.4, -23.8, F), 15, STAND, "idle"); guest(W, "Gallery_3", (-10.6, -14.4, F), -80, STAND, "idle", scale=.8)


# ---------------------------------------------------------------- tea upstairs and downstairs
def tea():
    cx, cy = -28.5, -21; spots = [(-32.4, -25.4, 20), (-25.6, -24.4, 70), (-32.2, -18.6, -30), (-25.2, -18.4, 10)]

    def set_(x, y, a, sit):
        round_table(W, B, x, y, F, a, .7, CREAM, cloth=RED if sit else MINT); [chair(W, B, x + 1.15 * cos(radians(a + q)), y + 1.15 * sin(radians(a + q)), F, a + q - 90, VIOLET if sit else AMBER, sit=sit) for q in (0, 180)]
        m = W.pen(B); [(m.spin(x + .3 * cos(q), y + .3 * sin(q), F + .78, [(0, .03), (.01, .07), (.07, .075)], WHITE, 10), m.cyl(x + .3 * cos(q), y + .3 * sin(q), F + .765, F + .78, .12, WHITE, 12)) for q in (1, 4)]; m.spin(x, y, F + .77, [(0, .08), (.1, .12), (.2, .07), (.24, .02)], AMBER, 10)
    for x, y, a in spots: set_(x, y, a, True)
    with warp(lambda p: Vector((p.x, p.y, 2 * F + LH - p.z)), B, "COL"):
        for x, y, a in spots: set_(x + .3, y + .4, a + 70, False)
        rug(W, B, cx, cy, F, 0, 5, 3.4, VIOLET); plant(W, B, -22.2, -13.2, F, 1.5, CREAM); floor_lamp(W, B, -34.9, -28.6, F, .01)
    with W.place(cx, -14.6, F):
        counter(W, B, -3.6, 0, 0, 0, 5.6, .8, VIOLET); person(W, "Tea_Hugo", (-3.6, 1.0, 0), 180, SERVE, "idle", ["Tea for here, or for up there?", "The ceiling tables are quieter, but the soup is a gamble."], "Hugo, tea room", apron=WHITE, Shirt=4, Coat="447873", Cut=15, Skin="935940"); feast(W.pen(B), -3.6, 0, 1.18, 4.4, 12)
        goal(W, "taste", (-3.6, -.9, 1.2), "Order something improbable", "Improbable tea", items=["tea that is already cold and will be hot later", "half a hole from a doughnut", "a sandwich with one side", "a biscuit you have eaten before"], verb="You get", reach=2.2)
    with W.place(-35.6, -21, F, 90):
        m = W.pen(B); [m.slabs(-3, 3, -.5, 0, .5 + k * .55, .55 + k * .55, TEAK) for k in range(4)]; [m.slabs(x - .04, x + .04, -.5, 0, 0, 2.4, VIOLET) for x in (-3, 0, 3)]; W.hard(0, -.25, 0, 6, .5, 2.4); r = random.Random(4)
        for j in range(4):
            for k in range(9):
                x, z = -2.7 + k * .65, .56 + j * .55; q = (j + k) % 4; c = r.choice((RED, TEAL, AMBER, VIOLET, MINT))
                if q == 0: m.cbox(x, -.25, z + .15, .3, .3, .3, c, .02)
                elif q == 1: m.ring(x, -.25, z + .16, .12, .04, c, "y", 14)
                elif q == 2: m.spin(x, -.25, z, [(0, .1), (.12, .13), (.24, .03), (.36, .03)], c, 9)
                else: [m.cbox(x, -.25, z + .05 + i * .07, .32 - i * .05, .24, .06, (c, CREAM)[i % 2], .01) for i in range(4)]
        W.thing("taste", (0, -1.2, 1.2), "Choose a souvenir", items=["a mug with the handle on the inside", "a postcard of the place you are standing, taken tomorrow", "a jigsaw of a clear blue sky, two sided", "a ruler that disagrees"], verb="You buy", reach=2.0); board(m, "GIFTS, RETURNED YESTERDAY", 0, -.1, 2.85, 4.4, .5, VIOLET, GOLD)


# ---------------------------------------------------------------- the Ames room
EYE = Vector((14.5, -26.5, F + 1.7))


def honest(p):
    """Straight lines stay straight, and from EYE nothing seems to move: p -> eye + d / (1 + c.d)."""
    d = p - EYE; return EYE + d / (1 + .11 * d.x)


def ames():
    m = W.pen(B); q = W.pen(A); ex, ey, ez = EYE; P = lambda x, y, z: (ex + x, ey + y, ez + z)
    with warp(honest, A):
        for j in range(5):
            for k in range(6): q.slabs(ex - 3.1 + k * 6.2 / 6, ex - 3.1 + (k + 1) * 6.2 / 6, ey + 4 + j * .9, ey + 4.9 + j * .9, ez - 1.04, ez - 1.0, (CREAM, BRICK)[(j + k) % 2])
        paper = "9db8c9"
        q.slabs(ex - 3.1, ex + 3.1, ey + 8.5, ey + 8.6, ez - 1.04, ez + 1.9, paper); [q.slabs(*sorted((ex + s * 3.1, ex + s * 3.18)), ey + 4, ey + 8.6, ez - 1.04, ez + 1.9, tint(paper, .9)) for s in (-1, 1)]; q.slabs(ex - 3.18, ex + 3.18, ey + 4, ey + 8.6, ez + 1.9, ez + 1.96, CREAM)
        q.slabs(ex - 3.1, ex + 3.1, ey + 8.44, ey + 8.5, ez - 1.0, ez - .8, CREAM); q.slabs(ex - 3.1, ex + 3.1, ey + 8.44, ey + 8.5, ez + 1.7, ez + 1.9, CREAM)
        for s in (-1, 1):
            x = ex + s * 1.5; q.slabs(x - .62, x + .62, ey + 8.4, ey + 8.5, ez - .1, ez + 1.3, CREAM); q.slabs(x - .5, x + .5, ey + 8.36, ey + 8.42, ez + .02, ez + 1.18, "g:bfe4f2"); q.slabs(x - .03, x + .03, ey + 8.32, ey + 8.4, ez, ez + 1.2, CREAM); q.slabs(x - .5, x + .5, ey + 8.32, ey + 8.4, ez + .57, ez + .63, CREAM)
        q.slabs(ex - .32, ex + .32, ey + 8.4, ey + 8.5, ez + .1, ez + 1.1, GOLD); q.slabs(ex - .24, ex + .24, ey + 8.36, ey + 8.42, ez + .18, ez + 1.02, TEAL); q.ball(ex, ey + 8.36, ez + .6, .12, ROSE, 8, 5)
        for k in range(6): x = -3.1 + k * 6.2 / 5; q.slabs(ex + x - .05, ex + x + .05, ey + 8.6, ey + 8.75, ez - 1.0, ez + 1.9, TEAK)
        for s in (-1, 1): [q.slabs(*sorted((ex + s * 3.18, ex + s * 3.3)), ey + 4.1 + k * 1.1, ey + 4.2 + k * 1.1, ez - 1.0, ez + 1.9, TEAK) for k in range(5)]
    L = [tuple(honest(Vector(P(s * 2.1, 6.7, -1.0)))) for s in (-1, 1)]
    for n, s, at, kw in (("Twin_Ada", 0, L[0], dict(Coat="bd3f2d", Cut=11, Hair="302428", Skin="ad6849")), ("Twin_Ida", 1, L[1], dict(Coat="daa445", Cut=11, Hair="302428", Skin="ad6849"))):
        person(W, n, at, 180, STAND, "idle", talk=False, solid=False, skirt=(.6, .1, RED if s == 0 else AMBER), Shirt=1, **kw)
    x0, x1, yb = 8.15, 17.5, ey + .6; a, z0, z1 = .46, ez - .15, ez + .28
    for b in ((x0, ex - a, F, F + LH), (ex + a, x1, F, F + LH), (ex - a, ex + a, F, z0), (ex - a, ex + a, z1, F + LH)): m.slabs(b[0], b[1], yb, yb + .1, b[2], b[3], INDIGO)
    W.hard((x0 + x1) / 2, yb + .05, F, x1 - x0, .12, LH)
    for s in (-1, 1): m.slabs(*sorted((ex + s * a, ex + s * (a + .07))), yb - .05, yb, z0 - .07, z1 + .07, GOLD)
    for z in (z0 - .07, z1): m.slabs(ex - a, ex + a, yb - .05, yb, z, z + .07, GOLD)
    W.hard(13.2, -17, F, 7.6, 9.2, LH); W.light(13.6, -18.6, F + 3.2, 1.5, 8); W.light(16, -20, F + 2.4, .6, 4); W.light(14.5, -28.4, F + 3.8, 1.3, 7)
    board(m, "THE HONEST ROOM", ex, yb - .06, F + 3.2, 5, .7, VIOLET, GOLD); m.text("LOOK THROUGH HERE", ex, yb - .04, F + 1.15, .17, CREAM, "-y"); m.disc(ex - .14, ey - .05, F + .012, .12, .02, GOLD, "z", 12); m.disc(ex + .14, ey - .05, F + .012, .12, .02, GOLD, "z", 12)
    goal(W, "trade", (ex, ey + .35, ez), "Ask the twins to change places", "Honest room", nodes=["Twin_Ada", "Twin_Ida"], title="The twins", words="We are exactly the same height. We are only walking across. Watch the floor. Do not trust the floor.", reach=1.7)
    board(m, "HOW WE CHEAT", 19.3, -25.9, F + 3.4, 2.8, .5, RED, CREAM); label(m, "THE FAR CORNER IS FAR", 20.5, -18, F, "-x", 2.0, "The floor slopes. So does the ceiling.")
    person(W, "Ames_Guide", (19.6, -20.6, F), 80, STAND, "idle", ["From the front: a room. From here: an argument.", "It took a carpenter three weeks. Nobody told them why."], "Otis, who knows how it is done", Shirt=5, Coat="536663", Hat=8, HatColor=CLAY, beard=1)


# ---------------------------------------------------------------- shrinking chamber and the house in the sideboard
def parlour():
    with W.place(25.2, -21, F):
        m = W.pen(B); m.cyl(0, 0, 0, .04, 1.5, VIOLET, 28); m.ring(0, 0, .05, 1.45, .04, LAMP, n=28)
        for k in range(3):
            a = k * tau / 3 + pi / 6; m.rod((1.6 * cos(a), 1.6 * sin(a), 0), (1.6 * cos(a), 1.6 * sin(a), 2.9), .09, GOLD, 8); W.hard(1.6 * cos(a), 1.6 * sin(a), 0, .2, .2, 2.9); m.ball(1.6 * cos(a), 1.6 * sin(a), 1.5, .16, "g:c9a4ff", 9, 6)
        m.ring(0, 0, 2.9, 1.6, .1, GOLD, n=30); [m.ring(0, 0, 2.7 - .2 * k, 1.5 - .34 * k, .05, "g:c9a4ff", n=26) for k in range(4)]; m.lathe([(2.95, 1.7, 1.7), (3.3, .9, .9), (3.5, .1, .1)], VIOLET, 24)
        goal(W, "shrink", (0, 0, 1.0), "Pull the lever marked Less", "Shrinking", scale=.2, off="Pull the lever marked More", words=["You are now the height of a teapot. The sideboard has a front door. Go and knock.", "Full size again. Mind your head, you have one at the top."], reach=1.9)
    sofa(W, B, 28.5, -14.2, F, 0, 2.6, VIOLET, AMBER); armchair(W, B, 31.8, -14.6, F, -20, RED); table(W, B, 28.5, -16.2, F, 0, 1.6, .8, TEAK, NAVY, .5); rug(W, B, 28.5, -16.4, F, 0, 5.4, 3.6, "447873"); bookcase(W, B, 34.2, -12.5, F, 0, 2.4, 2.6); grand = W.pen(B)
    m = grand; m.surface([[(26.8, -26.4, z), (28.0, -26.9, z), (27.9, -25.9, z)] for z in (F, F + .42)], "ecc04e"); [m.disc(27.25 + k * .22, -26.6 - k * .085, F + .12 + .13 * (k % 2), .06, .03, "c99a34", n=10) for k in range(3)]; W.hard(27.5, -26.4, F, .9, .6, .42); label(m, "CHEESE, AT SCALE", 27.4, -27.4, F, "-y", 1.0, "Please do not move in")
    person(W, "Shrink_Vera", (23.2, -18.6, F), 200, HOLD, "idle", ["It does not hurt. You will feel smaller, but that is accurate.", "The family in the sideboard are very kind. Wipe your feet."], "Vera, chamber attendant", hold=clipboard, Shirt=6, Outer=3, OuterColor="fff8ea", Coat="447873", Specs=1, Cut=19)
    n0 = len(W.lay["things"])
    with W.place(34.0, -21.6, F, -90):
        hw, d, h = 2.7, 1.6, 1.34
        m.slabs(-hw - .05, hw + .05, -d - .05, d + .05, h, h + .08, TEAK); W.hard(0, 0, h, 2 * hw + .1, 2 * d + .1, .08); m.slabs(-hw, hw, d - .06, d, 0, h, CLAY); W.hard(0, d - .03, 0, 2 * hw, .06, h); [m.slabs(*sorted((s * hw, s * (hw - .06))), -d, d, 0, h, TEAK) or W.hard(s * (hw - .03), 0, 0, .06, 2 * d, h) for s in (-1, 1)]
        for a, b, z0, z1 in ((-hw, -2.2, 0, h), (-1.0, -.22, 0, h), (.22, 1.0, 0, h), (2.2, hw, 0, h), (-.22, .22, .52, h), (-2.2, -1.0, 0, .22), (1.0, 2.2, 0, .22), (-2.2, -1.0, 1.14, h), (1.0, 2.2, 1.14, h)): m.slabs(a, b, -d, -d + .06, z0, z1, TEAK)
        for s in (-1, 1): W.hard(s * (hw + .22) / 2, -d + .03, 0, hw - .22, .06, h); m.slabs(*sorted((s * 1.0, s * 2.2)), -d + .025, -d + .035, .22, 1.14, CLEAR); m.slabs(s * 1.6 - .015, s * 1.6 + .015, -d, -d + .05, .22, 1.14, TEAK); m.ball(s * .55, -d - .04, .8, .05, GOLD, 8, 5)
        W.hard(0, -d + .03, .52, .5, .06, h - .52); m.ring(0, -d - .01, .3, .26, .025, GOLD, "y", 18, 0, pi); board(m, "No. 1, THE SIDEBOARD", 0, -d - .03, 1.02, 1.5, .17, VIOLET, GOLD)
        m.slabs(-hw + .06, hw - .06, -d + .06, d - .06, 0, .006, CREAM)
        for j in range(11):
            for k in range(20):
                if (j + k) % 2: m.slabs(-2.6 + k * .26, -2.34 + k * .26, -1.5 + j * .27, -1.23 + j * .27, .004, .008, "c46a6a" if k < 10 else TEAL)
        m.slabs(-hw + .06, hw - .06, d - .075, d - .06, 0, h, "e3c98a"); [m.box(-2.5 + k * .25, d - .08, .75, .06, .01, 1.1, "d9b76a") for k in range(21)]
        with W.place(-1.5, .5, .008, 0, .2):                       # drawing room, one fifth size
            sofa(W, B, 0, 2.6, 0, 0, 2.6, RED, AMBER); armchair(W, B, -3, .8, 0, 60, TEAL); table(W, B, 0, .6, 0, 0, 1.5, .7, TEAK, NAVY, .45); rug(W, B, 0, 1, 0, 0, 5, 3.4, VIOLET); bookcase(W, B, 3.0, 4.0, 0, 0, 2.4, 2.8); bookcase(W, B, -3.4, 4.0, 0, 0, 2.0, 2.8); piano(W, B, -3.4, -4.4, 0, 60)
        with W.place(1.5, .5, .008, 0, .2):
            kitchen(W, B, 0, 4.0, 0, 0, 6, MINT, name="MouseKitchen"); round_table(W, B, 0, -1.0, 0, 0, .9, CREAM, cloth=RED); [chair(W, B, 1.4 * cos(a), -1 + 1.4 * sin(a), 0, degrees_(a) - 90, VIOLET) for a in (0, pi / 2, pi, pi * 1.5)]; bed(W, B, 4.0, -4.6, 0, 180, 2.2, VIOLET, AMBER)
        ears = lambda hd: [(hd.disc(s * .27, .0, .42, .2, .06, "a39c95", n=16), hd.disc(s * .27, .035, .42, .13, .03, "e0a9a9", n=14)) for s in (-1, 1)]
        for n, x, y, a, p, act, t, ln, kw in (("Mouse_Edgar", -.75, -.2, 150, WAVE, "wave", "Edgar, of the sideboard", ["Visitors! At a sensible size! Put the kettle on, Maud!", "We had a person in here once. Just the one finger."], dict(Coat="447873", Shirt=5, Neck=2, Specs=1)), ("Mouse_Maud", 1.0, 1.02, 180, HOLD, "cook", "Maud, of the sideboard", ["Tea? It is one drop. It is the last drop. There is always a last drop.", "The cheese outside is our holiday home."], dict(Coat="c46a6a", Shirt=1, apron=WHITE, skirt=(.6, .1, "c46a6a")))):
            person(W, n, (x, y, .008), a, p, act, ln, t, scale=.2, solid=False, Skin="b9b2aa", crest=ears, **kw)
        goal(W, "taste", (1.5, .12, .24), "Take tea with the mice", "Tea in the sideboard", items=["a thimble of tea", "one whole crumb, on a plate", "a cheese so small that it is mostly opinion"], verb="Maud pours you", reach=.5); W.light(-1.4, 0, 1.1, .5, 2.6, "ffe2b0"); W.light(1.4, 0, 1.1, .5, 2.6, "ffe2b0")
    for t in W.lay["things"][n0:]: t["tiny"] = True; t["reach"] = min(t["reach"], .5); t["at"][2] = min(t["at"][2], F + .26)
    for k in range(3): m.spin(32.9 + k * .7, -19.8 - k * 1.6, F + 1.42, [(0, .1), (.15, .16), (.3, .06), (.42, .09)], (VIOLET, AMBER, TEAL)[k], 12)
    guest(W, "Parlour_1", (30.6, -19.4, F), -70, STAND, "idle")


def degrees_(a): return a * 180 / pi


# ---------------------------------------------------------------- triangle court and the stair
def triangle():
    eye = Vector((0, -10.2, F + 1.6)); aim = Vector((0, 2.6, F + 4.5)); f = (aim - eye); D = f.length; f.normalize(); rt = Vector((1, 0, 0)); up = rt.cross(f); s, u = 3.0, .62
    pos = lambda a, b: ((a + b * .5 - s / 3 * 1.5) * u, (b - s / 3) * .8660254 * u)
    raw = [[(-1, -2, None), (None, -2, -1), (None, -1, -2), (0, -1, None), (0, None, 0), (-1, None, 0)]]
    full = lambda a, b, c: (s - b - c, b, c) if a is None else (a, s - a - c, c) if b is None else (a, b, s - a - b)
    L = [full(*t) for t in raw[0]]; pieces = [L, [(c, a, b) for a, b, c in L], [(b, c, a) for a, b, c in L]]
    p = W.pen(B)
    for piece, c, (k0, gx, gy), dz in zip(pieces, ("e8b04a", "c4632f", "6d3558"), ((1.0, .05, -.08), (.86, -.07, .05), (1.16, .03, .09)), range(3)):
        flat2 = [pos(a, b) for a, b, _ in piece]; rows = []
        for e in (1.0, 1.03):
            rows.append([tuple(eye + (f * D + rt * x + up * y) * (k0 * e / (1 + gx * x + gy * y))) for x, y in flat2])
        p.surface(rows, c)
        cx = sum((Vector(v) for v in rows[1]), Vector()) / 6; W.pen(R).rod(tuple(cx), (cx.x, cx.y, F + NH), .015, INK, 4)
    p.disc(0, -10.2, F + .012, .42, .02, GOLD, "z", 24); p.disc(0, -10.2, F + .026, .3, .02, VIOLET, "z", 24); label(p, "STAND HERE", 1.1, -10.2, F, "-y", 1.0, "Then look up, then walk away")
    W.zone("enter", -.6, .6, -10.8, -9.6, F - .2, F + 2, tick="The triangle", words="From this spot: a perfect impossible triangle. Take one step sideways and it falls to pieces."); GOALS.append("The triangle")
    rail = [(3.2 * cos(k * tau / 12), 2.6 + 3.2 * sin(k * tau / 12)) for k in range(13)]
    for a, b in zip(rail, rail[1:]): railing(W, B, a, b, F, GOLD, INK)
    for s2 in (-1, 1): bench(W, B, s2 * 6.6, -1, F, -90 * s2); plant(W, B, s2 * 7.1, -11, F, 1.8, CREAM)
    person(W, "Professor_Quibble", (4.6, -7.4, F), 130, HOLD, "idle", ["I know everything that is not so.", "The triangle is fine. It is the corners that are lying."], "Professor Quibble", hold=clipboard, Shirt=6, Outer=2, OuterColor=CLAY, Coat="fff4da", Cut=13, Hair="a8a2a1", Specs=1)
    goal(W, "quiz", (3.9, -8.2, F + 1.3), "Debate the professor", "Possible or not", turn=-50, title="Professor Quibble", need=3, reach=1.8, words="I state a thing. You say whether it is possible. Three right and I give up my chair.", cheer=["Three! Take my chair. It has been trying to leave for years.", "Not quite. You must learn to doubt more carefully."],
         asks=[["A strip of paper with only one side.", ["Possible", "Impossible"], 0, ["Possible! Half a twist and some glue. I wear one."]], ["A stair that goes up for ever and comes back to where it began.", ["Possible", "Impossible"], 1, ["Impossible! So be careful on ours."]], ["Two people in a room who share a birthday, with only twenty three guests.", ["Likely", "Very unlikely"], 0, ["Likely! Slightly better than even. Buy two cakes."]], ["A hole with nothing around it.", ["Possible", "Impossible"], 1, ["Impossible. The gift shelf sells half of one."]]])


def penrose():
    """A square helix. Four flights rise 4 m; the seam on the sixth landing sets you back exactly one turn."""
    H, r0, r1 = 12.4, 2.0, 3.8
    with W.place(0, 14, F):
        m = W.pen(B); kw = dict(z=0, h=H, dado=None, crown=False, out="efe6d2", inn="e3c98a", both=False); e = 3.95
        wall(W, B, (-e, -e), (e, -e), holes=[arch(e - 2.9, 1.5, 2.5)], **kw); wall(W, B, (e, -e), (e, e), **kw); wall(W, B, (e, e), (-e, e), **kw); wall(W, B, (-e, e), (-e, -e), **kw)
        m.slabs(-r0, r0, -r0, r0, 0, H, VIOLET); W.hard(0, 0, 0, 2 * r0, 2 * r0, H)
        m.slabs(-3.8, -2, -2.1, -2.0, 0, 2.9, "e3c98a"); W.hard(-2.9, -2.05, 0, 1.8, .1, 2.9)
        starts = ((-2, -2.9, -90), (2.9, -2, 0), (2, 2.9, 90), (-2.9, 2, 180)); corners = ((-2.9, -2.9), (2.9, -2.9), (2.9, 2.9), (-2.9, 2.9))
        for k in range(11):
            x, y, t = starts[k % 4]; stairs(W, B, x, y, k, 1.0, 4.0, 1.8, t, TEAK, CREAM, rails=(0, 0), carpet=(RED, TEAL, AMBER, VIOLET)[k % 4])
            with W.place(x, y, k, t):                      # rails along the core, a picture on the outer wall
                q = W.pen(B); q.rod((-.82, -.1, .95), (-.82, 4.1, 1.95), .035, GOLD, 6)
                picture(W, B, .88, 2.0, 2.2, -90, 1.0, 1.25, 30 + k % 4)
            if k:
                cx, cy = corners[k % 4]; m.slabs(cx - .9, cx + .9, cy - .9, cy + .9, k - .25, k, TEAK); W.hard(cx, cy, k - .25, 1.8, 1.8, .25)
            cx, cy = corners[k % 4]; sx, sy = (1 if cx > 0 else -1), (1 if cy > 0 else -1); m.ball(cx - sx * .72, cy - sy * .72, k + 2.35, .13, LAMP, 9, 6); m.rod((cx - sx * .9, cy - sy * .9, k + 2.2), (cx - sx * .72, cy - sy * .72, k + 2.3), .03, GOLD, 5); W.light(cx, cy, k + 2.3, .8, 5.5, "ffe2b0")
        m.slabs(-4.1, 4.1, -4.1, 4.1, H, H + .2, CREAM)
        W.zone("shift", 2.1, 3.75, 2.1, 3.75, 5.8, 7.6, by=[0, 0, -4], every=1, need=2, tick="The endless stair", words=["You have climbed a full turn. That painting looks familiar.", "Another turn. Your legs say up. The building says no.", "Third time past the same painting. It has started nodding.", "To leave, go down. Down has always worked."]); GOALS.append("The endless stair")
        board(m, "UP", -2.9, -4.16, 3.1, 1.6, .55, RED, CREAM); label(m, "THE ENDLESS STAIR", -1.1, -4.12, 1.4, "-y", 1.4, "Allow a lifetime, or turn round")
        r = W.pen(R); r.slabs(-4.5, 4.5, -4.5, 4.5, H + .2, H + .6, VIOLET); r.slabs(-4.2, 4.2, -4.2, 4.2, H + .6, H + .7, CREAM)
        for k in range(22):                                # a little model stair on the roof that does join up, from the front
            a = k * tau / 22; r.cbox(2.6 * cos(a), 2.6 * sin(a), H + .9 + .1 * (k % 11), .8, .8, .5 + .2 * (k % 11), (CREAM, MINT)[k % 2], .03)
        W.room("The endless stair", -3.8, 3.8, -3.8, 3.8, -.2, H)


# ---------------------------------------------------------------- rooms that move
def turning():
    half, length, cx = 2.4, 8.0, -28.5; cz = 3.65; papers = ("8fb8a8", "e3b98a", "c9a4c4", "9db8c9")
    with W.place(cx, 0, F):
        m = W.pen(B); W.node("GravityRoom", None, (0, 4, cz)); rr = random.Random(2)
        for k in range(4):                                  # four floors, depending
            p = Pen(); z = -half; y0 = -length / 2 + .05
            p.slabs(-half, half, y0, -y0, z - .14, z, papers[k]); n = 8
            for j in range(n): p.slabs(-half + .02 + j * .6, -half + .58 + j * .6, y0, -y0, z, z + .012, tint((TEAK, papers[k], "7d6a94", CLAY)[k], rr.choice((.95, 1, 1.05))))
            for j in (-1, 1): p.slabs(*sorted((j * half, j * (half - .06))), y0, -y0, z, z + .16, CREAM)
            if k == 0: p.disc(0, -.4, z + .02, 1.1, .02, RED, "z", 28); p.disc(0, -.4, z + .03, .8, .02, CREAM, "z", 28); p.cbox(-1.7, -2.6, z + .3, .9, 1.5, .5, TEAL, .08); p.cbox(-2.1, -2.6, z + .7, .25, 1.6, .9, TEAL, .08)
            if k == 1: p.cbox(1.9, -1.8, z + .9, .7, 1.6, 1.8, TEAK, .03); [p.box(1.54, -2.4 + .14 * j, z + .5 + .6 * (j % 2), .06, .1, .4, (RED, AMBER, NAVY)[j % 3]) for j in range(9)]
            if k == 2: p.rod((0, -1.6, z), (0, -1.6, z + .8), .04, GOLD, 8); [p.rod((0, -1.6, z + .7), (.5 * cos(a), -1.6 + .5 * sin(a), z + .9), .03, GOLD, 6) or p.ball(.5 * cos(a), -1.6 + .5 * sin(a), z + .98, .1, LAMP, 8, 5) for a in (j * tau / 5 for j in range(5))]
            if k == 3: p.cbox(1.0, -2.4, z + .74, 1.3, .9, .08, CREAM, .02); p.rod((1, -2.4, z), (1, -2.4, z + .7), .07, VIOLET, 8); p.spin(1, -2.4, z + .78, [(0, .1), (.2, .14), (.3, .05), (.5, .12)], RED, 10)
            W.node(f"GravityFace_{k}", p, (0, 0, 0), parent="GravityRoom", rot=(0, -k * pi / 2))
            if k:
                g = Pen(); g.ring(0, 0, 0, .13, .035, GOLD, "y", 14); g.rod((0, 0, -.12), (0, 0, -.5), .035, GOLD, 7); [g.box(.07, 0, -.36 - j * .1, .14, .05, .05, GOLD) for j in range(2)]; g.ball(0, 0, 0, .09, "g:ffd24a", 8, 5)
                x, yy = ((1.6, .6), (0, .2), (-1.6, .4))[k - 1]; W.node(f"GravKey_{k}", g, (x * cos(k * pi / 2) + (half - .45) * sin(k * pi / 2), yy, x * sin(k * pi / 2) - (half - .45) * cos(k * pi / 2)), parent="GravityRoom", rot=(0, -k * pi / 2))
                goal(W, "grab", (0, 4, cz), "Take the key", "Three keys of gravity", node=f"GravKey_{k}", group="gravity", need=3, reach=1.4, hard_to_reach=True, words=["One key. The others are on the walls, which is to say, the floor, later.", "Two keys. Nearly a full turn of the house.", "All three keys! They open nothing. They are very good keys."])
        e = half * 1.5 + .15
        for y, hole in ((-.16, True), (length + .06, False)):   # still end walls
            zb = cz - half
            for a, b, z0, z1 in (((-e, -.85, 0, 2 * e), (.85, e, 0, 2 * e), (-.85, .85, 0, zb), (-.85, .85, zb + 2.4, 2 * e)) if hole else ((-e, e, 0, 2 * e),)): m.slabs(a, b, y - .0, y + .1, z0, z1, "4a5070"); W.hard((a + b) / 2, y + .05, z0, b - a, .1, z1 - z0)
            for k in range(5): m.ring(0, y - .02 if hole else y - .02, cz, .7 + k * .55, .03, (GOLD, MINT)[k % 2], "y", 40) if not hole or k > 2 else None
        m.slabs(-.95, .95, -2.2, -.16, 0, cz - half, TEAK); m.slabs(-.85, .85, -.16, .03, cz - half - .1, cz - half, GOLD); W.hard(0, -1.085, 0, 1.9, 2.23, cz - half); stairs(W, B, 0, -4.8, 0, cz - half, 2.6, 1.9, 0, TEAK, CREAM); [railing(W, B, (s * .9, -2.2), (s * .9, -.2), cz - half, GOLD, INK) for s in (-1, 1)]
        m.cyl(0, length - .1, cz, cz + .01, .01, GOLD, 4); m.disc(0, length + .0, cz, .3, .12, RED, n=20); m.disc(0, length - .08, cz, .2, .06, "g:ffd24a", n=16); m.text("TURN", 0, length - .02, cz - .5, .22, CREAM, "-y")
        goal(W, "drum", (0, length - .5, cz), "Turn the house over", "Gravity lets go", node="GravityRoom", to=[0, 4, cz], by=[0, 1, 0], group="gravity", half=half, reach=1.7, turn=180, words=["The floor is where it always was. That is suspicious.", "What was a wall is now a floor. It had ambitions.", "You are standing on the ceiling. It is cleaner than the floor.", "Three quarters round. The bookcase is taking it well."])
        for s in (-1, 1):
            for y in (1.4, 6.6): m.cyl(s * 2.55, y, 0, .5, .4, COAL, 14); W.hard(s * 2.6, y, 0, .9, .9, .9); m.disc(s * 2.55, y, .62, .42, .5, STEEL, n=18)
            W.hard(s * (e - .1), 4, 0, .2, length, 5)
            for k in range(6): m.box(s * (e - .1), .6 + k * 1.36, .5, .08, .08, 1.0, GOLD)
            m.rod((s * (e - .1), .1, 1.0), (s * (e - .1), length, 1.0), .04, GOLD, 7)
        m.text("MIND YOUR HEAD, AND YOUR FEET", 0, -.2, 5.7, .34, GOLD, "-y", fit=6); W.light(0, 2.2, cz, 1.2, 5.5); W.light(0, 6, cz, 1.2, 5.5)
        person(W, "Turn_Olga", (3.0, -4.4, 0), 190, WAVE, "wave", ["Press the button at the far end. The house will turn over. You will be fine. You will be elsewhere.", "Every wall is a floor that has not had its turn."], "Olga, gravity attendant", Shirt=8, Coat="5b3f86", Trim="eba952", Hat=11, HatColor=VIOLET, Skin="e7a777")
        for k, x in enumerate((-5.4, 5.4)): sofa(W, B, x, 15.6, 0, 0, 2.2, (TEAL, RED)[k], AMBER)
        picture(W, B, -5.4, 19.8, 2.6, 0, 2.0, 1.4, 41); picture(W, B, 5.4, 19.8, 2.6, 0, 2.0, 1.4, 42); guest(W, "Turn_Queue_1", (-3.4, -5.8, 0), 10, STAND, "idle"); guest(W, "Turn_Queue_2", (-4.6, -6.6, 0), 0, STAND, "idle", scale=.8)


def leaning():
    x0, x1, y0, y1, deg = -20.6, -8.4, -11.6, 1.6, 13
    W.zone("lean", x0, x1, y0, y1, F - .2, F + 5, by=[0, 1, 0], deg=deg); W.zone("enter", -17, -12, -7.5, -2.5, F - .2, F + 4, tick="The leaning room", words="Stand up straight. No, straighter. The lamps hang down, the water runs up, and only you are wrong."); GOALS.append("The leaning room")
    with W.place(-14.5, -5, F):
        m = W.pen(B); t = radians(deg)
        for x, y in ((-3.4, -3.2), (0, 0), (3.4, -3.2), (3.2, 3.4), (-3.2, 3.2)):                  # lamps that hang true for the room, not for you
            p = Pen(); p.rod((0, 0, 0), (0, 0, -2.6), .02, INK, 5); p.lathe([(-3.0, .34, .34), (-2.6, .08, .08)], VIOLET, 14); p.ball(0, 0, -2.95, .13, LAMP, 8, 6); n = f"LeanLamp_{len(W.names)}"; W.node(n, p, (x, y, 5.2), rot=(0, -t)); m.rod((x, y, 5.2), (x, y, NH), .02, INK, 4)
        # a ball that prefers going up
        a, b = (-4.4, 4.9, 1.46), (2.6, 4.9, .86); m.rod(a, b, .05, TEAK, 8); [m.rod((a[0], y, a[2] + .05), (b[0], y, b[2] + .05), .03, GOLD, 6) for y in (4.78, 5.02)]; [m.rod((x, 4.9, z), (x, 4.9, 0), .05, VIOLET, 7) for x, z in ((-4.2, 1.44), (2.4, .86))]; W.hard(-.9, 4.9, 0, 7.2, .3, 1.2)
        q = Pen(); q.ball(0, 0, 0, .15, RED, 12, 8); q.ball(0, -.05, .04, .12, CREAM, 8, 6); W.node("UphillBall", q, (a[0], a[1], a[2] + .2)); n = 14; pts = [[a[0] + (b[0] - a[0]) * (k / n) ** 2, 4.9, a[2] + (b[2] - a[2]) * (k / n) ** 2 + .2] for k in range(n + 1)] + [[a[0], 4.9, a[2] + .2]]
        W.run("path", nodes=["UphillBall"], pts=pts, time=[k * 3.2 / n for k in range(n + 1)] + [3.22], name="uphill"); [m.cbox(e[0] + d, 4.9, e[2] + .2, .5, .56, .6, VIOLET, .05) for e, d in ((a, -.1), (b, .1))]
        table(W, B, -.6, .4, 0, 0, 2.2, 1.2, TEAK, NAVY, .78); [chair(W, B, -.6 + s * 1.5, .4, 0, -90 * s, AMBER) for s in (-1, 1)]; rug(W, B, -.6, .4, 0, 0, 4.6, 3.2, "447873"); bookcase(W, B, 5.7, -1.2, 0, -90, 2.4, 2.6); sofa(W, B, -5.6, 1.4, 0, 90, 2.4, RED, AMBER)
        for k in range(4): picture(W, B, (-4.4, -2.2, 2.2, 4.4)[k], 6.78, 2.8, 0, 1.4, 1.0, 50 + k)
        goal(W, "say", (-.6, -.4, 1.1), "Put the marble on the table", "Level table", words=["It rolls up the table, over the edge, and away under the sofa. Uphill.", "You try the other end. It waits for you to look, then goes up."], sound="rattle", reach=1.8)
        person(W, "Lean_Sid", (2.6, -2.6, 0), 120, STAND, "idle", ["I have worked here nine years. At home I fall over.", "It is only your head. The room is quite all right."], "Sid, leaning attendant", Shirt=8, Coat="447873", Trim="eba952", Cut=15); label(m, "STAND UP STRAIGHT", -2.2, -6.2, 0, "-y", 1.3, "This is a joke")


def vortex():
    cx, r, zb = 14.5, 2.7, 1.0; cz = F + 2.95; y0, y1 = -5, 13
    m = W.pen(B)
    for y in (y0, y1):                                      # bulkheads with a round opening
        n = 40
        for k in range(n):
            a, b = k * tau / n, (k + 1) * tau / n; f = lambda t: min(6.4 / max(abs(cos(t)), 1e-6), (NH + F - cz if sin(t) > 0 else cz - F) / max(abs(sin(t)), 1e-6))
            m.surface([[(cx + r * cos(a), yy, cz + r * sin(a)), (cx + r * cos(b), yy, cz + r * sin(b)), (cx + f(b) * cos(b), yy, cz + f(b) * sin(b)), (cx + f(a) * cos(a), yy, cz + f(a) * sin(a))] for yy in (y - .08, y + .08)], "2c3244")
        m.ring(cx, y - (.1 if y < 0 else -.1), cz, r + .05, .1, GOLD, "y", 40)
        for s in (-1, 1): W.hard(cx + s * 3.6, y, F, 5.6, .3, NH)
    for q, (a, b, c1, c2, rate) in enumerate(((y0 + .1, 4.0, INDIGO, "c85f9a", .55), (4.02, y1 - .1, INDIGO, "3f86a8", -.55))):
        p = Pen(); n, seg, L = 24, 12, b - a
        for k in range(n):
            for j in range(seg):
                a0, a1, ya, yb = k * tau / n + j * .16, (k + 1) * tau / n + j * .16, a + L * j / seg, a + L * (j + 1) / seg
                p.surface([[(r * e * cos(a0), ya - a, r * e * sin(a0)), (r * e * cos(a1), ya - a, r * e * sin(a1)), (r * e * cos(a1 + .16), yb - a, r * e * sin(a1 + .16)), (r * e * cos(a0 + .16), yb - a, r * e * sin(a0 + .16))] for e in (1, 1.03)], (c1, c2, c1, CREAM)[k % 4])
        for k in range(6):
            for j in range(16): t = k * tau / 6 + j * .22; p.ball(r * .97 * cos(t), L * (j + .5) / 16, r * .97 * sin(t), .06, (LAMP, "g:ffb0d0", "g:9fd8ff")[k % 3], 6, 4)
        W.node(f"Vortex_{q}", p, (cx, a, cz)); W.run("spin", node=f"Vortex_{q}", axis="z", rate=rate)
    z = F + zb; planks(W, B, cx - .9, cx + .9, y0 - .4, y1 + .4, z, TEAK, across=True); [railing(W, B, (cx + s * .86, y0 - .4), (cx + s * .86, y1 + .4), z, GOLD, INK) for s in (-1, 1)]
    stairs(W, B, cx, y0 - 2.6, F, zb, 2.2, 1.8, 0, TEAK, VIOLET); stairs(W, B, cx, y1 + 2.6, F, zb, 2.2, 1.8, 180, TEAK, VIOLET)
    for s in (-1, 1): W.hard(cx + s * 1.0, y0 - .25, F, .2, .3, zb); W.hard(cx + s * 1.0, y1 + .25, F, .2, .3, zb)
    W.zone("sway", cx - 1, cx + 1, y0, y1, F + .6, F + 4, by=[0, 1, 0], deg=11); W.zone("enter", cx - 3, cx + 3, y1 + 1.0, 19.6, F - .3, F + 3, tick="The vortex", words="The bridge never moved. Ask the bridge. It was you."); GOALS.append("The vortex")
    W.light(cx, 0, cz + .4, 1.1, 8, "e8c8ff"); W.light(cx, 8, cz + .4, 1.1, 8, "c8e0ff"); W.light(cx, -9, F + 4, 1.6, 9); W.light(cx, 16.6, F + 4, 1.6, 9)
    board(m, "THE BRIDGE IS STILL", cx, y0 - .2, F + 6.6, 7, .8, VIOLET, GOLD); label(m, "HOLD THE RAIL", cx + 2.0, y0 - 1.6, F, "-y", 1.1, "The rail will hold you")
    person(W, "Vortex_Finn", (cx - 2.6, y0 - 2.2, F), 200, STAND, "idle", ["The bridge is bolted to the planet. Everybody leans anyway.", "Close your eyes and it is a corridor. Open them and it is Tuesday."], "Finn, vortex attendant", Shirt=8, Coat="5b3f86", Trim="eba952", Cut=14, Skin="935940")
    bench(W, B, 10, 16, F, 90); guest(W, "Vortex_Done", (10.2, 16, F), -90, SIT, "idle", solid=False); plant(W, B, 9, 19, F, 1.6, CREAM)


# ---------------------------------------------------------------- uncertain objects
def objects():
    with W.place(-14.5, 11, F):
        m = W.pen(B)
        for k, x in enumerate((-3.4, -.6, 2.2)):             # faces that follow you
            plinth(m, x, 8.1, 0, .8, 1.15, VIOLET); W.hard(x, 8.1, 0, .8, .8, 2); p = Pen(); c = (WHITE, "d9c9a8", "b9c4c9")[k]
            p.lathe([(0, .16, .16), (.1, .3, .18), (.24, .28, .17), (.32, .1, .1), (.42, .1, .1)], c, 16); p.ball(0, 0, .66, .3, c, 18, 12); p.ball(0, .3, .62, .055, c, 8, 6); [p.ball(s * .11, .26, .72, .05, "8a8378", 8, 5) for s in (-1, 1)]; p.box(0, .28, .5, .16, .03, .025, "8a8378"); [p.ball(.2 * cos(a), .2 * sin(a) - .06, .88, .13, tint(c, .9), 8, 5) for a in (j * tau / 7 for j in range(7))] if k != 1 else p.lathe([(.86, .31, .31), (.9, .2, .2), (1.1, .16, .16)], tint(c, .9), 14)
            W.node(f"Bust_{k}", p, (x, 8.1, 1.2), 180)
        W.run("watch", nodes=["Bust_0", "Bust_1", "Bust_2"], add=0); label(m, "THE BOARD OF TRUSTEES", -.6, 7.2, 0, "-y", 1.6, "They are only looking")
        W.thing("say", (-.6, 7.0, 1.3), "Outstare the trustees", words=["They win.", "They win again. One of them blinked, but only to be kind."], reach=2.0)
        c = Pen(); [c.rod((i * .22, j * .22, 0), (i * .2, j * .2, .46), .03, TEAK, 6) for i in (-1, 1) for j in (-1, 1)]; c.cbox(0, 0, .5, .52, .52, .1, RED, .04); [c.rod((i * .2, -.22, .5), (i * .22, -.28, 1.1), .03, TEAK, 6) for i in (-1, 1)]; c.cbox(0, -.26, .9, .46, .08, .4, RED, .04); W.node("ShyChair", c, (-.4, .4, 0)); W.run("shy", node="ShyChair", reach=2.3, size=[3.2, 3.4])
        m.disc(-.4, .4, .012, 4.2, .02, "7d6a94", "z", 40); label(m, "PLEASE TAKE A SEAT", -5.2, -3.4, 0, "+x", 1.4, "If it will let you"); W.thing("say", (-5.0, -3.4, 1.1), "Ask about the shy chair", words=["It was sat on once, without warning. It has never been the same.", "Walk at it slowly. No. Slower than that."], reach=1.7)
        # the box
        table(W, B, 4.2, 3.6, 0, -90, 1.8, 1.0, TEAK, VIOLET, .8); lid = lambda p: (p.cbox(0, 0, .3, .9, .7, .6, "b98a52", .03), p.text("?", 0, -.36, .3, .4, VIOLET, "-y"))
        n = []
        for k in range(4):
            p = Pen()
            if k == 0: lid(p); p.cbox(0, 0, .62, .94, .74, .06, "a57a46", .02)
            else:
                [p.slabs(a, b, u, v, 0, .55, "b98a52") for a, b, u, v in ((-.45, .45, -.35, -.32), (-.45, .45, .32, .35), (-.45, -.42, -.35, .35), (.42, .45, -.35, .35))]; p.slabs(-.45, .45, -.35, .35, 0, .02, CLAY); p.box(0, .52, .6, .9, .4, .03, "a57a46", tilt_x=.4)
                if k < 3:
                    f = (COAL, "d8974a")[k - 1]; p.ball(0, 0, .3, .24, f, 12, 8); p.ball(0, -.14, .66, .19, f, 12, 8); [p.lathe([(.78, .07, .05, -.14, s * .11), (.94, .01, .01, -.14, s * .13)], f, 8) for s in (-1, 1)]; p.ball(0, -.32, .63, .03, ROSE, 6, 4)
                    [p.ball(s * .07, -.31, .7, .032, "g:b8ff7a", 8, 5) if k == 1 else p.box(s * .07, -.325, .7, .07, .02, .015, INK) for s in (-1, 1)]; p.rod((.2, .1, .4), (.36, .2, .86), .035, f, 7)
                else: p.lathe([(.3, .34, .3), (.34, .34, .3), (.36, .2, .18), (.66, .18, .17), (.7, .02, .02)], INK, 16); p.ring(0, 0, .4, .2, .03, RED, n=16)
            nm = f"CatBox_{k}"; n.append(nm); W.node(nm, p, (4.2, 3.6, .82), -90, hide=k > 0)
        goal(W, "maybe", (3.3, 3.6, 1.3), "Look in the box", "The uncertain cat", nodes=n, title="The box", words=["The box declines to be looked at. It is still deciding.", "The cat is awake, and would like to know who is asking.", "The cat is asleep. Or it is pretending, for science.", "No cat. A hat. The cat may be wearing a different box."], reach=1.9); label(m, "CAT, PROBABLY", 5.2, 1.8, 0, "-x", 1.2, "Looking counts")
        # a corridor in a cupboard
        with W.place(-6.3, 3.4, 0, 90):
            for a, b, u, v, z0, z1 in ((-1.4, 1.4, -2.0, .0, 2.85, 3.0), (-1.4, 1.4, -2.0, .0, 0, .15), (-1.4, -1.25, -2.0, .0, 0, 3), (1.25, 1.4, -2.0, .0, 0, 3), (-1.4, 1.4, -.12, .0, 0, 3)): m.slabs(a, b, u, v, z0, z1, VIOLET)
            for k in range(13):
                q = .78 ** k; y = -1.98 + 1.8 * (1 - .8 ** k); hw, hh = 1.2 * q, 1.3 * q
                for s in (-1, 1): m.box(s * hw, y, 1.5, .05 * q + .01, .04, 2 * hh, ("g:ffd98a", "g:c9a4ff")[k % 2]); m.box(0, y, 1.5 + s * hh, 2 * hw, .04, .05 * q + .01, ("g:ffd98a", "g:c9a4ff")[k % 2]); m.slabs(*sorted((s * hw * 1.01, s * 1.26)), y + .01, y + .03, .16, 2.84, SEAL); m.slabs(-1.26, 1.26, y + .01, y + .03, *sorted((1.5 + s * hh * 1.01, 1.5 + s * 1.34)), SEAL)
            m.slabs(-1.2, 1.2, -2.0, -1.99, .2, 2.8, CLEAR); W.hard(0, -1.0, 0, 2.8, 2.0, 3); W.thing("say", (0, -2.5, 1.4), "Look down the endless corridor", words=["It goes on. Somebody at the far end is looking back, very small.", "You wave. After a pause, something waves."], reach=1.7); board(m, "CORRIDOR, 20 CM DEEP", 0, -2.05, 3.25, 2.7, .42, NAVY, GOLD)
        rows = [("Echo_0", dict(Coat="447873", Cut=11, Hair="462e27", Skin="f2b98f")), ("Echo_1", dict(Coat="a39c95", Shirt=5, Skin="8fbf6a", Cut=17, crest=lambda h: [h.ball(s * .22, .1, .52, .12, WHITE, 8, 6) or h.ball(s * .22, .2, .54, .06, INK, 7, 5) for s in (-1, 1)])), ("Echo_2", dict(Coat="daa445", Shirt=8, Cut=2, Hair="a8a2a1", Hat=13, Cape=2, CapeColor=VIOLET, Skin="73432f")), ("Echo_3", dict(Coat="221d28", Shirt=6, Outer=6, OuterColor=INK, Hat=6, HatColor=INK, Cut=17, beard=1, Skin="ffc99c"))]
        nm = costumes(W, (5.0, 8.2, 0), 180, rows); mirror(W, B, 5.0, 7.4, 0, 0, nm, ["somebody else's coat", "a frog's best suit", "a crown you do not remember accepting", "a moustache from another century"], ["That is nearly you.", "It is a frog. It seems as surprised as you are.", "Royalty. It gives a small wave, half a second late.", "He raises his hat. You did not raise yours."], "The reflection", "Greet the wrong reflection", "The wrong reflection")
        guest(W, "Object_1", (2.4, 1.6, 0), -50, STAND, "idle"); guest(W, "Object_2", (-3.2, -6.0, 0), 20, HOLD, "idle", hold=clipboard)


# ---------------------------------------------------------------- things that go up, and the broom cupboard
def vestibule(far):
    """A bent passage, the same on both sides of the seam: one leg to the museum, one leg to the ballroom."""
    m = W.pen("FarSide" if far else B); z = 2.6; pa, pb = "e3c98a", VIOLET
    def w(x0, x1, y0, y1, z0=0, z1=z, c=pa): m.slabs(x0, x1, y0, y1, z0, z1, c); W.hard((x0 + x1) / 2, (y0 + y1) / 2, z0, x1 - x0, y1 - y0, z1 - z0)
    w(-2.15, 2.15, .55, .7); w(-2.15, -2.0, -2.6, .55); w(2.0, 2.15, -2.6, .55); w(-.9, .9, -2.6, -.55); m.slabs(-2.15, 2.15, -2.6, .7, z, z + .12, CREAM); W.hard(0, -.95, z, 4.3, 3.3, .12)
    for k in range(9): m.slabs(-2 + k * .4445, -2 + (k + 1) * .4445 - .02, -2.6, .55, .004, .012, TEAK)
    for x0, x1, y0, y1 in ((-2, 2, .53, .55), (-2, -1.98, -2.6, .55), (1.98, 2, -2.6, .55), (-.9, .9, -.57, -.55)): m.slabs(x0, x1, y0, y1, 0, .8, pb)
    m.ball(0, .2, 2.35, .12, LAMP, 9, 6); m.rod((0, .2, 2.4), (0, .2, 2.6), .02, INK, 4); W.light(0, 0, 2.2, .8, 4.2, "ffe2b0")
    if far: w(-2.0, -.9, -2.6, -2.5, c=CLAY)
    else: w(.9, 2.0, -2.6, -2.5, c=CLAY)
    for s in (-1, 1): m.rod((s * .5, .5, .1), (s * .55, .52, 1.5), .02, TEAK, 5); m.box(s * .5, .48, .12, .24, .06, .22, AMBER)


def upward():
    with W.place(28.5, 8, F):
        vestibule(False); m = W.pen(B); m.slabs(-2.3, 2.3, -2.72, -2.6, 2.6, 3.3, RED); [m.slabs(a, b, -2.72, -2.6, 0, 2.6, RED) for a, b in ((-2.3, -2.0), (-.9, 2.3))]; m.text("BROOM CUPBOARD", 0, -2.74, 2.95, .34, CREAM, "-y"); [m.slabs(*sorted((s * 2.15, s * 2.3)), -2.6, .85, 0, 3.1, RED) for s in (-1, 1)]; m.slabs(-2.3, 2.3, .7, .85, 0, 3.1, RED); m.slabs(-2.4, 2.4, -2.8, .95, 3.1, 3.3, CLAY); m.text("STAFF ONLY, AND YOU", .6, -2.73, 1.6, .16, GOLD, "-y")
        W.zone("shift", .3, .9, -.54, .54, -.2, 2.2, by=[AWAY, 0, 0], every=1, need=1, tick="The broom cupboard", words=["It is somewhat larger on the inside. We store one broom."]); GOALS.append("The broom cupboard")
    with W.place(28.5 + AWAY, 8, F):
        vestibule(True); W.zone("shift", -.9, -.3, -.54, .54, -.2, 2.2, by=[-AWAY, 0, 0], every=3, need=1, words=["Back in the museum. The cupboard looks innocent."])
        fz = "FarSide"; m = W.pen(fz); x, y0, y1, h = 13, -30, -2.6, 10; kw = dict(z=0, h=h, out=CREAM, inn="efe6d2", dado=VIOLET)
        wall(W, fz, (-x, y0), (x, y0), holes=[win(k, 2.6, 1.4, 6.4) for k in (4, 9.5, 16.5, 22)], **kw); wall(W, fz, (x, y0), (x, y1 + 4), **kw); wall(W, fz, (x, y1 + 4), (-x, y1 + 4), **kw); wall(W, fz, (-x, y1 + 4), (-x, y0), **kw)
        for a, b, z0 in ((-x, -2.1, 0), (2.1, x, 0), (-2.1, 2.1, 2.6)): m.slabs(a, b, y1 - .1, y1 + .05, z0, h, "efe6d2"); W.hard((a + b) / 2, y1, z0, b - a, .2, h - z0)
        m.slabs(-2.1, 2.1, y1 - .16, y1 - .1, 2.6, 2.8, GOLD); m.text("EXIT", 1.45, y1 - .18, 2.95, .34, GOLD, "-y")
        tiles(W, fz, -x, x, y0, y1, 0, CREAM, VIOLET, 1.0, border=GOLD); planks(W, fz, -x, x, y1, y1 + 4, -.0, TEAK, base=True); ceiling(W, fz, -x, x, y0, y1 + 4, h, 3)
        for cx, cy in ((-6, -10), (6, -10), (-6, -22), (6, -22)): chandelier(W, fz, cx, cy, h, 1.5, 2.6, 2.6, 15)
        for s in (-1, 1): [column(m, s * 10.4, -6 - k * 5, 0, h, .4, CREAM, 14) or W.hard(s * 10.4, -6 - k * 5, 0, .9, .9, h) for k in range(5)]
        m.cyl(0, -16, 0, .5, 2.2, VIOLET, 28); m.cyl(0, -16, .5, .7, 1.7, GOLD, 28); W.hard(0, -16, 0, 3.6, 3.6, .8); m.rod((0, -16, 1.4), (0, -16, 7.2), .12, TEAK, 10); m.lathe([(.7, .95, .5, -16, 0), (1.5, .6, .34, -16, 0), (2.1, .2, .2, -16, 0)], AMBER, 18); m.ring(0, -16, 1.6, .5, .06, RED, n=18); label(m, "THE BROOM", 0, -18.4, 0, "-y", 1.4, "One of one")
        people = [(-4, -13, 60), (-3.2, -12.5, 240), (4.4, -20, 20), (4.7, -19.1, 200), (5, -11, 130), (4.3, -11.6, 310), (-5, -22, 80), (-4.2, -21.9, 260)]
        for k, (px, py, a) in enumerate(people): guest(W, f"Ball_{k}", (px, py, 0), a, PLAY, "dance", formal=True)
        for k in range(3): person(W, f"Ball_Band_{k}", (-2 + k * 2, -28.4, 0), 0, PLAY if k != 1 else HOLD, ("idle", "toot", "strum")[k], talk=False, hold=(None, flute, None)[k], Shirt=6, Outer=6, OuterColor=INK, Coat="fff4da", Cut=14 if k else 15, Skin=SKINS[k])
        person(W, "Cupboard_Keeper", (2.6, -5.6, 0), 200, WAVE, "wave", ["You found the cupboard! It is four metres wide and a ballroom deep.", "We do not know where it is. The post still arrives."], "Mr. Bristle, cupboard keeper", Shirt=6, Outer=6, OuterColor=VIOLET, Coat="fff4da", Hat=6, HatColor=VIOLET, beard=1)
        W.lay["things"][-1]["hard_to_reach"] = True; W.thing("say", (0, -18.0, 1.3), "Salute the broom", words=["The broom accepts. It has waited a long time to be noticed.", "Somebody at the back applauds."], hard_to_reach=True, reach=2.2)
        feast(m, -9, -27.2, .86, 4.6, 8); table(W, fz, -9, -27.2, 0, 0, 5, 1.0, TEAK, VIOLET, .84, cloth=WHITE); W.thing("taste", (-9, -26.3, 1.2), "Try the ballroom supper", items=["a canapé from a different year", "punch, which is larger inside the cup"], verb="You take", hard_to_reach=True, reach=2.0)
        W.room("Inside the broom cupboard", -x, x, y0, y1 + 4, -.5, h); W.lay["rooms"][-1]["far"] = True
    with W.place(25, -4, F):                                  # rain that has changed its mind
        m = W.pen(B); m.cyl(0, 0, 0, .55, 1.9, VIOLET, 28); m.cyl(0, 0, .55, .62, 2.0, GOLD, 28); m.cyl(0, 0, .62, .64, 1.75, "w:2f9fb0", 24); W.hard(0, 0, 0, 3.4, 3.4, .7); m.spin(0, 0, .6, [(0, .4), (.5, .2), (2.2, .16), (2.5, .5), (2.62, .54), (2.7, .1)], CREAM, 18); mesh = None; names = []
        d = Pen(); d.ball(0, 0, 0, .065, "g:9fd8ff", 7, 5)
        for s in range(6):
            a = s * tau / 6; ns = []
            for k in range(9): nm = f"Drop_{s}_{k}"; mesh = W.node(nm, d if mesh is None else None, (1.4 * cos(a), 1.4 * sin(a), .7), mesh=mesh) or mesh; ns.append(nm)
            pts = [[(1.45 - .95 * (k / 12) ** 1.0) * cos(a), (1.45 - .95 * k / 12) * sin(a), .64 + 2.5 * (1 - (1 - k / 12) ** 2)] for k in range(13)]; W.run("path", nodes=ns, pts=pts, time=[k * 1.6 / 12 for k in range(13)], name="updrops")
        goal(W, "toggle", (0, -2.2, 1.2), "Turn the rain the right way round", "Rain that rises", off="Let it rise again", boost=["updrops", -1.0], sound="servo", words="It falls. Nobody claps. Turn it back.", reach=1.9); label(m, "FOUNTAIN, RETURNING", 1.9, -2.1, 0, "-y", 1.2, "The basin was never filled")
    with W.place(32.2, -5, F):                                # a tap fed by nothing
        m = W.pen(B); m.cyl(0, 0, 0, .5, 1.2, TEAL, 24); m.cyl(0, 0, .5, .56, 1.28, CREAM, 24); m.cyl(0, 0, .56, .58, 1.05, "w:2f9fb0", 20); W.hard(0, 0, 0, 2.2, 2.2, .6); z = 2.6
        m.cyl(0, 0, .5, z, .11, "c:8fc3d6", 12); m.cyl(0, 0, .5, z, .05, "g:bfe9f2", 8); m.rod((0, 0, z), (0, 0, z + .34), .16, GOLD, 12); m.rod((0, 0, z + .3), (0, .9, z + .3), .13, GOLD, 12); m.rod((0, .35, z + .3), (0, .35, z + .7), .05, GOLD, 8); [m.rod((-.24 * cos(a), .35 - .24 * sin(a), z + .7), (.24 * cos(a), .35 + .24 * sin(a), z + .7), .05, RED, 7) for a in (0, pi / 2)]
        W.thing("say", (0, -1.5, 1.2), "Look for the pipe", words=["There is no pipe. You have checked above, behind, and politely.", "All right. The water is the pipe. Please tell no one."], reach=1.8); label(m, "TAP", 1.5, -.9, 0, "-y", .8, "Not connected")
    with W.place(32.8, 15, F):                                # double cone on a widening track
        m = W.pen(B); [m.rod((-2.4, s * .12, .78), (2.4, s * .62, 1.06), .045, GOLD, 8) for s in (-1, 1)]; [m.rod((x, s * y, 0), (x, s * y, z), .05, VIOLET, 7) for x, y, z in ((-2.3, .13, .78), (2.3, .61, 1.05)) for s in (-1, 1)]; W.hard(0, 0, 0, 4.9, 1.3, 1.0)
        p = Pen(); p.lathe([(-.8, .01, .01), (0, .42, .42), (.8, .01, .01)], RED, 18); p.verts = [(x, z, y) for x, y, z in p.verts]; W.node("DoubleCone", p, (-2.0, 0, 1.14)); pts = [[-2.0 + 4.0 * (1 - cos(pi * k / 12)) / 2, 0, 1.15 - .07 * (1 - cos(pi * k / 12)) / 2] for k in range(13)]; W.run("path", nodes=["DoubleCone"], pts=pts + pts[-2::-1], time=[k * .32 for k in range(25)], name="cone"); label(m, "IT ROLLS UPHILL", 0, -1.1, 0, "-y", 1.3, "Its middle goes down")
    with W.place(24.6, 16.2, F):
        person(W, "Floating_Clerk", (0, 0, 0), 190, SIT, "idle", ["I am sitting on a chair. Where it is, is my own affair.", "The secret is paperwork."], "Mr. Loft, who floats", solid=False, Shirt=6, Outer=2, OuterColor=INDIGO, Coat="fff4da", Cut=15, Specs=1); m = W.pen(B); m.cyl(0, 0, 0, .1, 1.1, VIOLET, 24); m.ring(0, 0, .1, 1.05, .04, "g:c9a4ff", n=24); W.hard(0, 0, 0, 1.6, 1.6, .4)
        goal(W, "toggle", (0, -1.6, 1.2), "Pass a hoop under the clerk", "Levitation", off="Let the clerk down", hover=["Floating_Clerk", 1.1], sound="whoosh", words="No wires. The hoop goes right round. He asks whether you would mind stamping a form.", reach=1.9)
    guest(W, "Up_1", (28.6, -6.0, F), 60, STAND, "idle"); guest(W, "Up_2", (30.4, 12.6, F), -60, HOLD, "idle", hold=clipboard)


def grounds():
    g = W.pen("Ground", flat=True)
    flat(g, rect(-80, 80, -90, 60), [(rect(-36.2, 36.2, -30.2, 20.2), None), (rect(-5, 5, -74, -30), "dccfae"), (ngon(0, -50, 11, 36), "dccfae"), (rect(36.2, 44, 1, 7), "dccfae"), (rect(-80, 80, -84, -74), COAL)], LAWN); W.hard(0, -15, -.5, 160, 150, .5)
    for x, y, a, b in ((-56, -14, .4, 124), (56, -14, .4, 124), (0, 40, 112, .4), (0, -74, 112, .4)): W.hard(x, y, 0, a, b, 5)
    m = W.pen(G)
    for s in (-1, 1):
        hedge(W, G, *sorted((s * 8, s * 55)), -72.6, -71.6); hedge(W, G, *sorted((s * 54, s * 55)), -71, 39); lamppost(W, G, s * 6.4, -44); lamppost(W, G, s * 6.4, -64); bench(W, G, s * 8.6, -50, 0, -90 * s)
        for k in range(4):
            x, y = s * (17 + k * 9.5), -56 + 8 * (k % 2)
            if (k + s) % 3 == 0:                            # a few trees planted the wrong way up
                with warp(lambda p: Vector((p.x, p.y, 5.8 - p.z)), G): tree(W, G, x, y, 0, 5.4, k)
                m.cyl(x, y, 0, .5, .5, CREAM, 12)
            else: tree(W, G, x, y, 0, 5.4 + k % 2, k)
        for k in range(5): flowers(m, s * (11 + k * 5.4), -32, 0, .8, 12)
        for k in range(3): tree(W, G, s * 47, -14 + k * 20, 0, 6, k)
    hedge(W, G, -55, 55, 38.6, 39.6)
    # the sculpture: a ring of blocks that each rest on the next
    m.cyl(0, -50, 0, .45, 3.2, VIOLET, 28); m.cyl(0, -50, .45, .52, 3.3, GOLD, 28); W.hard(0, -50, 0, 5, 5, .8); q = W.pen(G)
    for k in range(18):
        a = k * tau / 18; q.cbox(0, 0, 0, .9, .9, .9, (CREAM, "c85f9a", MINT)[k % 3], .05); c, s2 = cos(a), sin(a)
        n = cube_verts; q.verts[-n:] = [(v[0] * cos(a / 2) - v[2] * sin(a / 2) + 2.1 * c, v[1] * 1.0 - 50 + .3 * sin(2 * a), v[0] * sin(a / 2) + v[2] * cos(a / 2) + 3.2 + 2.1 * s2) for v in q.verts[-n:]]
    board(m, "OPEN UNTIL EARLIER", -9.4, -40, 2.4, 4, .6, VIOLET, GOLD); [(m.rod((-9.4 + s * 1.6, -39.9, 0), (-9.4 + s * 1.6, -39.9, 2.2), .06, INK, 7), W.hard(-9.4 + s * 1.6, -39.9, 0, .15, .15, 2.4)) for s in (-1, 1)]
    for k, (x, y, a) in enumerate(((-3, -42, 10), (3.4, -56, -20), (-6.4, -52, -60), (2.6, -38.6, 5))): guest(W, f"Garden_{k}", (x, y, 0), a, (STAND, WAVE)[k == 2], ("idle", "wave")[k == 2], scale=(1, .8)[k % 2])
    person(W, "Doorman_Pim", (3.0, -35.6, 0), 170, WAVE, "wave", ["Entrance and exit are the same door, seen from different sides.", "The third column is resting."], "Pim, doorman", Shirt=8, Coat="5b3f86", Trim="eba952", Hat=6, HatColor=VIOLET, Skin="ad6849"); W.room("Museum garden", -55, 55, -74, -30, -1, 8)


_t = Pen(); _t.cbox(0, 0, 0, .9, .9, .9, RED, .05); cube_verts = len(_t.verts)


def main():
    shell(); hall(); illusions(); tea(); ames(); parlour(); triangle(); penrose(); turning(); leaning(); vortex(); objects(); upward(); grounds()
    W.lay["info"].update(title="Museum of Impossible Things", spawn=[0, -68, .1], turn=0.0, goal="Impossible things", goals=GOALS, intro="Believe all %d impossible things. Before breakfast, if you can." % len(GOALS), goal_done="You believe them all. The museum believes in you, with reservations.",
                         airy=["FarSide"],
                         walks=[["into the hall", [0, -35.5, .2], 0, 3.0, 1, -28.5, 1], ["up the endless stair", [-2.4, 14 - 2.9, .3], -90, 1.6, 2, .8, 1], ["across the vortex bridge", [14.5, -8.4, .3], 0, 4.0, 1, -1, 1], ["up to the turning room", [-28.5, -5.8, .3], 0, 3.0, 2, 1.3, 1]],
                         shots=[["front", [-13, -62, 3], [0, -30, 6.4], []], ["hall", [2.4, -28.6, 2.2], [-2, -14, 2.8], []], ["triangle", [0, -10.2, 1.76], [0, 2.6, 4.6], []], ["triangle_side", [-6.6, -7, 2.4], [0, 2.6, 4.4], []], ["ames", [14.5, -26.45, 1.86], [14.5, -20, 1.9], []], ["gallery", [-12.4, -27.6, 2.2], [-20.8, -17.6, 2.0], ["Lay a ruler on the slopes"]], ["turning", [1.9, 0, 0], [0, 0, 0], ["Turn the house over"]], ["stair", [2.9, 12.2, 2.9 + .16], [2.6, 17, 3.6], []], ["vortex", [14.5, -4.2, 2.8], [14.5, 10, 2.9], []], ["leaning", [-19.6, -10.6, 2.0], [-11, -1, 1.4], []], ["objects", [-9.4, 4.0, 2.4], [-16, 17, 1.4], ["Look in the box"]], ["upward", [22.4, -10.8, 2.6], [30, 0, 1.6], []], ["ballroom", [28.5 + AWAY + 1.45, 4.6, 2.2], [28.5 + AWAY, -14, 3.0], []], ["mice", [33.0, -21.6, .42], [35.0, -20.4, .3], []], ["sideboard", [29.6, -23.2, 1.5], [33.4, -21.2, .7], []]])
    print(len(GOALS), "goals")
    W.finish()
    W.shots([
        ("impossible_front", (-25, -71, 11), (2, -25, 5.5), 28, []),
        ("impossible_cutaway", (0, -62, 66), (0, -4, 0), 28, [R]),
        ("the_triangle", (0, -10.2, F + 1.6), (0, 2.6, F + 4.5), 24, []),
        ("the_triangle_undone", (-6.6, -6, 3.0), (0, 2.6, 4.4), 20, []),
        ("honest_room", (14.5, -26.4, F + 1.7), (14.5, -20, F + 1.78), 22, []),
        ("honest_room_from_behind", (20.4, -25.2, 3.4), (12, -16, 1.6), 16, []),
        ("illusion_gallery", (-10, -28.6, 3.2), (-18.4, -17, 1.8), 17, []),
        ("shrinking_parlour", (22.4, -28.8, 3.0), (31.4, -18, 1.0), 17, []),
        ("in_the_sideboard", (33.1, -21.6, F + .42), (35.4, -20.6, F + .24), 16, []),
        ("turning_room", (-34.6, -8.6, 4.4), (-27.6, 2.6, 3.0), 18, []),
        ("vortex_tunnel", (14.5, -4.6, 2.9), (14.5, 10, 3.0), 18, []),
        ("uncertain_objects", (-9.2, 3.4, 3.2), (-16, 17, 1.2), 17, []),
        ("things_that_go_up", (22.2, -11, 3.4), (30.6, 4, 1.4), 17, []),
        ("inside_the_cupboard", (28.5 + AWAY - 10, 3.4, 4.4), (28.5 + AWAY + 2, -16, 2.6), 18, []),
        ("upside_down_tea", (-22.6, -28.8, 2.4), (-31, -17, 2.6), 16, []),
        ("impossible_hall", (6.6, -28.6, 2.6), (-3.6, -15, 2.6), 16, []),
    ])


main()
