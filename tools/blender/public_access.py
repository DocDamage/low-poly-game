"""Channel 3½ • New Avalon Public Access, on the harbour's south shore. Blender 5.x, metres.
blender -b --factory-startup --python-exit-code 1 -P tools/blender/public_access.py [-- --no-render]

Writes data/locations/PublicAccess.glb (the Dead Air Building with its studio inside, the mast, the van, the
forecourt) and data/locations/PublicAccess.json (door, studio sets with host, guest and camera marks, monitor,
footprints). Built with venue_kit.py. Game point (x, z) is Blender (x, −z). The front door faces north."""
from pathlib import Path
import sys, json
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from venue_kit import *          # noqa: F401,F403

BASE = Path(__file__).resolve().parents[2]
DATA = BASE / "data" / "locations"
SOURCE = BASE / "tools" / "blender" / "Locations"

STUCCO, STUCCO2, BRICK, BRICK2, TRIM, ROOF, FLOOR, CARPET, CURTAIN = (
    "ece0c4", "d9c9a6", "9c4a32", "7f3a28", "2f3a4a", "4a4f57", "2b2b30", "7a2f46", "5a1f3a")
MAST, DISH, WOOD, COUCH, COUCH2, DESK, CHROME, CREAM, INK, GOLD = (
    "d8452e", "eef0f2", "a8743f", "e0a13a", "c9862a", "2d5fa8", "cfd4da", "f7f1dc", "1e2430", "e8c25a")
SKY1, SKY2, STAR, GLOBE, VAN, PLANT, POT, PAVE, KERB, ASPH = (
    "27406b", "f2c230", "ff6f3a", "1f5f8f", "f4f1ea", "4f8f3a", "b5583a", "b9b2a6", "8a857c", "3b3d42")
NEON, NEONB, LAMP, WARN, WINLIT, SCR1, SCR2, SCR3, GLASS = "ff5fa2", "5fd8ff", "fff4c2", "ff3b2e", "ffe7a6", "7af7ff", "ffd257", "ff8ad8", "bfe9ff"
EMIT = {NEON: 1.8, NEONB: 1.6, LAMP: 1.4, WARN: 1.6, WINLIT: .5, SCR1: .9, SCR2: .9, SCR3: .9}
kit.EMISSIVE = tuple(EMIT)

book = dict(origin=[-230, 420], door=[0, 0, -11.5], sets={}, monitor=[], footprints=[], van=[], mast=[])
coll = kit.fresh("PublicAccess")
m = Builder()
FRONT = 0.          # yaw for anything facing north (the harbour, and the audience inside)


def P(x, z, y=0.):
    return (x, -z, y)


def blk(x, z, y, w, d, h, col):
    """Box by game coordinates: centre (x, z), bottom y, size w (x) d (z) h."""
    m.box(*P(x, z, y + h / 2), w, d, h, col)


def cyl(x, z, y, rows, col, n=14):
    """Lathe at game (x, z): rows of (height above y, radius)."""
    m.lathe([(y + h, r, r, -z, x) for h, r in rows], col, n)


def front(x, z):
    """Blender (x, y) of a point on a north-facing surface at game z."""
    return x, -z


# ================================================================================================
# the Dead Air Building
# ================================================================================================
W, D, H = 28., 20., 8.
blk(0, 0, 0, W, D, .12, FLOOR)
blk(0, 2, .12, W - 1, D - 4.5, .03, CARPET)
blk(0, D / 2 - .2, 0, W, .4, H, BRICK)
for s in (-1, 1):
    blk(s * (W / 2 - .2), 0, 0, .4, D, H, STUCCO)
    blk(s * (W / 2 - .2), 0, 0, .5, D + .1, 1.2, BRICK)
    blk(s * (W / 4 + 1.6), -D / 2 + .2, 0, W / 2 - 3.2, .4, H, STUCCO)
    blk(s * (W / 4 + 1.6), -D / 2 + .05, 0, W / 2 - 3.2, .3, 1.2, BRICK)
    for k in range(3):
        x = s * (5.6 + k * 2.75)
        window(m, *front(x, -D / 2), 1.6, FRONT, 2.2, 2.6, frame=TRIM, pane=GLASS, sill=STUCCO2, bars=1)
        window(m, *front(x, -D / 2), 5.3, FRONT, 2.2, 1.5, frame=TRIM, lit=WINLIT, sill=STUCCO2, bars=1)
    for z in (-6, 0, 6):
        window(m, s * W / 2, -z, 4.6, facing_yaw(s, 0), 2.4, 1.8, frame=TRIM, lit=WINLIT if z else None, pane="2f4f7a", sill=STUCCO2, bars=2)
