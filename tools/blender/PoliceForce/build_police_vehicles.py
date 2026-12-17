"""SWAT truck, state police cars, FBI cars, command truck and bomb robot.

Cars follow the section-loft shape of fleet_studio.body() so they sit beside Patrol and Marshal.
+Y is forward. Every wheel is its own child with the pivot on the hub and the axle along X. Doors that
open are children with the pivot on the hinge: turn them about Z (hatches about X).
The SWAT truck is hollow: cab, aisle and benches are modelled, and the rear doors open.
Run: blender --background --factory-startup --python-exit-code 1 --python tools/blender/PoliceForce/build_police_vehicles.py
"""
import json
import sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "Avalon1928"))
import avalon1928_kit as kit
from avalon1928_kit import *
HERE = kit.HERE = Path(__file__).resolve().parent

LRED, LBLUE, HEADL, TAILL, AMB = "ff4438", "3d7dff", "fff5da", "d63a34", "f0a33a"
kit.EMISSIVE = (LRED, LBLUE, HEADL, "7ff0ff")
SAND_, FOREST, IVORY, GUN = "bfa878", "34463a", "f3eee2", "39404c"
ARMOR, ARMOR2, RIM = "2f3540", "3d4552", "a9b4c2"
SPECS = {}


def wheel(name, coll, parent, at, r, w, steel=False):
    m = Builder()
    m.surface([[(x, rr * cos(t * tau / 18), rr * sin(t * tau / 18)) for t in range(18)]
               for x, rr in ((-w / 2, r * .86), (-w / 2 + .04, r), (w / 2 - .04, r), (w / 2, r * .86))], TIRE)
    for s in (-1, 1):
        x = s * w / 2
        m.disc(x, 0, 0, r * .62, .03, GUN if steel else RIM, "x", 14)
        m.disc(x + s * .012, 0, 0, r * .5, .03, SEAL, "x", 14)
        for k in range(5 if not steel else 8):
            a = k * tau / (5 if not steel else 8)
            m.rod((x + s * .03, 0, 0), (x + s * .026, r * .56 * cos(a), r * .56 * sin(a)), r * (.07 if not steel else .05), RIM if not steel else GUN, 4)
        m.disc(x + s * .03, 0, 0, r * .16, .05, CHROME, "x", 8)
    ob = m.build_mesh(name, coll)
    ob.parent, ob.location = parent, at
    return ob


def well(m, x, y, z, r, t):
    """Dark upper half circle behind a wheel."""
    m.surface([[(x + d, y + r * cos(k * pi / 10), z + r * sin(k * pi / 10)) for k in range(11)] + [(x + d, y - r, z - .12), (x + d, y + r, z - .12)] for d in (-t / 2, t / 2)], SEAL)


def lightbar(m, y, z, w, low=False):
    m.cbox(0, y, z, w, .26, .05, INK, .02)
    for k in range(6):
        x = (k - 2.5) * w / 6.3
        m.cbox(x, y, z + .06, w / 6.9, .22, .07 if low else .1, (LRED if k < 3 else LBLUE) if k not in (2, 3) else (IVORY if k == 2 else AMB), .02)


def shield(m, at, size, face, col=GOLD, core=LBLUE):
    """Seven-point badge lying on a side or the hood."""
    pts = [(0, -1.1), (.75, -.5), (.95, .35), (.55, .8), (0, .62), (-.55, .8), (-.95, .35), (-.75, -.5)]
    for k, (c, g) in enumerate(((col, 1), (core, .62))):
        d0, d1 = -.012, .012 + .01 * k
        row = []
        for d in (d0, d1):
            f = {"+x": lambda u, v: (at[0] + d, at[1] + u, at[2] + v), "-x": lambda u, v: (at[0] - d, at[1] - u, at[2] + v),
                 "+z": lambda u, v: (at[0] + u, at[1] + v, at[2] + d), "-y": lambda u, v: (at[0] + u, at[1] - d, at[2] + v)}[face]
            row.append([f(u * size * .5 * g, v * size * .5 * g) for u, v in pts])
        m.surface(row, c)


