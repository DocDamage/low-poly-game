"""Eight original creatures held in isolation tanks, plus the lab kit around them.

The mood is a hushed secret vault. Every creature and tank here is an original design.
1 unit = 1 m, +Y is the front, Z = 0 is the floor. Each tank is one family:
  Tank_<id>            base, cage, lid and hoses
  Tank_<id>_Glass      outer pane        Tank_<id>_Liquid  coloured fluid inside it
  Tank_<id>_Lettering  label text        Tank_<id>_Bubbles still bubbles for previews
  Alien_<id>           the creature, pivot at its middle; <id>_Limb_* sway, <id>_Lid_* cover the eyes
Run: blender --background --factory-startup --python-exit-code 1 --python tools/blender/AlienTanks/build_alien_tanks.py
"""
import json
import sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "Avalon1928"))
import avalon1928_kit as kit
from avalon1928_kit import *
HERE = kit.HERE = Path(__file__).resolve().parent

FRAME, FRAME2, PIPE, PANEL, PALE = "3c4654", "56626f", "8c7a55", "20303a", "c9cdc8"
CYAN, AMBR, REDL, GRN, WHITE = "7ff0ff", "ffb347", "ff5a4a", "7dff9a", "f4fbff"
GLOWS = {"teal": "5ff5d8", "gold": "ffd257", "pink": "ff8fd0", "lime": "c6ff5e", "violet": "b79bff"}
kit.EMISSIVE = (CYAN, AMBR, REDL, GRN, WHITE, *GLOWS.values())
INFO = {}


class Creature:
    """Collects a body, swaying limbs and eyelids under one pivot."""
    def __init__(self, tag, coll):
        self.tag, self.coll, self.m, self.parts, self.lids = tag, coll, Builder(), [], []

    def limb(self, at, build, name=None, parent=None):
        """build(m) draws the limb from its own root at the origin."""
        m = Builder()
        build(m)
        ob = m.build_mesh(f"{self.tag}_Limb_{name or len(self.parts)}", self.coll)
        ob.location = at
        self.parts.append((ob, parent))
        return ob

    def eye(self, x, y, z, r, iris, skin, aim=(0, 1, 0), slit=False):
        """Glossy eye with a lid that can be hidden."""
        d = Vector(aim).normalized()
        c = Vector((x, y, z))
        self.m.ball(x, y, z, r, "141a22", 10, 7)
        p = c + d * r * .55
        self.m.ball(*p, r * .62, iris, 9, 6)
        q = c + d * r * .98
        self.m.oval(*q, r * (.12 if slit else .26), r * .26, r * (.42 if slit else .26), "141a22", n=8)
        g = c + (d + Vector((-.3 + .2 * d.x, 0, .38))).normalized() * r * .98
        self.m.ball(*g, r * .16, "ffffff", 6, 4)
        lid = Builder()
        lid.ball(0, 0, 0, r * 1.2, skin, 10, 7)
        s = d * r * 1.2
        lid.strand([(-r * .8 + s.x * .6, s.y * .62, -r * .1, r * .07), (s.x, s.y, -r * .28, r * .07), (r * .8 + s.x * .6, s.y * .62, -r * .1, r * .07)], (skin, .6), 4)
        ob = lid.build_mesh(f"{self.tag}_Lid_{len(self.lids)}", self.coll)
        ob.location = c
        self.lids.append(ob)

    def done(self):
        body = self.m.build_mesh("Alien_" + self.tag, self.coll)
        for ob, parent in self.parts:
            ob.parent = parent or body
        for ob in self.lids:
            ob.parent = body
        return body


def taper(m, pts, r0, r1, c, n=6, tip=None):
    k = len(pts) - 1
    m.strand([(*p, r0 + (r1 - r0) * i / k) for i, p in enumerate(pts)], c, n)
    if tip:
        m.ball(*pts[-1], tip[0], tip[1], 7, 5)


# ---------------------------------------------------------------- creatures, about 1.9 m tall around their middle
def lantern(c):
    """Deep-dark drifter: a bell hood, a quiet face and one glowing lure."""
    a = Creature("Lantern", c); m = a.m
    S, S2, G = "5a6fa8", "7f95c9", GLOWS["teal"]
    m.lathe([(.18, .42, .4), (.3, .5, .47), (.52, .46, .43), (.74, .3, .28), (.86, .12, .11)], S, 14)
    for k in range(10):
        t = k * tau / 10
        m.oval(.48 * cos(t), .45 * sin(t), .27, .05, .05, .04, G, n=7, m=4)
    m.lathe([(-.5, .07, .07), (-.2, .16, .14), (.1, .24, .21), (.24, .3, .27)], S2, 12)
    for s in (-1, 1):
        a.eye(s * .12, .17, .08, .075, G, S2, (s * .3, 1, 0))
    m.strand([(-.05, .2, -.06, .012), (0, .205, -.075, .012), (.05, .2, -.06, .012)], (S, .6), 4)
    a.limb((0, .1, .84), lambda q: taper(q, [(0, 0, 0), (0, .12, .16), (0, .3, .18), (0, .42, .02)], .035, .015, S, tip=(.075, G)), "Lure")
    for k in range(6):
        t = k * tau / 6 + .3
        d = Vector((cos(t), sin(t), 0))
        a.limb((.12 * d.x, .11 * d.y, -.42), lambda q, d=d, k=k: taper(q, [(0, 0, 0), (d.x * .16, d.y * .16, -.2), (d.x * .1, d.y * .1, -.45), (d.x * .2, d.y * .2, -.62 - .08 * (k % 2))], .045, .012, S2 if k % 2 else S, tip=(.028, G)))
    return a.done()