blk(0, -D / 2 + .2, 3.4, 6.4, .4, H - 3.4, STUCCO)
for x in (-12, -3.4, 3.4, 12):                                            # pilasters
    blk(x, -D / 2 - .15, 0, .9, .5, H + .2, BRICK2)
    blk(x, -D / 2 - .2, H + .1, 1.1, .6, .3, TRIM)
blk(0, -D / 2 - .05, H - .5, W + .2, .5, .45, TRIM)                       # cornice
blk(0, -D / 2 - .1, H - .05, W + .5, .7, .15, STUCCO2)
blk(0, 0, H, W + .6, D + .6, .3, ROOF)
for s in (-1, 1):                                                         # parapet
    blk(0, s * (D / 2 + .1), H + .3, W + .6, .3, .7, STUCCO2)
    blk(s * (W / 2 + .1), 0, H + .3, .3, D + .6, .7, STUCCO2)
# entrance: glass double doors under a canopy with the marquee on top
for s in (-1, 1):
    blk(s * .8, -D / 2 + .1, .12, 1.5, .08, 2.9, GLASS)
    blk(s * 1.6, -D / 2 + .1, .12, .14, .2, 3.0, CHROME)
    blk(s * .8, -D / 2 - .05, 1.3, .08, .1, .9, CHROME)
blk(0, -D / 2 + .1, 3.0, 3.4, .2, .14, CHROME)
blk(0, -D / 2 + .1, 3.1, 3.2, .08, .3, GLASS)
for k in range(9):
    t = k / 8
    blk(0, -D / 2 - .1 - 2.6 * t, 3.45 - .25 * t * t, 7.6, .35, .18, TRIM)
blk(0, -D / 2 - 2.75, 3.1, 7.8, .2, .5, NEON)
for s in (-1, 1):
    m.rod(P(s * 3.6, -D / 2 - 2.6, 0), P(s * 3.6, -D / 2 - 2.6, 3.2), .09, CHROME, 8)
blk(0, -D / 2 - 2.3, 3.62, 6.8, .3, 1.1, INK)                              # marquee board on the canopy
blk(0, -D / 2 - 2.47, 3.6, 7.0, .1, .1, GOLD)
blk(0, -D / 2 - 2.47, 4.7, 7.0, .1, .1, GOLD)
lettering(m, "WHERE THE TOWN TALKS TO ITSELF", *front(0, -D / 2 - 2.45), 4.15, FRONT, .3, LAMP, fit=6.3, out=.02)
for k in range(16):
    m.ball(*P(-3.35 + k * .447, -D / 2 - 2.5, 4.83), .07, LAMP, 6, 4)
    m.ball(*P(-3.35 + k * .447, -D / 2 - 2.5, 3.52), .07, LAMP, 6, 4)
# ON AIR lightbox over the door (the game lights the label in front of it)
blk(0, -D / 2 - .25, 3.65, 2.6, .3, .7, INK)
blk(0, -D / 2 - .42, 3.72, 2.4, .05, .56, "6a1a16")
# roof sign: big raised letters on a lattice frame, with a neon tube outline
for x in (-6.5, -2.2, 2.2, 6.5):
    m.rod(P(x, -D / 2 + .6, H + .3), P(x, -D / 2 + .6, H + 4.4), .07, TRIM, 6)
    m.rod(P(x, -D / 2 + 2.4, H + .3), P(x, -D / 2 + .6, H + 3.4), .05, TRIM, 5)
blk(0, -D / 2 + .5, H + 1.0, 14.6, .25, 3.3, SKY1)
for z_ in (H + .95, H + 4.25):
    blk(0, -D / 2 + .3, z_, 14.8, .25, .12, NEON)
for x in (-7.35, 7.35):
    blk(x, -D / 2 + .3, H + .95, .12, .25, 3.42, NEON)
