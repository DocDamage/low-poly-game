"""1928 Avalon clothing on the standard resident body (same parts, pivots and palette slots as CityLife).

Adds one new part, <id>_Skirt, parented to the hips. Colour slots stay recolourable; the palette used
for each person is written to Avalon1928_Cast.palettes.json.
Run: blender --background --factory-startup --python-exit-code 1 --python tools/blender/Avalon1928/build_avalon1928_cast.py
"""
import json
import sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from avalon1928_kit import *

STOCKING = "c9a184"


def torso(m, col, w=.194):
    m.lathe([(-.04, w, .146), (.065, w + .004, .149), (.255, w + .004, .148), (.39, .218, .144), (.458, .196, .125), (.498, .104, .095)], col, 18)
    m.lathe([(.462, .088, .082), (.567, .075, .073)], SKIN, 14)


def collar(m, col=CREAM):
    for s in (-1, 1):
        m.box(s * .045, .108, .492, .075, .03, .05, col, tilt_y=radians(22) * s)


def chest(m, cfg):
    kind = cfg["outfit"]
    sleeve = COAT
    if kind == "suit":                                     # jacket, waistcoat, collar and tie
        torso(m, COAT)
        m.box(0, .137, .33, .15, .03, .27, CREAM)
        m.box(0, .142, .17, .16, .03, .2, (KNIT, 1.0))
        m.box(0, .155, .33, .044, .02, .22, TRIM)
        for s in (-1, 1):
            m.box(s * .092, .146, .33, .05, .03, .25, (COAT, .86), tilt_y=radians(-13) * s)
            m.box(s * .12, .15, .05, .09, .02, .03, (COAT, .8))
        m.box(-.13, .146, .36, .05, .02, .035, CREAM)
        collar(m)
        if cfg.get("chain"):
            m.strand([(-.08, .163, .17, .006), (0, .168, .14, .006), (.08, .163, .17, .006)], GOLD, 5)
    elif kind == "dress":                                  # straight bodice; the waist sits on the hips
        torso(m, COAT, .19)
        for s in (-1, 1):
            m.box(s * .055, .12, .455, .12, .04, .05, TRIM, tilt_y=radians(30) * s)
        m.box(0, .142, .36, .035, .02, .17, TRIM)
        if cfg.get("beads"):
            for k in range(13):
                a = pi * k / 12
                m.ball(.1 * cos(a), .15 + .012 * sin(a), .44 - .3 * sin(a), .014, CREAM, 6, 4)
    elif kind == "coat":                                   # wrap coat with a wide collar
        torso(m, COAT, .2)
        for s in (-1, 1):
            m.box(s * .07, .145, .38, .1, .045, .24, TRIM, tilt_y=radians(-18) * s)
        m.lathe([(.43, .18, .155), (.5, .165, .145), (.53, .11, .105)], TRIM, 14)
        m.ball(.06, .175, .16, .026, GOLD, 8, 4)
    elif kind == "uniform":
        torso(m, COAT)
        m.lathe([(.455, .115, .105), (.515, .1, .095)], COAT, 14)
        for k in range(4):
            for s in ((-1, 1) if cfg.get("double") else (0,)):
                m.ball(s * .062, .151, .07 + k * .1, .015, GOLD, 6, 4)
        m.band(.0, .202, .154, .045, INK, n=18)
        m.box(0, .158, .022, .06, .02, .045, GOLD)
        for s in (-1, 1):
            m.box(s * .1, .148, .33, .075, .02, .065, (COAT, .88))
        if cfg.get("badge"):
            m.oval(.1, .163, .39, .03, .008, .036, GOLD, n=8)
    else:
        sleeve = KNIT
        torso(m, KNIT)
        if kind == "overalls":
            m.lathe([(-.045, .203, .155), (.1, .206, .158)], COAT, 18)
            m.box(0, .15, .21, .23, .03, .25, COAT)
            m.box(0, .168, .24, .11, .012, .1, (COAT, .86))
            for s in (-1, 1):
                m.strand([(s * .1, .16, .33, .019), (s * .12, .1, .47, .019), (s * .09, -.08, .475, .019), (s * .05, -.152, .25, .019), (s * .05, -.155, .06, .019)], COAT, 5)
                m.ball(s * .1, .172, .32, .015, GOLD, 6, 4)
        elif kind == "apron":
            m.band(.0, .2, .153, .05, TRIM, n=18)
            m.box(0, .15, .2, .24, .025, .36, TRIM)
            for s in (-1, 1):
                m.strand([(s * .1, .155, .37, .014), (s * .1, .06, .495, .014), (0, -.1, .5, .014)], TRIM, 5)
            collar(m)
            m.box(0, .118, .44, .09, .05, .035, RED)
        else:                                              # shirt and braces
            for s in (-1, 1):
                m.strand([(s * .09, .152, -.02, .015), (s * .095, .15, .3, .015), (s * .1, .06, .485, .015), (s * .05, -.14, .3, .015), (s * .02, -.15, .0, .015)], COAT, 5)
            if cfg.get("sweater"):
                m.lathe([(.45, .14, .125), (.53, .105, .1)], KNIT, 14)
    if cfg.get("pad"):
        m.box(-.17, 0, .475, .2, .28, .05, CLAY, tilt_y=radians(24))
    if cfg.get("satchel"):
        m.box(.26, .02, -.06, .13, .36, .28, CLAY)
        m.box(.33, .02, .0, .02, .36, .16, (TEAK))
        m.strand([(.24, .02, .06, .016), (.06, .165, .3, .016), (-.15, .06, .475, .016), (-.02, -.155, .3, .016), (.24, -.05, .06, .016)], CLAY, 5)
    if cfg.get("camera"):                                  # Ruth's box Brownie
        m.box(0, .245, .12, .2, .15, .16, INK)
        m.box(0, .245, .21, .12, .03, .03, CLAY)
        for r, d, c in ((.052, .327, STEEL), (.036, .335, GOLD), (.024, .343, INK)):
            m.disc(0, d, .13, r, .02, c, n=10)
        m.ball(-.065, .325, .18, .014, GOLD, 6, 4)
        for s in (-1, 1):
            m.strand([(s * .09, .22, .2, .009), (s * .1, .13, .42, .009), (s * .07, -.06, .5, .009)], CLAY, 4)
    return sleeve


