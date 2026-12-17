"""The Last Runway: a desert aircraft graveyard with hundreds of aeroplanes, a salvage trade and one worth saving.

A 1928 aerodrome terminal and tower, three shops, a scrapyard, an auction in a cargo plane, a jumbo turned hotel and
a hangar where the Duchess is put back together and flown. Played in StoryAttractions/demo.
Run: blender --background --factory-startup --python-exit-code 1 --python build_aircraft_graveyard.py [-- none | view names]
"""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from story_works import *

W = World("AircraftGraveyard", Path(__file__).resolve().parent)
TE, TR, SH, SR, HA, HR, JU, JR, OUT, SCR = "Terminal", "Terminal_Roof", "Shops", "Shops_Roof", "Hangar", "Hangar_Roof", "Jumbo", "Jumbo_Top", "Outside", "Scrapyard"
DUST, ROAD, TAR, ALU, GLAZE = "d9b98a", "c3a67c", "6f6d6a", "cfd3d2", "s:3d6f86"
win = lambda at, w=2.0, z0=1.0, z1=3.2, **k: dict(at=at, w=w, z0=z0, z1=z1, kind="win", **k)
arch = lambda at, w=2.2, z1=2.8: dict(at=at, w=w, z1=z1, kind="arch")
way = lambda at, w=2.4, name="", col=TEAL, text="doors", z1=2.8: dict(at=at, w=w, z1=z1, kind="door", name=name, label=text, col=col)


def box4(zone, x0, x1, y0, y1, z, h, s=(), e=(), n=(), west=(), **kw):
    for a, b, q in (((x0, y0), (x1, y0), s), ((x1, y0), (x1, y1), e), ((x1, y1), (x0, y1), n), ((x0, y1), (x0, y0), west)):
        wall(W, zone, a, b, z=z, h=h, holes=list(q), **kw)


# ---------------------------------------------------------------- aeroplanes, nose to +Y, wheels on the ground
def foil(p, x0, x1, y0, c0, y1, c1, z0, z1, t0, t1, c, both=True):
    """Flying surface from (x0, leading edge y0, chord c0) to (x1, y1, c1)."""
    for s in ((-1, 1) if both else (1,)):
        p.surface([[(s * x, y, z), (s * x, y - k * .35, z + t), (s * x, y - k, z), (s * x, y - k * .35, z - t * .6)] for x, y, k, z, t in ((x0, y0, c0, z0, t0), (x1, y1, c1, z1, t1))], c)


def fin(p, x, y0, c0, y1, c1, z0, z1, t, c):
    p.surface([[(x, y, z), (x + t, y - k * .35, z), (x, y - k, z), (x - t, y - k * .35, z)] for y, k, z in ((y0, c0, z0), (y1, c1, z1))], c)


def pod(p, x, y, z, r, ln, c, lip=ALU):
    """Jet engine."""
    hull(p, [(y - ln, r * .45, r * .45, z), (y - ln * .55, r * .85, r * .85, z), (y - ln * .1, r, r, z), (y, r * .92, r * .92, z)], c, 12, x)
    p.disc(x, y + .01, z, r * .78, .05, INK, "y", 12)
    p.ring(x, y, z, r * .88, r * .1, lip, "y", 12)
    for k in range(6):
        a = k * pi / 3
        p.box(x + r * .42 * cos(a), y + .04, z + r * .42 * sin(a), r * .66, .03, r * .12, STEEL, tilt_y=a)
    p.ball(x, y + .03, z, r * .2, lip, 7, 5)


def radial(p, x, y, z, r, ln, c, blades=3, prop=True, size=None):
    """Piston engine with its propeller."""
    hull(p, [(y - ln, r * .3, r * .3, z), (y - ln * .5, r * .9, r * .95, z), (y - .1, r, r, z), (y, r * .86, r * .86, z)], c, 12, x)
    p.disc(x, y, z, r * .7, .06, INK, "y", 12)
    if prop:
        propeller(p, x, y + .12, z, size or r * 2.1, blades)


def propeller(p, x, y, z, R, blades=3, a0=.4):
    p.ball(x, y, z, R * .11, GOLD, 8, 5)
    for k in range(blades):
        a = a0 + k * tau / blades
        d, e = Vector((cos(a), 0, sin(a))), Vector((-sin(a), .5, cos(a))).normalized()
        o = Vector((x, y, z))
        p.surface([[o + d * R * u + e * R * w + Vector((0, q, 0)) for q, w in ((-.02, -w0), (.02, -w0), (.02, w0), (-.02, w0))] for u, w0 in ((.06, .05), (.35, .085), (.8, .08), (1, .03))], CLAY)
        p.surface([[o + d * R * u + e * R * w + Vector((0, q, 0)) for q, w in ((-.025, -.07), (.025, -.07), (.025, .07), (-.025, .07))] for u in (.86, .95)], AMBER)


def wheels(p, pts, r=.5, c=STEEL):
    for x, y, z, n in pts:
        p.rod((x, y, r), (x, y, z), r * .22, c, 6)
        for k in range(n):
            for s in (-1, 1):
                p.disc(x + s * r * .5, y + (k - (n - 1) / 2) * r * 2.2, r, r, r * .5, INK, "x", 12)
                p.disc(x + s * r * .78, y + (k - (n - 1) / 2) * r * 2.2, r, r * .45, r * .06, c, "x", 8)


def body(L, r, z, sharp=1.0, lift=.55):
    return [(-.5 * L, .12 * r, .16 * r, z + lift * r), (-.36 * L, .55 * r, .62 * r, z + .34 * r), (-.2 * L, .95 * r, .95 * r, z + .05 * r), (-.1 * L, r, r, z), (.12 * L, r, r, z), (.5 * L - 3.2 * r * sharp, r, r, z), (.5 * L - 2.0 * r * sharp, .93 * r, .9 * r, z - .03 * r), (.5 * L - .95 * r * sharp, .68 * r, .62 * r, z - .13 * r), (.5 * L - .3 * r * sharp, .34 * r, .3 * r, z - .2 * r), (.5 * L, .05 * r, .05 * r, z - .22 * r)]


def fuselage(p, rows, c, top=WHITE, low=ALU, seed=0, cut=99, cockpit=5, strip_=True):
    rnd = random.Random(seed)

    def paint(j, i):
        if j >= cut:
            return None
        if j in (cockpit, cockpit + 1) and i in (1, 2, 5, 6):
            return GLAZE
        k = rnd.uniform(.9, 1.0)
        if strip_ and 2 <= j < cockpit and i in (0, 7):
            return (GLAZE, .9)
        return tint(c if i in (0, 7, 8, 15) else top if i < 8 else low, k)
    skin(p, rows, 16, paint)
    if cut < len(rows) - 1:                                # a nose sawn off: show the hole and a tarpaulin
        y, a, b, z = rows[cut]
        p.disc(0, y - .4, z, a * .96, .1, INK, "y", 16)
        for k in range(8):
            t = k * pi / 4
            p.rod((a * .97 * cos(t), y - .1, z + b * .97 * sin(t)), (a * .9 * cos(t), y + .35, z + b * .9 * sin(t)), .05, STEEL, 4)


AIRLINES = [("AVALON AIR", RED), ("HALCYON", TEAL), ("MOONBEAM", NAVY), ("SUNNYSIDE", AMBER), ("PLUM AIRWAYS", PLUM), ("CORAL COAST", "d9705a")]


def make(kind, v):
    """One aircraft type in variant v: its paint and what has already been taken off it."""
    p, r = Pen(), random.Random(kind + str(v))
    name, c = AIRLINES[(v + len(kind)) % len(AIRLINES)]
    worn = v % 3                                           # 0 whole, 1 no engines, 2 no nose
    if kind in ("twin", "tri", "jumbo"):
        L, R, z, span, cr, ct, sw = dict(twin=(36, 1.95, 3.7, 33, 7, 2, 7), tri=(44, 2.5, 4.4, 40, 9, 2.6, 10), jumbo=(60, 3.2, 5.6, 56, 13, 3.4, 16))[kind]
        rows = body(L, R, z)
        fuselage(p, rows, c, seed=v, cut=6 if worn == 2 else 99)
        foil(p, R * .6, span / 2, L * .1 + cr * .5, cr, L * .1 + cr * .5 - sw, ct, z - R * .55, z + span * .03, .5, .14, ALU)
        foil(p, R * .3, span * .19, -L * .4, cr * .5, -L * .4 - sw * .4, ct * .6, z + R * .6, z + R * .75, .2, .08, ALU)
        fin(p, 0, -L * .34, cr * .72, -L * .34 - cr * .62, cr * .34, z + R * .5, z + R + L * .16, .22, c)
        spots = {"twin": [.33], "tri": [.33], "jumbo": [.3, .6]}[kind]
        for q in spots:
            x = span / 2 * q
            for s in (-1, 1):
                y = L * .1 + cr * .5 - sw * q + .9
                if worn == 1:
                    p.box(s * x, y - 2, z - R * .62, .2, 2.4, .9, STEEL)
                else:
                    pod(p, s * x, y + .8, z - R * .95, R * .44, R * 2.0, c)
        if kind == "tri":
            pod(p, 0, -L * .33, z + R * 1.25, R * .44, R * 2.6, WHITE)
        if kind == "jumbo":
            hull(p, [(L * .1, .6, .4, z + R * .9), (L * .18, R * .75, R * .75, z + R * .72), (L * .34, R * .78, R * .78, z + R * .7), (L * .41, R * .6, R * .5, z + R * .5), (L * .45, .3, .2, z + R * .3)], WHITE, 14) if worn != 2 else None
        for s, f in ((-1, "-x"), (1, "+x")):
            p.text(name, s * (R + .02), L * .16, z + R * .55, R * .5, NAVY, f, fit=L * .24)
        wheels(p, [(0, L * .5 - 2.6 * R, z - R * .8, 1), (-R * .9, L * .02, z - R * .6, 2), (R * .9, L * .02, z - R * .6, 2)], R * .24)
    elif kind == "super":
        L, z = 56, 4.4
        rows = [(-28, .1, .12, z + .6), (-20, 1.0, 1.0, z + .2), (-8, 1.45, 1.5, z), (14, 1.45, 1.5, z), (19, 1.2, 1.2, z - .1), (23, .75, .7, z - .35), (28, .03, .03, z - 1.0)]
        fuselage(p, rows, c, seed=v, cockpit=3)
        p.surface([[(s * .9, 14, z - .9 + d), (s * 4.6, -2, z - .8 + d), (s * 12.6, -15, z - .6 + d), (s * 12.6, -18.5, z - .6 + d), (s * .9, -19.5, z - .9 + d)] for d in (0, .3) for s in (1,)], WHITE); p.surface([[(-.9, 14, z - .9 + d), (-4.6, -2, z - .8 + d), (-12.6, -15, z - .6 + d), (-12.6, -18.5, z - .6 + d), (-.9, -19.5, z - .9 + d)] for d in (0, .3)], WHITE)
        fin(p, 0, -13, 11, -21, 4, z + .9, z + 7.2, .2, c)
        for s in (-1, 1):
            p.cbox(s * 5.6, -13, z - 1.7, 2.6, 9, 1.5, ALU, .15); [p.disc(s * 5.6 + q, -8.4, z - 1.7, .5, .1, INK, "y", 10) for q in (-.6, .6)]
        wheels(p, [(0, 15, z - 1.2, 1), (-3.4, -4, z - .9, 2), (3.4, -4, z - .9, 2)], .5)
    elif kind in ("connie", "dak", "cargo", "boat"):
        L, R, z, span, cr, ct, n = dict(connie=(33, 1.7, 3.9, 36, 5, 1.6, 2), dak=(20, 1.2, 2.5, 27, 4, 1.3, 1), cargo=(30, 2.2, 3.0, 38, 4.8, 2, 2), boat=(26, 1.7, 2.9, 34, 4.6, 1.8, 1))[kind]
        base = {"cargo": ("8d9a7c", "8d9a7c"), "boat": (WHITE, TEAL), "connie": (WHITE, ALU), "dak": (ALU, ALU)}[kind]
        rows = body(L, R, z, .8, .9 if kind in ("cargo", "boat") else .5)
        fuselage(p, rows, c, *base, seed=v, cut=6 if worn == 2 else 99)
        high = kind in ("cargo", "boat")
        zw = z + R * .9 if high else z - R * .5
        y = L * .14 + cr * .5
        foil(p, 0 if high else R * .5, span / 2, y, cr, y - 1.1, ct, zw, zw + (.3 if high else 1.3), .42, .12, base[0] if high else ALU)
        tz = z + R * (1.1 if not high else 1.6)
        foil(p, .1, span * .17, -L * .4, cr * .62, -L * .4 - .6, ct * .8, tz, tz + .1, .16, .07, ALU)
        if kind == "connie":
            for x in (-1, 0, 1):
                fin(p, x * span * .165, -L * .4, 2.8, -L * .4 - .9, 1.5, tz - .7, tz + 2.6, .12, c)
        else:
            fin(p, 0, -L * .33, cr * .9, -L * .33 - cr * .6, cr * .42, z + R * .7, z + R * 1.0 + L * .17, .16, c)
        for k in range(n):
            for s in (-1, 1):
                x = s * (R + span * .1 + k * span * .17)
                radial(p, x, y + 1.5, zw + (0 if high else .25), R * .42, R * 2.2, (c, base[0])[k % 2], 3 + (kind == "cargo"), worn != 1, R * 1.05)
        if kind == "boat":
            p.surface([[(-w_, yy, z - R * .5), (0, yy, z - R * d), (w_, yy, z - R * .5)] for yy, w_, d in ((-8, .6, .8), (0, 1.3, 1.5), (9, 1.2, 1.4), (12.4, .3, .6))], TEAL)
            for yy in (-3, 6): p.box(0, yy, .5, 3.4, .5, 1.0, TEAK); p.box(0, yy, 1.1, .4, .5, .8, TEAK)
            for s in (-1, 1): p.oval(s * 12, y - 1.4, zw - 1.9, .4, 1.5, .4, TEAL, n=8, m=5); p.rod((s * 12, y - 1.4, zw - 1.6), (s * 12, y - 1.4, zw), .08, STEEL, 5)
        else:
            wheels(p, [(0, L * .5 - 2.4 * R, z - R * .7, 1), (-R * 1.7 if not high else -R * .8, 1, z - R * .4, 1 + high), (R * 1.7 if not high else R * .8, 1, z - R * .4, 1 + high)], R * .3)
        if kind != "cargo":
            for s, f in ((-1, "-x"), (1, "+x")): p.text(name, s * (R + .02), 0, z + R * .62, R * .5, NAVY, f, fit=L * .28)
    elif kind == "bomber":
        L, R, z, g = 44, 1.5, 3.2, ("6d7f7f", "8d9a7c", ALU)[v % 3]
        fuselage(p, body(L, R, z, 1.0, .7), g, g, g, seed=v, strip_=False, cut=6 if worn == 2 else 99)
        foil(p, 0, 26, 9, 9, -6, 3, z + R * .9, z + 1.2, .42, .12, g); foil(p, .1, 8, -16.5, 4.4, -19.5, 1.8, z + R * .6, z + R * .6, .16, .06, g); fin(p, 0, -14, 7, -18.6, 2.8, z + R * .6, z + 8.6, .18, RED if v % 2 else g)
        if worn != 1:
            for s in (-1, 1):
                for x in (9, 17): [pod(p, s * x + q, 6.8 - x * .58, z + .2, .52, 3.0, g) for q in (-.6, .6)]
        wheels(p, [(0, 10, z - 1, 2), (0, -6, z - 1, 2), (-21, -4.6, z + 1, 1), (21, -4.6, z + 1, 1)], .5)
    elif kind == "fighter":
        g = ("8b99a6", "8d9a7c", "b9a27c", "6d7f7f")[v % 4]; z = 1.75
        rows = [(-7.2, .62, .62, z + .1), (-4, .85, .8, z), (0, .95, .85, z), (2.6, .72, .78, z + .02), (4.6, .55, .55, z), (6.4, .32, .3, z - .05), (8, .02, .02, z - .1)]
        skin(p, rows, 14, lambda j, i: tint(g, r.uniform(.92, 1.03)) if j < (4 if worn == 2 else 9) else None); p.disc(0, -7.2, z + .1, .56, .1, INK, "y", 12)
        if worn == 2: p.disc(0, 4.5, z, .5, .06, RED, "y", 12)
        p.oval(0, 2.6, z + .78, .42, 1.5, .46, "s:3d6f86", n=10, m=6)
        for s in (-1, 1): p.cbox(s * .95, .6, z, .6, 3.4, .95, g, .1); p.box(s * .95, 2.34, z, .46, .06, .78, INK)
        foil(p, .8, 5.2, 1.6, 5.0, -3.4, 1.4, z - .1, z - .25, .14, .05, g); foil(p, .5, 2.9, -4.8, 2.4, -6.8, 1.0, z, z, .09, .04, g); fin(p, 0, -3.2, 3.6, -6.6, 1.5, z + .6, z + 3.2, .1, (RED, NAVY, AMBER, TEAL)[v % 4])
        for s in (-1, 1): p.disc(s * 3.2, -1.6, z - .02, .5, .06, (RED, NAVY)[v % 2], "z", 14); p.disc(s * 3.2, -1.6, z + .02, .24, .08, WHITE, "z", 12)
        wheels(p, [(0, 3.4, z - .5, 1), (-1.3, -1.6, z - .2, 1), (1.3, -1.6, z - .2, 1)], .32)
    elif kind == "biplane":
        z = 1.5
        hull(p, [(-4, .06, .16, z + .25), (-1.6, .36, .45, z + .05), (1.2, .5, .55, z), (2.4, .48, .5, z), (2.6, .3, .3, z)], c, 10)
        for zz, y in ((z - .35, 1.4), (z + 1.45, 1.9)): foil(p, .0 if zz > z else .35, 4.6, y, 1.4, y, 1.3, zz, zz + .12, .08, .05, AMBER if c != AMBER else CREAM)
        for s in (-1, 1):
            for x in (1.0, 3.8): [p.rod((s * x, y, z - .3), (s * x, y + .4, z + 1.5), .03, TEAK, 4) for y in (.5, 1.1)]
        foil(p, .1, 1.4, -3.2, .9, -3.4, .6, z + .3, z + .3, .05, .03, CREAM); fin(p, 0, -3.1, 1.0, -3.5, .6, z + .3, z + 1.3, .04, c)
        p.disc(0, .0, z + .5, .3, .1, INK, "z", 10); propeller(p, 0, 2.75, z, 1.1, 2) if worn != 1 else None; wheels(p, [(-.8, 1.6, z - .4, 1), (.8, 1.6, z - .4, 1), (0, -3.6, z, 1)], .28)
    elif kind == "chopper":
        g = ("bd3f2d", "8d9a7c", NAVY, AMBER)[v % 4]
        hull(p, [(-1.8, .4, .5, 1.75), (-.6, 1.1, 1.0, 1.5), (1.2, 1.15, 1.02, 1.45), (2.5, .7, .65, 1.2), (3, .08, .08, 1.0)], g, 12); hull(p, [(-1.4, .4, .42, 1.9), (-6.4, .12, .14, 2.3)], g, 8)
        p.cbox(0, 1.9, 1.75, 1.5, 1.1, .7, "s:3d6f86", .3); p.box(0, -6.3, 2.9, .1, .8, 1.4, CREAM, tilt_x=-.3); p.cyl(0, 0, 2.3, 3.1, .1, INK, 7)
        for k in range(3 if worn == 1 else 4): a = k * pi / 2 + .3; p.box(2.3 * cos(a), 2.3 * sin(a), 3.06 - .03 * k, 4.4, .24, .04, INK, tilt_z=a, tilt_y=-.05)
        for s in (-1, 1): p.rod((s * 1.0, -1.6, .08), (s * 1.0, 2.0, .08), .05, STEEL, 5); [p.rod((s * 1.0, y, .08), (s * .6, y, .8), .04, STEEL, 5) for y in (-.8, 1.1)]
    return p