lettering(m, "CHANNEL 3½", *front(0, -D / 2 + .37), H + 3.0, FRONT, 1.6, NEON, fit=13.4, depth=.22)
lettering(m, "NEW AVALON PUBLIC ACCESS", *front(0, -D / 2 + .37), H + 1.55, FRONT, .52, LAMP, fit=11.5, depth=.1)
# roof clutter: a dish, two air handlers, a vent stack
cyl(8, 4, H + .3, [(0, .4), (1.0, .15), (1.0, .4)], TRIM, 10)
m.oval(*P(8, 3.6, H + 2.0), 1.4, .35, 1.4, DISH, tilt_x=-.5, n=14, m=5)
m.rod(P(8, 3.6, H + 2.0), P(8, 2.6, H + 2.4), .04, TRIM, 4)
for x in (-8, -4.5):
    blk(x, 5, H + .3, 2.4, 1.8, 1.3, "9aa3ad")
    for k in range(5):
        blk(x - .9 + k * .45, 5 - .91, H + .5, .1, .03, .9, TRIM)
cyl(0, 7, H + .3, [(0, .3), (1.6, .3), (1.7, .45), (1.9, .45), (2.0, .05)], CHROME, 10)
book["footprints"] += [["wall_back", 0, D / 2 - .2, W, .4, H], ["wall_w", -(W / 2 - .2), 0, .4, D, H], ["wall_e", W / 2 - .2, 0, .4, D, H],
                       ["wall_fw", -(W / 4 + 1.6), -D / 2 + .2, W / 2 - 3.2, .4, H], ["wall_fe", W / 4 + 1.6, -D / 2 + .2, W / 2 - 3.2, .4, H]]

# ceiling lighting rig with cans and barn doors
for x in range(-12, 13, 4):
    m.rod(P(x, -8, H - .6), P(x, 9, H - .6), .06, CHROME, 5)
for x in range(-12, 13, 4):
    for z in (-6, 0, 6):
        cyl(x, z, H - 1.25, [(.05, .2), (.05, .3), (.45, .32), (.6, .12)], TRIM, 10)
        cyl(x, z, H - 1.27, [(0, .28), (.02, .28)], LAMP, 10)
        m.rod(P(x, z, H - .65), P(x, z, H - .6), .03, CHROME, 4)
        for s in (-1, 1):
            m.box(*P(x + s * .36, z, H - 1.35), .03, .5, .3, TRIM, tilt_y=s * .5)

# ================================================================================================
# set 1: Talk of the Town (west)
# ================================================================================================
sx = -8.5
blk(sx, 8.6, .15, 9, .3, 5.5, SKY1)
for i, (bx, bh) in enumerate([(-3.8, 2.2), (-3.0, 3.4), (-2.0, 2.6), (-1.1, 4.2), (-.1, 3.0), (.9, 3.8), (1.9, 2.4), (2.8, 3.1), (3.7, 2.0)]):
    blk(sx + bx, 8.4, 1.0, .85, .1, bh, "1a2a48")
    for k in range(int(bh * 2) - 1):
        for j in (-1, 1):
            if (i + k + j) % 3:
                blk(sx + bx + j * .18, 8.33, 1.3 + k * .5, .16, .04, .22, WINLIT)
m.ball(*P(sx + 3.1, 8.38, 4.7), .45, "f6f0d0", 12, 8)
lettering(m, "TALK OF THE TOWN", *front(sx, 8.42), 5.15, FRONT, .5, NEON, fit=7.6, depth=.08)
blk(sx, 6, .15, 8, 4.5, .3, WOOD)
blk(sx, 6, .45, 6, 3, .02, "c25a3a")
for k in range(5):
    blk(sx, 4.6 + k * .6, .465, 5.8, .1, .01, GOLD)
blk(sx + 2.4, 6, .45, 2.4, 1.2, .9, DESK)
blk(sx + 2.4, 5.39, .55, 2.0, .02, .7, "3a72c0")
lettering(m, "3½", *front(sx + 2.4, 5.38), .9, FRONT, .45, LAMP, depth=.04)
blk(sx + 2.4, 6, 1.35, 2.6, 1.4, .08, WOOD)
cyl(sx + 2.0, 5.8, 1.43, [(0, .07), (.16, .08), (.16, .065)], CREAM, 10)
m.rod(P(sx + 2.9, 5.7, 1.43), P(sx + 2.7, 5.5, 1.8), .015, INK, 4)
m.ball(*P(sx + 2.7, 5.48, 1.84), .05, CHROME, 6, 4)
blk(sx + 2.4, 6.8, .45, .9, .9, .55, "5a3a73")
blk(sx + 2.4, 7.2, 1.0, .9, .2, 1.0, "5a3a73")
blk(sx - 1.4, 6.4, .45, 3.4, 1.1, .5, COUCH)
blk(sx - 1.4, 6.9, .45, 3.4, .3, 1.3, COUCH)
for k in range(3):
    blk(sx - 2.5 + k * 1.1, 6.35, .95, 1.0, .9, .18, COUCH2)
