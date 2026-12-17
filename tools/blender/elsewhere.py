"""Little Elsewhere • alien resettlement quarter, south of Fairhaven. Blender 5.x, metres.
blender -b --factory-startup --python-exit-code 1 -P tools/blender/elsewhere.py [-- --no-render]

Writes data/locations/Aliens.glb (eight resident rigs on the Wildlife joint layout, plus plant, lamp and rock
templates), data/locations/Elsewhere.glb (plaza, paths, gate, six businesses, eight homes, landing pad,
street furniture) and data/locations/Elsewhere.json (species, places, footprints, homes, lots, rocks).
Built with venue_kit.py on the Avalon 1928 / CityLife MeshBuilder. Game point (x, z) is Blender (x, −z)."""
from pathlib import Path
import sys, json, random
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from venue_kit import *          # noqa: F401,F403
import venue_kit as vk           # noqa: F401

random.seed(404)
R = random.uniform
BASE = Path(__file__).resolve().parents[2]
DATA = BASE / "data" / "locations"
SOURCE = BASE / "tools" / "blender" / "Locations"
SOURCE.mkdir(exist_ok=True)

# --- palette ---------------------------------------------------------------------------------------
PAVE, PAVE2, PAVE3, GROUT, KERB = "d9d2e6", "b9a9dc", "8fd3c7", "7d7690", "6d6880"
MOSS, MOSS2, LAWN = "6b4f8c", "8a6bb0", "6f9a4a"
NACRE, CORAL, LILAC, MINT, BUTTER, INK, RUST, HULL, HULL2, VERD, BONE = (
    "efe4f2", "ef7f6a", "b49ad8", "8fe0b8", "f6dc7a", "2b2440", "a5582e", "9aa3ad", "c3cad1", "4fa39a", "e8dcc3")
GOLD, BRASS, NAVY, PLUM, PEACH, CREAM, WOOD, DARKWOOD = "e8c25a", "c9a14a", "24335a", "5c3a73", "f2b38a", "f7f1dc", "a8743f", "7a4a2c"
GLOWY, GLOWC, GLOWP, GLOWG, WARM, LAMPY = "fff07a", "7af7ff", "ff8ad8", "b8ff7a", "ffe7a6", "ffd27a"
GLASS, PANE = "bfe9ff", "2f4f7a"
CAP1, CAP2, STALK, LOAF = "d2513f", "e0a33a", "efe2c6", "c98a3e"
SIGNY, SIGNC = "ffe98a", "a6f4ff"
EMIT = {SIGNY: .45, SIGNC: .45, GLOWY: 2.2, GLOWC: 2.2, GLOWP: 2.2, GLOWG: 2.2, WARM: .55, LAMPY: 1.6}
kit.EMISSIVE = tuple(EMIT)

book = dict(animals={}, aliens={}, places={}, homes={}, footprints=[], lots=[], rocks=[], paths=[], origin=[-620, 620])
coll = kit.fresh("Elsewhere")


def P(x, z, y=0.):
    """Game (x, z, height) → Blender."""
    return (x, -z, y)


def toward_centre(x, z):
    """Yaw facing from game point (x, z) toward the plaza centre."""
    return facing_yaw(-x, z)


def turn_at(cx, cy, yaw, lx, ly):
    ox, oy = turn(yaw, lx, ly)
    return cx + ox, cy + oy


# ================================================================================================
# residents: Body, Neck, Head, Tail and FL FR BL BR (+Foot), exactly as the Wildlife rigs
# ================================================================================================
code = ""


def joint(name, m, at=(0, 0, 0), parent=None):
    ob = m.build_mesh(code + name, coll)
    ob.parent = parent
    ob.location = at
    return ob


def limb(key, at, length, r, skin, parent, knee=None, shoe=None, cuff=None, toes=False):
    """Upper limb hangs from the joint; the foot joint sits at its end."""
    m = Builder()
    m.strand([(0, 0, 0, r), (0, .02, -length * .25, r * .95), (0, 0, -length * .5, r * .8)], skin, 7)
    if knee:
        m.ball(0, 0, -length * .5, r * 1.15, knee, 8, 5)
    if cuff:
        m.band(-length * .14, r * 1.25, r * 1.25, length * .08, cuff, n=10)
    upper = joint(key, m, at, parent)
    f = Builder()
    f.strand([(0, 0, 0, r * .8), (0, .01, -length * .25, r * .7), (0, 0, -length * .46, r * .62)], skin, 7)
    f.oval(0, r * .7, -length * .48, r * 1.5, r * 2.3, r * .75, shoe or skin, n=9, m=4)
    if toes:
        for s in (-1, 0, 1):
            f.ball(s * r * .9, r * 2.6, -length * .49, r * .45, skin, 6, 4)
    joint(key + "Foot", f, (0, 0, -length * .5), upper)


def meta(key, title, kind, fact, hip, L, amp=1., reach=.6, speed=1.):
    book["animals"][key] = [hip, L, False, False]
    book["aliens"][key] = dict(title=title, kind=kind, fact=fact, amp=amp, reach=reach, speed=speed)


def antenna(m, base, tip, r, col, glow):
    mid = ((base[0] + tip[0]) / 2, (base[1] + tip[1]) / 2 + .02, (base[2] + tip[2]) / 2 + .04)
    m.strand([(*base, r), (*mid, r * .8), (*tip, r * .6)], col, 5)
    m.ball(*tip, r * 2.6, glow, 8, 5)


def stiltling():
    """Quorble Fennimax: a three-eyed stilt walker in a moon-tram inspector's cap."""
    global code
    code, S, S2, hip = "Stiltling", "b79be0", "d9c8f2", 2.4
    b = Builder()
    b.lathe([(-.34, .05, .05), (-.26, .3, .27), (-.05, .42, .38), (.18, .38, .34), (.34, .2, .18), (.4, .05, .05)], S, 16)
    b.oval(0, .2, -.02, .27, .2, .28, S2, n=12, m=5)
    for k in range(4):
        b.oval(0, .37, -.18 + k * .1, .04, .02, .03, GOLD, n=6, m=3)
    b.band(.12, .41, .37, .06, NAVY, n=16)
    b.box(-.18, .33, .05, .12, .03, .16, GOLD)
    body = joint("Body", b, (0, 0, hip))
    n = Builder()
    for k in range(5):
        n.band(k * .17, .075 - k * .005, .075 - k * .005, .14, S if k % 2 else S2, n=10)
    neck = joint("Neck", n, (0, .05, .36), body)
    h = Builder()
    h.lathe([(-.05, .05, .05), (.05, .3, .26), (.22, .36, .31), (.38, .3, .26), (.48, .12, .1), (.5, .03, .03)], S, 16)
    for x, z, r in [(-.17, .26, .085), (0, .3, .11), (.17, .26, .085)]:
        eye(h, x, .23, z, r, "ffd257", (x, 1, 0))
    smile(h, 0, .3, .1, .08)
    cheeks(h, 0, .27, .15, .2, .05)
    h.lathe([(.42, .33, .29), (.47, .34, .3), (.56, .3, .27), (.6, .05, .05)], NAVY, 16)
    h.oval(0, .25, .44, .26, .22, .03, INK, n=12, m=3)
    h.box(0, .3, .52, .12, .03, .07, GOLD)
    antenna(h, (-.12, 0, .55), (-.3, -.05, .9), .02, S, GLOWY)
    antenna(h, (.12, 0, .55), (.3, -.05, .9), .02, S, GLOWY)
    joint("Head", h, (0, 0, .72), neck)
    for s, k in [(-1, "L"), (1, "R")]:
        limb("F" + k, (s * .4, .08, .05), .95, .035, S, body, knee=S2, shoe=S2)
        limb("B" + k, (s * .2, -.02, -.26), 2.15, .055, S, body, knee=S2, shoe=INK, cuff=NAVY)
    t = Builder()
    t.ball(0, -.1, 0, .06, S2, 6, 4)
    joint("Tail", t, (0, -.36, 0), body)
    meta(code, "Stiltling", "Tall walker", "Stiltlings sleep standing up and are often mistaken for streetlights.", hip, 1.2, amp=.7, reach=.3, speed=1.1)


def tablehead():
    """Ostrava Teel: a walking side table with one big eye and a mug she is proud of."""
    global code
    code, S, S2, hip = "Tablehead", "3aa59a", "7fd3c6", .9
    b = Builder()
    b.cbox(0, 0, .03, 1.55, 1.15, .12, WOOD, .04)
    b.cbox(0, 0, -.06, 1.45, 1.05, .1, S, .04)
    for s in (-1, 1):
        b.box(s * .76, 0, -.02, .03, 1.0, .05, BRASS)
        b.box(0, s * .56, -.02, 1.4, .03, .05, BRASS)
    b.oval(0, 0, -.16, .55, .4, .09, S2, n=12, m=4)
    b.band(.09, .26, .26, .02, BONE, x_off=.35, y_off=-.2, n=14)
    b.lathe([(.11, .1, .1, -.2, .35), (.3, .11, .11, -.2, .35), (.3, .085, .085, -.2, .35), (.13, .085, .085, -.2, .35)], CORAL, 12)
    b.strand([(.46, -.2, .27, .02), (.53, -.2, .23, .02), (.53, -.2, .15, .02), (.46, -.2, .14, .02)], CORAL, 5)
    body = joint("Body", b, (0, 0, hip))
    n = Builder()
    n.band(-.02, .08, .08, .14, S, n=10)
    neck = joint("Neck", n, (0, .42, .06), body)
    h = Builder()
    h.lathe([(0, .3, .28), (.12, .34, .31), (.26, .28, .26), (.36, .12, .11), (.39, .02, .02)], S, 16)
    eye(h, 0, .24, .2, .17, "ffd257", (0, 1, .1))
    for k in range(5):
        h.rod((-.12 + k * .06, .3, .34), (-.16 + k * .08, .34, .42), .01, INK, 4)
    smile(h, 0, .3, .03, .09)
    cheeks(h, 0, .27, .1, .2, .05)
    joint("Head", h, (0, .04, .1), neck)
    for s, k in [(-1, "L"), (1, "R")]:
        limb("F" + k, (s * .6, .42, -.1), .8, .07, S, body, shoe=GOLD, cuff=CORAL)
        limb("B" + k, (s * .6, -.42, -.1), .8, .07, S, body, shoe=GOLD, cuff=CORAL)
    t = Builder()
    t.strand([(0, 0, 0, .04), (0, -.2, .08, .03), (0, -.3, .2, .02)], S, 5)
    t.ball(0, -.3, .22, .05, GLOWP, 6, 4)
    joint("Tail", t, (0, -.56, 0), body)
    meta(code, "Tablehead", "Household", "Tableheads consider it polite to be used as furniture. Coasters are appreciated.", hip, 1.3, amp=.8, reach=.2, speed=.8)