def car(coll, name, L, w, r, axles, belt, roof, cabin, nose, tail, col, lower=None, roofcol=None, speed=40,
        words=None, ink=GOLD, unit=None, stripe=None, bar=None, hidden=False, push=True, suv=False, hood_stripe=None):
    """cabin = rear glass foot, roof back, roof front, windshield foot."""
    p = Piece(name, coll)
    m, t = p.m, p.t
    a, b, c, d = cabin
    e, sill = L / 2, r * .76
    mid = (sill + belt) / 2 + .02

    def ring(y, x, h):
        return [(-x * .87, y, sill), (x * .87, y, sill), (x, y, sill + .14), (x, y, h - .11), (x * .9, y, h), (-x * .9, y, h), (-x, y, h - .11), (-x, y, sill + .14)]
    m.surface([ring(*q) for q in ((-e, w * .92, tail), (-e + .23, w, tail + .045), (a, w, belt), (d, w, belt), (e - .25, w, nose + .065), (e, w * .91, nose))], col)
    if lower:                                                # two-tone doors between the wheel arches
        y0, y1 = axles[0] + r + .12, axles[-1] - r - .12
        for s in (-1, 1):
            m.box(s * w, (y0 + y1) / 2, (sill + .12 + belt - .16) / 2, .022, y1 - y0, belt - .28 - sill, lower)
    top = w * (.82 if suv else .77)
    m.surface([[(-x, y0, z), (x, y0, z), (x, y1, z), (-x, y1, z)] for z, x, y0, y1 in ((belt - .07, w * .95, a, d), (roof - .06, top, b, c))], GLASS)
    m.cbox(0, (b + c) / 2, roof - .03, top * 2 + .05, c - b + .06, .11, roofcol or col, .04)
    doors = [a + (d - a) * k for k in ((.27, .64) if suv else (.5,))]
    for s in (-1, 1):
        for y, q in ((a, b), (d, c)):
            m.rod((s * w * .9, y, belt - .02), (s * (top - .05), q, roof - .04), .055, roofcol or col, 6)
        for y in doors:
            k = (y - a) / (d - a)
            m.rod((s * w * .955, y, belt - .03), (s * top, b + (c - b) * k, roof - .05), .05, roofcol or col, 5)
        for y in doors + [a + (d - a) * .93]:                # shut lines and handles
            m.box(s * w * 1.003, y, mid, .014, .018, belt - sill - .2, SEAL)
        for y in doors + [a + (d - a) * .9]:
            m.box(s * w * 1.008, y - .2, belt - .16, .04, .19, .04, CHROME)
        m.cbox(s * (w + .06), d - .22, belt + .07, .22, .15, .13, roofcol or col, .04)
        m.box(s * (w + .06), d - .3, belt + .07, .17, .012, .09, RIM)
        m.box(s * w * .97, 0, sill + .05, .09, L - .5, .1, SEAL)
        for y in axles:
            m.surface([[(s * (w - .05), y + q * cos(k * pi / 9), r + q * sin(k * pi / 9)), (s * (w + .03), y + q * cos(k * pi / 9), r + q * sin(k * pi / 9)),
                        (s * (w + .03), y + (q + .05) * cos(k * pi / 9), r + (q + .05) * sin(k * pi / 9)), (s * (w - .05), y + (q + .05) * cos(k * pi / 9), r + (q + .05) * sin(k * pi / 9))]
                       for k in range(10) for q in (r + .05,)], SEAL)
            well(m, s * (w - .06), y, r, r + .05, .13)
        m.cbox(s * w * .66, e - .02, nose - .15, w * .46, .1, .17, SEAL, .03)
        m.box(s * w * .66, e + .03, nose - .15, w * .38, .03, .09, HEADL)
        m.cbox(s * w * .68, -e + .02, tail - .14, w * .44, .1, .17, SEAL, .03)
        m.box(s * w * .68, -e - .03, tail - .14, w * .38, .03, .1, TAILL)
        m.box(s * w * .5, -e - .032, tail - .14, w * .06, .03, .1, AMB)
        m.rod((s * .55, -e + .15, sill), (s * .55, -e - .07, sill), .05, RIM, 8)
    m.box(0, e + .005, nose - .17, w * .74, .07, .22, SEAL)
    for k in range(3):
        m.box(0, e + .045, nose - .24 + k * .07, w * .7, .02, .018, CHROME)
    for s in (-1, 1):
        m.cbox(0, s * e, sill + .07, w * 1.84, .15, .15, SEAL, .04)
        m.box(0, s * (e + .08), sill + .2, .44, .02, .12, IVORY)
    m.text("AVALON", 0, -e - .095, sill + .2, .09, NAVY, "-y", .36, .012)
    m.rod((.5, -e + .5, tail + .04), (.5, -e + .42, tail + .75), .008, INK, 4)
    if push:
        for s in (-1, 1):
            m.cbox(s * .34, e + .14, nose - .18, .07, .1, .52, INK, .02)
            m.rod((s * .34, e + .14, nose - .04), (s * w * .86, e + .08, nose - .08), .03, INK, 6)
            m.rod((s * .34, e + .14, nose - .26), (s * w * .86, e + .08, nose - .26), .03, INK, 6)
        for z in (-.02, -.18, -.34):
            m.rod((-.34, e + .14, nose + z), (.34, e + .14, nose + z), .03, INK, 6)
        m.rod((w * .8, d - .05, belt + .12), (w * .8, d + .12, belt + .15), .07, CHROME, 10)
        m.disc(w * .8, d + .125, belt + .152, .06, .02, HEADL, n=10)
    if bar:
        lightbar(m, bar, roof + .05, top * 1.75, low=True)
    if hidden:                                               # grille and rear shelf lights
        for s, cc in ((-1, LRED), (1, LBLUE)):
            m.box(s * w * .22, e + .06, nose - .16, .18, .03, .05, cc)
            m.box(s * .24, (a + b) / 2 - .05, (belt + roof) / 2, .2, .05, .05, cc)
            m.box(s * .2, c + .02, roof - .13, .24, .05, .05, cc)
    if stripe:
        for s in (-1, 1):
            m.box(s * (w + .006), (a + e) / 2 - .1, belt - .16, .014, e - a - .5, .035, stripe)
    if hood_stripe:
        m.surface([[(x, d + .12, belt + .004), (x, e - .28, nose + .071), (x, e - .28, nose + .04), (x, d + .12, belt - .03)] for x in (-.3, .3)], hood_stripe)
    for s, f in ((-1, "-x"), (1, "+x")):
        if words:
            y = (axles[0] + axles[-1]) / 2 + (.3 if suv else .28)
            t.text(words, s * (w + .02), y, mid + .06, .24, ink, f, (axles[-1] - axles[0] - 2 * r) * .62, .016)
            shield(t, (s * (w + .018), axles[0] + r + .42, mid + .02), .34, f)
        if unit:
            t.text(unit, s * (w + .016), -e + .42, tail - .2, .15, ink if lower is None else IVORY, f, .5, .016)
    if unit:
        t.text(unit, 0, (b + c) / 2 - .42, roof + .035, .42, SEAL if (roofcol or col) in (IVORY, SAND_) else IVORY, "+z", 1.0, .012)
    if words:
        t.text(words, 0, -e - .012, tail - .1, .12, ink, "-y", w * .72, .02)
    body = p.done()
    for k, y in enumerate(axles):
        for s, n in ((-1, "L"), (1, "R")):
            wheel(f"{name}_Wheel_{'RF'[k]}{n}", coll, body, (s * (w - .1), y, r), r, .25)
    SPECS[name] = dict(length=L, half_track=round(w - .1, 3), wheel_radius=r, axles=axles[::-1], top_speed=speed, roof_height=roof, colour=col)
    return body