for s in (-1, 1):
    blk(sx - 1.4 + s * 1.6, 6.4, .45, .3, 1.1, .9, COUCH)
m.oval(*P(sx - 2.6, 6.55, 1.35), .3, .12, .25, NEON, n=8, m=4)
cyl(sx + .5, 5.4, .45, [(0, .35), (.5, .35), (.5, .05)], WOOD, 12)
cyl(sx + .5, 5.4, .95, [(0, .1), (.2, .14), (.2, .12)], "3a72c0", 10)
for k in range(5):
    a = k * tau / 5
    m.oval(*P(sx + .5 + .1 * cos(a), 5.4 + .1 * sin(a), 1.3), .12, .05, .2, PLANT, tilt_y=cos(a) * .6, n=6, m=3)
for px in (sx - 4.0, sx + 4.0):
    cyl(px, 7.6, .45, [(0, .35), (.7, .4), (.75, .3)], POT, 12)
    m.rod(P(px, 7.6, 1.1), P(px + .1, 7.5, 2.6), .06, "7a5a30", 5)
    for k in range(7):
        a = k * tau / 7
        m.strand([(*P(px + .1, 7.5, 2.6), .03), (*P(px + .1 + .7 * cos(a), 7.5 + .7 * sin(a), 2.9), .05),
                  (*P(px + .1 + 1.2 * cos(a), 7.5 + 1.2 * sin(a), 2.3), .02)], PLANT, 4)
cyl(sx - 3.5, 5.6, .45, [(0, .25), (.05, .25), (.06, .03), (1.5, .03), (1.5, .3), (1.85, .18)], CHROME, 10)
cyl(sx - 3.5, 5.6, 1.94, [(0, .28), (.03, .28)], LAMP, 10)
book["sets"]["talk"] = dict(host=[sx + 2.4, .45, 6.5, 0], guest=[sx - 1.4, .45, 6.4, 0], cam=[sx - .3, 2.1, -3.5], look=[sx + .3, 1.5, 6.2],
                            title=[sx, 4.9, 8.3])

# ================================================================================================
# set 2: A Word From Our Sponsors (centre)
# ================================================================================================
cx = 1.2
blk(cx, 8.6, .15, 7, .3, 5.5, SKY2)
for k in range(14):
    a = k * tau / 14
    p0 = (cx, 3)
    pa = (cx + 3.2 * cos(a - .1), 3 + 2.5 * sin(a - .1))
    pb = (cx + 3.2 * cos(a + .1), 3 + 2.5 * sin(a + .1))
    m.surface([[(p[0], y, p[1]) for p in (p0, pa, pb)] for y in (-8.44, -8.41)], STAR)
lettering(m, "A WORD FROM OUR SPONSORS", *front(cx, 8.4), 5.15, FRONT, .4, INK, fit=6.4, depth=.08)
cyl(cx, 6, .15, [(0, 1.2), (1.0, 1.2), (1.05, 1.0), (1.05, .05)], CHROME, 18)
cyl(cx, 6, .15, [(.45, 1.22), (.55, 1.22)], NEON, 18)
cyl(cx, 6, 1.2, [(0, .32), (.7, .36), (.75, .28), (.85, .3), (.95, .02)], "c9f6ff", 14)
cyl(cx, 6, 1.2, [(.05, .3), (.6, .34)], STAR, 14)
blk(cx, 5.62, 1.35, .5, .02, .38, CREAM)
lettering(m, "NEW!", *front(cx, 5.6), 1.54, FRONT, .16, "c0392b", fit=.45, depth=.02)
blk(cx + 2.6, 6.8, .15, .08, .08, 1.6, CHROME)
blk(cx + 2.6, 6.75, 1.5, 1.4, .06, .9, CREAM)
lettering(m, "ONLY", *front(cx + 2.6, 6.72), 2.15, FRONT, .2, INK, depth=.02)
lettering(m, "$19.95", *front(cx + 2.6, 6.72), 1.8, FRONT, .34, "c0392b", fit=1.25, depth=.02)
for k, (bx, col) in enumerate([(-2.6, NEON), (-2.1, NEONB), (-1.6, SCR2)]):
    for j in range(3 - k % 2):
        blk(cx + bx, 6.9, .15 + j * .45, .45, .45, .43, col if j % 2 else CREAM)