def hair_base(m, bob=False):
    m.oval(0, -.07, .275, .272, .194, .248, HAIR, n=14, m=8)
    for s in (-1, 1):
        if bob:
            m.oval(s * .236, .02, .2, .056, .15, .17, HAIR, tilt_y=.1 * s)
            m.oval(s * .2, .155, .13, .034, .04, .05, HAIR, tilt_y=-.6 * s)
        else:
            m.oval(s * .24, .064, .29, .038, .062, .105, HAIR, tilt_y=.14 * s)
    if bob:
        m.oval(0, -.13, .17, .235, .12, .15, HAIR, n=12)


def crown(m):
    m.lathe([(.325, .276, .236), (.425, .266, .226), (.51, .195, .168)], HAIR, 18)


def fringe(m):
    for k in range(7):
        x = (k - 3) * .062
        m.oval(x, .205 - 1.2 * x * x, .365, .04, .035, .06, HAIR, n=7, m=4)


def hat(m, cfg):
    h = cfg["hat"]
    hair_base(m, cfg.get("bob"))
    if h == "cloche":
        m.lathe([(.275, .315, .283, .012), (.3, .292, .255, .004), (.42, .288, .25), (.52, .24, .205), (.585, .13, .11)], TRIM, 22)
        m.band(.312, .297, .262, .058, COAT, n=22)
        m.oval(.285, .06, .345, .03, .07, .055, MARIGOLD if cfg.get("flower") else COAT, n=8)
    elif h == "fedora":
        m.lathe([(.318, .4, .385), (.338, .43, .42), (.35, .39, .37)], CLAY, 22)
        m.lathe([(.34, .285, .25), (.45, .275, .24), (.55, .225, .19), (.535, .12, .1)], CLAY, 20)
        m.band(.35, .291, .256, .06, INK, n=20)
    elif h == "trilby":
        m.lathe([(.325, .37, .345), (.345, .385, .36)], TRIM, 20)
        m.lathe([(.34, .28, .245), (.47, .26, .225), (.54, .19, .165)], TRIM, 18)
        m.band(.35, .286, .251, .05, INK, n=18)
    elif h == "boater":
        m.lathe([(.335, .4, .37), (.357, .4, .37)], STRAW, 22)
        m.lathe([(.35, .282, .248), (.53, .28, .246)], STRAW, 20)
        m.band(.358, .286, .252, .06, TRIM, n=20)
    elif h == "bowler":
        m.lathe([(.332, .34, .32), (.348, .37, .35), (.36, .335, .31)], INK, 20)
        m.lathe([(.345, .284, .25), (.46, .28, .245), (.56, .21, .185), (.6, .09, .08)], INK, 18)
    elif h == "flatcap":
        m.lathe([(.31, .283, .25, 0), (.36, .315, .29, .02), (.45, .3, .28, .025), (.53, .2, .19, 0)], TRIM, 18)
        m.oval(0, .24, .325, .2, .12, .022, TRIM, n=14, m=4)
        m.ball(0, .01, .535, .025, TRIM, 6, 4)
    elif h == "peaked":                                    # cabbies, police, railwaymen, postmen
        m.lathe([(.315, .284, .25), (.41, .288, .254)], (COAT, .8), 20)
        m.lathe([(.41, .29, .256), (.455, .345, .315, .01), (.52, .32, .29, .0), (.54, .1, .1)], COAT, 20)
        m.oval(0, .235, .318, .215, .12, .02, INK, n=14, m=4)
        m.oval(0, .268, .375, .042, .014, .042, GOLD, n=8)
    elif h == "pillbox":
        crown(m)
        m.lathe([(.44, .262, .228), (.6, .25, .218)], COAT, 16)
        m.band(.445, .267, .233, .03, GOLD, n=16)
        m.strand([(.262, 0, .46, .008), (.27, .06, .2, .008), (.16, .15, .02, .008), (0, .13, -.03, .008)], INK, 4)
    elif h == "scarf":
        m.lathe([(.29, .283, .25), (.41, .285, .25), (.51, .21, .18), (.555, .08, .07)], RED, 18)
        for s in (-1, 1):
            m.oval(s * .08, -.25, .27, .09, .035, .04, RED, tilt_y=.5 * s, n=7)
    elif h == "watchcap":
        m.lathe([(.31, .283, .248), (.42, .3, .265), (.54, .245, .21), (.6, .11, .1)], TRIM, 18)
        m.band(.31, .303, .266, .085, (TRIM, .84), n=18)
    elif h == "visor":
        crown(m)
        m.band(.335, .284, .248, .035, INK, n=18)
        m.oval(0, .245, .335, .225, .15, .016, OLIVE, n=16, m=4)
    elif h == "bow":
        crown(m)
        fringe(m)
        for s in (-1, 1):
            m.oval(s * .1, -.02, .56, .11, .035, .075, TRIM, tilt_y=.35 * s, n=8)
        m.ball(0, -.02, .55, .04, TRIM, 7, 4)
    elif h == "wide":                                      # summer straw with a silk band
        m.oval(0, 0, .345, .47, .43, .02, STRAW, n=22)
        m.lathe([(.35, .288, .25), (.47, .26, .22), (.53, .16, .14)], STRAW, 18)
        m.band(.356, .293, .256, .06, TRIM, n=18)
    else:
        crown(m)
        fringe(m)