SIZE = dict(jumbo=(60, 3.2, 5.6), twin=(36, 1.95, 3.7), tri=(44, 2.5, 4.4), super=(50, 1.45, 4.4), connie=(33, 1.7, 3.9), dak=(20, 1.2, 2.5), cargo=(30, 2.2, 3.0), boat=(22, 1.7, 2.9), bomber=(44, 1.5, 3.2), fighter=(14, .95, 1.75), biplane=(6.4, .5, 1.5), chopper=(5, 1.1, 1.5))
MESH, TOTAL, PARKED = {}, [0], []


def park(kind, x, y, turn, v):
    v %= {"fighter": 8, "chopper": 4, "super": 1}.get(kind, 6)
    key = (kind, v)
    name = f"{kind.title()}_{TOTAL[0]}"
    if key in MESH:
        W.node(name, None, (x, y, 0), turn, mesh=MESH[key])
    else:
        MESH[key] = W.node(name, make(kind, v), (x, y, 0), turn)
    TOTAL[0] += 1
    PARKED.append((kind, x, y, turn))
    L, r, z = SIZE[kind]
    with W.place(x, y, 0, turn):
        lo = max(0, z - r)
        W.hard(0, 0, lo, r * 1.7, L * .84, 2 * r)
        if z - r > .9:
            W.hard(0, L * .5 - 2.6 * r, 0, .6, .8, lo + .4); [W.hard(s * r * .9, L * .02, 0, .7, 1.6, lo + .4) for s in (-1, 1)]
        if kind == "fighter": W.hard(0, -1.4, 1.4, 8, 2.6, .4)


def yard():
    """Rows of everything that ever flew, in four blocks with roads between."""
    r = random.Random(28)

    def block(kinds, x0, x1, y0, y1, dx, dy, turn=0, wob=3):
        nx, ny = int((x1 - x0) / dx), int((y1 - y0) / dy)
        for j in range(ny):
            for i in range(nx):
                if r.random() < .04: continue
                park(kinds[(i + j) % len(kinds)], x0 + (i + .5) * (x1 - x0) / nx, y0 + (j + .5) * (y1 - y0) / ny, turn + r.uniform(-wob, wob) + (180 if j % 2 and turn == 0 else 0), r.randrange(24))
    block(["twin"], -64, 4, 20, 146, 34, 41); block(["tri"], 6, 108, 20, 70, 44, 48); block(["connie", "connie", "cargo"], 6, 108, 74, 146, 38, 36)
    block(["fighter"], -250, -166, 20, 146, 13.4, 18); block(["dak"], -162, -84, 20, 66, 28, 22); block(["biplane"], -162, -84, 68, 92, 11, 11, wob=8); block(["boat"], -162, -84, 96, 146, 37, 27, 0)
    block(["jumbo"], -250, -84, 166, 300, 60, 66); block(["bomber"], -64, 104, 166, 264, 55, 48); block(["cargo"], -64, 104, 268, 302, 40, 33)
    block(["fighter"], -250, 104, 312, 366, 13.4, 18); block(["chopper"], -250, -138, -78, 2, 13.5, 12.5, 30, 6)
    park("super", -74, -116, 70, 0); park("super", 62, -124, -60, 0)
    fill()
    print(TOTAL[0], "aircraft,", len(MESH), "meshes")


# ---------------------------------------------------------------- ground
def ground():
    g = W.pen("Ground", flat=True)
    roads = [(rect(137, 163, -200, 220), TAR), (rect(96, 137, -58, -42), TAR), (rect(-262, 126, 4, 17), ROAD), (rect(-81, -67, 17, 310), ROAD), (rect(-262, 126, 149, 163), ROAD), (rect(110, 126, 4, 163), ROAD), (rect(-262, 130, -172, -160), COAL), (rect(-6, 6, -160, -109), "e0cda4"), (ngon(0, -132, 15, 32), "e0cda4"), (rect(-134, 48, -86, -60), "cdb48a"), (rect(48, 96, -28, 4), "b9a98c"), (rect(-134, -90, -60, 4), "a98d67"), (rect(40, 48, -86, 4), "cdb48a")]
    flat(g, rect(-340, 260, -290, 430), roads, DUST)
    flat(W.pen("Far", flat=True), rect(-6000, 6000, -6000, 6000), [(rect(-339, 259, -289, 429), None)], "d3b184", -.05)
    W.hard(-40, 70, -.5, 600, 720, .5)
    for x, y, a, b in ((-266, 90, .5, 600), (172, 90, .5, 600), (-46, -174, 440, .5), (-46, 372, 440, .5)): W.hard(x, y, 0, a, b, 4)
    m, r = W.pen(OUT), random.Random(12)
    for k in range(21): m.box(150, -186 + k * 19, .02, .5, 9, .02, WHITE)
    for s in (-1, 1): [m.box(150 + s * (2 + q * 2.4), -193, .02, 1.3, 9, .02, WHITE) for q in range(4)]; [m.ball(150 + s * 13.6, -198 + k * 14, .16, .16, (LAMP, "g:9fd8ff")[k % 2], 6, 4) for k in range(30)]
    m.text("28", 150, -176, .03, 9, WHITE, "+z")
    for k in range(26):                                    # tables of red rock on the horizon
        a = k * tau / 26 + r.uniform(-.08, .08); d = r.uniform(620, 1000); x, y, s, h = -40 + d * cos(a), 70 + d * sin(a), r.uniform(45, 130), r.uniform(50, 150)
        f = W.pen("Mesas"); f.lathe([(-2, s * 1.5, s * 1.2, y, x), (h * .35, s * 1.1, s * .9, y, x), (h * .4, s * .92, s * .76, y, x), (h * .95, s * .84, s * .7, y, x), (h, s * .78, s * .64, y, x)], ("c27a55", "b56a4a", "cf8d64")[k % 3], 11); f.lathe([(h * .6, s * .9, s * .745, y, x), (h * .7, s * .89, s * .735, y, x)], "e0a878", 11)
    for k in range(90):                                    # cactus, rock and scrub
        x, y = r.uniform(-330, 250), r.uniform(-280, 420)
        if -264 < x < 128 and -172 < y < 372 or 132 < x < 168: continue
        if k % 3 == 0:
            h = r.uniform(2.4, 4.6); m.strand([(x, y, -.1, .34), (x, y, h * .6, .36), (x, y, h, .2)], HEDGE, 8)
            for s in (-1, 1): m.strand([(x, y, h * .4, .2), (x + s * .9, y, h * .45, .22), (x + s * .95, y, h * .8, .16)], HEDGE, 7)
        else: m.oval(x, y, .2, r.uniform(.5, 1.6), r.uniform(.5, 1.4), r.uniform(.3, 1), ("b98560", "8a8f55")[k % 2], n=7, m=4)
    for k in range(60):                                    # fence posts round the yard
        x = -264 + k * 7.4; [(m.box(x, y, .9, .14, .14, 1.8, TEAK), m.rod((x, y, 1.5), (x + 7.4, y, 1.5), .02, STEEL, 4), m.rod((x, y, .9), (x + 7.4, y, .9), .02, STEEL, 4)) for y in (370,)]
    t = Pen(); [t.ring(0, 0, 0, .5 - .03 * k, .03, TEAK, ("x", "y", "z")[k % 3], 9) for k in range(9)]; W.node("Tumbleweed", t, (-60, 10.4, .5)); W.run("path", nodes=["Tumbleweed"], pts=[[110, 8, .5], [60, 12, 1.0], [10, 9, .5], [-40, 13, 1.1], [-90, 8, .5], [-150, 12, 1.0], [-240, 10, .5], [-240, 10, -3], [110, 8, -3], [110, 8, .5]], time=[0, 9, 18, 27, 36, 47, 62, 62.5, 63, 63.5], name="weed")
    for q in (("The yard, east", -66, 110, 17, 149), ("The yard, west", -262, -82, 17, 149), ("Jumbo row", -262, -82, 163, 310), ("Bomber row", -66, 110, 163, 310), ("Fighter lines", -262, 110, 310, 371), ("Helicopter corner", -262, -136, -90, 4), ("The runway", 135, 170, -205, 225), ("Main road", -262, 126, 3, 17)): W.room(*q, -1, 12)


# ---------------------------------------------------------------- terminal and tower
def terminal():
    m, t = W.pen(TE), W.pen(TR)
    X, y0, y1, z, h = 26, -108, -88, .2, 5.6
    m.slabs(-X - .4, X + .4, y0 - .4, y1 + .4, 0, z - .03, STONE); kw = dict(z=z, h=h, out="f0dfbe", trim=TEAL, mull=NAVY)
    ww = lambda at: win(at, 2.4, 1.1, 3.9)
    box4(TE, -X, X, y0, y1, kw.pop("z"), kw.pop("h"), s=[ww(4), ww(9), ww(14), way(26, 4, "TerminalDoor", RED, "terminal doors", 3.4), ww(38), ww(43), ww(48)], n=[ww(4), ww(9), ww(14), way(26, 4, "AirsideDoor", TEAL, "airside doors", 3.4), ww(38), ww(43), ww(48)], e=[ww(5), ww(15)], west=[ww(5), ww(15)], **kw)
    for s in (-1, 1): wall(W, TE, (s * 9.5, y0), (s * 9.5, y1), z=z, h=h, both=True, holes=[arch(5.5), arch(14.5)])
    tiles(W, TE, -9.5, 9.5, y0 + .15, y1 - .15, z + .01, CREAM, TEAL, 1.4, border=NAVY); [planks(W, TE, a, b, y0 + .15, y1 - .15, z + .01, TEAK) for a, b in ((-X + .15, -9.5), (9.5, X - .15))]
    for a, b in ((-X, -9.5), (-9.5, 9.5), (9.5, X)): ceiling(W, TR, a, b, y0, y1, z + h, 2.2)
    parapet(W, TR, -X, X, y0, y1, z + h + .12, CREAM, TEAL, 1.0); quoins(W, TE, [(x, y) for x in (-X, X) for y in (y0, y1)], z, z + h, CREAM, RED)
    t.cbox(0, y0 + .4, z + h + 2.2, 17, 1.2, 4.2, "f0dfbe", .1); [t.cbox(0, y0 + .2, z + h + 4.3 + k * .5, 15 - k * 4, 1.3, .5, (TEAL, CREAM, TEAL)[k], .04) for k in range(3)]
    board(t, "THE LAST RUNWAY", 0, y0 - .3, z + h + 2.6, 15, 1.7, NAVY, GOLD); t.text("AIRCRAFT BOUGHT, SOLD AND FORGIVEN", 0, y0 - .24, z + h + 1.2, .5, TEAL, "-y", fit=14)
    for s in (-1, 1):                                      # a pair of gilt wings over the door
        for k in range(6): t.surface([[(s * (.3 + k * .12), y0 - .5 + d, z + h + 5.5 + k * .24), (s * (4.4 - k * .42), y0 - .5 + d, z + h + 6.4 + k * .34), (s * (4.1 - k * .42), y0 - .5 + d, z + h + 5.9 + k * .34)] for d in (0, .12)], GOLD if k % 2 else AMBER)
        for k in range(3): column(m, s * (3.2 + k * 2.6), y0 - 2.6, 0, 4.3, .26, CREAM)
        [W.hard(s * (3.2 + k * 2.6), y0 - 2.6, 0, .6, .6, 4) for k in range(3)]
    m.cbox(0, y0 - 1.6, 4.5, 18.6, 3.0, .4, CREAM, .05); m.box(0, y0 - 3.14, 4.5, 18.6, .08, .3, TEAL)
    with W.place(0, 0, z + .02):
        # hall: departures, an information desk and a biplane overhead
        m.cbox(0, -97.5, .5, 5, 1.2, 1.0, NAVY, .08); m.cbox(0, -97.5, 1.04, 5.3, 1.5, .1, TEAK, .03); W.hard(0, -97.5, 0, 5.2, 1.4, 1.1); board(m, "INFORMATION", 0, -98.15, .62, 3.4, .5, TEAL, CREAM)
        person(W, "Info_Opal", (0, -96.3, 0), 180, SERVE, "idle", ["Arrivals: three hundred and something. Departures: none. Until you came along.", "Get a salvage licence in the west wing. Then go and unbolt something.", "The Duchess is in the hangar, over to the east. Be kind to her."], "Opal, information", Shirt=6, Outer=3, OuterColor=TEAL, Coat="447873", Cut=2, Hair="a34a28", Skin="ffc99c", Neck=3)
        m.cbox(-5.6, -88.45, 3.0, 6.0, .16, 3.0, INK, .03); m.text("DEPARTURES", -5.6, -88.56, 4.2, .34, "g:ffd98a", "-y")
        for k, (a, b) in enumerate((("LISBON", "RETIRED"), ("CAIRO", "RETIRED"), ("THE MOON", "OPTIMISTIC"), ("LUNCH", "BOARDING"))): m.text(a, -7.2, -88.56, 3.6 - k * .5, .24, "g:8fe9d2", "-y", fit=2.2); m.text(b, -4.2, -88.56, 3.6 - k * .5, .24, "g:ff9a6a", "-y", fit=2.2)
        W.thing("say", (-5.6, -89.6, 1.5), "Read the departures board", words=["Lunch is boarding. Everything else has been delayed since the war.", "The Moon is listed as 'optimistic'."], reach=2.4)
        for k in range(4): bench(W, TE, -5.5 + (k % 2) * 11, -93.4 - (k // 2) * 10.4, 0, 180 * (k // 2)); plant(W, TE, (-8.6, 8.6)[k % 2], (-89.2, -107)[k // 2], 0, 1.7, TEAL)
        chandelier(W, TR, -5.4, -100, h, 1.2, 1.5, 2.2, 13); chandelier(W, TR, 5.4, -100, h, 1.2, 1.5, 2.2, 13); W.light(0, -92, 3.6, 1.6, 12)
        bp = make("biplane", 3); W.node("HangingBiplane", bp, (2, -103.6, h - 3.3), 70); [m.rod((2 + q, -103.6, h - 1.8), (2 + q, -103.6, h), .02, INK, 4) for q in (-.5, .5)]
        # west wing: the licence office
        counter(W, TE, -18, -95, 0, 0, 6, .9, RED); board(m, "SALVAGE LICENCES", -18, -88.4, 3.9, 7, .7, RED, CREAM); [bookcase(W, TE, -22 + k * 2.6, -88.6, 0, 0, 2.4, 2.6) for k in range(4)]
        goal(W, "quiz", (-18, -96.2, 1.2), "Apply for a salvage licence", "Salvage licence", title="Registrar Pym", need=2, words="Three questions and a stamp. I do love the stamp.", reach=2.3, cheer=["THUNK. You are licensed to unbolt, haul, haggle and regret.", "No stamp. I am as sorry as you are. Possibly sorrier."],
             asks=[["Which bit keeps an aeroplane up?", ["The wings", "The snacks", "Confidence"], 0, ["The wings! You are ahead of most applicants.", "Only for the passengers.", "That is the pilots."]], ["Something falls off. You say...", ["\"That was not me\"", "\"Forty dollars\"", "\"Aaagh\""], 1, ["It is always you.", "Forty dollars! A natural.", "Honest, but unprofitable."]], ["You find a very old aeroplane that could fly again. You...", ["Sell it for spoons", "Fix it"], 1, ["I shall pretend I did not hear that.", "Fix it. Good. See the hangar. Her name is the Duchess."]]])
        person(W, "Registrar_Pym", (-18, -93.8, 0), 180, SERVE, "idle", ["Your licence covers anything that does not have a person in it.", "Parts go to Wing and a Prayer on Salvage Row. They pay cash and compliments."], "Pym, registrar", Shirt=6, Outer=6, OuterColor="6d3558", Coat="fff4da", Cut=7, Hair="a8a2a1", Skin="d88e61", Specs=1)
        table(W, TE, -22.4, -103.6, 0, 0, 3, 1.4, TEAK, NAVY); [m.box(-23.4 + k * .5, -103.6 + .2 * (k % 2), .84 + .04 * k, .34, .46, .08 + .05 * k, (CREAM, CANVAS)[k % 2], tilt_z=k) for k in range(4)]; case(W, TE, -14, -104, 0, 2.4); p_ = W.pen(TE); propeller(p_, -14, -104, 1.35, .42, 2, 0); picture(W, TE, -25.8, -98, 2.6, 90, 2.2, 1.5, 6); picture(W, TE, -9.75, -98, 2.6, -90, 1.6, 1.2, 10); rug(W, TE, -18, -99.2, .01, 0, 6, 3, RED)
        # east wing: the small museum
        for k, (x, y, kind, sc, txt) in enumerate(((14, -92, "super", .06, "Fast. Thirsty. Deaf"), (21.6, -92, "jumbo", .055, "Four engines, one kettle"), (14, -103.6, "boat", .11, "Boat, with ambition"), (21.6, -103.6, "bomber", .065, "Retired, knits now"))):
            case(W, TE, x, y, 0, 3.4, 3.0, 1.2, (NAVY, TEAL, RED, PLUM)[k]); mini = make(kind, k * 3); W.node(f"Model_{kind}", mini, (x, y, .95), 30 + k * 20); W.nodes[-1]["mat"] = W.nodes[-1]["mat"] @ Matrix.Scale(sc, 4); label(m, kind.upper(), x, y - 2.0, 0, "-y", 1.2, txt)
        m.cbox(18, -97.8, .3, 3, 3, .6, CREAM, .06); W.hard(18, -97.8, 0, 3, 3, 1.8); rot = Pen(); [(rot.rod((0, 0, 0), (.9 * cos(a), .9 * sin(a), 0), .12, STEEL, 8), rot.cyl(1.0 * cos(a), 1.0 * sin(a), -.14, .14, .2, GOLD, 10)) for a in (j * tau / 7 for j in range(7))]; rot.cyl(0, 0, -.2, .2, .34, RED, 12); rot.verts = [(x, z_, y) for x, y, z_ in rot.verts]; W.node("RadialEngine", rot, (18, -97.8, 1.9)); m.cyl(18, -97.6, .6, 1.9, .12, NAVY, 8); W.run("spin", node="RadialEngine", axis="z", rate=0.0, name="none")
        W.thing("toggle", (18, -99.9, 1.2), "Turn the radial engine", off="Let the engine rest", spin=[["RadialEngine", "z", 5.0]], words="Seven cylinders, one opinion.", sound="engine", reach=2.0)
        person(W, "Curator_Bex", (11.6, -97.8, 0), -60, HOLD, "idle", ["Everything in this room flew. Some of it on purpose.", "Press your ear to the jumbo. You can hear the trolley."], "Bex, curator", hold=clipboard, Shirt=4, Coat="447873", Cut=23, Hair="302428", Skin="73432f", Specs=6)
        for x in (-21, -14, 14, 21.6):
            for y in (-103, -93): brass_lamp(W, TR, x, y, h, 1.5, 10, .8)
        W.room("Terminal hall", -9.5, 9.5, y0, y1, -.5, 5.6); W.room("Licence office", -X, -9.5, y0, y1, -.5, 5.6); W.room("Museum of the air", 9.5, X, y0, y1, -.5, 5.6)
    # control tower: lift shaft, glass cab
    cx, cy, top = 36, -98, 17.0
    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)): m.box(cx + a * 3.2, cy + b * 3.2, top / 2, .7, .7, top, "f0dfbe"); W.hard(cx + a * 3.2, cy + b * 3.2, 0, .7, .7, top)
    for k in range(4):
        zz = 1.2 + k * 4
        for a, b, c, d in ((-1, 1, 1, 1), (-1, -1, -1, 1), (1, 1, 1, -1)): m.rod((cx + a * 3.2, cy + b * 3.2, zz), (cx + c * 3.2, cy + d * 3.2, zz + 3.4), .14, TEAL, 6); m.rod((cx + c * 3.2, cy + d * 3.2, zz), (cx + a * 3.2, cy + b * 3.2, zz + 3.4), .14, TEAL, 6)
        [m.box(cx + a * 3.2, cy, zz + 3.6, .5, 6.4, .3, RED) for a in (-1, 1)]
    m.slabs(cx - 4, cx + 4, cy - 4, cy + 4, 0, .06, STONE); lift(W, TE, cx, cy - 1.6, 2.2, top, "Call the tower lift")
    deck(W, TE, cx - 6.5, cx + 6.5, cy - 6, cy + 6.5, top, .4, [(cx - 1.2, cx + 1.2, cy - 2.8, cy - .4)], TEAK, edge=CREAM, cell=1.6)
    big = lambda n, L: [win(L * (k + .5) / n, L / n - .5, .8, 2.7, bars=1) for k in range(n)]
    box4(TE, cx - 5, cx + 5, cy - 4.6, cy + 5, top, 3.1, s=big(4, 10), n=[win(1.6, 2.2, .8, 2.7), way(5, 1.6, "BalconyDoor", RED, "balcony door", 2.4), win(8.4, 2.2, .8, 2.7)], e=big(4, 9.6), west=big(4, 9.6), out=TEAL, inn=CREAM, mull=CREAM, dado=NAVY)
    rails(W, TE, [(cx - 6.4, cy - 5.9), (cx + 6.4, cy - 5.9), (cx + 6.4, cy + 6.4), (cx - 6.4, cy + 6.4)], top, CREAM, closed=True); ceiling(W, TR, cx - 5, cx + 5, cy - 4.6, cy + 5, top + 3.1, 2); hip(W, TR, cx, cy + .2, top + 3.2, 10, 9.6, 1.6, RED, 1.2, .8); t.rod((cx, cy, top + 5), (cx, cy, top + 8.4), .07, STEEL, 6); t.ball(cx, cy, top + 8.5, .2, "g:ff6a4a", 8, 5)
    with W.place(cx, cy, top + .01):
        for s in (-1, 1): console(W, TE, s * 3.9, 2.0, 0, -90 * s, 4, NAVY, seed=5 + s)
        q = W.pen(TE); q.disc(-3.3, 2.0, 1.16, .01, .01, INK, "z", 4); q.cyl(3.0, -3.6, 0, 1.0, .5, TEAL, 14); q.cyl(3.0, -3.6, 1.0, 1.04, .46, "g:1f5f6f", 18); sw = Pen(); sw.box(.22, 0, 0, .44, .03, .02, "g:8fe9d2"); W.node("Radar", sw, (3.0, -3.6, 1.06)); W.run("spin", node="Radar", axis="y", rate=2.2, name="radar"); W.hard(3, -3.6, 0, .9, .9, 1)
        goal(W, "scene", (-2.7, 2.2, 1.3), "Talk the pilot down", "Control tower", length=17, spots=[[cx - 2, cy + 8, top + 2]], title="", reach=1.9, steps=[[0, "sound", "buzz"], [.4, "say", "Radio", "Tower, this is Goose One with a party of forty. Request permission to land on everything."], [4.6, "say", "Tower Winnie", "Goose One, you are geese. Over."], [8.2, "say", "Radio", "Affirmative, tower. Very hungry geese. Over."], [11.6, "say", "Tower Winnie", "Cleared for the pond, Goose One. Mind the tortoise."], [12.2, "act", "Tower_Winnie", "cheer"], [14.6, "say", "Radio", "Honk. Out."], [14.6, "sound", "horn"]])
        person(W, "Tower_Winnie", (-2.2, 3.6, 0), 30, STAND, "idle", ["I have cleared more geese than aeroplanes. Geese say thank you.", "That yoke? It came off the first airliner that ever landed here. It is my hat stand."], "Winnie, tower controller", Coat="daa445", Shirt=13, Cut=20, Hair="302428", Skin="935940", Specs=1)
        W.thing("scope", (0, 3.9, 1.3), "Look through the telescope", turn=20.0, reach=1.5); q.rod((0, 4.2, 0), (0, 4.2, 1.25), .04, GOLD, 6); q.rod((0, 3.9, 1.22), (0, 4.6, 1.36), .07, GOLD, 8)
        y = Pen(); y.rod((0, 0, -.5), (0, 0, 0), .05, INK, 7); y.strand([(-.3, 0, .3, .035), (-.34, 0, .05, .035), (-.18, 0, -.02, .035), (.18, 0, -.02, .035), (.34, 0, .05, .035), (.3, 0, .3, .035)], INK, 6); y.disc(0, -.03, 0, .09, .06, GOLD, "y", 10); W.node("Find_Yoke", y, (-4.2, -3.4, 1.5)); q.cyl(-4.2, -3.4, 0, 1.0, .28, TEAK, 10); W.hard(-4.2, -3.4, 0, .6, .6, 1)
        W.thing("find", (-4.0, -3.2, 1.5), "Take the old control yoke", node="Find_Yoke", item="yoke", title="Winnie, tower controller", words="For the Duchess? Take it. My hat can go on the floor. It is a flying hat, it will cope.", reach=1.9); pendant(W, TR, 0, 1.4, 3.1, .5, 1.4, 8, RED)
        W.room("Control tower", -5, 5, -4.6, 5, -.5, 4)