book["sets"]["ads"] = dict(host=[cx + 1.9, .15, 6.2, 0], product=[cx, 1.2, 6], cam=[cx, 1.9, -2.8], look=[cx + .6, 1.4, 6], title=[cx, 4.9, 8.3])

# ================================================================================================
# set 3: Live at Eleven (east)
# ================================================================================================
nx = 9.2
blk(nx, 8.6, .15, 8, .3, 5.5, GLOBE)
for i in range(3):
    for j in range(2):
        blk(nx - 2.6 + i * 2.6, 8.4, 1.75 + j * 1.5, 2.4, .12, 1.35, INK)
        blk(nx - 2.6 + i * 2.6, 8.33, 1.82 + j * 1.5, 2.2, .04, 1.21, [SCR1, SCR2, SCR3][(i + j) % 3])
m.ball(*P(nx + 2.9, 7.8, 4.5), 1.0, "3a8fd0", 14, 9)
for k in range(5):
    a = k * tau / 5
    m.oval(*P(nx + 2.9 + .7 * cos(a), 7.8 - .45, 4.5 + .5 * sin(a * 2)), .35, .2, .25, "6fbf6a", n=6, m=3)
m.strand([(*P(nx + 2.9 + 1.15 * cos(j * tau / 20), 7.8, 4.5 + 1.15 * sin(j * tau / 20)), .03) for j in range(21)], GOLD, 4)
blk(nx, 5.6, .15, 4.8, 1.4, 1.05, DESK)
blk(nx, 5.6, 1.2, 5.0, 1.6, .08, CHROME)
blk(nx, 4.85, .4, 4.6, .05, .6, NEONB)
lettering(m, "LIVE AT ELEVEN", *front(nx, 4.83), .7, FRONT, .3, INK, fit=4.2, depth=.04)
lettering(m, "LIVE AT ELEVEN", *front(nx, 8.4), 5.15, FRONT, .48, LAMP, fit=6.8, depth=.08)
for dx in (-1.2, 1.2):
    blk(nx + dx, 5.6, 1.28, .5, .35, .02, CREAM)
    m.rod(P(nx + dx * .6, 5.3, 1.28), P(nx + dx * .6, 5.1, 1.6), .012, INK, 4)
    m.ball(*P(nx + dx * .6, 5.08, 1.63), .04, INK, 6, 4)
for dx in (0, 1.6):
    blk(nx + dx, 6.5, .15, .7, .7, .6, "3a3f4a")
    blk(nx + dx, 6.85, .75, .7, .15, .9, "3a3f4a")
book["sets"]["live"] = dict(host=[nx, .15, 6.3, 0], guest=[nx + 1.6, .15, 6.3, 0], cam=[nx, 2.0, -3.2], look=[nx, 1.6, 6.3], title=[nx, 4.9, 8.3])
book["monitor"] = [nx, 3.3, 8.25, 7.3, 2.9]

# ================================================================================================
# studio floor: pedestal cameras, cables, booth, bleachers, wings
# ================================================================================================
for x, z in [(-12.2, -1.4), (-2.4, -1.6), (5.4, -1.4)]:
    cyl(x, z, 0, [(0, .6), (.1, .6), (.14, .1), (1.3, .08)], TRIM, 10)
    for k in range(3):
        a = k * tau / 3
        m.ball(*P(x + .55 * cos(a), z + .55 * sin(a), .1), .1, INK, 6, 4)
    m.box(*P(x, z, 1.65), .55, 1.0, .55, "3a3f4a")
    m.box(*P(x, z - .62, 1.68), .5, .25, .5, INK)
    m.oval(*P(x, z - .76, 1.68), .16, .02, .16, "6fa0c8", n=10, m=3)
    m.box(*P(x, z + .58, 1.82), .4, .18, .32, INK)
    m.box(*P(x, z + .68, 1.82), .32, .02, .24, SCR1)
    m.ball(*P(x, z - .1, 2.0), .06, WARN, 6, 4)
    for s in (-1, 1):
        m.rod(P(x + s * .2, z + .5, 1.5), P(x + s * .45, z + 1.0, 1.3), .025, CHROME, 4)
    lettering(m, "3½", x, -(z - .1), 1.65, facing_yaw(1, 0), .2, LAMP, out=.27, depth=.02)
