"""1928 Avalon vehicles, sized against heritage.py's Hack and Vintage (2.1 m wide, 4.4 m long).

Every wheel is its own child object with the pivot on the hub, axle along X. +Y is forward.
The yellow cab is not duplicated here: the story says there has only ever been one. Use "Hack".
Run: blender --background --factory-startup --python-exit-code 1 --python tools/blender/Avalon1928/build_avalon1928_vehicles.py
"""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from avalon1928_kit import *


def wheel(name, coll, parent, at, r=.46, w=.24, spokes=10, col=CREAM, wood=False):
    m = Builder()
    tw = w if not wood else w * .6
    m.disc(0, 0, 0, r, tw, TIRE if not wood else STEEL, "x", 20)
    for s in (-1, 1):
        x = s * tw / 2
        m.disc(x, 0, 0, r * (.8 if not wood else .88), .02, col, "x", 20)
        m.disc(x + s * .012, 0, 0, r * (.62 if not wood else .76), .02, BLACK if not wood else INK, "x", 16)
        for j in range(spokes):
            a = j * tau / spokes
            m.rod((x + s * .03, 0, 0), (x + s * .03, r * .72 * cos(a), r * .72 * sin(a)), .02 if not wood else .035, CHROME if not wood else col, 4)
        m.disc(x + s * .04, 0, 0, r * .17, .06, GOLD if not wood else CLAY, "x", 10)
    ob = m.build_mesh(name, coll)
    ob.parent = parent
    ob.location = at
    return ob


def wheels(p, coll, spots, **kw):
    body = p.done()
    for tag, at in spots.items():
        wheel(f"{p.name}_Wheel_{tag}", coll, body, at, **kw)
    return body


def fender(m, x, y, z, r, col, w=.36, a0=-10, a1=185, n=9):
    """Arched mudguard over a wheel."""
    rows = []
    for k in range(n + 1):
        a = radians(a0 + (a1 - a0) * k / n)
        c, s = cos(a), sin(a)
        rows.append([(x - w / 2, y + r * c, z + r * s), (x + w / 2, y + r * c, z + r * s),
                     (x + w / 2, y + (r + .06) * c, z + (r + .06) * s), (x - w / 2, y + (r + .06) * c, z + (r + .06) * s)])
    m.surface(rows, col)


def chassis(m, body, trim, front=1.35, rear=-1.35, track=.8, hood=(.46, 1.9), wr=.46, hood_h=1.14, scale=1.0, bumper=True):
    """Hood, radiator, lamps, fenders and running boards shared by the motor fleet."""
    y0, y1 = hood
    k = scale
    m.surface([[(-a, y, .56), (a, y, .56), (a, y, z - .13), (a * .62, y, z), (-a * .62, y, z), (-a, y, z - .13)]
               for y, a, z in ((y0, .56 * k, hood_h), (y1, .44 * k, hood_h - .05))], body)
    m.cbox(0, y1 + .04, .56 + (hood_h - .56) / 2 + .02, .84 * k, .12, hood_h - .5, CHROME, .05)
    for j in range(-5, 6):
        m.box(j * .065 * k, y1 + .11, .56 + (hood_h - .56) / 2, .025, .03, hood_h - .68, SEAL)
    m.ball(0, y1 + .04, hood_h + .07, .05, GOLD, 6, 4)
    m.rod((-.72, y1 - .04, .95), (.72, y1 - .04, .95), .03, CHROME, 6)
    for s in (-1, 1):
        m.rod((s * .62, y1 - .14, .98), (s * .62, y1 + .1, .98), .15, CHROME, 12)
        m.disc(s * .62, y1 + .12, .98, .125, .03, LAMPGLOW, n=12)
        for j in range(6):
            m.box(s * .55 * k, y0 + .28 + j * .13, .92, .05, .05, .28, SEAL)
        fender(m, s * track, front, wr, wr + .09, trim)
        fender(m, s * track, rear, wr, wr + .09, trim)
        m.box(s * .84, (front + rear) / 2, .36, .34, front - rear - 2 * wr, .07, trim)
        m.box(s * .6, (front + rear) / 2, .47, .1, front - rear - 2 * wr + .3, .2, trim)
    if bumper:
        for z in (.46, .56):
            m.box(0, y1 + .3, z, 1.72, .05, .06, CHROME)
        for s in (-1, 1):
            m.rod((s * .4, y1 - .1, .5), (s * .4, y1 + .3, .5), .035, INK, 5)