# ---------------------------------------------------------------- SWAT truck
def swat_truck(coll):
    """Armoured rescue truck, 6.4 m. Walk in through the rear doors: 1.86 m headroom, two benches, gun hatch."""
    p = Piece("PV_Swat_Truck", coll)
    m, t = p.m, p.t
    W, F0, TOP, R = 1.16, .84, 2.82, .54                     # half width, floor, roof, wheel radius
    back, cab, wind, nose = -3.0, .62, 1.52, 3.1
    ax = (-1.75, 2.12)
    th = .07

    def plate(pts, col=ARMOR, d=th):
        """Slab from a flat outline in world space, thickened inwards towards x = 0."""
        m.surface([[(x, y, z) for x, y, z in pts], [(x - (d if x > 0 else -d), y, z) for x, y, z in pts]], col)
    m.box(0, (back + wind) / 2, F0 - .06, W * 2 - .1, wind - back, .12, GUN)
    for k in range(9):                                       # tread plate
        m.box(0, back + .35 + k * .4, F0 + .004, 1.0, .05, .012, STEEL)
    m.box(0, -.2, .56, .7, 6.0, .3, SEAL)
    for s in (-1, 1):                                        # sides, built round the windows
        W1 = W - .13                                         # roofline leans in
        sx = lambda z: s * (W if z <= 1.75 else W - .13 * (z - 1.75) / (TOP - 1.75))

        def side(y0, y1, z0, z1, col=ARMOR):
            plate([(sx(z0), y0, z0), (sx(z0), y1, z0), (sx(z1), y1, z1), (sx(z1), y0, z1)], col)
        side(back, wind, F0 - .12, 1.75)
        wins = [(-2.45, -1.95), (-1.45, -.95), (-.45, .05), (.74, 1.32)]
        y = back
        for y0, y1 in wins:
            side(y, y0, 1.75, TOP)
            side(y0, y1, 1.75, 1.95)
            side(y0, y1, 2.35, TOP)
            m.box(s * (abs(sx(2.15)) - .03), (y0 + y1) / 2, 2.15, .04, y1 - y0, .42, GLASS, tilt_y=radians(-7) * -s)
            for q in (y0, y1):
                m.box(s * (abs(sx(2.15)) + .012), q, 2.15, .03, .05, .5, ARMOR2, tilt_y=radians(7) * s)
            for q in (1.93, 2.37):
                m.box(s * (abs(sx(q)) + .012), (y0 + y1) / 2, q, .03, y1 - y0 + .05, .05, ARMOR2)
            if y1 < .5:                                      # gun port
                m.disc(s * (W + .015), (y0 + y1) / 2, 1.62, .075, .05, ARMOR2, "x", 10)
                m.disc(s * (W + .03), (y0 + y1) / 2, 1.62, .035, .05, INK, "x", 8)
            y = y1
        side(y, wind, 1.75, TOP)
        m.box(s * (W + .015), (back + nose) / 2 - .45, 1.75, .04, wind - back, .05, ARMOR2)
        for q in (.66, 1.42):
            m.box(s * (W + .008), q, 1.42, .02, .025, 1.0, SEAL)
        m.box(s * (W + .03), .8, 1.5, .05, .18, .05, CHROME)
        m.cbox(s * (W + .12), -.02, .56, .34, 1.9, .07, SEAL, .02)  # running board and grab rails
        for q in (-.9, .4):
            m.box(s * (W + .02), q, .68, .16, .06, .2, SEAL)
        m.rod((s * (W + .1), -2.7, 1.86), (s * (W + .1), .5, 1.86), .022, INK, 6)
        for q in (-2.7, -1.2, .5):
            m.rod((s * W, q, 1.86), (s * (W + .1), q, 1.86), .018, INK, 5)
        m.cbox(s * (W + .2), 1.5, 2.02, .2, .1, .36, INK, .03)
        m.box(s * (W + .2), 1.445, 2.02, .15, .012, .3, RIM)
        m.rod((s * W, 1.44, 1.95), (s * (W + .2), 1.5, 1.95), .025, INK, 5)
        for y in ax:                                         # squared arches
            m.surface([[(s * (W - .1), y + q * cos(a), R + q * sin(a)), (s * (W + .13), y + q * cos(a), R + q * sin(a)),
                        (s * (W + .13), y + (q + .07) * cos(a), R + (q + .07) * sin(a)), (s * (W - .1), y + (q + .07) * cos(a), R + (q + .07) * sin(a))]
                       for a in (0, pi / 4, pi / 2, pi * 3 / 4, pi) for q in (R + .12,)], ARMOR2)
            well(m, s * (W - .12), y, R, R + .1, .26)
        # interior benches, seat backs and lockers
        m.cbox(s * .83, -1.35, F0 + .42, .46, 2.7, .1, "4c5a52", .03)
        m.box(s * .9, -1.35, F0 + .2, .34, 2.7, .38, GUN)
        for k in range(4):
            m.cbox(s * 1.03, -2.4 + k * .7, F0 + .78, .08, .56, .55, "4c5a52", .03)
            m.strand([(s * .97, -2.55 + k * .7, F0 + 1.0, .012), (s * .95, -2.4 + k * .7, F0 + .6, .012), (s * .97, -2.25 + k * .7, F0 + 1.0, .012)], AMB, 4)
        m.rod((s * .42, -2.7, TOP - .2), (s * .42, .3, TOP - .2), .02, CHROME, 6)
        m.box(s * .55, -1.2, TOP - .1, .08, 1.8, .03, "fff5da")
        m.cbox(s * .55, .98, F0 + .42, .5, .5, .14, INK, .04)  # cab seats
        m.box(s * .55, .98, F0 + .2, .34, .34, .34, GUN)
        m.cbox(s * .55, .72, F0 + .84, .48, .13, .76, INK, .04)
        m.cbox(s * .55, .72, F0 + 1.32, .26, .1, .2, INK, .03)
    m.box(0, (back + wind) / 2 - .02, TOP - .03, W * 2 - .24, wind - back - .04, .08, ARMOR)
    # windscreen frame
    m.box(0, wind, 1.5, W * 2 - .06, .08, .74, ARMOR)
    m.box(0, wind - .05, 2.64, W * 2 - .22, .1, .34, ARMOR)
    for x in (-1, 0, 1):
        m.box(x * (W - .1), wind - .02, 2.16, .1, .09, .7, ARMOR)
    for s in (-1, 1):
        m.box(s * (W - .1) / 2, wind - .02, 2.16, W - .18, .035, .66, GLASS)
    # hood and nose
    m.surface([[(-x, y, .6), (x, y, .6), (x, y, z - .12), (x * .86, y, z), (-x * .86, y, z), (-x, y, z - .12)] for y, x, z in ((wind - .02, W, 1.83), (nose - .3, W * .96, 1.68), (nose, W * .9, 1.5))], ARMOR)
    m.surface([[(-x, y, z) for y, z in ((wind + .15, zz + .16), (nose - .42, zz + .04), (nose - .42, zz - .1), (wind + .15, zz - .1))] for x, zz in ((-.42, 1.7), (.42, 1.7))], ARMOR2)
    for k in range(5):
        m.box(0, nose + .01, 1.02 + k * .09, 1.0, .05, .045, ARMOR2 if k % 2 else SEAL)
    for s in (-1, 1):
        m.cbox(s * .8, nose - .01, 1.2, .36, .1, .3, SEAL, .03)
        for k in (-1, 1):
            m.disc(s * .8 + k * .08, nose + .05, 1.2, .07, .03, HEADL, n=10)
        m.box(s * .8, nose + .04, 1.4, .3, .04, .05, AMB)
        m.box(s * .5, nose + .06, 1.56, .22, .04, .06, LRED if s < 0 else LBLUE)
    m.cbox(0, nose + .14, .72, 2.2, .3, .3, SEAL, .05)
    for s in (-1, 1):                                        # breaching ram on the bumper
        m.rod((s * .34, nose + .1, .84), (0, nose + .92, 1.1), .045, STEEL, 7)
        m.box(s * .74, nose + .31, .72, .12, .06, .12, AMB)
    m.rod((0, nose - .1, 1.1), (0, nose + .95, 1.1), .065, STEEL, 8)
    m.cbox(0, nose + .97, 1.1, .46, .07, .46, STEEL, .03)
    m.box(0, nose + 1.01, 1.1, .36, .015, .07, AMB)
    # dash and wheel (driver sits on the left, x < 0)
    m.cbox(0, wind - .17, F0 + .74, 2.0, .28, .26, INK, .04)
    m.box(.1, wind - .32, F0 + .8, .4, .02, .18, "7ff0ff")
    m.strand([(-.55 + .19 * cos(k * tau / 10), wind - .42 - .05 * sin(k * tau / 10), F0 + .8 + .17 * sin(k * tau / 10), .017) for k in range(11)], SEAL, 5)
    m.rod((-.55, wind - .42, F0 + .8), (-.55, wind - .2, F0 + .68), .022, SEAL, 5)
    for s in (-1, 1):                                        # cab bulkhead with a walk-through
        m.box(s * .78, cab - .1, (F0 + TOP) / 2, .68, .05, TOP - F0 - .06, ARMOR2)
    # roof: hatch ring, lights, rails
    m.lathe([(TOP - .02, .46, .46, -.9), (TOP + .16, .46, .46, -.9), (TOP + .16, .39, .39, -.9), (TOP + .05, .39, .39, -.9)], ARMOR2, 12)
    lightbar(m, 1.2, TOP + .06, 1.7)
    for s in (-1, 1):
        m.rod((s * .86, -2.8, TOP + .12), (s * .86, .5, TOP + .12), .025, INK, 6)
        for q in (-2.8, -1.2, .5):
            m.rod((s * .86, q, TOP), (s * .86, q, TOP + .12), .02, INK, 5)
        m.cbox(s * .8, .86, TOP + .1, .2, .16, .16, INK, .03)
        m.box(s * .8, .95, TOP + .1, .16, .015, .12, HEADL)
        m.box(s * .9, back - .03, TOP - .14, .22, .05, .08, LRED if s < 0 else LBLUE)
        m.box(s * 1.0, back - .02, 1.02, .16, .06, .26, TAILL)
    m.rod((.95, -2.6, TOP), (.95, -2.75, TOP + 1.1), .012, INK, 4)
    # rear frame and step
    for s in (-1, 1):
        m.box(s * 1.03, back, (F0 + TOP) / 2 - .06, .22, .09, TOP - F0 + .04, ARMOR)
    m.box(0, back, TOP - .13, 1.9, .09, .22, ARMOR)
    m.cbox(0, back - .2, .5, 1.7, .36, .07, SEAL, .02)
    for s in (-1, 1):
        m.box(s * .6, back - .1, .66, .08, .2, .3, SEAL)
    for s, f in ((-1, "-x"), (1, "+x")):
        t.text("SWAT", s * (W + .02), -.28, 1.26, .46, IVORY, f, 1.4, .02)
        t.text("AVALON POLICE", s * (W + .02), -.28, .93, .15, GOLD, f, 1.3, .02)
    t.text("POLICE", 0, nose + .01, 1.63, .0001 + .12, IVORY, "+y", .7, .02)
    t.text("SWAT 1", 0, -2.05, TOP + .02, .5, IVORY, "+z", 1.4, .02)
    body = p.done()
    for s, n in ((-1, "L"), (1, "R")):                       # rear doors hinge at the outer edge
        q = Piece("PV_Swat_Truck_Door_" + n, coll)
        h = TOP - F0 - .3
        q.m.box(-s * .455, 0, h / 2 + .02, .9, .08, h, ARMOR)
        q.m.box(-s * .455, -.045, h - .42, .46, .03, .4, ARMOR2)
        q.m.box(-s * .455, -.055, h - .42, .38, .03, .32, GLASS)
        q.m.box(-s * .455, .045, h - .42, .38, .03, .32, GLASS)
        q.m.box(-s * .8, -.07, h * .45, .05, .06, .4, CHROME)
        q.m.box(-s * .455, .05, .5, .7, .04, .6, ARMOR2)
        q.t.text("SW" if s < 0 else "AT", -s * .47, -.05, h * .36, .42, IVORY, "-y", .66, .02)
        ob = q.done()
        ob.parent, ob.location = body, (s * .92, back, F0)
    q = Builder()
    q.disc(0, .41, .03, .43, .06, ARMOR2, "z", 12)
    q.rod((-.1, .41, .08), (.1, .41, .08), .02, CHROME, 5)
    ob = q.build_mesh("PV_Swat_Truck_Hatch", coll)
    ob.parent, ob.location = body, (0, -1.31, TOP + .17)
    for k, y in enumerate(ax):
        for s, n in ((-1, "L"), (1, "R")):
            wheel(f"PV_Swat_Truck_Wheel_{'RF'[k]}{n}", coll, body, (s * (W - .06), y, R), R, .34, True)
    SPECS["PV_Swat_Truck"] = dict(length=6.4, half_track=W - .06, wheel_radius=R, axles=[2.12, -1.75], top_speed=26, roof_height=TOP, colour=ARMOR,
                                  seats=10, floor_height=F0, rear_doors=["PV_Swat_Truck_Door_L", "PV_Swat_Truck_Door_R"])
    return body