def held(m, prop, s):
    """Props live in the right hand (s = -1) unless they pair with the left."""
    if s > 0:
        if prop == "papers":                               # stack under the newsboy's left arm
            for k in range(4):
                m.box(.03 + k * .03, .05, -.14, .025, .34, .26, CREAM if k % 2 else CANVAS)
        elif prop == "suitcase2":
            m.box(0, .02, -.5, .14, .42, .3, CLAY)
        return
    if prop == "papers":
        m.box(0, .08, -.42, .02, .24, .34, CREAM)
        for z, h in ((-.53, .05), (-.45, .02), (-.41, .02), (-.37, .02), (-.33, .02)):
            m.box(-.012, .08, z, .012, .2, h, INK)
    elif prop == "lantern":
        m.strand([(0, -.06, -.46, .01), (0, 0, -.32, .01), (0, .06, -.46, .01)], INK, 4)
        m.lathe([(-.7, .075, .075), (-.66, .075, .075)], RED, 10)
        m.lathe([(-.66, .055, .055), (-.54, .055, .055)], LAMPGLOW, 10)
        m.lathe([(-.54, .07, .07), (-.46, .03, .03)], RED, 10)
    elif prop == "ladle":
        m.rod((0, .05, -.42), (0, .05, .0), .014, CHROME, 5)
        m.oval(0, .08, -.45, .06, .06, .04, CHROME, n=8)
    elif prop == "bell":
        m.rod((0, 0, -.5), (0, 0, -.4), .014, CLAY, 5)
        m.box(0, .02, -.6, .16, .44, .32, "a3552f")
        for y in (-.14, .18):
            m.box(0, y, -.6, .17, .04, .33, GOLD)
        m.strand([(0, -.08, -.45, .014), (0, .02, -.38, .014), (0, .12, -.45, .014)], INK, 5)
    elif prop == "parasol":
        m.rod((0, .04, -.42), (0, .04, 1.72), .013, CLAY, 5)
        m.cone(0, .04, 1.42, .62, .04, .26, TRIM, n=10)
        m.cone(0, .04, 1.4, .63, .56, .05, CREAM, n=10)
    elif prop == "cane":
        m.rod((0, .04, -.94), (0, .04, -.26), .014, INK, 6)
        m.ball(0, .04, -.25, .03, GOLD, 7, 4)
    elif prop == "ice":
        m.cbox(0, .04, -.66, .3, .3, .34, ICE, .02)
        for k in (-1, 1):
            m.strand([(0, .04 + k * .05, -.3, .012), (0, .04 + k * .18, -.46, .012), (0, .04 + k * .155, -.62, .012)], INK, 5)
    elif prop == "marigolds":
        m.cone(0, .12, -.36, .03, .12, .2, CREAM, tilt_x=radians(-20), n=8)
        for k in range(7):
            a = k * tau / 6
            r = .07 if k < 6 else 0
            m.ball(r * cos(a), .19 + r * sin(a), -.12 + (.03 if k == 6 else 0), .048, MARIGOLD if k % 3 else GOLD, 7, 4)
            m.rod((0, .12, -.34), (r * cos(a), .19 + r * sin(a), -.14), .008, LEAF, 3)
    elif prop == "letters":
        for k in range(3):
            m.box(-.01 + k * .012, .1 + k * .012, -.27, .008, .2, .13, CREAM if k % 2 else CANVAS)
        m.box(.025, .16, -.24, .006, .035, .04, RED)
    elif prop == "oilcan":
        m.lathe([(-.42, .075, .075, .06), (-.34, .07, .07, .06), (-.28, .02, .02, .06)], CHROME, 10)
        m.rod((0, .06, -.29), (0, .26, -.14), .01, CHROME, 5)
    elif prop == "composing":                              # typesetter's composing stick
        m.box(0, .16, -.28, .1, .3, .025, CHROME)
        for k in range(8):
            m.box(0, .05 + k * .032, -.25, .07, .022, .05, STEEL if k % 2 else INK)
    elif prop == "hook":
        m.strand([(0, .03, -.26, .014), (0, .1, -.42, .014), (0, .2, -.43, .014), (0, .22, -.33, .008)], CHROME, 5)
    elif prop == "truncheon":
        m.rod((0, .0, -.26), (0, .34, -.3), .022, CLAY, 7)
    elif prop == "purse":
        m.box(0, .03, -.46, .05, .22, .13, TRIM)
        m.strand([(0, -.06, -.4, .008), (0, .03, -.29, .008), (0, .12, -.4, .008)], GOLD, 4)