def spots(front=1.35, rear=-1.35, track=.88, r=.46):
    return {"FL": (-track, front, r), "FR": (track, front, r), "RL": (-track, rear, r), "RR": (track, rear, r)}


def sidelights(m, half, segs, z0, z1, frame, glass=GLASS):
    for s in (-1, 1):
        for a, b in segs:
            m.box(s * half, (a + b) / 2, (z0 + z1) / 2, .04, b - a, z1 - z0, glass)


def steering(m, x, y, z):
    ring = [(x + .17 * cos(t * tau / 10), y - .05 * sin(t * tau / 10), z + .15 * sin(t * tau / 10), .018) for t in range(11)]
    m.strand(ring, INK, 5)
    m.rod((x, y, z), (x, y + .4, z - .25), .02, INK, 5)


def tail(m, y, z=.8):
    m.box(-.6, y, z, .14, .08, .14, SAFELIGHT)
    m.box(.35, y - .02, z - .05, .36, .03, .16, CREAM)


def spare(m, y, z=.95, col=CREAM):
    m.disc(0, y, z, .42, .2, TIRE, n=18)
    m.disc(0, y - .1, z, .33, .03, col, n=18)
    m.disc(0, y - .12, z, .09, .04, CHROME, n=8)


def tudor(c, name="A28_Tudor", body="5d7a6a", trim=INK):
    p = Piece(name, c); m = p.m
    chassis(m, body, trim)
    m.cbox(0, -.62, .86, 1.5, 2.2, .66, body, .08)
    m.slab([(1.18, .72, -1.7, .42), (1.78, .69, -1.64, .34)], body)
    m.cbox(0, -.66, 1.83, 1.5, 2.16, .16, trim, .07)
    m.box(0, .4, 1.5, 1.2, .06, .42, GLASS, tilt_x=radians(-7))
    m.box(0, .5, 1.76, 1.36, .22, .05, trim)
    m.box(0, -1.69, 1.5, .8, .04, .34, GLASS)
    sidelights(m, .71, ((-.62, .14), (-1.42, -.76)), 1.3, 1.68, body)
    for s in (-1, 1):
        m.box(s * .755, -.6, 1.2, .03, 2.14, .05, CREAM)
        m.box(s * .755, -.5, 1.02, .05, .12, .04, CHROME)
        m.box(s * .752, -.69, .93, .02, .03, .5, trim)
    spare(m, -1.92)
    tail(m, -1.8)
    return wheels(p, c, spots())


def roadster(c):
    p = Piece("A28_Roadster", c); m = p.m
    body, trim = "e0c48a", "6b2f2a"
    chassis(m, body, trim)
    m.surface([[(-w, y, .55), (w, y, .55), (w, y, h), (-w, y, h)] for y, w, h in ((.46, .62, 1.14), (.2, .7, 1.16), (-.75, .74, 1.14), (-1.3, .7, 1.06), (-1.85, .5, .8))], body)
    m.box(0, -.28, 1.15, 1.2, .95, .06, "4a2a22")          # open cockpit
    m.cbox(0, -.5, 1.2, 1.16, .42, .16, "8a4a34", .05)
    m.cbox(0, -.72, 1.36, 1.16, .16, .46, "8a4a34", .05)
    m.box(0, .3, 1.42, 1.22, .04, .48, ICE, tilt_x=radians(-12))
    for s in (-1, 1):
        m.rod((s * .62, .24, 1.12), (s * .62, .34, 1.68), .03, CHROME, 5)
        m.box(s * .73, -.28, 1.16, .05, 1.0, .05, CREAM)
    m.rod((-.62, .34, 1.68), (.62, .34, 1.68), .025, CHROME, 5)
    for k in range(3):                                     # folded hood
        m.cbox(0, -.98 - k * .1, 1.24 - k * .03, 1.34 - k * .06, .14, .16, CANVAS, .05)
    m.box(0, -1.35, 1.1, .8, .04, .03, trim)
    m.box(0, -1.6, .96, .05, .5, .02, trim, tilt_x=radians(25))
    steering(m, -.32, .02, 1.3)
    spare(m, -2.0, .9, "6b2f2a")
    tail(m, -1.88, .72)
    return wheels(p, c, spots(), col="6b2f2a")