def mantle(c):
    """Cloaked glider: wide folded fins and a striped, curious face."""
    a = Creature("Mantle", c); m = a.m
    S, S2, G = "9a4f6f", "d98a86", GLOWS["pink"]
    m.lathe([(-.72, .05, .05), (-.4, .17, .13), (.05, .27, .2), (.35, .24, .19), (.58, .3, .23), (.74, .22, .18), (.82, .08, .07)], S, 12)
    m.oval(0, .1, .0, .18, .13, .34, S2, n=10, m=6)
    for k in range(4):
        m.box(0, .225 - .012 * k, .18 - k * .13, .2 - .02 * k, .03, .035, G)
    for s in (-1, 1):
        a.eye(s * .2, .15, .6, .085, "ffd257", S, (s * .7, 1, 0), True)

        def fin(q, s=s):
            rows = []
            for y in (-.02, .02):
                rows.append([(0, y, .28), (s * .28, y + .05, .42), (s * .5, y + .16, .2), (s * .56, y + .26, -.2), (s * .42, y + .22, -.62), (s * .3, y + .12, -.45), (s * .2, y + .08, -.72), (s * .1, y + .03, -.48), (0, y, -.4)])
            q.surface(rows, S)
            for p in ((.28, .42, .05), (.5, .2, .16), (.56, -.2, .26), (.42, -.62, .22)):
                taper(q, [(0, 0, 0), (s * p[0] * .6, p[2] * .6 + .02, p[1] * .65), (s * p[0] * .98, p[2] + .02, p[1] * .97)], .025, .012, S2, 5)
            q.oval(s * .36, .2, .05, .07, .03, .09, G, n=8)
        a.limb((s * .22, 0, .12), fin)
        a.limb((s * .12, .06, .78), lambda q, s=s: taper(q, [(0, 0, 0), (s * .1, .04, .16), (s * .22, .02, .2)], .035, .012, S2, tip=(.03, G)))
    a.limb((0, 0, -.68), lambda q: taper(q, [(0, 0, 0), (.06, 0, -.16), (-.05, .05, -.3), (.06, .1, -.4)], .05, .01, S2))
    return a.done()


def burrower(c):
    """Armoured digger curled up asleep: overlapping plates, paddle hands."""
    a = Creature("Burrower", c); m = a.m
    S, S2, B, G = "7c6a4a", "a08a5c", "d8c398", AMBR
    path = [(.72 * cos(radians(t)) * .62 - .02, .62 * sin(radians(t))) for t in range(120, -121, -30)]
    for k, (y, z) in enumerate(path):                        # plates along the curl of the back
        r = .3 + .13 * sin(pi * (k + 1) / 10)
        ny, nz = y, z
        m.oval(0, -y * .9, z, r, .2, .2, S if k % 2 else S2, n=10, m=5, tilt_x=-radians(120 - 30 * k) * 0)
        m.cone(0, -y * 1.28 if k not in (0, 8) else -y * .9, z * 1.2, .07, .01, .14, B, n=5, tilt_x=radians(60 if z < .3 else 20))
    m.oval(0, .08, 0, .28, .27, .46, B, n=10, m=7)
    m.oval(0, .3, .5, .24, .23, .2, S2, n=10, m=6)           # tucked head
    m.cone(0, .46, .44, .1, .03, .18, B, n=7, tilt_x=radians(-100))
    for s in (-1, 1):
        a.eye(s * .13, .46, .56, .05, G, S2, (s * .35, 1, .1))
        m.oval(s * .2, .26, .64, .05, .04, .09, S, n=7)

        def arm(q, s=s):
            taper(q, [(0, 0, 0), (s * .12, .14, -.08), (s * .02, .3, -.12)], .08, .06, S2, 7)
            q.oval(s * -.02, .34, -.14, .11, .05, .09, S, n=8)
            for j in (-1, 0, 1):
                q.cone(-s * .02 + j * .06, .36, -.17, .028, .005, .15, B, n=5, tilt_x=radians(-110))
        a.limb((s * .27, .12, .18), arm)
        a.limb((s * .24, .1, -.34), lambda q, s=s: (taper(q, [(0, 0, 0), (s * .1, .18, .04), (s * .04, .3, -.1)], .1, .06, S2, 7), q.oval(s * .03, .33, -.13, .09, .12, .05, S, n=8)))
    for k in range(3):
        m.ball(0, .345 - .02 * k, .12 - k * .14, .035, G, 7, 4)
    return a.done()


def reed(c):
    """Marsh strider: three stilt legs and a ring of small eyes."""
    a = Creature("Reed", c); m = a.m
    S, S2, G = "6f8f4e", "b7c777", GLOWS["lime"]
    m.lathe([(-.12, .06, .06), (0, .13, .13), (.12, .1, .1), (.3, .055, .055), (.52, .06, .06), (.6, .2, .2), (.7, .27, .27), (.8, .22, .22), (.88, .06, .06)], S, 12)
    for k in range(5):
        t = pi / 2 + (k - 2) * .5
        a.eye(.25 * cos(t), .25 * sin(t), .7, .048, G, S, (cos(t), sin(t), 0))
    for k in range(5):
        t = k * tau / 5
        a.limb((.1 * cos(t), .1 * sin(t), .84), lambda q, t=t, k=k: taper(q, [(0, 0, 0), (.06 * cos(t), .06 * sin(t), .14), (.16 * cos(t), .16 * sin(t), .24 + .05 * (k % 2))], .022, .008, S2, 5, (.024, G)))
    for k in range(3):
        t = pi / 2 + k * tau / 3 + pi / 3
        d = Vector((cos(t), sin(t), 0))

        def leg(q, d=d):
            taper(q, [(0, 0, 0), tuple(d * .34 + Vector((0, 0, .14)))], .05, .035, S, 6)
            q.ball(*(d * .34 + Vector((0, 0, .14))), .052, S2, 8, 5)
            taper(q, [tuple(d * .34 + Vector((0, 0, .14))), tuple(d * .4 + Vector((0, 0, -.4))), tuple(d * .3 + Vector((0, 0, -.92)))], .034, .016, S, 6)
            for j in (-.5, 0, .5):
                e = Vector((cos(t + j), sin(t + j), 0))
                taper(q, [tuple(d * .3 + Vector((0, 0, -.9))), tuple(d * .3 + e * .13 + Vector((0, 0, -.95)))], .014, .006, S2, 5)
        a.limb((.08 * d.x, .08 * d.y, 0), leg)
    for k in range(4):
        m.lathe([(.3 + k * .055, .07, .07), (.315 + k * .055, .078, .078), (.33 + k * .055, .07, .07)], S2, 10)
    return a.done()