def limbs(m, coll, tag, cfg, sleeve, parts):
    lady = cfg.get("skirt")
    short = cfg.get("rolled")
    for s, L in ((1, "L"), (-1, "R")):
        m.lathe([(.038, .042, .046), (.022, .066, .072), (-.035, .086, .092), (-.185, .076, .082), (-.28, .072, .076)], sleeve, 14)
        parts["Arm_" + L] = m.build_mesh(f"{tag}_Arm_{L}", coll)
        if short:
            m.lathe([(.015, .07, .074), (-.05, .074, .078), (-.07, .06, .064)], sleeve, 12)
            m.lathe([(-.06, .055, .058), (-.21, .046, .05)], SKIN, 10)
        else:
            m.lathe([(.015, .066, .07), (-.105, .068, .072), (-.205, .056, .06)], sleeve, 12)
            m.band(-.228, .058, .062, .028, TRIM if cfg["outfit"] in ("dress", "coat", "uniform") else CREAM, n=12)
        if cfg.get("garters"):
            m.band(-.02, .078, .082, .025, INK, n=12)
        m.oval(0, 0, -.281, .05, .059, .08, cfg.get("glove", SKIN), n=9, m=5)
        parts["Hand_" + L] = m.build_mesh(f"{tag}_Hand_{L}", coll)
        # what they carry is its own mesh ("Prop" in the game), so it can be
        # hidden, swapped or swung as a weapon apart from the hand
        held(m, cfg.get("prop"), s)
        if m.faces:
            m.build_mesh(f"{tag}_Prop", coll).parent = parts["Hand_" + L]
        if lady:
            m.lathe([(.05, .095, .105), (-.22, .085, .092), (-.376, .07, .076)], STOCKING, 12)
        elif cfg.get("knickers"):                          # plus fours, full at the knee
            m.lathe([(.072, .108, .126), (-.1, .116, .13), (-.3, .13, .14), (-.39, .12, .125)], PANTS, 14)
        else:
            m.lathe([(.072, .108, .126), (-.055, .108, .122), (-.22, .1, .11), (-.376, .094, .098)], PANTS, 14)
        parts["Thigh_" + L] = m.build_mesh(f"{tag}_Thigh_{L}", coll)
        if lady:
            m.lathe([(.036, .07, .076), (-.12, .072, .08), (-.335, .05, .054)], STOCKING, 12)
            m.oval(0, .055, -.38, .07, .14, .046, INK, n=12, m=6)
            m.band(-.335, .055, .06, .018, INK, n=10)
        elif cfg.get("knickers"):
            m.lathe([(.04, .118, .12), (-.06, .105, .108), (-.09, .075, .08)], PANTS, 14)
            m.lathe([(-.08, .076, .082), (-.335, .06, .064)], TRIM, 12)
            for z in (-.15, -.24):
                m.band(z, .074, .08, .02, CREAM, n=12)
            m.oval(0, .06, -.368, .082, .15, .058, CLAY, n=12, m=6)
        else:
            m.lathe([(.036, .094, .098), (-.14, .088, .09), (-.335, .084, .088)], PANTS, 14)
            if cfg.get("boots"):
                m.lathe([(-.13, .1, .104), (-.34, .092, .1)], INK, 12)
            m.oval(0, .06, -.368, .09, .156, .058, INK if not cfg.get("tan") else CLAY, n=12, m=7)
        parts["Calf_" + L] = m.build_mesh(f"{tag}_Calf_{L}", coll)