def coupe(c):
    p = Piece("A28_RumbleCoupe", c); m = p.m
    body, trim = NAVY, INK
    chassis(m, body, trim)
    m.cbox(0, -.18, .86, 1.48, 1.34, .66, body, .08)
    m.surface([[(-w, y, .55), (w, y, .55), (w, y, h), (-w, y, h)] for y, w, h in ((-.8, .72, 1.16), (-1.4, .68, 1.1), (-1.95, .5, .82))], body)
    m.slab([(1.18, .7, -.86, .42), (1.8, .67, -.8, .34)], CANVAS)
    m.cbox(0, -.24, 1.84, 1.46, 1.3, .14, CANVAS, .06)
    m.box(0, .4, 1.5, 1.18, .06, .42, GLASS, tilt_x=radians(-7))
    m.box(0, .5, 1.76, 1.34, .22, .05, trim)
    sidelights(m, .69, ((-.5, .16),), 1.3, 1.68, body)
    m.box(0, -.85, 1.5, .7, .04, .3, GLASS)
    m.cbox(0, -1.62, 1.2, 1.0, .1, .5, "8a4a34", .04)      # rumble seat open
    m.box(0, -1.38, 1.13, 1.0, .42, .05, "8a4a34")
    for s in (-1, 1):
        m.box(s * .745, -.3, 1.2, .03, 1.2, .05, GOLD)
        m.strand([(s * .72, -.78, 1.5, .018), (s * .74, -.66, 1.64, .018), (s * .74, -.54, 1.5, .018)], CHROME, 5)
    tail(m, -1.98, .72)
    return wheels(p, c, spots(), col=GOLD)


def cab(m, body, roof, y=-.08, w=1.46, d=1.06, top=1.9):
    m.cbox(0, y, .88, w, d, .7, body, .07)
    m.slab([(1.2, w / 2 - .02, y - d / 2 + .02, y + d / 2), (top - .08, w / 2 - .05, y - d / 2 + .04, y + d / 2 - .06)], body)
    m.cbox(0, y, top, w + .02, d + .12, .14, roof, .06)
    m.box(0, y + d / 2 - .02, 1.52, w - .3, .06, .44, GLASS, tilt_x=radians(-7))
    m.box(0, y + d / 2 + .1, top - .06, w - .12, .22, .05, roof)
    sidelights(m, w / 2 - .03, ((y - .34, y + .3),), 1.32, 1.72, body)


def pickup(c):
    p = Piece("A28_Pickup", c); m = p.m
    body = OLIVE
    chassis(m, body, INK)
    cab(m, body, INK)
    m.box(0, -1.35, .78, 1.36, 1.5, .08, TEAK)
    for s in (-1, 1):
        m.box(s * .7, -1.35, 1.0, .06, 1.5, .46, body)
        m.box(s * .7, -1.35, 1.24, .12, 1.54, .05, INK)
    m.box(0, -2.1, 1.0, 1.44, .06, .46, body)
    m.box(0, -.64, 1.0, 1.4, .06, .46, body)
    for x, y in ((-.4, -1.0), (.1, -1.05), (-.35, -1.5)):  # milk cans and a crate
        m.lathe([(.82, .16, .16, y, x), (1.26, .16, .16, y, x), (1.38, .09, .09, y, x), (1.46, .11, .11, y, x)], CHROME, 8)
    m.box(.3, -1.7, 1.02, .6, .5, .38, TEAK)
    tail(m, -2.15)
    return wheels(p, c, spots())


def van(c, name, body, words, sub, ink, roof=INK):
    """Panel van. Bakery delivery and the railway's Express Mail truck share it."""
    p = Piece(name, c); m = p.m
    chassis(m, body, INK)
    cab(m, body, roof, top=2.06)
    m.cbox(0, -1.28, 1.4, 1.62, 1.75, 1.5, body, .07)
    m.cbox(0, -1.28, 2.17, 1.7, 1.84, .12, roof, .05)
    for s, f in ((-1, "-x"), (1, "+x")):
        m.box(s * .82, -1.28, 1.6, .02, 1.5, .62, CREAM if ink != CREAM else NAVY)
        p.t.text(words, s * .84, -1.28, 1.68, .3, ink, f, fit=1.36)
        p.t.text(sub, s * .84, -1.28, 1.42, .15, ink, f, fit=1.3)
        m.box(s * .4, -2.18, 1.5, .62, .04, 1.1, body)
        m.box(s * .4, -2.2, 1.72, .4, .04, .32, GLASS)
        m.rod((s * .08, -2.22, 1.2), (s * .08, -2.22, 1.45), .02, CHROME, 5)
    tail(m, -2.2, .72)
    return wheels(p, c, spots())