for x in range(-11, 12, 2):
    m.strand([(*P(x, -1, .14), .03), (*P(x + .5, -1.4, .14), .03), (*P(x + 1, -1.2, .14), .03), (*P(x + 1.4, -1.7, .14), .03)], "1b1d22", 4)
blk(10.6, -6.6, 0, 5, 5, 3.2, TRIM)
blk(10.6, -9.15, 1.3, 4.4, .1, 1.5, GLASS)
blk(8.05, -6.6, 1.3, .1, 4.4, 1.5, GLASS)
blk(10.6, -6.6, 3.2, 5.2, 5.2, .15, ROOF)
blk(10.6, -8.6, .9, 4.0, .8, .3, "3a3f4a")
for k in range(12):
    blk(9.0 + k * .3, -8.75, 1.2, .08, .08, .05, [SCR1, SCR2, WARN][k % 3])
for k in range(3):
    blk(9.2 + k * 1.4, -7.9, 1.3, 1.1, .1, .7, [SCR1, SCR3, SCR2][k])
lettering(m, "CONTROL", *front(10.6, -9.25), 2.95, FRONT, .3, LAMP, depth=.03)
book["footprints"].append(["booth", 10.6, -6.6, 5, 5, 3.2])
for row in range(2):
    blk(-6.7, -7.1 - row * 1.2, 0, 8, 1.2, .35 + row * .4, WOOD)
    for k in range(7):
        blk(-10 + k * 1.1, -6.9 - row * 1.2, .35 + row * .4, .9, .7, .12, CURTAIN)
        blk(-10 + k * 1.1, -7.25 - row * 1.2, .47 + row * .4, .9, .1, .5, CURTAIN)
blk(-6.7, -5.4, 4.2, 3.2, .3, .8, INK)
lettering(m, "APPLAUSE", *front(-6.7, -5.56), 4.6, FRONT, .42, WARN, fit=2.8, depth=.05)
for s in (-1, 1):
    m.rod(P(-6.7 + s * 1.3, -5.4, 5.0), P(-6.7 + s * 1.3, -5.4, H - .6), .02, CHROME, 4)
book["footprints"].append(["bleachers", -6.7, -7.1, 8, 2.6, .9])
for x, z in ((-13.2, -3), (13.2, 2)):
    for k in range(10):
        blk(x, z - 3.6 + k * .8, .15, .35 + .15 * (k % 2), .8, 6.5, CURTAIN if k % 2 else "6a2a4a")
    blk(x, z, 6.6, .6, 8.2, .3, GOLD)
blk(-12.2, 8.9, 0, 2, 1.5, 2.2, "3a3f4a")
blk(-12.2, 8.9, 2.2, 1.6, 1.2, .9, "5a5f6a")
for k in range(3):
    blk(12.4, 8.6 - k * .9, 0, .8, .8, .8, "6a5a40")

# ================================================================================================
# the mast: lattice tower with dishes, warning lamps and a beacon
# ================================================================================================
mx, mz, MH = -18., 6., 42.
for k in range(4):
    a = k * tau / 4 + pi / 4
    m.rod(P(mx + cos(a) * 2.2, mz + sin(a) * 2.2, 0), P(mx + cos(a) * .4, mz + sin(a) * .4, MH), .12, MAST, 5)
    cyl(mx + cos(a) * 2.2, mz + sin(a) * 2.2, 0, [(0, .4), (.4, .4), (.45, .2)], "8a8f99", 8)
