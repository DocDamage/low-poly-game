"""Happy Returns Amusement Park, closed since the autumn of 1963, on New Avalon's western edge. Blender 5.x, metres.
blender -b --factory-startup --python-exit-code 1 -P tools/blender/happy_returns.py [-- --no-render] [-- --view=name]

Writes data/locations/HappyReturns.glb (the static park: gate, midway, carousel base, Ferris wheel frame, the
wooden coaster with its broken lift hill, the ghost train building with its interior, funhouse, theatre, swings,
bumper cars, fences, weeds and debris), data/locations/HauntParts.glb (moving parts, each built around its own
pivot: carousel top, wheel rotor, gondola, ghost train car, pop-up skeleton, three possessed animatronics with
separate heads, five ghosts) and data/locations/HappyReturns.json (places, footprints, ride path, hotspots).
Built with venue_kit.py. Game point (x, z) is Blender (x, −z). The entrance faces east, toward the city."""
from pathlib import Path
import sys, json
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from venue_kit import *          # noqa: F401,F403

BASE = Path(__file__).resolve().parents[2]
DATA = BASE / "data" / "locations"
SOURCE = BASE / "tools" / "blender" / "Locations"

# Faded seaside pastels gone to rust: everything here was bright once.
RUST, RUST2, CREAM, CREAM2, PINK, PINK2, MINT, MINT2, SKY, SKY2 = (
    "8a4a2a", "6b3a24", "e2d6b8", "c9bb98", "d98a8a", "b56f72", "8fc2a8", "6a9a84", "8fb3c9", "6f8ea6")
RED, RED2, GOLD, GOLD2, NAVY, PURPLE, PURPLE2, WOOD, WOOD2, WOOD3 = (
    "a8443a", "7f3530", "c9a24a", "9c7c36", "2c3550", "6b4a7a", "4d3459", "8a7a66", "6a5d4e", "4a4038")
ASPH, ASPH2, CRACK, DIRT, GRASS, GRASS2, WEED, DEAD, IRON, IRON2 = (
    "5d5b57", "4c4a47", "2f2d2b", "6f604a", "6f7a4a", "5c663c", "4f6a35", "3d3530", "3e4248", "2b2e33")
WHITE, BONE, SKIN, BLUSH, INK, BLACK, GLASSV, VELVET, STRAW, TIN = (
    "f2eee4", "e8e0c8", "f0d2bc", "e8908a", "1e1c22", "17161a", "bfe9ff", "5a1f3a", "dcb873", "aeb6bd")
BULB, LAMPLIT, EYEGLOW, CANDLE, MOON = "f3ead2", "ffd98a", "9dff8a", "ffb54a", "f5f0d8"
EMIT = {LAMPLIT: 1.2, EYEGLOW: 2.0, CANDLE: 1.4}
kit.EMISSIVE = tuple(EMIT)

book = dict(origin=[-1040, -950], gate=[150, 0], places={}, footprints=[], wheel={}, carousel={}, singers=[],
            verity={}, jolly={}, ghosts={}, anomalies=[], reels=[], ride=[], scares=[], projector=[], lamps=[])
coll = kit.fresh("HappyReturns")
m = Builder()


def P(x, z, y=0.):
    return (x, -z, y)


def Q(x, z):
    """Blender (x, y) of game point (x, z), for the wall-mounted helpers."""
    return x, -z


def at(x, z, yaw, lx, ly):
    """Blender (x, y) of local offset (lx, ly) from game point (x, z) in a frame turned by yaw."""
    a, b = turn(yaw, lx, ly)
    return x + a, -z + b


def blk(x, z, y, w, d, h, col, b=None, yaw=0.):
    m.box(*P(x, z, y + h / 2), w, d, h, col, tilt_z=yaw)


def cyl(x, z, y, rows, col, n=14, mb=None):
    (mb or m).lathe([(y + h, r, r, -z, x) for h, r in rows], col, n)


def fy(dx, dz):
    """Yaw for a piece facing game direction (dx, dz)."""
    return facing_yaw(dx, -dz)


def foot(name, x, z, w, d, h, yaw=0.):
    book["footprints"].append([name, round(x, 2), round(z, 2), round(w, 2), round(d, 2), round(h, 2), round(yaw, 4)])


def place(key, x, z, y=0.):
    book["places"][key] = [round(x, 2), round(y, 2), round(z, 2)]


def rodg(a, b, r, col, mb=None, n=6):
    """Rod between two game points (x, y, z)."""
    (mb or m).rod(P(a[0], a[2], a[1]), P(b[0], b[2], b[1]), r, col, n)


def bulbs_ring(cx, cz, y, r, n, mb=None, rad=.12):
    for i in range(n):
        a = i * tau / n
        (mb or m).ball(*P(cx + r * cos(a), cz + r * sin(a), y), rad, BULB, 6, 4)


def weeds(x, z, k=5, col=WEED, s=1.):
    for i in range(k):
        a = i * 2.4 + x * .7
        h = (.5 + (i * 37 % 5) * .15) * s
        m.cone(*P(x + cos(a) * .35 * s, z + sin(a) * .35 * s, h / 2), .09 * s, .01, h, col if i % 3 else GRASS2,
               tilt_y=cos(a) * .35, tilt_x=sin(a) * .35, n=4)


def dead_tree(x, z, h=7., seed=0):
    m.cone(*P(x, z, h * .3), .45, .28, h * .6, DEAD, n=7)
    for i in range(5):
        a = seed + i * 1.37
        y0 = h * (.45 + i * .1)
        tip = (x + cos(a) * h * .35, y0 + h * .3, z + sin(a) * h * .35)
        rodg((x, y0, z), tip, .12 - i * .012, DEAD)
        rodg(tip, (tip[0] + cos(a + .8) * 1.1, tip[1] + .9, tip[2] + sin(a + .8) * 1.1), .05, DEAD)


def lamp_post(x, z, lean=0., lit=True, broken=False):
    """Ornate park lamp: fluted iron post, crossbar, twin globes. Lit ones get a Godot light at night."""
    top = 4.6
    lx = sin(lean) * top
    rodg((x, 0, z), (x + lx, top, z), .09, IRON, n=8)
    cyl(x, z, 0, [(0, .3), (.35, .26), (.5, .14)], IRON2, 10)
    rodg((x + lx - .7, top - .1, z), (x + lx + .7, top - .1, z), .05, IRON)
    for s in (-1, 1):
        if broken and s > 0:
            m.ball(*P(x + lx + s * .7 + .4, z + .6, .12), .16, "d8d2c0", 6, 4)
            continue
        m.ball(*P(x + lx + s * .7, z, top + .15), .24, LAMPLIT if lit else "d8d2c0", 8, 6)
        m.cone(*P(x + lx + s * .7, z, top + .45), .12, .02, .18, IRON, n=6)
    if lit:
        book["lamps"].append([round(x + lx, 2), top + .2, round(z, 2)])


def bench(x, z, yaw, broken=False):
    for s in (-1, 1):
        obox(m, *Q(x, z), 0, yaw, s * .8, 0, .08, .5, .45, IRON)
    for i in range(3):
        if broken and i == 1:
            continue
        obox(m, *Q(x, z), .45, yaw, 0, -.15 + i * .15, 1.9, .11, .05, WOOD2)
    if not broken:
        for i in range(2):
            obox(m, *Q(x, z), .75 + i * .2, yaw, 0, -.27, 1.9, .05, .1, WOOD2)


def fence_run(a, b, gaps=()):
    """Chain-link fence between game points a and b: posts every 3 m, a top rail, sagging mesh panels."""
    ax, az = a
    bx, bz = b
    n = max(1, int(hypot(bx - ax, bz - az) / 3))
    for i in range(n + 1):
        t = i / n
        x, z = ax + (bx - ax) * t, az + (bz - az) * t
        lean = .12 if (i * 7) % 5 == 0 else 0.
        rodg((x, 0, z), (x + lean, 2.2, z), .05, IRON, n=5)
        if i < n and i not in gaps:
            t2 = (i + 1) / n
            x2, z2 = ax + (bx - ax) * t2, az + (bz - az) * t2
            rodg((x, 2.15, z), (x2, 2.15, z2), .035, IRON, n=4)
            yaw = atan2(-(z2 - z), x2 - x)
            obox(m, *Q((x + x2) / 2, (z + z2) / 2), .1, yaw, 0, 0, hypot(x2 - x, z2 - z) - .1, .02, 1.95 - (i % 3) * .12, "6f7378")
    foot("fence", (ax + bx) / 2, (az + bz) / 2, max(abs(bx - ax), .4), max(abs(bz - az), .4), 2.2)


# ================================================================================================
# ground: dead lawn, cracked asphalt walks, the central plaza
# ================================================================================================
blk(0, 0, -.06, 264, 244, .08, GRASS)
for i in range(60):                                                      # patchy dead grass
    x, z = ((i * 73) % 240) - 120, ((i * 131) % 220) - 110
    m.oval(*P(x, z, .03), 4 + i % 5, 3 + i % 4, .03, GRASS2 if i % 2 else DIRT, n=8, m=2)
blk(75, 0, 0, 150, 10, .06, ASPH)                                         # midway, gate to plaza
for x0, z0, x1, z1 in [(0, 0, -55, -50), (0, 0, -55, 52), (0, 0, 52, 56), (0, 0, -80, 0), (0, 0, -10, 72), (0, 0, 52, -48), (0, 0, 30, -85)]:
    L, a = hypot(x1 - x0, z1 - z0), atan2(z1 - z0, x1 - x0)
    m.box(*P((x0 + x1) / 2, (z0 + z1) / 2, .03), L, 5, .06, ASPH2, tilt_z=-a)
m.lathe([(.0, 24, 24, 0, 0), (.08, 24, 24, 0, 0)], ASPH, 40)
m.lathe([(.08, 23.6, 23.6, 0, 0), (.1, 23.6, 23.6, 0, 0)], "6a6560", 40)
for i in range(46):                                                       # cracks with weeds in them
    x, z = ((i * 53) % 150) - 30 if i < 26 else ((i * 41) % 40) - 20, ((i * 29) % 9) - 4.5 if i < 26 else ((i * 67) % 40) - 20
    a = i * 1.9
    m.strand([(*P(x, z, .1), .04), (*P(x + cos(a) * 1.6, z + sin(a) * 1.6, .1), .03), (*P(x + cos(a + .6) * 3, z + sin(a + .6) * 3, .1), .02)], CRACK, 3)
    if i % 3 == 0:
        weeds(x + cos(a) * 1.6, z + sin(a) * 1.6, 4)
for i in range(70):
    x, z = ((i * 97) % 250) - 125, ((i * 53) % 230) - 115
    if abs(z) < 7 and x > 0 or hypot(x, z) < 25:
        continue
    weeds(x, z, 6, s=1.4)

# ================================================================================================
# perimeter fence and the east gate
# ================================================================================================
fence_run((-128, -118), (128, -118), gaps=(30, 31, 60))
fence_run((-128, 118), (128, 118), gaps=(12, 13, 50))
fence_run((-128, -118), (-128, 118), gaps=(40, 41))
fence_run((128, -118), (128, -14), gaps=(9,))
fence_run((128, 14), (128, 118), gaps=(22,))
GX = 128.
for s in (-1, 1):                                                          # gate towers: striped, peeling
    z = s * 10.
    cyl(GX, z, 0, [(0, 1.9), (.6, 1.9), (.7, 1.6), (9.5, 1.5), (9.8, 1.9), (10.2, 1.9)], CREAM, 12)
    for k in range(5):
        cyl(GX, z, 1.4 + k * 1.7, [(0, 1.53), (.7, 1.53)], PINK if k % 2 else MINT, 12)
    m.cone(*P(GX, z, 12.2), 2.3, .05, 4.0, RED, n=10)
    m.ball(*P(GX, z, 14.4), .3, GOLD, 8, 5)
    rodg((GX, 14.4, z), (GX, 16.2, z), .04, IRON)
    m.box(*P(GX, z - .5 * s * 0, 15.6), .05, 1.1, .6, "8a3a35", tilt_y=.2)          # torn pennant
    for k in range(4):                                                       # peeling patches
        a = k * 1.6 + s
        m.oval(*P(GX + cos(a) * 1.52, z + sin(a) * 1.52, 3 + k * 1.6), .45, .45, .3, CREAM2, n=6, m=3)
    foot("gate_tower", GX, z, 4, 4, 10)