def lanternback():
    """Glimm: a shy navy quadruped with a caged lantern on the end of its tail."""
    global code
    code, S, S2, hip = "Lanternback", "3a52a8", "6f89d9", 1.15
    b = Builder()
    b.lathe([(-.85, .05, .05), (-.7, .3, .28), (-.3, .45, .42), (.2, .46, .43), (.6, .34, .32), (.85, .08, .08)], S, 16)
    b = Builder()
    b.surface([[(r * cos(i * tau / 16), y, r * .95 * sin(i * tau / 16)) for i in range(16)]
               for y, r in [(-.85, .05), (-.7, .3), (-.3, .45), (.2, .46), (.6, .34), (.85, .08)]], S)
    for k in range(18):
        a, y = R(-1.1, 1.1), R(-.6, .55)
        b.oval(.44 * sin(a), y, .42 * cos(a), .055, .055, .03, S2, n=6, m=3)
    b.oval(0, .05, -.28, .32, .6, .12, "c9d4f2", n=12, m=4)
    body = joint("Body", b, (0, 0, hip))
    n = Builder()
    n.strand([(0, 0, 0, .2), (0, .15, .12, .18), (0, .3, .2, .16)], S, 10)
    neck = joint("Neck", n, (0, .7, .12), body)
    h = Builder()
    h.oval(0, .18, .05, .3, .34, .28, S, n=14, m=6)
    h.oval(0, .42, -.04, .14, .12, .1, S2, n=10, m=4)
    h.ball(0, .53, -.02, .04, INK, 6, 4)
    for s in (-1, 1):
        eye(h, s * .14, .36, .12, .1, GLOWC, (s * .25, 1, 0))
        h.oval(s * .3, .05, .2, .05, .16, .12, S2, tilt_x=.6, n=8, m=4)
    smile(h, 0, .47, -.12, .06)
    cheeks(h, 0, .41, -.02, .2, .05)
    joint("Head", h, (0, .32, .2), neck)
    for s, k in [(-1, "L"), (1, "R")]:
        limb("F" + k, (s * .3, .5, -.25), .9, .075, S, body, shoe=S2)
        limb("B" + k, (s * .3, -.5, -.25), .9, .075, S, body, shoe=S2)
    t = Builder()
    pts = [(0, -u * .9, .3 * sin(u * 2.4) + u * .85, .08 - u * .045) for u in [i / 8 for i in range(9)]]
    t.strand(pts, S, 7)
    tip = Vector(pts[-1][:3]) + Vector((0, -.05, .22))
    t.ball(*tip, .16, GLOWY, 10, 7)
    for k in range(4):
        a = k * tau / 4
        t.strand([(tip.x + .18 * cos(a), tip.y + .18 * sin(a), tip.z - .15, .012), (tip.x + .2 * cos(a), tip.y + .2 * sin(a), tip.z, .012),
                  (tip.x + .12 * cos(a), tip.y + .12 * sin(a), tip.z + .19, .012)], BRASS, 4)
    t.oval(tip.x, tip.y, tip.z + .21, .09, .09, .04, BRASS, n=8, m=3)
    t.oval(tip.x, tip.y, tip.z - .17, .1, .1, .03, BRASS, n=8, m=3)
    joint("Tail", t, (0, -.8, .1), body)
    meta(code, "Lanternback", "Night light", "A Lanternback's tail glows brighter when it is embarrassed, which is most evenings.", hip, 1.6, amp=.9, reach=.5)


def mossling():
    """Old Mossbright: a round mossy gardener with hedge eyebrows, spectacles and flowers on top."""
    global code
    code, S, S2, hip = "Mossling", "5d8a3a", "86b35a", 1.25
    b = Builder()
    b.oval(0, 0, .15, .56, .48, .62, S, n=14, m=7)
    for k in range(40):
        a, hh = R(0, tau), R(-.5, .75)
        r = .55 * max(.05, 1 - (hh * .7) ** 2) ** .5
        b.strand([(cos(a) * r, sin(a) * r * .85, .15 + hh * .6, .045), (cos(a) * (r + .14), sin(a) * (r + .14) * .85, .1 + hh * .58, .02)],
                 S2 if k % 3 else "3d6a2c", 4)
    b.box(0, .44, .1, .5, .06, .5, RUST)
    b.rod((-.22, .43, .36), (-.3, .2, .66), .02, RUST, 4)
    b.rod((.22, .43, .36), (.3, .2, .66), .02, RUST, 4)
    b.box(.1, .48, .02, .16, .03, .14, "7a3d20")
    b.rod((.1, .49, .1), (.12, .5, .26), .015, HULL, 4)
    body = joint("Body", b, (0, 0, hip))
    n = Builder()
    n.ball(0, 0, 0, .05, S, 6, 4)
    neck = joint("Neck", n, (0, .2, .58), body)
    h = Builder()
    h.oval(0, .05, .14, .28, .26, .24, S, n=14, m=6)
    for s in (-1, 1):
        eye(h, s * .11, .27, .19, .065, "ffd257", (s * .2, 1, 0), lid=S, sleepy=.15)
        h.strand([(s * .02, .3, .29, .03), (s * .12, .32, .31, .04), (s * .22, .28, .27, .03)], "e9f0d0", 5)
        h.strand([(s * .03, .31, .07, .03), (s * .13, .3, .03, .035), (s * .2, .26, -.06, .025)], "e9f0d0", 5)
        h.strand([(s * .11 + .085 * cos(j * tau / 14), .335, .19 + .085 * sin(j * tau / 14), .008) for j in range(15)], BRASS, 4)
    h.rod((-.026, .335, .2), (.026, .335, .2), .008, BRASS, 4)
    h.ball(0, .33, .12, .05, S2, 6, 4)
    for k in range(5):
        a = k * tau / 5
        h.rod((0, 0, .36), (.12 * cos(a), .12 * sin(a), .5), .015, "3d6a2c", 4)
        for p in range(5):
            b2 = a + p * tau / 5
            h.oval(.12 * cos(a) + .04 * cos(b2), .12 * sin(a) + .04 * sin(b2), .52, .035, .035, .012, [GLOWP, BUTTER, NACRE][k % 3], n=6, m=3)
        h.ball(.12 * cos(a), .12 * sin(a), .53, .02, GOLD, 5, 3)
    joint("Head", h, (0, .1, .26), neck)
    for s, k in [(-1, "L"), (1, "R")]:
        limb("F" + k, (s * .56, .1, .45), 1.35, .07, S, body, shoe=S2)
        limb("B" + k, (s * .23, -.02, -.3), .95, .1, S, body, shoe="7a3d20")
    t = Builder()
    t.oval(0, -.1, 0, .12, .12, .1, S2, n=8, m=4)
    joint("Tail", t, (0, -.45, -.1), body)
    meta(code, "Mossling", "Gardener", "Mosslings photosynthesise through gossip. A quiet Mossling is a hungry one.", hip, 1.0, amp=.6, reach=.4, speed=.7)


def chorister():
    """The Thrice Sisters: one coral gown, three heads, three opinions."""
    global code
    code, S, S2, hip = "Chorister", "ee7d6b", "f7b3a6", 1.55
    b = Builder()
    b.lathe([(-.62, .5, .45), (-.5, .46, .41), (-.2, .34, .31), (.1, .3, .27), (.35, .34, .3), (.52, .2, .18), (.58, .05, .05)], S, 18)
    for k in range(9):
        a = k * tau / 9
        b.strand([(.48 * cos(a), .43 * sin(a), -.6, .025), (.33 * cos(a), .3 * sin(a), -.15, .02)], S2, 4)
    b.band(.08, .31, .28, .08, GOLD, n=16)
    for k in range(3):
        b.oval(0, .29, .15 + k * .1, .035, .02, .035, "fff2c4", n=6, m=3)
    body = joint("Body", b, (0, 0, hip))
    n = Builder()
    n.ball(0, 0, 0, .09, S, 8, 5)
    neck = joint("Neck", n, (0, .02, .58), body)
    h = Builder()
    for x, z, bow, mood in [(-.32, .16, MINT, "sing"), (0, .3, BUTTER, "smile"), (.32, .16, LILAC, "sleep")]:
        h.strand([(0, 0, 0, .05), (x * .5, 0, z * .5 + .05, .045), (x, .02, z, .04)], S, 7)
        h.oval(x, .03, z + .14, .17, .16, .17, S, n=12, m=6)
        if mood == "sleep":
            for s in (-1, 1):
                h.strand([(x + s * .04, .18, z + .19, .008), (x + s * .07, .19, z + .17, .01), (x + s * .1, .18, z + .19, .008)], INK, 4)
        else:
            for s in (-1, 1):
                eye(h, x + s * .065, .15, z + .18, .045, "7af7ff", (s * .2, 1, 0))
        if mood == "sing":
            h.oval(x, .19, z + .07, .035, .02, .045, "3a1a2a", n=8, m=4)
        else:
            smile(h, x, .18, z + .09, .045)
        cheeks(h, x, .16, z + .12, .1, .03)
        h.oval(x - .06, -.02, z + .3, .07, .04, .045, bow, tilt_y=.5, n=8, m=4)
        h.oval(x + .06, -.02, z + .3, .07, .04, .045, bow, tilt_y=-.5, n=8, m=4)
        h.ball(x, -.02, z + .3, .03, bow, 6, 4)
    joint("Head", h, (0, 0, .06), neck)
    for s, k in [(-1, "L"), (1, "R")]:
        limb("F" + k, (s * .32, .05, .35), .9, .05, S, body, shoe=S2)
        limb("B" + k, (s * .18, 0, -.55), 1.0, .08, S, body, shoe=GOLD)
    t = Builder()
    t.oval(0, -.12, -.3, .25, .2, .15, S2, n=10, m=4)
    joint("Tail", t, (0, -.3, -.2), body)
    meta(code, "Chorister", "Choir of one", "Each head of a Chorister votes. Getting a straight answer requires a quorum.", hip, 1.0, amp=.7, reach=.3)