def stake_truck(c):
    p = Piece("A28_StakeTruck", c); m = p.m
    body = RED
    chassis(m, body, INK, front=2.05, rear=-1.75, hood=(1.1, 2.6), wr=.52, hood_h=1.26, scale=1.06)
    cab(m, body, INK, y=.55, d=1.1, top=2.02)
    m.box(0, -1.35, 1.12, 2.1, 2.9, .14, TEAK)
    for s in (-1, 1):
        m.box(s * .5, -1.35, .9, .14, 2.9, .3, INK)
        for k in range(5):
            m.box(s * 1.0, -2.7 + k * .67, 1.6, .07, .09, .96, TEAK)
        for z in (1.4, 1.72, 2.02):
            m.box(s * 1.0, -1.35, z, .05, 2.85, .12, CLAY)
    for y in (-2.75, .04):
        for z in (1.4, 1.72, 2.02):
            m.box(0, y, z, 2.0, .05, .12, CLAY)
    for x, y, z in ((-.55, -.5, 1.48), (.2, -.5, 1.48), (-.55, -1.2, 1.48), (-.2, -.55, 2.0)):   # fish boxes and barrels
        m.box(x, y, z, .68, .55, .5, TEAK)
        m.box(x, y, z, .7, .57, .06, INK)
    for x, y in ((.3, -1.5), (-.4, -2.1), (.35, -2.2)):
        m.lathe([(1.2, .25, .25, y, x), (1.6, .31, .31, y, x), (2.0, .25, .25, y, x)], CLAY, 10)
    tail(m, -2.84, .9)
    return wheels(p, c, spots(2.05, -1.75, .9, .52), r=.52, w=.28, spokes=6, col=RED)


def motor_bus(c):
    p = Piece("A28_MotorBus", c); m = p.m
    body, trim = TEAL, INK
    chassis(m, body, trim, front=2.9, rear=-2.1, hood=(2.0, 3.45), wr=.52, hood_h=1.3, scale=1.1)
    m.cbox(0, -.75, 1.06, 2.06, 5.5, .86, body, .08)
    m.cbox(0, -.75, 1.95, 2.0, 5.4, .98, GLASS, .06)
    m.cbox(0, -.75, 2.52, 2.14, 5.62, .2, trim, .08)
    m.cbox(0, -.9, 2.68, 1.4, 4.4, .16, CREAM, .06)
    m.box(0, -.75, 1.52, 2.09, 5.52, .1, CREAM)
    for s in (-1, 1):
        for k in range(8):
            m.box(s * 1.0, 1.95 - k * .77, 1.95, .1, .1, .96, CREAM)
        m.box(s * .5, 1.97, 1.95, .08, .1, .96, CREAM)
    m.box(0, 2.02, 2.36, 1.3, .1, .26, INK)
    p.t.text("6  WATERFRONT", 0, 2.09, 2.36, .17, GLOW, fit=1.2)
    for s, f in ((-1, "-x"), (1, "+x")):
        p.t.text("AVALON MOTOR COACH", s * 1.05, -.9, 1.14, .24, GOLD, f, fit=3.4)
    m.box(1.04, 1.55, 1.3, .04, .62, 1.6, trim)
    m.box(1.06, 1.55, 1.6, .04, .46, .86, GLASS)
    m.box(1.1, 1.55, .5, .3, .7, .07, STEEL)
    tail(m, -3.52, .9)
    return wheels(p, c, spots(2.9, -2.1, .92, .52), r=.52, w=.28, spokes=8)