def skirt(m, kind):
    """Hem just below the knee. The sash sits on the hips, where 1928 put the waist."""
    if kind == "pleated":
        n = 36
        rows = []
        for z, r, q in ((.05, .203, .157), (-.03, .212, .17), (-.39, .275, .24)):
            rows.append([((r + (.014 if j % 2 else -.004) * (z < 0)) * cos(j * tau / n), (q + (.014 if j % 2 else -.004) * (z < 0)) * sin(j * tau / n), z) for j in range(n)])
        m.surface(rows, COAT)
        m.lathe([(-.39, .28, .245), (-.365, .28, .245)], TRIM, 36)
    elif kind == "tiered":                                 # dance frock with three fringe tiers
        m.lathe([(.05, .203, .157), (-.36, .235, .2)], COAT, 20)
        for k in range(3):
            for j in range(20):
                a = j * tau / 20
                m.box((.222 + k * .012) * cos(a), (.18 + k * .013) * sin(a), -.08 - k * .115, .055, .03, .115, TRIM if (j + k) % 2 else (COAT, .9), tilt_z=a + pi / 2)
    elif kind == "coat":
        m.lathe([(.05, .212, .167), (-.1, .225, .19), (-.42, .255, .225)], COAT, 20)
        m.box(.035, .205, -.2, .025, .03, .42, (COAT, .8), tilt_x=radians(8))
        m.lathe([(-.43, .268, .238), (-.36, .262, .232)], TRIM, 20)
        return
    elif kind == "jacket":                                 # short peplum for men's jackets
        m.lathe([(.05, .205, .16), (-.13, .222, .178)], COAT, 20)
        return
    elif kind == "apron":
        m.lathe([(.05, .203, .157), (-.39, .262, .225)], COAT, 20)
        m.box(0, .205, -.17, .3, .03, .4, TRIM, tilt_x=radians(8))
        return
    elif kind == "manapron":
        m.box(0, .165, -.17, .3, .03, .42, TRIM, tilt_x=radians(3))
        return
    m.lathe([(-.045, .214, .172), (.012, .212, .168)], TRIM, 20)
    m.oval(.17, .13, -.03, .05, .03, .045, TRIM, n=8)