def command_truck(coll):
    """Mobile command post with a pop-out awning, dish and mast."""
    p = Piece("PV_Command_Truck", coll)
    m, t = p.m, p.t
    col, W = "24385f", 1.22
    m.box(0, -.2, .62, .9, 8.4, .2, SEAL)
    m.cbox(0, -1.2, 2.1, W * 2, 6.2, 2.7, IVORY, .1)
    m.box(0, -1.2, 1.2, W * 2 + .02, 6.1, .66, col)
    m.box(0, -1.2, 1.57, W * 2 + .03, 6.1, .05, GOLD)
    m.surface([[(-x, y, .62), (x, y, .62), (x, y, z - .1), (x * .9, y, z), (-x * .9, y, z), (-x, y, z - .1)] for y, x, z in ((1.95, 1.1, 2.5), (2.75, 1.1, 2.5), (3.15, 1.1, 1.62), (3.95, 1.06, 1.5), (4.1, .98, 1.4))], col)
    m.surface([[(-x, y, z) for x in (-.96, .96) for y, z in ()] or [(-.96, y, z), (.96, y, z), (.96, y + .03, z + .01), (-.96, y + .03, z + .01)] for y, z in ((2.78, 2.46), (3.13, 1.7))], GLASS)
    for s in (-1, 1):
        m.box(s * 1.09, 2.45, 2.06, .05, .68, .56, GLASS)
        m.box(s * 1.105, 2.44, 1.3, .012, .86, 1.1, (col))
        m.box(s * 1.11, 2.18, 1.6, .04, .16, .04, CHROME)
        m.cbox(s * 1.3, 2.86, 2.05, .18, .1, .4, INK, .03)
        m.rod((s * 1.05, 2.8, 2.0), (s * 1.3, 2.86, 2.0), .022, INK, 5)
        for y in (-3.1, 3.2):
            well(m, s * (W - .13), y, .5, .62, .3)
        m.cbox(s * .76, 4.08, 1.12, .34, .1, .22, SEAL, .03)
        m.box(s * .76, 4.14, 1.12, .28, .03, .14, HEADL)
        m.box(s * .9, -4.32, 1.0, .2, .05, .3, TAILL)
        m.box(s * .9, -4.32, 3.2, .3, .05, .1, LRED if s < 0 else LBLUE)
    for k in range(4):
        m.box(0, 4.11, 1.0 + k * .1, .9, .04, .035, CHROME)
    m.cbox(0, 4.12, .66, 2.2, .2, .26, SEAL, .05)
    m.cbox(0, -4.35, .62, 2.3, .16, .2, SEAL, .04)
    lightbar(m, 2.4, 2.55, 1.7)
    # right side: door, steps, window, awning on poles
    m.box(W + .01, .9, 1.95, .04, .86, 2.0, "dfe3e6")
    m.box(W + .035, .9, 2.45, .03, .5, .5, GLASS)
    m.box(W + .05, .6, 1.9, .05, .06, .2, CHROME)
    for k in range(3):
        m.box(W + .2 + k * .24, .9, .74 - k * .24, .28, .84, .05, STEEL)
    for y in (-.6, -2.0, -3.4):
        m.box(W + .015, y, 2.4, .04, .95, .62, SEAL)
        m.box(W + .03, y, 2.4, .03, .85, .52, "7ff0ff" if y == -2.0 else GLASS)
        m.box(-W - .015, y, 2.4, .04, .95, .62, SEAL)
        m.box(-W - .03, y, 2.4, .03, .85, .52, GLASS)
    m.surface([[(W, y, 3.3), (W + 2.1, y, 2.85), (W + 2.1, y, 2.6), (W + 2.07, y, 2.6), (W + 2.07, y, 2.81), (W, y, 3.25)] for y in (-4.0, 1.5)], col)
    for y in (-3.9, 1.4):
        m.rod((W + 2.05, y, 0), (W + 2.05, y, 2.85), .03, CHROME, 6)
    m.cbox(0, -3.4, 3.55, 1.4, .9, .22, "dfe3e6", .06)
    m.rod((0, -1.2, 3.4), (0, -1.2, 3.8), .06, STEEL, 8)
    m.surface([[(r * cos(k * tau / 14), -1.2 + r * sin(k * tau / 14) * .8 + (z * .6), 3.9 + z * .8 - r * sin(k * tau / 14) * .6) for k in range(14)] for z, r in ((0, .06), (.08, .34), (.24, .6), (.27, .6), (.1, .3), (.04, .04))], "dfe3e6")
    for k in range(4):
        m.rod((-.8, .9, 3.4 + k * .7), (-.8, .9, 4.15 + k * .7), .07 - k * .014, STEEL, 7)
    m.box(-.8, .9, 6.2, .5, .05, .05, INK)
    m.cbox(-.8, .9, 6.3, .16, .16, .18, INK, .03)
    for s, f in ((-1, "-x"), (1, "+x")):
        t.text("MOBILE COMMAND", s * (W + .03), -1.75 if s > 0 else -1.2, 1.2, .42, IVORY, f, 4.1 if s > 0 else 5.2, .02)
        t.text("AVALON POLICE", s * (W + .03), -2.0 if s > 0 else -1.2, 3.02, .24, col, f, 2.6, .02)
    shield(t, (-W - .02, 1.3, 2.4), .8, "-x")
    t.text("COMMAND 1", 0, -4.315, 2.4, .3, col, "-y", 1.7, .02)
    body = p.done()
    for y, tag in ((-3.1, "R"), (3.2, "F")):
        for s, n in ((-1, "L"), (1, "R")):
            wheel(f"PV_Command_Truck_Wheel_{tag}{n}", coll, body, (s * (W - .12), y, .5), .5, .32, True)
    SPECS["PV_Command_Truck"] = dict(length=8.5, half_track=1.1, wheel_radius=.5, axles=[3.2, -3.1], top_speed=24, roof_height=3.45, colour=IVORY)
    return body