def skitter():
    """Zip: a six-eyed courier with a satchel and a parcel, always a little early."""
    global code
    code, S, S2, hip = "Skitter", "f0902e", "ffc27a", .62
    b = Builder()
    b.oval(0, 0, 0, .3, .46, .22, S, n=14, m=6)
    for k in range(3):
        b.oval(0, -.25 + k * .2, .17, .2, .05, .06, S2, n=8, m=3)
    b.cbox(.3, -.05, .02, .14, .34, .26, DARKWOOD, .03)
    b.box(.38, -.05, .06, .02, .2, .1, GOLD)
    b.strand([(.28, .12, .14, .015), (0, .15, .26, .015), (-.28, .1, .14, .015)], "5a3a20", 4)
    b.cbox(-.05, -.25, .24, .2, .16, .12, BONE, .02)
    b.rod((-.05, -.33, .3), (-.05, -.17, .3), .01, CORAL, 3)
    b.rod((-.15, -.25, .3), (.05, -.25, .3), .01, CORAL, 3)
    for s in (-1, 1):
        b.strand([(s * .2, .02, -.02, .03), (s * .4, .02, -.15, .025), (s * .45, .02, -.55, .02)], S, 5)
    body = joint("Body", b, (0, 0, hip))
    n = Builder()
    n.ball(0, 0, 0, .04, S, 6, 4)
    neck = joint("Neck", n, (0, .4, .06), body)
    h = Builder()
    h.oval(0, .08, .05, .22, .2, .17, S, n=12, m=5)
    for x, z, r in [(-.12, .1, .045), (0, .13, .055), (.12, .1, .045), (-.08, .0, .035), (.08, 0, .035), (0, -.02, .03)]:
        eye(h, x, .24, z + .04, r, "7af7ff", (x * 1.5, 1, 0))
    smile(h, 0, .27, -.07, .05)
    h.lathe([(.18, .19, .17), (.24, .2, .18), (.28, .14, .12), (.3, .02, .02)], NAVY, 12)
    h.oval(0, -.18, .2, .14, .12, .02, NAVY, n=10, m=3)
    antenna(h, (-.06, .05, .28), (-.16, .02, .48), .012, S, GLOWP)
    antenna(h, (.06, .05, .28), (.16, .02, .48), .012, S, GLOWP)
    joint("Head", h, (0, .1, .02), neck)
    for s, k in [(-1, "L"), (1, "R")]:
        limb("F" + k, (s * .24, .25, -.08), .58, .035, S, body, shoe=S2)
        limb("B" + k, (s * .24, -.25, -.08), .58, .035, S, body, shoe=S2)
    t = Builder()
    t.strand([(0, 0, 0, .05), (0, -.15, .06, .03), (0, -.25, .15, .01)], S, 5)
    joint("Tail", t, (0, -.42, 0), body)
    meta(code, "Skitter", "Courier", "Skitters arrive a little before they set off. Nobody has asked how.", hip, .9, amp=1.1, reach=.6, speed=1.9)


def shellhome():
    """Humble Abode: a slow creature whose shell is a cottage it rents to itself."""
    global code
    code, S, S2, hip = "Shellhome", "d7b98a", "efdcb4", .8
    b = Builder()
    b.oval(0, 0, -.05, .58, .74, .22, S, n=14, m=5)
    b.cbox(0, 0, .35, .95, 1.1, .7, "e9d9c0", .04)
    b.gable(0, 0, .7, 1.0, 1.15, .45, CORAL, over=.08)
    for x in (-.25, .25):
        b.cbox(x, .56, .4, .22, .03, .24, WARM, .01)
        b.box(x, .575, .4, .02, .02, .26, INK)
        b.box(x, .575, .4, .24, .02, .02, INK)
        b.box(x, .59, .27, .3, .08, .05, "7a3d20")
        for f_ in range(3):
            b.ball(x - .1 + f_ * .1, .6, .31, .04, [GLOWP, BUTTER, NACRE][f_], 6, 4)
    b.cbox(.48, .1, .3, .03, .3, .5, "6b3f8f", .01)
    b.box(.2, -.2, 1.0, .14, .14, .35, "8a5a40")
    for k in range(3):
        b.ball(.2 + k * .05, -.22, 1.25 + k * .15, .07 + k * .03, "e9e9f0", 7, 5)
    body = joint("Body", b, (0, 0, hip))
    n = Builder()
    n.strand([(0, 0, 0, .14), (0, .18, .06, .12), (0, .3, .08, .11)], S, 10)
    neck = joint("Neck", n, (0, .8, -.08), body)
    h = Builder()
    h.oval(0, .12, .04, .2, .24, .17, S, n=12, m=5)
    for s in (-1, 1):
        eye(h, s * .09, .26, .1, .055, "a0e070", (s * .2, 1, 0), lid=S2, sleepy=.25)
    smile(h, 0, .34, -.02, .05)
    cheeks(h, 0, .31, .03, .13, .035)
    joint("Head", h, (0, .3, .05), neck)
    for s, k in [(-1, "L"), (1, "R")]:
        limb("F" + k, (s * .42, .42, -.15), .62, .1, S, body, shoe=S2, toes=True)
        limb("B" + k, (s * .42, -.42, -.15), .62, .1, S, body, shoe=S2, toes=True)
    t = Builder()
    t.strand([(0, 0, 0, .08), (0, -.18, -.05, .05), (0, -.28, -.08, .02)], S, 6)
    joint("Tail", t, (0, -.7, -.05), body)
    meta(code, "Shellhome", "Landlord and tenant", "A Shellhome is both a creature and its house. Rent disputes are internal.", hip, 1.4, amp=.5, reach=.4, speed=.6)


def prism():
    """Facet: a crystal translator in a bow tie and the bureau's sunglasses."""
    global code
    code, S, hip = "Prism", "a7f0ff", 1.85
    b = Builder()
    for i in range(8):
        a = i * tau / 8
        b.cone(0, 0, -.25, .17, .02, .95 + .25 * sin(a * 3), S if i % 2 else "c9f6ff", tilt_y=.25 * cos(a), tilt_x=.25 * sin(a), n=5)
    b.oval(0, 0, .05, .3, .26, .42, "8ae8ff", n=7, m=4)
    b.ball(0, 0, .1, .14, GLOWC, 8, 5)
    for s in (-1, 1):
        b.oval(s * .08, .27, .32, .08, .03, .05, CORAL, tilt_y=s * .4, n=6, m=3)
    b.ball(0, .28, .32, .03, CORAL, 6, 4)
    b.cbox(.14, .26, .12, .12, .02, .08, NACRE, .01)
    body = joint("Body", b, (0, 0, hip))
    n = Builder()
    n.cone(0, 0, 0, .07, .05, .14, S, n=5)
    neck = joint("Neck", n, (0, .03, .62), body)
    h = Builder()
    h.oval(0, 0, .18, .2, .19, .24, S, n=6, m=4)
    h.ball(0, 0, .2, .08, GLOWC, 6, 4)
    for s in (-1, 1):
        h.oval(s * .085, .19, .22, .075, .02, .05, "141a22", n=10, m=3)
        h.rod((s * .16, .17, .24), (s * .2, 0, .24), .01, INK, 4)
    h.rod((-.02, .2, .23), (.02, .2, .23), .01, INK, 4)
    smile(h, 0, .2, .07, .05, col="2a6a7a")
    for k in range(3):
        h.cone(-.08 + k * .08, 0, .38, .04, .005, .16 + .05 * (k == 1), "c9f6ff", n=4)
    joint("Head", h, (0, 0, .14), neck)
    for s, k in [(-1, "L"), (1, "R")]:
        limb("F" + k, (s * .34, .05, .35), 1.0, .045, S, body, shoe="8ae8ff")
        limb("B" + k, (s * .16, 0, -.28), 1.55, .065, S, body, shoe="8ae8ff")
    t = Builder()
    t.cone(0, 0, 0, .05, .01, .12, S, n=4)
    joint("Tail", t, (0, -.3, 0), body)
    meta(code, "Prism", "Translator", "Prisms speak in light. The bureau keeps sunglasses at the desk for first meetings.", hip, 1.1, amp=.6, reach=.3)


for build in [stiltling, tablehead, lanternback, mossling, chorister, skitter, shellhome, prism]:
    build()
code = ""
bodies = [o for o in coll.objects if o.name.endswith("Body") and o.parent is None]

# ================================================================================================
# plant, lamp and rock templates (instanced by the game)
# ================================================================================================
templates = []


def template(key, fn):
    m = Builder()
    fn(m)
    templates.append(m.build_mesh(key, coll))


def bulb_plant(m):
    m.lathe([(0, .25, .25), (.12, .22, .22), (.16, .05, .05)], "5a3d2a", 10)
    for k in range(5):
        a = k * tau / 5 + R(-.2, .2)
        top = (.22 * cos(a), .22 * sin(a), R(.75, 1.25))
        m.strand([(0, 0, .1, .03), (top[0] * .5, top[1] * .5, top[2] * .5, .028), (top[0], top[1], top[2] - .08, .022)], "3f8f5a", 5)
        m.oval(*top, .1, .1, .13, GLOWY if k % 2 else GLOWP, n=8, m=5)
        m.oval(top[0], top[1], top[2] - .09, .07, .07, .03, "3f8f5a", n=7, m=3)
    for k in range(6):
        a = k * tau / 6
        m.oval(.18 * cos(a), .18 * sin(a), .12, .14, .05, .02, "4fa35a", tilt_z=a, n=6, m=3)


def spiral_fern(m):
    for k in range(5):
        a = k * tau / 5
        path = []
        for j in range(12):
            t = j / 11
            r = .1 + t * .55 - (t ** 3) * .3
            path.append((r * cos(a + t * .3), r * sin(a + t * .3), t * .9 + .25 * sin(t * pi * 1.4), .05 * (1 - t) + .008))
        m.strand(path, LILAC if k % 2 else MOSS2, 5)
        for j in range(2, 11, 2):
            x, y, z, _ = path[j]
            m.oval(x, y, z, .07, .025, .02, "d0b8ff", tilt_z=a + 1.2, n=6, m=3)
    m.ball(0, 0, .05, .12, "5a3d2a", 8, 4)


def crystal_shrub(m):
    m.oval(0, 0, .05, .45, .4, .15, KERB, n=10, m=4)
    for k in range(7):
        a = k * tau / 7 + R(-.3, .3)
        lean = R(.15, .45)
        m.cone(.15 * cos(a), .15 * sin(a), .05, .14, .01, R(.6, 1.5), "a7f0ff" if k % 2 else "c9f6ff", tilt_y=lean * cos(a), tilt_x=-lean * sin(a), n=5)
    m.ball(0, 0, .3, .1, GLOWC, 6, 4)


def mushroom_lamp(m):
    m.lathe([(0, .22, .22), (.12, .18, .18), (.3, .08, .08), (2.0, .07, .07), (2.1, .1, .1)], STALK, 10)
    for z in (.6, 1.2):
        m.band(z, .09, .09, .05, GOLD, n=10)
    m.lathe([(2.05, .05, .05), (2.1, .7, .7), (2.3, .65, .65), (2.55, .4, .4), (2.66, .05, .05)], CAP2, 14)
    m.lathe([(2.02, .45, .45), (2.08, .05, .05)], LAMPY, 12)
    for k in range(7):
        a = k * tau / 7
        m.oval(.45 * cos(a), .45 * sin(a), 2.42, .09, .09, .04, NACRE, n=6, m=3)


def tube_grass(m):
    for k in range(8):
        x, y = R(-.3, .3), R(-.3, .3)
        h = R(.45, 1.0)
        m.lathe([(0, .05, .05, y, x), (h, .06, .06, y, x * 1.1)], CORAL if k % 3 else PEACH, 8)
        m.lathe([(h, .045, .045, y, x * 1.1), (h - .1, .03, .03, y, x * 1.1)], "6b2a2a", 8)