# ---------------------------------------------------------------- salvage row
def part(name, p, x, y, z, turn=0):
    W.node(name, p, (x, y, z), turn)


def rudder_pen(c=RED):
    p = Pen(); p.surface([[(-.06, 0, 0), (.06, 0, 0), (.06, -1.1, .1), (-.06, -1.1, .1)], [(-.05, -.2, 1.7), (.05, -.2, 1.7), (.05, -.95, 1.9), (-.05, -.95, 1.9)]], c); return p


def shops():
    m, t = W.pen(SH), W.pen(SR)
    y0, y1, z, h = -58, -44, .15, 4.6
    units = [(-84, -67.4, "WING & A PRAYER", TEAL, RED), (-67.4, -50.6, "FUSELAGE FURNITURE", "c9905a", NAVY), (-50.6, -34, "THE CAPTAIN'S CLOSET", BRICK, TEAL)]
    m.slabs(-84.4, -33.6, y0 - .4, y1 + .4, 0, z - .03, STONE); m.slabs(-84.4, -33.6, y0 - 3, y0 - .4, 0, .08, "cfc4ab")
    for k, (a, b, name, hue, aw) in enumerate(units):
        mid = (a + b) / 2
        wall(W, SH, (a, y0), (b, y0), z=z, h=h, out=hue, mull=CREAM, holes=[win(3.6, 4.2, .6, 3.1, bars=3), way((b - a) / 2 + 1.0, 2.0, f"Shop{k}Door", aw, "shop door", 2.7), win(b - a - 3.0, 3.6, .6, 3.1, bars=3)]); wall(W, SH, (b, y1), (a, y1), z=z, h=h, out=hue, holes=[win(5, 2, 1.6, 3.2), win(12, 2, 1.6, 3.2)])
        awning(m, a + .8, b - .8, y0 - .2, z + 3.95, aw, CREAM, 1.5); board(m, name, mid, y0 - .3, z + 4.35, 12, .8, NAVY, GOLD)
        planks(W, SH, a + .12, b - .12, y0 + .15, y1 - .15, z + .01, (TEAK, CLAY, "a5673f")[k]); ceiling(W, SR, a, b, y0, y1, z + h, 2.0); parapet(W, SR, a, b, y0, y1, z + h + .12, CREAM, aw, 1.2 + .5 * (k == 1)); W.room(name.title().replace("'S", "'s"), a, b, y0, y1, -.5, 5)
        for x in (a + 4.4, b - 4.4):
            for y in (-54.4, -47.8): pendant(W, SR, x, y, z + h, 1.0, 1.4, 8, aw)
    wall(W, SH, (-84, y1), (-84, y0), z=z, h=h, out=TEAL, holes=[win(7, 3, 1.1, 3.2)]); wall(W, SH, (-34, y0), (-34, y1), z=z, h=h, out=BRICK, holes=[win(7, 3, 1.1, 3.2)])
    for x in (-67.4, -50.6): wall(W, SH, (x, y0), (x, y1), z=z, h=h, both=True, holes=[arch(10.5, 2)])
    quoins(W, SH, [(x, y) for x in (-84, -34) for y in (y0, y1)], z, z + h)
    with W.place(0, 0, z + .02):
        # parts shop: sell the haul, buy what the Duchess needs
        counter(W, SH, -79.4, -49.6, 0, 0, 5, .9, TEAL); m.cbox(-78, -49.6, 1.42, .7, .5, .5, GOLD, .06); m.box(-78, -49.87, 1.5, .5, .04, .2, CREAM)
        goal(W, "sell", (-79.4, -50.8, 1.2), "Sell your salvage", "First sale", after=1, title="Magda, Wing and a Prayer", words="%d pieces, all genuine, some still warm. Call it %s.", empty="Your bag is empty. The yard is full. You see where I am going with this.", reach=2.4)
        person(W, "Magda_Parts", (-79.4, -48.3, 0), 180, SERVE, "idle", ["If it flew, I buy it. If it fell off, I buy it cheaper.", "The Duchess needs an engine cowl, a rudder, a propeller, a wheel and a steering yoke. I only have two of those.", "There is a propeller coming up at the auction. Take money. Take a hat."], "Magda, Wing and a Prayer", Shirt=13, Coat="bd3f2d", apron="536663", Cut=16, Hair="61372b", Skin="e7a777")
        for j in range(3):
            for s, x0 in ((0, -83.0),): m.box(x0 + 5.2, -44.7, .5 + j * .85, 10, .7, .07, TEAK); [(m.cyl(x0 + .8 + i * 1.0, -44.7, .54 + j * .85, .8 + j * .85, .26, (STEEL, RED, GOLD, TEAL)[(i + j) % 4], 10) if (i + j) % 3 else m.box(x0 + .8 + i * 1.0, -44.7, .72 + j * .85, .6, .5, .36, (AMBER, NAVY, CREAM)[i % 3])) for i in range(10)]
        W.hard(-77.8, -44.7, 0, 10, .8, 2.6)
        p = Pen(); hull(p, [(-1.0, .75, .75, 0), (-.3, .95, .95, 0), (.5, .95, .95, 0), (.75, .78, .78, 0)], RED, 16); p.ring(0, .75, 0, .76, .08, GOLD, "y", 16); p.disc(0, .6, 0, .72, .05, INK, "y", 14); part("Buy_Cowl", p, -70.4, -55, 1.35, 180); m.cbox(-70.4, -55, .2, 2.0, 2.0, .4, TEAK, .04); W.hard(-70.4, -55, 0, 2, 2, 2.2)
        goal(W, "buy", (-71.6, -53.8, 1.3), "Buy the engine cowl", "Parts bought", after=2, cost=220, item="cowl", node="Buy_Cowl", title="Magda, Wing and a Prayer", words="One engine cowl, one careful owner. He was careful for about a minute.", reach=2.2)
        part("Buy_Rudder", rudder_pen(), -76.6, -56.6, .62, 90); m.cbox(-76.0, -56.6, .3, 2.2, .9, .6, NAVY, .05); W.hard(-76, -56.6, 0, 2.2, .9, 2.4)
        W.thing("buy", (-76.2, -55.4, 1.3), "Buy the rudder", after=2, cost=160, item="rudder", node="Buy_Rudder", title="Magda, Wing and a Prayer", words="A rudder. It steers left, right, and occasionally both.", reach=1.9); label(m, "WE BUY ANYTHING", -82.2, -55.8, 0, "-y", 1.4, "Except the geese")
        # furniture made of aeroplanes
        with W.place(-62.8, -50, 0, 0):                    # engine armchair
            q = W.pen(SH); hull(q, [(-.2, 1.0, 1.0, 1.15), (.8, 1.05, 1.05, 1.15), (1.15, .9, .9, 1.15)], ALU, 18); q.disc(0, -.16, 1.15, .86, .1, RED, "y", 16); q.ring(0, -.22, 1.15, .95, .1, GOLD, "y", 18); q.cbox(0, -.5, .5, 1.3, .9, .26, RED, .1); q.cbox(0, -.2, 1.0, 1.2, .24, .9, RED, .1); q.cyl(0, .4, 0, .2, .7, INK, 14); W.hard(0, .4, 0, 2, 1.6, 2)
            goal(W, "seat", (0, -.6, .72), "Sit in the engine armchair", "Engine armchair", turn=180.0, reach=2.0)
        with W.place(-57, -54, 0, 20): q = W.pen(SH); q.surface([[(-2, .6, .8), (-2, -.5, .8), (2.2, -.2, .8), (2.2, .4, .8)], [(-2, .6, .86), (-2, -.5, .86), (2.2, -.2, .86), (2.2, .4, .86)]], ALU); [q.rod((x, 0, 0), (x * .9, 0, .8), .07, RED, 7) for x in (-1.4, 1.5)]; W.hard(0, 0, 0, 4, 1, .9); [chair(W, SH, x, 1.0, 0, 0, NAVY) for x in (-1, .8)]; feast(q, 0, 0, .87, 2.6, 4)
        fan = Pen(); propeller(fan, 0, 0, 0, 1.5, 4); fan.verts = [(x, z_, y) for x, y, z_ in fan.verts]; W.node("PropFan", fan, (-59, -50, 3.9)); t.rod((-59, -50, 4.3), (-59, -50, 5.0), .04, GOLD, 6); W.run("spin", node="PropFan", axis="y", rate=2.4, name="fan")
        W.thing("toggle", (-52.2, -51, 1.4), "Turn the propeller fan up", off="Turn the fan down", boost=["fan", 6.0], words="Hold on to your receipt.", sound="propeller", reach=1.9); m.cbox(-50.75, -51, 1.4, .1, .3, .4, GOLD, .02)
        for k in range(2):                                 # airline seats and a drinks trolley lamp
            x = -64.6 + k * 3.4; m.cbox(x, -46.2, .5, 2.2, .7, .2, (TEAL, PLUM)[k], .05); [m.cbox(x + s * .55, -45.85, 1.0, .95, .18, .95, (TEAL, PLUM)[k], .08) for s in (-1, 1)]; [m.box(x + s * 1.1, -46.2, .66, .1, .6, .1, ALU) for s in (-1, 0, 1)]; [m.rod((x + s, -46.2, 0), (x + s, -46.2, .45), .05, ALU, 6) for s in (-.9, .9)]; W.hard(x, -46, 0, 2.3, .9, .6); seat(W, x - .5, -46.3, .62)
        m.cbox(-54, -45.4, .6, .8, .5, 1.2, ALU, .04); lampshade(m, -54, -45.4, 1.2, 1.5); W.light(-54, -46, 1.9, .9, 5); W.hard(-54, -45.4, 0, .8, .5, 1.3)
        clock = Pen(); clock.disc(0, 0, 0, .7, .08, ALU, "y", 20); clock.disc(0, -.05, 0, .56, .04, CREAM, "y", 20); [clock.rod((0, -.09, 0), e, .025, INK, 4) for e in ((.3, -.09, .16), (-.05, -.09, .44))]; W.node("CowlClock", clock, (-62.8, -44.3, 3.2))
        person(W, "Maker_Florian", (-55.4, -48.8, 0), 160, WAVE, "wave", ["Why throw away a wing when you can eat soup off it?", "That armchair has eleven thousand hours on it. Very broken in."], "Florian, furniture maker", Shirt=4, Coat="daa445", apron="1a3958", Cut=13, Hair="e1ae5e", Skin="f2b98f", beard=1)
        # uniforms
        flying = [("Fly_Plain", dict(Coat="536663", Shirt=13, Cut=3, Knit=BRICK)), ("Fly_Captain", dict(Shirt=6, Outer=6, OuterColor=NAVY, Coat="fff4da", Pants=NAVY, Leg=3, Hat=2, HatColor=NAVY, Trim="f4c668")), ("Fly_Ace", dict(Coat="81513c", Outer=7, OuterColor="81513c", Pants="664633", crest=goggles(), Neck=3)), ("Fly_Cabin", dict(Shirt=6, Outer=3, OuterColor=RED, Coat="fff4da", skirt=(.5, .05, RED), Cut=19, Neck=3)), ("Fly_Rocket", dict(Coat=ALU, Pants=ALU, gloves=RED, ShoeColor=RED, sash=RED, crest=lambda h_: (h_.lathe([(-.14, .36, .36), (.2, .42, .42), (.42, .3, .3), (.52, .08, .08), (.8, .01, .01)], GOLD, 14), h_.oval(0, .2, .16, .32, .26, .22, "s:3d6f86", n=12, m=6))))]
        n = costumes(W, (-38.2, -45.0, 0), 180, flying)
        mirror(W, SH, -38.2, -45.8, 0, 0, n, ["ground clothes", "a captain's uniform", "a flying ace's leathers", "a 1928 cabin uniform", "a rocket suit"], ["Ground clothes. Sensible. Earthbound.", "A captain. You have an urge to mention the weather in Lisbon.", "Leather, goggles, scarf. The scarf does most of the flying.", "Cabin crew. You can now point at two exits at once.", "A rocket suit from a film nobody finished. Please do not light it."], "Pilot's uniform", "Try on a uniform", "The Captain's Closet")
        for k in range(3): clothes_rail(W, SH, -47.6 + k * 4.0, -56.6, 0, 0, 2.6, 20 + k) if k != 1 else None
        counter(W, SH, -45.6, -48.4, 0, 0, 4, .8, BRICK); [(m.cyl(-47 + k * .7, -48.4, 1.12, 1.16, .24, NAVY, 14), m.cyl(-47 + k * .7, -48.4, 1.16, 1.34, .17, (NAVY, CREAM, RED)[k % 3], 12)) for k in range(5)]; person(W, "Tailor_Henri", (-45.6, -47.2, 0), 180, SERVE, "idle", ["Four gold stripes is a captain. Five is a waiter with ambition.", "The moustache is extra."], "Henri, outfitter", Shirt=6, Outer=3, OuterColor=BRICK, Coat="fff4da", beard=2, Skin="ffc99c", Hair="302428", Cut=7)
        rug(W, SH, -38.2, -49.4, .01, 0, 4, 3, NAVY); plant(W, SH, -35, -56.6, 0); armchair(W, SH, -35.4, -51.6, 0, -90, TEAL); picture(W, SH, -42.8, -44.3, 2.6, 0, 1.4, 1.1, 3); bench(W, SH, -60, -59.8, -.1, 0); bench(W, SH, -44, -59.8, -.1, 0)
    W.room("Salvage Row", -90, -32, -84, -58.2, -1, 6)