def person(coll, tag, cfg):
    m, parts = Builder(), {}
    sleeve = chest(m, cfg)
    parts["Chest"] = m.build_mesh(f"{tag}_Chest", coll)
    npcs.build_face(m, cfg)
    hat(m, cfg)
    parts["Head"] = m.build_mesh(f"{tag}_Head", coll)
    limbs(m, coll, tag, cfg, sleeve, parts)
    kind = cfg.get("skirt") or cfg.get("hem")
    if kind:
        skirt(m, kind)
        parts["Skirt"] = m.build_mesh(f"{tag}_Skirt", coll)
    return parts


def pose(parts, right=None, left=None, hand=None, lhand=None, turn=0):
    def rot(key, a):
        if a:
            parts[key].rotation_euler = [radians(v) for v in a]
    rot("Arm_R", right)
    rot("Arm_L", left)
    rot("Hand_R", hand)
    rot("Hand_L", lhand)
    parts["Head"].rotation_euler.z = radians(turn)


HOLD = dict(right=(34, 10, 0), hand=(38, 0, 0))
DOWN = dict(right=(4, 8, 0), hand=(0, 0, 0))
WAVE = dict(left=(160, 48, 0), lhand=(20, 0, 0))

# id: (clothes, COAT, TRIM, PANTS, KNIT, skin, hair, pose)
CAST = {
    "A28_Ruth": (dict(outfit="coat", skirt="coat", hat="fedora", bob=True, camera=True, smile=True), "b44736", "7a2f2a", INK, CREAM, "f2b98f", "422938", dict(right=(30, 12, 0), hand=(55, 0, 0), left=(30, -12, 0), lhand=(55, 0, 0))),
    "A28_NightEngineer": (dict(outfit="overalls", hat="peaked", prop="lantern", stache=True, boots=True), "3b4c66", CREAM, "3b4c66", "8f9aa3", "ad6849", "9c9b95", dict(right=(22, 10, 0), hand=(-18, 0, 0))),
    "A28_KitchenOwner": (dict(outfit="apron", skirt="apron", hat="scarf", prop="ladle", smile=True, rolled=True), "5b6f52", CREAM, INK, "c98b5a", "e7a777", "462e27", HOLD),
    "A28_Bellhop": (dict(outfit="uniform", hat="pillbox", double=True, prop="bell", smile=True, hem="jacket"), RED, GOLD, NAVY, CREAM, "bf7651", "221d24", DOWN),
    "A28_Flapper": (dict(outfit="dress", skirt="tiered", hat="cloche", bob=True, beads=True, smile=True, prop="purse"), "3f8f86", GOLD, INK, CREAM, "ffc99c", "8a4220", WAVE),
    "A28_Boater": (dict(outfit="suit", hat="boater", prop="cane", stache=True, hem="jacket", tan=True), SAIL, NAVY, SAIL, "d9c49a", "f2b98f", "8a4220", DOWN),
    "A28_Banker": (dict(outfit="suit", hat="bowler", chain=True, stache=True, glasses="round", hem="jacket"), "3a3f4c", "7c4363", "3a3f4c", "7c4363", "edb18c", "ded2c4", dict(left=(20, -20, 0), lhand=(60, 40, 0))),
    "A28_Newsboy": (dict(outfit="shirt", hat="flatcap", knickers=True, prop="papers", smile=True, rolled=True, small=.82), CLAY, "6b5a45", "6b5a45", CREAM, "d88e61", "a34a28", dict(right=(160, -44, 0), hand=(10, 0, 0), left=(8, -26, 0))),
    "A28_Constable": (dict(outfit="uniform", hat="peaked", badge=True, stache=True, prop="truncheon", hem="jacket"), NAVY, NAVY, NAVY, CREAM, "935940", "221d24", DOWN),
    "A28_Iceman": (dict(outfit="overalls", hat="flatcap", prop="ice", pad=True, rolled=True, boots=True, beard=True), "46597a", "7a6a55", "46597a", "d8cbb0", "e7a777", "5e3a2e", DOWN),
    "A28_Dockhand": (dict(outfit="shirt", hat="watchcap", prop="hook", beard=True, sweater=True, boots=True), INK, NAVY, "5a4a3c", "7d8f99", "73432f", "221d24", HOLD),
    "A28_FlowerSeller": (dict(outfit="apron", skirt="apron", hat="wide", prop="marigolds", smile=True, bob=True), "6f8a5b", MARIGOLD, INK, CREAM, "bf7651", "462e27", HOLD),
    "A28_Postman": (dict(outfit="uniform", hat="peaked", satchel=True, prop="letters", smile=True, hem="jacket"), "66748a", "45526a", "45526a", CREAM, "ffc99c", "d49844", HOLD),
    "A28_Mechanic": (dict(outfit="overalls", hat="flatcap", prop="oilcan", rolled=True, smile=True), "8a6a45", "5d4a38", "8a6a45", "b9a98c", "ad6849", "221d24", HOLD),
    "A28_Traveler": (dict(outfit="coat", skirt="coat", hat="cloche", bob=True, prop="parasol", flower=True), "5a4a78", "cdb79b", INK, CREAM, "edb18c", "ded2c4", dict(right=(34, 34, 0), hand=(-36, -30, 0))),
    "A28_Typesetter": (dict(outfit="shirt", hat="visor", prop="composing", glasses="wire", garters=True, hem="manapron", tan=True), "4a3a30", "49505c", "5a5f6b", CREAM, "f2b98f", "5e3a2e", HOLD),
    "A28_Schoolgirl": (dict(outfit="dress", skirt="pleated", hat="bow", bob=True, smile=True, small=.74), NAVY, CREAM, INK, CREAM, "935940", "221d24", WAVE),
    "A28_Cabbie": (dict(outfit="suit", hat="peaked", smile=True, hem="jacket"), "8a5a34", RED, "4a3f38", "c9b48a", "ad6849", "342735", dict(left=(28, -10, 0), lhand=(50, 0, 0))),
}
IRISES = ["5684b5", "5f805c", "ae8050", "75564b", "779997"]