def float_rock(m):
    m.oval(0, 0, 0, 1.6, 1.3, .9, "4a4060", n=9, m=5)
    m.oval(.2, .1, .72, 1.4, 1.1, .3, MOSS2, n=9, m=4)
    m.cone(0, 0, -.6, .9, .05, -1.3, "4a4060", n=7)
    for k in range(4):
        a = k * tau / 4 + .4
        m.cone(.7 * cos(a), .6 * sin(a), .7, .18, .01, .6, "a7f0ff", n=5)
    for k in range(5):
        a = k * tau / 5
        m.strand([(.8 * cos(a), .6 * sin(a), -.3, .03), (.9 * cos(a), .7 * sin(a), -.9, .02), (.85 * cos(a), .65 * sin(a), -1.4, .01)], "3f8f5a", 4)


for key, fn in [("BulbPlant", bulb_plant), ("SpiralFern", spiral_fern), ("CrystalShrub", crystal_shrub), ("MushroomLamp", mushroom_lamp),
                ("TubeGrass", tube_grass), ("FloatRock", float_rock)]:
    template(key, fn)

# ================================================================================================
# the settlement (one mesh)
# ================================================================================================
m = Builder()
places = book["places"]


def place(key, x, z, w, d, h, ang=0.):
    places[key] = [x, 0, z]
    book["footprints"].append([key, x, z, w, d, h, round(ang, 3)])


# --- plaza: three rings of mosaic tiles with grout, kerbs, central pod fountain ---
for r0, r1, n, cols in [(7.5, 14, 12, (PAVE, PAVE2)), (14, 22, 20, (PAVE, PAVE3, PAVE)), (22, 30, 28, (PAVE2, PAVE))]:
    for k in range(n):
        a0, a1 = (k + .04) * tau / n, (k + .96) * tau / n
        steps = max(2, int((a1 - a0) * r1 / 2))
        rows = []
        for z_ in (0, .06):
            inner = [P((r0 + .08) * cos(a0 + (a1 - a0) * j / steps), (r0 + .08) * sin(a0 + (a1 - a0) * j / steps), z_) for j in range(steps + 1)]
            outer = [P((r1 - .08) * cos(a0 + (a1 - a0) * j / steps), (r1 - .08) * sin(a0 + (a1 - a0) * j / steps), z_) for j in range(steps + 1)]
            rows.append(outer + inner[::-1])
        m.surface(rows, cols[k % len(cols)])
m.lathe([(0, 30.4, 30.4), (.04, 30.4, 30.4)], GROUT, 64)
m.lathe([(0, 31.1, 31.1), (.16, 31.1, 31.1), (.16, 30.4, 30.4), (0, 30.4, 30.4)], KERB, 64)
m.lathe([(0, 46, 46), (.045, 46, 46), (.045, 40, 40), (0, 40, 40)], PAVE, 72)
for k in range(72):
    a = k * tau / 72
    m.box(*P(43 * cos(a), 43 * sin(a), .05), 6, .06, .01, GROUT, tilt_z=-a)
# the arrival pod: the lifeboat everyone came down in, now a fountain
m.lathe([(0, 7.4, 7.4), (.7, 7.4, 7.4), (.8, 7.0, 7.0), (.75, 6.6, 6.6), (.3, 6.6, 6.6)], KERB, 40)
m.lathe([(.55, 6.65, 6.65), (.6, 6.65, 6.65)], "6fc3e8", 40)
m.oval(*P(0, 0, 2.3), 3.0, 3.0, 2.6, HULL, tilt_y=.25, n=20, m=10)
for k in range(10):
    a = k * tau / 10
    porthole(m, *P(3.0 * cos(a), 3.0 * sin(a))[:2], 2.6, facing_yaw(cos(a), -sin(a)), .32, BRASS, lit=GLOWC)
for z_, r in ((1.4, 2.95), (3.6, 2.5)):
    m.band(z_, r, r, .1, HULL2, n=24)
m.oval(*P(0, 0, 5.0), .55, .55, .4, GLOWC, n=10, m=5)
m.lathe([(4.6, .5, .5), (4.9, .62, .62), (5.0, .3, .3)], BRASS, 12)
for k in range(5):
    a = k * tau / 5 + .3
    m.strand([(*P(2.6 * cos(a), 2.6 * sin(a), 2.0), .22), (*P(4.6 * cos(a), 4.6 * sin(a), 1.2), .2), (*P(5.6 * cos(a), 5.6 * sin(a), .3), .16)], RUST, 6)
    for j in range(6):
        t = j / 5
        m.ball(*P((3.2 + t * 2.6) * cos(a + .5), (3.2 + t * 2.6) * sin(a + .5), 4.2 - 4 * (t - .2) ** 2), .08, GLASS, 6, 4)
place("pod", 0, 0, 12, 12, 4)

# benches round the plaza, with a glow strip underneath
for k in range(8):
    a = k * tau / 8 + tau / 16
    x, z = 26.5 * cos(a), 26.5 * sin(a)
    y, (cx, cy) = toward_centre(x, z), P(x, z)[:2]
    obox(m, cx, cy, .45, y, 0, 0, 2.6, .7, .1, WOOD)
    obox(m, cx, cy, .55, y, 0, -.32, 2.6, .1, .55, WOOD)
    for s in (-1, 1):
        obox(m, cx, cy, 0, y, s * 1.1, 0, .14, .6, .45, INK)
    obox(m, cx, cy, .02, y, 0, 0, 2.2, .4, .03, GLOWC)