for j in range(14):
    h0, h1 = j * MH / 14, (j + 1) * MH / 14
    r0, r1 = 2.2 - 1.8 * h0 / MH, 2.2 - 1.8 * h1 / MH
    for k in range(4):
        a, b = k * tau / 4 + pi / 4, (k + 1) * tau / 4 + pi / 4
        m.rod(P(mx + cos(a) * r0, mz + sin(a) * r0, h0), P(mx + cos(b) * r1, mz + sin(b) * r1, h1), .05, MAST if j % 2 else DISH, 4)
        m.rod(P(mx + cos(a) * r1, mz + sin(a) * r1, h1), P(mx + cos(b) * r1, mz + sin(b) * r1, h1), .04, DISH, 4)
    if j % 4 == 3:
        for k in range(4):
            a = k * tau / 4 + pi / 4
            m.ball(*P(mx + cos(a) * (r1 + .1), mz + sin(a) * (r1 + .1), h1), .12, WARN, 6, 4)
for h, ang, r in [(18, 2.4, 1.6), (26, .5, 1.2), (33, 3.6, .9)]:
    ax, az = mx + cos(ang) * 1.6, mz + sin(ang) * 1.6
    yaw = facing_yaw(cos(ang), -sin(ang))
    m.oval(*P(ax + cos(ang) * .45, az + sin(ang) * .45, h), r, r * .22, r, DISH, tilt_z=yaw, n=14, m=5)
    m.rod(P(ax, az, h), P(ax + cos(ang) * .45, az + sin(ang) * .45, h), .06, "8a8f99", 5)
    m.rod(P(ax + cos(ang) * .45, az + sin(ang) * .45, h), P(ax + cos(ang) * 1.2 * r, az + sin(ang) * 1.2 * r, h), .03, "8a8f99", 4)
cyl(mx, mz, MH, [(0, .25), (.6, .25), (.62, .05)], WARN, 8)
book["mast"] = [mx, MH + .5, mz]
book["footprints"].append(["mast", mx, mz, 4.6, 4.6, MH])

# ================================================================================================
# the mobile unit
# ================================================================================================
vx, vz = 18.5, -7.
m.cbox(*P(vx, vz + .6, 1.75), 2.4, 4.8, 2.5, VAN, .25)
m.cbox(*P(vx, vz - 2.35, 1.3), 2.3, 1.5, 1.6, VAN, .3)
m.cbox(*P(vx, vz - 2.4, 2.25), 2.1, 1.2, .9, VAN, .3)
m.box(*P(vx, vz - 3.02, 2.2), 1.9, .06, .7, "2f4f7a")
for s in (-1, 1):
    m.box(*P(vx + s * 1.16, vz - 2.4, 2.2), .04, .8, .55, "2f4f7a")
    m.box(*P(vx + s * 1.21, vz + .6, 1.45), .02, 4.6, .32, NEON)
    m.box(*P(vx + s * 1.21, vz + .6, 1.1), .02, 4.6, .12, DESK)
    lettering(m, "CH 3½ MOBILE UNIT", vx + s * 1.2, -(vz + .6), 2.3, facing_yaw(s, 0), .32, INK, fit=4.2, depth=.03)
    m.ball(*P(vx + s * .8, vz - 3.1, 1.0), .14, LAMP, 8, 5)
    for z in (-2.2, 1.9):
        m.disc(*P(vx + s * 1.12, vz + z, .45), .45, .3, "1b1d22", axis="x", n=14)
        m.disc(*P(vx + s * 1.28, vz + z, .45), .22, .04, CHROME, axis="x", n=10)
m.box(*P(vx, vz - 3.12, .8), 2.2, .2, .3, CHROME)
m.rod(P(vx, vz + 1.5, 3.0), P(vx, vz + 1.5, 4.3), .1, CHROME, 6)
m.oval(*P(vx, vz + 1.6, 4.6), .9, .2, .9, DISH, tilt_x=.4, n=14, m=5)
m.rod(P(vx, vz + 1.6, 4.6), P(vx, vz + .9, 4.9), .03, "8a8f99", 4)
for k in range(4):
    blk(vx - .8 + k * .5, vz + 1.0, 3.0, .3, .3, .2, "8a8f99")
book["van"] = [vx, vz]
book["footprints"].append(["van", vx, vz, 2.6, 6.2, 3])

# ================================================================================================
# forecourt, parking, street furniture
# ================================================================================================
blk(0, -15, 0, 24, 9, .06, PAVE)
for k in range(12):
    blk(-11.5 + k * 2, -15, .06, .04, 9, .005, KERB)
blk(0, -19.6, 0, 24, .3, .14, KERB)
blk(19, -12, 0, 9, 14, .04, ASPH)
for k in range(5):
    blk(16.8, -17 + k * 2.6, .04, 4.2, .1, .01, CREAM)