def choir(c):
    """Three minds, one body: small masks on swaying necks over a seed-pod trunk."""
    a = Creature("Choir", c); m = a.m
    S, S2, G = "4c6f7c", "e3d3b8", GLOWS["violet"]
    m.lathe([(-.62, .1, .1), (-.5, .26, .24), (-.15, .34, .31), (.12, .25, .23), (.24, .12, .11)], S, 12)
    for k in range(6):
        t = k * tau / 6 + .26
        m.strand([(.2 * cos(t), .18 * sin(t), -.56, .02), (.35 * cos(t), .32 * sin(t), -.18, .028), (.2 * cos(t), .18 * sin(t), .16, .02)], (S, .8), 5)
        m.oval(.33 * cos(t + .5), .3 * sin(t + .5), -.2, .04, .04, .08, G, n=7)
    body_eyes = []
    for k, (x, y, h) in enumerate(((-.3, .06, .42), (.02, .12, .66), (.31, .04, .36))):
        def neck(q, x=x, y=y, h=h):
            taper(q, [(0, 0, 0), (x * .5, y * .3, h * .45), (x, y, h)], .075, .05, S, 7)
            q.oval(x, y + .02, h + .1, .13, .11, .17, S, n=10, m=6)
            q.oval(x, y + .09, h + .09, .1, .06, .14, S2, n=10, m=6)
            for s in (-1, 1):                                # closed crescents: this one listens
                q.strand([(x + s * .07, y + .13, h + .12, .011), (x + s * .042, y + .152, h + .1, .011), (x + s * .015, y + .152, h + .12, .011)], "2a3140", 4)
            q.oval(x, y + .15, h + .02, .018, .01, .024, "2a3140", n=7)
            q.oval(x, y + .14, h + .2, .025, .014, .025, G, n=7)
            for s in (-1, 1):
                taper(q, [(x + s * .09, y, h + .2), (x + s * .16, y - .02, h + .3), (x + s * .13, y - .02, h + .38)], .022, .006, S2, 5)
        a.limb((x * .3, y * .3, .16), neck, f"Neck{k}")
    for k in range(5):
        t = k * tau / 5 + .9
        a.limb((.12 * cos(t), .12 * sin(t), -.56), lambda q, t=t: taper(q, [(0, 0, 0), (.16 * cos(t), .16 * sin(t), -.14), (.24 * cos(t), .24 * sin(t), -.3), (.16 * cos(t), .16 * sin(t), -.4)], .05, .012, S, 6))
    return a.done()


def moth(c):
    """Dust-winged watcher with feather antennae, wings wrapped like a shawl."""
    a = Creature("Moth", c); m = a.m
    S, S2, W1, W2, G = "8f8577", "d9cbb2", "a4643f", "5a3f3a", GLOWS["gold"]
    m.lathe([(-.7, .05, .05), (-.5, .15, .14), (-.15, .2, .18), (.1, .18, .16), (.3, .23, .2), (.42, .16, .14)], S, 12)
    for k in range(5):
        m.lathe([(-.55 + k * .12, .16 + .02 * min(k, 2), .15 + .02 * min(k, 2)), (-.5 + k * .12, .185 + .02 * min(k, 2), .17 + .02 * min(k, 2)), (-.46 + k * .12, .16 + .02 * min(k, 2), .15 + .02 * min(k, 2))], S2, 12)
    for k in range(12):                                      # ruff
        t = k * tau / 12
        m.oval(.2 * cos(t), .18 * sin(t), .38, .07, .07, .09, S2 if k % 2 else "f0e6d0", n=7, m=4)
    m.oval(0, .03, .58, .19, .17, .18, S, n=12, m=7)
    for s in (-1, 1):
        a.eye(s * .1, .14, .6, .085, G, S, (s * .55, 1, .05))

        def antenna(q, s=s):
            pts = [(0, 0, 0), (s * .08, .04, .14), (s * .2, .06, .26), (s * .34, .05, .3)]
            taper(q, pts, .018, .008, S2, 5)
            for j in range(1, 7):
                p = Vector(pts[1]).lerp(Vector(pts[3]), j / 6)
                q.strand([(p.x, p.y, p.z, .008), (p.x + s * .04, p.y, p.z + .09, .004)], S2, 4)
                q.strand([(p.x, p.y, p.z, .008), (p.x + s * .05, p.y, p.z - .07, .004)], S2, 4)
        a.limb((s * .08, .06, .72), antenna)

        def wing(q, s=s):
            outer = [(0, 0, .12), (s * .2, .02, .22), (s * .4, .1, .05), (s * .46, .18, -.35), (s * .36, .24, -.8), (s * .2, .22, -.95), (s * .1, .16, -.7), (s * .02, .04, -.3)]
            q.surface([[(x, y + d, z) for x, y, z in outer] for d in (-.015, .015)], W1)
            for x, y, z, r in ((.3, .13, -.14, .1), (.3, .21, -.58, .085)):
                for rr, cc, d in ((r, W2, .03), (r * .68, G, .045), (r * .34, W2, .06)):
                    q.oval(s * x, y + d, z, rr, .02, rr, cc, n=9, m=4)
            q.strand([(x, y + .01, z, .016) for x, y, z in outer[1:6]], W2, 5)
        a.limb((s * .15, .02, .22), wing)
        a.limb((s * .12, .14, .14), lambda q, s=s: taper(q, [(0, 0, 0), (s * .05, .12, -.1), (-s * .05, .18, .0)], .03, .012, S, 5))
        a.limb((s * .1, .12, -.08), lambda q, s=s: taper(q, [(0, 0, 0), (s * .07, .11, -.12), (-s * .03, .17, -.06)], .028, .012, S, 5))
    return a.done()