# market stalls with striped canopies and glowing fruit
for k, (a, stripe) in enumerate([(.4, CORAL), (2.0, MINT), (3.7, BUTTER), (5.2, LILAC)]):
    x, z = 18 * cos(a), 18 * sin(a)
    y, (cx, cy) = toward_centre(x, z), P(x, z)[:2]
    obox(m, cx, cy, 0, y, 0, 0, 2.8, 1.2, 1.0, WOOD)
    obox(m, cx, cy, 1.0, y, 0, 0, 2.9, 1.3, .08, DARKWOOD)
    for s in (-1, 1):
        obox(m, cx, cy, 0, y, s * 1.35, -.55, .1, .1, 2.6, INK)
        obox(m, cx, cy, 0, y, s * 1.35, .55, .1, .1, 2.3, INK)
    for j in range(6):
        obox(m, cx, cy, 2.35 + (.12 if j % 2 else 0), y, -1.25 + j * .5, 0, .5, 1.6, .1, stripe if j % 2 else NACRE)
    for j in range(9):
        wx, wy = turn(y, -1.1 + (j % 5) * .55, -.2 + (j // 5) * .35)
        m.ball(cx + wx, cy + wy, 1.2, .14, [GLOWY, GLOWP, GLOWG][j % 3], 8, 5)
    signboard(m, ["FRUIT (PROBABLY)", "SPARE PARTS", "HATS FOR ANY HEAD", "SOUVENIRS OF EARTH"][k], cx, cy, 2.95, y, 2.4, .32,
              board=INK, ink=CREAM, rim=stripe, size=.16, out=.62)

# signpost and notice board by the north entrance
x, z = 9, -32
m.rod(P(x, z, 0), P(x, z, 4.4), .09, INK)
m.ball(*P(x, z, 4.5), .16, GLOWY, 8, 5)
for k, (word, target) in enumerate([("CAFE", (-46, -32)), ("BUREAU", (46, -32)), ("LANDING PAD", (-76, -118)), ("HOME (ANY)", (60, 70))]):
    dx, dz = target[0] - x, target[1] - z
    L = hypot(dx, dz)
    ux, uz = dx / L, dz / L
    arm = facing_yaw(ux, -uz) + pi / 2
    h = 3.8 - k * .42
    cx, cy = P(x + ux * .95, z + uz * .95)[:2]
    obox(m, cx, cy, h - .16, arm, 0, 0, 1.9, .07, .32, [CORAL, MINT, BUTTER, LILAC][k])
    lettering(m, word, cx, cy, h, arm, .17, INK, fit=1.55, out=.035)
    lettering(m, word, cx, cy, h, arm + pi, .17, INK, fit=1.55, out=.035)
place("signpost", x, z, 1, 1, 4)
x, z = -9, -33
for s in (-1, 1):
    m.rod(P(x + s * 1.5, z, 0), P(x + s * 1.5, z, 2.9), .07, DARKWOOD)
y = facing_yaw(0, 1)
cx, cy = P(x, z)[:2]
signboard(m, "COMMUNITY NOTICES", cx, cy, 2.65, y, 3.3, .42, board=INK, ink=SIGNY, rim=GOLD, size=.2)
obox(m, cx, cy, .9, y, 0, 0, 3.0, .08, 1.4, "c9a37a")
for k, (col, word) in enumerate([(NACRE, "LOST: ONE\nMOON"), (BUTTER, "CHOIR\nTUES"), (MINT, "TABLE\nFOR HIRE"), ("ffd0e0", "WHO TOOK\nGRAVITY?"), (NACRE, "WELCOME\nNEW FOLKS")]):
    obox(m, cx, cy, 1.05 + (k % 2) * .5, y, -1.15 + k * .57, .06, .46, .02, .55, col)
    for i, line in enumerate(word.split("\n")):
        lettering(m, line, *turn_at(cx, cy, y, -1.15 + k * .57, 0), 1.45 + (k % 2) * .5 - i * .13, y, .08, INK, fit=.4, out=.075, depth=.01)
place("notices", x, z, 3.4, .6, 2.6)


# --- paths ---
def ribbon(points, width, col, y=.04, edge=KERB):
    for (ax, az), (bx, bz) in zip(points, points[1:]):
        dx, dz = bx - ax, bz - az
        L = hypot(dx, dz)
        nx, nz = -dz / L * width / 2, dx / L * width / 2
        rows = [[P(ax + nx, az + nz, h), P(bx + nx, bz + nz, h), P(bx - nx, bz - nz, h), P(ax - nx, az - nz, h)] for h in (0, y)]
        m.surface(rows, col)
        yaw_ = facing_yaw(dx, -dz)
        for s in (-1, 1):
            k = (width / 2 + .1) / (width / 2) * s
            m.box(*P((ax + bx) / 2 + nx * k, (az + bz) / 2 + nz * k, .06), .2, L, .12, edge, tilt_z=yaw_)
        for j in range(1, int(L / 2.5)):
            t = j * 2.5 / L
            m.box(*P(ax + dx * t, az + dz * t, y + .005), width * .96, .05, .01, GROUT, tilt_z=yaw_)
    book["paths"].append([[round(x, 1), round(z, 1)] for x, z in points])


ribbon([(0, -160), (0, -46)], 6, PAVE)
for a in range(0, 360, 45):
    t = radians(a + 22.5)
    ribbon([(cos(t) * 46, sin(t) * 46), (cos(t) * 80, sin(t) * 80)], 3.2, PAVE)
for k in range(26):
    a, r = R(0, tau), R(50, 125)
    rr = R(3, 7)
    m.oval(*P(r * cos(a), r * sin(a), .0), rr, rr * R(.7, 1), .05, MOSS if k % 2 else MOSS2, n=10, m=2)

# --- gate: a twisting double hoop, lettered on the outside ---
for side, col in [(0, PAVE3), (.7, LILAC)]:
    m.strand([(*P(cos(k / 32 * pi) * 7.5, -150 + side + sin(k / 32 * pi * 3) * .5, sin(k / 32 * pi) * 9.5 + .2), .42) for k in range(33)], col, 8)
for s in (-1, 1):
    m.lathe([(0, .9, .9, 150, s * 7.5), (.6, .9, .9, 150, s * 7.5), (.7, .7, .7, 150, s * 7.5)], KERB, 10)
    m.ball(*P(s * 7.5, -150, 1.1), .35, GLOWC, 8, 5)
signboard(m, "LITTLE ELSEWHERE", *P(0, -150.6)[:2], 7.6, facing_yaw(0, 1), 9.6, 1.4, board=INK, ink=SIGNY, rim=PAVE3, size=.9)
signboard(m, "RESETTLEMENT QUARTER  *  ALL WORLDS WELCOME", *P(0, -150.6)[:2], 6.35, facing_yaw(0, 1), 8.0, .5, board=INK, ink=NACRE, rim=LILAC, size=.27)
for s in (-1, 1):
    m.rod(P(s * 4.4, -150.4, 8.3), P(s * 4.4, -150.4, 9.6), .06, INK)
place("gate", 0, -150, 17, 2, 10)


# --- businesses ---------------------------------------------------------------------------------
def cafe(x, z):
    """Gravity Optional: an inverted cone balanced on a pedestal, with floating tables."""
    yaw = toward_centre(x, z)
    cx, cy = P(x, z)[:2]
    m.lathe([(0, 4.4, 4.4, cy, cx), (.9, 4.4, 4.4, cy, cx), (1.0, 4.1, 4.1, cy, cx)], CORAL, 24)
    m.lathe([(1.0, 1.7, 1.7, cy, cx), (2.4, 1.4, 1.4, cy, cx), (3.0, 2.4, 2.4, cy, cx)], BUTTER, 24)
    rows = [(3.0, 2.4), (5.0, 4.6), (7.0, 6.4), (9.0, 7.6), (9.6, 7.9), (10.2, 7.9), (10.6, 6.8), (10.9, .1)]
    for k, ((z0, r0), (z1, r1)) in enumerate(zip(rows, rows[1:])):
        m.lathe([(z0, r0, r0, cy, cx), (z1, r1, r1, cy, cx)], BUTTER if k % 2 else "f2c64f", 24)
    for k in range(12):
        a = k * tau / 12
        porthole(m, cx + cos(a) * 6.85, cy + sin(a) * 6.85, 7.6, facing_yaw(cos(a), sin(a)), .55, CORAL, lit=WARM)
    for k in range(24):
        a = k * tau / 24
        m.box(cx + 8.0 * cos(a), cy + 8.0 * sin(a), 10.0, .9, .25, .4, CORAL if k % 2 else NACRE, tilt_z=a)
    door(m, *turn_at(cx, cy, yaw, 0, 1.5), 1.0, yaw, 1.2, 1.9, col=CORAL)
    signboard(m, "GRAVITY OPTIONAL", *turn_at(cx, cy, yaw, 0, 5.75), 6.0, yaw, 4.6, .8, board=INK, ink=SIGNY, rim=CORAL)
    signboard(m, "WEIGHTLESS LATTE  $6", *turn_at(cx, cy, yaw, 0, 4.5), .55, yaw, 2.6, .42, board="2b4a42", ink=NACRE, rim=GOLD, size=.18)
    for k in range(4):
        a = yaw + (k - 1.5) * .6
        tx, ty = turn_at(cx, cy, a, 0, 8.6)
        hover = .25 + .2 * (k % 2)
        m.lathe([(.95 + hover, .7, .7, ty, tx), (1.05 + hover, .7, .7, ty, tx), (1.05 + hover, .1, .1, ty, tx)], NACRE, 14)
        m.lathe([(.8 + hover, .45, .45, ty, tx), (.86 + hover, .45, .45, ty, tx)], GLOWC, 12)
        m.lathe([(1.05 + hover, .09, .09, ty, tx), (1.22 + hover, .11, .11, ty, tx), (1.22 + hover, .085, .085, ty, tx)], CORAL, 8)
        for s in (-1, 1):
            sx, sy = turn_at(tx, ty, a, s * 1.0, 0)
            m.lathe([(.4 + hover, .28, .28, sy, sx), (.48 + hover, .28, .28, sy, sx)], MINT, 10)
            m.lathe([(.3 + hover, .18, .18, sy, sx), (.34 + hover, .18, .18, sy, sx)], GLOWC, 10)
    for k in range(7):
        a = k * tau / 7
        h = 4.2 + (k % 3) * 1.4
        lx, ly = cx + 9.6 * cos(a), cy + 9.6 * sin(a)
        m.lathe([(h, .3, .3, ly, lx), (h + .55, .4, .4, ly, lx), (h + .55, .32, .32, ly, lx)], NACRE, 10)
        m.lathe([(h - .15, .22, .22, ly, lx), (h, .28, .28, ly, lx)], LAMPY, 10)
    place("cafe", x, z, 9, 9, 10, yaw)


def bureau(x, z):
    """Lost in Translation: a spiral of offset storeys with speech-bubble greetings."""
    yaw = round(toward_centre(x, z) / (pi / 2)) * (pi / 2)
    cx, cy = P(x, z)[:2]
    words = ["HELLO", "HOLA", "SALUT", "CIAO", "HALLO", "OLA", "HEJ", "AHOJ"]
    for i in range(8):
        t = i * .5
        sx, sy = cx + (cos(t) - 1) * 1.5, cy + sin(t) * 1.5
        w = 6.6 - i * .38
        m.box(sx, sy, 1.3 + i * 2.6, w, w, 2.5, [MINT, LILAC, NACRE][i % 3])
        m.box(sx, sy, 2.6 + i * 2.6, w + .3, w + .3, .14, INK)
        for side in range(4):
            sy_ = yaw + side * pi / 2
            fx, fy = turn(sy_, 0, w / 2)
            if side == 0 and i == 0:
                continue
            window(m, sx + fx, sy + fy, .65 + i * 2.6, sy_, w * .42, 1.25, frame=INK, lit=WARM if (i + side) % 3 else None, pane=PANE)
        by = yaw + (i % 4 - 1.5) * .9
        bx_, by_ = turn(by, 0, w * .62 + 1.0)
        m.oval(sx + bx_, sy + by_, 2.0 + i * 2.6, 1.05, .45, .62, CREAM, tilt_z=by, n=12, m=5)
        tx, ty = turn(by, -.45, w * .62 + .75)
        m.cone(sx + tx, sy + ty, 1.55 + i * 2.6, .22, .02, -.45, CREAM, n=6)
        lettering(m, words[i], sx + bx_, sy + by_, 2.0 + i * 2.6, by, .3, INK, fit=1.5, out=.42)
    door(m, *turn_at(cx, cy, yaw, 0, 3.3), 0, yaw, 1.5, 2.3, col="2f8f87")
    signboard(m, "LOST IN TRANSLATION", *turn_at(cx, cy, yaw, 0, 3.3), 3.15, yaw, 5.6, .7, board=INK, ink=SIGNC, rim=MINT)
    tx, ty = cx + (cos(3.5) - 1) * 1.5, cy + sin(3.5) * 1.5
    m.rod((tx, ty, 21.4), (tx, ty, 24.5), .08, INK)
    m.ball(tx, ty, 24.6, .3, GLOWC, 8, 5)
    place("bureau", x, z, 8, 8, 21, yaw)


def weather(x, z):
    """Pre-Owned Weather: a glass dome with its own little cloud and rain, and a weathervane."""
    yaw = toward_centre(x, z)
    cx, cy = P(x, z)[:2]
    m.lathe([(0, 8.2, 8.2, cy, cx), (.7, 8.2, 8.2, cy, cx), (.8, 7.8, 7.8, cy, cx)], VERD, 36)
    m.lathe([(.8, 7.7, 7.7, cy, cx), (3.4, 7.2, 7.2, cy, cx), (6.0, 5.8, 5.8, cy, cx), (7.8, 3.6, 3.6, cy, cx), (8.6, .1, .1, cy, cx)], GLASS, 36)
    for k in range(12):
        a = k * tau / 12
        m.strand([(cx + r * cos(a), cy + r * sin(a), h, .09) for r, h in [(7.75, .8), (7.25, 3.4), (5.85, 6.0), (3.65, 7.8), (.3, 8.6)]], VERD, 5)
    for h, r in [(3.4, 7.25), (6.0, 5.85)]:
        m.lathe([(h - .06, r + .03, r + .03, cy, cx), (h + .06, r + .03, r + .03, cy, cx)], VERD, 36)
    for i in range(11):
        m.ball(cx + R(-2.6, 2.6), cy + R(-2.6, 2.6), 5.4 + R(-.4, .5), R(.9, 1.6), "f4f6fb", 9, 6)
    for i in range(28):
        rx, ry = cx + R(-2.6, 2.6), cy + R(-2.6, 2.6)
        m.rod((rx, ry, 4.4), (rx, ry, R(1.4, 3.4)), .025, "7fb7e8", 4)
    m.lathe([(.8, 3.2, 3.2, cy, cx), (.9, 3.2, 3.2, cy, cx)], "6fc3e8", 24)
    for k in range(5):                                                         # jars of weather on shelves
        a = k * tau / 5 + .5
        jx, jy = cx + 5.4 * cos(a), cy + 5.4 * sin(a)
        m.box(jx, jy, 1.4, 1.4, 1.4, .1, WOOD, tilt_z=a)
        m.lathe([(1.45, .25, .25, jy, jx), (1.95, .25, .25, jy, jx), (2.05, .15, .15, jy, jx)], GLASS, 10)
        m.ball(jx, jy, 1.7, .16, [GLOWY, "f4f6fb", GLOWC, GLOWP, "9aa3ad"][k], 6, 4)
    m.rod((cx, cy, 8.6), (cx, cy, 10.6), .06, VERD)
    m.oval(cx + .5, cy, 10.2, .7, .08, .25, CORAL, n=8, m=3)
    m.cone(cx - .4, cy, 10.2, .25, .01, -.4, CORAL, tilt_y=pi / 2, n=6)
    for k in range(4):
        a = k * pi / 2
        m.rod((cx, cy, 9.7), (cx + .8 * sin(a), cy + .8 * cos(a), 9.7), .025, VERD, 4)
    obox(m, cx, cy, 0, yaw, 0, 8.6, 4.8, 1.8, 5.2, VERD)                       # entrance vestibule
    obox(m, cx, cy, 5.2, yaw, 0, 8.6, 5.2, 2.2, .2, INK)
    door(m, *turn_at(cx, cy, yaw, 0, 9.5), 0, yaw, 1.6, 2.5, col="2b4a42", step=PAVE)
    for s in (-1, 1):
        window(m, *turn_at(cx, cy, yaw, s * 1.7, 9.5), 1.0, yaw, .7, 1.6, frame=INK, lit=WARM)
    signboard(m, "PRE-OWNED WEATHER", *turn_at(cx, cy, yaw, 0, 9.5), 4.5, yaw, 4.6, .65, board=INK, ink=SIGNY, rim=GOLD)
    sx, sy = turn_at(cx, cy, yaw, 3.4, 10.2)
    m.rod((sx, sy, 0), (sx, sy, 1.3), .05, INK, 5)
    signboard(m, "TODAY: DRIZZLE\nONE CAREFUL OWNER", sx, sy, 1.75, yaw, 1.8, .8, board="2b4a42", ink=NACRE, rim=GOLD, size=.16)
    place("weather", x, z, 16, 16, 8, yaw)


def bakery(x, z):
    """Spore & Sons: a family of giant mushrooms with round windows and a bread rack outside."""
    yaw = toward_centre(x, z)
    cx, cy = P(x, z)[:2]
    for k0, (lx, ly, h, r, cap) in enumerate([(0, 0, 9, 6.5, CAP1), (-5.4, -3.6, 6, 4, CAP2), (5.0, -3.0, 5, 3.4, CAP1), (-2.5, -6.5, 4, 3, CAP2)]):
        sx, sy = turn_at(cx, cy, yaw, lx, ly)
        m.lathe([(0, r * .42, r * .42, sy, sx), (.4, r * .38, r * .38, sy, sx), (h * .7, r * .3, r * .3, sy, sx), (h, r * .26, r * .26, sy, sx)], STALK, 16)
        m.lathe([(h - .3, .2, .2, sy, sx), (h - .1, r, r, sy, sx), (h + r * .3, r * .92, r * .92, sy, sx), (h + r * .52, r * .55, r * .55, sy, sx), (h + r * .62, .05, .05, sy, sx)], cap, 20)
        m.lathe([(h - .32, r * .95, r * .95, sy, sx), (h - .22, r * .28, r * .28, sy, sx)], "f2dcc0", 20)
        for k in range(int(r * 2)):
            a = R(0, tau)
            rr = r * R(.35, .8)
            top = h + r * .3 + (r * .3) * (1 - rr / r) + r * .02
            m.oval(sx + rr * cos(a), sy + rr * sin(a), top, r * .1, r * .1, .1, NACRE, n=7, m=3)
        wy = yaw + (.9 if k0 % 2 else -.9) if k0 else yaw - .7
        fx, fy = turn(wy, 0, r * .34)
        porthole(m, sx + fx, sy + fy, h * .55, wy, .45, DARKWOOD, lit=WARM)
    mx, my = turn_at(cx, cy, yaw, -1.2, -1.8)
    m.box(mx, my, 13.0, .7, .7, 2.6, "8a5a40")
    for k in range(3):
        m.ball(mx + k * .2, my, 14.6 + k * .5, .35 + k * .12, "e9e9f0", 8, 5)
    door(m, *turn_at(cx, cy, yaw, 0, 2.5), 0, yaw, 1.5, 2.3, col=DARKWOOD)
    signboard(m, "SPORE & SONS", *turn_at(cx, cy, yaw, 0, 2.15), 4.4, yaw, 4.4, .85, board="7a3d20", ink=BUTTER, rim=CAP2, out=.2)
    signboard(m, "BAKERS SINCE THE LANDING", *turn_at(cx, cy, yaw, 0, 2.15), 3.65, yaw, 3.6, .36, board=CREAM, ink="7a3d20", rim=CAP2, size=.16, out=.2)
    for k in range(3):
        obox(m, cx, cy, .5 + k * .5, yaw, 3.4, 3.4, 2.4, .6, .06, WOOD)
        for j in range(4):
            lx, ly = turn(yaw, 2.5 + j * .55, 3.4)
            m.oval(cx + lx, cy + ly, .62 + k * .5, .22, .14, .1, LOAF, tilt_z=yaw, n=8, m=4)
    for s in (2.2, 4.6):
        obox(m, cx, cy, 0, yaw, s, 3.4, .08, .6, 1.6, DARKWOOD)
    for k in range(5):                                                         # striped awning over the rack
        obox(m, cx, cy, 2.2 + (.08 if k % 2 else 0), yaw, 2.4 + k * .48, 3.6, .48, 1.4, .08, CAP1 if k % 2 else CREAM)
    place("bakery", x, z, 11, 11, 9, yaw)


def hindsight(x, z):
    """Hindsight & Co.: a giant eye on tripod legs; the clock in its iris runs backwards."""
    yaw = toward_centre(x, z)
    cx, cy = P(x, z)[:2]
    for k in range(3):
        a = yaw + k * tau / 3 + pi / 3
        m.strand([(cx + 4.6 * cos(a), cy + 4.6 * sin(a), 0, .3), (cx + 3.4 * cos(a), cy + 3.4 * sin(a), 2.8, .26), (cx + 1.4 * cos(a), cy + 1.4 * sin(a), 5.6, .24)], VERD, 7)
        m.ball(cx + 4.6 * cos(a), cy + 4.6 * sin(a), .2, .5, BRASS, 8, 5)
        m.ball(cx + 3.4 * cos(a), cy + 3.4 * sin(a), 2.8, .36, BRASS, 8, 5)
    m.oval(cx, cy, 7.4, 4.6, 3.4, 3.1, "c9a0d8", tilt_z=yaw, n=20, m=10)
    fx, fy = turn(yaw, 0, 1.0)
    m.oval(cx + fx * 2.9, cy + fy * 2.9, 7.5, 2.4, .8, 2.2, "f8f8f0", tilt_z=yaw, n=16, m=7)
    m.oval(cx + fx * 3.45, cy + fy * 3.45, 7.5, 1.4, .3, 1.4, "5a3a8a", tilt_z=yaw, n=16, m=5)
    m.oval(cx + fx * 3.65, cy + fy * 3.65, 7.5, .62, .15, .62, INK, tilt_z=yaw, n=12, m=4)
    m.oval(cx + fx * 3.7 + turn(yaw, -.5, 0)[0], cy + fy * 3.7 + turn(yaw, -.5, 0)[1], 8.1, .22, .06, .22, "ffffff", tilt_z=yaw, n=8, m=3)
    for k in range(12):
        t = -k * tau / 12
        lx, ly = turn(yaw, 1.08 * cos(t), 3.72)
        m.box(cx + lx, cy + ly, 7.5 + 1.08 * sin(t), .08, .06, .24 if k % 3 else .4, GLOWY, tilt_z=yaw)
    for k in range(9):                                                         # lashes, top lid
        a = (k - 4) * .3
        lx, ly = turn(yaw, 2.8 * sin(a), 2.7)
        top = 7.4 + 2.5 * cos(a)
        lx2, ly2 = turn(yaw, 3.3 * sin(a), 3.0)
        m.rod((cx + lx, cy + ly, top), (cx + lx2, cy + ly2, top + .9 * cos(a)), .07, INK, 4)
    for k in range(9):                                                         # stair up to the hatch underneath
        obox(m, cx, cy, k * .45, yaw, 0, 5.4 - k * .48, 1.4, .5, .12, WOOD)
    for s in (-1, 1):
        m.rod(turn_at(cx, cy, yaw, s * .7, 5.5) + (1.0,), turn_at(cx, cy, yaw, s * .7, 1.6) + (4.9,), .04, BRASS, 4)
    m.oval(*turn_at(cx, cy, yaw, 0, 1.2), 4.35, .8, .8, .06, GLOWY, n=12, m=3)
    signboard(m, "HINDSIGHT & CO.", *turn_at(cx, cy, yaw, 0, 6.4), 2.0, yaw, 3.6, .6, board="5a3a8a", ink=SIGNY, rim=BRASS)
    signboard(m, "YOUR PAST, FORETOLD", *turn_at(cx, cy, yaw, 0, 6.4), 1.35, yaw, 3.0, .38, board=CREAM, ink="5a3a8a", rim=BRASS, size=.16)
    for s in (-1, 1):
        obox(m, cx, cy, 0, yaw, s * 1.7, 6.4, .1, .1, 2.3, INK)
    place("hindsight", x, z, 10, 9, 10, yaw)


def office(x, z):
    """Office of Arrivals & Ongoing Paperwork: a salvaged starship hull on blocks, with a queue."""
    cx, cy = P(x, z)[:2]
    rows = [(.2, -14), (3.2, -12), (4.6, -8), (5.0, 0), (4.6, 8), (3.4, 12), (1.4, 14)]
    m.surface([[(cx + r * cos(i * tau / 18) * .95, cy + y, 5.2 + r * sin(i * tau / 18) * .85) for i in range(18)] for r, y in rows], HULL)
    for y in range(-11, 13, 4):
        r = 5.0 - abs(y) * .07
        m.strand([(cx + r * .96 * cos(i * tau / 18), cy + y, 5.2 + r * .86 * sin(i * tau / 18), .05) for i in range(19)], HULL2, 4)
    for y in range(-10, 11, 3):
        for s in (-1, 1):
            porthole(m, cx + s * 4.6, cy + y, 6.2, facing_yaw(s, 0), .42, BRASS, lit=WARM)
    for y in (-9, 0, 9):
        m.cbox(cx, cy + y, 1.0, 6, 1.6, 2.0, RUST, .1)
        m.cbox(cx, cy + y, 2.05, 6.4, 1.8, .12, INK, .03)
    for y, col in ((14.2, GLOWC), (14.7, "4fa39a")):
        m.oval(cx, cy + y, 5.2, 1.0, .25, 1.0, col, n=12, m=4)
    yaw = facing_yaw(-1, 0)
    door(m, cx - 4.45, cy, 3.4, yaw, 1.5, 2.2, col=NAVY, round_top=False)
    for k in range(8):
        obox(m, cx - 4.45, cy, k * .42, yaw, 0, 4.4 - k * .46, 2.2, .5, .12, "8a8f99")
    for s in (-1, 1):
        m.rod((cx - 8.9, cy + s * 1.15, 1.0), (cx - 5.2, cy + s * 1.15, 4.3), .05, BRASS, 5)
    for s in (-1, 1):
        m.rod((cx - 16.4, cy + s * 4.6, 0), (cx - 16.4, cy + s * 4.6, 5.4), .12, INK, 6)
    signboard(m, "OFFICE OF ARRIVALS\n& ONGOING PAPERWORK", cx - 16.4, cy, 5.0, yaw, 9.0, 1.6, board=INK, ink=NACRE, rim=GOLD, size=.5)
    for k in range(6):
        px, py = cx - 10 - (k % 3) * 2.2, cy - 2.2 + (k // 3) * 4.4
        m.lathe([(0, .22, .22, py, px), (.08, .22, .22, py, px), (.1, .05, .05, py, px), (1.0, .05, .05, py, px), (1.08, .09, .09, py, px)], BRASS, 8)
    for row in (0, 1):
        py = cy - 2.2 + row * 4.4
        m.strand([(cx - 10, py, .95, .03), (cx - 11.1, py, .7, .03), (cx - 12.2, py, .95, .03), (cx - 13.3, py, .7, .03), (cx - 14.4, py, .95, .03)], CORAL, 4)
    m.cbox(cx - 8.2, cy + 3.6, .7, .6, .5, 1.4, CORAL, .05)
    signboard(m, "TAKE A\nNUMBER", cx - 8.2, cy + 3.86, 1.05, facing_yaw(0, 1), .55, .5, board=CREAM, ink=INK, rim=CORAL, size=.12)
    m.strand([(cx + 1, cy - 11, 9.0, .18), (cx + 2.5, cy - 13, 11.5, .14), (cx + 3.2, cy - 14, 13, .1)], VERD, 5)
    m.ball(cx + 3.2, cy - 14, 13.3, .45, GLOWP, 8, 5)
    place("office", x, z, 10.5, 29, 10)


cafe(-46, -32)
bureau(46, -32)
weather(-62, 10)
bakery(62, 8)
hindsight(0, 54)
office(0, -58)

# --- homes: eight odd dwellings on the outer ring, each with a name plaque and a front garden -------
OWNERS = {"stilts": "FENNIMAX", "pyramid": "TEEL", "walker": "GLIMM", "bubbles": "MOSSBRIGHT", "shell": "THE THRICE",
          "tube": "ZIP (OUT)", "basket": "H. ABODE", "lattice": "FACET"}
home_kinds = ["bubbles", "shell", "stilts", "pyramid", "lattice", "basket", "walker", "tube"]
for i, kind in enumerate(home_kinds):
    t = radians(i * 45 + 22.5)
    x, z = round(cos(t) * 88, 1), round(sin(t) * 88, 1)
    cx, cy = P(x, z)[:2]
    yaw = toward_centre(x, z)
    if kind == "bubbles":
        for lx, ly, zc, r, col in [(0, 0, 3.8, 4.6, LILAC), (4.4, -2, 2.6, 3, MINT), (-4.0, -2.4, 2.3, 2.7, NACRE), (1, -3.6, 7.6, 2.4, PEACH), (0, 0, 9.1, 2.0, LILAC)]:
            bx, by = turn_at(cx, cy, yaw, lx, ly)
            m.ball(bx, by, zc, r, col, 18, 11)
            fx, fy = turn(yaw, 0, r * .97)
            porthole(m, bx + fx, by + fy, zc + r * .15, yaw, r * .2, MOSS2, lit=WARM)
        door_at, dz_, w, d, h = 3.75, 0, 12, 11, 11
    elif kind == "shell":
        for k in range(30):
            a = k * .42
            r = .5 + k * .17
            m.oval(cx + cos(a) * r * .5, cy + sin(a) * r * .5, .4 + k * .24, 5.4 - k * .16, 5.4 - k * .16, .48, CORAL if k % 2 else NACRE, n=16, m=4)
        for k in range(3):
            a = yaw + (k - 1) * .7
            fx, fy = turn(a, 0, 4.6 - k * .6)
            porthole(m, cx + fx, cy + fy, 2.6 + k * 1.4, a, .5, RUST, lit=WARM)
        door_at, dz_, w, d, h = 5.1, 0, 11, 11, 7.6
    elif kind == "stilts":
        for k in range(4):
            a = k * tau / 4 + .4
            m.strand([(cx + cos(a) * 3.2, cy + sin(a) * 3.2, 0, .22), (cx + cos(a) * 2.4, cy + sin(a) * 2.4, 3.6, .2), (cx + cos(a) * 1.6, cy + sin(a) * 1.6, 7.2, .2)], VERD, 6)
        m.oval(cx, cy, 9, 4.1, 4.1, 2.6, BUTTER, n=18, m=8)
        m.lathe([(10.4, 4.4, 4.4, cy, cx), (11.9, 2.1, 2.1, cy, cx), (12.4, .1, .1, cy, cx)], CORAL, 18)
        for k in range(6):
            a = k * tau / 6
            porthole(m, cx + 4.0 * cos(a), cy + 4.0 * sin(a), 9.3, facing_yaw(cos(a), sin(a)), .45, CORAL, lit=WARM if k % 2 else None)
        for k in range(16):
            a = yaw + pi / 2 + k * .42
            m.box(cx + 2.4 * cos(a), cy + 2.4 * sin(a), k * .44 + .1, 1.4, .5, .1, WOOD, tilt_z=a)
        obox(m, cx, cy, 6.45, yaw, 0, 3.9, 2.6, 1.6, .15, WOOD)
        for s in (-1, 1):
            obox(m, cx, cy, 6.6, yaw, s * 1.25, 4.6, .06, .06, 1.0, INK)
        obox(m, cx, cy, 7.55, yaw, 0, 4.6, 2.56, .06, .06, INK)
        door_at, dz_, w, d, h = 3.45, 6.6, 9, 9, 12.4
    elif kind == "pyramid":
        def sq(s, hh):
            return [(cx + s * cos(j * tau / 4 + pi / 4 + yaw + pi / 2), cy + s * sin(j * tau / 4 + pi / 4 + yaw + pi / 2), hh) for j in range(4)]
        m.surface([sq(.7, 0), sq(1.1, 1.4), sq(6.8, 9)], INK)
        m.surface([sq(6.9, 9), sq(6.9, 9.3), sq(.1, 9.5)], PLUM)
        m.surface([sq(7.0, 8.9), sq(7.0, 9.05)], GLOWP)
        for k in range(4):
            a = yaw + k * pi / 2
            fx, fy = turn(a, 0, 2.95)
            window(m, cx + fx, cy + fy, 4.6, a, 1.6, 1.2, frame=GLOWP, lit=WARM)
        m.lathe([(0, 2.4, 2.4, cy, cx), (.15, 2.4, 2.4, cy, cx)], KERB, 16)
        door_at, dz_, w, d, h = 1.25, 0, 10, 10, 9.5
    elif kind == "lattice":
        for k in range(16):
            a, b_ = R(0, tau), R(0, tau)
            m.cone(cx + cos(a) * 1.2, cy + sin(a) * 1.2, 0, R(.7, 1.1), .03, R(6, 11.5), "a7f0ff" if k % 2 else "c9f6ff",
                   tilt_y=.25 * cos(b_), tilt_x=.25 * sin(b_), n=5)
        m.ball(cx, cy, 4, 1.4, GLOWC, 10, 7)
        door_at, dz_, w, d, h = 2.2, 0, 8, 8, 11
    elif kind == "basket":
        m.strand([(cx, cy, 0, .5), (cx, cy, 7, .4), (cx, cy, 14.5, .32)], VERD, 10)
        for k, (lx, ly, hh, col) in enumerate([(3.0, 0, 11, BUTTER), (-2.8, 1.2, 8, MINT), (.6, -3.0, 5.3, LILAC)]):
            px, py = turn_at(cx, cy, yaw, lx, ly)
            m.lathe([(hh, .2, .2, py, px), (hh + .3, 2.1, 2.1, py, px), (hh + 2.2, 2.3, 2.3, py, px), (hh + 2.6, 1.7, 1.7, py, px)], col, 16)
            for j in range(10):
                a = j * tau / 10
                m.rod((px + 2.12 * cos(a), py + 2.12 * sin(a), hh + .4), (px + 2.28 * cos(a), py + 2.28 * sin(a), hh + 2.1), .03, DARKWOOD, 3)
            m.rod((cx, cy, hh + 3.2), (px, py, hh + 2.6), .07, INK, 4)
            fx, fy = turn(yaw, 0, 2.22)
            porthole(m, px + fx, py + fy, hh + 1.4, yaw, .45, DARKWOOD, lit=WARM)
        for k in range(22):
            a = yaw + k * .45
            m.box(cx + 1.3 * cos(a), cy + 1.3 * sin(a), k * .48 + .1, 1.1, .4, .1, WOOD, tilt_z=a)
        door_at, dz_, w, d, h = .6, 0, 9, 9, 14
    elif kind == "walker":
        for s in (-1, 1):
            hx, hy = turn_at(cx, cy, yaw, s * 2.2, 0)
            kx, ky = turn_at(cx, cy, yaw, s * 2.6, .5)
            fx_, fy_ = turn_at(cx, cy, yaw, s * 2.0, .3)
            m.strand([(fx_, fy_, 0, .4), (kx, ky, 3.2, .34), (hx, hy, 6.2, .3)], HULL, 8)
            m.ball(kx, ky, 3.2, .5, HULL2, 8, 5)
            m.oval(fx_, fy_, .25, .8, 1.2, .3, INK, tilt_z=yaw, n=10, m=4)
        obox(m, cx, cy, 6.1, yaw, 0, 0, 6.2, 5.2, 3.4, HULL)
        obox(m, cx, cy, 9.5, yaw, 0, 0, 5.2, 4.2, .3, HULL2)
        window(m, *turn_at(cx, cy, yaw, -1.1, 2.6), 7.5, yaw, 2.4, 1.1, frame=INK, lit=GLOWC)
        for s in (-1, 1):
            m.ball(*turn_at(cx, cy, yaw, s * 3.15, 0), 8.0, .4, GLOWY, 8, 5)
        door_at, dz_, w, d, h = 2.6, 6.1, 7, 6, 9.8
    else:
        # tube: a horizontal pipe section lying across the view
        def ring(u, rad):
            return [(cx + cos(yaw) * u - sin(yaw) * rad * cos(j * tau / 18), cy + sin(yaw) * u + cos(yaw) * rad * cos(j * tau / 18), 3.3 + rad * sin(j * tau / 18)) for j in range(18)]
        m.surface([ring(-6, 3.3), ring(6, 3.3)], MINT)
        for u in (-6, -2, 2, 6):
            m.strand([(*p, .1) for p in ring(u, 3.38)] + [(*ring(u, 3.38)[0], .1)], VERD, 4)
        for s in (-1, 1):
            m.surface([ring(s * 6.05, .1), ring(s * 6.05, 3.2)], INK)
            fx, fy = turn(yaw, s * 4.0, 3.2)
            porthole(m, cx + fx, cy + fy, 3.9, yaw, .55, VERD, lit=WARM)
        door_at, dz_, w, d, h = 2.45, 0, 13, 7, 6.6
    dx, dy = turn(yaw, 0, door_at)
    door(m, cx + dx, cy + dy, dz_, yaw, 1.3, 2.2, col=[CORAL, INK, NAVY, GLOWP, "2f8f87", DARKWOOD, HULL2, VERD][i])
    px, py = turn_at(cx, cy, yaw, 2.2, max(door_at, 2.0) + 1.4)
    m.rod((px, py, 0), (px, py, 1.3), .05, INK, 5)
    signboard(m, OWNERS[kind], px, py, 1.6, yaw, 1.5, .5, board=CREAM, ink=INK, rim=BRASS, size=.16)
    book["homes"][kind] = [x, z]
    book["footprints"].append(["home_" + kind, x, z, w, d, h, round(yaw, 3)])
    for k in range(3):
        gx, gy = turn_at(cx, cy, yaw, -2.6 + k * .9, max(door_at, 2.0) + 1.6)
        m.lathe([(0, .35, .35, gy, gx), (.4, .4, .4, gy, gx), (.45, .3, .3, gy, gx)], RUST, 10)
        m.ball(gx, gy, .65, .28, [GLOWP, GLOWG, GLOWY][(i + k) % 3], 8, 5)

# --- landing pad with the newest arrivals' lander ---
x, z = -76, -118
cx, cy = P(x, z)[:2]
m.lathe([(0, 14, 14, cy, cx), (.1, 14, 14, cy, cx), (.1, 13.4, 13.4, cy, cx)], KERB, 48)
m.lathe([(.1, 13.4, 13.4, cy, cx), (.12, 13.4, 13.4, cy, cx)], "5a5868", 48)
m.lathe([(.12, 10, 10, cy, cx), (.14, 10, 10, cy, cx), (.14, 9.3, 9.3, cy, cx), (.12, 9.3, 9.3, cy, cx)], BUTTER, 48)
for k in range(12):
    a = k * tau / 12
    m.ball(cx + 12.2 * cos(a), cy + 12.2 * sin(a), .18, .22, GLOWG if k % 2 else GLOWY, 8, 4)
for k in range(3):
    a = k * tau / 3 + .3
    m.strand([(cx + cos(a) * 5.6, cy + sin(a) * 5.6, .1, .26), (cx + cos(a) * 4.4, cy + sin(a) * 4.4, 1.8, .22), (cx + cos(a) * 2.6, cy + sin(a) * 2.6, 3.4, .22)], RUST, 6)
    m.oval(cx + cos(a) * 5.6, cy + sin(a) * 5.6, .12, .7, .7, .14, INK, n=10, m=3)
m.lathe([(3.0, .6, .6, cy, cx), (3.6, 3.6, 3.6, cy, cx), (5.4, 3.8, 3.8, cy, cx), (7.2, 2.6, 2.6, cy, cx), (8.0, .6, .6, cy, cx), (8.3, .05, .05, cy, cx)], RUST, 20)
for zz, r in ((3.6, 3.65), (5.4, 3.85)):
    m.band(zz - .06, r, r, .12, "7a3d20", x_off=cx, y_off=cy, n=20)
for k in range(6):
    a = k * tau / 6
    porthole(m, cx + 3.75 * cos(a), cy + 3.75 * sin(a), 4.6, facing_yaw(cos(a), sin(a)), .36, BRASS, lit=WARM)
yaw = toward_centre(x, z)
fx, fy = turn(yaw, 0, 3.66)
m.box(cx + fx, cy + fy, 3.4, 1.4, .3, 1.6, GLOWC, tilt_z=yaw)
for k in range(8):
    obox(m, cx, cy, k * .34, yaw, 0, 9.2 - k * .7, 1.6, .8, .1, HULL)
lettering(m, "WELCOME", *turn_at(cx, cy, yaw, 0, 3.4), 6.0, yaw, .4, SIGNY, fit=2.6, out=.05)
signboard(m, "ARRIVALS PAD 2\nPLEASE WIPE ALL FEET", *turn_at(cx, cy, yaw, 0, 15.2), 1.4, yaw, 3.2, .8, board=INK, ink=NACRE, rim=BUTTER, size=.2)
for s in (-1, 1):
    m.rod(turn_at(cx, cy, yaw, s * 1.4, 15.1) + (0,), turn_at(cx, cy, yaw, s * 1.4, 15.1) + (1.0,), .05, INK, 5)
place("lander", x, z, 9, 9, 8.3)

# --- floating rock garden: plinth; the game bobs the rocks ---
x, z = 78, -116
cx, cy = P(x, z)[:2]
m.lathe([(0, 11, 11, cy, cx), (.25, 11, 11, cy, cx), (.3, 10.6, 10.6, cy, cx), (.3, 0, 0, cy, cx)], "5a5868", 36)
m.lathe([(.3, 10.4, 10.4, cy, cx), (.36, 10.4, 10.4, cy, cx)], MOSS2, 36)
for k in range(5):
    t = k * tau / 5
    book["rocks"].append([round(x + cos(t) * 6, 1), round(4 + k * 1.3, 1), round(z + sin(t) * 6, 1), round(R(.6, 1.1), 2)])
    m.lathe([(.36, .9, .9, cy - sin(t) * 6, cx + cos(t) * 6), (.5, .7, .7, cy - sin(t) * 6, cx + cos(t) * 6)], GLOWC, 12)
yaw = toward_centre(x, z)
sx, sy = turn_at(cx, cy, yaw, 0, 12.5)
signboard(m, "FLOATING ROCK GARDEN\nPLEASE DO NOT PUSH", sx, sy, 1.4, yaw, 3.6, .9, board=INK, ink=NACRE, rim=MOSS2, size=.22)
for s in (-1, 1):
    m.rod(turn_at(sx, sy, yaw, s * 1.6, 0) + (0,), turn_at(sx, sy, yaw, s * 1.6, 0) + (1.0,), .05, INK, 5)
places["rocks"] = [x, 0, z]

buildings = m.build_mesh("ElsewhereBuildings", coll)

# --- plant lots (key, x, z, scale, angle) ---
keep = [(0, 0, 34), (0, -100, 6)] + [(f[1], f[2], max(f[3], f[4]) * .75 + 3) for f in book["footprints"]]
pool = ["BulbPlant", "SpiralFern", "CrystalShrub", "TubeGrass", "BulbPlant", "SpiralFern", "TubeGrass"]
tries = 0
while len(book["lots"]) < 620 and tries < 30000:
    tries += 1
    x, z = R(-135, 135), R(-150, 135)
    if hypot(x, z) > 140 or any(hypot(x - a, z - b) < r for a, b, r in keep):
        continue
    if abs(x) < 6 and z < -40 or abs(hypot(x, z) - 43) < 5:
        continue
    if any(44 < x * cos(radians(a + 22.5)) + z * sin(radians(a + 22.5)) < 82 and abs(-x * sin(radians(a + 22.5)) + z * cos(radians(a + 22.5))) < 3
           for a in range(0, 360, 45)):
        continue
    book["lots"].append([random.choice(pool), round(x, 1), round(z, 1), round(R(.7, 1.5), 2), round(R(0, tau), 2)])
for a in range(0, 360, 30):
    t = radians(a + 15)
    book["lots"].append(["MushroomLamp", round(cos(t) * 32.5, 1), round(sin(t) * 32.5, 1), 1.0, 0])
for zz in range(-142, -50, 12):
    for s in (-1, 1):
        book["lots"].append(["MushroomLamp", s * 4.6, zz, .9, 0])
for a in range(0, 360, 45):
    t = radians(a + 22.5)
    for r in (55, 70):
        for s in (-1, 1):
            book["lots"].append(["MushroomLamp", round(cos(t) * r - sin(t) * 2.6 * s, 1), round(sin(t) * r + cos(t) * 2.6 * s, 1), .75, 0])

# ================================================================================================
# paint, export, save, previews
# ================================================================================================
everything = bodies + templates + [buildings]
kit.paint([k for o in everything for k in family(o) if k.type == "MESH"], tag="Elsewhere")
for mat in bpy.data.materials:
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    rgb = tuple(round(c, 3) for c in mat.diffuse_color[:3])
    for hexcode, power in EMIT.items():
        if rgb == tuple(round(c, 3) for c in npcs.hex_to_linear(hexcode)):
            bsdf.inputs["Emission Color"].default_value = (*mat.diffuse_color[:3], 1)
            bsdf.inputs["Emission Strength"].default_value = power
glass_materials()
strip_colors(everything)
export(DATA / "Aliens.glb", bodies + templates)
export(DATA / "Elsewhere.glb", [buildings])
(DATA / "Elsewhere.json").write_text(json.dumps(book, separators=(",", ":")))
print("residents", len(bodies), "lots", len(book["lots"]), "footprints", len(book["footprints"]), "faces", len(buildings.data.polygons))

for i, b in enumerate(bodies):
    b.location = (-26 + i * 4.2, 30, book["animals"][b.name[:-4]][0])
for k, t in enumerate(templates):
    t.location = (-26 + k * 4.5, 38, 0)
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE / "Elsewhere.blend"), compress=True)

if "--no-render" in sys.argv:
    raise SystemExit
kit.stage(sun=(52, 0, 145), strength=3.4, sky="b9c8d9", sky_strength=.85)
kit.HERE = Path(__file__).resolve().parent / "ElsewherePreview"
kit.HERE.mkdir(exist_ok=True)
lawn = Builder()
lawn.box(0, 0, -.05, 700, 700, .1, LAWN)
lawn_ob = lawn.build_mesh("Lawn", coll)
kit.paint([lawn_ob], tag="Lawn")
lot_mesh = {t.name: t.data for t in templates}
for t in templates:
    t.hide_render = True
for row in book["lots"]:
    ob = bpy.data.objects.new("lot", lot_mesh[row[0]])
    ob.location = P(row[1], row[2], 0)
    ob.scale = (row[3],) * 3
    ob.rotation_euler.z = row[4]
    coll.objects.link(ob)
for r in book["rocks"]:
    ob = bpy.data.objects.new("rock", lot_mesh["FloatRock"])
    ob.location = P(r[0], r[2], r[1])
    ob.scale = (r[3],) * 3
    coll.objects.link(ob)
views = [("overview", P(-40, -235, 120), P(0, 5, 0), 30), ("gate", P(6, -180, 4.5), P(0, -60, 5), 28),
         ("plaza", P(-22, -40, 6), P(14, 20, 4), 24), ("shops_east", P(16, -8, 3.5), P(52, -26, 6), 26),
         ("shops_west", P(-20, -2, 3.5), P(-56, -12, 5), 26), ("homes", P(52, 52, 4), P(80, 36, 6), 30), ("homes2", P(-30, 56, 4), P(-34, 84, 6), 30)]
only = [a[7:] for a in sys.argv if a.startswith("--view=")]
for name, eye_, look, lens in views:
    if not only or name in only:
        kit.shoot(name + ".png", eye_, look, lens=lens, size=(1600, 900))
if not only or "residents" in only:
    for i, b in enumerate(bodies):
        b.location = (400 + i * 4.2, 0, book["animals"][b.name[:-4]][0])
    pad = Builder()
    pad.box(415, 0, -.04, 60, 30, .08, PAVE)
    kit.paint([pad.build_mesh("Pad", coll)], tag="Pad")
    mid = 400 + 3.5 * 4.2
    kit.shoot("residents.png", (mid, 34, 3.2), (mid, 0, 1.4), lens=40, size=(1800, 800))
    for k, part in enumerate((range(0, 4), range(4, 8))):
        c = 400 + (part[0] + 1.5) * 4.2
        kit.shoot(f"residents_close_{k}.png", (c - 1.5, 9.5, 2.3), (c, 0, 1.5), lens=40, size=(1600, 900))