for s in (-1, 1):
    for k in range(2):
        px = s * (5.2 + k * 3.2)
        blk(px, -12.4, 0, 2.2, .9, .7, BRICK2)
        blk(px, -12.4, .7, 2.0, .7, .05, "5a3d2a")
        for j in range(6):
            m.ball(*P(px - .8 + j * .32, -12.4 + (.15 if j % 2 else -.15), .9), .17, PLANT, 7, 4)
            m.ball(*P(px - .8 + j * .32, -12.4 + (.15 if j % 2 else -.15), 1.08), .09, [NEON, SCR2, CREAM][j % 3], 6, 4)
for s in (-1, 1):
    lx = s * 10.5
    cyl(lx, -18.5, 0, [(0, .22), (.3, .2), (.32, .08), (4.2, .07), (4.25, .12)], TRIM, 10)
    m.ball(*P(lx, -18.5, 4.55), .3, LAMP, 10, 7)
    cyl(lx, -18.5, 4.8, [(0, .2), (.08, .32), (.16, .05)], TRIM, 10)
blk(-3.4, -17.6, .45, 2.4, .6, .08, WOOD)
blk(-3.4, -17.88, .7, 2.4, .08, .5, WOOD)
for s in (-1, 1):
    blk(-3.4 + s * 1.05, -17.6, 0, .1, .6, .45, TRIM)
blk(-6.2, -17.8, 0, .55, .45, 1.05, "c0392b")
blk(-6.2, -18.04, .6, .45, .03, .35, "2f4f7a")
lettering(m, "THE GAZETTE", *front(-6.2, -18.04), .88, FRONT, .08, CREAM, fit=.5, depth=.01)
for s in (-1, 1):
    m.rod(P(6.2 + s * 1.8, -16.2, 0), P(6.2 + s * 1.8, -16.2, 3.0), .06, TRIM, 6)
signboard(m, "YOUR SHOW COULD BE HERE\nAUDITIONS DAILY", *front(6.2, -16.2), 2.35, FRONT, 3.5, 1.0, board=SKY2, ink=INK, rim=NEON, size=.22)
blk(0, -19.5, 0, 3, 1, .06, TRIM)

station = m.build_mesh("DeadAirBuilding", coll)

kit.paint([station], tag="Channel")
for mat in bpy.data.materials:
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    rgb = tuple(round(c, 3) for c in mat.diffuse_color[:3])
    for hexcode, power in EMIT.items():
        if rgb == tuple(round(c, 3) for c in npcs.hex_to_linear(hexcode)):
            bsdf.inputs["Emission Color"].default_value = (*mat.diffuse_color[:3], 1)
            bsdf.inputs["Emission Strength"].default_value = power
glass_materials()
strip_colors([station])
export(DATA / "PublicAccess.glb", [station])
(DATA / "PublicAccess.json").write_text(json.dumps(book, separators=(",", ":")))
print("sets", list(book["sets"]), "footprints", len(book["footprints"]), "faces", len(station.data.polygons))
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE / "PublicAccess.blend"), compress=True)

if "--no-render" in sys.argv:
    raise SystemExit
kit.stage(sun=(55, 0, 150), strength=3.2, sky="b9c8d9", sky_strength=.85)
kit.HERE = Path(__file__).resolve().parent / "PublicAccessPreview"
kit.HERE.mkdir(exist_ok=True)
lawn = Builder()
lawn.box(0, 0, -.05, 400, 400, .1, "6f9a4a")
kit.paint([lawn.build_mesh("Lawn", coll)], tag="Lawn")
for x in range(-12, 13, 4):
    for z in (-6, 0, 6):
        lamp(P(x, z, H - 1.5), 140, "fff1dc", .5)
kit.shoot("outside.png", P(20, -44, 9), P(-2, -6, 6), lens=30, size=(1600, 900))
kit.shoot("entrance.png", P(5, -24, 2.2), P(0, -10, 3.8), lens=30, size=(1600, 900))
for key, s in book["sets"].items():
    kit.shoot(f"set_{key}.png", P(s["cam"][0], s["cam"][2], s["cam"][1]), P(s["look"][0], s["look"][2], s["look"][1]), lens=26, size=(1600, 900))
kit.shoot("studio.png", P(-2, -8, 4.5), P(0, 6, 2), lens=20, size=(1600, 900))