def reefback(c):
    """Gentle heavyweight: stone hide with a coral garden growing on its shoulders."""
    a = Creature("Reefback", c); m = a.m
    S, S2, R1, R2, G = "5f6c74", "8a979b", "e0705a", "e8b062", GLOWS["teal"]
    m.cbox(0, 0, .08, .66, .46, .66, S, .16)
    m.cbox(0, .1, -.06, .46, .34, .42, S2, .12)
    m.cbox(0, 0, -.34, .48, .38, .3, S, .1)
    m.cbox(0, .16, .48, .36, .34, .3, S2, .1)                # low-set head
    m.cbox(0, .3, .4, .3, .12, .1, S, .04)
    for s in (-1, 1):
        a.eye(s * .11, .31, .54, .05, G, S2, (s * .2, 1, 0))
        for k, (x, y, z, h, cc) in enumerate(((.22, -.06, .4, .34, R1), (.34, .02, .34, .24, R2), (.12, -.14, .42, .42, R2), (.3, -.16, .34, .28, R1))):
            m.strand([(s * x, y, z, .045), (s * (x + .03), y, z + h * .55, .035), (s * (x + .1), y - .02, z + h, .02)], cc, 6)
            m.strand([(s * (x + .02), y, z + h * .45, .03), (s * (x - .05), y + .03, z + h * .85, .018)], cc, 5)
            m.ball(s * (x + .1), y - .02, z + h, .035, cc, 6, 4)
        m.oval(s * .2, .18, .4, .05, .05, .05, G, n=7)

        def arm(q, s=s):
            q.cbox(s * .06, 0, -.16, .2, .22, .38, S, .06)
            q.cbox(s * .08, .06, -.48, .24, .26, .34, S2, .07)
            q.cbox(s * .08, .1, -.7, .26, .3, .16, S, .05)
            for j in range(3):
                q.oval(s * .08 + (j - 1) * .08, .2, -.76, .04, .06, .06, S2, n=7)
            q.strand([(s * .18, -.04, -.1, .03), (s * .28, -.04, .06, .015)], R1, 5)
        a.limb((s * .36, 0, .26), arm)

        def leg(q, s=s):
            q.cbox(0, .02, -.14, .22, .26, .32, S, .06)
            q.cbox(0, .06, -.36, .26, .36, .16, S2, .05)
        a.limb((s * .16, .02, -.42), leg)
    m.strand([(-.3, -.22, .2, .03), (-.1, -.28, .05, .03), (.12, -.25, .22, .03)], R2, 5)
    return a.done()


def hatchling(c):
    """The little one: round, big-eyed and the only one wide awake."""
    a = Creature("Hatchling", c); m = a.m
    S, S2, G = "79b08c", "e7e2b4", GLOWS["gold"]
    m.oval(0, 0, .16, .3, .26, .27, S, n=14, m=8)
    m.oval(0, .02, -.2, .17, .15, .2, S, n=12, m=7)
    m.oval(0, .1, -.2, .11, .09, .15, S2, n=10, m=6)
    for s in (-1, 1):
        a.eye(s * .13, .18, .16, .1, G, S, (s * .35, 1, 0))
        m.oval(s * .2, .18, .04, .035, .015, .02, "e89a86", n=7, m=4)
        a.limb((s * .13, 0, -.12), lambda q, s=s: taper(q, [(0, 0, 0), (s * .12, .08, .0), (s * .17, .17, .1)], .045, .03, S, 6, (.045, S2)))
        a.limb((s * .08, .02, -.36), lambda q, s=s: (taper(q, [(0, 0, 0), (s * .03, .02, -.1)], .055, .045, S, 6), q.oval(s * .03, .05, -.13, .055, .08, .035, S2, n=8)))
        a.limb((s * .22, -.02, .3), lambda q, s=s: (q.oval(s * .1, 0, .06, .13, .03, .07, S, tilt_y=.5 * s, n=9), q.oval(s * .1, .02, .06, .09, .02, .045, S2, tilt_y=.5 * s, n=9)))
    m.strand([(-.04, .245, .02, .01), (0, .25, .005, .01), (.04, .245, .02, .01)], (S, .5), 4)
    a.limb((0, 0, .4), lambda q: taper(q, [(0, 0, 0), (.02, .03, .12), (.07, .06, .16)], .03, .012, S, 5, (.04, G)), "Sprout")
    a.limb((0, -.12, -.3), lambda q: taper(q, [(0, 0, 0), (0, -.14, -.06), (.06, -.22, .06)], .06, .02, S, 6))
    return a.done()


# ---------------------------------------------------------------- tanks
def ring(r, n=12, turn=0.0):
    return [(r * cos(k * tau / n + turn), r * sin(k * tau / n + turn)) for k in range(n)]


def hoses(m, z, spots, top):
    for k, (x, y, dx, dy) in enumerate(spots):
        m.strand([(x, y, z, .06), (x + dx * .3, y + dy * .3, z + .28, .06), (x + dx, y + dy, z + .1, .06), (x + dx * 1.15, y + dy * 1.15, top, .06)], (PIPE, INK, FRAME2)[k % 3], 7)
        m.disc(x, y, z, .09, .06, PALE, "z", 8)