def robot(coll):
    """Bomb disposal robot; the arm is three nested parts that turn about X."""
    m = Builder()

    def part(name, parent, at):
        ob = m.build_mesh("PV_Bomb_Robot" + name, coll)
        ob.parent, ob.location = parent, at
        return ob
    for s in (-1, 1):
        n = 20
        m.surface([[(x, .36 * max(-1, min(1, 1.35 * cos(k * tau / n))) + .12 * cos(k * tau / n), .17 + .155 * sin(k * tau / n)) for k in range(n)] for x in (s * .22, s * .38)], TIRE)
        for y in (-.32, 0, .32):
            m.disc(s * .385, y, .17, .085, .02, STEEL, "x", 10)
        m.rod((s * .25, .4, .17), (s * .25, .72, .34), .05, TIRE, 6)
    m.cbox(0, 0, .28, .46, .8, .2, OLIVE, .04)
    m.box(0, -.41, .28, .3, .02, .1, AMB)
    m.rod((.14, -.3, .36), (.14, -.34, .95), .008, INK, 4)
    for s in (-1, 1):
        m.disc(s * .14, .41, .3, .04, .03, HEADL, n=8)
    m.lathe([(.37, .14, .14), (.43, .12, .12)], GUN, 12)
    body = part("", None, (0, 0, 0))
    m.disc(0, 0, 0, .07, .2, GUN, "x", 10)
    m.rod((0, 0, 0), (0, -.2, .5), .04, OLIVE, 7)
    low = part("_ArmLower", body, (0, 0, .46))
    m.disc(0, 0, 0, .06, .18, GUN, "x", 10)
    m.rod((0, 0, 0), (0, .52, .12), .035, OLIVE, 7)
    m.cbox(0, .1, .14, .14, .16, .1, INK, .02)
    m.disc(0, .185, .14, .035, .02, "7ff0ff", n=8)
    up = part("_ArmUpper", low, (0, -.2, .5))
    m.disc(0, 0, 0, .05, .14, GUN, "x", 10)
    for s in (-1, 1):
        m.strand([(s * .02, .03, 0, .016), (s * .08, .12, 0, .016), (s * .03, .24, 0, .012)], STEEL, 5)
    part("_Claw", up, (0, .52, .12))
    return body


