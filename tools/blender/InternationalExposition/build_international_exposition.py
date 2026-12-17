"""Avalon International Exposition: eight national pavilions round a globe tower.

Each pavilion has its own architecture, a hall, a working kitchen, a gallery, a dish to taste, a show on its
forecourt and an invention to try. Controls are listed in InternationalExposition.layout.json, which
StoryAttractions/demo reads.
Run: blender --background --factory-startup --python-exit-code 1 --python build_international_exposition.py [-- none | view names]
"""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from story_props import *

W = World("InternationalExposition", Path(__file__).resolve().parent)
G = "Grounds"
F, H = .3, 4.6                                             # pavilion floor and ceiling
TILE, STRAW, PINK, SUN, SKY, LIME = "b5573a", "c9a25a", "d8577f", "e8834a", "3f86a8", "8fb04a"
win = lambda at, w=1.8, z0=1.2, z1=3.2: dict(at=at, w=w, z0=z0, z1=z1, kind="win")


# ---------------------------------------------------------------- shared pavilion plan
def hall(c, out, inn, dado, floor, accent, trim=CREAM, mull=TEAK, door=3.0, quoin=True, wins=True, keys=True, back=True):
    """16 x 13 m: public hall in front, kitchen at the back left, gallery at the back right."""
    m, roof = W.pen(c), c + "_Roof"
    m.slabs(-8.6, 8.6, -7.1, 7.1, 0, F - .06, STONE)
    kw = dict(z=F, h=H, out=out, inn=inn, dado=dado, trim=trim, mull=mull, keys=keys)
    front = [dict(at=8, w=door, z0=0, z1=3.5, kind="arch")] + ([win(2.6, 2.2), win(13.4, 2.2)] if wins else [])
    wall(W, c, (-8, -6.5), (8, -6.5), holes=front, **kw)
    wall(W, c, (8, -6.5), (8, 6.5), holes=[win(3), win(6.4), win(11)] if wins else [win(4.5)], **kw)
    wall(W, c, (8, 6.5), (-8, 6.5), holes=[win(3.9, 2.6)] if back else [win(11.2, 2.2, 1.4, 3.2)], **kw)
    wall(W, c, (-8, 6.5), (-8, -6.5), holes=[win(9.6), win(6.2)] if wins else [win(8.5)], **kw)
    kw["out"] = inn
    wall(W, c, (-8, 2.5), (8, 2.5), both=True, holes=[dict(at=6.7, w=1.1, z1=2.4, kind="door", name=c + "KitchenDoor", label="kitchen"), dict(at=12.9, w=3.0, z1=3.2, kind="arch")], **kw)
    wall(W, c, (1.6, 2.5), (1.6, 6.5), both=True, **kw)
    if floor[0] == "planks":
        planks(W, c, -8, 8, -6.5, 2.5, F, floor[1])
        planks(W, c, 1.6, 8, 2.5, 6.5, F, floor[1])
    else:
        tiles(W, c, -8, 8, -6.5, 2.5, F, floor[1], floor[2], floor[3])
        tiles(W, c, 1.6, 8, 2.5, 6.5, F, floor[1], floor[2], floor[3])
    tiles(W, c, -8, 1.6, 2.5, 6.5, F, CREAM, accent, .7)
    ceiling(W, roof, -8, 8, -6.5, 6.5, F + H, 2.0)
    for x, y in ((-4.4, -2.6), (3.6, -2.6)):
        pendant(W, roof, x, y, F + H, 1.5, 1.5, 9, accent)
    brass_lamp(W, roof, -3.2, 4.5, F + H, 1.2, 8); brass_lamp(W, roof, 4.8, 4.5, F + H, 1.3, 8)
    stairs(W, c, 0, -8.6, 0, F, 1.4, door + 1.4, rails=(0, 0), c=STONE, side=STONE)
    if quoin:
        quoins(W, c, [(x, y) for x in (-8, 8) for y in (-6.5, 6.5)], F, F + H, trim, tint(out, .85) if out[1] != ":" else trim)
    W.room(f"{c} pavilion", -8, 8, -6.5, 2.5, 0, 5); W.room(f"{c} kitchen", -8, 1.6, 2.5, 6.5, 0, 5); W.room(f"{c} gallery", 1.6, 8, 2.5, 6.5, 0, 5)
    W.room(f"{c} forecourt", -13, 13, -15, -6.5, -1, 5)
    # cuisine counter, tables, kitchen and passport desk
    counter(W, c, -4.5, .6, F, 0, 4.4, .7, accent, stool=accent)
    kitchen(W, c, -3.4, 6.1, F, 0, 6.4, accent, cups=False, name=c + "Kitchen"); fridge(W, c, .9, 5.9, F, 0, c + "Fridge")
    for x, y in ((-6.2, -3.0), (-3.0, -4.4)):
        round_table(W, c, x, y, F, 0, .55, TEAK)
        for a in (20, 200):
            chair(W, c, x + .95 * cos(radians(a)), y + .95 * sin(radians(a)), F, a - 90, accent)
    table(W, c, .95, 1.9, F, 0, 1.5, .6, TEAK, NAVY, .95)
    board(m, "PASSPORT STAMP", .95, 2.2, F + 2.0, 1.7, .36)
    m.cbox(.6, 1.85, F + 1.04, .34, .26, .04, NAVY, .01); m.cyl(1.2, 1.85, F + 1.0, F + 1.06, .1, RED, 14); m.cyl(1.2, 1.85, F + 1.06, F + 1.24, .035, TEAK, 8); m.ball(1.2, 1.85, F + 1.27, .055, TEAK, 8, 5)
    W.thing("stamp", (.95, 1.2, F + 1.1), f"Stamp your passport: {c}", country=c, tick=c, reach=1.8, sound="stamp")
    W.lay["info"].setdefault("goals", []).append(c)


def food(c, cook, title, lines, items, look, dishes):
    """The cook behind the counter, with plates of the real dishes on it."""
    m = W.pen(c)
    for k, dish in enumerate(dishes):
        x = -6.2 + k * .85
        m.cyl(x, .5, F + 1.18, F + 1.2, .2, CREAM, 14)
        with W.place(x, .5, F + 1.2):
            dish(W.pen(c))
    W.thing("taste", (-4.5, -.2, F + 1.2), "Taste something", items=items, country=c, visit="taste", reach=2.2)
    person(W, cook, (-4.5, 1.45, F), 180, SERVE, "cook", lines, title, **look)


def stage(c, col, x=10.4, y=-10.2, r=2.3):
    m = W.pen(c)
    m.cyl(x, y, 0, .4, r, col, 28); m.cyl(x, y, .4, .46, r + .05, TEAK, 28)
    W.hard(x, y, 0, r * 1.4, r * 1.4, .46); W.hard(x, y, 0, r * 1.4, r * 1.4, .46, 45)
    return x, y, .46


def show(c, st, text, nodes, inst, notes, words, beat=.28):
    W.thing("show", (st[0], st[1] - 2.4, 1.2), text, off="Thank the players", nodes=nodes, inst=inst, notes=notes, beat=beat, words=words, country=c, visit="show", reach=3.0)


def invention(c, kind, at, text, **kw):
    return W.thing(kind, at, text, country=c, visit="invention", **kw)


def sign(c, words, x, y, z, wd, col, ink=GOLD, h=.9):
    board(W.pen(c), words, x, y, z, wd, h, col, ink)


def visitors(c, seed):
    guest(W, f"{c}_Guest1", (-6.2 + .95 * cos(radians(20)), -3.0 + .95 * sin(radians(20)), F), 110, SIT, "idle")
    guest(W, f"{c}_Guest2", (9.0 - seed % 3, -13.9, 0), -20 + 9 * (seed % 4), STAND, "clap")


def arch(m, a, b, y0, y1, z, top, c, trim=CREAM):
    """Wall panel from a to b with a round-headed opening springing at z."""
    n, cx, hw = 14, (a + b) / 2, (b - a) / 2
    lo = [(cx - hw * .9 * cos(k * pi / n), z + (top - z) * .82 * sin(k * pi / n)) for k in range(n + 1)]
    for y in (y0, y1):
        m.surface([[(p, y, q), (cx - hw * cos(k * pi / n), y, top)] for k, (p, q) in enumerate(lo)], c, closed=False, caps=False)
    m.surface([[(p, y0, q), (p, y1, q)] for p, q in lo], trim, closed=False, caps=False)