# arch with the sign, one letter fallen: HAPP_ RETURNS
arch = [(GX, 9.5 + 1.8 * sin(t * pi / 10), -10 + 20 * t / 10, .32) for t in range(11)]
m.strand([(*P(x, z, y), r) for x, y, z, r in arch], IRON, 7)
m.strand([(*P(x, z, y + .9), r * .8) for x, y, z, r in arch], IRON, 7)
for t in range(1, 10):
    x, y, z, r = arch[t]
    rodg((x, y, z), (x, y + .9, z), .05, IRON)
ea = fy(1, 0)                                                             # facing east, out toward the road
blk(GX + .3, 0, 9.9, .25, 17, 2.4, CREAM)
blk(GX + .45, 0, 9.9, .1, 17.4, .18, GOLD)
blk(GX + .45, 0, 12.2, .1, 17.4, .18, GOLD)
lettering(m, "HAPP   RETURNS", GX + .5, 0, 11.15, ea, 1.5, RED, fit=15.5, depth=.18)
lettering(m, "Y", GX + 4.2, -5.2, .35, fy(1, -.3), 1.3, RED, depth=.18)          # the fallen Y, face up in the weeds
for i in range(26):
    bz = -8 + i * 16 / 25
    m.ball(*P(GX + .55, bz, 9.75), .1, BULB, 6, 4)
    m.ball(*P(GX + .55, bz, 12.45), .1, BULB, 6, 4)
signboard(m, "AMUSEMENT PARK  •  EST. 1931", *Q(GX + .3, 0), 8.6, ea, 11, 1.0, board=NAVY, ink=CREAM, rim=GOLD)
# chained gates hanging open, one fallen
for s, swing in ((-1, .9), (1, 1.6)):
    hx, hz = GX, s * 8.3
    a = swing * s
    for k in range(7):
        t = k / 6
        x, z = hx - sin(a) * 4 * t * (1 if s < 0 else 1), hz - s * cos(a) * 4 * t
        rodg((x, 0, z), (x, 3.0 - abs(t - .5) * .6, z), .05, IRON)
    rodg((hx, 3.0, hz), (hx - sin(a) * 4, 2.7, hz - s * cos(a) * 4), .06, IRON)
    rodg((hx, .2, hz), (hx - sin(a) * 4, .2, hz - s * cos(a) * 4), .06, IRON)
m.strand([(*P(GX - 1, -8.3 + k * .4, 1.2 - abs(k - 4) * .08), .06) for k in range(9)], IRON2, 5)     # broken chain
signboard(m, "CLOSED\nFOR THE SEASON", *Q(GX + .3, 5.2), 2.2, fy(1, 0), 2.4, 1.3, board=CREAM, ink=RED2, rim=RUST, out=.05)
# ticket booth and turnstiles
obox(m, *Q(118, -13), 0, 0, 0, 0, 3.4, 3.4, 3.0, PINK2)
obox(m, *Q(118, -13), 3.0, 0, 0, 0, 3.9, 3.9, .25, CREAM)
m.cone(*P(118, -13, 4.3), 3.0, .1, 2.2, MINT2, n=4)
window(m, *Q(119.7, -13), 1.0, fy(1, 0), 1.6, 1.2, frame=CREAM, pane="2a2a30", sill=CREAM2, bars=2)
signboard(m, "TICKETS", *Q(119.75, -13), 2.75, fy(1, 0), 2.2, .5, board=RED, ink=CREAM, rim=GOLD, out=.02)
foot("ticket_booth", 118, -13, 3.6, 3.6, 4)
for k in range(4):
    x, z = 122, -4.5 + k * 3
    cyl(x, z, 0, [(0, .25), (1.0, .2)], IRON, 8)
    for a in range(3):
        rodg((x, .9, z), (x + .8 * cos(a * tau / 3), .9, z + .8 * sin(a * tau / 3)), .04, TIN)
# the Avalon Psychical Society's caravan, parked outside the gate
TX, TZ = 146, 16.
ty = fy(0, -1)
obox(m, *Q(TX, TZ), .5, ty, 0, 0, 7.5, 2.6, 2.6, CREAM)
obox(m, *Q(TX, TZ), 1.5, ty, 0, -.02, 7.52, 2.62, .5, "3f6f8a")
m.oval(*P(TX, TZ, 3.1), 3.8, 1.35, .35, CREAM2, n=12, m=4)
for s in (-1, 1):
    m.disc(*P(TX + s * 2.2, TZ, .45), .45, .3, INK, axis="y", n=12)
window(m, *Q(TX - 1.8, TZ - 1.31), 1.5, ty, 1.3, .9, frame="3f6f8a", lit=LAMPLIT, sill=CREAM2, bars=1)
door(m, *Q(TX + 1.6, TZ - 1.31), .55, ty, w=.9, h=1.9, col="3f6f8a", frame=INK, lamp=LAMPLIT, round_top=False, step=WOOD2)
signboard(m, "AVALON PSYCHICAL SOCIETY\nFIELD OFFICE", *Q(TX - 1.8, TZ - 1.31), 3.35, ty, 3.8, .75, board=NAVY, ink=CREAM, rim=GOLD, out=.04)
rodg((TX - 3, 3.2, TZ), (TX - 3, 5.6, TZ), .04, IRON)
for k in range(4):
    rodg((TX - 3 - .6, 4.6 + k * .3, TZ), (TX - 3 + .6, 4.6 + k * .3, TZ), .02, IRON)
obox(m, *Q(TX, TZ - 3.6), 2.4, ty, 0, 0, 7, 3, .06, "3f6f8a")                       # awning
for s in (-1, 1):
    rodg((TX + s * 3.3, 0, TZ - 4.9), (TX + s * 3.3, 2.4, TZ - 4.9), .04, IRON)
obox(m, *Q(TX, TZ - 3.6), .75, ty, 0, 0, 2.4, .9, .06, WOOD2)                   # table of instruments
for s in (-1, 1):
    obox(m, *Q(TX, TZ - 3.6), 0, ty, s * 1.1, 0, .06, .8, .75, IRON)
obox(m, *Q(TX - .6, TZ - 3.6), .81, ty, 0, 0, .5, .35, .3, "4a4f57")
m.disc(*P(TX - .6, TZ - 3.79, .97), .09, .02, "9dd8ff", axis="y", n=8)
m.ball(*P(TX + .4, TZ - 3.6, .95), .15, "c9b37a", 8, 5)
rodg((TX + .4, 1.1, TZ - 3.6), (TX + .4, 1.4, TZ - 3.6), .02, IRON)
obox(m, *Q(TX + .9, TZ - 3.6), .81, ty, 0, 0, .3, .2, .2, INK)
foot("caravan", TX, TZ, 7.8, 2.8, 3.4)
place("trailer", TX, TZ - 4.6)