def fire_engine(c):
    p = Piece("A28_FireEngine", c); m = p.m
    body = "b3261f"
    chassis(m, body, body, front=2.2, rear=-1.9, hood=(1.15, 2.75), wr=.54, hood_h=1.32, scale=1.1)
    m.cbox(0, .55, .95, 1.5, 1.1, .6, body, .06)
    m.cbox(0, .4, 1.32, 1.36, .5, .16, INK, .05)
    m.cbox(0, .14, 1.55, 1.36, .14, .5, INK, .05)
    steering(m, -.36, .85, 1.5)
    m.box(0, 1.1, 1.5, 1.3, .06, .36, body)
    m.cbox(0, -1.35, 1.1, 1.62, 2.5, .78, body, .06)
    for s in (-1, 1):
        m.box(s * .82, -1.35, 1.48, .04, 2.46, .06, GOLD)
        m.box(s * .82, -1.35, .78, .04, 2.46, .04, GOLD)
        for z in (1.66, 1.98):                             # ladders on brackets
            m.rod((s * .86, -2.9, z), (s * .86, .3, z), .035, TEAK, 5)
        for k in range(9):
            m.rod((s * .86, -2.75 + k * .36, 1.66), (s * .86, -2.75 + k * .36, 1.98), .022, TEAK, 4)
        for y in (-2.3, -.3):
            m.box(s * .84, y, 1.65, .06, .07, .46, INK)
    for k in range(5):                                     # folded hose
        m.cbox(0, -2.0 + k * .02, 1.54 + k * .1, 1.2 - k * .04, 1.1, .09, CANVAS if k % 2 else SAIL, .03)
    m.lathe([(1.45, .34, .34, -.72), (2.0, .34, .34, -.72), (2.2, .2, .2, -.72), (2.3, .08, .08, -.72)], GOLD, 12)
    m.disc(0, 2.92, .7, .16, .2, GOLD, n=10)
    m.rod((.5, 1.02, 1.5), (.5, 1.02, 1.78), .025, GOLD, 5)   # brass bell
    m.cone(.5, 1.02, 1.74, .17, .07, .2, GOLD, n=10)
    for s, f in ((-1, "-x"), (1, "+x")):
        p.t.text("A.F.D.", s * .83, -1.2, 1.15, .4, GOLD, f)
    m.box(0, -2.8, .62, 1.6, .5, .07, STEEL)
    tail(m, -2.64, .9)
    return wheels(p, c, spots(2.2, -1.9, .9, .54), r=.54, w=.26, spokes=10, col="b3261f")


def horse(m, y, col="7a4e36", mane=INK):
    m.oval(0, y, 1.28, .31, .82, .36, col, n=12, m=8)
    m.oval(0, y - .55, 1.34, .31, .36, .36, col, n=10, m=6)
    m.oval(0, y + .55, 1.34, .28, .34, .38, col, n=10, m=6)
    m.strand([(0, y + .62, 1.42, .25), (0, y + .9, 1.78, .18), (0, y + 1.08, 2.08, .15)], col, 8)
    m.strand([(0, y + 1.0, 2.1, .16), (0, y + 1.24, 1.98, .14), (0, y + 1.5, 1.8, .1), (0, y + 1.56, 1.77, .08)], col, 8)
    m.box(0, y + 1.5, 1.86, .07, .2, .03, CREAM, tilt_x=radians(-38))
    for k in range(6):
        m.box(0, y + .6 + k * .085, 1.74 + k * .085, .07, .16, .16, mane, tilt_x=radians(45))
    for s in (-1, 1):
        m.cone(s * .08, y + 1.02, 2.2, .05, .01, .16, col, n=5)
        m.ball(s * .13, y + 1.2, 2.06, .032, INK, 6, 4)
        for dy, st in ((.52, .1 * s), (-.58, -.1 * s)):
            m.strand([(s * .17, y + dy, 1.12, .13), (s * .17, y + dy + st * .5, .62, .075), (s * .17, y + dy + st, .16, .06)], col, 7)
            m.lathe([(0, .1, .11, y + dy + st, s * .17), (.12, .075, .08, y + dy + st, s * .17), (.26, .1, .1, y + dy + st, s * .17)], mane if dy > 0 else CREAM, 8)
        m.strand([(s * .31, y - .8, 1.15, .025), (s * .34, y + .5, 1.2, .025)], CLAY, 5)
        m.strand([(s * .12, y + 1.42, 1.86, .015), (s * .3, y + .3, 1.6, .015), (s * .2, y - 1.3, 1.75, .015)], INK, 4)
    m.strand([(0, y - .84, 1.48, .06), (0, y - 1.02, 1.2, .09), (0, y - 1.0, .75, .05)], mane, 6)
    m.lathe([(1.2, .34, .13, y + .6), (1.5, .34, .13, y + .6)], CLAY, 12)
    m.box(0, y - .1, 1.62, .5, .3, .05, CLAY)
    m.box(0, y + 1.35, 1.9, .22, .03, .2, CLAY, tilt_x=radians(-35))