def build(coll):
    """Returns {id: hips empty}, with each person's preview palette stored for tint()."""
    out, pals = {}, {}
    for i, (tag, (cfg, coat, trim, pants, knit, skin, hair, stance)) in enumerate(CAST.items()):
        parts = person(coll, tag, cfg)
        hips = npcs.assemble_character(tag, parts, (0, 0), 0, coll)
        if "Skirt" in parts:
            parts["Skirt"].parent = hips
        pose(parts, **stance)
        k = cfg.get("small", 1)
        hips.scale = (k, k, k)
        hips.location.z = .798 * k
        out[tag] = hips
        pals[tag] = {SKIN: skin, HAIR: hair, COAT: coat, PANTS: pants, TRIM: trim, IRIS: IRISES[i % 5], KNIT: knit, WHISKERS: hair, BLUSH: "d88269"}
    return out, pals


def tint(cast, pals):
    for tag, hips in cast.items():
        paint(family(hips), pals[tag], tag)


def main():
    coll = fresh("Avalon1928_Cast")
    cast, pals = build(coll)
    report(cast.values())
    names = ["", "skin", "hair", "coat", "pants", "trim", "iris", "knit", "whiskers", "blush"]
    (HERE / "Avalon1928_Cast.palettes.json").write_text(json.dumps({t: {names[k]: v for k, v in p.items()} for t, p in pals.items()}, indent=1))
    export("Avalon1928_Cast")
    tint(cast, pals)
    ids = list(cast)
    stage(sun=(-48, 0, 25))
    floor()
    gallery("1928_cast", [[cast[t] for t in ids[k:k + 6]] for k in (0, 6, 12)], gap=.45, eye=(4, 46, 5), z=.98, lens=70, spacing=20, size=(1800, 800))
    save("Avalon1928_Cast")


if __name__ == "__main__":
    main()