def main():
    coll = fresh("PoliceForce_Vehicles")
    sedan = dict(L=4.75, w=.99, r=.36, axles=[-1.42, 1.45], belt=1.02, roof=1.5, cabin=(-1.5, -.82, .42, 1.06), nose=.82, tail=.92)
    suv = dict(L=4.95, w=1.04, r=.42, axles=[-1.48, 1.5], belt=1.2, roof=1.88, cabin=(-2.2, -2.02, .42, 1.06), nose=1.02, tail=1.14, suv=True)
    rows = [[
        car(coll, "PV_State_Cruiser", **sedan, col=FOREST, lower=SAND_, roofcol=SAND_, words="STATE POLICE", ink=FOREST, unit="S-12", stripe=GOLD, bar=-.2, speed=52, hood_stripe=SAND_),
        car(coll, "PV_State_Pursuit", L=4.7, w=.99, r=.36, axles=[-1.4, 1.42], belt=.96, roof=1.38, cabin=(-1.62, -.6, .2, .95), nose=.78, tail=.94, col=SAND_, lower=FOREST, roofcol=FOREST, words="STATE POLICE", ink=GOLD, unit="S-40", stripe=GOLD, hidden=True, speed=64, push=False, hood_stripe=FOREST),
        car(coll, "PV_State_SUV", **suv, col=FOREST, lower=SAND_, roofcol=SAND_, words="STATE POLICE", ink=FOREST, unit="S-7", stripe=GOLD, bar=0, speed=46, hood_stripe=SAND_),
    ], [
        car(coll, "PV_FBI_Sedan", **sedan, col="1d222c", hidden=True, push=False, speed=50),
        car(coll, "PV_FBI_SUV", **suv, col="1d222c", hidden=True, push=False, speed=46),
        car(coll, "PV_Det_Sedan", **sedan, col="6b3438", hidden=True, push=False, speed=48),
        car(coll, "PV_K9_SUV", **suv, col="f3eee2", lower="24385f", words="K9 UNIT", ink=GOLD, unit="K-9", stripe="24385f", bar=0, speed=46),
    ], [swat_truck(coll), command_truck(coll), robot(coll)]]
    tops = [o for r in rows for o in r]
    report(tops)
    (HERE / "PoliceForce_Vehicles.specs.json").write_text(json.dumps(SPECS, indent=1))
    for r, row in enumerate(rows):
        for k, o in enumerate(row):
            o.location = (((len(row) - 1) / 2 - k) * 6.5, -r * 11, 0)
    export("PoliceForce_Vehicles")
    for o in tops:
        paint(family(o), tag=o.name)
        o.location = (0, 0, 0)
    for mat in bpy.data.materials:
        es = mat.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
        if es.default_value > 1:
            es.default_value = .7
    save("PoliceForce_Vehicles")
    stage(sun=(-48, 0, 25))
    floor()
    for row in rows:
        for o in row:
            o.rotation_euler.z = radians(-38)
    gallery("vehicles", rows, gap=.6, eye=(0, 46, 16), z=1.1, lens=55, spacing=40, size=(1800, 800))
    # the SWAT truck from behind with the doors open
    for o in tops:
        for k in family(o):
            k.hide_render = o.name != "PV_Swat_Truck"
    o = rows[2][0]
    o.location, o.rotation_euler = (0, 0, 0), (0, 0, 0)
    bpy.data.objects["PV_Swat_Truck_Door_L"].rotation_euler.z = radians(-115)
    bpy.data.objects["PV_Swat_Truck_Door_R"].rotation_euler.z = radians(115)
    bpy.data.objects["PV_Swat_Truck_Hatch"].rotation_euler.x = radians(70)
    bpy.data.objects["Sun"].rotation_euler = (radians(52), 0, radians(-20))
    shoot("swat_truck_open.png", (-3.6, -9.5, 3.2), (0, -1.6, 1.5), 42, (1500, 900))
    shoot("swat_truck_inside.png", (0, -2.9, 2.25), (0, 1.5, 1.75), 18, (1500, 900))


if __name__ == "__main__":
    main()