def ice_wagon(c):
    p = Piece("A28_IceWagon", c); m = p.m
    y0 = -1.0
    m.box(0, y0, 1.05, 1.5, 3.0, .14, CLAY)
    m.box(0, y0 - .25, 1.72, 1.56, 2.4, 1.2, CREAM)
    m.cbox(0, y0, 2.4, 1.8, 3.2, .16, TEAL, .06)
    for s, f in ((-1, "-x"), (1, "+x")):
        m.box(s * .79, y0 - .25, 1.75, .03, 2.1, .72, TEAL)
        p.t.text("ICE", s * .81, y0 - .25, 1.83, .46, CREAM, f)
        p.t.text("HARBOR COLD STORE", s * .81, y0 - .25, 1.5, .15, CREAM, f, fit=1.9)
        for y in (y0 + 1.45, y0 - 1.42):
            m.box(s * .72, y, 1.72, .08, .08, 1.24, TEAL)
        m.rod((s * .45, .6, .95), (s * .45, 2.9, 1.2), .045, TEAK, 5)     # shafts
    m.box(0, y0 + 1.25, 1.34, 1.4, .42, .08, TEAK)
    m.box(0, y0 + 1.03, 1.62, 1.4, .07, .5, TEAK)
    m.box(0, y0 + 1.62, .95, 1.4, .34, .06, CLAY)
    m.box(0, y0 - 1.6, .92, 1.5, .4, .08, CLAY)
    for x in (-.4, .15):
        m.cbox(x, y0 - 1.5, 1.28, .42, .34, .4, ICE, .03)
    m.box(.5, y0 - 1.5, 1.22, .3, .3, .28, ICE)
    horse(m, 2.05)
    return wheels(p, c, {"FL": (-.82, .05, .5), "FR": (.82, .05, .5), "RL": (-.82, -1.95, .5), "RR": (.82, -1.95, .5)}, r=.5, w=.16, spokes=12, col=GOLD, wood=True)


def bicycle(c):
    p = Piece("A28_DeliveryBicycle", c); m = p.m
    col = IRONGREEN
    A, B, S, H = (0, -.52, .34), (0, -.06, .32), (0, -.2, .86), (0, .42, .92)
    for a, b in ((A, B), (B, S), (A, S), (S, (0, .4, .84)), (B, (0, .45, .74)), (H, (0, .56, .34))):
        m.rod(a, b, .024, col, 6)
    m.oval(0, -.22, .92, .1, .15, .045, CLAY, n=8)
    m.strand([(-.28, .26, 1.02, .016), (-.2, .4, 1.04, .016), (0, .42, 1.0, .016), (.2, .4, 1.04, .016), (.28, .26, 1.02, .016)], CHROME, 5)
    m.box(0, .62, .86, .44, .36, .04, TEAK)
    for x, y, w, d in ((0, .8, .46, .04), (0, .44, .46, .04), (-.22, .62, .04, .36), (.22, .62, .04, .36)):
        m.box(x, y, .98, w, d, .22, TEAK)
    for k in range(3):
        m.box(-.12 + k * .12, .62, 1.06, .09, .28, .18, CREAM)
    m.disc(.05, -.06, .32, .1, .02, CHROME, "x", 10)
    for s in (-1, 1):
        m.rod((s * .05, -.06, .32), (s * .05, -.06 + s * .12, .22), .014, CHROME, 5)
        m.box(s * .1, -.06 + s * .12, .22, .1, .07, .02, INK)
    body = p.done()
    for tag, y in (("F", .56), ("R", -.52)):
        w = Builder()
        for k in range(18):
            a, b = k * tau / 18, (k + 1) * tau / 18
            w.rod((0, .31 * cos(a), .31 * sin(a)), (0, .31 * cos(b), .31 * sin(b)), .025, TIRE, 5)
            if k % 2 == 0:
                w.rod((0, 0, 0), (0, .3 * cos(a), .3 * sin(a)), .006, CHROME, 3)
        w.disc(0, 0, 0, .04, .08, CHROME, "x", 8)
        ob = w.build_mesh(f"A28_DeliveryBicycle_Wheel_{tag}", c)
        ob.parent, ob.location = body, (0, y, .336)
    return body