def scrapyard():
    m = W.pen(SCR)
    r = random.Random(6)
    cx, cy = -112, -34
    m.cbox(cx, cy, .5, 5, 5, 1.0, STONE, .1); m.cyl(cx, cy, 1, 7.2, 1.2, AMBER, 14); [m.cyl(cx, cy, 2.4 + k * 2.4, 3.2 + k * 2.4, 1.24, INK, 14) for k in range(2)]; W.hard(cx, cy, 0, 5, 5, 1.1); W.hard(cx, cy, 1, 2.4, 2.4, 7)
    rig = jib(W, SCR, "Scrap", cx, cy, 8.2, 22, AMBER, TEAL, 1.0, 40)
    loads = []
    for k, (x, y) in enumerate(((-98, -24), (-106, -17), (-97, -40))):
        p = Pen(); c = (TEAL, AMBER, PLUM)[k]; hull(p, [(-1.6, .9, .9, 1.0), (1.6, 1.0, 1.0, 1.0)], c, 12); p.surface([[(.6, -1, .9), (3.2, -.6, 1.2), (3.2, .3, 1.25), (.6, .9, 1.0)], [(.6, -1, 1.1), (3.2, -.6, 1.34), (3.2, .3, 1.4), (.6, .9, 1.2)]], ALU); p.disc(-1.2, 0, .5, .5, .3, INK, "x", 12); [p.box(q * .5, 1.0, 1.4, .3, .1, .3, GLAZE) for q in (-1, 0, 1)]
        n = f"Wreck_{k}"; W.node(n, p, (x, y, 0), k * 50); loads.append(n)
    # the crusher
    kx, ky = -124, -24
    m.cbox(kx, ky, .4, 6.4, 5.4, .8, INK, .08); [m.cbox(kx + s * 2.9, ky, 2.4, .6, 5.2, 4.8, RED, .06) for s in (-1, 1)]; m.cbox(kx, ky + 2.5, 2.4, 6, .5, 4.8, RED, .06); W.hard(kx, ky, 0, 6.4, 5.4, 4.8); [m.rod((kx + a * 2.7, ky + b * 2.3, .8), (kx + a * 2.7, ky + b * 2.3, 6.6), .16, STEEL, 8) for a in (-1, 1) for b in (-1, 1)]; m.cbox(kx, ky, 6.8, 6.4, 5.2, .7, AMBER, .08); board(m, "THE WAFFLE IRON", kx, ky - 2.75, 6.8, 6.2, .7, RED, CREAM)
    p = Pen(); p.cbox(0, 0, .3, 4.9, 4.3, .6, AMBER, .05); [p.box(-2 + k * 1.0, 0, -.08, .5, 4.1, .2, INK) for k in range(5)]; p.cyl(0, 0, .6, 2.0, .5, CHROME, 12); W.node("CrusherPlate", p, (kx, ky, 4.9))
    goal(W, "crane", (cx + 3.6, cy - 3.4, 1.2), "Feed the crusher", "Scrap crane", **rig, loads=loads, tops=[2.1, 2.1, 2.1], spots=[[kx - 1.0, ky - .2, .8], [kx + .9, ky + .2, .9], [kx, ky, 1.7]], span=[6.0, 21.0], carry=8.0, turn=-60.0, eye=4.0, title="Gus, crane yard", words="Three wrecks, one waffle iron. Pick them up and drop them in the red box.", cheer="All in! Now pull the lever on the Waffle Iron. I cannot watch. I always watch.", reach=2.2)
    console(W, SCR, cx + 3.6, cy - 2.4, 0, 0, 1.4, TEAL, seed=3)
    cube = Pen(); cube.cbox(0, 0, .75, 1.5, 1.5, 1.5, STEEL, .05); [cube.box(r.uniform(-.6, .6), r.uniform(-.6, .6), r.uniform(.2, 1.3), .5 + .9 * (k % 2), .4 + .9 * (k % 3 == 0), .16, (TEAL, AMBER, PLUM, RED)[k % 4], tilt_z=k) for k in range(12)]; W.node("ScrapCube", cube, (kx, ky - 4.3, 0), 12, hide=True)
    m.cyl(kx + 4.6, ky - 3.2, 0, 1.0, .14, NAVY, 8); lev = Pen(); lev.rod((0, 0, 0), (0, 0, .7), .05, STEEL, 6); lev.ball(0, 0, .76, .11, RED, 8, 5); W.node("CrushLever", lev, (kx + 4.6, ky - 3.2, 1.0))
    goal(W, "scene", (kx + 4.6, ky - 4.0, 1.3), "Pull the crusher lever", "Crusher", length=13, spots=[[kx, ky - 1, 2.0], [kx, ky - 4, 2]], title="", reach=1.9, steps=[[0, "turn", "CrushLever", "z", -70, .5], [.1, "sound", "horn"], [.8, "say", "Gus", "Fingers, hats, sandwiches clear!"], [1.4, "move", "CrusherPlate", [0, 0, -3.0], 2.4], [1.4, "sound", "servo"], [3.6, "sound", "boom"], [3.6, "fx", "sparks", 0], [4.6, "sound", "clunk"], [5.4, "move", "CrusherPlate", [0, 0, 3.0], 2.0], [7.6, "show", "ScrapCube"], [7.6, "fx", "confetti", 1], [7.6, "say", "Gus", "A perfect cube. That was a drinks trolley, a tail fin and most of a Tuesday."]])
    person(W, "Gus_Scrap", (-107.6, -40.4, 0), -20, WAVE, "wave", ["I crush what cannot be mended. I have been wrong twice. I keep their photographs.", "There is a good nose wheel on top of my tyre stack. Take it. It only makes me sad."], "Gus, crane yard", crest=hardhat(AMBER), **{**HIVIS, "Skin": "ad6849", "beard": 1})
    for k in range(15):                                    # tyres and heaps of tin
        x, y = -126 + (k % 5) * 1.5, -48 - (k // 5) * 1.5; [m.ring(x, y, .22 + j * .4, .5, .21, INK, "z", 12) for j in range(1 + k % 4)]
    W.hard(-123, -49.5, 0, 7.6, 4.6, 1.5)
    p = Pen(); p.disc(0, 0, 0, .45, .3, INK, "x", 16); p.disc(0, 0, 0, .22, .34, GOLD, "x", 10); W.node("Find_Wheel", p, (-118.6, -49.0, .46)); W.thing("find", (-118.2, -49.0, .9), "Take the nose wheel", node="Find_Wheel", item="wheel", title="Gus, crane yard", words="She is a good wheel. Round on all sides.", reach=2.2)
    for k in range(5):
        x, y = -98 - (k % 2) * 5, -66 + k * 2.0
        for j in range(9): m.box(x + r.uniform(-1.6, 1.6), y + r.uniform(-1.2, 1.2), .25 + j * .13, r.uniform(.8, 2.4), r.uniform(.4, 1.2), .1, (ALU, TEAL, RED, CREAM, STEEL)[j % 5], tilt_z=r.uniform(0, 3), tilt_y=r.uniform(-.4, .4))
        W.hard(x, y, 0, 2.6, 2, 1.2)
    board(m, "GUS & SONS SCRAP. NO SONS.", -100, -75, 3.4, 10, .9, RED, CREAM); [(m.cyl(-100 + s * 4.6, -75, 0, 3, .1, TEAK, 7), W.hard(-100 + s * 4.6, -75, 0, .3, .3, 3)) for s in (-1, 1)]; crates(W, SCR, -94, -52, 0, 4, 4); W.light(-110, -44, 6, 2, 20, "ffe2a8", night=True)
    W.room("Scrapyard", -134, -90, -78, 2, -1, 8)


# ---------------------------------------------------------------- walk-in fuselages
def lined(zone, rows, n, paint, solid=lambda j, i: True, inn=CREAM, gap=.14, top=None):
    """Outer skin, inner lining and collision for a hull you can stand in. top: pen for segments of the upper half."""
    up = W.pen(top) if top else W.pen(zone)
    side = lambda i: i in range(2, n // 2 - 2)
    skin(W.pen(zone), rows, n, lambda j, i: None if top and side(i) else paint(j, i)); skin(W.pen(zone), rows, n, lambda j, i: None if (top and side(i)) or not paint(j, i) or split(paint(j, i))[0] == "c" else inn, gap)
    if top:
        skin(up, rows, n, lambda j, i: paint(j, i) if side(i) else None); skin(up, rows, n, lambda j, i: inn if side(i) and paint(j, i) else None, gap)
    skin(W.col, rows, n, lambda j, i: INK if paint(j, i) and solid(j, i) else None)


def jumbo():
    """The Layover: check-in, cafe, four rooms, a lounge in the hump and the flight deck."""
    zc, R, N = 5.6, 3.3, 20
    fl, up = zc - 1.5, zc + 1.55
    with W.place(2, -30, 0, 90):
        m, t = W.pen(JU), W.pen(JR)
        ys = [-30, -27, -24.3] + [-21.6 + .9 * k for k in range(48)] + [23, 25, 27, 28.6, 29.6, 30.4]
        shape = lambda y: (R, R, zc) if -21.6 <= y <= 20.8 else ((R * max(.1, 1 - ((-21.6 - y) / 9) ** 1.3 * .9), R * max(.1, 1 - ((-21.6 - y) / 9) ** 1.3 * .88), zc + (-21.6 - y) * .2) if y < 0 else (R * max(.04, (1 - ((y - 20.8) / 9.7) ** 2)) ** .55, R * max(.04, (1 - ((y - 20.8) / 9.7) ** 2)) ** .55, zc - (y - 20.8) * .05))
        rows = [(y, *shape(y)) for y in ys]
        at_ = lambda j: (ys[j] + ys[j + 1]) / 2
        doors = lambda j, i: (i in (9, 10, 11) and 15.2 < at_(j) < 17.1) or (i in (0, 19, 18) and -17.2 < at_(j) < -15.3)

        def paint(j, i):
            y = at_(j)
            if doors(j, i): return None
            if 7.2 < y < 22 and 2 <= i <= 7: return None   # open into the hump
            if i in (0, 9) and -20 < y < 20 and j % 2: return CLEAR
            return tint(WHITE if i < 10 else ALU, 1 - .03 * (j % 3)) if i not in (10, 19) else RED
        lined(JU, rows, N, paint, lambda j, i: not doors(j, i), top=JR)
        hrows = [(4.4, 1.2, .5, zc + 2.8), (6.6, 2.3, 1.7, zc + 2.3)] + [(7.4 + .95 * k, 2.68, 2.75, zc + 2.15) for k in range(13)] + [(20.6, 2.5, 2.4, zc + 2.0), (22.6, 2.1, 1.75, zc + 1.7), (24.4, 1.5, 1.15, zc + 1.3), (26, .5, .4, zc + .9)]
        hp = lambda j, i: None if hrows[j][3] + hrows[j][2] * sin((i + .5) * tau / 16) < zc + 1.5 and 6 < hrows[j][0] < 22 else (CLEAR if (i in (0, 7) and 2 <= j < 14 and j % 2) or (j in (15, 16) and i in (1, 2, 3, 4, 5, 6)) else WHITE if i not in (0, 7) else RED)
        skin(t, hrows, 16, hp); skin(t, hrows, 16, lambda j, i: CREAM if hp(j, i) == WHITE else None, .1); skin(W.col, hrows, 16, lambda j, i: INK if hp(j, i) else None)
        for s, f in ((-1, "-x"), (1, "+x")): m.text("THE LAYOVER", s * (R - .12), -5, zc + 1.45, 1.1, RED, f, fit=13)
        # wings, engines, tail and wheels
        foil(m, R * .9, 25, 9, 12, -7, 3.4, zc - 2.0, zc - .2, .5, .14, ALU); foil(m, 1.2, 10, -21.5, 6, -27, 2.2, zc + 1.4, zc + 2.0, .2, .08, ALU); fin(m, 0, -17, 9, -25, 4, zc + 2.6, zc + 12, .24, RED); m.disc(.3, -24.4, zc + 8.4, 1.5, .1, CREAM, "x", 18); m.disc(-.3, -24.4, zc + 8.4, 1.5, .1, CREAM, "x", 18)
        for x, y in ((9, 4.8), (17, -.6)): [pod(m, s * x, y, zc - 3.2, 1.35, 5.6, RED if x < 10 else CREAM) for s in (-1, 1)]
        wheels(m, [(0, 22, zc - 2.6, 1), (-3.2, -2, zc - 1.9, 2), (3.2, -2, zc - 1.9, 2)], .7); [W.hard(x, y, 0, 1.6, 3 if x else 1.2, 2.4) for x, y in ((0, 22), (-3.2, -2), (3.2, -2))]
        # floors
        planks(W, JU, -2.9, 2.9, -21.6, 20.8, fl, TEAK, across=True, width=.9); W.pen(JU)
        hole = (.95, 2.2, 7.5, 12.2)
        deck(W, JR, -2.6, 2.6, 7.2, 21.4, up, .12, [hole], CLAY, edge=None, cell=1.3); ceiling(W, JR, -2.9, 2.9, -21.6, 7.2, fl + 3.0, 0); m.box(0, 7.2, fl + 3.02, 5.8, .1, .2, TEAK)
        W.hard(0, 21.7, fl, 5.8, .3, 3.2)
        stairs(W, JU, -5.9 - 3.3 + 0, 16.2, 0, fl, 6, 1.9, -90, CREAM, RED, carpet=RED); [(m.box(-3.4, 16.2 + s * 1.1, fl + 1.2, .3, .14, 2.6, GOLD)) for s in (-1, 1)]; m.slabs(-3.5, -2.8, 15.2, 17.2, fl - .12, fl, CREAM); W.hard(-2.95, 16.2, fl - .2, .46, 2, .2); awning_box(m, -3.6, 16.2, fl + 2.6)

        def bulk(y, c=NAVY, gap=1.2, x=0.0, door_=None):
            for a, b in ((-2.9, x - gap / 2), (x + gap / 2, 2.9)):
                m.slabs(a, b, y - .05, y + .05, fl, fl + 3.0, CREAM); m.slabs(a, b, y - .07, y + .07, fl, fl + 1.0, c); W.hard((a + b) / 2, y, fl, b - a, .12, 3)
            m.slabs(x - gap / 2, x + gap / 2, y - .05, y + .05, fl + 2.3, fl + 3.0, CREAM); [m.box(x + s * gap / 2, y, fl + 1.15, .08, .2, 2.3, TEAK) for s in (-1, 1)]; m.box(x, y, fl + 2.3, gap + .16, .2, .1, TEAK)
        bulk(13.2, RED, 1.4, -.7); bulk(7.0, TEAL, 1.4, -.7); bulk(-7.6, NAVY, 1.2)
        with W.place(0, 0, fl):
            # check-in
            counter(W, JU, 1.5, 17.4, 0, -90, 3.0, .7, RED, stools=0); person(W, "Host_Amelia", (2.4, 17.4, 0), 90, SERVE, "idle", ["Welcome to the Layover! Nobody has missed a connection in forty years. There are none.", "Breakfast is in the middle, beds at the back, pilots upstairs.", "To leave quickly, there is a slide."], "Amelia, hotel purser", scale=.97, Shirt=6, Outer=3, OuterColor=RED, Coat="fff4da", Hat=2, HatColor=RED, Skin="bf7651", Neck=3)
            rug(W, JU, -.9, 17.2, .01, 90, 3.2, 2, RED); board(m, "CHECK-IN", .9, 13.32, 2.6, 2.2, .4, NAVY, GOLD, "+y"); plant(W, JU, -2.2, 19.8, 0, 1.2); [m.cbox(-2.3 + k * .2, 14.1, .3 + .3 * (k % 2), .5, .8, .55, (TEAK, NAVY, RED)[k], .05) for k in range(2)]
            # cafe
            kitchen(W, JU, 1.9, -5.2, 0, -90, 3.8, TEAL, name="JumboStove", cups=False); counter(W, JU, .9, -2.6 - .4, 0, -90, 4.4, .6, TEAL)
            person(W, "Chef_Biscuit", (1.75, -2.4, 0), 90, SERVE, "cook", ["Chicken or fish? There is no fish. Let us be honest, there is no chicken.", "The tray is the best part. Nobody believes me until they try the tray."], "Chef Biscuit", scale=.95, apron=WHITE, chefhat=False, Hat=2, HatColor=TEAL, Shirt=4, Coat="447873", Skin="ffc99c")
            goal(W, "taste", (.2, -2.6, 1.2), "Order breakfast", "In-flight breakfast", items=["a full breakfast in eleven small foil boxes", "one perfect bread roll, hot as the sun", "a tomato juice. You never order it on the ground"], verb="You are served", reach=1.9)
            for k in range(4):
                y = 5.4 - k * 2.0
                for s in (-1, 1):
                    if s > 0 and k > 1: continue
                    m.cbox(s * 1.85, y, .72, 1.5, .7, .07, TEAK, .02); m.cyl(s * 1.85, y, 0, .7, .06, GOLD, 7); W.hard(s * 1.85, y, 0, 1.5, .7, .76)
                    for q in (-1, 1): m.cbox(s * 1.85, y + q * .68, .44, 1.4, .44, .14, (RED, NAVY)[k % 2], .05); m.cbox(s * 1.85, y + q * .86, .84, 1.4, .1, .7, (RED, NAVY)[k % 2], .04); W.hard(s * 1.85, y + q * .74, 0, 1.4, .4, .5)
                    m.spin(s * 2.2, y, .76, [(0, .05), (.1, .07)], WHITE, 8); seat(W, s * 1.6, y - .62, .58, turn=0.0, reach=1.5)
            guest(W, "Cafe_1", (-1.9, 2.78, 0), 0, SIT, "sip", solid=False); guest(W, "Cafe_2", (-1.9, 5.98 + .06, 0), 180, SIT, "idle", solid=False)
            # rooms
            for k in range(4):
                s, y = (-1, 1)[k % 2], -10.4 - (k // 2) * 5.0
                m.slabs(*sorted((s * .75, s * .85)), y - 1.0, y + 2.6, 0, 3.0, CREAM); m.slabs(*sorted((s * .73, s * .87)), y - 1.0, y + 2.6, 0, 1.0, (RED, TEAL)[k // 2]); W.hard(s * .8, y + .8, 0, .1, 3.6, 3); m.slabs(*sorted((s * .8, s * 2.9)), y - 2.35, y - 2.28, 0, 3.0, CREAM) if not (s > 0 and k > 1) else None
                if not (s > 0 and k > 1): W.hard(s * 1.85, y - 2.3, 0, 2.1, .1, 3)
                if s > 0 and k > 1: continue
                bed(W, JU, s * 1.9, y + 1.2, 0, 0, 1.5, (RED, NAVY, TEAL)[k], CREAM, lie=k != 0); m.box(s * 1.2, y - 1.9, .45, .5, .4, .9, TEAK); lampshade(m, s * 1.2, y - 1.9, .9, .7); W.light(s * 1.6, y, 2.3, .8, 4)
            goal(W, "seat", (-1.9, -9.5, .72), "Lie down in row 34", "Lie-flat bed", turn=180.0, reach=2.0); guest(W, "Sleeper", (1.9, -9.8, .62), 0, LIE, "still", solid=False); W.thing("say", (1.1, -11.2, 1.2), "Listen at the sleeping guest", words=["\"...and we will shortly be commencing our descent...\" He was a pilot. He still announces it."], reach=1.4)
            # back door and slide
            m.box(2.6, -17.3, 2.5, .5, .3, .16, "g:8fe9d2"); m.text("EXIT", 2.45, -14.9, 2.6, .24, "g:8fe9d2", "-x")
            toilet(W, JU, -2.2, -20.2, 0, 90); basin(W, JU, -.6, -21.1, 0, 0); plant(W, JU, 2, -20.4, 0, 1.2); picture(W, JU, 0, -7.72, 2.64, 180, .9, .5, 2)
        pts = [[3.2, -16.2, fl + .25], [3.3, -16.2, fl + .2], [10.6, -16.2, .5], [13, -16.2, .35]]
        sl = Pen()
        sl.surface([[(3.3, s * 1.0, fl - .1 - d), (10.8, s * 1.0, .28 - d), (13.4, s * 1.0, .2 - d)] for s, d in ((-1, 0), (1, 0), (1, .25), (-1, .25))], AMBER); [sl.strand([(3.3, s * 1.0, fl + .05, .24), (10.8, s * 1.0, .4, .24), (13.4, s * 1.0, .25, .24)], AMBER, 8) for s in (-1, 1)]; W.node("EvacSlide", sl, (0, -16.2, 0))
        mat = Pen(); mat.cbox(0, 0, 0, 1.0, 1.2, .1, RED, .03); W.node("SlideMat", mat, (3.0, -16.2, fl + .1), -90)
        goal(W, "trip", (2.0, -16.2, fl + 1.2), "Use the emergency slide", "Emergency slide", node="SlideMat", pts=pts, time=[0, 1.2, 3.1, 4.3], seat=[0, 0, 1.0], face=True, sound="cloth", title="Amelia, hotel purser", words="Arms crossed. Shoes off. Say whee, it is the regulations.", steps=[[1.2, "sound", "whoosh"], [1.4, "say", "You", "Wheeeee!"]], cheer="Out in three seconds. The record is two, held by a man who saw a wasp.", exit=[14.6, -16.2, .1], reach=1.9)
        # up the stairs: lounge and flight deck
        stairs(W, JU, 1.58, 7.6, fl, up - fl, 4.5, 1.15, 0, CLAY, rails=(1, 0), carpet=RED); railing(W, JR, (.95, 7.5), (.95, 12.2), up)
        W.col.box(1.58, 7.45, up + .5, 1.4, .08, 1.0, INK)
        with W.place(0, 0, up):
            q = W.pen(JR); rug(W, JR, -.6, 14.6, .01, 0, 3, 3.4, PLUM); sofa(W, JR, -1.75, 10.6, 0, 90, 2.2, PLUM, AMBER); sofa(W, JR, -1.75, 14.4, 0, 90, 2.2, TEAL, AMBER); counter(W, JR, 1.5, 15.8, 0, -90, 2.6, .5, NAVY); round_table(W, JR, -.5, 12.6, 0, 0, .4, TEAK, .55); floor_lamp(W, JR, -2.0, 8.4, 0); W.light(0, 14, 2.2, 1.2, 8)
            person(W, "Barkeep_Lou", (2.0, 15.8, 0), 90, SERVE, "shake", ["Altitude: twenty feet. Attitude: excellent.", "Everybody up here was a captain once. Say 'nice landing' and stand back."], "Lou, upstairs lounge", scale=.93, Shirt=6, Outer=3, OuterColor=PLUM, Coat="fff4da", Cut=13, Skin="73432f"); guest(W, "OldCaptain", (-1.7, 14.9, 0), -90, SIT, "sip", solid=False, Shirt=6, Outer=6, OuterColor=NAVY, Hat=2, HatColor=NAVY, Hair="a8a2a1", beard=2)
            for a, b in ((-2.5, -.6), (.6, 2.5)): q.slabs(a, b, 18.2, 18.3, 0, 2.5, CREAM); q.slabs(a, b, 18.17, 18.33, 0, 1.0, NAVY); W.hard((a + b) / 2, 18.25, 0, b - a, .12, 2.5)
            for s in (-1, 1): q.cbox(s * .75, 19.4, .45, .6, .6, .2, NAVY, .05); q.cbox(s * .75, 19.1, .95, .6, .14, .8, NAVY, .05); seat(W, s * .75, 19.5, .62, "Take the controls", 0.0, 1.3); q.strand([(s * .75, 20.6, .6, .03), (s * .75, 20.3, .85, .03)], INK, 5); q.ring(s * .75, 20.25, .9, .17, .025, INK, "y", 12)
            console(W, JR, 0, 20.9, 0, 0, 3.4, INK, seed=88); q.cbox(0, 19.8, .35, .4, 1.0, .7, INK, .04); [q.rod((-.1 + k * .07, 19.8, .7), (-.1 + k * .07, 19.7, .95), .02, (CHROME, RED, AMBER, CHROME)[k], 5) for k in range(4)]; W.hard(0, 19.9, 0, .4, 1.0, .8)
            goal(W, "scene", (0, 18.9, 1.2), "Make an announcement", "Cabin announcement", length=14, spots=[[0, 0, 0]], title="", reach=1.6, steps=[[0, "sound", "chime"], [.4, "say", "You, on the tannoy", "Good morning. This is your captain speaking. We are cruising at zero feet and zero miles an hour."], [5.4, "say", "You, on the tannoy", "We expect to arrive exactly here, on time, for ever."], [9.4, "say", "Amelia, hotel purser", "Doors to manual, captain. They have been since the spring."], [9.4, "act", "Barkeep_Lou", "cheer"], [9.6, "sound", "fanfare"]])
        W.room("The Layover: check-in", -2.9, 2.9, 13.2, 21, fl - .4, fl + 3.1); W.room("The Layover: cafe", -2.9, 2.9, -7.6, 13.2, fl - .4, fl + 3.0); W.room("The Layover: rooms", -2.9, 2.9, -21.6, -7.6, fl - .4, fl + 3); W.room("Upper deck lounge", -2.6, 2.6, 7.2, 18.2, up - .3, up + 3); W.room("Flight deck", -2.6, 2.6, 18.3, 22, up - .3, up + 3)
        for y in (17, 4, -2, -13): m.cyl(0, y, fl + 2.94, fl + 3.0, .34, LAMP, 14); W.light(0, y, fl + 2.6, 1.2, 8)


def awning_box(m, x, y, z):
    m.surface([[(x, y - 1.3, z + d), (x, y + 1.3, z + d), (x - 1.8, y + 1.3, z - .5 + d), (x - 1.8, y - 1.3, z - .5 + d)] for d in (0, .08)], RED); m.box(x - 1.8, y, z - .56, .05, 2.6, .24, CREAM)


def auction():
    """A cargo plane with its tail ramp down and a saleroom inside."""
    zc, R, N, fl = 3.6, 2.8, 16, 1.95
    with W.place(-62, -16, 0, 0):
        m = W.pen("Auction")
        ys = [-17, -14.5, -12, -10] + [-9 + k for k in range(19)] + [11, 12.6, 13.8, 14.8, 15.4]
        f = lambda y: (R, R, zc) if -9 <= y <= 9 else ((R * max(.12, 1 - ((-9 - y) / 8.6) * .8), R * max(.14, 1 - ((-9 - y) / 8.6) * .8), zc + (-9 - y) * .24) if y < 0 else (R * max(.05, 1 - ((y - 9) / 6.5) ** 2) ** .6, R * max(.05, 1 - ((y - 9) / 6.5) ** 2) ** .6, zc - (y - 9) * .06))
        rows = [(y, *f(y)) for y in ys]; at_ = lambda j: (ys[j] + ys[j + 1]) / 2; g = "8d9a7c"
        paint = lambda j, i: None if at_(j) < -9 and (i >= 8 or (i in (0, 7) and at_(j) < -9)) else (CLEAR if i in (0, 7) and -8 < at_(j) < 8 and j % 3 == 0 else GLAZE if i in (1, 2, 5, 6) and 11 < at_(j) < 13.6 else tint(g, 1 - .04 * ((i + j) % 3)) if i not in (3, 4) else tint(g, 1.06))
        lined("Auction", rows, N, paint, inn="dfe3cf", top="Auction_Top")
        W.hard(0, 9.6, fl, 4.6, .3, 4)
        planks(W, "Auction", -2.25, 2.25, -9.2, 9.4, fl, CLAY, across=True, width=.8)
        m.surface([[(-2.0, -9.1, fl - d), (2.0, -9.1, fl - d), (2.0, -15.4, .06 - d), (-2.0, -15.4, .06 - d)] for d in (0, .16)], STEEL); W.col.surface([[(-2.0, -9.1, fl - d), (2.0, -9.1, fl - d), (2.0, -15.6, 0 - d), (-2.0, -15.6, 0 - d)] for d in (0, .3)], INK); [m.box(0, -9.5 - k * .62, fl - .12 - k * .186, 3.8, .08, .06, AMBER) for k in range(10)]
        foil(m, 0, 19, 4.6, 4.8, 3.6, 2.2, zc + R * .95, zc + R, .42, .14, g); foil(m, .2, 6.4, -14.5, 3.2, -15.4, 1.6, zc + R * 1.35, zc + R * 1.4, .16, .07, g); fin(m, 0, -11, 5.4, -14.4, 2.4, zc + R * .8, zc + 8.2, .18, RED)
        for x in (5.4, 11): [radial(m, s * x, 6.0, zc + R * .9, .85, 4.2, (RED, g)[x > 6], 4, True, 2.0) for s in (-1, 1)]
        wheels(m, [(0, 11, zc - 1.8, 1), (-2.6, 1, zc - 1.4, 2), (2.6, 1, zc - 1.4, 2)], .55); [W.hard(x, 1, 0, 1.2, 2.6, 2) for x in (-2.6, 2.6)]; W.hard(0, 11, 0, 1, 1, 1)
        for s, f_ in ((-1, "-x"), (1, "+x")): m.text("GOING, GOING, GONE", s * (R + .02), 0, zc + .62 - .9, .62, CREAM, f_, fit=11)
        with W.place(0, 0, fl):
            for k in range(4):
                y = -6.4 + k * 2.1
                for s in (-1, 1): m.cbox(s * 1.45, y, .45, 1.4, .42, .08, TEAK, .02); [m.box(s * 1.45 + q * .55, y, .2, .08, .36, .42, NAVY) for q in (-1, 1)]; W.hard(s * 1.45, y, 0, 1.4, .42, .5); seat(W, s * 1.45, y, .55, turn=0.0, reach=1.1)
            for k, (x, y) in enumerate(((-1.7, -4.3), (1.2, -4.3), (1.7, -2.2), (-1.2, -.1))): guest(W, f"Bidder_{k}", (x, y, 0), 0, SIT, ("idle", "clap", "idle", "clap")[k], solid=False, Hat=(0, 7, 2, 0)[k], HatColor=(NAVY, CANVAS, RED, NAVY)[k])
            m.cbox(-.9, 6.6, .55, 1.0, .7, 1.1, TEAK, .05); m.cbox(-.9, 6.5, 1.12, 1.2, .8, .08, NAVY, .02); m.rod((-.9, 6.4, 1.22), (-.6, 6.4, 1.26), .03, TEAK, 6); m.rod((-.62, 6.28, 1.26), (-.62, 6.52, 1.26), .07, CLAY, 8); W.hard(-.9, 6.6, 0, 1.0, .7, 1.1)
            p = Pen(); propeller(p, 0, 0, 0, 1.15, 3); W.node("Lot_Prop", p, (1.2, 7.2, 1.5)); m.cyl(1.2, 7.3, 0, .9, .3, NAVY, 12); m.rod((1.2, 7.4, .8), (1.2, 7.3, 1.5), .05, GOLD, 6); W.hard(1.2, 7.3, 0, .8, .8, 1.6); board(m, "LOT 28", 1.2, 8.9, 2.9, 1.8, .4, RED, CREAM); W.light(0, 6, 2.6, 1.6, 7); W.light(0, -3, 2.6, 1.2, 8); m.cyl(0, -3, 3.9, 3.96, .3, LAMP, 12)
            person(W, "Auctioneer_Bids", (-.9, 7.6, 0), 180, SERVE, "idle", ["Any advance on any advance?", "Scratch your nose in here and you will own a helicopter."], "Mr Bids, auctioneer", Shirt=6, Outer=6, OuterColor=PLUM, Coat="fff4da", Cut=7, Hair="a34a28", Skin="f2b98f", Neck=1)
            person(W, "Rival_Hat", (1.6, -6.4 + .0, 0), 0, SIT, "idle", talk=False, solid=False, Shirt=6, Outer=2, OuterColor=INK, Coat="536663", Hat=1, HatColor=INK, Specs=13)
            goal(W, "auction", (.2, 4.4, 1.2), "Bid for the propeller", "Auction", after=2, start=60, step=20, value=300, item="propeller", node="Lot_Prop", title="Mr Bids, auctioneer", rival="The gentleman in the hat", words="Lot 28, a propeller, three blades, all pointing different ways! Who will start me?", taunts=["\"Twenty more.\"", "\"I collect them. I have no aeroplane.\"", "\"My hat bids too.\"", "\"Again.\""], cheer="SOLD, for %s! Please take it away before it takes you.", reach=2.2)
        W.room("The auction plane", -2.3, 2.3, -9, 9.4, fl - .4, fl + 4)


# ---------------------------------------------------------------- the hangar and the Duchess
def duchess():
    """A small airliner with a cabin. Five pieces are missing until they are found, bought or won."""
    x, y, turn = 74, -50, -90
    zc, R, N, fl = 3.0, 1.6, 16, 2.05
    L = 21
    rows = [(-10.5, .16, .2, zc + .9), (-8, .75, .85, zc + .55), (-5.6, 1.35, 1.4, zc + .16), (-4.2, R, R, zc)] + [(-4.2 + .85 * k, R, R, zc) for k in range(1, 11)] + [(5.6, 1.5, 1.5, zc - .03), (6.9, 1.3, 1.25, zc - .1), (8.2, .95, .85, zc - .25), (9.4, .5, .42, zc - .4), (10.2, .05, .05, zc - .46)]
    doorway = lambda j, i: -3.4 < (rows[j][0] + rows[j + 1][0]) / 2 < -2.4 and i in (7, 8, 9)
    liveries = [("DUCHESS", "a9a59a", "a9a59a", "8d9499", "8d9499"), ("DUCHESS", RED, WHITE, ALU, RED), ("DUCHESS", TEAL, CREAM, GOLD, TEAL), ("DUCHESS", PLUM, AMBER, PLUM, AMBER), ("DUCHESS", NAVY, "e58aa6", WHITE, NAVY)]
    root = Pen()
    # everything that is not paint: cabin lining, floor, seats, flight deck, wheels and struts
    open_ = lambda j, i: doorway(j, i) or (i in (0, 7) and 3 <= j < 13 and j % 2) or (j in (14, 15) and i in (1, 2, 5, 6))
    skin(root, rows[3:17], N, lambda j, i: None if open_(j + 3, i) else (CREAM if i < 8 else TEAK), .08)
    for j in range(3, 13):
        if j % 2: skin(root, [rows[j], rows[j + 1]], N, lambda _, i: CLEAR if i in (0, 7) else None)
    skin(root, rows[14:17], N, lambda j, i: CLEAR if i in (1, 2, 5, 6) else None)
    root.slabs(-1.25, 1.25, -4.2, 7.2, fl - .08, fl, CLAY); root.slabs(-1.62, -1.2, -3.4, -2.4, fl - .08, fl, TEAK); root.slabs(-.32, .32, -4.2, 5.2, fl, fl + .015, RED)
    for k in range(4):
        for s in (-1, 1):
            if s < 0 and k == 0: continue
            q = -2.4 + k * 1.75; root.cbox(s * .86, q, fl + .4, .62, .58, .18, NAVY, .05); root.cbox(s * .86, q - .3, fl + .85, .62, .14, .8, NAVY, .05); root.box(s * .86, q, fl + .16, .4, .4, .3, STEEL)
    root.disc(0, -4.3, zc, 1.5, .08, TEAK, "y", 16)
    for s in (-1, 1): root.cbox(s * .55, 6.0, fl + .4, .55, .5, .18, CLAY, .05); root.cbox(s * .55, 5.72, fl + .8, .55, .12, .7, CLAY, .05)
    root.surface([[(s * 1.1, 6.9, fl), (s * 1.1, 6.9, fl + .95), (s * 1.0, 7.3, fl + 1.1), (s * 1.0, 7.3, fl)] for s in (-1, 1)], INK); [root.disc(-.75 + k * .25, 6.88, fl + .72 + .12 * (k % 2), .085, .03, CREAM, "y", 10) for k in range(7)]; [root.rod((-.75 + k * .25, 6.85, fl + .72 + .12 * (k % 2)), (-.72 + k * .25, 6.85, fl + .78 + .12 * (k % 2)), .008, RED, 3) for k in range(7)]
    for s in (-1, 1):                                      # gear
        root.rod((s * 3.0, .6, .55), (s * 3.0, .9, zc - .4), .12, STEEL, 7); root.disc(s * 3.0, .6, .55, .55, .34, INK, "x", 16); root.disc(s * 3.0, .6, .55, .25, .4, ALU, "x", 10); root.disc(s * 3.15, 2.9, zc - .1, .5, .3, INK, "y", 14)
    root.rod((0, 7.0, .5), (0, 7.0, zc - 1.1), .1, STEEL, 7)
    for s, f in ((-1, "-x"), (1, "+x")): root.box(s * 1.56, -5.0, zc + .3, .02, .01, .01, INK)
    W.node("Duchess", root, (x, y, 0), turn)
    names = []
    for k, (word, a, b, c, d) in enumerate(liveries):
        p, r = Pen(), random.Random(k)
        skin(p, rows, N, lambda j, i: None if open_(j, i) else tint(a if i in (0, 7, 8, 15) else b if i < 8 else c, r.uniform(.86, 1.0) if k == 0 else 1.0))
        foil(p, R * .6, 13.4, 3.0, 4.2, 2.2, 1.6, zc - .7, zc + .5, .36, .12, c if k else "a9a59a"); foil(p, .3, 4.4, -7.6, 2.0, -8.2, 1.1, zc + .9, zc + 1.0, .12, .06, c if k else "a9a59a"); fin(p, 0, -6.6, 2.6, -8.4, 1.1, zc + 1.0, zc + 3.4, .12, a)
        hull(p, [(-1.2, .25, .3, zc - .1), (1.4, .78, .78, zc - .1), (3.0, .8, .8, zc - .1)], a, 12, 3.15)
        if k == 0:
            for j in range(9): q = r.uniform(-4, 5); p.box((-1) ** j * 1.45, q, zc + r.uniform(-.7, .5), .3, .5, .4, (("s:6f7d7c", "c9ab7d", "81513c")[j % 3]), tilt_z=.1)
        for s, f in ((-1, "-x"), (1, "+x")): p.text(word, s * (R + .03), -.3, zc + .52, .62, CREAM if k in (1, 2, 4) else NAVY, f, fit=4.6) if k else None
        n = f"Duchess_Paint_{k}"; names.append(n); W.node(n, p, parent="Duchess", hide=k > 0)
    # the five missing pieces
    p = Pen(); hull(p, [(-1.2, .25, .3, zc - .1), (1.4, .78, .78, zc - .1), (3.0, .8, .8, zc - .1)], RED, 12, -3.15); p.ring(-3.15, 3.0, zc - .1, .72, .08, GOLD, "y", 14); p.disc(-3.15, 2.96, zc - .1, .68, .06, INK, "y", 12); W.node("Duchess_Cowl", p, parent="Duchess", hide=True)
    p = Pen(); p.surface([[(-.09, -9.1, zc + 1.0), (.09, -9.1, zc + 1.0), (.04, -10.2, zc + 1.1), (-.04, -10.2, zc + 1.1)], [(-.06, -9.4, zc + 3.4), (.06, -9.4, zc + 3.4), (.03, -10.1, zc + 3.2), (-.03, -10.1, zc + 3.2)]], RED); W.node("Duchess_Rudder", p, parent="Duchess", hide=True)
    p = Pen(); p.disc(0, 0, 0, .5, .3, INK, "x", 16); p.disc(0, 0, 0, .22, .36, GOLD, "x", 10); W.node("Duchess_Wheel", p, (0, 7.0, .5), parent="Duchess", hide=True)
    p = Pen(); [(p.strand([(s * .55 - .18, 6.5, fl + .95, .025), (s * .55 - .2, 6.5, fl + .78, .025), (s * .55 + .2, 6.5, fl + .78, .025), (s * .55 + .18, 6.5, fl + .95, .025)], INK, 5), p.rod((s * .55, 6.5, fl + .78), (s * .55, 6.8, fl + .6), .03, INK, 5)) for s in (-1, 1)]; W.node("Duchess_Yoke", p, parent="Duchess", hide=True)
    p = Pen(); propeller(p, 0, 0, 0, 1.35, 3); W.node("Duchess_PropL", p, (-3.15, 3.2, zc - .1), parent="Duchess", hide=True); p = Pen(); propeller(p, 0, 0, 0, 1.35, 3); W.node("Duchess_PropR", p, (3.15, 3.2, zc - .1), parent="Duchess")
    with W.place(x, y, 0, turn):                           # what you stand on and walk into while she is in the hangar
        W.hard(0, 1.5, fl - .25, 2.6, 11.4, .25); W.hard(-1.45, -2.9, fl - .25, .4, 1.0, .25)
        for s in (-1, 1):
            if s > 0: W.hard(1.42, 1.5, fl, .2, 11.4, 2.4)
            else: [W.hard(-1.42, (a + b) / 2, fl, .2, b - a, 2.4) for a, b in ((-4.2, -3.4), (-2.4, 7.2))]
        W.hard(0, -4.3, fl, 2.8, .2, 2.4); W.hard(0, 7.15, fl, 2.6, .5, 1.3); W.hard(0, 7.4, fl + .9, 2.6, .2, 1.4); W.hard(0, 1.5, zc + 1.5, 2.8, 11.4, .15); W.hard(0, 1.5, 0, 2.2, 11.4, 1.8); [W.hard(s * 3.0, .7, 0, .8, 1.2, 2) for s in (-1, 1)]; W.hard(0, -8, 2.6, 1.6, 4.6, 2)
        for k in range(4):
            for s in (-1, 1):
                if s < 0 and k == 0: continue
                W.hard(s * .9, -2.4 + k * 1.75, fl, .6, .6, .5); seat(W, s * .86, -2.4 + k * 1.75, fl + .55, turn=0.0, reach=1.2)
        stairs(W, HA, -1.6 - 3.3, -2.9, 0, fl, 3.3, 1.1, -90, TEAK, RED, carpet=RED)
        fits = [("wheel", (0, 8.2, 1.0), "Fit the nose wheel", "Duchess_Wheel", "She needs a nose wheel. Gus in the scrapyard has a stack of tyres.", "On it goes. She is level for the first time in thirty years."), ("cowl", (-3.2, 4.5, 1.3), "Fit the engine cowl", "Duchess_Cowl", "No engine cover on this side. Magda sells them on Salvage Row.", "A perfect fit, after a short discussion with a mallet."),
                ("propeller", (-4.4, 4.5, 1.3), "Fit the propeller", "Duchess_PropL", "One propeller short. There is one at the auction, in the cargo plane.", "Two propellers! Positively symmetrical."), ("rudder", (0, -11.2, 1.3), "Fit the rudder", "Duchess_Rudder", "No rudder. Magda has one on Salvage Row, next to the door.", "She can steer now. She has opinions about where."), ("yoke", (-.3, 5.0, fl + 1.2), "Fit the control yoke", "Duchess_Yoke", "The yokes are gone. Ask in the control tower, where they keep old things.", "Hands on. She feels like a very large dog that has heard the word 'walk'.")]
        for item, at, text, node, hint, words in fits: W.thing("fit", at, text, item=item, node=node, hint=hint, words=words, title="Rosalind, restorer", tick="The Duchess restored", need=5, after=3, reach=1.9)
        GOALS.append("The Duchess restored")
        W.room("The Duchess", -1.5, 1.5, -4.3, 7.3, fl - .3, fl + 2.6)
    lock = ["fit", 5, "Not yet. Nose wheel, engine cowl, propeller, rudder and yoke first."]
    goal(W, "dress", (64.6, -33.2, 1.2), "Repaint the Duchess", "New paint", after=4, into="livery", nodes=names, looks=["bare metal and patches", "Avalon red", "teal and gold", "plum and custard", "navy and flamingo"], lines=["Back to bare metal. Very modest.", "Avalon red and white. She looks like a holiday.", "Teal, cream and gold. She looks expensive.", "Plum and custard. She looks like pudding.", "Navy and flamingo. She looks like she knows a song."], title="Rosalind, restorer", lock=lock, reach=2.2)
    goal(W, "gauge", (83.6, -40.2, 1.2), "Run up the engines", "Engine run-up", after=5, lock=lock, dial="OIL PRESSURE", need=7.0, spin=[["Duchess_PropL", "z", 24.0], ["Duchess_PropR", "z", 24.0]], fx=[["confetti", 0]], spots=[[78, -46, 4]], tally="warm", title="Rosalind, restorer", words="Gently. She has not done this since the old king.", cheer="Listen to her! Both engines, and only one of them is arguing. Take her to the runway.", reach=2.2)
    rings = [[150, 70, 30], [128, 190, 48], [20, 270, 62], [-130, 250, 62], [-225, 140, 56], [-215, -10, 48], [-120, -130, 46], [10, -235, 44], [110, -285, 34], [150, -235, 20]]
    tasks = [[*q, "ring", "Fly through the ring"] for q in rings] + [[150, -110, 0, "touch", "Land on the runway"]]
    goal(W, "fly", (88.4, -44.0, 1.2), "Take the Duchess up", "Test flight", after=6, lock=["warm", 1, "Run up the engines first. She likes to clear her throat."], node="Duchess", ride="plane", base=[150, -180, 0], turn=0.0, tasks=tasks, r=10.0, strip=[136.5, 163.5, -202, 222], spin=[["Duchess_PropL", "z", 34.0], ["Duchess_PropR", "z", 34.0]], fat=[1.2, 3.4], limit=640.0, back=19.0, exit=[92, -42, .1], title="Rosalind, restorer", reach=2.3,
         words="She leaves the ground when she is ready. Follow the rings and bring her home.", oops="The Duchess shakes her tail and carries on. Try that again.", cheer=["She flew! %hit of 10 rings in %time seconds. Everybody in the hangar has something in their eye.", "Down safely, through %hit of 10 rings. She would like another go, with fewer surprises."])


def hangar():
    m, t = W.pen(HA), W.pen(HR)
    x0, x1, y0, y1, h = 50, 96, -72, -28, 7.0
    m.slabs(x0 - .3, x1 + .3, y0 - .3, y1 + .3, 0, .03, "bfb6a4"); tiles(W, HA, x0 + .2, x1, y0 + .2, y1 - .2, .05, "c9c1ae", "b8b09c", 3.2, base=False)
    kw = dict(h=h, out=RED, trim=CREAM, mull=CREAM, inn=CREAM)
    wall(W, HA, (x0, y0), (x1, y0), holes=[win(5 + 7.2 * k, 4, 1.4, 5, bars=4) for k in range(6)], **kw); wall(W, HA, (x1, y1), (x0, y1), holes=[win(5 + 7.2 * k, 4, 1.4, 5, bars=4) for k in range(6)], **kw); wall(W, HA, (x0, y1), (x0, y0), holes=[win(8, 5, 1.4, 5, bars=4), way(22, 3.6, "HangarDoor", TEAL, "hangar door", 3.2), win(36, 5, 1.4, 5, bars=4)], **kw)
    wall(W, HA, (x1, y0), (x1, y1), holes=[dict(at=22, w=36, z1=6.5)], keys=False, **kw)
    mid, half, n = (y0 + y1) / 2, (y1 - y0) / 2, 14      # barrel roof
    A = [(mid + (half + .4) * cos(pi * k / n), h + 8.2 * sin(pi * k / n)) for k in range(n + 1)]
    for k in range(n): t.surface([[(x, A[k][0], A[k][1] + d), (x, A[k + 1][0], A[k + 1][1] + d)] for x, d in ((x0 - .6, 0), (x1 + .6, 0), (x1 + .6, .16), (x0 - .6, .16))], CLEAR if k in (5, 8) else tint(TEAL, (1, 1.07)[k % 2]))
    for x in [x0 + .3 + (x1 - x0 - .6) * j / 8 for j in range(9)]:
        for k in range(n): t.rod((x, A[k][0], A[k][1] - .2), (x, A[k + 1][0], A[k + 1][1] - .2), .13, CREAM, 5); t.rod((x, A[k][0], A[k][1] - .2), (x, mid + (A[k + 1][0] - mid) * .9, h + (A[k + 1][1] - h) * .82), .06, CREAM, 4)
        t.rod((x, y0 + .4, h + .1), (x, y1 - .4, h + .1), .08, CREAM, 5)
    for x, d in ((x0, -.15), (x1, .15)): t.surface([[(x + q, *a) for a in [(y1, h)] + A + [(y0, h)]] for q in (0, d)], RED); t.disc(x + d * 1.2, mid, h + 4.6, 1.9, .14, CREAM, "x", 22)
    board(t, "RESTORATIONS", x1 + .4, mid, h + 1.3, 20, 1.6, NAVY, GOLD, "+x"); board(t, "RESTORATIONS", x0 - .4, mid, h + 1.3, 14, 1.4, NAVY, GOLD, "-x"); [t.surface([[(x0 - .42, mid + s * (.2 + .2 * k), h + 4.6 + .1 * k), (x0 - .42, mid + s * 1.6, h + 5.0 + .24 * k), (x0 - .42, mid + s * 1.4, h + 4.7 + .24 * k)], [(x0 - .46, mid + s * (.2 + .2 * k), h + 4.6 + .1 * k), (x0 - .46, mid + s * 1.6, h + 5.0 + .24 * k), (x0 - .46, mid + s * 1.4, h + 4.7 + .24 * k)]], GOLD) for s in (-1, 1) for k in range(3)]
    for x in (58, 74, 90):
        for y in (-62, -50, -38): brass_lamp(W, HR, x, y, h + .1, 2.0, 15, .4)
    # benches, stores, tail dock and the paint rack
    for k in range(3): table(W, HA, 56 + k * 7, -70.6, .05, 0, 5, 1.2, TEAK, NAVY); [m.box(54 + k * 7 + j * .6, -70.6 + .2 * (j % 2), .9, .12, .5, .1, (STEEL, RED, GOLD, TEAL)[(j + k) % 4], tilt_z=j) for j in range(7)]
    for k in range(14): x = 53 + k * 1.5; m.rod((x, -71.6, 2.2), (x, -71.6, 2.9 + .2 * (k % 3)), .05, (STEEL, RED, GOLD)[k % 3], 5)
    for k in range(3): m.cbox(88 + k * 2.6, -70.4, 1.1, 2.2, 1.6, 2.2, (TEAL, AMBER, RED)[k], .05); [m.box(88 + k * 2.6, -69.56, .5 + j * .6, 1.8, .04, .44, tint((TEAL, AMBER, RED)[k], 1.12)) for j in range(3)]
    W.hard(90.6, -70.4, 0, 7.6, 1.7, 2.2); m.cbox(64.6, -31.8, 1.0, 6.2, 1.2, 2.0, NAVY, .05); W.hard(64.6, -31.8, 0, 6.2, 1.2, 2); [(m.cyl(62.4 + k * .9, -31.9, 2.0, 2.5, .34, c, 12), m.cyl(62.4 + k * .9, -31.9, 2.5, 2.54, .36, STEEL, 12)) for k, c in enumerate((RED, TEAL, GOLD, PLUM, "e58aa6", AMBER))]; board(m, "PAINT", 64.6, -32.5, 1.3, 3, .6, RED, CREAM)
    console(W, HA, 83.6, -39.2, .05, 0, 1.8, TEAL, seed=66); m.cyl(88.4, -42.8, .05, 1.3, .07, GOLD, 7); m.box(88.4, -42.84, 1.4, 1.0, .08, .6, CREAM); m.text("FLY", 88.4, -42.92, 1.4, .34, RED, "-y"); W.hard(88.4, -42.8, 0, .3, .3, 1.4)
    for x, y in ((66, -44.5), (80, -57.4)): [m.rod((x + a * .9, y + b * .6, .05), (x + a * .7, y + b * .4, 2.3), .05, AMBER, 5) for a in (-1, 1) for b in (-1, 1)]; m.cbox(x, y, 2.32, 2.0, 1.4, .1, TEAK, .02); W.hard(x, y, 0, 1.9, 1.3, 2.3)
    for k in range(5): barrel(W, HA, 52.4, -68 + k * .9, .05, 1.0, (RED, TEAL, AMBER)[k % 3])
    crates(W, HA, 53, -33, .05, 5, 9); sofa(W, HA, 53.4, -43.5, .05, 90, 2.4, TEAL, AMBER); round_table(W, HA, 55.6, -43.5, .05, 0, .5, TEAK, .5); m.spin(55.6, -43.5, .56, [(0, .1), (.16, .12), (.2, .05)], CREAM, 10); W.thing("taste", (56.2, -42.6, 1.0), "Have some workshop tea", items=["tea, with a faint note of engine", "a biscuit that has been used as a shim"], verb="You have", reach=1.7)
    person(W, "Rosalind", (70, -40.4, .05), 160, WAVE, "wave", ["She first flew in 1928. She carried film stars, post and one very calm lion.", "Five pieces missing: nose wheel, cowl, propeller, rudder and yoke.", "Strip the wrecks in the yard, sell the bits to Magda, and we can afford the rest."], "Rosalind, restorer", Coat="bd3f2d", Shirt=13, Cut=11, Hair="a34a28", Skin="f2b98f", crest=None, gloves=TEAK)
    crew(W, "Fitter_Ned", (80.6, -44.0, .05), 200, SERVE, "cook", AMBER, hold=beater); crew(W, "Fitter_Ivy", (60, -68.8, .05), 180, SERVE, "shake", RED)
    W.room("Restoration hangar", x0, x1, y0, y1, -.5, 14)


# ---------------------------------------------------------------- out on the apron
def apron():
    m = W.pen(OUT)
    # engine test bay and the outhouse
    ex, ey = 66, -10
    m.cbox(ex, ey, .3, 4, 7, .6, STONE, .06); [m.box(ex + s * 1.4, ey, 1.2, .3, 5, 1.6, AMBER) for s in (-1, 1)]; W.hard(ex, ey, 0, 4, 7, 3.4); hull(m, [(ey - 2.9, .8, .8, 2.5), (ey - 1.6, 1.15, 1.15, 2.5), (ey + 2.2, 1.35, 1.35, 2.5), (ey + 3, 1.2, 1.2, 2.5)], CREAM, 18, ex); m.ring(ex, ey + 3, 2.5, 1.2, .14, ALU, "y", 18)
    f = Pen(); [f.box(.6 * cos(a), 0, .6 * sin(a), 1.0, .06, .2, STEEL, tilt_y=a) for a in (k * tau / 12 for k in range(12))]; f.ball(0, .1, 0, .28, RED, 9, 6); W.node("TestFan", f, (ex, ey + 2.95, 2.5)); W.run("spin", node="TestFan", axis="z", rate=.6, name="test")
    j = Pen(); j.lathe([(0, .7, .7), (5, 1.0, 1.0), (10, .2, .2)], "g:ffb35c", 12); j.lathe([(0, .4, .4), (6, .3, .3), (7, .02, .02)], "g:fff0c8", 10); j.verts = [(x, -z, y) for x, y, z in j.verts]; W.node("TestFlame", j, (ex, ey - 2.9, 2.5), hide=True)
    o = Pen(); o.cbox(0, 0, 1.1, 1.3, 1.3, 2.2, TEAL, .05); o.surface([[(s * .9, -.9, 2.1), (s * .9, .9, 2.1)] + [(s * .9, .9, 2.2), (s * .9, -.9, 2.2)] for s in (-1, 1)], RED); o.box(0, .67, 1.0, .8, .05, 1.8, CREAM); o.disc(0, .7, 1.6, .12, .03, INK, "y", 10); W.node("Outhouse", o, (ex, ey - 11.5, 0))
    goal(W, "scene", (ex + 4.6, ey + 2.4, 1.2), "Test the jet engine", "Engine test", length=12, spots=[[ex, ey - 6, 2.4]], title="", reach=2.1, steps=[[0, "sound", "servo"], [.3, "say", "Tess, test bay", "Ears covered! Contact!"], [1.6, "sound", "rumble"], [1.8, "show", "TestFlame"], [1.9, "fx", "sparks", 0], [2.6, "sound", "whoosh"], [2.8, "move", "Outhouse", [-3, -12, 3.5], 1.6], [2.8, "turn", "Outhouse", "y", 540, 3.0], [4.4, "move", "Outhouse", [-2, -8, -3.5], 1.2], [5.7, "sound", "clunk"], [6.2, "hide", "TestFlame"], [6.6, "say", "Voice from the outhouse", "Occupied!"], [9.4, "say", "Tess, test bay", "Full marks to the engine. Nine for the outhouse."]])
    console(W, OUT, ex + 4.6, ey + 3.4, 0, 0, 1.8, RED, seed=44); person(W, "Tess_Test", (ex + 6.2, ey + 1.6, 0), 60, STAND, "idle", ["Thrust is just shouting in one direction.", "We have had four outhouses this year. This is the good one."], "Tess, test bay", crest=hardhat(RED), **{**HIVIS, "Skin": "73432f", "Specs": 13}); board(m, "ENGINE TEST. STAND ASIDE.", ex, ey + 6.5, 3.2, 8, .8, AMBER, NAVY, "+y"); [(m.cyl(ex + s * 3.8, ey + 6.5, 0, 2.9, .08, TEAK, 7), W.hard(ex + s * 3.8, ey + 6.5, 0, .2, .2, 3)) for s in (-1, 1)]
    # ejector seat rig
    sx, sy = 48, -14
    m.cbox(sx, sy, .4, 3, 3.6, .8, NAVY, .08); [m.rod((sx + s * .5, sy - .5, .8), (sx + s * .5, sy - .9, 4.4), .06, STEEL, 6) for s in (-1, 1)]; W.hard(sx, sy, 0, 3, 3.6, .8); [m.box(sx + a * 1.45, sy + b, .82, .12, .5, .03, AMBER) for a in (-1, 1) for b in (-1.2, 0, 1.2)]
    p = Pen(); p.cbox(0, .1, .35, .7, .7, .22, RED, .05); p.cbox(0, -.26, .95, .7, .16, 1.2, RED, .05); p.cbox(0, -.26, 1.7, .5, .2, .34, INK, .05); [p.ring(s * .16, .4, .5, .1, .025, AMBER, "x", 8) for s in (-1, 1)]; p.rod((0, -.4, .2), (0, -.45, 1.7), .08, STEEL, 6); W.node("EjectSeat", p, (sx, sy, .85))
    c = Pen()
    for k in range(12):
        a, b = k * tau / 12, (k + 1) * tau / 12
        c.surface([[(r_ * cos(q), r_ * sin(q), z_) for r_, z_ in ((.3, 8.3), (1.9, 7.9), (3.1, 6.8), (3.5, 5.6))] for q in (a, b)], (RED, CREAM)[k % 2], closed=False, caps=False); c.rod((3.5 * cos(a), 3.5 * sin(a), 5.6), (0, -.2, 1.8), .015, CREAM, 3)
    W.node("EjectChute", c, parent="EjectSeat", hide=True)
    pts = [[sx, sy, .85], [sx, sy, .85], [sx, sy, 24], [sx - 2, sy, 46], [sx - 5, sy, 52], [sx - 9, sy + 1, 49], [sx - 14, sy + 4, 30], [sx - 12, sy + 8, 14], [sx - 10, sy + 10, .2]]
    goal(W, "trip", (sx, sy - 2.5, 1.3), "Try the ejector seat", "Ejector seat", node="EjectSeat", pts=pts, time=[0, 2.6, 3.4, 4.6, 5.6, 6.6, 11.5, 15, 18.5], seat=[0, .1, 1.25], tilt=-.35, spots=[[sx, sy, 1]], sound="servo", title="Wing Commander Ruck", words="Elbows in, chin up. Pull the stripy handle when you feel... oh, you have.", steps=[[2.5, "fx", "blast", 0], [2.6, "sound", "boom"], [3.0, "say", "You", "AAAAAAAAAA"], [5.4, "show", "EjectChute"], [5.5, "sound", "cloth"], [6.4, "say", "Wing Commander Ruck", "Splendid! You can see three hundred aeroplanes from there. Count them for me."]], cheer="Down with both shoes. Most people come back with one.", exit=[sx - 10, sy + 12, .1], reach=2.2)
    person(W, "Commander_Ruck", (sx + 2.6, sy - 1.8, 0), 40, STAND, "idle", ["Ejected forty one times. Only nine were accidents.", "It is perfectly safe. It is the ground you have to watch."], "Wing Commander Ruck", Coat="81513c", Outer=7, OuterColor="81513c", Pants="664633", crest=goggles(), beard=2, Hair="a8a2a1", Skin="ffc99c")
    # baggage tug race
    tug = Pen(); tug.cbox(0, 0, .62, 1.5, 2.6, .5, RED, .08); tug.cbox(0, .8, 1.0, 1.3, .9, .4, RED, .08); tug.cbox(0, -.5, 1.0, .9, .5, .2, INK, .04); tug.cbox(0, -.8, 1.35, .9, .12, .6, INK, .04); [tug.disc(s * .8, q, .38, .38, .26, INK, "x", 12) for s in (-1, 1) for q in (-.85, .85)]; [tug.ball(s * .45, 1.28, 1.0, .1, LAMP, 7, 5) for s in (-1, 1)]; tug.rod((0, .45, 1.1), (0, .1, 1.45), .03, INK, 5); tug.ring(0, .08, 1.47, .2, .03, INK, "z", 12)
    for k in range(5): tug.cbox(-.3 + .3 * (k % 3), -1.9 - .5 * (k // 3), .6 + .4 * (k % 2), .5, .5, .4, (TEAK, NAVY, TEAL, AMBER, PLUM)[k], .05)
    tug.cbox(0, -2.1, .36, 1.4, 1.5, .12, TEAK, .03); [tug.disc(s * .7, -2.1, .26, .26, .16, INK, "x", 10) for s in (-1, 1)]
    W.node("Tug", tug, (100, 10.5, 0), 90)
    with W.place(100, 10.5, 0, 90): person(W, "Tug_You", (0, -.45, .52), 0, dict(SIT, arm=(50, 50), fore=(30, 30)), "still", talk=False, solid=False, Coat="df9030", sash="f4eee1", crest=goggles(RED))
    W.hidden.add("Tug_You"); W.lay["info"].setdefault("attach", []).append(["Tug_You", "Tug"])
    gates = [(70, 10.5), (30, 10.5), (-10, 10.5), (-48, 10.5), (-73, 28), (-74, 62), (-74, 100), (-74, 134), (-54, 156), (-16, 156), (24, 156), (64, 156), (100, 156), (118, 136), (118, 98), (118, 60), (117, 28), (102, 10.5)]
    for k, (x, y) in enumerate(gates):
        a = gates[k - 1] if k else (100, 10.5); d = (Vector((x, y)) - Vector(a)).normalized(); s_ = Vector((-d.y, d.x))
        for s in (-1, 1): q = Vector((x, y)) + s_ * s * 4.6; m.lathe([(0, .3, .3, q.y, q.x), (.04, .3, .3, q.y, q.x), (.75, .05, .05, q.y, q.x)], "e8834a", 9); m.lathe([(.3, .21, .21, q.y, q.x), (.45, .16, .16, q.y, q.x)], WHITE, 9)
    goal(W, "course", (103, 7.6, 1.1), "Race the baggage tug", "Baggage race", node="Tug", rider="Tug_You", ride="sled", base=[100, 10.5, .05], pts=[[x, y, 0] for x, y in gates], width=9.0, par=[42, 70], bot=13.5, exit=[104, 7.0, .1], title="Baggage control", words="Once round the yard with somebody's luggage. It is already late.", reach=2.3)
    person(W, "Baggage_Otis", (106, 6.2, 0), 40, WAVE, "wave", ["Nobody has ever won this with all the bags on.", "Turn left at the twins, right at the jumbos. Do not brake for tortoises. He brakes for you."], "Otis, baggage", Coat="1c7684", Hat=2, HatColor=TEAL, Skin="935940", sash=AMBER)
    # Flaps the tortoise, the windsock, signs, lamps
    s = Pen(); s.oval(0, 0, .42, .62, .78, .42, "71813a", n=12, m=6); [s.oval(.34 * cos(a), .42 * sin(a), .68, .16, .18, .1, "8a9a4c", n=6, m=4) for a in (k * tau / 6 for k in range(6))]; s.ball(0, .92, .46, .18, "a9a45e", 8, 6); [s.ball(q * .1, 1.04, .53, .03, INK, 5, 4) for q in (-1, 1)]; [s.oval(a * .48, b * .5, .16, .16, .2, .17, "a9a45e", n=7, m=4) for a in (-1, 1) for b in (-1, 1)]; s.lathe([(.8, .3, .3), (.9, .3, .3), (.95, .16, .16)], RED, 10); [s.surface([[(q * .5, .1, .62), (q * 1.1, -.1, .78), (q * .55, -.3, .62)], [(q * .5, .1, .66), (q * 1.1, -.1, .82), (q * .55, -.3, .66)]], ALU) for q in (-1, 1)]
    W.node("Flaps", s, (8, -80, 0), 120); goal(W, "pet", (8, -80, 1.0), "Pat Flaps", "Flaps", node="Flaps", words="Flaps the tortoise raises his flaps. He has been taxiing since 1928.", sound="chime", reach=2.0)
    for k in range(4): x = (-30, -12, 16, 44)[k]; lamppost(W, OUT, x, -74); W.light(x, -74, 4, 1.4, 12, "ffe2a8", night=True)
    with W.place(128, -70):
        q = W.pen(OUT); q.rod((0, 0, 0), (0, 0, 7), .09, CREAM, 7); w_ = Pen(); [hull(w_, [(-.8 * k - .02, .42 - .05 * k, .42 - .05 * k, -.08 * k * k * .3), (-.8 * (k + 1), .42 - .05 * (k + 1), .42 - .05 * (k + 1), -.08 * (k + 1) ** 2 * .3)], (RED, WHITE)[k % 2], 10) for k in range(5)]; W.node("Windsock", w_, (0, 0, 6.9), 60); W.hard(0, 0, 0, .3, .3, 4)
    post = lambda x, y, lines, f="-y": (m.cyl(x, y, 0, 3.4, .09, TEAK, 7), W.hard(x, y, 0, .25, .25, 3), [board(m, w_, x, y - .12 if f == "-y" else y + .12, 3.0 - k * .62, 3.6, .5, (NAVY, RED, TEAL, PLUM)[k % 4], CREAM, f) for k, w_ in enumerate(lines)])
    post(10, -84.5, ["< SALVAGE ROW", "HANGAR >", "JUMBO HOTEL ^"]); post(44, -20, ["< AUCTION", "THE YARD ^", "EJECTOR SEAT >"]); post(-88, -62, ["SCRAPYARD <", "> THE SHOPS"])
    for k, (x, y, a) in enumerate(((-24, -78, 30), (30, -76, -60), (-70, -66, 100), (-46, -34, 200), (20, -2, 10), (-30, 8, 70), (60, 8, -90), (-4, -118, 190), (5, -116, 170))): guest(W, f"Visitor_{k}", (x, y, 0), a, (STAND, WAVE)[k % 4 == 3], ("idle", "wave")[k % 4 == 3], Hat=(0, 7)[k % 3 == 0], HatColor=CANVAS)
    # front garden
    m.cyl(0, -132, 0, .5, 3.4, STONE, 20); m.cyl(0, -132, .5, .54, 3.0, DUST, 18); W.hard(0, -132, 0, 5.6, 5.6, .8); fp = make("fighter", 1); W.node("GateGuard", fp, (0, -132, 3.4), 0); W.nodes[-1]["mat"] = W.nodes[-1]["mat"] @ Matrix.Rotation(radians(18), 4, "X"); m.strand([(0, -134, .4, .5), (0, -133, 3.0, .3), (0, -132, 4.6, .22)], STEEL, 9)
    for s in (-1, 1):
        for k in range(4): palm(W, OUT, s * 11, -116 - k * 11, 0, 6 + k % 2, k + (s > 0) * 4)
        lamppost(W, OUT, s * 7.6, -120); bench(W, OUT, s * 7.6, -126, 0, 90 * -s)
        for k in range(4):
            x, y, c = s * (22 + k * 5), -146, (TEAL, RED, CREAM, AMBER, NAVY)[(k + (s > 0) * 2) % 5]; m.cbox(x, y, .55, 1.8, 4.0, .6, c, .12); m.cbox(x, y - .2, 1.1, 1.6, 2.1, .6, GLAZE, .12); m.cbox(x, y - .2, 1.42, 1.5, 1.9, .08, c, .03); [m.disc(x + i * .85, y + j_ * 1.3, .36, .36, .22, INK, "x", 12) for i in (-1, 1) for j_ in (-1, 1)]; W.hard(x, y, 0, 1.9, 4.1, 1.5)
    W.room("Forecourt", -50, 50, -160, -109, -1, 8); W.room("Apron", -30, 50, -86, -60, -1, 8); W.room("Test area", 42, 96, -27, 4, -1, 10)


def strips():
    """Wrecks worth a spanner, each beside an aircraft that will not miss it, and six lost suitcases."""
    m = W.pen("Salvage")
    seen = [(-40, 19, "A brass altimeter", 95, "It reads minus two feet."), (-8, 2.2, "A galley kettle", 60, "Still boiling mad."), (22, 19, "A landing light", 85, "Bright, for its age."), (84, 18.6, "A row of ashtrays", 55, "From a more relaxed time."), (-86, 24, "A magneto", 110, "It gives you a small surprise."),
            (-64.6, 46, "A fuel gauge", 90, "It says full. It lies."), (-96, 2.4, "A compass", 120, "It points at lunch."), (-150, 19, "An ejector handle", 100, "Already pulled."), (-65, 96, "A drinks trolley", 130, "One wheel goes its own way."), (-34, 2, "A no smoking sign", 70, "Lightly smoked.")]
    for k, (x, y, name, val, words) in enumerate(seen):
        c = (TEAL, RED, NAVY, AMBER, PLUM)[k % 5]; m.cbox(x, y, .22, 2.2, 1.5, .44, TEAK, .04); hull(m, [(y - .9, .5, .5, 1.0), (y + .4, .62, .62, 1.0), (y + .8, .5, .5, 1.0)], c, 12, x); m.disc(x, y + .82, 1.0, .44, .06, INK, "y", 12); W.hard(x, y, 0, 2.2, 1.7, 1.5)
        p = Pen()
        if k % 5 == 0: p.disc(0, 0, 0, .2, .12, GOLD, "y", 14); p.disc(0, -.07, 0, .16, .02, CREAM, "y", 14); p.rod((0, -.09, 0), (.08, -.09, .08), .012, RED, 4)
        elif k % 5 == 1: p.cbox(0, 0, 0, .36, .3, .34, CHROME, .06); p.strand([(.18, 0, .1, .03), (.32, 0, .12, .025), (.3, 0, .3, .02)], CHROME, 6)
        elif k % 5 == 2: p.cyl(0, 0, -.12, .12, .2, CHROME, 12); p.ball(0, 0, .12, .18, LAMP, 9, 6)
        elif k % 5 == 3: p.cbox(0, 0, 0, .6, .24, .24, RED, .04); [p.disc(-.2 + j * .2, -.13, 0, .07, .03, GOLD, "y", 8) for j in range(3)]
        else: p.cbox(0, 0, .1, .4, .34, .5, AMBER, .04); [p.disc(s * .16, 0, -.18, .08, .06, INK, "x", 8) for s in (-1, 1)]
        n = f"Strip_{k}"; W.node(n, p, (x, y - .2, 1.78)); W.lay["things"].append(dict(kind="strip", at=[x, y - .2, 1.5], text="Unbolt the " + name.split(" ", 1)[1], reach=2.2, node=n, part=name, value=val, words=words, tick="Salvage haul", need=6))
    GOALS.append("Salvage haul")
    for k, (x, y, words) in enumerate(((-56, 8, "One suitcase, full of left socks."), (48, 6, "One suitcase. It is ticking. It is a clock."), (-100, 12.6, "One hat box. There is a smaller hat box in it."), (-73, 112, "One trombone case. One trombone. One sandwich."), (34, -82, "One suitcase, labelled THE MOON."), (-128, -70, "The last one! It is yours, from 1994."))):
        p = Pen(); c = (TEAK, NAVY, RED, TEAL, AMBER, PLUM)[k]; p.cbox(0, 0, .3, .8, .28, .56, c, .05); [p.box(q * .25, 0, .3, .06, .3, .58, GOLD) for q in (-1, 1)]; p.strand([(-.12, 0, .58, .02), (-.1, 0, .68, .02), (.1, 0, .68, .02), (.12, 0, .58, .02)], INK, 5); n = f"Case_{k}"; W.node(n, p, (x, y, 0), k * 40); W.thing("find", (x, y, .6), "Pick up the lost luggage", node=n, item=n, set="Lost luggage", tick="Lost luggage", need=6, title="Lost luggage", words=words, reach=2.0)
    GOALS.append("Lost luggage")


def fill():
    """Small aircraft in every gap between the big ones, as a full yard would have it."""
    r, spots = random.Random(5), []
    wing = dict(jumbo=(28, 16, 12), twin=(16.5, 7, 8), tri=(20, 10, 9), super=(12.6, 18, 4), connie=(18, 1, 5), dak=(13.5, 1, 4), cargo=(19, 1, 5), boat=(17, 1, 5), bomber=(26, 15, 10), fighter=(5.2, 4, 3), biplane=(4.6, 0, 2), chopper=(2.3, 0, 2.3))
    for kind, x, y, turn in PARKED:
        L, R, z = SIZE[kind]
        w_, sw, ch = wing[kind]
        a = radians(turn)
        put_ = lambda u, v, q: spots.append((x + u * cos(a) - v * sin(a), y + u * sin(a) + v * cos(a), q))
        for k in range(int(L / 3) + 1): put_(0, -L / 2 + 3 * k, R + 1.2)
        for k in range(int(w_ / 3) + 1):
            for s in (-1, 1): put_(s * 3 * k, L * .1 - sw * 3 * k / w_, ch * (.75 - .4 * 3 * k / w_))
        for s in (-1, 1): put_(s * w_ * .35, -L * .45, 2.5)
    grid = {}
    for x, y, q in spots: grid.setdefault((int(x // 20), int(y // 20)), []).append((x, y, q))
    free = lambda x, y, need: all(hypot(x - a, y - b) > need + q for i in (-1, 0, 1) for j in (-1, 0, 1) for a, b, q in grid.get((int(x // 20) + i, int(y // 20) + j), ()))
    n = 0
    for x0, x1, y0, y1 in ((-250, -84, 168, 306), (-62, 106, 168, 306), (-62, 106, 22, 146), (-160, -84, 22, 146)):
        for k in range(5200):
            kind, need = (("fighter", 7.6), ("chopper", 6.2), ("biplane", 5.6))[n % 3]
            x, y = r.uniform(x0 + need, x1 - need), r.uniform(y0 + need, y1 - need)
            if free(x, y, need) and all(hypot(x - t["at"][0], y - t["at"][1]) > need + 3 for t in W.lay["things"]):
                park(kind, x, y, r.choice((0, 180, 25, -25)), r.randrange(24)); grid.setdefault((int(x // 20), int(y // 20)), []).append((x, y, need)); n += 1


def stock():
    """The clutter of the trade: shop floors, the hangar, the saleroom and the scrapyard."""
    m, h, r = W.pen(SH), W.pen(HA), random.Random(3)
    with W.place(0, 0, .17):
        for k in range(2):                                 # bins of parts and a rack of propellers
            x, y = -74.4 + k * 2.7, -49.4; m.cbox(x, y, .45, 2.2, 1.4, .9, (NAVY, RED)[k], .04); W.hard(x, y, 0, 2.2, 1.4, 1.1)
            for j in range(9): m.cyl(x + r.uniform(-.85, .85), y + r.uniform(-.5, .5), .86, 1.05 + .06 * (j % 3), .16, (STEEL, GOLD, AMBER, TEAL)[j % 4], 9) if j % 2 else m.box(x + r.uniform(-.8, .8), y + r.uniform(-.4, .4), .96, .4, .2, .2, (CREAM, RED, CHROME)[j % 3], tilt_z=j)
        with W.place(-83.6, -55.6, 0, -90):
            q = W.pen(SH); [propeller(q, k * 1.7 - .6, 0, 1.6, .95, 2 + k % 2, 1.2 + k) for k in range(2)]
        [m.ring(-69.4, -46.2, .2 + j * .4, .5, .2, INK, "z", 12) for j in range(4)]
        W.hard(-69.4, -46.2, 0, 1.4, 1.4, 1.7); board(m, "HARDLY DROPPED", -74.4, -44.35, 4.1, 4.4, .5, RED, CREAM)
        # showroom: a fuselage booth, a tail-fin bookcase, cowling tables
        with W.place(-65.2, -54.2, 0, 90):
            q = W.pen(SH); rows = [(-1.1, 1.5, 1.5, 1.35), (1.1, 1.5, 1.5, 1.35)]; skin(q, rows, 18, lambda j, i: ALU if i < 9 else NAVY); skin(q, rows, 18, lambda j, i: CREAM, .1); q.slabs(-1.1, 1.1, -1.1, 1.1, .1, .3, TEAK)
            for s in (-1, 1): q.cbox(s * .95, 0, .62, .5, 1.9, .16, RED, .05); q.cbox(s * 1.2, 0, 1.1, .14, 1.9, .8, RED, .05)
            q.cyl(0, 0, .3, .95, .06, GOLD, 8); q.cbox(0, 0, .98, .8, 1.6, .06, CREAM, .02); W.hard(0, 0, 0, 3, 2.2, 1.1)
        for k in range(2): x, y = -60.6 + k * 4.6, (-46.4, -56.2)[k]; m.lathe([(0, .55, .55, y, x), (.42, .62, .62, y, x), (.46, .5, .5, y, x)], (PLUM, TEAL)[k], 16); m.cyl(x, y, .46, .5, .7, "s:3d6f86", 18); W.hard(x, y, 0, 1.3, 1.3, .5); m.spin(x, y, .5, [(0, .12), (.3, .07), (.36, .1)], CREAM, 9)
        p_ = W.pen(SH); p_.surface([[(-51.1 - d, -47.2, .1), (-51.1 - d, -44.6, .1), (-51.1 - d, -44.6, 3.2), (-51.1 - d, -45.6, 3.2)] for d in (0, .5)], RED); [p_.box(-51.64, -45.6 + .1 * k, .7 + k * .62, .06, 1.5 - k * .2, .5, CREAM) for k in range(4)]; W.hard(-51.4, -45.9, 0, .7, 2.6, 3); board(m, "FLY AWAY WITH A SOFA", -58.5, -44.35, 4.1, 5.4, .5, NAVY, CREAM)
        # the closet: mannequins, trunks and a fitting corner
        for k, (x, y, c) in enumerate(((-48.6, -53.4, NAVY), (-45.6, -53.8, RED), (-42.6, -53.4, "81513c"))):
            m.cyl(x, y, 0, .12, .42, TEAK, 14); m.cyl(x, y, .1, .8, .035, GOLD, 6); m.lathe([(.8, .2, .15, y, x), (1.0, .18, .14, y, x), (1.35, .24, .17, y, x), (1.5, .2, .14, y, x), (1.6, .06, .06, y, x), (1.72, .05, .05, y, x)], c, 12); m.ball(x, y, 1.74, .07, GOLD, 8, 5); W.hard(x, y, 0, .7, .7, 1.7); [m.ball(x, y - .16, 1.05 + j * .13, .022, GOLD, 6, 4) for j in range(3)]
            m.cyl(x, y, 1.8, 1.84, .26, c, 14); m.cyl(x, y, 1.84, 2.0, .18, (CREAM, NAVY, AMBER)[k], 12)
        for k in range(3): m.cbox(-49.6, -45.2 + 0 * k, .26 + k * .5, 1.5 - k * .2, .9 - .1 * k, .5, (TEAK, RED, NAVY)[k], .05)
        W.hard(-49.6, -45.2, 0, 1.5, .9, 1.5); case(W, SH, -42.4, -45.4, 0, 2.2); [m.disc(-43.1 + k * .5, -45.4, 1.2, .14, .03, GOLD, "y", 10) for k in range(4)]; board(m, "DRESS FOR THE SKY", -45.6, -44.35, 4.1, 4.6, .5, TEAL, CREAM)
    # hangar: a biplane in pieces, engines on stands, a bay marked out, a loft of wings
    W.node("HangarBiplane", make("biplane", 4), (58.4, -60.4, .05), 35); W.hard(58.4, -60.4, 0, 2.6, 5, 2.2)
    for k, (x, y) in enumerate(((66.5, -64.2), (71.5, -65.4), (90.5, -62.6))):
        [h.rod((x + a * .8, y + b * .6, .1), (x, y + b * .3, 1.1), .06, AMBER, 5) for a in (-1, 1) for b in (-1, 1)]; hull(h, [(y - .8, .3, .3, 1.5), (y - .2, .62, .62, 1.5), (y + .5, .62, .62, 1.5)], STEEL, 12, x); [h.rod((x, y + .2, 1.5), (x + .95 * cos(a), y + .2, 1.5 + .95 * sin(a)), .13, (GOLD, RED, TEAL)[k], 7) for a in (j * tau / 7 for j in range(7))]; W.hard(x, y, 0, 1.8, 1.5, 2.3)
    for k in range(4): h.surface([[(54 + k * 1.2, -29.0, .1), (54.4 + k * 1.2, -29.0, .1), (54.4 + k * 1.2, -28.6, 4.2), (54 + k * 1.2, -28.6, 4.2)], [(54 + k * 1.2, -28.8, .1), (54.4 + k * 1.2, -28.8, .1), (54.4 + k * 1.2, -28.5, 4.2), (54 + k * 1.2, -28.5, 4.2)]], (RED, TEAL, AMBER, ALU)[k])
    for a, b in (((61, -64.4), (90, -64.4)), ((61, -35.6), (90, -35.6)), ((61, -64.4), (61, -35.6))): h.slabs(min(a[0], b[0]) - .08, max(a[0], b[0]) + .08, min(a[1], b[1]) - .08, max(a[1], b[1]) + .08, .056, .066, AMBER)
    for k, (x, c) in enumerate(((56, RED), (74, TEAL), (92, AMBER))): banner(W.pen(HR), x, -71.7, 6.6, 1.6, 2.2, c, CREAM, "+y")
    for k in range(3): guest(W, f"HangarGuest_{k}", (62 + k * 2, -37.2 - k % 2, .05), 200 - k * 15, STAND, "idle", crest=hardhat((AMBER, RED, TEAL)[k]))
    # saleroom walls, cafe lockers
    with W.place(-62, -16, 0, 0):
        q = W.pen("Auction")
        for s in (-1, 1):
            for k in range(5): q.disc(s * 2.42, -6 + k * 3, 4.75, .3, .08, (GOLD, RED, TEAL)[k % 3], "x", 12); q.rod((s * 2.36, -6.2 + k * 3, 4.75), (s * 2.36, -5.8 + k * 3, 4.75), .04, CREAM, 5)
        for k in range(6): q.cbox((-1.7, -1.0, 1.9)[k % 3] + .0, 8.3 + .3 * (k // 3), 2.2 + .5 * (k // 3), .6, .6, .5, (TEAK, AMBER, CLAY)[k % 3], .03)
    with W.place(2, -30, 0, 90):
        q = W.pen(JU)
        for s in (-1, 1):
            for k in range(6): q.cbox(s * 2.2, 5.6 - k * 2.3, 4.1 + 2.5, .95, 2.1, .5, CREAM, .08); q.box(s * 1.71, 5.6 - k * 2.3, 4.1 + 2.36, .03, .4, .06, GOLD)
            for k in range(5): q.cbox(s * 2.86, 4.4 - k * 2.5, 4.1 + .5, .1, 1.5, .5, (RED, TEAL)[k % 2], .03)
    # scrapyard: rows of cut-up hulls, barrels, a shed for Gus
    q = W.pen(SCR)
    for k, (x, y, a) in enumerate(((-130, -8, 10), (-122, -7, -15), (-114, -6, 5), (-96, -8, 80), (-128, -62, 90), (-120, -66, 70), (-131, -70 + 14, 0))):
        with W.place(x, y, 0, a):
            q = W.pen(SCR); c = (TEAL, WHITE, RED, AMBER, NAVY, ALU, PLUM)[k]; rows = [(-2.6, 1.5, 1.5, 1.45), (0, 1.6, 1.6, 1.5), (2.4, 1.6, 1.6, 1.5)]; skin(q, rows, 12, lambda j, i: None if (i * 5 + j + k) % 11 == 0 else (GLAZE if i in (0, 5) and j == 1 else tint(c, r.uniform(.85, 1)) if i < 6 else ALU)); skin(q, rows, 12, lambda j, i: STEEL, .07); [q.ring(0, y_, 1.48, 1.45, .07, CREAM, "y", 12) for y_ in (-2.5, 2.3)]; W.hard(0, 0, 0, 3, 5, 3)
    q = W.pen(SCR)
    for k in range(6): barrel(W, SCR, -133 + (k % 3) * .8, -38 + (k // 3) * .9, 0, .95, (RED, TEAL, AMBER)[k % 3])
    with W.place(-95, -10 - 18, 0, 0):
        q = W.pen(SCR); fin(q, 0, 2, 5, -.6, 2, .1, 6, .2, RED); W.hard(0, -.6, 0, .7, 5, 4); fin(q, 2.2, 3, 4, .4, 2, .1, 4.4, .2, TEAL); W.hard(2.2, 1, 0, .7, 4, 4)


def main():
    ground(); terminal(); shops(); scrapyard(); jumbo(); auction(); hangar(); duchess(); apron(); strips(); stock(); yard()
    W.lay["info"].update(title="The Last Runway", spawn=[0, -152, .1], turn=0.0, purse=True, aircraft=TOTAL[0], goal="Ground crew jobs", goals=GOALS, intro="Every aeroplane comes here in the end. One of them would like to leave again. %d jobs are on your card." % len(GOALS), goal_done="Every job done, and the Duchess is flying. Flaps raises a flap. He never does that.", bottom=-3.0,
                         walks=[["into the terminal", [0, -113, .1], 0, 2.4, 1, -107, 1], ["up the auction ramp", [-62, -34, .1], 0, 3.6, 2, 1.8, 1], ["up the hotel steps", [-14.2, -41.4, .1], 0, 3.6, 2, 3.8, 1], ["aboard the Duchess", [71.1, -43.4, .1], 180, 2.6, 2, 1.9, 1]],
                         shots=[["front", [-18, -140, 2.4], [2, -105, 5], []], ["yard", [-20, 8, 3], [-60, 90, 4], []], ["fly", [16, 0, 0], [0, 0, 0], ["Take the Duchess up"]], ["hangar", [54, -34, 3.4], [78, -52, 2.6], []], ["duchess", [71.4, -50, 3.7], [80, -50, 3.4], []], ["cafe", [4.5, -30.8, 5.9], [-8, -29, 5], []], ["eject", [7.2, 0, 0], [0, 0, 0], ["Try the ejector seat"]], ["tug", [14, 0, 0], [0, 0, 0], ["Race the baggage tug"]], ["scrap", [6, 0, 0], [0, 0, 0], ["Feed the crusher"]], ["auction", [-62, -22, 3.9], [-62, -9, 3.2], []], ["parts", [-69, -57, 2.4], [-80, -48, 1.2], []], ["tower", [33, -101.6, 19.2], [36, -80, 14], []]])
    print(len(GOALS), "goals")
    W.finish()
    W.shots([
        ("graveyard", (-30, -250, 120), (-50, 60, 0), 32, []),
        ("from_above", (190, -150, 150), (-80, 110, 0), 26, []),
        ("terminal_front", (-24, -146, 6), (4, -104, 6), 24, []),
        ("terminal_hall", (-8, -107, 3.2), (3, -92, 2.2), 17, []),
        ("control_tower", (40.2, -102, 19.4), (33, -94, 18), 17, []),
        ("salvage_row", (-30, -76, 4), (-66, -56, 2.4), 24, []),
        ("wing_and_a_prayer", (-68.4, -57, 2.8), (-80, -47, 1.2), 17, []),
        ("fuselage_furniture", (-51.6, -57, 2.8), (-63, -47, 1.2), 17, []),
        ("captains_closet", (-49.6, -57, 2.8), (-38, -46, 1.2), 17, []),
        ("scrapyard", (-88, -58, 9), (-114, -30, 3), 24, []),
        ("the_layover", (-40, -62, 9), (0, -30, 5), 24, []),
        ("layover_cutaway", (-24, -56, 22), (0, -30, 5), 26, [JR, "Barkeep", "OldCaptain"]),
        ("layover_cafe", (-4.6, -30.8, 5.9), (6, -29.6, 5), 16, []),
        ("auction_plane", (-62, -25.6, 4.0), (-62, -9, 3.0), 17, []),
        ("restoration_hangar", (53, -32, 5), (78, -52, 2.4), 20, []),
        ("yard_rows", (-84, 20, 9), (-20, 90, 2), 24, []),
    ])


main()