def frieze(c, cols, kind):
    """National pattern band round the public hall, and a wall panel over the tables."""
    m = W.pen(c)
    runs = [((-7.83, -6.33), (7.83, -6.33), "y", 1), ((-7.83, 2.33), (7.83, 2.33), "y", -1), ((-7.83, -6.33), (-7.83, 2.33), "x", 1), ((7.83, -6.33), (7.83, 2.33), "x", -1)]
    z = F + 3.98
    for (x0, y0), (x1, y1), ax, s in runs:
        L = max(x1 - x0, y1 - y0)
        flatbox = lambda u, zz, w2, h2, col, d=.03: m.box(*((x0 + u, y0 + s * d / 2) if ax == "y" else (x0 + s * d / 2, y0 + u)), zz, *((w2, d) if ax == "y" else (d, w2)), h2, col)
        flatbox(L / 2, z, L, .52, cols[0]); flatbox(L / 2, z + .28, L, .06, cols[1], .06); flatbox(L / 2, z - .28, L, .06, cols[1], .06)
        n = int(L / .56)
        for k in range(n):
            u = (k + .5) * L / n
            col = cols[1 + k % (len(cols) - 1)]
            at = lambda du, dz, d=.05: (x0 + u + du, y0 + s * d, z + dz) if ax == "y" else (x0 + s * d, y0 + u + du, z + dz)
            if kind == "disc": m.disc(*at(0, 0), .17, .04, col, axis=ax, n=12)
            elif kind == "diamond": m.quad([at(-.22, 0), at(0, -.2), at(.22, 0), at(0, .2)], col)
            elif kind == "step": [flatbox(u, z - .16 + j * .11, .46 - j * .14, .1, col, .05) for j in range(3)]
            elif kind == "wave": m.strand([at(-.28 + j * .07, .13 * sin(j * pi / 4 * 1.0), .05) + (.03,) for j in range(9)], col, 4)
            elif kind == "lotus":
                for j in (-1, 0, 1): m.quad([at(j * .04, -.2), at(j * .13 - .05, .05), at(j * .16, .2), at(j * .13 + .05, .05)], col)
            elif kind == "check": [flatbox(u - .14 + (j % 2) * .28, z - .12 + (j // 2) * .24, .27, .23, cols[1 + (k + j + j // 2) % (len(cols) - 1)], .05) for j in range(4)]
    for k in range(3):                                     # hangings between the west windows and the corner
        x = -7.0 + k * 1.1
        m.box(x + .1, 2.31, F + 2.45, .8, .05, 1.5, cols[k % len(cols)]); m.box(x + .1, 2.27, F + 2.45, .56, .03, 1.2, cols[(k + 1) % len(cols)]); m.disc(x + .1, 2.25, F + 2.45, .2, .03, cols[(k + 2) % len(cols)], n=10); m.rod((x - .35, 2.28, F + 3.22), (x + .55, 2.28, F + 3.22), .025, TEAK, 6)


# dishes are small and drawn at the origin
def heap(c, n=9, r=.12, s=.05):
    def draw(m):
        for k in range(n):
            a = k * 2.4
            q = r * ((k + .5) / n) ** .5
            m.ball(q * cos(a), q * sin(a), s * (1.6 - k / n), s, c[k % len(c)] if isinstance(c, list) else c, 7, 4)
    return draw


def bowl(c, fill, top=None):
    def draw(m):
        m.spin(0, 0, 0, [(0, .07), (.05, .14), (.1, .17), (.1, .15), (.075, .145)], c, 14)
        m.cyl(0, 0, .07, .085, .145, fill, 14)
        if top:
            for k in range(5):
                m.box(.07 * cos(k * 1.3), .07 * sin(k * 1.3), .1, .06, .05, .03, top[k % len(top)], tilt_z=k)
    return draw


def rounds(c, n=3, r=.08, h=.04):
    def draw(m):
        for k in range(n):
            m.cyl(.07 * cos(k * 2.1), .07 * sin(k * 2.1), .01 + k * .02, .01 + k * .02 + h, r, c if isinstance(c, str) else c[k % len(c)], 12)
    return draw


def stringed(c, body=1.0, neck=.62, bowl_back=False):
    """Guitar, oud or sitar held across the chest by the right forearm."""
    def extra(b):
        b.oval(.1, .27, .16, .17 * body, .07, .14 * body, c, n=14, m=8); b.oval(-.05, .27, .2, .13 * body, .065, .11 * body, c, n=14, m=8)
        b.rod((-.1, .28, .22), (-.1 - neck * .9, .25, .22 + neck * .42), .024, CLAY, 6); b.box(-.1 - neck * .95, .25, .22 + neck * .46, .12, .03, .07, INK, tilt_y=.4)
        b.disc(.02, .34, .19, .045, .01, INK, n=12)
        for k in range(3):
            b.rod((.16, .345, .13 + k * .015), (-.1 - neck * .85, .285, .22 + neck * .4 + k * .01), .003, CREAM, 3)
    return extra


STRUM = dict(STAND, arm=(48, 22), fore=(60, 88))


# ---------------------------------------------------------------- pavilions
def japan():
    c = "Japan"; m, r = W.pen(c), W.pen("Japan_Roof")
    hall(c, "efe6d2", "f2ead6", "6b4a36", ("planks", SAND), RED, trim="5a3a2c", mull="5a3a2c", quoin=False, keys=False)
    for x in (-8, -5.2, -2.2, 2.2, 5.2, 8):
        m.box(x, -6.72, F + H / 2, .26, .16, H, "5a3a2c")
    for z in (F + 3.9, F + .9):
        m.box(-5.1, -6.7, z, 5.8, .1, .16, "5a3a2c"); m.box(5.1, -6.7, z, 5.8, .1, .16, "5a3a2c")
    # two-tier roof with lifted eaves
    for z0, a, b, rise, top in ((F + H + .1, 10.2, 8.7, 1.5, .55), (F + H + 2.0, 6.6, 5.1, 2.4, .12)):
        rows = []
        for k in range(7):
            t = k / 6
            s = 1 - (1 - top) * t
            z = z0 + rise * t ** 1.7
            rows.append([(a * s * x, b * s * y, z + (.5 * (1 - t) ** 2 if abs(x) == 1 and abs(y) == 1 else 0)) for x, y in ((-1, -1), (-.5, -1), (0, -1), (.5, -1), (1, -1), (1, 0), (1, 1), (.5, 1), (0, 1), (-.5, 1), (-1, 1), (-1, 0))])
        r.surface(rows, SLATE); r.slabs(-a * .96, a * .96, -b * .96, b * .96, z0 - .14, z0 + .06, "5a3a2c")
    r.slabs(-5.4, 5.4, -4.2, 4.2, F + H + 1.3, F + H + 2.1, "efe6d2"); r.box(0, 0, F + H + 4.45, 2.4, .5, .4, INK)
    for s in (-1, 1):
        r.strand([(s * 1.2, 0, F + H + 4.5, .14), (s * 1.6, 0, F + H + 4.75, .1), (s * 1.7, 0, F + H + 5.1, .04)], GOLD, 7)
    sign(c, "JAPAN", 0, -6.95, F + 4.05, 3.4, RED, CREAM)
    for x in (-6.4, -3.8, 3.8, 6.4):                       # paper lanterns
        m.spin(x, -8.0, F + 2.6, [(0, .16), (.12, .26), (.4, .26), (.52, .16)], "g:ffd9a0", 12); m.cyl(x, -8.0, F + 3.12, F + 3.2, .15, INK, 12); m.rod((x, -8, F + 3.2), (x, -8, F + 4.5), .01, INK, 4)
    m.slabs(-13, -9, -14, -8, 0, .12, "e9e2d0")             # raked garden
    for k in range(9):
        m.slabs(-12.8, -9.2, -13.7 + k * .68, -13.64 + k * .68, .12, .14, "cfc6b0")
    for x, y, s in ((-12, -12.4, .8), (-10.6, -10, .6), (-11.5, -9.2, .45)):
        m.oval(x, y, .2, s, s * .7, s * .8, SLATE, n=8, m=5)
    tree(W, G, -11.4, -5.2, 0, 4.6, 3, ("c84936", "d8674a", "b03a34")); W.hard(-11, -11, 0, 4, 6, .3)
    frieze(c, (NAVY, CREAM, RED), "wave")
    food(c, "Haru", "Haru, ramen cook", ["Slurp. It is polite, and it cools the noodle.", "Instant noodles were invented in a shed in Ikeda in 1958. Best shed in the world."], ["shoyu ramen with a soft egg", "onigiri with pickled plum", "takoyaki, hot enough to teach patience", "matcha mochi"],
         dict(Shirt=4, Coat=NAVY, apron=WHITE, Cut=1, Hair="241f28", Skin="ffc99c", Leg=1, Trim=CREAM), [bowl(RED, "c98a4a", [CREAM, LEAF, "e8834a"]), rounds([WHITE, WHITE, WHITE], 3, .07, .07), heap("b8743a", 6, .11, .055), rounds([LIME, PINK, WHITE], 3, .06, .06)])
    st = stage(c, RED)
    m.oval(st[0], st[1] + .6, 1.75, .55, .75, .75, "8a3b2c", n=18, m=10); m.disc(st[0], st[1] - .12, 1.75, .6, .08, CREAM, n=20)
    for s in (-1, 1):
        m.rod((st[0] + s * .6, st[1] + .2, .46), (st[0] + s * .2, st[1] + .9, 1.2), .06, "5a3a2c", 6); m.rod((st[0] + s * .6, st[1] + .9, .46), (st[0] + s * .2, st[1] + .2, 1.2), .06, "5a3a2c", 6)
    W.hard(st[0], st[1] + .6, .46, 1.2, 1.3, 1.9)
    person(W, "Ren", (st[0] + .2, st[1] - .95, .46), 0, PLAY, "drum", ["The drum is older than the stage, the pavilion and both our grandmothers."], "Ren, taiko player", hold=beater, Shirt=4, Coat=NAVY, Trim=RED, Leg=1, Pants=INK, Cut=14, Hair="241f28", Skin="f2b98f")
    show(c, st, "Ask for the great drum", ["Ren"], "drum", [40, 0, 40, 40, 45, 0, 40, 0, 40, 40, 40, 45, 0, 45, 40, 0], "You feel the first beat in your ribs.", .22)
    # Shinkansen on a shelf loop
    m.cbox(4.9, -2.6, F + .45, 4.6, 2.6, .9, TEAK, .04); m.slabs(2.7, 7.1, -3.8, -1.4, F + .9, F + .93, LAWN); W.hard(4.9, -2.6, F, 4.6, 2.6, 1.0)
    m.lathe([(F + .93, .6, .5, -2.6, 5.0), (F + 1.35, .25, .2, -2.6, 5.0), (F + 1.55, .04, .04, -2.6, 5.0)], "6f8fb0", 12); m.lathe([(F + 1.36, .252, .205, -2.6, 5.0), (F + 1.555, .045, .045, -2.6, 5.0)], WHITE, 12)
    loop = [Vector((4.9 + 1.9 * cos(a), -2.6 + .95 * sin(a), F + 1.0)) for a in (k * tau / 40 for k in range(41))]
    for p, q in zip(loop, loop[1:]):
        m.rod(p - Vector((0, 0, .03)), q - Vector((0, 0, .03)), .03, STEEL, 4)
    cars = []
    for k in range(4):
        b = Pen(); b.cbox(0, 0, .08, .14, .42, .16, WHITE, .03); b.box(0, 0, .09, .146, .42, .05, SKY)
        if k == 0: b.ball(0, .2, .07, .075, WHITE, 10, 6)
        W.node(f"Bullet_{k}", b, loop[38 - k * 2]); cars.append(f"Bullet_{k}")
    T = [0.0]
    for p, q in zip(loop, loop[1:]): T.append(T[-1] + (q - p).length / 2.4)
    W.run("path", nodes=cars, pts=[list(p) for p in loop], time=T, name="bullet", face=True, gap=.185, rate=0.0)
    invention(c, "toggle", (4.9, -4.2, F + 1.1), "Run the 1964 bullet train", off="Bring it to the platform", go=["bullet"], sound="whoosh", reach=2.2, words="Tokyo to Osaka, 1 October 1964: the first high speed railway.")
    label(m, "SHINKANSEN", 2.2, -4.4, F, "-y", 1.1, "First high speed line, 1964")
    # tea room
    for i in range(3):
        m.slabs(2.3 + i * 1.8, 4.0 + i * 1.8, 3.0, 6.2, F, F + .1, "b9b46e"); m.slabs(2.3 + i * 1.8, 2.36 + i * 1.8, 3.0, 6.2, F + .1, F + .105, NAVY)
    table(W, c, 4.8, 4.7, F + .1, 0, 1.3, .8, "5a3a2c", "5a3a2c", .34); m.spin(4.6, 4.7, F + .48, [(0, .07), (.08, .1), (.14, .05)], SLATE, 10)
    for k in (-1, 1):
        m.cyl(4.8 + k * .32, 4.5, F + .48, F + .55, .05, TEAL, 10); m.cbox(4.8 + k * 1.1, 4.7, F + .16, .55, .55, .1, NAVY, .03)
    picture(W, c, 2.9, 6.28, F + 2.2, 0, .8, 1.6, 2, "5a3a2c")
    W.thing("say", (4.8, 4.0, F + .8), "Take tea", words=["Turn the bowl twice. Drink. Say nothing for a moment. That is most of it."], sound="chime")


def mexico():
    c = "Mexico"; m, r = W.pen(c), W.pen("Mexico_Roof")
    hall(c, PINK, "f4d9a8", TEAL, ("tiles", TILE, "c9694a", .6), SUN, trim=CREAM, back=False)
    r.slabs(-8.2, 8.2, -6.7, 6.7, F + H + .1, F + H + .3, TILE)
    for k, (wd, z) in enumerate(((16.6, .9), (11, .9), (6.4, .9), (3.2, .8))):  # stepped parapet
        z0 = F + H + sum((.9, .9, .9, .8)[:k])
        r.box(0, -6.5, z0 + z / 2, wd, .6, z, (PINK, SUN, AMBER, TEAL)[k]); r.box(0, -6.5, z0 + z, wd + .2, .75, .12, CREAM)
    r.disc(0, -6.85, F + H + 2.25, .62, .1, GOLD, n=20); r.ring(0, -6.88, F + H + 2.25, .78, .05, RED, "y", 20)
    for s in (-1, 1):
        r.box(s * 8.1, 0, F + H + .4, .4, 13, .8, PINK); r.box(s * 8.1, 0, F + H + .85, .55, 13.2, .1, CREAM)
    r.box(0, 6.6, F + H + .4, 16.4, .4, .8, PINK)
    for x in (-6.6, -3.3, 3.3, 6.6):                       # arcade
        column(m, x, -8.6, F - .3, F + 3.3, .24, CREAM); W.hard(x, -8.6, 0, .5, .5, 3)
    for a, b in ((-6.6, -3.3), (3.3, 6.6)):
        arch(m, a, b, -8.75, -8.45, F + 3.2, F + 4.35, SUN)
        m.box((a + b) / 2, -8.6, F + 4.45, b - a + .6, .4, .3, SUN); m.box((a + b) / 2, -7.6, F + 4.5, b - a + .6, 2.1, .14, TILE)
    sign(c, "MEXICO", 0, -6.9, F + 4.05, 3.8, TEAL, CREAM)
    for row in range(3):                                   # papel picado over the forecourt
        y = -9.6 - row * 1.5
        m.rod((-9, y, 6.0), (7.6, y, 6.0), .012, CREAM, 4)
        for k in range(18):
            x = -8.6 + k * .92
            m.box(x, y, 5.74, .74, .012, .48, (PINK, AMBER, TEAL, RED, LIME)[(k + row) % 5])
            m.disc(x, y - .008, 5.76, .11, .006, CREAM, n=8)
    for x in (-9, 7.6):
        for row in range(3):
            m.cyl(x, -9.6 - row * 1.5, 0, 6.05, .05, TEAK, 6)
    for k, (x, y) in enumerate(((-11.6, -8.6), (-10.6, -11.2), (-12.6, -12.2))):
        for q in range(12):                                # agave
            a = q * 2.4
            m.surface([[(x, y, .05), (x + .25 * cos(a + .5), y + .25 * sin(a + .5), .3), (x + (.8 - .04 * q) * cos(a), y + (.8 - .04 * q) * sin(a), .55 + .05 * q), (x + .25 * cos(a - .5), y + .25 * sin(a - .5), .3)]], "5f9a86", caps=True)
    frieze(c, (TEAL, PINK, AMBER, CREAM), "step")
    food(c, "Lupita", "Lupita, taquera", ["Corn first, everything else second. Nine thousand years and nobody has beaten it.", "The green salsa is hot. The red salsa is a decision."], ["a taco al pastor with pineapple", "elote with lime and chile", "mole poblano, 23 ingredients", "a churro with chocolate"],
         dict(Shirt=1, Coat=WHITE, Trim=PINK, apron=TEAL, Cut=6, Hair="302428", Skin="bf7651", Leg=1, Ear=4), [rounds(["e9c46a", "e9c46a", "e9c46a"], 3, .09, .03), heap([AMBER, "f0d06a"], 8, .1, .05), bowl("8a5a3a", "5a3020", [CREAM]), heap("c98a4a", 5, .1, .05)])
    st = stage(c, TEAL)
    names = []
    for k in range(3):
        n = f"Mariachi_{k + 1}"; names.append(n)
        person(W, n, (st[0] - 1.1 + k * 1.1, st[1] + .2 + (k == 1) * .5, .46), 180, STRUM, "strum", ["This one is about love. So is the next one. So are all of them."] if k == 1 else [], "Don Chava, mariachi", Shirt=12, Outer=6, OuterColor=INK, Coat=CREAM, Knit=RED, Trim="eba952", Leg=3, Pants=INK, Cut=(17, 17, 10)[k], Hair="241f28", Skin=("ad6849", "bf7651", "e7a777")[k], beard=1 if k == 0 else 0,
               extra=stringed(("c98a4a", "a8602e", "d9a55a")[k], (1, 1.25, .8)[k]), Ear=(0, 0, 4)[k])
        hat = Pen(); hat.lathe([(.0, .55, .52), (.05, .62, .59), (.03, .3, .28), (.06, .24, .22), (.3, .13, .12)], INK, 20); hat.ring(0, 0, .05, .6, .02, GOLD, n=24)
        W.node(n + "_Charro", hat, (0, 0, .34), parent=n + "_Head")
    show(c, st, "Ask for a song", names, "pluck", [64, 67, 72, 71, 67, 64, 65, 69, 74, 72, 69, 65, 67, 71, 74, 72], "The whole forecourt joins in on the second line.", .2)
    # colour television
    m.cbox(5, -.9, F + .55, 1.9, .8, 1.1, TEAK, .06); m.cbox(5, -.9, F + 1.75, 1.9, .9, 1.3, "8a5a3a", .1); m.box(4.8, -1.36, F + 1.78, 1.3, .03, .95, INK); W.hard(5, -.9, F, 1.9, .9, 2.4)
    for k in range(2): m.disc(5.75, -1.37, F + 2.0 - k * .3, .07, .05, GOLD, n=10)
    for s in (-1, 1): m.rod((5, -.9, F + 2.4), (5 + s * .5, -.9, F + 3.1), .012, STEEL, 4)
    for nm, cols, hide in (("TVGrey", ("g:d9d9d9", "g:b5b5b5", "g:909090", "g:747474", "g:5a5a5a", "g:3f3f3f"), False), ("TVColour", ("g:f2d13c", "g:3cc9d8", "g:58c25a", "g:d858b8", "g:d8463c", "g:3c5fd8"), True)):
        q = Pen()
        for k in range(6): q.box(-.5 + k * .2, 0, .12, .2, .01, .62, cols[k])
        q.ball(0, -.01, -.3, .1, cols[0], 10, 6); q.box(0, 0, -.32, 1.2, .008, .24, cols[2 if hide else 4])
        W.node(nm, q, (4.8, -1.385, F + 1.78), hide=hide)
    invention(c, "toggle", (4.9, -1.8, F + 1.5), "Switch on the colour", off="Back to grey", show=["TVColour"], swap=["TVGrey"], sound="click", reach=2.2, words="Guillermo Gonzalez Camarena patented his colour adapter in 1940, at 23.")
    label(m, "COLOUR TELEVISION", 6.9, -2.4, F, "-y", 1.2, "Gonzalez Camarena, 1940")
    # mural gallery
    for k in range(7):
        a, b = 2.2 + k * .78, 2.2 + (k + 1) * .78
        m.box((a + b) / 2, 6.3, F + 1.9, .78, .05, 2.2, (TEAL, SUN, PINK, AMBER, SKY, RED, LIME)[k])
        m.disc((a + b) / 2, 6.26, F + 2.3, .28, .04, (CREAM, NAVY)[k % 2], n=12); m.cyl((a + b) / 2, 6.26, F + .85, F + 1.9, .1, (NAVY, CREAM)[k % 2], 8)
    table(W, c, 4.8, 4.4, F, 0, 2.2, .9, SUN, TEAL)
    for k in range(5): m.spin(4.0 + k * .4, 4.4, F + .8, [(0, .06), (.08, .12), (.2, .1), (.28, .05), (.32, .07)], (TEAL, PINK, AMBER, "8a3b2c", SKY)[k], 10)
    W.thing("say", (4.8, 3.7, F + 1.2), "Study the mural", words=["A market, a volcano, a radio mast and four generations of one family, all the same size."], sound="chime")


def egypt():
    c = "Egypt"; m, r = W.pen(c), W.pen("Egypt_Roof")
    S1 = "dcc08a"
    hall(c, S1, "ecd9ae", "a8794a", ("tiles", "e3cfa2", "cdb17c", 1.0), SKY, trim="c9a568", mull=GOLD, quoin=False, keys=False)
    for s in (-1, 1):                                      # battered pylons
        x = s * 5.6
        m.surface([[(x + i * a, -7.1 + j * b, z) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for z, a, b in ((0, 3.2, .95), (7.4, 2.6, .5))], S1)
        m.box(x, -7.1, 7.55, 5.6, 1.5, .3, "c9a568"); m.surface([[(x + i * a, -7.1 + j * b, z) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for z, a, b in ((7.7, 2.65, .6), (8.2, 3.0, .95))], S1); W.hard(x, -7.2, 0, 6.2, 1.8, 7)
        for k in range(4):
            z = 1.6 + k * 1.4
            f = .95 - .45 * z / 7.4
            for q in range(5):
                xx = x - 1.8 + q * .9
                (m.ball(xx, -7.1 - f, z, .17, (SKY, RED, GOLD)[(q + k) % 3], 8, 5) if (q + k) % 2 else m.box(xx, -7.1 - f, z, .3, .06, .5, (TEAL, "a8794a")[k % 2]))
            m.box(x, -7.1 - f, z + .62, 4.9, .05, .07, GOLD)
    m.box(0, -7.1, F + 4.4, 5, 1.2, .9, S1); m.surface([[(q, y, z) for q in (-2.6, 2.6)] for y, z in ((-7.75, F + 4.85), (-8.1, F + 5.4), (-7.6, F + 5.4), (-7.0, F + 4.85))], "c9a568")
    m.disc(0, -7.78, F + 4.45, .3, .08, GOLD, n=18)
    for s in (-1, 1): m.surface([[(s * .3, -7.76, F + 4.5), (s * 1.9, -7.76, F + 4.75), (s * 1.8, -7.76, F + 4.5), (s * .35, -7.76, F + 4.3)], [(s * .3, -7.8, F + 4.5), (s * 1.9, -7.8, F + 4.75), (s * 1.8, -7.8, F + 4.5), (s * .35, -7.8, F + 4.3)]], TEAL)
    for x in (-1.9, 1.9):                                  # papyrus columns
        for y in (-9.6, -11.6):
            m.lathe([(0, .5, .5, y, x), (.3, .5, .5, y, x), (.4, .3, .3, y, x), (3.2, .26, .26, y, x), (3.7, .5, .5, y, x), (4.0, .56, .56, y, x)], S1, 12)
            for k in range(3): m.cyl(x, y, 2.5 + k * .22, 2.6 + k * .22, .3, (SKY, RED, GOLD)[k], 12)
            W.hard(x, y, 0, .7, .7, 4)
        m.box(x, -10.6, 4.2, .8, 3.2, .4, "c9a568")
    r.slabs(-8.2, 8.2, -6.6, 6.7, F + H + .1, F + H + .3, "c9a568")
    for s in (-1, 1): r.box(s * 8.1, 0, F + H + .5, .4, 13, .8, S1)
    r.box(0, 6.6, F + H + .5, 16.5, .4, .8, S1)
    sign(c, "EGYPT", 0, -7.75, F + 3.75, 2.6, SKY, GOLD, .66)
    for x, y in ((-11.5, -8), (-12.6, -12.5), (12.4, -6.2)): palm(W, G, x, y, 0, 6, int(x * 3) % 7)
    frieze(c, ("e8cf96", SKY, RED, TEAL), "lotus")
    food(c, "Nadia", "Nadia, koshari cook", ["Rice, lentils, pasta, chickpeas, tomato, crisp onions. It should not work. It feeds a city.", "The vinegar goes on last. Do not argue."], ["koshari with extra crisp onions", "ful medames and warm baladi bread", "molokhia over rice", "basbousa soaked in syrup"],
         dict(Shirt=14, Coat=SKY, Trim="eba952", apron=CREAM, Cut=2, Hair="241f28", Skin="d88e61", Leg=1, skirt=(.6, .05, SKY)), [bowl(CREAM, "c9694a", ["8a5a3a", AMBER]), bowl("8a5a3a", "7a4a2c", [LEAF]), bowl(CREAM, "4f7a3a", [CREAM]), rounds(["d9a14a"] * 3, 3, .07, .05)])
    st = stage(c, SKY)
    m.cbox(st[0], st[1] + .5, .46 + .22, .55, .5, .44, TEAK, .03)
    person(W, "Yusuf", (st[0], st[1] + .45, .46 - .06), 180, dict(SIT, arm=(48, 22), fore=(60, 88)), "strum", ["The oud has no frets. Every note is a small act of faith."], "Yusuf, oud player", Shirt=7, Outer=2, OuterColor=NAVY, Coat=CREAM, Knit=SKY, Leg=1, Pants="4c3d43", Cut=17, Hair="241f28", Skin="ad6849", beard=1, extra=stringed("a8602e", 1.3, .45))
    show(c, st, "Ask for the oud", ["Yusuf"], "pluck", [62, 63, 66, 67, 69, 67, 66, 63, 62, 0, 69, 70, 69, 67, 66, 62], "Quarter tones, a warm evening, nobody in a hurry.", .3)
    # water clock and shadoof
    m.slabs(2.9, 7.2, -4.3, -1.0, F, F + .3, "c9a568"); m.slabs(3.1, 7.0, -4.1, -2.9, F + .3, F + .32, "s:4f9fb0"); m.slabs(3.1, 7.0, -2.3, -1.2, F + .3, F + .5, "7a5a34"); W.hard(5.05, -2.65, F, 4.3, 3.3, .35)
    for k in range(12): m.spin(3.4 + k * .3, -1.75, F + .5, [(0, .03), (.35, .06), (.4, .0)], LEAF, 5)
    for s in (-1, 1): m.rod((5 + s * .25, -2.6, F + .3), (5 + s * .25, -2.6, F + 1.75), .05, CLAY, 6)
    m.rod((4.7, -2.6, F + 1.7), (5.3, -2.6, F + 1.7), .05, CLAY, 6)
    p = Pen(); p.rod((0, -1.9, 0), (0, 1.3, 0), .05, TEAK, 7); p.oval(0, 1.3, -.1, .24, .24, .24, "a8794a", n=10, m=6); p.rod((0, -1.85, 0), (0, -1.85, -1.1), .012, CREAM, 4); p.spin(0, -1.85, -1.4, [(0, .1), (.28, .17), (.28, .14), (.1, .09)], "8a5a3a", 10)
    W.node("Shadoof", p, (5, -2.6, F + 1.75), 12)
    invention(c, "toggle", (3.0, -4.6, F + 1.0), "Work the shadoof", off="Let it rest", rock=[["Shadoof", "x", 17, .28]], sound="water", reach=2.4, words="A counterweight lifts the water. Farmers on the Nile have used it for some 3,500 years.")
    label(m, "SHADOOF", 2.3, -4.9, F, "-y", 1.0, "About 1500 BCE")
    for k in range(5):
        x = 2.5 + k * 1.15
        m.box(x, 6.2, F + .4, 1.05, .5, .8, "c9a568")
        for q in range(6): m.rod((x - .35 + (q % 3) * .3, 5.95, F + .95 + (q // 3) * .18), (x - .35 + (q % 3) * .3, 6.4, F + .95 + (q // 3) * .18), .07, "efe0b4", 8)
    W.hard(4.8, 6.2, F, 5.6, .5, 1.2); plinth(m, 4.8, 4.5, F, .7, .9, "c9a568"); m.lathe([(F + .9, .18, .18, 4.5, 4.8), (F + 1.4, .34, .34, 4.5, 4.8), (F + 1.4, .3, .3, 4.5, 4.8), (F + 1.3, .28, .28, 4.5, 4.8)], "e8dcc0", 18); W.hard(4.8, 4.5, F, .8, .8, 1.4)
    W.thing("say", (4.8, 3.8, F + 1.2), "Read the water clock", words=["Water leaves by one small hole. The marks inside say it is the sixth hour. Your stomach agrees."], sound="water")


def india():
    c = "India"; m, r = W.pen(c), W.pen("India_Roof")
    P = "c9755a"
    hall(c, P, "f6e3c4", "8f3f3a", ("tiles", WHITE, "8f3f3a", .9), AMBER, trim=CREAM, mull=CREAM, back=False)
    r.slabs(-8.7, 8.7, -7.2, 7.2, F + H + .05, F + H + .35, CREAM)
    for x0, x1, y in ((-8.5, 8.5, -7.0), (-8.5, 8.5, 7.0)):
        for k in range(22):
            x = x0 + (k + .5) * (x1 - x0) / 22
            r.surface([[(x + i * .28, y + d, F + H + .35), (x + i * .28, y + d, F + H + .7), (x, y + d, F + H + 1.0)] if i else [(x, y + d, F + H + 1.0)] * 3 for i in (-1, 1) for d in (0,)], P, closed=False, caps=False)
            r.box(x, y, F + H + .5, .5, .16, .32, P)
    def chhatri(x, y, z, s, col=WHITE):
        for k in range(6):
            a = k * tau / 6
            r.cyl(x + .8 * s * cos(a), y + .8 * s * sin(a), z, z + 1.3 * s, .09 * s, P, 8)
        r.cyl(x, y, z, z + .12, 1.05 * s, CREAM, 18); r.cyl(x, y, z + 1.3 * s, z + 1.45 * s, 1.25 * s, CREAM, 18)
        r.lathe([(z + 1.45 * s, .95 * s, .95 * s, y, x), (z + 1.75 * s, 1.08 * s, 1.08 * s, y, x), (z + 2.15 * s, .9 * s, .9 * s, y, x), (z + 2.5 * s, .45 * s, .45 * s, y, x), (z + 2.75 * s, .08 * s, .08 * s, y, x), (z + 3.15 * s, .02, .02, y, x)], col, 18); r.ball(x, y, z + 2.85 * s, .1 * s, GOLD, 8, 6)
    chhatri(0, 0, F + H + .3, 2.3)
    for x in (-7.2, 7.2):
        for y in (-5.7, 5.7): chhatri(x, y, F + H + .3, 1.0, AMBER)
    for s in (-1, 1):                                      # iwan frame and jali screens
        m.box(s * 2.3, -6.95, F + 2.25, 1.0, .7, 4.5, CREAM); W.hard(s * 2.3, -6.95, F, 1.0, .7, 4)
        for k in range(5): m.disc(s * 2.3, -7.33, F + .7 + k * .85, .22, .04, (RED, TEAL)[k % 2], n=8)
        for i in range(4):
            for j in range(5): m.ring(s * 5.4 - .84 + i * .56, -6.78, F + 1.35 + j * .42, .2, .03, CREAM, "y", 8)
    sign(c, "INDIA", 0, -7.0, F + 4.15, 4.0, "8f3f3a", GOLD)
    frieze(c, ("8f3f3a", AMBER, CREAM, TEAL), "disc")
    food(c, "Priya", "Priya, dosa cook", ["A good dosa is longer than your arm and gone in four bites.", "Zero grew up into a number here. Ask your bank balance."], ["a masala dosa, very long", "pani puri, eaten in one go or not at all", "saffron biryani", "a warm gulab jamun"],
         dict(Shirt=1, Coat="e8834a", Trim="eba952", skirt=(.7, .06, "8f3f3a"), sash="8f3f3a", Cut=6, Hair="241f28", Skin="ad6849", Ear=4, Neck=4), [rounds(["d9a14a"] * 2, 2, .13, .03), heap("d9a14a", 7, .11, .05), heap(["eba952", "f2d98a", "c9694a"], 14, .13, .04), heap("8a3b2c", 4, .08, .06)])
    st = stage(c, "8f3f3a")
    m.cbox(st[0], st[1] + .4, .52, 3.2, 1.8, .12, RED, .04)
    flat_sit = dict(SIT, hips=.22, leg=(78, 78), calf=-30)
    for n, dx, kw in (("Arjun", -.75, dict(extra=stringed("a8602e", 1.15, .95), Coat="eba952", Skin="ad6849", beard=1)), ("Meera", .8, dict(Coat=TEAL, Skin="935940", Cut=11, Ear=4))):
        person(W, n, (st[0] + dx, st[1] + .5, .58), 180, dict(flat_sit, **(dict(arm=(48, 22), fore=(60, 88)) if n == "Arjun" else dict(arm=(38, 38), fore=(40, 40)))), "strum" if n == "Arjun" else "drum", ["A raga belongs to an hour of the day. This one belongs to now."] if n == "Arjun" else ["Sixteen beats to the cycle. Meet me on the first."], {"Arjun": "Arjun, sitar", "Meera": "Meera, tabla"}[n], **dict(dict(Shirt=7, Leg=1, Pants=CREAM, Cut=0, Hair="241f28"), **kw))
        W.lay["people"][-1]["pose"] = "floor"
    for k, rr in enumerate((.17, .22)): m.spin(st[0] + .62 + k * .42, st[1] - .12, .58, [(0, rr * .7), (.14, rr), (.28, rr * .85)], (TEAK, STEEL)[k], 12); m.cyl(st[0] + .62 + k * .42, st[1] - .12, .86, .87, rr * .84, CREAM, 12); m.cyl(st[0] + .62 + k * .42, st[1] - .12, .87, .875, rr * .35, INK, 10)
    show(c, st, "Ask for an evening raga", ["Arjun", "Meera"], "pluck", [60, 61, 64, 66, 67, 0, 68, 71, 72, 71, 68, 67, 66, 64, 61, 60], "It starts so slowly you almost miss it, then you cannot leave.", .24)
    # chess, descended from chaturanga
    table(W, c, 4.9, -2.6, F, 0, 1.9, 1.9, "8f3f3a", NAVY, .7); pieces = []
    for i in range(8):
        for j in range(8): m.box(4.9 - .7 + i * .2, -2.6 - .7 + j * .2, F + .76, .2, .2, .02, CREAM if (i + j) % 2 else "8a5a3a")
    for k in range(32):
        i, j = k % 8, (0, 1, 6, 7)[k // 8]
        col = WHITE if j < 2 else NAVY
        p = Pen(); p.cyl(0, 0, 0, .025, .065, col, 10)
        if j in (1, 6): p.lathe([(.02, .045, .045), (.1, .02, .02)], col, 8); p.ball(0, 0, .12, .035, col, 8, 5)
        elif i in (0, 7): p.cbox(0, 0, .1, .08, .12, .12, col, .02); p.ball(0, .05, .15, .035, col, 7, 5)
        elif i in (1, 6): p.strand([(0, -.02, .02, .035), (0, 0, .12, .03), (0, .05, .16, .022)], col, 6)
        elif i in (2, 5): p.cbox(0, 0, .08, .1, .1, .05, col, .01); p.cyl(0, 0, .1, .17, .02, col, 6)
        else: p.lathe([(.02, .05, .05), (.14, .025, .025), (.18, .05, .05)], col, 8); p.ball(0, 0, .21, .025, GOLD, 7, 5)
        n = f"Piece_{k}"; W.node(n, p, (4.2 + i * .2, -3.3 + j * .2, F + .77)); pieces.append(n)
    for a in (0, 180): chair(W, c, 4.9, -2.6 + (1.45 if a == 0 else -1.45), F, a, "8f3f3a")
    moves = [[12, 0, .4], [19, 0, -.4], [6, -.2, .4], [25, .2, -.4], [5, -.6, .6], [26, .6, -.6]]
    invention(c, "chess", (3.6, -2.6, F + 1.1), "Play the next move", nodes=pieces, moves=moves, reach=2.0, sound="click", words="Chaturanga: infantry, cavalry, elephants and chariots, played in India by about the 6th century. The world calls it chess.")
    label(m, "CHATURANGA", 6.9, -4.2, F, "-y", 1.1, "The first chess, 6th century")
    # Jantar Mantar sundial on the forecourt
    m.surface([[(-12.4, -11.6 + d, 0), (-8.8, -11.6 + d, 0), (-8.8, -11.6 + d, 2.1)] for d in (-.3, .3)], P); m.surface([[(-12.5, -11.6 + d, .04), (-8.75, -11.6 + d, 2.2), (-8.75, -11.6 + d, 2.28), (-12.5, -11.6 + d, .12)] for d in (-.34, .34)], CREAM); W.hard(-10, -11.6, 0, 2.6, .6, 2)
    for s in (-1, 1):
        rows = [[(x, -11.6 + s * (.4 + 1.7 * sin(a)), .08 + 1.7 * (1 - cos(a))) for x in (-10.9, -9.9)] for a in (k * pi / 20 for k in range(11))]
        m.surface(rows, CREAM, closed=False, caps=False); m.surface([[(x, y, z - .12) for x, y, z in q] for q in rows], P, closed=False, caps=False)
        for q in rows[::2]: m.rod(Vector(q[0]) + Vector((0, 0, .02)), Vector(q[1]) + Vector((0, 0, .02)), .015, NAVY, 4)
    W.thing("hour", (-12.0, -13.2, 1.0), "Move the hour on", reach=2.4, sound="chime", words="Jaipur's great sundial reads the time to about two seconds.")
    label(m, "JANTAR MANTAR", -12.8, -13.4, 0, "-y", 1.2, "Jaipur, 1734, in miniature")
    # gallery: zero
    m.box(4.8, 6.3, F + 2.1, 4.8, .05, 2.2, NAVY); m.ring(4.8, 6.25, F + 2.2, .7, .12, GOLD, "y", 28); m.text("ZERO", 4.8, 6.26, F + 1.25, .34, CREAM, "-y"); rug(W, c, 4.8, 4.4, F, 0, 4.2, 2.2, "8f3f3a", AMBER, TEAL)
    for k in range(4): case(W, c, 2.5 + k * 1.5, 5.6, F, .8, .6, .6, "8f3f3a"); m.ball(2.5 + k * 1.5, 5.6, F + 1.1, .16, (GOLD, TEAL, RED, "m:c9763f")[k], 10, 7)
    W.thing("say", (4.8, 4.4, F + 1.2), "Think about nothing", words=["Brahmagupta wrote the rules for zero in 628. Nothing has been useful ever since."], sound="chime")


def italy():
    c = "Italy"; m, r = W.pen(c), W.pen("Italy_Roof")
    hall(c, "e3b878", "f3e4c6", "7a4a34", ("tiles", TILE, "cf7a55", .8), OLIVE, trim=CREAM, mull="3f7048")
    hip(W, "Italy_Roof", 0, 0, F + H + .1, 16, 13, 2.2, TILE)
    for k in range(6):                                     # loggia
        x = -7.5 + k * 3
        column(m, x, -9.2, 0, 3.4, .22); W.hard(x, -9.2, 0, .5, .5, 3)
        if k < 5:
            arch(m, x, x + 3, -9.35, -9.05, 3.3, 4.6, "e3b878")
    m.box(0, -9.2, 4.68, 15.8, .5, .2, CREAM); m.surface([[(x, -9.6, 4.75), (x, -6.6, 5.35), (x, -6.6, 5.25), (x, -9.6, 4.65)] for x in (-7.9, 7.9)], TILE)
    sign(c, "ITALY", 0, -9.5, 4.3, 2.6, OLIVE, CREAM, .5)
    t = W.pen("Italy_Tower"); tx, ty = -11, 1.5           # campanile
    t.box(tx, ty, 6.5, 3, 3, 13, "c9855a"); W.hard(tx, ty, 0, 3, 3, 13)
    for z in (3.2, 6.4, 9.6, 13): t.box(tx, ty, z, 3.3, 3.3, .22, CREAM)
    for s in (-1, 1):
        for q in (-1, 1): t.box(tx + s * 1.25, ty + q * 1.25, 14.4, .5, .5, 2.8, "c9855a")
    t.box(tx, ty, 15.9, 3.5, 3.5, .3, CREAM); t.surface([[(tx + i * a, ty + j * a, z) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for z, a in ((16.05, 1.75), (19.2, .05))], TILE)
    b = Pen(); b.lathe([(-.95, .55, .55), (-.85, .5, .5), (-.35, .32, .32), (-.1, .2, .2), (0, .06, .06)], GOLD, 16); W.node("Campanile", b, (tx, ty, 15.6))
    for z in (4.8, 8): t.box(tx, ty - 1.51, z, .7, .06, 1.4, NAVY)
    W.thing("bell", (tx, ty - 2.2, 1.2), "Ring the campanile", node="Campanile", sound="bell", reach=2.4, words="Pigeons everywhere.")
    frieze(c, (CREAM, OLIVE, TILE), "diamond")
    food(c, "Nonna_Rosa", "Nonna Rosa", ["You are too thin. Sit.", "Pineapple? On the pizza? Say it again, slowly, to my face."], ["a Margherita, still singing", "an espresso, standing up", "cacio e pepe", "pistachio gelato"],
         dict(Shirt=7, Coat="953a42", Trim=CREAM, apron=CREAM, skirt=(.68, .08, "4c3d43"), Cut=4, Hair="a8a2a1", Skin="f2b98f", Specs=1), [lambda m: (m.cyl(0, 0, .0, .02, .19, "d9a14a", 18), m.cyl(0, 0, .02, .028, .16, RED, 18), heap([CREAM, CREAM, LEAF], 8, .13, .025)(m)), lambda m: (m.cyl(0, 0, 0, .08, .05, WHITE, 12), m.cyl(0, 0, .07, .082, .045, "4a2a1c", 12)), bowl(WHITE, "efd58a", [INK, "efd58a"]), heap(["a8c97a", CREAM, PINK], 3, .06, .08)])
    m.cbox(-6.0, 5.95, F + 1.22, .8, .46, .5, RED, .04)
    st = stage(c, OLIVE)
    person(W, "Beatrice_Conti", (st[0], st[1] + .2, .46), 180, dict(STAND, arm=(25, 40), fore=(20, 30)), "sing", ["Opera began in Florence, about 1600. Some of those arias are still finishing."], "Beatrice Conti, soprano", Shirt=1, Coat="6d3558", Trim="eba952", skirt=(.7, .22, "6d3558"), Cut=19, Hair="462e27", Skin="ffc99c", Ear=4, Neck=5, gloves=CREAM)
    for s in (-1, 1): m.cyl(st[0] + s * 1.7, st[1] + .9, .46, 2.4, .12, CREAM, 10); flowers(m, st[0] + s * 1.7, st[1] + .9, 2.4, .3, 8)
    show(c, st, "Ask for an aria", ["Beatrice_Conti"], "voice", [69, 0, 72, 74, 76, 0, 0, 74, 72, 71, 72, 0, 69, 0, 0, 0], "The last note goes over the globe and does not come back.", .42)
    # Volta's pile
    table(W, c, 4.9, -2.4, F, 0, 2.4, 1.1, TEAK, NAVY, .9); z = F + .95
    m.cyl(4.2, -2.4, z, z + .06, .22, TEAK, 16)
    for k in range(10): m.cyl(4.2, -2.4, z + .06 + k * .08, z + .09 + k * .08, .14, "m:c9763f", 16); m.cyl(4.2, -2.4, z + .09 + k * .08, z + .11 + k * .08, .14, "m:b9c2c9", 16); m.cyl(4.2, -2.4, z + .11 + k * .08, z + .14 + k * .08, .13, "d9c9a0", 16)
    for q in range(3): m.rod((4.2 + .18 * cos(q * 2.1), -2.4 + .18 * sin(q * 2.1), z), (4.2 + .18 * cos(q * 2.1), -2.4 + .18 * sin(q * 2.1), z + .95), .014, GOLD, 5)
    m.strand([(4.2, -2.4, z + .86, .014), (4.7, -2.4, z + 1.05, .014), (5.5, -2.4, z + .2, .014)], RED, 5); m.strand([(4.4, -2.5, z + .05, .014), (5.0, -2.6, z + .02, .014), (5.5, -2.45, z + .05, .014)], INK, 5)
    m.cyl(5.5, -2.4, z, z + .14, .09, GOLD, 12); m.ball(5.5, -2.4, z + .28, .14, "s:efe6cf", 12, 8); g = Pen(); g.ball(0, 0, 0, .16, "g:ffe08a", 12, 8); W.node("VoltaLamp", g, (5.5, -2.4, z + .28), hide=True); W.light(5.5, -2.6, z + .5, 1.2, 5, node="VoltaLamp")
    invention(c, "toggle", (4.8, -3.3, F + 1.1), "Join the wires", off="Pull the wires apart", show=["VoltaLamp"], sound="zap", reach=2.1, words="Copper, zinc, salt water. Alessandro Volta's pile of 1800 was the first true battery.")
    label(m, "VOLTA'S PILE", 6.9, -3.6, F, "-y", 1.1, "The first battery, 1800")
    piano(W, c, 5.0, 4.7, F, 180); label(m, "THE PIANO", 2.6, 5.4, F, "-y", .9, "Cristofori, about 1700"); picture(W, c, 7.78, 4.6, F + 2.2, -90, 1.6, 1.2, 12)
    for x in (-9.4, 9.0): m.spin(x, -9.6, 0, [(0, .3), (.5, .45), (.6, .45)], TILE, 12); m.lathe([(.55, .1, .1, -9.6, x), (1.2, .55, .55, -9.6, x), (3.8, .28, .28, -9.6, x), (4.6, .02, .02, -9.6, x)], HEDGE, 9)


def brazil():
    c = "Brazil"; m, r = W.pen(c), W.pen("Brazil_Roof")
    hall(c, WHITE, "f4f0e2", "2f8a5a", ("tiles", "f1ece0", "d8d2c4", 1.2), LEAF, trim=WHITE, mull=STEEL, quoin=False, keys=False, back=False)
    for k in range(7):                                     # sculpted white colonnade
        x = -9 + k * 3
        if abs(x) < 1: continue
        m.surface([[(x + s * wd, y, z) for s, y in ((-1, -8.9 - d), (1, -8.9 - d), (1, -8.7), (-1, -8.7))] for z, wd, d in ((0, .08, .05), (.8, .45, .5), (1.6, .62, .62), (3.0, .34, .5), (4.6, .1, .18), (5.0, .1, .1))], WHITE); W.hard(x, -9.1, 0, .7, .6, 3)
    top = []
    for k in range(25):
        x = -10.6 + k * 21.2 / 24
        z = F + H + .7 + .55 * sin(k * pi / 6)
        top.append([(x, -9.6, z), (x, 7.2, z), (x, 7.2, z + .22), (x, -9.6, z + .22)])
    r.surface(top, WHITE); r.slabs(-8.2, 8.2, -6.7, 6.7, F + H + .1, F + H + .5, WHITE)
    sign(c, "BRASIL", 0, -6.9, F + 4.0, 3.6, "2f8a5a", AMBER)
    for j in range(5):                                     # wave pavement of Copacabana
        for k in range(26):
            x = -13 + k * .5
            a = [(x + i * .5, -14.6 + j * 1.2 + .3 * sin((x + i * .5) * 1.5) + d, .012) for i, d in ((0, 0), (1, 0), (1, .6), (0, .6))]
            if a[1][0] <= 7.6: m.quad(a, INK)
    for x, y in ((-11.6, -5.4), (12.6, -5.6)): palm(W, G, x, y, 0, 7, 5)
    frieze(c, ("2f8a5a", AMBER, SKY, WHITE), "wave")
    food(c, "Davi", "Davi, baker", ["Pao de queijo: cassava, cheese, heat, happiness. No wheat anywhere.", "Feijoada is Saturday food. Today we pretend."], ["warm pao de queijo", "acaraje with vatapa", "feijoada with orange slices", "a brigadeiro, then three more"],
         dict(Shirt=2, Coat=AMBER, Trim="2f8a5a", apron="2f8a5a", Cut=13, Hair="241f28", Skin="73432f", Leg=2), [heap("e3b45e", 8, .12, .055), heap("c9743a", 4, .1, .07), bowl(INK, "3a2420", [SUN]), heap("4a2a1c", 7, .11, .04)])
    st = stage(c, AMBER)
    names = []
    for k, (n, t, hd, sk, hr) in enumerate((("Iara", "Iara, dancer", None, "ad6849", 11), ("Caua", "Caua, surdo", beater, "73432f", 0), ("Bia", "Bia, pandeiro", tray, "935940", 13))):
        names.append(n)
        person(W, n, (st[0] - 1.15 + k * 1.15, st[1] + (.1, .6, .2)[k], .46), 180, PLAY if hd else STAND, "drum" if hd else "dance", ["Samba is walking, if walking were a celebration."] if k == 0 else [], t, hold=hd, Shirt=1 if k != 1 else 2, Coat=(AMBER, "2f8a5a", SKY)[k], Trim=("2f8a5a", "eba952", "eba952")[k], skirt=((.4, .2, "2f8a5a") if k == 0 else None), Leg=1, Pants=WHITE, Cut=hr, Hair="241f28", Skin=sk, Ear=(4, 0, 3)[k], Shoe=1)
    m.cyl(st[0], st[1] + .1, .9, 1.45, .36, RED, 18); m.cyl(st[0], st[1] + .1, 1.45, 1.47, .35, WHITE, 18); m.cyl(st[0], st[1] + .1, .46, .9, .05, STEEL, 6)
    show(c, st, "Ask for a samba", names, "samba", [60, 64, 67, 0, 69, 67, 64, 0, 65, 69, 72, 0, 71, 67, 65, 62], "Your feet decide before you do.", .16)
    # 14-bis flying a circuit over the forecourt, and the workshop
    p = Pen(); cloth = "f3ead2"
    for s in (-1, 1):
        for k in range(3):
            a, b = .12 + k * .75, .12 + (k + 1) * .75
            for z0 in (0, .62):
                p.surface([[(s * x, y, z0 + .18 * x + d) for x, y in ((a, -.35), (b, -.35), (b, .35), (a, .35))] for d in (0, .015)], cloth)
            p.surface([[(s * b + d, y, z) for y, z in ((-.35, .18 * b), (.35, .18 * b), (.35, .18 * b + .62), (-.35, .18 * b + .62))] for d in (0, .012)], cloth)
    p.rod((0, -.4, .15), (0, 2.4, .2), .05, TEAK, 6)
    for x0 in (-.4, .4):
        p.surface([[(x0 + d, y, z) for y, z in ((2.2, -.1), (2.8, -.1), (2.8, .5), (2.2, .5))] for d in (0, .012)], cloth)
    for z in (-.1, .5): p.surface([[(x, y, z + d) for x, y in ((-.4, 2.2), (.4, 2.2), (.4, 2.8), (-.4, 2.8))] for d in (0, .012)], cloth)
    p.cbox(0, .35, .1, .34, .5, .3, "c9a25a", .05); p.ball(0, .35, .42, .09, "e7a777", 9, 6); p.cyl(0, .35, .49, .52, .12, "efe6d0", 12)
    for s in (-1, 1): p.ring(s * .35, 0, -.3, .2, .02, INK, "x", 12); p.rod((s * .35, 0, -.3), (s * .2, 0, .1), .02, TEAK, 4)
    prop = Pen(); prop.box(0, 0, 0, 1.0, .03, .1, STEEL)
    W.node("Bis14", p, (-6.4, -10.6, .52)); W.hard(-6.4, -10.2, 0, 1.2, 3.4, 1.2); W.node("Bis14Prop", prop, (0, -.48, .2), parent="Bis14")
    loop = [Vector((-2 + 9 * cos(a), -10.5 + 5.5 * sin(a), 8.6 + .8 * sin(2 * a))) for a in (k * tau / 48 for k in range(49))]
    T = [k * .32 for k in range(49)]
    W.run("path", nodes=["Bis14"], pts=[list(q) for q in loop], time=T, name="bis", face=True, bank=14, rate=0.0)
    table(W, c, 4.9, -2.4, F, 0, 2.6, 1.2, TEAK, NAVY, .9); m.rod((4.9, -2.4, F + .95), (4.9, -2.4, F + 1.25), .03, GOLD, 6); m.box(4.9, -2.4, F + 1.3, 1.8, .4, .02, cloth); m.box(4.9, -2.4, F + 1.58, 1.8, .4, .02, cloth)
    for k in range(5): m.box(4.0 + k * .45, -2.4, F + 1.44, .015, .4, .28, cloth)
    m.rod((4.9, -2.4, F + 1.34), (4.9, -3.2, F + 1.34), .02, TEAK, 5); m.box(4.9, -3.25, F + 1.4, .5, .02, .22, cloth); m.cyl(5.9, -2.5, F + .95, F + 1.1, .14, "efe6d0", 14); m.cyl(5.9, -2.5, F + .95, F + .965, .24, "efe6d0", 14)
    invention(c, "toggle", (4.8, -3.6, F + 1.1), "Fly the 14-bis outside", off="Bring the 14-bis down", go=["bis"], spin=[["Bis14Prop", "z", 22]], sound="propeller", reach=2.1, words="Paris, 23 October 1906: Alberto Santos-Dumont takes off before a crowd. Look up when you step outside.")
    label(m, "14-BIS", 6.9, -3.6, F, "-y", .9, "Santos-Dumont, 1906")
    for k in range(8): m.box(2.4 + k * .7, 6.3, F + 2.0, .62, .05, (1.1, 1.7, 1.3, 2.0, 1.5, 1.9, 1.2, 1.6)[k], (LEAF, "2f8a5a", AMBER, SKY)[k % 4])
    for s in (-1, 1): m.cyl(4.8 + s * 1.4, 4.4, F, F + 1.5, .06, TEAK, 8)
    m.surface([[(3.4 + 2.8 * t, 4.4 + d * (.2 + .35 * sin(pi * t)), F + 1.4 - .75 * sin(pi * t) + (.12 if d else 0)) for d in (-1, 0, 1)] for t in (j / 12 for j in range(13))], SUN, closed=False, caps=False); W.hard(4.8, 4.4, F, 2.4, .7, .6)
    W.thing("seat", (4.8, 4.3, F + .72), "Try the hammock", turn=180.0, reach=1.8); plant(W, c, 7.4, 5.9, F, 1.8, WHITE); plant(W, c, 2.2, 3.1, F, 1.4, WHITE, 2)


def ghana():
    c = "Ghana"; m, r = W.pen(c), W.pen("Ghana_Roof")
    E = "b8693f"
    hall(c, E, "f2dfbc", "5a3020", ("tiles", "a8623f", "94512f", 1.0), AMBER, trim="efe0c0", mull="5a3020", quoin=False, keys=False, back=False)
    r.slabs(-8.6, 8.6, -7.1, 7.1, F + H - .02, F + H + .3, "5a3020")
    rows = []
    for k in range(6):                                     # steep thatch in courses
        t = k / 5
        for lip, dz in (((.16, -.05), (0, 0))[0:2] if k < 5 else ((0, 0),)):
            rows.append([(x * (9.6 - 5.4 * t + lip), y * (8.1 - 7.7 * t + lip), F + H + .3 + 4.4 * t + dz) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    r.surface(rows, STRAW); r.box(0, 0, F + H + 4.75, 8.6, .9, .24, "5a3020")
    def adinkra(x, z, k, s=.42):
        y = -6.74
        if k == 0: m.ring(x, y, z, s, .06, CREAM, "y", 20); m.ring(x, y, z, s * .62, .05, CREAM, "y", 16); m.disc(x, y, z, s * .28, .05, CREAM, n=12)      # Adinkrahene
        elif k == 1:                                                                                                                                         # Nyame Dua
            for a in range(4): m.box(x + s * .55 * cos(a * pi / 2), y, z + s * .55 * sin(a * pi / 2), s * .5, .06, s * .5, CREAM)
            m.disc(x, y, z, s * .3, .05, CREAM, n=10)
        elif k == 2:                                                                                                                                         # Sankofa as a heart of two spirals
            for q in (-1, 1): m.strand([(x + q * s * .04, y, z - s, .05), (x + q * s * .7, y, z - s * .1, .05), (x + q * s * .8, y, z + s * .5, .05), (x + q * s * .4, y, z + s * .75, .05), (x + q * s * .15, y, z + s * .4, .05), (x + q * s * .35, y, z + s * .25, .04)], CREAM, 5)
        else:                                                                                                                                                # Nkyinkyim
            m.strand([(x + (s * .7 if j % 2 else -s * .7), y, z - s + j * s * .4, .055) for j in range(6)], CREAM, 5)
    for k, x in enumerate((-7.1, -2.9, 2.9, 7.1)): adinkra(x, F + 2.4, k); m.box(x, -6.7, F + .7, 1.3, .08, .9, "8f4a2c")
    for s in (-1, 1):
        for j in range(5): m.strand([(s * 5.4 + q * .28, -6.72, F + .35 + .12 * j + (.16 if q % 2 else 0), .025) for q in range(-4, 5)], "efe0c0", 4)
    kente = (AMBER, "2f7a4a", RED, INK)
    for x in (-9.2, 9.2):                                  # kente banners
        m.cyl(x, -8.4, 0, 5.6, .07, "5a3020", 8); W.hard(x, -8.4, 0, .2, .2, 4)
        for i in range(4):
            for j in range(9): m.box(x + (.16 + i * .3) * (1 if x < 0 else -1), -8.4, 5.2 - j * .42, .3, .03, .42, kente[(i * 2 + j + (i * j) % 3) % 4])
    sign(c, "GHANA", 0, -6.95, F + 4.1, 3.6, "2f7a4a", AMBER)
    frieze(c, (INK, AMBER, "2f7a4a", RED), "check")
    food(c, "Efua", "Efua, jollof cook", ["Our jollof wins. I do not need to say against whom.", "Kelewele: ripe plantain, ginger, chilli. You are welcome."], ["smoky jollof rice", "kelewele, still hot", "waakye with shito", "fresh cocoa, straight from the pod"],
         dict(Shirt=1, Coat="eba952", Trim="2f7a4a", apron="2f7a4a", skirt=(.66, .08, RED), Cut=13, Hair="241f28", Skin="73432f", Ear=4, Hat=0), [heap("d9572e", 14, .14, .04), heap("d98a2e", 9, .12, .045), bowl("5a3020", "8a4a3a", [CREAM, RED]), heap("7a4020", 5, .1, .06)])
    st = stage(c, "2f7a4a")
    names = []
    for k, (n, t) in enumerate((("Kwame", "Kwame, master drummer"), ("Adwoa", "Adwoa, dancer"), ("Kofi", "Kofi, drummer"))):
        names.append(n); dr = k != 1
        person(W, n, (st[0] - 1.2 + k * 1.2, st[1] + (.6, 0, .6)[k], .46), 180, PLAY if dr else STAND, "drum" if dr else "dance", ["The talking drum really talks. Right now it says your shoes are nice."] if k == 0 else [], t, Shirt=2 if dr else 1, Coat=(AMBER, RED, "2f7a4a")[k], Trim=INK, sash=(RED, AMBER, AMBER)[k], skirt=None if dr else (.66, .14, "eba952"), Leg=1, Pants="5a3020", Cut=(1, 13, 7)[k], Hair="241f28", Skin=("73432f", "935940", "73432f")[k], Ear=0 if dr else 4)
        if dr: m.spin(st[0] - 1.2 + k * 1.2, st[1] + .08, .46, [(0, .18), (.3, .13), (.75, .25), (.8, .25)], "8a4a2c", 14); m.cyl(st[0] - 1.2 + k * 1.2, st[1] + .08, 1.26, 1.28, .25, CREAM, 14)
    show(c, st, "Ask the drums to speak", names, "drum", [45, 0, 52, 45, 0, 52, 57, 0, 45, 45, 52, 0, 57, 52, 45, 0], "Three rhythms that should fight and instead dance.", .17)
    # strip loom
    lx, ly = 4.9, -2.4
    for x in (-.7, .7):
        for y in (-1.3, 1.3): m.box(lx + x, ly + y, F + .9, .09, .09, 1.8, "5a3020")
        m.box(lx + x, ly, F + 1.8, .09, 2.8, .09, "5a3020"); m.box(lx + x, ly, F + .45, .08, 2.8, .08, "5a3020")
    for y in (-1.3, 1.3): m.box(lx, ly + y, F + 1.8, 1.5, .09, .09, "5a3020"); m.rod((lx - .7, ly + y, F + .95), (lx + .7, ly + y, F + .95), .06, TEAK, 8)
    W.hard(lx, ly, F, 1.6, 2.9, 1.8)
    for k in range(17): m.rod((lx - .24 + k * .03, ly - .2, F + 1.0), (lx - .24 + k * .03, ly + 1.3, F + 1.0), .004, kente[k % 4], 3)
    for j in range(12):
        for i in range(4): m.box(lx - .18 + i * .12, ly - 1.22 + j * .085, F + 1.0, .12, .085, .012, kente[(i + j * 2 + (i * j) % 3) % 4])
    for k, y in enumerate((.15, .38)):
        p = Pen(); p.rod((-.34, 0, .16), (.34, 0, .16), .02, TEAK, 6); p.rod((-.34, 0, -.16), (.34, 0, -.16), .02, TEAK, 6)
        for q in range(16): p.rod((-.28 + q * .037, 0, -.16), (-.28 + q * .037, 0, .16), .004, CREAM, 3)
        p.rod((0, 0, .16), (0, 0, .75), .006, CREAM, 3); W.node(f"Heddle_{k}", p, (lx, ly + y, F + 1.02))
    p = Pen(); p.oval(0, 0, 0, .13, .04, .025, "8a4a2c", n=10, m=5); W.node("Shuttle", p, (lx, ly - .14, F + 1.04))
    invention(c, "toggle", (lx - 1.4, ly - 1.2, F + 1.1), "Weave a strip of kente", off="Rest the loom", move=[["Heddle_0", [0, .09, 0], .8], ["Heddle_1", [0, -.09, 0], .8], ["Shuttle", [.42, 0, 0], .8]], sound="rattle", reach=2.2, words="Strips a hand wide, sewn edge to edge. Every pattern has a name and a proverb.")
    label(m, "KENTE LOOM", 6.9, -4.4, F, "-y", 1.0, "Asante and Ewe weavers")
    for k in range(5):
        x = 2.4 + k * 1.2
        for i in range(3):
            for j in range(7): m.box(x - .3 + i * .3, 6.3, F + 3.1 - j * .3, .3, .04, .3, (kente, (SKY, AMBER, CREAM, NAVY), (PLUM, AMBER, RED, "2f7a4a"))[k % 3][(i * (k + 1) + j) % 4])
    for k in range(3): plinth(m, 3.0 + k * 1.8, 4.6, F, .6, .8, "5a3020"); W.hard(3.0 + k * 1.8, 4.6, F, .7, .7, 1.3); m.cbox(3.0 + k * 1.8, 4.6, F + .84, .46, .3, .08, TEAK, .02); m.cbox(3.0 + k * 1.8, 4.6, F + 1.2, .5, .32, .08, TEAK, .03); m.ring(3.0 + k * 1.8, 4.6, F + 1.02, .12, .035, TEAK, "y", 12)
    W.thing("say", (4.8, 3.8, F + 1.2), "Ask about the symbols", words=["Adinkra: each shape is a saying. The heart of two spirals is Sankofa: go back and fetch it."], sound="chime")


def netherlands():
    c = "Netherlands"; m, r = W.pen(c), W.pen("Netherlands_Roof")
    BR = "8f4436"
    hall(c, BR, "f1e8d4", "2f5a78", ("tiles", WHITE, INK, .8), SUN, trim=WHITE, mull=WHITE, back=False)
    cols = (BR, "3d4f5a", "b5573a", "4a6a52")
    for k in range(4):                                     # stepped canal gables
        x = -6 + k * 4
        for j in range(5):
            wd = 4.0 - j * .72
            r.box(x, -6.5, F + H + .1 + (j + .5) * .78, wd - .06, .4, .78, cols[k]); r.box(x, -6.5, F + H + .1 + (j + 1) * .78, wd + .1, .52, .1, WHITE)
        r.box(x, -6.74, F + H + 1.7, .9, .1, 1.2, WHITE); r.box(x, -6.78, F + H + 1.7, .72, .08, 1.0, "s:3d6f86"); r.rod((x, -6.7, F + H + 3.1), (x, -7.4, F + H + 3.1), .05, TEAK, 5)
        r.surface([[(x - 1.95, y, F + H + .15), (x + 1.95, y, F + H + .15), (x, y, F + H + 3.2)] for y in (-6.4, 6.9)], TILE)
    sign(c, "NEDERLAND", 0, -6.9, F + 4.05, 4.6, SUN, WHITE, .8)
    # windmill
    t = W.pen("Netherlands_Mill"); tx, ty = -11.2, -9.5
    t.lathe([(0, 2.1, 2.1, ty, tx), (2.4, 1.9, 1.9, ty, tx)], BR, 8); t.lathe([(2.4, 1.85, 1.85, ty, tx), (8.2, 1.15, 1.15, ty, tx)], "5a6a52", 8); t.cyl(tx, ty, 2.35, 2.5, 2.7, TEAK, 16); t.lathe([(8.2, 1.3, 1.3, ty, tx), (8.9, 1.2, 1.2, ty, tx), (9.8, .3, .3, ty, tx)], STRAW, 10); W.hard(tx, ty, 0, 3.4, 3.4, 8)
    t.rod((tx, ty, 8.8), (tx, ty - 1.7, 8.9), .16, TEAK, 8); t.box(tx, ty - 2.04, 1.0, .9, .1, 1.9, "3f7048")
    s = Pen(); s.rod((0, .1, 0), (0, -.3, 0), .2, TEAK, 8)
    for k in range(4):
        a = k * pi / 2
        u, v = Vector((cos(a), 0, sin(a))), Vector((-sin(a), 0, cos(a)))
        s.rod(u * .1, u * 4.6, .06, TEAK, 5)
        for j in range(9): s.rod(u * (1.0 + j * .44), u * (1.0 + j * .44) + v * .85, .018, TEAK, 4)
        s.rod(u * 1.0 + v * .85, u * 4.55 + v * .85, .02, TEAK, 4); s.surface([[u * q + v * w2 + Vector((0, d, 0)) for q, w2 in ((1.0, .05), (4.5, .05), (4.5, .82), (1.0, .82))] for d in (-.01, .01)], CREAM)
    W.node("MillSails", s, (tx, ty - 1.8, 8.9)); W.run("spin", node="MillSails", axis="z", rate=.7, name="mill")
    for j in range(5):                                     # tulip rows
        for k in range(14):
            x, y = 2.6 + k * .4, -9.0 - j * .45
            if x > 7.6 or x < 2.6: continue
            m.rod((x, y, 0), (x, y, .34), .014, LEAF, 4); m.spin(x, y, .32, [(0, .04), (.06, .07), (.15, .05)], (RED, AMBER, PINK, WHITE, PLUM)[j], 6)
    frieze(c, (WHITE, "3d62a0", SUN), "diamond")
    food(c, "Sanne", "Sanne, waffle baker", ["Put the stroopwafel on your coffee cup. Wait. That is the whole secret.", "The herring is raw. The onions are brave."], ["a warm stroopwafel", "poffertjes under a blizzard of sugar", "bitterballen with mustard", "raw herring with onions"],
         dict(Shirt=4, Coat=SKY, Trim=WHITE, apron=WHITE, Cut=20, Hair="e1ae5e", Skin="ffc99c", Leg=1), [rounds(["c98a4a"] * 3, 3, .1, .02), heap(["e9c98a", WHITE], 9, .13, .045), heap("8a5230", 6, .11, .055), rounds(["c9d3d9"] * 2, 2, .09, .03)])
    st = stage(c, SUN)
    ox, oy = st[0], st[1] + .6                             # street organ
    m.cbox(ox, oy, 1.5, 2.8, .8, 2.0, CREAM, .06); m.box(ox, oy - .42, 2.1, 2.4, .06, .7, NAVY); W.hard(ox, oy, .46, 2.8, .8, 2.1)
    for k in range(13): h = .35 + .25 * abs(sin(k * .9)); m.rod((ox - 1.05 + k * .175, oy - .47, 1.82), (ox - 1.05 + k * .175, oy - .47, 1.82 + h), .05, GOLD, 8)
    for k in range(5): m.surface([[(ox - 1.4 + k * .7 + .35 * cos(q * pi / 6) * 1.0 + 0, oy - .3 + d, 2.5 + .35 * sin(q * pi / 6)) for q in range(7)] for d in (0, .2)], (RED, AMBER, TEAL, AMBER, RED)[k])
    for sx in (-1, 1): m.cyl(ox + sx * .95, oy - .5, .7, 1.2, .22, (RED, SKY)[sx > 0], 12); m.ring(ox + sx * 1.0, oy - .1, .66, .3, .05, TEAK, "x", 12)
    w2 = Pen(); w2.ring(0, 0, 0, .38, .04, TEAK, "x", 16); w2.rod((0, -.38, 0), (0, .38, 0), .03, TEAK, 5); w2.rod((0, 0, -.38), (0, 0, .38), .03, TEAK, 5); w2.rod((0, .3, 0), (.2, .3, 0), .03, RED, 6)
    W.node("OrganWheel", w2, (ox + 1.5, oy, 1.5))
    person(W, "Willem", (st[0] + .6, st[1] - .6, .46), 160, HOLD, "wave", ["Punched cardboard goes in, waltz comes out. The oldest software in the street."], "Willem, organ grinder", hold=tray, Shirt=7, Outer=2, OuterColor=SUN, Coat=WHITE, Knit=NAVY, Leg=1, Pants=NAVY, Hat=1, HatColor=INK, Hair="a8a2a1", beard=1, Skin="ffc99c")
    show(c, st, "Turn the street organ", ["OrganWheel"], "organ", [67, 0, 64, 72, 0, 67, 71, 0, 67, 74, 0, 71, 72, 0, 76, 0], "Three beats to the bar and the pigeons know all of them.", .24)
    # wind-driven sawmill, 1594
    lx, ly = 4.9, -2.3
    m.cbox(lx, ly, F + .4, 4.0, 1.6, .8, TEAK, .04); W.hard(lx, ly, F, 4.0, 1.6, 2.2); m.rod((lx - 1.9, ly, F + 1.02), (lx + .1, ly, F + 1.02), .2, "8a5a3a", 12)
    for k in range(3): m.box(lx + 1.0, ly - .2 + k * .2, F + .96, 1.7, .16, .28, "e3c08a")
    for sx in (-1, 1): m.box(lx + .3, ly + sx * .55, F + 1.6, .12, .12, 1.6, "5a3a2c")
    m.box(lx + .3, ly, F + 2.4, .16, 1.3, .14, "5a3a2c"); m.rod((lx + .3, ly - .9, F + 2.15), (lx + .3, ly + .9, F + 2.15), .05, STEEL, 8)
    p = Pen(); p.box(0, 0, .55, .08, .9, .08, TEAK); p.box(0, 0, -.35, .08, .9, .08, TEAK)
    for k in range(4): p.box(0, -.3 + k * .2, .1, .1, .012, .86, STEEL)
    W.node("SawFrame", p, (lx + .3, ly, F + 1.2)); p = Pen(); p.ring(0, 0, 0, .5, .05, TEAK, "y", 20)
    for k in range(14): p.box(.56 * cos(k * tau / 14), 0, .56 * sin(k * tau / 14), .1, .08, .06, "5a3a2c", tilt_y=-k * tau / 14)
    for k in range(3): p.rod((.5 * cos(k * pi / 3), 0, .5 * sin(k * pi / 3)), (-.5 * cos(k * pi / 3), 0, -.5 * sin(k * pi / 3)), .03, TEAK, 5)
    W.node("SawWheel", p, (lx + .3, ly - .95, F + 2.15))
    invention(c, "toggle", (lx - .6, ly - 1.4, F + 1.1), "Let the wind saw", off="Furl the sails", move=[["SawFrame", [0, .17, 0], 1.2]], spin=[["SawWheel", "z", 3.8]], boost=["mill", 3.0], sound="saw", reach=2.4, words="Cornelis Corneliszoon's crank, patented in 1597, turned wind into planks and planks into a fleet.")
    label(m, "WIND SAWMILL", 2.3, -4.2, F, "-y", 1.1, "Corneliszoon, 1594")
    for i in range(8):
        for j in range(4): x, z = 2.6 + i * .56, F + 1.3 + j * .56; m.box(x, 6.31, z, .53, .04, .53, WHITE); (m.ring(x, 6.28, z, .14, .02, "3d62a0", "y", 10) if (i + j) % 2 else m.strand([(x - .15, 6.28, z - .12, .02), (x, 6.28, z + .14, .02), (x + .15, 6.28, z - .12, .02)], "3d62a0", 4))
    table(W, c, 4.6, 4.5, F, 0, 1.8, .8, TEAK, NAVY, .9); m.cbox(4.6, 4.5, F + 1.05, .1, .04, .3, GOLD, .01); m.ball(4.6, 4.46, F + 1.13, .03, CLEAR, 8, 5); m.rod((4.6, 4.3, F + 1.13), (4.6, 4.46, F + 1.13), .008, GOLD, 5)
    W.thing("say", (4.6, 3.8, F + 1.2), "Look through Leeuwenhoek's lens", words=["A drop of pond water. It is extremely busy in there."], sound="chime"); bench(W, c, 7.3, 4.4, F, -90)


# ---------------------------------------------------------------- tower, gate, train and grounds
def tower():
    t = "Tower"; m = W.pen(t)
    TOP = 16.0
    m.cyl(0, 0, 0, .12, 6.5, STONE, 40)
    for k in range(8):
        a = (k + .5) * tau / 8
        p = [(6.0 * cos(a), 6.0 * sin(a), 0, .34), (3.6 * cos(a), 3.6 * sin(a), 5, .26), (2.6 * cos(a), 2.6 * sin(a), 10, .22), (3.6 * cos(a), 3.6 * sin(a), 14, .2), (5.2 * cos(a), 5.2 * sin(a), TOP - .3, .2)]
        m.strand(p, (RED, NAVY)[k % 2], 8); W.hard(6.0 * cos(a), 6.0 * sin(a), 0, .7, .7, 2.5)
    for z, rr in ((5, 3.6), (10, 2.6), (14, 3.6)): m.ring(0, 0, z, rr, .1, GOLD, n=32)
    s = 2.4
    lift(W, t, 0, 0, s, TOP, "Ride to the top")
    rr = 5.8                                               # deck with a hole for the lift
    for x0, x1, y0, y1 in ((-rr, rr, s / 2, rr), (-rr, rr, -rr, -s / 2), (-rr, -s / 2, -s / 2, s / 2), (s / 2, rr, -s / 2, s / 2)): W.hard((x0 + x1) / 2, (y0 + y1) / 2, TOP - .3, x1 - x0, y1 - y0, .3)
    d = W.pen("Deck", flat=True); flat(d, ngon(0, 0, rr, 40), [(rect(-s / 2, s / 2, -s / 2, s / 2), None), (ngon(0, 0, 3.1, 32), TEAK)], CREAM, TOP)
    m.surface([[(q * cos(k * tau / 40), q * sin(k * tau / 40), z) for k in range(40)] for q, z in ((1.75, TOP - .5), (rr, TOP - .32), (rr + .1, TOP - .02), (rr - .05, TOP - .01))], NAVY, caps=False)
    for k in range(20):
        a, b = k * tau / 20, (k + 1) * tau / 20
        railing(W, t, (rr * .97 * cos(a), rr * .97 * sin(a)), (rr * .97 * cos(b), rr * .97 * sin(b)), TOP, GOLD, WHITE, True, 1.1)
        m.ball(rr * cos(a), rr * sin(a), TOP - .2, .1, LAMP, 7, 5)
    for k in range(4):
        a = k * pi / 2 + pi / 4
        m.strand([(4.4 * cos(a), 4.4 * sin(a), TOP, .12), (3.2 * cos(a), 3.2 * sin(a), TOP + 4, .1), (0, 0, TOP + 6, .1)], GOLD, 7); W.hard(4.4 * cos(a), 4.4 * sin(a), TOP, .3, .3, 2)
    W.light(0, 0, TOP + 3.4, 1.8, 10)
    g = Pen(); R = 4.2                                     # openwork globe
    for k in range(6): a = k * pi / 6; pts = [(R * cos(q) * cos(a), R * cos(q) * sin(a), R * sin(q)) for q in (j * tau / 36 for j in range(37))]; [g.rod(p, q, .05, GOLD, 5) for p, q in zip(pts, pts[1:])]
    for z in (-.66, -.34, 0, .34, .66): g.ring(0, 0, R * z, R * (1 - z * z) ** .5, .05, GOLD, n=36)
    g.ball(0, 0, 0, R * .93, "s:2f7f9a", 28, 18)
    land = {"a": [(50, -125), (60, -95), (50, -60), (30, -82), (18, -100), (30, -115)], "b": [(10, -75), (-5, -36), (-25, -45), (-52, -70), (-20, -72)], "c": [(35, -6), (36, 30), (12, 44), (-4, 40), (-33, 20), (4, 8), (12, -16)], "d": [(40, -8), (58, -4), (70, 28), (72, 100), (62, 160), (38, 122), (22, 110), (8, 78), (24, 66), (14, 45), (36, 36)], "e": [(-14, 130), (-12, 142), (-28, 153), (-37, 146), (-32, 116), (-22, 114)], "f": [(82, -35), (72, -22), (62, -42), (76, -60)]}
    for pts in land.values():                              # continents as raised faceted plates
        cen = sum((Vector((cos(radians(a)) * cos(radians(o)), cos(radians(a)) * sin(radians(o)), sin(radians(a)))) for a, o in pts), Vector()).normalized()
        ring = [Vector((cos(radians(a)) * cos(radians(o)), cos(radians(a)) * sin(radians(o)), sin(radians(a)))) for a, o in pts]
        for p, q in zip(ring, ring[1:] + ring[:1]):
            for i in range(4):
                for lo, hi in (((i) / 4, (i + 1) / 4),):
                    quad = [(cen.lerp(p, lo)).normalized(), (cen.lerp(q, lo)).normalized(), (cen.lerp(q, hi)).normalized(), (cen.lerp(p, hi)).normalized()]
                    n = max(1, round((p - q).length * hi * 4))
                    for j in range(n):
                        f = lambda u, v, t0: u.lerp(v, t0).normalized() * R * .955
                        a1, a2, b1, b2 = f(quad[0], quad[1], j / n), f(quad[0], quad[1], (j + 1) / n), f(quad[3], quad[2], j / n), f(quad[3], quad[2], (j + 1) / n)
                        (g.quad([b1, b2, a1], LEAF) if i == 0 else g.quad([a1, a2, b2, b1], LEAF))
    W.node("Globe", g, (0, 0, TOP + 9.6), rot=(0, .41)); W.run("spin", node="Globe", axis="y", rate=.22)
    W.thing("fireworks", (3.4, -3.8, TOP + 1.2), "Light the fireworks", at_sky=[0, 0, TOP + 26], reach=2.2)
    for k in range(4):
        a = k * pi / 2 + .3
        with W.place(4.9 * cos(a), 4.9 * sin(a), TOP, degrees(a) - 90):
            m2 = W.pen(t); m2.cyl(0, 0, 0, 1.2, .05, NAVY, 8); m2.rod((0, -.2, 1.25), (0, .25, 1.35), .09, GOLD, 10)
            W.thing("scope", (0, 0, 1.3), "Look out over the exposition", turn=0.0, reach=1.4)
    W.room("Globe tower deck", -6, 6, -6, 6, TOP - 1, TOP + 6); W.room("Globe tower", -7, 7, -7, 7, -1, 5)
    # ring fountain with four crossings
    f = W.pen(G); wz = W.pen("RingWater")
    for k in range(4):
        a0, a1 = k * pi / 2 + .2, (k + 1) * pi / 2 - .2
        arc = lambda q, n=16: [(q * cos(a0 + (a1 - a0) * j / n), q * sin(a0 + (a1 - a0) * j / n)) for j in range(n + 1)]
        for q0, q1 in ((8.7, 9.0), (12.0, 12.3)):
            f.surface([[(*p, 0), (*q, 0), (*q, .5), (*p, .5)] for p, q in zip(arc(q0), arc(q1))], STONE)
        for a in (a0, a1): f.surface([[(q * cos(a + d), q * sin(a + d), z) for q, z in ((8.7, 0), (12.3, 0), (12.3, .5), (8.7, .5))] for d in (-.015, .015)], STONE)
        wz.surface([[(*p, .34), (*q, .34)] for p, q in zip(arc(9), arc(12))], "s:6fc3cf", closed=False, caps=False)
        for j in range(6):
            a = a0 + (a1 - a0) * (j + .5) / 6; W.hard(10.5 * cos(a), 10.5 * sin(a), 0, 3.6, 2.1, .9, degrees(a))
            jet = Pen(); jet.lathe([(0, .05, .05), (1.2, .09, .09), (1.9, .02, .02)], "s:cfe9ef", 6); W.node(f"Jet_{k}_{j}", jet, (10.5 * cos(a), 10.5 * sin(a), .34))
            W.lay["info"].setdefault("jets", []).append(f"Jet_{k}_{j}")


def degrees(a):
    return a * 180 / pi


def grounds():
    g = W.pen("Ground", flat=True)
    P, Q = "dccfae", "c9b58a"
    regions = [(ngon(0, 0, 8, 40), P), (ngon(0, 0, 16, 48), "efe4c8"), (rect(-3.2, 3.2, -82, -14), P)]
    for k in range(8):
        a = radians(22.5 + 45 * k)
        u, v = Vector((cos(a), sin(a))), Vector((-sin(a), cos(a)))
        regions.append(([tuple(u * x + v * y) for x, y in ((28, -13.4), (39.6, -13.4), (39.6, 13.4), (28, 13.4))], "e4d7b6"))
        regions.append(([tuple(u * x + v * y) for x, y in ((14, -2), (30, -2), (30, 2), (14, 2))], P))
    regions += [(ngon(0, 0, 31, 64), LAWN), ]
    regions += [(ngon(0, 0, 55.4, 72), LAWN), (ngon(0, 0, 59.8, 80), Q), (ngon(0, 0, 86, 80), LAWN)]
    flat(g, ngon(0, 0, 130, 64), regions, "8db45e")
    W.hard(0, 0, -.5, 260, 260, .5)
    m = W.pen(G)
    for k in range(64):
        a = k * tau / 64
        if abs(a - 1.5 * pi) > .09:
            m.box(82 * cos(a), 82 * sin(a), .8, 1.1, 8.1, 1.6, (HEDGE, .94 + .05 * (k % 3)), tilt_z=a)
        W.hard(81.5 * cos(a), 81.5 * sin(a), 0, .6, 8.4, 4, degrees(a))
    for k in range(8):
        a = radians(45 * k)
        if k != 6:
            lamppost(W, G, 22 * cos(a), 22 * sin(a)); bench(W, G, 19 * cos(a), 19 * sin(a), 0, degrees(a) - 90)
        if k != 6:
            tree(W, G, 34 * cos(a + .03), 34 * sin(a + .03), 0, 5.5 + k % 3, k)
        for j in range(3):
            b = a + .1 * (j - 1) + (.3 if k == 6 else 0)
            tree(W, G, (68 + 4 * (j % 2)) * cos(b), (68 + 4 * (j % 2)) * sin(b), 0, 6 + (j + k) % 3, k * 3 + j)
        for j in range(4):
            b = a + (j - 1.5) * .12
            flowers(m, 25 * cos(b), 25 * sin(b), 0, .9, 13) if k != 6 else None
    for k in range(6):
        for s in (-1, 1): lamppost(W, G, s * 4.4, -20 - k * 10 - (k > 3) * 3, 0, 3 if k % 2 else 5, .7)
    # gate
    for s in (-1, 1):
        m.box(s * 5.4, -76, 3.2, 3.2, 3.2, 6.4, CREAM); m.box(s * 5.4, -76, 1.0, 3.3, 3.3, 2.0, NAVY); W.hard(s * 5.4, -76, 0, 3.3, 3.3, 6)
        hip(W, G, s * 5.4, -76, 6.5, 3.2, 3.2, 2.2); m.box(s * 5.4, -77.63, 4.0, 1.4, .1, 2.0, (RED, TEAL)[s > 0]); m.disc(s * 5.4, -77.7, 4.0, .5, .06, GOLD, n=18)
        quoins(W, G, [(s * 5.4 + i * 1.6, -76 + j * 1.6) for i in (-1, 1) for j in (-1, 1)], 2.0, 6.4)
    m.box(0, -76, 5.5, 7.8, 1.2, .5, CREAM); board(m, "INTERNATIONAL EXPOSITION", 0, -76.4, 6.4, 7.0, 1.1); board(m, "EIGHT NATIONS  ONE AFTERNOON", 0, -76.6, 5.5, 6.4, .42, RED, CREAM)
    for k in range(9): m.cyl(-4 + k, -76, 7.0, 8.9, .03, STEEL, 5); m.box(-4 + k + .34, -76, 8.6, .62, .02, .46, (RED, AMBER, SKY, "8f3f3a", OLIVE, "2f8a5a", PLUM, SUN, TEAL)[k])
    counter(W, G, 6.5, -70, 0, -90, 3, .8, TEAL); person(W, "Commissioner_Adeyemi", (7.6, -70, 0), 90, SERVE, "idle", ["Welcome to the International Exposition. Here is your passport.", "Taste a dish, hear a show and try the invention. Then the desk in each hall will stamp you.", "Eight stamps and the sky will know about it. The train goes all the way round if your feet complain."], "Commissioner Adeyemi", Shirt=7, Outer=6, OuterColor=NAVY, Coat=WHITE, Knit=RED, Leg=3, Pants=NAVY, Cut=13, Hair="241f28", Skin="73432f", Trim="eba952")
    for k, (x, y, a) in enumerate(((-2, -62, 10), (2.2, -48, 170), (-14, -14, -40), (15, 13, 150), (-1.6, -27, -10), (13.5, -12, 60))): guest(W, f"Expo_{k}", (x, y, 0), a, (STAND, WAVE, STAND, HOLD, STAND, STAND)[k], ("idle", "wave", "idle", "idle", "idle", "idle")[k])
    W.room("Exposition gate", -12, 12, -82, -60, -1, 6); W.room("Exposition gardens", -31, 31, -31, 31, -1, 8)
    # Expo Express round the back of the pavilions
    rr = 57.6
    for q in (-.5, .5): m.ring(0, 0, .06, rr + q, .04, STEEL, n=110)
    for k in range(150):
        a = k * tau / 150
        if abs(a - 1.5 * pi) > .05: m.box(rr * cos(a), rr * sin(a), .03, 1.7, .28, .06, CLAY, tilt_z=a)
    loop = [Vector((rr * cos(-pi / 2 + .12 + k * tau / 96), rr * sin(-pi / 2 + .12 + k * tau / 96), .1)) for k in range(97)]
    cars = []
    for k in range(4):
        b = Pen()
        if k == 0:
            b.cbox(0, 0, .45, 1.3, 2.6, .5, NAVY, .06); b.rod((0, -.1, 1.05), (0, 1.35, 1.05), .42, RED, 16); b.rod((0, 1.3, 1.05), (0, 1.42, 1.05), .3, GOLD, 14); b.cyl(0, .95, 1.4, 2.0, .13, INK, 10, .18); b.ball(0, .35, 1.5, .16, GOLD, 10, 6); b.cbox(0, -.8, 1.5, 1.3, 1.0, .12, NAVY, .03); b.cbox(0, -.8, 1.0, 1.2, .9, .6, RED, .04)
            for s in (-1, 1):
                for y in (-1.2, -.4): b.rod((s * .55, y, 1.2), (s * .55, y, 2.1), .04, GOLD, 6)
            b.cbox(0, -.8, 2.14, 1.5, 1.2, .1, NAVY, .04)
        else:
            b.cbox(0, 0, .4, 1.3, 2.5, .3, (TEAL, AMBER, RED)[k - 1], .05)
            for s in (-1, 1): b.box(s * .62, 0, .7, .06, 2.4, .4, (TEAL, AMBER, RED)[k - 1]); [b.rod((s * .6, y, .6), (s * .6, y, 2.0), .03, GOLD, 6) for y in (-1.15, 1.15)]
            for y in (-.65, .55): b.cbox(0, y, .72, 1.1, .45, .12, TEAK, .03); b.cbox(0, y - .24, 1.0, 1.1, .07, .5, TEAK, .02)
            for j in range(8): b.box(0, -1.2 + (j + .5) * .3, 2.06, 1.5, .3, .07, (CREAM, (TEAL, AMBER, RED)[k - 1])[j % 2])
        for s in (-1, 1):
            for y in (-.85, .85): b.rod((s * .46, y, .24), (s * .56, y, .24), .24, INK, 14)
        W.node(f"Express_{k}", b, loop[(4 - k) * 1]); cars.append(f"Express_{k}")
    W.run("path", nodes=cars, pts=[list(p) for p in loop], time=[k * tau * rr / 96 / 5 for k in range(97)], name="express", face=True, gap=.6)
    W.thing("ride", (0, 0, 0), "Ride the Expo Express", node="Express_1", seat=[0, 0, .95], reach=4.0)
    W.lay["info"]["train"] = dict(nodes=cars, half=[.8, 1.35])


def main():
    tower(); grounds()
    for k, (fn, name) in enumerate(((japan, "Japan"), (mexico, "Mexico"), (egypt, "Egypt"), (india, "India"), (italy, "Italy"), (brazil, "Brazil"), (ghana, "Ghana"), (netherlands, "Netherlands"))):
        a = 22.5 + 45 * k
        with W.place(46 * cos(radians(a)), 46 * sin(radians(a)), 0, a - 90):
            fn(); visitors(name, k)
    W.lay["info"].update(title="International Exposition", spawn=[0, -79, .1], turn=0.0, goal="stamps", goal_done="Eight stamps. The sky over the globe tower goes off like a brass band.")
    W.finish()
    near = lambda k, x, y, z: tuple(Matrix.Translation((46 * cos(radians(22.5 + 45 * k)), 46 * sin(radians(22.5 + 45 * k)), 0)) @ Matrix.Rotation(radians(45 * k - 67.5), 4, "Z") @ Vector((x, y, z)))
    views = [("expo_overview", (40, -122, 62), (0, -6, 4), 30, []), ("expo_gate_tower", (0, -104, 3.2), (0, -30, 10), 30, []), ("tower_deck", (-5.2, 1.6, 18.0), (-30, 24, 6), 18, [])]
    names = ("japan", "mexico", "egypt", "india", "italy", "brazil", "ghana", "netherlands")
    for k, n in enumerate(names):
        views.append((f"{n}_front", near(k, 4, -27, 5.5), near(k, 0, -6, 3.2), 26, []))
        views.append((f"{n}_inside", near(k, 7.2, -5.7, 3.3), near(k, -2.5, 1, 1.3), 16, []))
    views.append(("pavilion_cutaway", near(4, 0, -19, 21), near(4, 0, -1, 0), 28, ["Italy_Roof"]))
    W.shots(views)


main()