# ================================================================================================
# the midway: game stalls, Madame Verity, the popcorn stand and the high striker
# ================================================================================================
def stall(x, side, title, col, col2, kind):
    """Striped game stall on the midway; side −1 is the north row, 1 the south row. Its front faces the walk."""
    z = side * 11.
    yaw = fy(0, -side)
    cx, cy = Q(x, z)
    obox(m, cx, cy, 0, yaw, 0, 1.3, 6, 1.0, 1.1, col2)                       # counter
    obox(m, cx, cy, 1.1, yaw, 0, 1.3, 6.2, 1.2, .1, WOOD)
    obox(m, cx, cy, 0, yaw, 0, -1.5, 6, .2, 3.4, col2)                       # back wall
    for s_ in (-1, 1):
        obox(m, cx, cy, 0, yaw, s_ * 3, 0, .2, 3.2, 3.4, col2)
        obox(m, cx, cy, 0, yaw, s_ * 3, 1.9, .14, .14, 3.4, CREAM)
    obox(m, cx, cy, 3.4, yaw, 0, 0, 6.4, 3.4, .12, col)                      # roof
    for k in range(6):                                                         # striped awning, one stripe torn away
        if kind == "ring" and k == 4:
            continue
        bx, by = at(x, z, yaw, -2.5 + k, 2.3)
        m.box(bx, by, 3.2, 1.0, 1.2, .06, col if k % 2 else CREAM, tilt_z=yaw)
        m.cone(*at(x, z, yaw, -2.5 + k, 2.95), 2.75, .5, .02, .4, col if k % 2 else CREAM, n=3)
    signboard(m, title, *at(x, z, yaw, 0, 1.75), 4.15, yaw, 5.2, .75, board=col, ink=CREAM, rim=GOLD)
    if kind == "ring":                                                         # bottles and rings
        for k in range(12):
            bx, by = at(x, z, yaw, -2 + (k % 4) * 1.3, -.8 + (k // 4) * .35)
            cyl(bx, -by, 1.1 + (k // 4) * .25, [(0, .07), (.22, .07), (.3, .03), (.38, .03)], ["5f9f6a", "6fa7c9", "c96f6f"][k % 3], 7)
        obox(m, cx, cy, 1.1, yaw, 0, -.55, 5.4, 1.0, .25, WOOD2)
        obox(m, cx, cy, 1.35, yaw, 0, -.2, 5.4, .7, .25, WOOD2)
    if kind == "ducks":                                                        # tin ducks on a rail, one knocked over
        for k in range(7):
            bx, by = at(x, z, yaw, -2.4 + k * .8, -1.0)
            if k == 3:
                m.oval(bx, by, 1.35, .25, .15, .1, GOLD2, n=6)
                continue
            m.oval(bx, by, 1.7, .22, .12, .2, GOLD, n=7)
            m.ball(bx + .12, by, 1.98, .12, GOLD, 6, 4)
            m.cone(bx + .26, by, 1.96, .05, .01, .1, "d8752a", n=4)
        obox(m, cx, cy, 1.45, yaw, 0, -1.0, 6, .06, .06, TIN)
        for k in range(5):
            bx, by = at(x, z, yaw, -2 + k, -1.35)
            m.disc(bx, by, 2.6, .28, .04, [RED, CREAM][k % 2], axis="y", n=12)
    if kind == "hook":                                                         # the duck trough, dry
        bx, by = at(x, z, yaw, 0, -.2)
        m.lathe([(1.1, 2.4, .55, by, bx), (1.5, 2.4, .55, by, bx)], "5f8f9a", 16)
        for k in range(5):
            m.oval(bx - 1.6 + k * .8, by, 1.25, .18, .12, .12, "e8c25a", n=6)
        for k in range(3):
            hx, hy = at(x, z, yaw, -1 + k, 1.3)
            m.rod((hx, hy, 1.2), (hx, hy, 2.6), .02, WOOD3, 4)
    foot("stall", x, z, 6.4, 3.6, 3.6)


stall(95, -1, "RING TOSS", RED, CREAM2, "ring")
stall(80, 1, "HOOK-A-DUCK", SKY2, CREAM2, "hook")
stall(42, -1, "SHOOTING GALLERY", NAVY, "b8aa8a", "ducks")
# Madame Verity's glass booth (her figure is a moving part)
VX, VZ = 66., -10.5
vy = fy(0, 1)
obox(m, *Q(VX, VZ), 0, vy, 0, 0, 2.6, 2.0, .9, PURPLE2)
for s in (-1, 1):
    obox(m, *Q(VX, VZ), 0, vy, s * 1.25, 0, .16, 2.0, 3.2, GOLD2)
obox(m, *Q(VX, VZ), .9, vy, 0, .95, 2.4, .04, 2.2, GLASSV)
obox(m, *Q(VX, VZ), .9, vy, 0, -.95, 2.4, .06, 2.2, VELVET)
obox(m, *Q(VX, VZ), 3.1, vy, 0, 0, 2.8, 2.2, .3, PURPLE)
m.oval(*P(VX, VZ, 3.6), 1.4, 1.1, .5, GOLD2, n=10, m=4)
lettering(m, "MADAME VERITY", *Q(VX, VZ + 1.12), 3.25, vy, .26, GOLD, fit=2.4, depth=.05)
signboard(m, "SHE SEES ALL\n5¢", *Q(VX - 1.95, VZ + .8), 1.2, vy, .9, .6, board=VELVET, ink=GOLD, rim=GOLD2, size=.18)
obox(m, *Q(VX - 1.95, VZ + .7), 0, vy, 0, 0, .1, .1, 1.0, GOLD2)
obox(m, *Q(VX, VZ), .9, vy, 0, -.2, 1.4, .6, .08, VELVET)
m.ball(*P(VX, VZ + .2, 1.2), .24, "b9dcff", 10, 7)                                  # crystal ball
cyl(VX, VZ + .2, .98, [(0, .18), (.08, .12)], GOLD2, 8)
book["verity"] = dict(body=[VX, .98, VZ - .45], yaw=fy(0, 1))
place("verity", VX, VZ + 2.4)
foot("verity", VX, VZ, 2.8, 2.2, 3.6)
# popcorn stand with a striped roof and a spilt bucket
PX, PZ = 56., 10.5
obox(m, *Q(PX, PZ), 0, 0, 0, 0, 2.2, 1.4, 1.0, RED)
obox(m, *Q(PX, PZ), 1.0, 0, 0, 0, 2.0, 1.2, 1.2, GLASSV)
obox(m, *Q(PX, PZ), 2.2, 0, 0, 0, 2.3, 1.5, .15, RED2)
for k in range(8):
    m.cone(*P(PX - .9 + k * .26, PZ, 2.6), .17, .02, .6, CREAM if k % 2 else RED, n=4)
for s in (-1, 1):
    m.disc(*P(PX + s * .9, PZ + .75, .35), .35, .08, GOLD2, axis="y", n=10)
lettering(m, "POPCORN 5¢", *Q(PX, PZ - .72), .55, fy(0, -1), .3, CREAM, fit=1.9, depth=.04)
cyl(PX - 1.8, PZ - 1.2, 0, [(0, .16), (.4, .2)], RED, 8)
for k in range(10):
    m.ball(*P(PX - 1.8 + cos(k) * .6, PZ - 1.5 + sin(k * 1.3) * .5, .06), .07, "f3e6c0", 5, 3)
place("popcorn", PX, PZ - 2.4)
foot("popcorn", PX, PZ, 2.4, 1.6, 2.8)
# high striker: TEST YOUR STRENGTH, the bell long gone
SX, SZ = 30., 11.
obox(m, *Q(SX, SZ), 0, 0, 0, 0, .9, .4, 8.5, CREAM)
for k in range(8):
    obox(m, *Q(SX, SZ), .6 + k * .95, 0, 0, -.22, .7, .05, .5, [RED, GOLD, MINT, SKY][k % 4])
for k, w in enumerate(["WEAKLING", "CUTIE", "BIG BOY", "HERO", "CHAMP"]):
    lettering(m, w, *Q(SX, SZ - .25), 1.2 + k * 1.5, fy(0, -1), .16, INK, fit=.62, depth=.02)
obox(m, *Q(SX, SZ - .9), 0, 0, 0, 0, 1.3, .9, .35, WOOD2)
m.oval(*P(SX + 1.1, SZ - 1.3, .2), .7, .18, .18, WOOD, tilt_z=.6, n=8)                   # the mallet
rodg((SX + 1.1, .2, SZ - 1.3), (SX + 2.4, .1, SZ - 2.2), .05, WOOD)
place("strength", SX, SZ - 2)
foot("strength", SX, SZ, 1.4, 1.4, 8.5)
for x in range(20, 120, 16):
    for s in (-1, 1):
        lamp_post(x + (4 if s > 0 else 0), s * 6.2, lean=.06 if (x // 16) % 3 == 1 and s > 0 else 0.,
                  lit=(x // 16 + (s > 0)) % 2 == 0, broken=x == 52 and s < 0)
for x in range(20, 120, 16):                                                 # faded bunting, some strings down
    if x == 68:
        m.strand([(*P(x, -6.2 + k * 1.24, .15 + (k % 2) * .05), .02) for k in range(11)], IRON2, 3)
        continue
    sag = [(x + 2, 4.3 - 1.1 * sin(k / 10 * pi), -6.2 + k * 1.24) for k in range(11)]
    m.strand([(*P(px, pz, py), .02) for px, py, pz in sag], IRON2, 3)
    for k, (px, py, pz) in enumerate(sag[:-1]):
        if (k + x) % 7 == 3:
            continue
        m.cone(*P(px, pz + .6, py - .3), .32, .01, .55, [RED, CREAM, SKY, GOLD, MINT][k % 5], tilt_x=pi, n=3)
for x, z, yaw, br in [(104, -6.5, 0, False), (70, 6.5, pi, True), (38, -6.5, 0, False), (14, 26, .8, True), (-18, -24, 2.4, False), (22, -22, -2.4, False)]:
    bench(x, z, yaw, br)

# ================================================================================================
# the carousel: Merry Memories (the turning top and horses are a moving part)
# ================================================================================================
cyl(0, 0, 0, [(0, 9.6), (.35, 9.6), (.45, 9.2), (.55, 9.2)], WOOD2, 32)
for i in range(32):
    a = i * tau / 32
    m.box(*P(9.5 * cos(a), 9.5 * sin(a), .25), .8, .1, .3, GOLD2 if i % 2 else CREAM2, tilt_z=-a)
for i in range(4):                                                         # steps up to the deck
    a = i * tau / 4 + .4
    m.box(*P(10.3 * cos(a), 10.3 * sin(a), .15), 2.2, .9, .3, WOOD3, tilt_z=-a + pi / 2)
cyl(0, 0, .5, [(0, 1.3), (6.5, 1.1)], CREAM, 16)                           # the centre drum, organ inside
for k in range(8):
    a = k * tau / 8
    m.box(*P(1.18 * cos(a), 1.18 * sin(a), 3.5), .7, .06, 4.5, [PINK, MINT, SKY, GOLD][k % 4], tilt_z=-a + pi / 2)
book["carousel"] = dict(center=[0, .55, 0], radius=8.6)
place("carousel", 0, 11.5)
foot("carousel", 0, 0, 2.8, 2.8, 7)
signboard(m, "MERRY MEMORIES", *Q(0, -13.5), 2.6, fy(0, -1), 4.4, .8, board=PINK2, ink=CREAM, rim=GOLD)
for s in (-1, 1):
    rodg((s * 2.1, 0, -13.5), (s * 2.1, 2.2, -13.5), .06, IRON)

# ================================================================================================
# the Sky Wheel (rotor and gondolas are moving parts)
# ================================================================================================
WX, WZ, WR, WH = -55., -55., 17., 19.5
for s in (-1, 1):                                                          # A-frames
    for f in (-1, 1):
        rodg((WX + s * 2.2, 0, WZ + f * 8.5), (WX + s * 1.3, WH, WZ), .32, "9a9488", n=8)
    for k in range(5):
        y = 2 + k * 3.4
        t = y / WH
        rodg((WX + s * (2.2 - .9 * t), y, WZ - 8.5 * (1 - t)), (WX + s * (2.2 - .9 * t), y, WZ + 8.5 * (1 - t)), .1, "9a9488")
        if k < 4:
            t2 = (y + 3.4) / WH
            rodg((WX + s * (2.2 - .9 * t), y, WZ - 8.5 * (1 - t)), (WX + s * (2.2 - .9 * t2), y + 3.4, WZ + 8.5 * (1 - t2)), .07, "8a847a")
rodg((WX - 1.8, WH, WZ), (WX + 1.8, WH, WZ), .45, IRON2)
blk(WX, WZ, 0, 9, 19, .5, "6a6560")
blk(WX + 5, WZ, 0, 4, 6, 1.0, WOOD2)                                       # loading platform
obox(m, *Q(WX + 9, WZ + 7), 0, 0, 0, 0, 2.2, 2.2, 2.6, SKY2)
m.cone(*P(WX + 9, WZ + 7, 3.2), 1.8, .1, 1.3, CREAM, n=4)
signboard(m, "SKY WHEEL", *Q(WX + 9, WZ + 8.15), 3.2, fy(0, 1), 2.4, .55, board=SKY2, ink=CREAM, rim=GOLD)
signboard(m, "NO RIDERS\nAFTER DARK", *Q(WX + 7.4, WZ - 3), 1.6, fy(1, 0), 1.6, .9, board=CREAM, ink=RED2, rim=RUST, size=.24)
rodg((WX + 7.4, 0, WZ - 3), (WX + 7.4, 1.1, WZ - 3), .05, IRON)
book["wheel"] = dict(center=[WX, WH, WZ], radius=WR, gondolas=12)
place("wheel", WX + 9, WZ)
foot("wheel_a", WX, WZ, 5, 18, 6)
foot("wheel_booth", WX + 9, WZ + 7, 2.4, 2.4, 3.4)

# ================================================================================================
# The Last Hurrah: a wooden coaster with its lift hill snapped in the 1963 storm
# ================================================================================================
def coaster_point(t):
    """Track centreline, t in 0..1 round an oval north of the plaza, with hills."""
    a = t * tau
    x, z = -25 + 72 * cos(a), -96 + 17 * sin(a)
    y = 3.2 + 10 * max(0., sin(a * 2 - .6)) ** 1.5 + 5.5 * max(0., -cos(a)) ** 3
    return x, y, z


N = 150
pts = [coaster_point(i / N) for i in range(N + 1)]
GAP = range(82, 88)                                                        # the broken stretch
for i in range(N):
    if i in GAP:
        continue
    (x, y, z), (x2, y2, z2) = pts[i], pts[i + 1]
    dx, dz = x2 - x, z2 - z
    L = hypot(dx, dz)
    nx, nz = -dz / L, dx / L
    for s in (-1, 1):                                                      # rails and ties
        rodg((x + nx * .65 * s, y, z + nz * .65 * s), (x2 + nx * .65 * s, y2, z2 + nz * .65 * s), .07, TIN, n=5)
    a = atan2(dz, dx)
    m.box(*P(x, z, y - .12), .22, 1.8, .14, WOOD2, tilt_z=-a)
    m.box(*P((x + x2) / 2, (z + z2) / 2, y - .3), L, 1.6, .12, WOOD3, tilt_z=-a)
    if i % 3 == 0:                                                         # bents: two legs, cross braces
        for s in (-1, 1):
            rodg((x + nx * 1.2 * s, 0, z + nz * 1.2 * s), (x + nx * .7 * s, y - .3, z + nz * .7 * s), .13, WOOD, n=5)
        for k in range(1, int(y // 3) + 1):
            h = k * 3.
            rodg((x + nx * 1.15 * s, h, z + nz * 1.15 * s), (x - nx * 1.15 * s, h, z - nz * 1.15 * s), .07, WOOD)
            rodg((x + nx * 1.15, h - 3, z + nz * 1.15), (x - nx * 1.0, h, z - nz * 1.0), .05, WOOD2)
        if i % 9 == 0:
            foot("coaster_bent", x, z, 2.8, 2.8, y, -a)
# splintered ends either side of the gap, a dangling car, fallen timbers
for i, d in ((GAP[0], -1), (GAP[-1] + 1, 1)):
    x, y, z = pts[i]
    for k in range(5):
        rodg((x, y, z), (x + d * (1.2 + k * .2), y - .4 - k * .35, z + (k - 2) * .3), .08, WOOD3)
x, y, z = pts[GAP[0]]
car = pts[GAP[0] - 2]
rodg((car[0], car[1], car[2]), (car[0] + 1.0, car[1] - 3.2, car[2]), .04, IRON)
m.box(*P(car[0] + 1.1, car[2], car[1] - 4.2), 1.2, 2.4, 1.0, RED, tilt_y=.9)
m.box(*P(car[0] + 1.1, car[2], car[1] - 3.6), 1.1, 2.3, .2, GOLD2, tilt_y=.9)
for k in range(9):
    xx, zz = pts[GAP[0] + k % 6][0] + (k - 4) * .8, pts[GAP[0]][2] + (k % 3 - 1) * 1.8
    m.box(*P(xx, zz, .25 + (k % 2) * .25), 5 + k % 3, .3, .3, WOOD3, tilt_z=k * .7, tilt_y=.15 * (k % 2))
# the station shed at the east end
CX, CZ = 45, -96
blk(CX, CZ, 0, 9, 7, 2.4, WOOD2)
blk(CX, CZ, 2.4, 9.4, 7.4, .2, CREAM)
m.gable(*P(CX, CZ, 2.6), 9.6, 7.6, 2.0, RED2, over=.2)
for s in (-1, 1):
    for k in range(3):
        rodg((CX - 4 + k * 4, 0, CZ + s * 3.3), (CX - 4 + k * 4, 2.4, CZ + s * 3.3), .1, CREAM)
signboard(m, "THE LAST HURRAH", *Q(CX, CZ + 3.75), 4.0, fy(0, 1), 6.4, .9, board=RED2, ink=CREAM, rim=GOLD)
signboard(m, "YOU MUST BE THIS TALL\nTO RIDE", *Q(CX - 5.2, CZ + 4.6), 1.6, fy(0, 1), 1.6, .7, board=CREAM, ink=INK, rim=RED, size=.17)
rodg((CX - 5.2, 0, CZ + 4.6), (CX - 5.2, 1.25, CZ + 4.6), .05, IRON)
obox(m, *Q(CX + 2.5, CZ + 2.4), 0, 0, 0, 0, .6, .4, 1.0, IRON)                       # the brake lever
rodg((CX + 2.5, 1.0, CZ + 2.4), (CX + 2.9, 1.9, CZ + 2.4), .05, IRON)
m.ball(*P(CX + 2.9, CZ + 2.4, 1.95), .1, RED, 6, 4)
place("coaster", CX + 1, CZ + 5.5)
foot("coaster_station", CX, CZ, 9.4, 7.4, 4.6)

# ================================================================================================
# Grimsby's Ghost Train: a grinning moon face over the tunnel, a dark winding interior
# ================================================================================================
GX0, GX1, GZ0, GZ1, GHT = 39., 71., -71., -49., 9.
gy = fy(0, 1)
blk((GX0 + GX1) / 2, (GZ0 + GZ1) / 2, 0, GX1 - GX0, GZ1 - GZ0, .1, "1c1a20")
blk((GX0 + GX1) / 2, GZ0 + .2, 0, GX1 - GX0, .4, GHT, "3a3242")
for x in (GX0 + .2, GX1 - .2):
    blk(x, (GZ0 + GZ1) / 2, 0, .4, GZ1 - GZ0, GHT, "3a3242")
for x0, x1 in ((GX0, 45.5), (48.5, 61.5), (64.5, GX1)):                   # front wall with two tunnel openings
    blk((x0 + x1) / 2, GZ1 - .2, 0, x1 - x0, .4, GHT, "3a3242")
for x in (47, 63):
    blk(x, GZ1 - .2, 3.2, 3, .4, GHT - 3.2, "3a3242")
blk((GX0 + GX1) / 2, (GZ0 + GZ1) / 2, GHT, GX1 - GX0 + .6, GZ1 - GZ0 + .6, .3, "2b2733")
for k in range(9):                                                         # crenellated, crooked parapet
    x = GX0 + 1.6 + k * 3.6
    blk(x, GZ1 - .2, GHT + .3, 1.6, .5, 1.0 + (k % 3) * .35, "3a3242", yaw=(k % 2 - .5) * .1)
# facade: purple boards, a big moon face, bats, the title
blk(55, GZ1 + .05, 0, GX1 - GX0 + .4, .1, 1.0, "26222c")
mx, mz, my = 55., GZ1 + .35, 5.0
m.oval(*P(mx, mz, my), 4.4, .5, 3.4, MOON, n=20, m=8)
for s in (-1, 1):
    eye(m, mx + s * 1.6, -mz - .45, my + 1.0, .62, iris=EYEGLOW, aim=(s * -.15, -1, -.1), lid=MOON, sleepy=.12)
m.strand([(*P(mx - 2.6 + k * .52, mz + .45, my - 1.0 - .8 * sin(k / 10 * pi)), .18) for k in range(11)], INK, 6)
for k in range(9):                                                         # teeth
    m.box(*P(mx - 2.0 + k * .5, mz + .5, my - 1.2 - .65 * sin((k + .5) / 9 * pi)), .34, .1, .42, BONE)
blk(55, GZ1 + .3, GHT - .9, 15, .3, 1.7, "26222c")
blk(55, GZ1 + .4, GHT - .95, 15.4, .3, .12, "c9e85a")
lettering(m, "GRIMSBY'S", *Q(55, GZ1 + .5), GHT - .05, gy, 1.25, "c9e85a", fit=13, depth=.14)
for k in range(11):                                                       # boarded stripes
    blk(GX0 + 1.5 + k * 2.9, GZ1 + .05, 1.0, .7, .12, GHT - 2.2, "2f2a38")
for x in (44.5, 65.5):                                                     # lanterns flanking the tunnels
    rodg((x, 2.4, GZ1 + .1), (x, 2.4, GZ1 + .7), .05, IRON)
    m.ball(*P(x, GZ1 + .75, 2.15), .22, CANDLE, 8, 5)
    m.cone(*P(x, GZ1 + .75, 2.5), .26, .05, .3, IRON, n=6)
lettering(m, "GHOST  TRAIN", *Q(55, GZ1 + .5), 1.15, gy, .62, "c9e85a", fit=10, depth=.1, out=.15)
for k in range(6):                                                          # bats
    bx, by = 41 + k * 5.6 + (k % 2) * 1.5, 6.6 + (k % 3) * .9
    for s in (-1, 1):
        m.box(*P(bx + s * .45, GZ1 + .42, by + .1), .9, .05, .3, INK, tilt_y=s * .35)
    m.ball(*P(bx, GZ1 + .45, by), .2, INK, 6, 4)
for x, txt in ((47, "IN"), (63, "OUT")):
    blk(x, GZ1 + .1, 3.0, 3.6, .3, .45, GOLD2)
    lettering(m, txt, *Q(x, GZ1 + .3), 3.22, gy, .3, INK, depth=.04)
    for k in range(2):                                                    # tattered curtain strips
        for j in range(6):
            blk(x - 1.3 + j * .52, GZ1 - .45 - k * .1, .3 + (j % 2) * .2, .44, .04, 2.7 - (j % 2) * .2, "222026" if k else VELVET)
# the boarding platform and rails out front
blk(55, -44.5, 0, 20, 4.5, .45, WOOD2)
for x in (46, 64):
    blk(x, -44.5, .45, .2, 4.4, .9, CREAM2)
signboard(m, "KEEP HANDS INSIDE\nTHE CAR", *Q(67.5, -42.6), 1.7, fy(0, 1), 2.6, .8, board=CREAM, ink=INK, rim=RED, size=.22)
rodg((67.5, 0, -42.6), (67.5, 1.3, -42.6), .05, IRON)
# interior: a winding track, painted flats and the scare scenes
RIDE = [(55, -42.5), (49, -42.5), (47, -45), (47, -51), (47, -55), (43, -57), (41.5, -61), (43, -66), (49, -68.5),
        (57, -68.5), (65, -67), (68.5, -62), (66, -57), (61, -59), (57, -56), (61, -53), (63, -51), (63, -45), (61, -42.5), (55, -42.5)]
book["ride"] = [[x, .55, z] for x, z in RIDE]
for (x, z), (x2, z2) in zip(RIDE, RIDE[1:]):
    L = hypot(x2 - x, z2 - z)
    a = atan2(z2 - z, x2 - x)
    for s in (-1, 1):
        nx, nz = -(z2 - z) / L * .4 * s, (x2 - x) / L * .4 * s
        rodg((x + nx, .14, z + nz), (x2 + nx, .14, z2 + nz), .04, TIN)
    m.box(*P((x + x2) / 2, (z + z2) / 2, .06), L, .3, .08, CRACK, tilt_z=-a)
for x0, z0, x1, z1 in [(44.8, -59, 44.8, -64), (50, -52, 50, -65), (45, -65, 62, -65), (53, -59, 64, -63), (53, -52, 58, -52), (67, -58, 67, -52)]:
    L, a = hypot(x1 - x0, z1 - z0), atan2(z1 - z0, x1 - x0)
    m.box(*P((x0 + x1) / 2, (z0 + z1) / 2, 2.3), L, .25, 4.6, "2a2532", tilt_z=-a)


def scare(key, x, z, face_to):
    """Register a scare scene the ride lights and pops as the car passes."""
    book["scares"].append(dict(key=key, at=[x, 1.4, z], look=[face_to[0], 1.4, face_to[1]]))


# 1 the coffin: a skeleton sits up (the skeleton is a moving part)
obox(m, *Q(44, -50), 0, fy(1, 0), 0, 0, .9, 2.2, .5, WOOD3)
obox(m, *Q(44, -50), .5, fy(1, 0), .05, 0, 1.0, 2.3, .08, "3a2a20")
for k in range(5):
    m.box(*P(43.6, -52 + k * .35, .8 + k * .12), .5, .1, .9, "3d3030", tilt_y=.1)            # candles behind
    cyl(43.4, -52 + k * .9, .6, [(0, .06), (.3, .06)], CREAM, 6)
    m.ball(*P(43.4, -52 + k * .9, .95), .05, CANDLE, 5, 3)
scare("coffin", 44.2, -50, (47, -50))
# 2 the bat cave: a cloud of bats over the track
for k in range(14):
    a = k * 2.1
    bx, bz, by = 43 + cos(a) * 1.8, -60 + sin(a) * 2.2, 3.2 + (k % 4) * .4
    m.ball(*P(bx, bz, by), .14, INK, 5, 3)
    for s in (-1, 1):
        m.box(*P(bx + s * .3, bz, by + .05), .55, .03, .18, INK, tilt_y=s * .4)
    rodg((bx, by, bz), (bx, 4.5, bz), .01, IRON2)
scare("bats", 43, -60, (42, -63))
# 3 the spider: a huge one dropping on a thread
m.oval(*P(45.5, -66.8, 3.4), .9, .8, .7, "2d2a28", n=10, m=6)
m.ball(*P(45.5, -66.1, 3.3), .45, "2d2a28", 8, 6)
for s in (-1, 1):
    m.ball(*P(45.5 + s * .18, -65.75, 3.45), .1, "ff4a3a", 6, 4)
    for k in range(4):
        a = .5 + k * .45
        rodg((45.5 + s * .5, 3.4, -66.6 + k * .3 - .4), (45.5 + s * 1.6, 3.9, -66.4 + k * .5 - .7), .05, "2d2a28")
        rodg((45.5 + s * 1.6, 3.9, -66.4 + k * .5 - .7), (45.5 + s * 2.1, 2.6, -66.2 + k * .6 - .9), .04, "2d2a28")
rodg((45.5, 4.1, -66.8), (45.5, 8.8, -66.8), .015, WHITE)
for k in range(6):                                                          # cobwebs in the corner
    rodg((40, 8.5 - k * .5, -70.5), (40 + k * .6, 8.5, -70.5 + k * .3), .012, WHITE)
scare("spider", 45.5, -66.4, (47, -68.5))
# 4 the portrait gallery: eyes that follow the car
for k in range(4):
    x = 51 + k * 3.6
    blk(x, -70.5, 2.2, 1.6, .12, 2.1, GOLD2)
    blk(x, -70.42, 2.35, 1.3, .1, 1.8, ["4a3a5a", "3a4a3a", "5a3a3a", "3a3a5a"][k])
    m.oval(*P(x, -70.35, 3.5), .32, .05, .42, SKIN, n=8, m=4)
    for s in (-1, 1):
        m.ball(*P(x + s * .11, -70.3, 3.58), .05, EYEGLOW, 5, 3)
    m.oval(*P(x, -70.36, 2.85), .45, .05, .4, "2a2030", n=8, m=3)
scare("portraits", 56, -70, (57, -68.5))
# 5 the bride: a ghost waits by a broken organ (the ghost is a moving part)
blk(69, -64, 0, 1.4, 3.2, 1.2, WOOD3)
for k in range(8):
    cyl(69.4, -65.4 + k * .4, 1.2, [(0, .08), (1.2 + (k % 4) * .5, .08)], "b8a878", 6)
scare("bride", 68.2, -62, (68.5, -60))
# 6 the hall of mirrors: tall panels catch the car's lamp
for k in range(5):
    x, z = 63.7 + (k % 2) * .3, -56.6 + k * .9
    blk(x, z, .2, .1, .8, 2.8, GOLD2)
    blk(x - .07, z, .35, .04, .66, 2.5, "c9dbe8")
scare("mirrors", 63.4, -55, (61, -55))
book["places"]["ghost_train"] = [55, 0, -41]
foot("ghost_train", 55, -60, GX1 - GX0, GZ1 - GZ0, GHT)
foot("ghost_platform", 55, -44.5, 20, 4.5, .45)

# ================================================================================================
# the Topsy-Turvy House: a funhouse leaning over its own porch
# ================================================================================================
FX, FZ = 56., 60.
fyaw = fy(-.3, -1)
fx, fyb = Q(FX, FZ)
for k, (w, d, h, col) in enumerate([(14, 9, 4.2, PINK2), (12.4, 8.2, 3.6, MINT2), (10.4, 7.4, 3.1, SKY2)]):
    y0 = [0, 4.0, 7.4][k]
    lean = (-.06, .09, -.13)[k]                                                  # each storey leans its own way
    sx, sy_ = turn(fyaw, [0, .9, -.6][k], 0)
    m.box(fx + sx, fyb + sy_, y0 + h / 2, w, d, h, col, tilt_z=fyaw + k * .07, tilt_y=lean)
    m.box(fx + sx, fyb + sy_, y0 + h + .1, w + .5, d + .5, .25, CREAM, tilt_z=fyaw + k * .07, tilt_y=lean)
    for j in range(3 - k):
        lx = -w / 3 + j * w / 3 if k < 2 else 0
        wx, wy = turn(fyaw + k * .07, lx + [0, .9, -.6][k], d / 2)
        window(m, fx + wx, fyb + wy, y0 + .9, fyaw + k * .07, 1.3, 1.6, frame=CREAM, pane="1e1c26", sill=CREAM, bars=1)
        for s_ in (-1, 1):                                                        # something peering out
            ex, ey = turn(fyaw + k * .07, lx + [0, .9, -.6][k] + s_ * .22, d / 2 + .06)
            m.ball(fx + ex, fyb + ey, y0 + 1.8, .09, EYEGLOW if (j + k) % 2 == 0 else "1e1c26", 6, 4)
for k in range(3):                                                           # painted polka dots and stars
    w, d, y0 = [(14, 9, 0), (12.4, 8.2, 4.0), (10.4, 7.4, 7.4)][k]
    for j in range(6):
        lx = -w / 2 + .9 + j * (w - 1.8) / 5
        if abs(lx) < 1.6 and k == 0:
            continue
        dx_, dy_ = turn(fyaw + k * .07, lx + [0, .9, -.6][k], d / 2 + .03)
        m.oval(fx + dx_, fyb + dy_, y0 + .5 + (j % 2) * (2.4 if k < 2 else 1.9), .32, .05, .32, [GOLD, CREAM, RED, MINT][(j + k) % 4], tilt_z=fyaw + k * .07, n=8, m=3)
m.cone(fx - .6, fyb, 12.4, 5.8, .1, 4.0, PURPLE, tilt_y=.14, n=4)
m.ball(fx + .1, fyb, 14.5, .35, GOLD, 8, 5)
m.box(fx + 3.5, fyb + 1.5, 13.0, .9, .9, 3.0, BRICK2 if False else "7f3a28", tilt_y=-.25)          # crooked chimney
bx_, by_ = turn(fyaw, 0, 5.6)
p = (fx, fyb)
m.rod((p[0] + bx_ - 2.2 * cos(fyaw), p[1] + by_ - 2.2 * sin(fyaw), 1.6), (p[0] + bx_ + 2.2 * cos(fyaw), p[1] + by_ + 2.2 * sin(fyaw), 1.6), 1.6, "e0a13a", 16)
m.rod((p[0] + bx_ - 2.25 * cos(fyaw), p[1] + by_ - 2.25 * sin(fyaw), 1.6), (p[0] + bx_ + 2.25 * cos(fyaw), p[1] + by_ + 2.25 * sin(fyaw), 1.6), 1.25, "1e1c26", 14)
for k in range(8):                                                          # the barrel's spiral stripes
    a = k * tau / 8
    m.rod((p[0] + bx_ - 2.25 * cos(fyaw), p[1] + by_ - 2.25 * sin(fyaw), 1.6 + 1.62 * sin(a)),
          (p[0] + bx_ + 2.25 * cos(fyaw), p[1] + by_ + 2.25 * sin(fyaw), 1.6 + 1.62 * sin(a + .8)), .08, RED, 4)
signboard(m, "TOPSY-TURVY HOUSE", *(lambda q: (p[0] + q[0], p[1] + q[1]))(turn(fyaw, 0, 4.9)), 5.0, fyaw, 7, 1.0, board=PURPLE2, ink=GOLD, rim=GOLD2)
place("funhouse", FX - 2, FZ - 8)
foot("funhouse", FX + .6, FZ, 14.5, 9.5, 12, fyaw)

# ================================================================================================
# the Jubilee Theatre: an open-air bandshell where the Tin Quartet still stands ready
# ================================================================================================
JX, JZ = -55., 52.
jyaw = fy(55, -52)                                                         # facing back toward the plaza
jx, jy = Q(JX, JZ)
obox(m, jx, jy, 0, jyaw, 0, 0, 14, 9, 1.2, WOOD2)
obox(m, jx, jy, 1.2, jyaw, 0, .1, 13.6, 8.6, .1, WOOD)
for k in range(13):                                                          # bandshell arches, ring by ring
    a = k / 12 * pi
    r = 7.4
    for d in range(5):
        dr = r - d * .9
        lx, lz = -dr * cos(a), 1.2 + dr * .95 * sin(a)
        lx2, lz2 = -dr * cos(a + pi / 12), 1.2 + dr * .95 * sin(a + pi / 12)
        if k < 12:
            pa, pb = turn(jyaw, lx, 3.6 - d * 1.6), turn(jyaw, lx2, 3.6 - d * 1.6)
            m.rod((jx + pa[0], jy + pa[1], lz), (jx + pb[0], jy + pb[1], lz2), .28 - d * .02, [CREAM, PINK, CREAM2, MINT, CREAM][d], 6)
obox(m, jx, jy, 1.2, jyaw, 0, -3.9, 9, .3, 4.6, "4a2a3a")
for k in range(7):                                                           # star cut-outs on the backcloth
    obox(m, jx, jy, 2.4 + (k % 3) * .9, jyaw, -3.3 + k * 1.1, -3.7, .3, .06, .3, GOLD2)
signboard(m, "JUBILEE THEATRE", *(lambda q: (jx + q[0], jy + q[1]))(turn(jyaw, 0, 3.3)), 9.0, jyaw, 6, .9, board=NAVY, ink=GOLD, rim=GOLD2)
for k in range(10):                                                          # footlights
    q = turn(jyaw, -5.4 + k * 1.2, 4.2)
    m.ball(jx + q[0], jy + q[1], 1.35, .12, BULB, 6, 4)
singers = []
for k in range(4):
    q = turn(jyaw, -2.7 + k * 1.8, .4)
    singers.append([round(JX + q[0], 2), 1.3, round(JZ - q[1], 2), round(jyaw, 4)])
book["singers"] = singers
for r in range(4):                                                           # audience benches
    for s in (-1, 1):
        q = turn(jyaw, s * 3.6, 9 + r * 2.4)
        g = (JX + q[0], JZ - q[1])
        bench(g[0], g[1], jyaw + pi, broken=(r + s) % 3 == 0)
q = turn(jyaw, 0, 19.5)                                                     # the projection booth
obox(m, jx + q[0], jy + q[1], 0, jyaw, 0, 0, 3, 2.4, 2.8, WOOD2)
obox(m, jx + q[0], jy + q[1], 2.8, jyaw, 0, 0, 3.4, 2.8, .2, CREAM)
porthole(m, *(lambda u: (jx + q[0] + u[0], jy + q[1] + u[1]))(turn(jyaw, 0, -1.22)), 2.0, jyaw + pi, .3, rim=GOLD2, pane="1e1c22")
signboard(m, "PROJECTION", *(lambda u: (jx + q[0] + u[0], jy + q[1] + u[1]))(turn(jyaw, 0, 1.22)), 2.3, jyaw, 2.4, .45, board=NAVY, ink=CREAM, rim=GOLD2)
u = turn(jyaw, 0, 17.2)
book["projector"] = [round(JX + u[0], 2), 0, round(JZ - u[1], 2)]
place("theatre", JX + turn(jyaw, 0, 7)[0], JZ - turn(jyaw, 0, 7)[1])
foot("theatre", JX, JZ, 14, 9, 9, jyaw)
foot("projection", JX + q[0], JZ - q[1], 3.2, 2.6, 3, jyaw)

# ================================================================================================
# the Whirligig swings, and the bumper car pavilion
# ================================================================================================
WGX, WGZ = -82., 0.
cyl(WGX, WGZ, 0, [(0, 1.6), (.5, 1.2), (.7, .55), (11, .45), (11.2, .9)], CREAM2, 12)
for k in range(6):
    cyl(WGX, WGZ, 1 + k * 1.7, [(0, .5), (.8, .5)], [PINK, SKY][k % 2], 12)
m.lathe([(11.2, 1, 1, WGZ, WGX), (11.6, 6.5, 6.5, WGZ, WGX), (12.0, 6.5, 6.5, WGZ, WGX), (13.8, .4, .4, WGZ, WGX)], SKY2, 16)
for k in range(16):
    a = k * tau / 16
    m.box(*P(WGX + 6.45 * cos(a), WGZ + 6.45 * sin(a), 11.8), .9, .08, .5, CREAM if k % 2 else PINK, tilt_z=-a + pi / 2)
for k in range(12):
    a = k * tau / 12 + .1
    x, z = WGX + 5.8 * cos(a), WGZ + 5.8 * sin(a)
    if k == 7:                                                              # one swing fallen in the weeds
        m.box(*P(x + 1.2, z, .15), .6, .5, .08, RED, tilt_z=a)
        m.strand([(*P(x + 1.2, z, .2), .02), (*P(x + 2.4, z + .6, .05), .02)], IRON, 3)
        continue
    sway = .25 if k % 3 else 0.
    tip = (x + cos(a) * sway, 3.2, z + sin(a) * sway)
    for s in (-.18, .18):
        rodg((x, 11.4, z + s), (tip[0], 3.4, tip[2] + s), .015, IRON)
    m.box(*P(tip[0], tip[2], tip[1]), .55, .5, .08, [RED, GOLD, SKY][k % 3], tilt_z=-a)
    m.box(*P(tip[0], tip[2], tip[1] + .3), .55, .06, .5, [RED, GOLD, SKY][k % 3], tilt_z=-a)
signboard(m, "WHIRLIGIG", *Q(WGX + 8, WGZ), 2.4, fy(1, 0), 3.0, .6, board=SKY2, ink=CREAM, rim=GOLD)
for s in (-1, 1):
    rodg((WGX + 8, 0, WGZ + s * 1.3), (WGX + 8, 2.1, WGZ + s * 1.3), .05, IRON)
place("swings", WGX + 9.5, WGZ)
foot("swings", WGX, WGZ, 2.4, 2.4, 13)
BCX, BCZ = -12., 80.
blk(BCX, BCZ, 0, 22, 14, .3, "5a5552")
for k in range(4):
    for s in (-1, 1):
        rodg((BCX - 10 + k * 6.67, 0, BCZ + s * 6.6), (BCX - 10 + k * 6.67, 4.4, BCZ + s * 6.6), .14, CREAM2)
blk(BCX, BCZ, 4.4, 23, 15, .35, MINT2)
m.gable(*P(BCX, BCZ, 4.75), 23.2, 15.2, 2.0, CREAM, over=.0)
for i in range(30):                                                         # the electric ceiling grid
    rodg((BCX - 10.5 + i * .72, 4.3, BCZ - 6.8), (BCX - 10.5 + i * .72, 4.3, BCZ + 6.8), .015, IRON2)
for k in range(7):                                                          # cars where they stopped
    x, z, a = BCX - 8 + (k * 37 % 16), BCZ - 4.5 + (k * 23 % 9), k * 1.3
    col = [RED, SKY, GOLD, MINT, PINK, NAVY, RED2][k]
    m.oval(*P(x, z, .55), 1.1, .75, .35, col, tilt_z=a, n=10, m=4)
    m.oval(*P(x, z, .35), 1.25, .9, .18, INK, tilt_z=a, n=10, m=3)
    xs, zs = x - cos(a) * .55, z - sin(a) * .55
    rodg((xs, .6, zs), (xs, 4.3, zs), .025, IRON)
    m.box(*P(x + cos(a) * .3, z + sin(a) * .3, .75), .5, .5, .1, INK, tilt_z=a)
signboard(m, "BUMPER CARS", *Q(BCX, BCZ - 7.7), 5.6, fy(0, -1), 6, .9, board=MINT2, ink=CREAM, rim=GOLD)
place("bumper", BCX, BCZ - 9)
foot("bumper_roof", BCX, BCZ, 22, 14, .3)
# Mr. Jolly's welcome stand, empty: he has wandered off
JLX, JLZ = 18., 20.
cyl(JLX, JLZ, 0, [(0, 1.2), (.6, 1.1), (.7, 1.25), (.8, 1.25)], RED2, 14)
signboard(m, "MR. JOLLY SAYS HELLO!", *Q(JLX, JLZ + 1.3), 1.4, fy(0, 1), 2.6, .45, board=CREAM, ink=RED2, rim=GOLD, size=.2)
book["jolly"] = dict(home=[JLX, .8, JLZ], yaw=fy(-1, -1))
place("jolly", JLX, JLZ - 2)

# ================================================================================================
# scattered life: dead trees, a balloon in a branch, rubbish, a lost shoe
# ================================================================================================
for i, (x, z) in enumerate([(90, 30), (100, -36), (-100, 40), (-96, -82), (20, 50), (-30, 30), (96, 80), (-108, 96), (80, -100), (10, -40)]):
    dead_tree(x, z, 6 + i % 4, seed=i)
rodg((20.6, 6.4, 50.4), (21.2, 7.8, 50.9), .01, WHITE)
m.oval(*P(21.2, 50.9, 8.3), .45, .45, .55, RED, n=10, m=6)                     # a balloon caught in the tree
for i in range(40):
    x, z = ((i * 61) % 200) - 100, ((i * 37) % 180) - 90
    if hypot(x, z) < 12:
        continue
    m.box(*P(x, z, .03), .25, .35, .02, [CREAM, PINK, GOLD, "d8d2c0"][i % 4], tilt_z=i)     # tickets and wrappers
m.oval(*P(4, 14, .1), .14, .3, .1, RED2, n=8, m=3)

# ================================================================================================
# the moving parts, each built around its own pivot
# ================================================================================================
parts = []


def part(name, mb):
    ob = mb.build_mesh(name, coll)
    parts.append(ob)
    return ob


# carousel top: canopy, rounding boards, poles and three rings of horses (pivot: deck centre, y .55)
c = Builder()
c.lathe([(6.6, 1.2, 1.2, 0, 0), (7.0, 9.8, 9.8, 0, 0), (7.6, 9.8, 9.8, 0, 0), (9.4, 3.0, 3.0, 0, 0), (10.0, .5, .5, 0, 0)], CREAM, 32)
for i in range(32):
    a = i * tau / 32
    c.box(9.75 * cos(a), 9.75 * sin(a), 7.3, 1.95, .12, .55, [PINK, GOLD, MINT, SKY][i % 4], tilt_z=a + pi / 2)
    c.ball(9.9 * cos(a), 9.9 * sin(a), 7.3, .11, BULB, 6, 4)
    c.cone(9.95 * cos(a + .1), 9.95 * sin(a + .1), 6.75, .3, .02, .5, [PINK, GOLD, MINT, SKY][i % 4], n=4)
for i in range(16):                                                          # canopy stripes
    a = i * tau / 16
    c.surface([[(9.6 * cos(a), 9.6 * sin(a), 7.62), (9.6 * cos(a + tau / 32), 9.6 * sin(a + tau / 32), 7.62), (3.1 * cos(a + tau / 64), 3.1 * sin(a + tau / 64), 9.42)]], RED if i % 2 else CREAM)
c.ball(0, 0, 10.2, .45, GOLD, 8, 5)
c.cone(0, 0, 10.9, .12, .02, 1.1, GOLD, n=6)
for ring, r in enumerate((3.2, 5.6, 8.0)):
    n = 6 + ring * 3
    for k in range(n):
        a = k * tau / n + ring * .3
        x, y = r * cos(a), r * sin(a)
        c.rod((x, y, 0), (x, y, 6.6), .045, GOLD, 6)
        h = 1.2 + .35 * sin(k * 1.9 + ring)
        dirx, diry = -sin(a), cos(a)                                          # horses face round the ring
        col = [CREAM, "b8a68a", WHITE, "8a6a4a"][(k + ring) % 4]
        c.oval(x, y, h, .28, .9, .32, col, tilt_z=a, n=10, m=6)
        hx, hy = x + dirx * .85, y + diry * .85
        c.oval(hx, hy, h + .55, .16, .2, .38, col, tilt_z=a, tilt_x=-.4, n=8, m=5)
        c.oval(hx + dirx * .25, hy + diry * .25, h + .85, .14, .32, .16, col, tilt_z=a, n=8, m=5)
        c.strand([(hx - dirx * .05, hy - diry * .05, h + .95, .07), (x + dirx * .4, y + diry * .4, h + .45, .06)], [GOLD, RED, NAVY][k % 3], 5)
        for s in (-1, 1):                                                     # legs mid-gallop
            for f in (-1, 1):
                lx, ly = x + dirx * .6 * f + diry * .15 * s, y + diry * .6 * f - dirx * .15 * s
                c.rod((lx, ly, h - .15), (lx + dirx * .35 * f, ly + diry * .35 * f, h - .75), .05, col, 5)
        c.oval(x - dirx * .95, y - diry * .95, h + .05, .07, .4, .12, "5a4a3a", tilt_z=a, tilt_x=.8, n=6)      # tail
        c.box(x, y, h + .35, .42, .5, .1, [RED, NAVY, PURPLE][k % 3], tilt_z=a)                                # saddle
        c.ball(hx + dirx * .45, hy + diry * .45, h + .95, .05, INK, 5, 3)
part("CarouselTop", c)
# Sky Wheel rotor: rim, spokes and bulbs in the plane facing ±x (pivot: hub)
w = Builder()
for ring in (WR, WR - 1.4):
    for s in (-.5, .5):
        w.strand([(s, ring * cos(k * tau / 48), ring * sin(k * tau / 48), .13) for k in range(49)], "c9c2b4", 6)
for k in range(24):
    a = k * tau / 24
    for s in (-.5, .5):
        w.rod((s * 3, 0, 0), (s, WR * cos(a), WR * sin(a)), .07, "b8b0a2", 5)
    w.rod((-.5, (WR - 1.4) * cos(a), (WR - 1.4) * sin(a)), (.5, WR * cos(a + tau / 48), WR * sin(a + tau / 48)), .05, "b8b0a2", 4)
    w.ball(0, (WR + .15) * cos(a), (WR + .15) * sin(a), .14, BULB, 6, 4)
w.disc(0, 0, 0, 1.3, 2.2, IRON2, axis="x", n=16)
w.disc(0, 0, 0, .7, 2.6, RED2, axis="x", n=12)
part("WheelRotor", w)
# gondola: an open tub with a striped canopy (pivot: the hang point)
g = Builder()
g.rod((0, 0, 0), (0, 0, -1.0), .06, IRON, 5)
g.lathe([(-2.4, .9, 1.1, 0, 0), (-1.4, 1.1, 1.3, 0, 0), (-1.3, 1.15, 1.35, 0, 0)], RED, 14)
g.lathe([(-1.0, 1.2, 1.4, 0, 0), (-.7, .3, .3, 0, 0)], CREAM, 12)
for s in (-1, 1):
    g.rod((s * .9, 0, -1.0), (s * .9, 0, -1.4), .04, IRON, 4)
g.box(0, 0, -2.0, 1.4, .5, .12, WOOD2)
part("Gondola", g)
# ghost train car: a little bat-winged car (pivot: floor centre, front +y)
t = Builder()
t.box(0, 0, .35, 1.3, 1.8, .5, PURPLE2)
t.oval(0, .6, .55, .62, .55, .45, PURPLE, n=10, m=5)
for s in (-1, 1):
    eye(t, s * .25, 1.1, .75, .14, iris="ffd257", aim=(0, 1, 0))
    t.box(s * .9, -.1, .85, .9, .9, .05, INK, tilt_y=s * .5)
    for f in (-1, 1):
        t.disc(s * .66, f * .6, .15, .17, .1, INK, axis="x", n=10)
t.box(0, -.35, .9, 1.1, .1, .6, PURPLE2)
t.box(0, -.15, .65, 1.0, .5, .1, VELVET)
t.box(0, .25, .9, 1.1, .08, .12, GOLD)
t.ball(0, 1.05, .45, .12, CANDLE, 6, 4)
part("TrainCar", t)
# pop-up skeleton (pivot: hips, lying back; Godot sits it up)
k_ = Builder()
k_.oval(0, 0, .1, .25, .14, .3, BONE, n=8, m=4)
for j in range(6):
    k_.oval(0, .05, .4 + j * .12, .26 - abs(j - 2.5) * .03, .12, .05, BONE, n=8, m=3)
k_.rod((0, .02, .1), (0, .02, 1.15), .04, BONE, 5)
k_.ball(0, .03, 1.45, .21, BONE, 9, 7)
for s in (-1, 1):
    k_.ball(s * .08, .21, 1.48, .06, INK, 6, 4)
    k_.rod((s * .25, .02, 1.0), (s * .35, .4, .7), .03, BONE, 4)
    k_.rod((s * .35, .4, .7), (s * .3, .75, .95), .025, BONE, 4)
k_.box(0, .17, 1.33, .14, .05, .05, INK)
part("Skeleton", k_)


# --- the possessed animatronics: bodies (pivot: feet) and heads (pivot: neck) ---------------------
def face_paint(b, z, r, iris, grin=True):
    for s in (-1, 1):
        eye(b, s * r * .38, r * .78, z + r * .18, r * .24, iris=iris, aim=(s * -.05, 1, 0))
    cheeks(b, 0, r * .86, z - r * .2, r * .55, r * .2, BLUSH)
    if grin:
        smile(b, 0, r * .93, z - r * .38, r * .45, col=INK, depth=.55)


# Mr. Jolly, the ringmaster who used to greet you at the gate
jb = Builder()
for s in (-1, 1):
    jb.lathe([(0, .14, .2, 0, s * .2), (.12, .12, .14, 0, s * .2), (.9, .11, .11, 0, s * .19), (1.05, .13, .13, 0, s * .18)], "2a2a33", 10)
    jb.oval(s * .2, .12, .07, .14, .26, .09, INK, n=8, m=4)
    for k in range(4):
        jb.band(.25 + k * .2, .118, .118, .04, "5a1f3a", x_off=s * .2)
jb.lathe([(1.0, .32, .26, 0, 0), (1.3, .34, .27, 0, 0), (1.7, .4, .3, 0, 0), (2.0, .38, .28, 0, 0), (2.1, .2, .18, 0, 0)], RED, 16)
jb.lathe([(1.15, .1, .1, -.3, 0), (1.6, .2, .1, -.3, 0)], RED2, 8)                   # tails
jb.surface([[(-.14, .27, 1.3), (.14, .27, 1.3), (.16, .3, 2.05), (-.16, .3, 2.05)]], WHITE)
for k in range(4):
    jb.ball(.2, .3, 1.35 + k * .17, .035, GOLD, 5, 3)
    jb.ball(-.2, .3, 1.35 + k * .17, .035, GOLD, 5, 3)
for s in (-1, 1):
    jb.rod((s * .4, 0, 1.95), (s * .55, .2, 1.5), .085, RED, 7)
    jb.rod((s * .55, .2, 1.5), (s * .5, .45, 1.25), .075, RED, 7)
    jb.ball(s * .5, .5, 1.22, .1, WHITE, 7, 5)
    jb.box(s * .45, .02, 2.02, .22, .3, .06, GOLD)                             # epaulettes
    for k in range(4):
        jb.rod((s * .38 + s * k * .04, .05, 2.0), (s * .4 + s * k * .04, .05, 1.92), .012, GOLD, 3)
jb.rod((.5, .52, 1.22), (.62, .7, .02), .03, INK, 6)                           # the cane
jb.ball(.5, .5, 1.36, .07, GOLD, 6, 4)
jb.oval(0, .31, 2.04, .14, .05, .07, "8a1a2a", n=8, m=3)                        # bow tie
jb.rod((0, 0, 2.05), (0, 0, 2.18), .08, SKIN, 6)
part("JollyBody", jb)
jh = Builder()
jh.oval(0, 0, .26, .24, .23, .28, WHITE, n=14, m=8)
face_paint(jh, .28, .24, "6ad1ff")
jh.strand([(-.17, .19, .2, .012), (-.08, .22, .06, .01), (-.12, .22, -.02, .008)], "9a9a9a", 3)   # a crack in the porcelain
jh.strand([(-.22, .2, .17, .035), (-.08, .24, .19, .04), (0, .245, .18, .02), (.08, .24, .19, .04), (.22, .2, .17, .035), (.27, .17, .23, .02)], INK, 6)
jh.rod((.09, .2, .33), (.09, .25, .33), .085, GOLD, 10)
jh.disc(.09, .25, .33, .08, .01, GLASSV, axis="y", n=10)
for s in (-1, 1):
    jh.oval(s * .24, 0, .32, .06, .08, .09, "c9c9c9", n=6)
jh.lathe([(.43, .29, .29, 0, 0), (.47, .29, .29, 0, 0), (.48, .18, .18, 0, 0), (.95, .19, .19, 0, 0), (.97, 0, 0, 0, 0)], INK, 14)
jh.band(.52, .185, .185, .07, RED, n=14)
jh.oval(.12, .0, .58, .04, .04, .04, GOLD, n=6)
part("JollyHead", jh)
# Madame Verity, seated in her booth
vb = Builder()
vb.lathe([(0, .5, .38, 0, 0), (.25, .45, .34, 0, 0), (.6, .3, .24, 0, 0), (.85, .2, .16, 0, 0)], PURPLE, 14)
vb.lathe([(.55, .36, .28, -.05, 0), (.8, .3, .24, -.05, 0)], "c9a24a", 14)             # fringed shawl
for k in range(14):
    a = k * tau / 14
    vb.rod((.33 * cos(a), .26 * sin(a) - .05, .55), (.35 * cos(a), .28 * sin(a) - .05, .42), .012, GOLD, 3)
for s in (-1, 1):
    vb.rod((s * .25, 0, .78), (s * .3, .3, .45), .06, PURPLE, 6)
    vb.rod((s * .3, .3, .45), (s * .12, .5, .25), .05, PURPLE, 6)
    vb.oval(s * .1, .5, .26, .07, .1, .04, "b9d8b0", n=6)
    for k in range(3):
        vb.ball(s * .27, .02, .6 - k * .06, .03, GOLD, 5, 3)
vb.rod((0, 0, .82), (0, 0, .95), .06, "b9d8b0", 6)
part("VerityBody", vb)
vh = Builder()
vh.oval(0, 0, .18, .17, .16, .2, "b9d8b0", n=12, m=8)
for s in (-1, 1):
    eye(vh, s * .065, .13, .22, .045, iris=EYEGLOW, aim=(0, 1, 0), lid="7a9a72", sleepy=.15)
    vh.ball(s * .17, 0, .12, .03, GOLD, 5, 3)
    vh.rod((s * .17, 0, .1), (s * .17, 0, .03), .008, GOLD, 3)
vh.oval(0, .155, .07, .05, .02, .022, "a8243a", n=8, m=3)
vh.lathe([(.27, .19, .19, -.01, 0), (.38, .22, .22, -.01, 0), (.46, .17, .17, -.01, 0), (.52, .05, .05, -.01, 0)], "e8dcc0", 14)
vh.band(.31, .2, .2, .04, PURPLE, n=14)
vh.ball(0, .2, .36, .045, "4ad18a", 6, 4)
vh.rod((0, .18, .4), (.03, .14, .6), .015, "e8dcc0", 4)
part("VerityHead", vh)
# the Tin Quartet: barbershop singers in boaters (one mesh, four on stage)
sb = Builder()
sb.lathe([(0, .17, .17, 0, 0), (.08, .15, .15, 0, 0), (.75, .16, .16, 0, 0), (.8, .2, .2, 0, 0), (1.4, .24, .22, 0, 0), (1.5, .14, .14, 0, 0)], TIN, 14)
for k in range(5):
    sb.band(.85 + k * .12, .245, .225, .05, RED if k % 2 else WHITE, n=14)
sb.oval(0, .22, 1.47, .1, .04, .05, RED2, n=8, m=3)
for s in (-1, 1):
    sb.rod((s * .25, 0, 1.4), (s * .32, .15, 1.0), .05, TIN, 6)
    sb.rod((s * .32, .15, 1.0), (s * .15, .3, .95), .045, TIN, 6)
    sb.ball(s * .13, .32, .95, .06, TIN, 6, 4)
    sb.ball(s * .08, 0, .78, .05, "8a8f95", 5, 3)                                     # rivets
sb.rod((0, 0, 1.48), (0, 0, 1.58), .06, TIN, 6)
part("SingerBody", sb)
sh = Builder()
sh.lathe([(0, .14, .14, 0, 0), (.2, .17, .17, 0, 0), (.32, .15, .15, 0, 0), (.36, .0, .0, 0, 0)], TIN, 14)
for s in (-1, 1):
    eye(sh, s * .06, .14, .22, .04, iris="ffd257", aim=(0, 1, 0))
    sh.strand([(0, .17, .13, .02), (s * .07, .17, .14, .025), (s * .13, .15, .17, .015)], "3a2a20", 5)
sh.oval(0, .165, .07, .035, .02, .04, INK, n=8, m=3)
sh.lathe([(.3, .27, .27, 0, 0), (.33, .27, .27, 0, 0), (.34, .16, .16, 0, 0), (.45, .16, .16, 0, 0), (.46, 0, 0, 0, 0)], STRAW, 16)
sh.band(.35, .165, .165, .04, RED, n=16)
part("SingerHead", sh)


# --- the ghosts: built solid, Godot draws them pale and see-through ---------------------------------
def ghost_face(b, z, r):
    for s in (-1, 1):
        b.oval(s * r * .35, r * .85, z + r * .1, r * .14, r * .06, r * .2, INK, n=8, m=4)
    b.oval(0, r * .88, z - r * .35, r * .14, r * .05, r * .2, INK, n=8, m=4)


gb = Builder()                                                                # the boy with the balloon
for s in (-1, 1):
    gb.rod((s * .09, 0, 0), (s * .09, 0, .5), .06, WHITE, 6)
gb.lathe([(.45, .17, .13, 0, 0), (.6, .19, .14, 0, 0), (.95, .17, .13, 0, 0), (1.05, .08, .08, 0, 0)], WHITE, 12)
gb.ball(0, 0, 1.22, .18, WHITE, 10, 7)
ghost_face(gb, 1.22, .18)
gb.lathe([(1.33, .19, .19, .03, 0), (1.36, .19, .19, .03, 0), (1.37, .14, .14, 0, 0), (1.45, .12, .12, 0, 0), (1.46, 0, 0, 0, 0)], WHITE, 12)
gb.rod((.2, 0, .95), (.3, .1, 1.1), .04, WHITE, 5)
gb.rod((.3, .1, 1.1), (.35, .1, 2.2), .006, WHITE, 3)
gb.oval(.35, .1, 2.45, .2, .2, .26, WHITE, n=10, m=6)
part("GhostBoy", gb)
gl = Builder()                                                                # the lady in white
gl.lathe([(0, .55, .5, 0, 0), (.4, .45, .4, 0, 0), (.95, .26, .22, 0, 0), (1.2, .2, .16, 0, 0), (1.45, .22, .16, 0, 0), (1.55, .08, .08, 0, 0)], WHITE, 16)
gl.oval(0, 0, 1.73, .13, .14, .17, WHITE, n=10, m=7)
ghost_face(gl, 1.73, .13)
gl.lathe([(1.82, .3, .3, 0, 0), (1.85, .3, .3, 0, 0), (1.86, .13, .13, 0, 0), (1.98, .1, .1, 0, 0), (2.0, 0, 0, 0, 0)], WHITE, 14)
gl.lathe([(1.84, .3, .3, 0, 0), (1.2, .34, .34, -.05, 0)], WHITE, 14)          # the veil
for s in (-1, 1):
    gl.rod((s * .2, 0, 1.4), (s * .3, .1, 1.05), .045, WHITE, 5)
gl.rod((.3, .1, 1.05), (.45, .1, 2.0), .015, WHITE, 3)
gl.lathe([(1.95, .02, .02, .1, .45), (2.1, .45, .45, .1, .45), (2.15, .02, .02, .1, .45)], WHITE, 12)      # parasol
part("GhostLady", gl)
gr = Builder()                                                                # the carousel rider
gr.lathe([(0, .3, .28, 0, 0), (.5, .26, .24, 0, 0), (.8, .16, .13, 0, 0), (1.05, .14, .11, 0, 0), (1.12, .06, .06, 0, 0)], WHITE, 14)
gr.ball(0, 0, 1.28, .15, WHITE, 10, 7)
ghost_face(gr, 1.28, .15)
for s in (-1, 1):
    gr.strand([(s * .13, 0, 1.36, .04), (s * .22, -.02, 1.2, .045), (s * .24, -.02, 1.02, .04)], WHITE, 5)
    gr.ball(s * .24, -.02, .98, .05, WHITE, 5, 3)
    gr.rod((s * .14, 0, 1.0), (s * .2, .1, .75), .04, WHITE, 5)
gr.oval(0, -.04, 1.43, .14, .1, .04, WHITE, n=8, m=3)
part("GhostRider", gr)
go = Builder()                                                                # the coaster operator
for s in (-1, 1):
    go.rod((s * .12, 0, 0), (s * .12, 0, .85), .08, WHITE, 6)
go.lathe([(.8, .24, .18, 0, 0), (1.2, .26, .2, 0, 0), (1.5, .24, .18, 0, 0), (1.6, .1, .1, 0, 0)], WHITE, 12)
go.ball(0, 0, 1.78, .17, WHITE, 10, 7)
ghost_face(go, 1.78, .17)
go.lathe([(1.88, .18, .18, 0, 0), (1.98, .18, .18, 0, 0), (2.0, 0, 0, 0, 0)], WHITE, 12)
go.oval(0, .15, 1.9, .14, .12, .02, WHITE, n=8, m=3)
go.rod((.26, 0, 1.45), (.36, .1, 1.05), .055, WHITE, 5)
go.rod((-.26, 0, 1.45), (-.4, .25, 1.2), .055, WHITE, 5)
go.lathe([(.85, .08, .08, .25, -.45), (1.1, .1, .1, .25, -.45), (1.15, .03, .03, .25, -.45)], WHITE, 8)    # lantern
part("GhostOperator", go)
gu = Builder()                                                                # the usher with the torch
gu.lathe([(0, .26, .22, 0, 0), (.85, .22, .18, 0, 0), (1.45, .24, .18, 0, 0), (1.55, .1, .1, 0, 0)], WHITE, 12)
gu.ball(0, 0, 1.73, .16, WHITE, 10, 7)
ghost_face(gu, 1.73, .16)
gu.lathe([(1.83, .14, .14, 0, 0), (1.95, .14, .14, 0, 0), (1.96, 0, 0, 0, 0)], WHITE, 12)
for k in range(4):
    gu.ball(.0, .23, 1.0 + k * .13, .025, WHITE, 5, 3)
gu.rod((.24, 0, 1.4), (.3, .35, 1.25), .05, WHITE, 5)
gu.rod((.3, .35, 1.25), (.3, .55, 1.3), .04, WHITE, 5)
part("GhostUsher", gu)

# where the ghosts appear at night, and the evidence the Society wants
book["ghosts"] = {
    "GhostBoy": dict(at=[PX + 2.5, 0, PZ - 3.5], case="balloon"),
    "GhostLady": dict(at="wheel", case="wheel"),
    "GhostRider": dict(at="carousel", case="rider"),
    "GhostOperator": dict(at=[CX + 2.2, 0, CZ + 3.5], case="hurrah"),
    "GhostUsher": dict(at=[book["projector"][0], 0, book["projector"][2] + 1.5], case="reels"),
}
book["anomalies"] = [
    dict(id="booth_cold", case="rider", kind="cold spot", at=[118, 0, -9.5]),
    dict(id="carousel_evp", case="rider", kind="voice", at=[0, 0, 11]),
    dict(id="wheel_emf", case="wheel", kind="EMF spike", at=[WX + 7, 0, WZ]),
    dict(id="booth_evp", case="wheel", kind="voice", at=[WX + 9, 0, WZ + 9.6]),
    dict(id="station_cold", case="hurrah", kind="cold spot", at=[CX - 2, 0, CZ + 5]),
    dict(id="gap_emf", case="hurrah", kind="EMF spike", at=[pts[GAP[0] + 3][0], 0, pts[GAP[0] + 3][2] + 5]),
    dict(id="popcorn_cold", case="balloon", kind="cold spot", at=[PX, 0, PZ - 2.5]),
    dict(id="tree_evp", case="balloon", kind="voice", at=[20, 0, 47]),
]
book["reels"] = [[round(x, 2), .15, round(z, 2)] for x, z in [(-96, 70), (98, 104), (-112, -40)]]
book["places"]["plaza"] = [0, 0, 0]
book["places"]["gate"] = [GX, 0, 0]

park = m.build_mesh("HappyReturns", coll)
everything = [park] + parts
kit.paint(everything, tag="Haunt")
for mat in bpy.data.materials:
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    rgb = tuple(round(x, 3) for x in mat.diffuse_color[:3])
    for hexcode, power in EMIT.items():
        if rgb == tuple(round(x, 3) for x in npcs.hex_to_linear(hexcode)):
            bsdf.inputs["Emission Color"].default_value = (*mat.diffuse_color[:3], 1)
            bsdf.inputs["Emission Strength"].default_value = power
glass_materials()
strip_colors(everything)
export(DATA / "HappyReturns.glb", [park])
export(DATA / "HauntParts.glb", parts)
(DATA / "HappyReturns.json").write_text(json.dumps(book, separators=(",", ":")))
print("parts", [p.name for p in parts], "footprints", len(book["footprints"]), "lamps", len(book["lamps"]), "faces", len(park.data.polygons))
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE / "HappyReturns.blend"), compress=True)

if "--no-render" in sys.argv:
    raise SystemExit
# previews at dusk: parts dropped into place so the shots read as the park at night
view = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--view=")), None)
ob = bpy.data.objects
ob["CarouselTop"].location = P(0, 0, .55)
ob["WheelRotor"].location = P(WX, WZ, WH)
for k in range(12):
    a = k * tau / 12
    gg = ob["Gondola"] if k == 0 else ob["Gondola"].copy()
    if k:
        bpy.context.scene.collection.objects.link(gg)
    gg.location = (WX, -WZ + WR * cos(a), WH + WR * sin(a))
ob["JollyBody"].location = P(10, 26)
ob["JollyBody"].rotation_euler.z = fy(1, 1)
ob["JollyHead"].location = P(10, 26, 2.18)
ob["JollyHead"].rotation_euler.z = fy(1, 1) + .35
ob["VerityBody"].location = P(VX, VZ - .45, .98)
ob["VerityBody"].rotation_euler.z = fy(0, 1)
ob["VerityHead"].location = P(VX, VZ - .45, 1.93)
ob["VerityHead"].rotation_euler.z = fy(0, 1) + .3
for k, (x, y, z, yaw) in enumerate(singers):
    b_ = ob["SingerBody"] if k == 0 else ob["SingerBody"].copy()
    h_ = ob["SingerHead"] if k == 0 else ob["SingerHead"].copy()
    if k:
        bpy.context.scene.collection.objects.link(b_)
        bpy.context.scene.collection.objects.link(h_)
    b_.location, h_.location = P(x, z, y), P(x, z, y + 1.58)
    b_.rotation_euler.z, h_.rotation_euler.z = yaw, yaw + (k - 1.5) * .3
ob["TrainCar"].location = P(52, -42.5, .5)
ob["TrainCar"].rotation_euler.z = fy(-1, 0)
ob["GhostBoy"].location = P(PX + 2.5, PZ - 3.5)
ob["GhostRider"].location = P(5.6, 0, .6)
ob["GhostOperator"].location = P(CX + 2.2, CZ + 3.5)
ob["GhostOperator"].rotation_euler.z = fy(0, 1)
ob["GhostLady"].location = P(-30, -20)
ob["GhostUsher"].location = P(-40, 30)
ob["Skeleton"].location = P(44.2, -50, .6)
for name in ("GhostBoy", "GhostLady", "GhostRider", "GhostOperator", "GhostUsher"):
    gm = bpy.data.materials.new("Ghost")
    gm.use_nodes = True
    bs = gm.node_tree.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = (.75, .95, 1, 1)
    bs.inputs["Emission Color"].default_value = (.6, .95, 1, 1)
    bs.inputs["Emission Strength"].default_value = 1.2
    bs.inputs["Alpha"].default_value = .55
    gm.surface_render_method = "BLENDED"
    ob[name].data.materials.clear()
    ob[name].data.materials.append(gm)
    for poly in ob[name].data.polygons:
        poly.material_index = 0
kit.stage(sun=(78, 0, 230), strength=1.6, sky="5a5f7a", sky_strength=.55, warm="ffc79a")
kit.HERE = Path(__file__).resolve().parent / "HappyReturnsPreview"
kit.HERE.mkdir(exist_ok=True)
lawn = Builder()
lawn.box(0, 0, -.12, 900, 900, .1, "4f5a3a")
kit.paint([lawn.build_mesh("Lawn", coll)], tag="Lawn")
for x, y, z in book["lamps"]:
    lamp(P(x, z, y), 60, "ffd9a0", .3)
lamp(P(0, 0, 6), 900, "ffd9a0", 2)
lamp(P(55, -38, 4), 600, "b8ff9a", 1)
for sc in book["scares"]:
    lamp(P(sc["at"][0], sc["at"][2], 3.5), 120, "9dff8a" if sc["key"] in ("coffin", "portraits") else "b08aff", .4)
lamp(P(-55 + 4, 52 - 4, 6), 500, "ffd27a", 1)
VIEWS = {
    "overview": (P(150, 120, 70), P(-10, -10, 0), 26),
    "gate": (P(170, 22, 4.5), P(110, -4, 7), 30),
    "midway": (P(112, 3, 2.2), P(30, 0, 4), 30),
    "plaza": (P(30, 26, 5), P(-10, -12, 5), 26),
    "wheel": (P(-20, -20, 3), P(-55, -55, 15), 28),
    "coaster": (P(30, -60, 5), P(-30, -96, 8), 26),
    "ghost_train": (P(55, -22, 3), P(55, -55, 5), 28),
    "theatre": (P(-30, 28, 3), P(-55, 52, 3.5), 30),
    "funhouse": (P(36, 34, 3), P(56, 60, 6), 30),
    "ride": (P(47, -52.5, 1.7), P(44, -50, 1.0), 24),
    "ride2": (P(48, -67.5, 1.7), P(45.5, -66.4, 3.0), 24),
    "verity": (P(66, -5, 1.8), P(66, -10.5, 1.8), 30),
    "jolly": (P(14, 30, 2.0), P(10, 26, 2.0), 40),
    "quartet": (P(-47, 45, 2.4), P(-55, 52, 2.6), 30),
    "caravan": (P(150, 4, 2.2), P(146, 16, 2.0), 28),
}
for name, (eye_, look, lens) in VIEWS.items():
    if view and name != view:
        continue
    kit.shoot(f"{name}.png", eye_, look, lens=lens, size=(1600, 900))