def console(m, t, y, z, label, number, lights):
    """Sloped readout on the front of a base."""
    m.surface([[(x, y - .02, z - .22), (x, y + .2, z - .2), (x, y + .2, z - .02), (x, y + .06, z + .2), (x, y - .02, z + .2)] for x in (-.44, .44)], FRAME2)
    tilt = radians(32)
    m.box(-.12, y + .145, z + .1, .5, .02, .22, PANEL, tilt_x=tilt)
    pts = [-.33 + k * .046 for k in range(10)]
    wave = (0, 0, .02, -.03, .07, -.05, .01, 0, .03, 0)
    put = lambda q: (y + .16 - (q) * .53, z + .1 + q * .85)
    m.strand([(-x - .24, *put(w), .007) for x, w in zip(pts, wave)], lights[0], 4)
    for k, c in enumerate(lights):
        m.box(.25 + (k % 2) * .09, y + .15 - .035 * (1 - k // 2), z + .06 + .07 * (k // 2), .06, .025, .045, c, tilt_x=tilt)
    t.text(number, 0, y + .212, z - .11, .13, CREAM, "+y", .75, .012)


def column(c, tag, name, number, liquid, lights, h=2.75, r=.98, ribs=4):
    """Upright tank on a drum base with a ribbed cage."""
    p = Piece("Tank_" + tag, c); m, t = p.m, p.t
    z0, z1 = .78, .78 + h
    m.lathe([(0, r + .3, r + .3), (.14, r + .3, r + .3), (.2, r + .16, r + .16), (.6, r + .12, r + .12), (.7, r + .2, r + .2), (z0, r + .2, r + .2)], FRAME, 12)
    m.lathe([(.28, r + .18, r + .18), (.36, r + .18, r + .18)], lights[0], 12)
    m.lathe([(z0, r - .06, r - .06), (z0 + .05, r - .1, r - .1)], WHITE, 12)
    m.lathe([(z1, r + .2, r + .2), (z1 + .1, r + .2, r + .2), (z1 + .26, r + .02, r + .02), (z1 + .46, r - .1, r - .1), (z1 + .56, .5, .5)], FRAME, 12)
    m.lathe([(z1 - .04, r - .1, r - .1), (z1, r - .06, r - .06)], WHITE, 12)
    m.lathe([(z1 + .56, .3, .3), (z1 + .7, .3, .3), (z1 + .74, .2, .2)], FRAME2, 10)
    for k in range(ribs):
        a = pi / 4 + k * tau / ribs
        x, y = (r + .1) * cos(a), (r + .1) * sin(a)
        m.strand([(x, y, z0 - .05, .055), (x, y, z1 + .05, .055)], FRAME2, 6)
        for z in (z0 + .12, z1 - .12):
            m.ball(x, y, z, .085, PIPE, 7, 4)
    for z in (z0 + h * .5,):
        pass
    hoses(m, z1 + .3, [(.55, -.5, .55, -.45), (-.55, -.5, -.55, -.45), (0, -.72, .0, -.6)], .1)
    console(m, t, r + .22, .5, name, number, lights)
    t.text(name, 0, r + .205, z1 + .05, .1, CREAM, "+y", 1.1, .012)
    m.box(0, -r - .2, .4, .6, .12, .34, FRAME2)
    body = p.done()
    g = Builder()
    pts = ring(r)
    g.surface([[(x, y, z) for x, y in pts] for z in (z0, z1)], GLASS, caps=False)
    g.build_mesh(f"Tank_{tag}_Glass", c).parent = body
    q = Builder()
    pts = ring(r - .07)
    q.surface([[(x, y, z) for x, y in pts] for z in (z0 + .03, z1 - .28)], GLASS)
    q.build_mesh(f"Tank_{tag}_Liquid", c).parent = body
    b = Builder()
    for k in range(16):
        a = k * 2.4
        b.ball((r - .2) * cos(a), (r - .2) * sin(a), z0 + .2 + (k * .37) % (h - .6), .018 + .012 * (k % 3), WHITE, 6, 4)
    b.build_mesh(f"Tank_{tag}_Bubbles", c).parent = body
    INFO[tag] = dict(name=name, number=number, liquid=liquid, middle=[0, 0, round(z0 + h * .5, 2)], radius=r, bottom=z0, top=z1 - .28)
    return body


def cradle(c, tag, name, number, liquid, lights):
    """Low horizontal tank for a creature that sleeps curled on its side."""
    p = Piece("Tank_" + tag, c); m, t = p.m, p.t
    R, L, Z = .98, 1.25, 1.5
    m.cbox(0, 0, .2, 2 * L + .5, 1.9, .4, FRAME, .08)
    m.box(0, .955, .28, 2 * L + .2, .03, .07, lights[0])
    for s in (-1, 1):
        m.cbox(s * (L - .25), 0, .55, .34, 1.5, .5, FRAME2, .08)
        m.surface([[(s * x, q[0] * k, Z + q[1] * k) for q in ring(R)] for x, k in ((L - .02, 1.12), (L + .18, 1.12), (L + .34, .86), (L + .42, .4))], FRAME)
        m.disc(s * (L - .03), 0, Z, R - .08, .03, WHITE, "x", 12)
        m.strand([(s * (L + .3), -.3, Z + .5, .06), (s * (L + .55), -.6, Z + .6, .06), (s * (L + .5), -.85, .9, .06), (s * (L + .4), -.95, .1, .06)], PIPE, 7)
    for a in (40, 140, 220, 320):
        y, z = (R + .07) * cos(radians(a)), Z + (R + .07) * sin(radians(a))
        m.rod((-L, y, z), (L, y, z), .05, FRAME2, 6)
    console(m, t, .96, .62, name, number, lights)
    t.text(name, 0, .965, .12, .1, CREAM, "+y", 1.1, .012)
    body = p.done()
    for nm, rr, caps in (("Glass", R, False), ("Liquid", R - .07, True)):
        g = Builder()
        g.surface([[(x, q[0] * rr, Z + q[1] * rr) for q in ring(rr / rr)] for x in (-L + .02, L - .02)], GLASS, caps=caps)
        g.build_mesh(f"Tank_{tag}_{nm}", c).parent = body
    b = Builder()
    for k in range(12):
        b.ball(-L + .3 + (k * .53) % (2 * L - .6), .6 * sin(k * 2.1), Z - .5 + (k * .31) % 1.1, .018 + .012 * (k % 3), WHITE, 6, 4)
    b.build_mesh(f"Tank_{tag}_Bubbles", c).parent = body
    INFO[tag] = dict(name=name, number=number, liquid=liquid, middle=[0, 0, Z], radius=.6, bottom=Z - .75, top=Z + .75)
    return body


def incubator(c, tag, name, number, liquid, lights):
    """Waist-high dome for the hatchling."""
    p = Piece("Tank_" + tag, c); m, t = p.m, p.t
    r = .66
    m.lathe([(0, .78, .78), (.1, .78, .78), (.18, .56, .56), (.66, .52, .52), (.82, .8, .8), (.95, .8, .8)], FRAME, 12)
    m.lathe([(.86, .815, .815), (.9, .815, .815)], lights[0], 12)
    m.lathe([(.95, r - .04, r - .04), (.98, r - .08, r - .08)], WHITE, 12)
    console(m, t, .62, .6, name, number, lights)
    t.text(name, 0, .56, .24, .08, CREAM, "+y", .8, .012)
    m.strand([(0, -.7, .8, .05), (0, -.95, .7, .05), (0, -1.0, .1, .05)], PIPE, 7)
    dome = [(.95, 1.0), (1.35, 1.0), (1.75, .86), (2.02, .55), (2.14, .2)]
    m.lathe([(2.1, .22, .22), (2.2, .22, .22), (2.26, .1, .1)], FRAME2, 10)
    body = p.done()
    for nm, k, caps, rows in (("Glass", 1, False, dome), ("Liquid", .9, True, dome[:3])):
        g = Builder()
        g.surface([[(x, y, z) for x, y in ring(r * q * k)] for z, q in rows], GLASS, caps=caps)
        g.build_mesh(f"Tank_{tag}_{nm}", c).parent = body
    b = Builder()
    for k in range(8):
        b.ball(.45 * cos(k * 2.4), .45 * sin(k * 2.4), 1.05 + (k * .23) % .6, .014 + .01 * (k % 3), WHITE, 6, 4)
    b.build_mesh(f"Tank_{tag}_Bubbles", c).parent = body
    INFO[tag] = dict(name=name, number=number, liquid=liquid, middle=[0, 0, 1.47], radius=.5, bottom=1.0, top=1.75)
    return body


def broken(c):
    """Number nine is empty. The glass went outwards."""
    p = Piece("Tank_Nine", c); m, t = p.m, p.t
    r, z0, z1 = .98, .78, 3.53
    m.lathe([(0, 1.28, 1.28), (.14, 1.28, 1.28), (.2, 1.14, 1.14), (.6, 1.1, 1.1), (.7, 1.18, 1.18), (z0, 1.18, 1.18)], FRAME, 12)
    m.lathe([(.28, 1.16, 1.16), (.36, 1.16, 1.16)], REDL, 12)
    m.lathe([(z1, 1.18, 1.18), (z1 + .1, 1.18, 1.18), (z1 + .26, 1, 1), (z1 + .46, .88, .88), (z1 + .56, .5, .5)], FRAME, 12)
    for k in range(4):
        a = pi / 4 + k * tau / 4
        x, y = 1.08 * cos(a), 1.08 * sin(a)
        if k == 0:                                           # one rib is bent out of the way
            m.strand([(x, y, z0 - .05, .055), (x + .12, y + .18, 1.5, .055), (x + .3, y + .42, 2.1, .055), (x + .2, y + .3, 2.5, .055)], FRAME2, 6)
            m.strand([(x, y, z1 + .05, .055), (x + .02, y + .04, 3.1, .055), (x + .1, y + .14, 2.85, .055)], FRAME2, 6)
        else:
            m.strand([(x, y, z0 - .05, .055), (x, y, z1 + .05, .055)], FRAME2, 6)
    hoses(m, z1 + .3, [(.55, -.5, .55, -.45), (-.55, -.5, -.55, -.45)], .1)
    console(m, t, 1.2, .5, "", "No. 9", (REDL, REDL, AMBR, PANEL))
    t.text("VACANT", 0, 1.185, z1 + .05, .1, REDL, "+y", 1.1, .012)
    m.lathe([(.004, 1.2, .8, 1.9, .3), (.016, 1.1, .72, 1.9, .3)], "4f8f86", 11)   # puddle and tracks
    for k in range(5):
        for j in (-1, 0, 1):
            m.oval(.5 + k * .42 + j * .06, 2.5 + k * .62, .012, .03, .09, .008, "4f8f86", tilt_z=-.5 + j * .4, n=6, m=3)
    body = p.done()
    g = Builder()
    pts = ring(r, 12)
    heights = (.4, .9, .35, .7, 1.3, 2.75, 2.75, 2.75, 1.9, 1.1, .8, .3)
    for k in range(12):
        (x0, y0), (x1, y1) = pts[k], pts[(k + 1) % 12]
        h0, h1 = heights[k], heights[(k + 1) % 12]
        mid = ((x0 + x1) / 2, (y0 + y1) / 2)
        g.surface([[(x0 * d, y0 * d, z0), (x1 * d, y1 * d, z0), (x1 * d, y1 * d, z0 + h1), (mid[0] * d, mid[1] * d, z0 + min(2.75, (h0 + h1) / 2 + (.25 if k % 2 else -.15))), (x0 * d, y0 * d, z0 + h0)] for d in (1, .98)], GLASS)
    for k in range(14):                                      # shards on the floor
        a = .2 + k * .2
        d = 1.5 + (k * .37) % 1.3
        x, y, s = d * cos(a), d * sin(a), .06 + .05 * (k % 3)
        g.surface([[(x, y, z), (x + s * 1.6, y + s * .4, z), (x + s * .5, y + s * 1.7, z)] for z in (.01, .03)], GLASS)
    g.build_mesh("Tank_Nine_Glass", c).parent = body
    return body


def extras(c):
    """Lab dressing: control desk, pump, sample rack, warning post, gantry lamp."""
    made = []
    p = Piece("Lab_ControlDesk", c); m, t = p.m, p.t
    m.surface([[(x, -.4, 0), (x, .35, 0), (x, .4, .78), (x, .02, 1.02), (x, -.4, 1.02)] for x in (-1.3, 1.3)], FRAME)
    for k in range(4):
        x = -.95 + k * .63
        m.box(x, .23, .925, .52, .32, .03, PANEL, tilt_x=radians(-32))
        for j in range(4):
            m.box(x - .15 + j * .1, .23, .95, .06, .06 + .05 * ((j + k) % 3), .02, (CYAN, GRN, AMBR, REDL)[(j * 3 + k) % 4], tilt_x=radians(-32))
    for k in range(3):
        m.cbox(-.8 + k * .8, -.2, 1.42, .7, .07, .5, FRAME2, .03)
        m.box(-.8 + k * .8, -.16, 1.42, .62, .02, .42, PANEL)
        m.rod((-.8 + k * .8, -.22, 1.02), (-.8 + k * .8, -.22, 1.2), .03, FRAME2, 6)
        m.strand([(-1.05 + k * .8 + j * .07, -.145, 1.42 + .12 * sin(j * 1.7 + k * 2) * (j % 2), .009) for j in range(8)], (CYAN, GRN, AMBR)[k], 4)
    made.append(p.done())
    p = Piece("Lab_Pump", c); m = p.m
    m.cbox(0, 0, .12, 1.3, .8, .24, FRAME, .05)
    m.rod((-.5, 0, .62), (.2, 0, .62), .34, FRAME2, 12)
    m.rod((.2, 0, .62), (.5, 0, .62), .2, PIPE, 10)
    m.strand([(-.3, 0, .9, .07), (-.3, 0, 1.35, .07), (.1, 0, 1.5, .07), (.45, 0, 1.35, .07), (.45, 0, .7, .07)], PIPE, 7)
    m.disc(-.1, .36, .75, .13, .05, CREAM, n=10)
    m.box(-.1, .39, .78, .015, .02, .09, REDL, tilt_y=.6)
    m.strand([(.1 + .12 * cos(k * tau / 8), .02, 1.62 + .12 * sin(k * tau / 8), .02) for k in range(9)], REDL, 5)
    made.append(p.done())
    p = Piece("Lab_SampleRack", c); m = p.m
    for x in (-.85, .85):
        m.box(x, 0, .95, .06, .45, 1.9, FRAME2)
    for j in range(3):
        z = .3 + j * .6
        m.box(0, 0, z, 1.7, .45, .05, FRAME)
        for k in range(4):
            x = -.6 + k * .4
            m.lathe([(z + .03, .13, .13, 0, x), (z + .08, .13, .13, 0, x)], FRAME2, 9)
            g = list(GLOWS.values())[(j * 2 + k) % 5]
            shape = (j + k) % 3
            if shape == 0:
                m.oval(x, 0, z + .22, .07, .07, .1, g, n=8)
            elif shape == 1:
                m.strand([(x - .05, 0, z + .1, .025), (x + .05, .02, z + .2, .03), (x - .03, 0, z + .3, .012)], g, 6)
            else:
                for q in range(3):
                    m.ball(x + .05 * cos(q * 2.1), .05 * sin(q * 2.1), z + .14 + q * .06, .04, g, 7, 4)
            m.lathe([(z + .38, .13, .13, 0, x), (z + .44, .13, .13, 0, x), (z + .47, .05, .05, 0, x)], FRAME2, 9)
    body = p.done()
    g = Builder()
    for j in range(3):
        for k in range(4):
            x, z = -.6 + k * .4, .3 + j * .6
            g.surface([[(x + a * .115, b * .115, q) for a, b in ring(1, 9)] for q in (z + .08, z + .38)], GLASS, caps=False)
    g.build_mesh("Lab_SampleRack_Glass", c).parent = body
    made.append(body)
    p = Piece("Lab_WarningPost", c); m, t = p.m, p.t
    m.lathe([(0, .26, .26), (.05, .22, .22)], FRAME, 10)
    m.rod((0, 0, 0), (0, 0, 1.5), .035, FRAME2, 7)
    m.cbox(0, .03, 1.45, .8, .05, .56, AMBR, .02)
    t.text("DO NOT", 0, .065, 1.55, .15, INK, "+y", .66, .012)
    t.text("TAP GLASS", 0, .065, 1.36, .15, INK, "+y", .66, .012)
    made.append(p.done())
    return made


SPECIES = [
    (lantern, column, "Lantern", "THE LANTERN", "No. 1", "3fa7b0", (CYAN, GRN, GRN, AMBR)),
    (mantle, column, "Mantle", "THE MANTLE", "No. 2", "b0608f", (GLOWS["pink"], GRN, AMBR, GRN)),
    (burrower, cradle, "Burrower", "THE BURROWER", "No. 3", "b98f4a", (AMBR, GRN, GRN, GRN)),
    (reed, column, "Reed", "THE REED", "No. 4", "7fa850", (GLOWS["lime"], GRN, GRN, AMBR)),
    (choir, column, "Choir", "THE CHOIR", "No. 5", "7a6fc0", (GLOWS["violet"], GRN, AMBR, AMBR)),
    (moth, column, "Moth", "THE MOTH", "No. 6", "b58a50", (GLOWS["gold"], GRN, GRN, GRN)),
    (reefback, column, "Reefback", "THE REEFBACK", "No. 7", "4a9c96", (CYAN, GRN, GRN, GRN)),
    (hatchling, incubator, "Hatchling", "THE HATCHLING", "No. 8", "8fc48f", (GRN, GRN, GRN, GRN)),
]


def clear(name, rgb, alpha, rough=.1, glow=0):
    mat = bpy.data.materials.new(name)
    if not mat.node_tree:
        mat.use_nodes = True
    b = mat.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Alpha"].default_value = alpha
    b.inputs["Roughness"].default_value = rough
    if glow:
        b.inputs["Emission Color"].default_value = (*rgb, 1)
        b.inputs["Emission Strength"].default_value = glow
    mat.surface_render_method = "BLENDED"
    return mat


def assign(ob, mat):
    ob.data.materials.clear()
    ob.data.materials.append(mat)
    for p in ob.data.polygons:
        p.material_index = 0


def main():
    coll = fresh("AlienTanks")
    tanks = []
    for make, tank, tag, name, number, liquid, lights in SPECIES:
        body, beast = tank(coll, tag, name, number, liquid, lights), make(coll)
        beast.parent, beast.location = body, INFO[tag]["middle"]
        if tag == "Hatchling":
            beast.location.z = 1.5
        if tag == "Burrower":
            beast.rotation_euler = (0, radians(0), radians(0))
        tanks.append(body)
    nine = broken(coll)
    lab = extras(coll)
    tops = tanks + [nine] + lab
    report(tops)
    glass = clear("Tank_Glass", (.62, .86, .9), .14)
    for o in tops:
        fam = family(o)
        see = [k for k in fam if k.name.endswith(("_Glass", "_Liquid"))]
        paint([k for k in fam if k not in see], tag=o.name)
        for k in see:
            assign(k, glass if k.name.endswith("_Glass") else clear(k.name, npcs.hex_to_linear(INFO[o.name[5:]]["liquid"]), .2, .3, .1))
    for mat in bpy.data.materials:
        e = mat.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
        if e.default_value > 1:
            e.default_value = .4 if min(mat.diffuse_color[:3]) > .85 else 1.0   # the white floor lamps stay soft
    for o in tops:
        for k in family(o):
            while k.data.color_attributes:
                k.data.color_attributes.remove(k.data.color_attributes[0])
    for i, o in enumerate(tops):
        o.location = ((i % 5) * 4.5, -(i // 5) * 5.5, 0)
    (HERE / "AlienTanks.info.json").write_text(json.dumps(dict(tanks=INFO, vault=vault()), indent=1))
    bpy.ops.export_scene.gltf(filepath=str(HERE / "AlienTanks.glb"), export_format="GLB", export_yup=True, export_vertex_color="NONE", export_apply=False)
    import shutil
    (HERE / "demo").mkdir(exist_ok=True)
    for f in ("AlienTanks.glb", "AlienTanks.info.json"):
        shutil.copy(HERE / f, HERE / "demo" / f)
    save("AlienTanks")
    renders(tanks, nine, lab)


def lamp(at, power, col, size=.5):
    l = bpy.data.lights.new("Lamp", "POINT")
    l.energy, l.color, l.shadow_soft_size = power, npcs.hex_to_linear(col), size
    o = bpy.data.objects.new("Lamp", l)
    o.location = at
    bpy.context.scene.collection.objects.link(o)
    return o


def renders(tanks, nine, lab):
    stage(sun=(-50, 0, 25), strength=1.1, sky="3a4a5c", sky_strength=.55)
    floor("39424c")
    every = [k for o in tanks + [nine] + lab for k in family(o)]

    def only(show):
        names = {k.name for o in show for k in family(o)}
        for k in every:
            k.hide_render = k.name not in names
    for o in tanks + [nine] + lab:
        o.location = (0, 0, 0)
    # creatures alone, eyes open
    beasts = [next(k for k in o.children if k.name.startswith("Alien_")) for o in tanks]
    homes = [(b.parent, b.location.copy()) for b in beasts]
    lids = [k for b in beasts for k in family(b) if "_Lid_" in k.name]
    for r, row in enumerate((beasts[:4], beasts[4:])):
        for k, b in enumerate(row):
            b.parent = None
            b.location = ((1.5 - k) * 1.75, 0, 1.25)
        only(row)
        for l in lids:
            l.hide_render = True
        ls = [lamp(((1.5 - k) * 1.75, 2.2, 2.4), 45, "fff1dc") for k in range(4)]
        shoot(f"aliens_{r + 1}.png", (1.0, 11, 1.9), (0, 0, 1.28), 50, (1800, 720))
        for l in ls:
            bpy.data.objects.remove(l)
    for b, (p, at) in zip(beasts, homes):
        b.parent, b.location = p, at
    # in their tanks, asleep except the little one
    glows = []
    for r, row in enumerate((tanks[:4], tanks[4:])):
        for k, o in enumerate(row):
            o.location = ((1.5 - k) * 3.5, 0, 0)
        only(row)
        glows = [lamp((o.location.x, .0, INFO[o.name[5:]]["top"] - .1), 60, INFO[o.name[5:]]["liquid"], .3) for o in row]
        glows += [lamp((o.location.x, 2.6, 2.2), 40, "cfe6ee") for o in row]
        for l in lids:
            mine = l.name.split("_Lid")[0] in [o.name[5:] for o in row]
            l.hide_render = not mine or "Lantern" in l.name or "Hatchling" in l.name
        shoot(f"tanks_{r + 1}.png", (2, 17, 3.4), (0, 0, 2.05), 42, (1800, 760))
        for l in glows:
            bpy.data.objects.remove(l)
    # the vault
    only(tanks + [nine] + lab)
    for l in lids:
        l.hide_render = "Hatchling" in l.name or "Moth" in l.name
    spots = vault()
    for o in tanks + [nine] + lab:
        x, y, turn = spots[o.name]
        o.location, o.rotation_euler = (x, y, 0), (0, 0, radians(turn))
        if o.name[5:] in INFO:
            lamp((x, y, INFO[o.name[5:]]["top"] - .15), 130, INFO[o.name[5:]]["liquid"], .3)
    bpy.context.scene.world.node_tree.nodes["Background"].inputs[1].default_value = .5
    bpy.data.objects["Sun"].data.energy = .25
    lamp((0, 2, 5.6), 420, "9fc4d8", 1.5)
    shoot("vault.png", (0, 16.5, 5.4), (0, -2.0, 1.6), 30, (1800, 900))


def vault():
    """Where each piece stands in the lab: an open ring facing the desk. (x, y, turn in degrees)"""
    order = ["Tank_Reed", "Tank_Lantern", "Tank_Mantle", "Tank_Reefback", "Tank_Choir", "Tank_Moth", "Tank_Nine"]
    out = {}
    for k, n in enumerate(order):
        a = radians(176 + k * 188 / 6)
        x, y = 8.2 * cos(a), 6.6 * sin(a)
        out[n] = (x, y, math_deg(-x, -y) - 90)
    out["Tank_Burrower"] = (-5.6, 5.6, -140)
    out["Tank_Hatchling"] = (0, -1.2, 0)
    out["Lab_ControlDesk"] = (3.4, 1.6, 120)
    out["Lab_Pump"] = (4.3, -7.2, 0)
    out["Lab_SampleRack"] = (7.4, 4.9, 90 + 20)
    out["Lab_WarningPost"] = (1.5, -.6, -15)
    return out


def math_deg(x, y):
    from math import atan2, degrees
    return degrees(atan2(y, x))


if __name__ == "__main__":
    main()