def launch(c):
    """Harbor launch. Origin on the waterline."""
    p = Piece("A28_HarborLaunch", c); m = p.m
    st = [(-3.6, .95, .75), (-2.4, 1.2, .72), (0, 1.3, .74), (1.8, 1.08, .86), (3.1, .55, 1.02), (3.9, .06, 1.18)]
    for lo, hi, col, out in ((-.55, .12, BRICK, .0), (.12, .99, CREAM, .0)):
        m.surface([[(-w * (.55 + .45 * max(0, min(1, (z + .55) / .9))), y, z * 1.0) if i == 0 else
                    (w * (.55 + .45 * max(0, min(1, (z + .55) / .9))), y, z) for i, z in ((0, lo * h), (1, lo * h), (1, hi * h), (0, hi * h))]
                   for y, w, h in st], col)
    m.surface([[(-w - .05, y, h - .06), (w + .05, y, h - .06), (w + .05, y, h + .04), (-w - .05, y, h + .04)] for y, w, h in st], TEAK)
    m.cbox(0, .4, 1.3, 1.7, 3.0, 1.0, TEAK, .06)
    m.cbox(0, .4, 1.5, 1.74, 2.8, .42, GLASS, .04)
    for s in (-1, 1):
        for k in range(5):
            m.box(s * .86, -.95 + k * .68, 1.5, .06, .12, .44, TEAK)
        m.box(s * .7, -2.2, 1.0, .32, 1.8, .1, CLAY)
    m.cbox(0, .1, 1.88, 2.0, 4.4, .12, CANVAS, .05)
    for s in (-1, 1):
        m.rod((s * .8, -2.0, .8), (s * .8, -2.0, 1.85), .04, CHROME, 5)
    m.lathe([(1.9, .17, .17, -.4), (2.7, .15, .15, -.4)], RED, 10)
    m.band(2.5, .16, .16, .14, INK, -.4, 0, 10)
    m.rod((0, 2.6, 1.0), (0, 2.6, 2.7), .035, TEAK, 5)
    m.box(0, 2.36, 2.5, .03, .46, .28, NAVY)
    for s, f in ((-1, "-x"), (1, "+x")):
        p.t.text("MARIGOLD", s * 1.27, -1.4, .48, .26, NAVY, f)
        ring = [(s * .9, .1 + .2 * cos(t * tau / 12), 1.12 + .2 * sin(t * tau / 12), .05) for t in range(13)]
        m.strand(ring, RED, 5)
    return p.done()


def build(coll):
    made = [tudor(coll), roadster(coll), coupe(coll), pickup(coll),
            van(coll, "A28_BakeryVan", CREAM, "BAKERY", "FRESH DAILY", BRICK, BRICK),
            van(coll, "A28_MailTruck", MAILGREEN, "EXPRESS MAIL", "AVALON RAILWAY", CREAM),
            stake_truck(coll), motor_bus(coll), fire_engine(coll), ice_wagon(coll), bicycle(coll), launch(coll)]
    return {o.name: o for o in made}


def main():
    coll = fresh("Avalon1928_Vehicles")
    obs = build(coll)
    report(obs.values())
    export("Avalon1928_Vehicles")
    paint([k for o in obs.values() for k in family(o)])
    obs["A28_HarborLaunch"].location.z = .6
    rows = [["A28_Tudor", "A28_Roadster", "A28_RumbleCoupe", "A28_Pickup", "A28_BakeryVan", "A28_MailTruck"],
            ["A28_StakeTruck", "A28_MotorBus", "A28_FireEngine", "A28_IceWagon", "A28_DeliveryBicycle", "A28_HarborLaunch"]]
    for o in obs.values():
        o.rotation_euler.z = radians(-38)
    stage(sun=(-48, 0, 25))
    floor()
    gallery("1928_vehicles", [[obs[n] for n in r] for r in rows], gap=.5, eye=(0, 46, 15), z=1.0, lens=50, size=(1800, 700))
    save("Avalon1928_Vehicles")


if __name__ == "__main__":
    main()
