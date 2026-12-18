"""Expanded New Avalon police force: detectives, ranks, SWAT, state police, FBI and specialists.

Same parts, pivots and palette slots as CityLife and Avalon1928. Carried kit that should come off is a
separate <id>_Gear part on the hips. Colours per person are written to PoliceForce_Cast.palettes.json.
Run: blender --background --factory-startup --python-exit-code 1 --python tools/blender/PoliceForce/build_police_cast.py
"""
import json
import sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "Avalon1928"))
import avalon1928_kit as kit
from avalon1928_kit import *
import build_avalon1928_cast as old
HERE = kit.HERE = Path(__file__).resolve().parent            # the star import brings in the 1928 folder

SILVER, IVORY, BLUE, LENS, KEVLAR, WEB = "cfd6e2", "f3eee2", "245aa8", "1b2432", "23272f", "343a45"
SIGN = "f2c83a"
kit.EMISSIVE = ("7ff0ff",)


def slant(m, x, y, z, w, h, col, lean=0, d=.02):
    m.box(x, y, z, w, d, h, col, tilt_y=lean)


# ---------------------------------------------------------------- clothes
def chest(m, cfg):
    """Returns the sleeve colour."""
    kind = cfg["outfit"]
    sleeve = COAT
    if kind == "duty":                                       # shirt, tie, badge, duty belt
        old.torso(m, COAT)
        old.collar(m, (COAT, .86))
        m.box(0, .15, .3, .042, .02, .29, TRIM)
        m.box(0, .158, .3, .05, .012, .016, GOLD)
        for s in (-1, 1):
            m.box(s * .105, .146, .33, .08, .02, .07, (COAT, .86))
            m.box(s * .105, .158, .358, .084, .012, .02, (COAT, .76))
        badge(m, .105, .165, .395)
        m.box(-.105, .16, .395, .075, .012, .018, GOLD)
        belt(m)
        radio(m)
    elif kind == "dress":                                    # double-breasted command tunic
        old.torso(m, COAT, .198)
        m.box(0, .13, .42, .12, .03, .11, IVORY)
        m.box(0, .148, .42, .04, .02, .11, INK)
        for s in (-1, 1):
            m.box(s * .068, .148, .4, .05, .026, .17, (COAT, .84), tilt_y=radians(-20) * s)
            for k in range(3):
                m.ball(s * .055, .158, .09 + k * .085, .015, GOLD, 6, 4)
        badge(m, .115, .158, .37, 1.1)
        for k in range(cfg.get("ribbons", 2)):
            m.box(-.115, .156, .36 + k * .022, .085, .014, .018, (RED, GOLD, BLUE, IVORY)[k % 4])
        m.band(.0, .204, .157, .035, (COAT, .75), n=18)
        m.box(0, .162, .018, .05, .016, .04, GOLD)
    elif kind in ("suit", "raid"):
        old.torso(m, COAT)
        m.box(0, .138, .33, .15, .03, .29, IVORY if kind == "suit" else KNIT)
        if kind == "suit":
            m.box(0, .155, .32, .042, .02, .26, TRIM)
            old.collar(m, IVORY)
        for s in (-1, 1):
            m.box(s * .09, .148, .31, .05, .03, .29, (COAT, .86), tilt_y=radians(-11) * s)
        if kind == "raid":                                   # windbreaker with the agency on both sides
            m.lathe([(.44, .16, .14), (.515, .12, .112)], (COAT, .86), 14)
            m.box(0, -.148, .3, .33, .02, .13, COAT)
            m.text(cfg.get("sign", "FBI"), 0, -.164, .3, .15, SIGN, "-y", .3, .012)
            m.box(.115, .152, .36, .1, .02, .05, COAT)
            m.text(cfg.get("sign", "FBI"), .115, .168, .36, .05, SIGN, "+y", .09, .01)
        if cfg.get("pocket"):
            m.box(-.13, .15, .37, .05, .016, .03, IVORY)
        m.band(-.02, .2, .152, .03, INK, n=18)
        if cfg.get("beltbadge", True):
            badge(m, .1, .166, .0, .8)
    elif kind == "leather":                                  # open jacket over a shirt, zip and collar
        old.torso(m, KNIT)
        for s in (-1, 1):
            m.surface([[(s * x, y, z) for x, y in ((.07, .152), (.15, .135), (.215, .04), (.215, -.06), (.12, -.152), (0, -.16), (0, -.1), (.07, .1))] for z in (-.05, .25)], COAT)
            m.surface([[(s * x, y, z) for x, y in ((.07, .152), (.15, .135), (.228, .04), (.228, -.06), (.12, -.152), (0, -.16), (0, -.1), (.07, .1))] for z in (.25, .4)], COAT)
            m.box(s * .085, .155, .4, .07, .03, .12, (COAT, .82), tilt_y=radians(-18) * s)
            m.rod((s * .07, .156, -.04), (s * .07, .156, .34), .006, SILVER, 4)
        m.band(-.01, .203, .156, .03, INK, n=18)
        if cfg.get("chain"):
            m.strand([(-.07, .1, .49, .006), (-.03, .165, .34, .006), (0, .172, .24, .006), (.03, .165, .34, .006), (.07, .1, .49, .006)], SILVER, 4)
            badge(m, 0, .18, .2)
    elif kind == "trench":
        old.torso(m, COAT, .202)
        m.box(0, .142, .4, .12, .03, .17, IVORY)
        m.box(0, .158, .39, .04, .02, .17, TRIM)
        for s in (-1, 1):
            m.box(s * .085, .15, .36, .07, .035, .2, (COAT, .86), tilt_y=radians(-20) * s)
            for k in range(2):
                m.ball(s * .06, .165, .13 + k * .1, .015, INK, 6, 4)
        m.band(.02, .212, .165, .04, (COAT, .72), n=18)
        m.box(.02, .17, .04, .06, .016, .05, GOLD)
    elif kind == "vestknit":                                 # shirt sleeves, waistcoat, shoulder holster
        sleeve = KNIT
        old.torso(m, KNIT)
        m.lathe([(-.045, .2, .152), (.255, .2, .154), (.36, .208, .15)], COAT, 18)
        m.box(0, .155, .36, .09, .02, .12, KNIT)
        m.box(0, .163, .31, .042, .016, .2, TRIM)
        old.collar(m, KNIT)
        for s in (-1, 1):
            m.strand([(s * .13, .13, .2, .015), (s * .15, .1, .42, .015), (s * .12, 0, .49, .015), (s * .04, -.15, .34, .015)], CLAY, 5)
        m.box(.2, .04, .17, .05, .14, .1, CLAY)
        m.box(.2, .1, .22, .035, .05, .05, INK)
        m.band(-.04, .203, .156, .035, INK, n=18)
        badge(m, -.1, .17, -.02, .8)
    elif kind in ("swat", "fedtac", "riot"):
        old.torso(m, COAT)
        m.lathe([(.45, .13, .12), (.52, .1, .095)], COAT, 14)
        m.cbox(0, .0, .23, .4, .37, .38, TRIM, .035)         # plate carrier
        for s in (-1, 1):
            m.box(s * .13, 0, .44, .07, .32, .05, TRIM)
            m.box(s * .205, 0, .15, .03, .3, .15, WEB)
        for k in range(3):
            m.cbox((k - 1) * .1, .205, .12, .085, .06, .13, WEB, .012)
            m.box((k - 1) * .1, .24, .165, .087, .012, .03, (TRIM, .8))
        m.box(0, .19, .34, .3, .016, .085, KEVLAR)
        m.text(cfg["sign"], 0, .203, .34, .085, cfg.get("ink", IVORY), "+y", .26, .012)
        m.box(0, -.19, .3, .34, .016, .12, KEVLAR)
        m.text(cfg["sign"], 0, -.203, .3, .12, cfg.get("ink", IVORY), "-y", .31, .012)
        m.cbox(0, -.22, .12, .24, .09, .15, WEB, .02)
        belt(m, WEB)
        m.box(.215, .0, -.04, .05, .1, .17, WEB)
        m.cbox(-.14, .2, .37, .05, .05, .1, INK, .01)
        m.rod((-.155, .2, .4), (-.155, .2, .53), .006, INK, 4)
        if cfg.get("cross"):
            m.box(.1, .245, .12, .07, .012, .07, IVORY)
            m.box(.1, .253, .12, .052, .01, .017, RED)
            m.box(.1, .253, .12, .017, .01, .052, RED)
    elif kind == "bomb":                                     # blast suit, high collar
        m.lathe([(-.06, .235, .2), (.1, .26, .225), (.3, .27, .23), (.43, .24, .2), (.5, .19, .18)], COAT, 18)
        m.lathe([(.43, .24, .23, .01), (.6, .29, .27, .01), (.62, .25, .23, .01), (.5, .16, .15)], (COAT, .84), 18)
        m.cbox(0, .18, .23, .36, .12, .42, TRIM, .04)
        m.text("BOMB SQUAD", 0, .246, .36, .07, SIGN, "+y", .3, .012)
        for k in range(3):
            m.box(0, .245, .24 - k * .09, .3, .014, .016, (TRIM, .75))
        m.cbox(0, -.22, .25, .28, .12, .3, WEB, .03)
        m.cbox(0, .2, -.07, .24, .07, .2, TRIM, .03)
    elif kind == "csi":                                      # white coverall
        old.torso(m, COAT, .202)
        m.rod((0, .156, .0), (0, .15, .44), .009, SILVER, 4)
        m.lathe([(.44, .15, .14), (.53, .17, .16, -.02), (.55, .12, .12, -.02)], COAT, 14)
        m.box(0, -.15, .32, .34, .02, .11, BLUE)
        m.text("FORENSICS", 0, -.166, .32, .08, IVORY, "-y", .31, .012)
        badge(m, .1, .162, .36, .85)
        m.strand([(-.06, .12, .48, .008), (0, .168, .3, .008), (.06, .12, .48, .008)], INK, 4)
        m.box(0, .178, .25, .07, .012, .1, IVORY)
        m.box(0, .186, .27, .04, .006, .04, BLUE)
    marks(m, cfg)
    return sleeve


def badge(m, x, y, z, k=1.0):
    m.surface([[(x + u * .034 * k, y + d, z + v * .042 * k) for u, v in ((0, -1.1), (.75, -.5), (.95, .35), (.55, .8), (0, .65), (-.55, .8), (-.95, .35), (-.75, -.5))] for d in (-.01, .008)], GOLD)
    m.ball(x, y + .01, z, .012 * k, (TRIM, 1), 6, 4)


def belt(m, col=INK):
    m.band(-.012, .205, .157, .05, col, n=18)
    m.box(0, .162, .013, .055, .016, .045, SILVER)
    m.box(-.2, .03, -.03, .06, .1, .13, col)                 # holster
    m.box(-.2, .05, .05, .035, .06, .05, STEEL)
    m.box(.16, .12, .0, .07, .05, .065, col)
    m.box(.09, .155, .0, .045, .03, .06, col)


def radio(m):
    m.box(-.165, .1, .425, .045, .04, .06, INK)
    m.strand([(-.165, .1, .4, .006), (-.2, .07, .25, .006), (-.2, -.02, .05, .006)], INK, 4)


def marks(m, cfg):
    """Rank on the shoulders and collar: gold bars for lieutenant and captain, stars for chiefs."""
    rank = cfg.get("rank")
    if not rank and not cfg.get("boards"):
        return
    for s in (-1, 1):
        if cfg["outfit"] in ("duty", "dress"):
            m.box(s * .16, .0, .462, .12, .11, .022, (COAT, .74), tilt_y=-radians(17) * s)
        n = {"lieutenant": 1, "captain": 2, "chief": 3, "commissioner": 4}.get(rank, 0)
        for k in range(n):
            x = s * (.118 + k * (.032 if n > 2 else .042))
            z = .492 - (abs(x) - .118) * .3
            if n > 2:
                m.surface([[(x + r * cos(a * pi / 5 + .3), r * sin(a * pi / 5 + .3), z + d) for a, r in ((a, .019 if a % 2 else .009) for a in range(10))] for d in (-.01, .008)], GOLD)
                m.ball(s * (.035 + .024 * k), .143 - .004 * k, .478, .011, GOLD, 5, 3)
            else:
                m.box(x, .0, z, .024, .085, .014, GOLD, tilt_y=-radians(17) * s)
                m.box(s * (.04 + k * .026), .137, .488, .014, .014, .04, GOLD)


def chevrons(m, s, n, rockers=0, col=GOLD):
    """Stripes on the outside of the upper arm."""
    for k in range(n):
        z = -.08 - k * .026
        m.strand([(s * .078, -.045, z - .03, .0075), (s * .09, 0, z, .0075), (s * .078, .045, z - .03, .0075)], col, 4)
    for k in range(rockers):
        z = -.08 - n * .026 - .022 - k * .024
        m.strand([(s * .074, -.045, z + .006, .0075), (s * .086, 0, z - .02, .0075), (s * .074, .045, z + .006, .0075)], col, 4)


# ---------------------------------------------------------------- heads
def head(m, cfg):
    hat = cfg.get("hat", "crop")
    mask = hat in ("swat", "sniper") and cfg.get("mask", True)
    npcs.build_face(m, cfg)
    if mask:                                                 # balaclava leaves the eyes clear
        m.lathe([(-.01, .075, .078, .035), (.026, .16, .142, .033), (.088, .232, .191, .023), (.14, .262, .219, .014)], KEVLAR, 22)
        m.oval(0, .205, .12, .06, .045, .05, KEVLAR, n=10)
        m.oval(0, -.06, .26, .278, .2, .23, KEVLAR, n=14, m=8)
        for s in (-1, 1):
            m.oval(s * .252, 0, .17, .05, .05, .09, KEVLAR, n=9)
    elif hat not in GENERIC and hat not in ("bomb", "hood"):
        old.hair_base(m, cfg.get("bob"))
    if hat in GENERIC:
        npcs.add_headgear(m, dict(cfg, hat=hat))
        if hat == "cap" and cfg.get("captext"):
            m.box(0, .262, .425, .2, .02, .075, COAT, tilt_x=radians(14))
            m.text(cfg["captext"], 0, .28, .425, .075, SIGN, "+y", .18, .012)
    elif hat in ("swat", "sniper"):
        col = COAT if hat == "sniper" else TRIM
        m.lathe([(.3, .292, .258), (.38, .306, .272), (.48, .28, .25), (.56, .19, .17), (.585, .06, .05)], col, 18)
        m.band(.3, .3, .266, .03, (col, .75), n=18)
        for s in (-1, 1):
            m.box(s * .298, 0, .4, .024, .2, .04, WEB)
            m.oval(s * .285, -.01, .2, .045, .075, .08, WEB, n=9)
            m.strand([(s * .27, .05, .3, .008), (s * .19, .16, .06, .008), (0, .17, -.01, .008)], INK, 4)
        if hat == "swat":
            m.box(0, .275, .42, .07, .05, .07, WEB)
            if cfg.get("nvg"):
                for s in (-1, 1):
                    m.rod((s * .05, .27, .5), (s * .05, .4, .52), .034, INK, 8)
                    m.disc(s * .05, .405, .521, .026, .012, "3fae6a", n=8)
            else:                                            # goggles up on the shell
                m.cbox(0, .27, .42, .3, .06, .1, INK, .025)
                m.cbox(0, .298, .42, .26, .02, .07, "c98f3a", .015)
        else:
            for k in range(9):                               # scrim on the marksman's helmet
                a = k * 2.4
                m.oval(.24 * cos(a), .2 * sin(a), .42 + .03 * (k % 3), .06, .05, .035, OLIVE if k % 2 else "6f6a44", n=6, m=3)
    elif hat == "campaign":
        m.oval(0, 0, .35, .45, .42, .018, TRIM, n=22)
        m.lathe([(.35, .282, .248), (.45, .265, .235), (.56, .2, .19), (.59, .09, .12)], TRIM, 16)
        m.band(.356, .288, .254, .04, (COAT, .8), n=18)
        for s in (-1, 1):                                    # the pinched Montana crease
            m.oval(s * .12, .1, .53, .06, .09, .05, (TRIM, .84), tilt_y=-.7 * s, n=8)
        badge(m, 0, .262, .415, .95)
        m.strand([(-.25, .06, .33, .007), (-.17, .17, .05, .007), (0, .17, -.02, .007), (.17, .17, .05, .007), (.25, .06, .33, .007)], INK, 4)
    elif hat == "peaked":
        m.lathe([(.315, .284, .25), (.41, .288, .254)], (COAT, .62), 20)
        m.lathe([(.41, .29, .256), (.46, .35, .32, .01), (.53, .325, .295), (.55, .1, .1)], COAT, 20)
        m.oval(0, .235, .318, .215, .12, .02, INK, n=14, m=4)
        m.band(.35, .291, .257, .016, GOLD if cfg.get("rank") else SILVER, n=20)
        badge(m, 0, .285, .435, 1.15)
        if cfg.get("rank") in ("captain", "chief", "commissioner"):   # gold oak leaves on the peak
            for k in range(7):
                a = radians(40 + k * 100 / 6)
                m.oval(.17 * cos(a), .235 + .088 * sin(a), .336, .022, .013, .006, GOLD, tilt_z=a + .6, n=6, m=3)
    elif hat == "moto":
        m.lathe([(.28, .302, .268), (.4, .31, .276), (.5, .275, .245), (.58, .17, .15), (.6, .05, .05)], TRIM, 20)
        m.band(.36, .312, .278, .05, COAT, n=20)
        m.oval(0, .25, .33, .24, .12, .018, INK, n=14, m=4)
        badge(m, 0, .285, .43)
        for s in (-1, 1):
            m.oval(s * .285, 0, .22, .035, .08, .1, TRIM, n=9)
            m.strand([(s * .27, .04, .18, .008), (s * .15, .15, .03, .008), (0, .165, -.01, .008)], INK, 4)
    elif hat == "riot":
        m.lathe([(.28, .302, .268), (.4, .31, .276), (.5, .275, .245), (.58, .17, .15), (.6, .05, .05)], TRIM, 20)
        m.surface([[(r * .33 * cos(radians(a)), r * .31 * sin(radians(a)), z) for a in range(25, 156, 13)] for z, r in ((.44, 1.06), (.36, 1.13), (.3, 1.14))], ICE, closed=False, caps=False)
        for s in (-1, 1):
            m.oval(s * .285, 0, .22, .035, .08, .1, TRIM, n=9)
            m.disc(s * .318, .03, .37, .035, .03, SILVER, "x", 8)
        m.text("POLICE", 0, .3, .49, .06, IVORY, "+y", .22, .02)
    elif hat == "bomb":
        m.lathe([(-.03, .24, .23), (.05, .34, .31), (.25, .37, .34), (.42, .34, .31), (.56, .22, .2), (.6, .08, .07)], COAT, 18)
        m.cbox(0, .3, .22, .46, .1, .28, WEB, .05)
        m.cbox(0, .345, .22, .4, .03, .22, "4d6f80", .04)
        m.box(-.1, .364, .26, .05, .008, .1, ICE, tilt_y=radians(25))
        for s in (-1, 1):
            m.rod((s * .2, .2, .5), (s * .2, .3, .5), .045, WEB, 8)
            m.disc(s * .2, .305, .5, .036, .012, "fff5c9", n=8)
    elif hat == "fedora":
        m.lathe([(.318, .4, .385), (.338, .43, .42), (.35, .39, .37)], KNIT, 22)
        m.lathe([(.34, .285, .25), (.45, .275, .24), (.55, .225, .19), (.535, .12, .1)], KNIT, 20)
        m.band(.35, .291, .256, .06, INK, n=20)
    elif hat == "headset":
        old.crown(m)
        old.fringe(m)
        m.strand([(.275, 0, .24, .016), (.25, 0, .45, .016), (0, 0, .56, .016), (-.25, 0, .45, .016), (-.275, 0, .24, .016)], INK, 6)
        for s in (-1, 1):
            m.oval(s * .275, 0, .18, .04, .07, .08, INK, n=10)
        m.strand([(-.28, .04, .14, .008), (-.2, .2, .07, .008), (-.06, .25, .08, .008)], INK, 4)
        m.ball(-.05, .252, .08, .02, INK, 7, 4)
    elif hat == "hood":
        m.lathe([(.02, .26, .2, -.03), (.15, .3, .24, -.04), (.35, .3, .25, -.04), (.5, .22, .2, -.03), (.56, .08, .08, -.03)], COAT, 16)
        m.strand([(-.2, .17, .36, .03), (-.08, .215, .385, .035), (.06, .215, .385, .035), (.2, .17, .36, .03)], HAIR, 6)
    elif hat == "slick":
        old.crown(m)
        for k in range(6):
            x = (k - 2.5) * .06
            m.strand([(x, .2, .37, .032), (x * .95, .02, .5, .042), (x * .8, -.17, .44, .034)], (HAIR, .95), 6)
    else:
        old.crown(m)
        old.fringe(m)
    if cfg.get("earpiece"):
        m.ball(-.285, .03, .16, .018, IVORY, 6, 4)
        m.strand([(-.285, .02, .15, .006), (-.25, -.03, .08, .006), (-.17, -.05, .02, .006), (-.1, -.07, -.04, .006)], IVORY, 4)


GENERIC = ("bun", "ponytail", "afro", "cap", "back_cap", "beanie")


# ---------------------------------------------------------------- hands and carried kit
def held(m, prop, s):
    """Small items sit in the right hand. In a bent arm, local -z points ahead and +y points up."""
    if s > 0:
        if prop == "coffee2":
            prop = "coffee"
        elif prop == "flashlight":
            prop = "torch"
        else:
            return
    elif prop in ("coffee2", "flashlight"):
        prop = {"coffee2": "notebook", "flashlight": None}[prop]
    if prop == "notebook":
        m.box(0, .06, -.37, .15, .025, .2, CLAY, tilt_x=radians(-25))
        m.box(0, .078, -.372, .13, .015, .18, IVORY, tilt_x=radians(-25))
        m.rod((.05, .1, -.36), (.08, .2, -.3), .009, INK, 5)
    elif prop == "coffee":
        m.lathe([(-.32, .042, .042, .08), (-.22, .042, .042, .08)], CLAY, 10)
        m.rod((0, .0, -.3), (0, .16, -.3), .045, IVORY, 10)
        m.rod((0, .06, -.3), (0, .12, -.3), .048, CLAY, 10)
        m.rod((0, .16, -.3), (0, .175, -.3), .048, INK, 10)
    elif prop == "clipboard":
        m.box(0, .07, -.38, .22, .02, .28, CLAY, tilt_x=radians(-20))
        m.box(0, .085, -.38, .19, .012, .23, IVORY, tilt_x=radians(-20))
        m.box(0, .13, -.49, .07, .03, .03, SILVER)
    elif prop == "tablet":
        m.box(0, .06, -.37, .26, .02, .19, INK, tilt_x=radians(-25))
        m.box(0, .074, -.373, .23, .012, .16, "7ff0ff", tilt_x=radians(-25))
    elif prop == "torch":
        m.rod((0, 0, -.24), (0, .02, -.42), .022, INK, 8)
        m.rod((0, .02, -.42), (0, .025, -.48), .034, INK, 8)
        m.disc(0, .025, -.482, .028, .01, "fff5c9", "z", 8)
    elif prop == "briefcase":
        m.cbox(0, .02, -.5, .1, .4, .28, INK, .02)
        m.box(0, .02, -.34, .03, .14, .03, INK)
        for y in (-.1, .14):
            m.box(-.052, y, -.4, .012, .04, .03, GOLD)
    elif prop == "kitcase":
        m.cbox(0, .02, -.52, .18, .42, .3, STEEL, .02)
        m.box(0, .02, -.35, .03, .16, .03, INK)
        m.box(-.095, .02, -.52, .01, .18, .1, BLUE)
    elif prop == "radio":
        m.cbox(0, .07, -.3, .06, .13, .04, INK, .01)
        m.rod((.018, .12, -.3), (.018, .24, -.3), .006, INK, 4)
    elif prop == "credentials":
        m.box(0, .08, -.33, .09, .12, .012, INK)
        m.box(0, .2, -.33, .09, .12, .012, INK)
        m.box(0, .2, -.34, .07, .09, .01, IVORY)
        m.surface([[(u * .03, .08 + v * .036, d) for u, v in ((0, -1.1), (.8, -.4), (.9, .5), (0, .8), (-.9, .5), (-.8, -.4))] for d in (-.348, -.336)], GOLD)
    elif prop == "evidence":
        m.box(0, .03, -.42, .012, .18, .22, ICE)
        m.box(0, .03, -.3, .016, .18, .04, RED)
        m.box(0, .03, -.45, .02, .05, .09, INK)
    elif prop == "megaphone":
        m.rod((0, .04, -.26), (0, .12, -.28), .018, INK, 6)
        m.surface([[(r * cos(t * tau / 12), .15 + r * sin(t * tau / 12), z) for t in range(12)] for z, r in ((-.18, .035), (-.3, .05), (-.46, .12))], IVORY)
        m.lathe([(-.475, .125, .125, .15), (-.455, .125, .125, .15)], RED, 12)
    elif prop == "leash":
        m.strand([(0, .0, -.28, .012), (.05, .0, -.42, .01), (.18, .25, -.56, .01), (.34, .44, -.52, .01)], CLAY, 5)
    elif prop == "baton":
        m.rod((0, -.08, -.28), (0, .42, -.3), .02, INK, 7)
        m.rod((0, .02, -.28), (0.0, .02, -.17), .016, INK, 6)
    elif prop == "cuffs":
        for k in (0, 1):
            m.strand([(.04 * cos(t * tau / 10), .05 + .04 * sin(t * tau / 10), -.4 - .1 * k, .009) for t in range(11)], SILVER, 4)
        m.rod((0, .05, -.4), (0, .05, -.5), .006, SILVER, 4)


def rifle(m, scoped=False):
    """Low ready across the chest, muzzle down to the left hand side."""
    c, d = Vector((.0, .33, .12)), Vector((.82, .06, -.57)).normalized()
    up = d.cross(Vector((0, 1, 0))).normalized() * -1
    at = lambda a, b=0.0: tuple(c + d * a + up * b)

    def bar(a0, a1, h, w, b, col):
        rows = []
        for a in (a0, a1):
            p = c + d * a + up * b
            rows.append([tuple(p + up * (u * h / 2) + Vector((0, 1, 0)) * (k * w / 2)) for u, k in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        m.surface(rows, col)
    bar(-.16, .14, .075, .05, 0, INK)
    bar(.14, .36, .055, .055, .005, WEB)
    bar(-.36, -.16, .05, .04, -.005, INK)
    bar(-.4, -.34, .11, .045, -.02, INK)
    m.rod(at(.36, .008), at(.62 if scoped else .5, .008), .011, STEEL, 6)
    bar(-.02, .04, .15, .035, -.1, WEB)
    bar(-.14, -.1, .1, .035, -.08, INK)
    if scoped:
        m.rod(at(-.1, .075), at(.14, .075), .026, INK, 8)
        for k in (-1, 1):
            m.rod(at(.36, 0), at(.28, -.16), .008, STEEL, 4)
    else:
        bar(-.04, .03, .04, .04, .06, INK)
    m.strand([(*at(-.34), .01), (-.2, .2, .43, .01), (-.12, 0, .515, .01), (.05, -.2, .36, .01), (.2, .1, .1, .01), (*at(.3), .01)], INK, 4)


def gear(m, kind):
    """Removable kit in hips space."""
    if kind in ("rifle", "sniper"):
        rifle(m, kind == "sniper")
    elif kind in ("shield", "riotshield"):
        col = KEVLAR if kind == "shield" else "b7d3dc"
        # the riot shield is shorter, so the helmet shows over its top edge
        top = .55 if kind == "shield" else .36
        mid = (top - .5) / 2
        rows = []
        for y, k in ((.0, 1), (.028, 1)):
            rows.append([(.24 + u * .3, .5 + y - .18 * u * u, .05 + v) for u, v in ((-1, -.5), (-.5, -.54), (0, -.55), (.5, -.54), (1, -.5), (1, top - .05), (.5, top - .01), (0, top), (-.5, top - .01), (-1, top - .05))])
        m.surface(rows, col)
        for u in (-1, 1):
            m.rod((.24 + u * .3, .335, -.45), (.24 + u * .3, .335, top), .018, WEB, 6)
        m.cbox(.24, .53, top - .17, .3, .03, .12, "6f97a8" if kind == "shield" else WEB, .02)
        m.box(.24, .532, .13 + (mid - .025), .42, .012, .12, KEVLAR)
        m.text("SWAT" if kind == "shield" else "POLICE", .24, .544, .13 + (mid - .025), .12, IVORY, "+y", .38, .012)
        m.box(.24, .44, .08, .04, .1, .2, INK)
    elif kind == "ram":
        m.rod((-.34, -.42, -.2), (-.34, .46, -.2), .062, RED, 10)
        for y in (.46, .5):
            m.rod((-.34, y - .02, -.2), (-.34, y + .03, -.2), .078, INK, 10)
        for y in (-.14, .2):
            m.strand([(-.34, y - .07, -.14, .014), (-.34, y - .06, -.06, .014), (-.34, y + .06, -.06, .014), (-.34, y + .07, -.14, .014)], INK, 5)
    elif kind == "boxfile":
        m.cbox(0, .37, .1, .42, .3, .26, "b98d5c", .015)
        m.box(0, .37, .24, .44, .32, .04, "a67c4d")
        m.text("CASE 1928", 0, .528, .1, .07, INK, "+y", .34, .01)
        for k in range(5):
            m.box(0, .28 + k * .045, .27, .34, .012, .08, IVORY if k % 2 else CANVAS)


def limbs(m, coll, tag, cfg, sleeve, parts):
    outfit = cfg["outfit"]
    bulk = 1.22 if outfit == "bomb" else 1.0
    tac = outfit in ("swat", "fedtac", "riot")
    for s, L in ((1, "L"), (-1, "R")):
        b = bulk
        m.lathe([(.038, .042 * b, .046 * b), (.022, .066 * b, .072 * b), (-.035, .086 * b, .092 * b), (-.185, .076 * b, .082 * b), (-.28, .072 * b, .076 * b)], sleeve, 14)
        short = cfg.get("short")
        if short:
            m.band(-.17, .081, .087, .02, (sleeve, .8), n=14)
        if cfg.get("patch", outfit in ("duty", "dress", "raid")) and not cfg.get("chev"):
            m.oval(s * .082, 0, -.1, .012, .038, .045, GOLD, n=8)
            m.oval(s * .09, 0, -.1, .008, .026, .032, (TRIM, 1), n=8)
        if cfg.get("chev"):
            chevrons(m, s, *cfg["chev"])
        if tac:
            m.oval(s * .03, -.03, -.27, .07, .075, .06, WEB, n=9)
            m.box(s * .085, 0, -.07, .014, .09, .06, (TRIM, .8))
        if cfg.get("cross"):
            m.box(s * .095, 0, -.07, .012, .07, .07, IVORY)
            m.box(s * .102, 0, -.07, .008, .052, .018, RED)
            m.box(s * .102, 0, -.07, .008, .018, .052, RED)
        parts["Arm_" + L] = m.build_mesh(f"{tag}_Arm_{L}", coll)
        if cfg.get("rolled"):
            m.lathe([(.015, .07, .074), (-.05, .074, .078), (-.07, .06, .064)], sleeve, 12)
            m.lathe([(-.06, .055, .058), (-.21, .046, .05)], SKIN, 10)
        else:
            m.lathe([(.015, .066 * b, .07 * b), (-.105, .068 * b, .072 * b), (-.205, .056 * b, .06 * b)], sleeve, 12)
            cuff = {"dress": GOLD, "suit": IVORY, "trench": (COAT, .8), "duty": (COAT, .8)}.get(outfit, (sleeve, .8) if isinstance(sleeve, int) else sleeve)
            m.band(-.228, .058 * b, .062 * b, .028, cuff, n=12)
            if cfg.get("rank") == "chief":
                m.band(-.18, .061, .065, .012, GOLD, n=12)
        glove = cfg.get("glove", SKIN)
        m.oval(0, 0, -.281, .05, .059, .08, glove, n=9, m=5)
        m.oval(-s * .032, .043, -.267, .026, .032, .046, glove, n=8)
        held(m, cfg.get("prop"), s)
        parts["Hand_" + L] = m.build_mesh(f"{tag}_Hand_{L}", coll)
        if outfit == "bomb":
            m.lathe([(.03, .125, .145), (-.1, .132, .145), (-.376, .118, .125)], COAT, 14)
            m.cbox(0, .12, -.2, .17, .07, .26, TRIM, .03)
        else:
            m.lathe([(.03, .106, .122), (-.055, .108, .122), (-.22, .1, .11), (-.376, .094, .098)], PANTS, 14)
        if cfg.get("stripe"):
            m.strand([(s * .107, 0, .02, .012), (s * .11, 0, -.06, .012), (s * .096, 0, -.37, .012)], cfg["stripe"], 5)
        if tac:
            m.cbox(s * .1, .01, -.2, .05, .13, .15, WEB, .015)
            m.band(-.15, .108, .118, .025, WEB, n=14)
        parts["Thigh_" + L] = m.build_mesh(f"{tag}_Thigh_{L}", coll)
        if outfit == "bomb":
            m.lathe([(.036, .118, .122), (-.335, .11, .115)], COAT, 14)
            m.cbox(0, .105, -.14, .15, .06, .28, TRIM, .03)
            m.oval(0, .06, -.368, .115, .18, .062, INK, n=12, m=7)
        else:
            m.lathe([(.036, .094, .098), (-.14, .088, .09), (-.335, .084, .088)], PANTS, 14)
            if cfg.get("stripe") and not cfg.get("boots"):
                m.strand([(s * .096, 0, .02, .012), (s * .088, 0, -.32, .012)], cfg["stripe"], 5)
            if cfg.get("boots") or tac:
                top = -.06 if cfg.get("boots") == "tall" else -.2
                m.lathe([(top, .1, .104), (-.34, .092, .1)], INK, 12)
            if tac:
                m.oval(0, .085, .01, .07, .035, .075, WEB, n=9)
            m.oval(0, .06, -.368, .09, .156, .058, CLAY if cfg.get("tan") else INK, n=12, m=7)
        parts["Calf_" + L] = m.build_mesh(f"{tag}_Calf_{L}", coll)


def hem(m, kind):
    if kind == "trench":
        m.lathe([(.05, .212, .167), (-.1, .228, .193), (-.4, .262, .232)], COAT, 20)
        m.box(.035, .212, -.18, .02, .03, .42, (COAT, .78), tilt_x=radians(7))
    elif kind == "lab":
        m.lathe([(.05, .208, .163), (-.28, .245, .21)], COAT, 20)
    else:                                                    # jacket skirt
        m.lathe([(.04, .205, .16), (-.12, .222, .178)], COAT, 20)


def person(coll, tag, cfg):
    m, parts = Builder(), {}
    sleeve = chest(m, cfg)
    parts["Chest"] = m.build_mesh(f"{tag}_Chest", coll)
    head(m, cfg)
    parts["Head"] = m.build_mesh(f"{tag}_Head", coll)
    limbs(m, coll, tag, cfg, sleeve, parts)
    if cfg.get("hem"):
        hem(m, cfg["hem"])
        parts["Skirt"] = m.build_mesh(f"{tag}_Skirt", coll)
    if cfg.get("gear"):
        gear(m, cfg["gear"])
        parts["Gear"] = m.build_mesh(f"{tag}_Gear", coll)
    return parts


def dog(coll):
    """Shepherd in a K9 harness. Legs, head and tail are separate so it can be animated."""
    m = Builder()
    tan, dark = "b0783f", "2b2421"

    def part(name, at, parent=None):
        ob = m.build_mesh("PF_K9_Dog" + name, coll)
        ob.parent, ob.location = parent, at
        return ob
    m.surface([[(rx * cos(t * tau / 12), y, zc + rz * sin(t * tau / 12)) for t in range(12)] for y, rx, rz, zc in ((-.38, .08, .1, .02), (-.3, .125, .14, .0), (-.05, .12, .135, .0), (.2, .145, .18, -.01), (.33, .11, .14, .03))], tan)
    m.surface([[(rx * cos(radians(a)), y, zc + rz * sin(radians(a))) for a in range(0, 181, 20)] for y, rx, rz, zc in ((-.39, .084, .105, .02), (-.3, .131, .147, .0), (-.05, .126, .142, .0), (.14, .145, .176, .0))], dark, closed=False, caps=False)
    m.surface([[(rx * cos(t * tau / 12), y, zc + rz * sin(t * tau / 12)) for t in range(12)] for y, rx, rz, zc in ((.08, .146, .182, -.005), (.26, .146, .182, .002))], BLUE)
    m.box(0, .17, .19, .05, .16, .035, INK)
    for s in (-1, 1):
        m.text("K9", s * .152, .17, .03, .12, IVORY, "+x" if s > 0 else "-x", .16, .012)
    body = part("", (0, 0, .5))
    m.rod((0, -.02, -.02), (0, .12, .16), .085, tan, 10)
    m.oval(0, .16, .22, .105, .12, .1, tan, n=12, m=7)
    m.oval(0, .12, .26, .1, .1, .075, dark, n=12, m=6)
    m.oval(0, .28, .19, .055, .11, .05, dark, n=10, m=6)
    m.ball(0, .385, .205, .024, INK, 7, 4)
    for s in (-1, 1):
        m.cone(s * .06, .1, .3, .045, .006, .14, dark, tilt_y=-.12 * s, n=4)
        m.oval(s * .05, .255, .25, .02, .012, .024, INK, n=8)
        m.ball(s * .046, .268, .258, .007, "fffaf2", 5, 3)
        m.oval(s * .055, .235, .285, .02, .02, .01, tan, n=6, m=3)
    m.lathe([(.0, .1, .1, .04), (.03, .1, .1, .05)], INK, 10)
    part("_Head", (0, .3, .1), body)
    m.strand([(0, 0, 0, .035), (0, -.12, -.1, .045), (0, -.22, -.24, .035), (0, -.28, -.28, .01)], dark, 7)
    part("_Tail", (0, -.36, .06), body)
    for y, n in ((.22, "F"), (-.27, "B")):
        for s, L in ((1, "L"), (-1, "R")):
            if n == "B":
                m.oval(0, 0, -.06, .055, .1, .13, tan, n=9, m=6)
                m.strand([(0, .02, -.16, .045), (0, -.06, -.28, .03), (0, -.02, -.45, .028)], tan, 7)
            else:
                m.strand([(0, 0, .02, .055), (0, -.01, -.2, .04), (0, .0, -.45, .03)], tan, 7)
            m.oval(0, .03, -.47, .042, .065, .03, dark, n=8)
            part(f"_Leg_{n}{L}", (s * .085, y, .0), body)
    return body


# ---------------------------------------------------------------- the roster
HOLD = dict(right=(34, 10, 0), hand=(48, 0, 0))
DOWN = dict(right=(3, 8, 0), hand=(6, 0, 0), left=(3, -8, 0), lhand=(6, 0, 0))
BOTH = dict(right=(36, 2, 0), hand=(46, 0, 0), left=(36, -2, 0), lhand=(46, 0, 0))
READY = dict(right=(14, 6, 0), hand=(74, 22, 0), left=(34, 2, 0), lhand=(52, -18, 0))
SHIELD = dict(left=(28, -4, 0), lhand=(62, 0, 0), right=(16, 10, 0), hand=(50, 0, 0))
SALUTE = dict(right=(66, 52, 0), hand=(112, 0, 0), left=(2, -6, 0), lhand=(5, 0, 0))
NPD, NPDP = "24385f", "1c2a45"                              # city blues
SPC, SPP = "8d7b58", "3c4636"                               # state police: sand shirt, forest trousers
TACB, TACV = "2c313b", "1f232b"
JAC = dict(hem="jacket")

# id: (group, label, clothes, COAT, TRIM, PANTS, KNIT, skin, hair, pose)
CAST = {
    "PF_Det_Homicide": ("Detectives", "Homicide detective", dict(outfit="trench", hem="trench", hat="fedora", prop="coffee2", stache=True, tan=True), "b09468", "7a2f2a", "4a4038", "6b5a45", "edb18c", "6b6258", BOTH),
    "PF_Det_Vice": ("Detectives", "Vice detective", dict(outfit="leather", hat="slick", beard=True, glasses="shades", chain=True), "4a2f26", RED, "344662", "d9cdb4", "ad6849", "221d24", DOWN),
    "PF_Det_ColdCase": ("Detectives", "Cold case detective", dict(outfit="vestknit", hat="crop", glasses="round", gear="boxfile", stache=True, rolled=True), "6b5b4a", "825c49", "4a5060", "e6e0d0", "935940", "c8c2b8", BOTH),
    "PF_Det_Undercover": ("Detectives", "Undercover detective", dict(outfit="leather", hat="hood", chain=True, beard=True, prop="radio"), "5f6b58", SILVER, "394a63", "2b2f38", "e7a777", "5e3a2e", HOLD),
    "PF_Det_Lead": ("Detectives", "Detective sergeant", dict(outfit="suit", hat="bun", prop="credentials", smile=True, **JAC), "4b5d78", "b3483f", "3a4658", IVORY, "73432f", "221d24", HOLD),
    "PF_Sgt_Patrol": ("Command", "Patrol sergeant", dict(outfit="duty", hat="peaked", chev=(3, 0), prop="flashlight", stache=True, stripe=GOLD), NPD, NPDP, NPDP, IVORY, "f2b98f", "8a4220", dict(left=(34, -10, 0), lhand=(48, 0, 0))),
    "PF_Sgt_Desk": ("Command", "Desk sergeant", dict(outfit="duty", hat="bun", chev=(3, 1), prop="clipboard", glasses="wire", smile=True, stripe=GOLD), NPD, NPDP, NPDP, IVORY, "bf7651", "462e27", HOLD),
    "PF_Lt_Watch": ("Command", "Watch lieutenant", dict(outfit="duty", hat="peaked", rank="lieutenant", prop="radio", smile=True, stripe=GOLD), IVORY, NPDP, NPDP, IVORY, "73432f", "221d24", HOLD),
    "PF_Lt_Field": ("Command", "Field lieutenant", dict(outfit="duty", hat="ponytail", rank="lieutenant", prop="megaphone", stripe=GOLD), IVORY, NPDP, NPDP, IVORY, "ffc99c", "a34a28", dict(right=(70, 14, 0), hand=(34, 0, 0))),
    "PF_Cpt_Precinct": ("Command", "Precinct captain", dict(outfit="dress", hat="peaked", rank="captain", ribbons=3, stache=True, stripe=GOLD, **JAC), "202f52", BLUE, "202f52", IVORY, "ad6849", "8f8a84", DOWN),
    "PF_Cpt_Harbor": ("Command", "Harbor captain", dict(outfit="dress", hat="peaked", rank="captain", ribbons=3, bob=True, smile=True, stripe=GOLD, **JAC), "202f52", BLUE, "202f52", IVORY, "edb18c", "d49844", SALUTE),
    "PF_Chief": ("Command", "Chief of police", dict(outfit="dress", hat="peaked", rank="chief", ribbons=5, stache=True, glasses="wire", stripe=GOLD, **JAC), "171f36", RED, "171f36", IVORY, "935940", "ded2c4", dict(left=(22, -8, 0), lhand=(30, 0, 0))),
    "PF_Swat_Leader": ("SWAT", "Team leader", dict(outfit="swat", sign="SWAT", hat="swat", nvg=True, mask=False, stache=True, prop="radio", glove=INK, gear="rifle"), TACB, TACV, TACB, INK, "e7a777", "462e27", dict(right=(60, 24, 0), hand=(84, 0, 0), left=(34, 2, 0), lhand=(52, -18, 0))),
    "PF_Swat_Breacher": ("SWAT", "Breacher", dict(outfit="swat", sign="SWAT", hat="swat", glove=INK, gear="ram"), TACB, TACV, TACB, INK, "935940", "221d24", dict(right=(4, 12, 0), hand=(4, 0, 0))),
    "PF_Swat_Shield": ("SWAT", "Shield officer", dict(outfit="swat", sign="SWAT", hat="swat", glove=INK, gear="shield"), TACB, TACV, TACB, INK, "f2b98f", "8a4220", SHIELD),
    "PF_Swat_Rifle": ("SWAT", "Assault officer", dict(outfit="swat", sign="SWAT", hat="swat", nvg=True, glove=INK, gear="rifle"), TACB, TACV, TACB, INK, "73432f", "221d24", READY),
    "PF_Swat_Marksman": ("SWAT", "Marksman", dict(outfit="swat", sign="SWAT", hat="sniper", glove=INK, gear="sniper"), "5a6142", "474b35", "5a6142", INK, "edb18c", "5e3a2e", READY),
    "PF_Swat_Medic": ("SWAT", "Tactical medic", dict(outfit="swat", sign="MEDIC", hat="swat", cross=True, mask=False, smile=True, prop="kitcase", glove="3f7fb0"), TACB, TACV, TACB, INK, "bf7651", "462e27", DOWN),
    "PF_State_Trooper": ("State police", "Trooper", dict(outfit="duty", hat="campaign", glasses="shades", boots="tall", stripe=GOLD), SPC, SPP, SPP, IVORY, "f2b98f", "8a4220", DOWN),
    "PF_State_TrooperB": ("State police", "Trooper, traffic stop", dict(outfit="duty", hat="campaign", bob=True, prop="clipboard", boots="tall", smile=True, stripe=GOLD), SPC, SPP, SPP, IVORY, "935940", "221d24", HOLD),
    "PF_State_Sergeant": ("State police", "State police sergeant", dict(outfit="duty", hat="campaign", chev=(3, 1), prop="coffee", boots="tall", stache=True, stripe=GOLD), SPC, SPP, SPP, IVORY, "d88e61", "8f8a84", HOLD),
    "PF_State_Moto": ("State police", "Motorcycle trooper", dict(outfit="leather", hat="moto", glasses="shades", boots="tall", glove=INK, stripe=GOLD, beltbadge=True), "2e3529", "e9e3d2", SPP, SPC, "ad6849", "221d24", DOWN),
    "PF_FBI_Agent": ("FBI", "Special agent", dict(outfit="suit", hat="slick", glasses="shades", earpiece=True, pocket=True, **JAC), "2a2e38", "7a2f3a", "2a2e38", IVORY, "edb18c", "462e27", dict(right=(32, 4, 0), hand=(96, 12, 0))),
    "PF_FBI_AgentB": ("FBI", "Special agent, interview", dict(outfit="suit", hat="ponytail", prop="credentials", earpiece=True, **JAC), "3a3f4c", "35507a", "3a3f4c", IVORY, "73432f", "221d24", HOLD),
    "PF_FBI_Raid": ("FBI", "Raid agent", dict(outfit="raid", hat="cap", captext="FBI", prop="flashlight", beard=True), "1d2a4d", INK, "b09a70", "8b939c", "bf7651", "221d24", dict(left=(40, -6, 0), lhand=(50, 0, 0))),
    "PF_FBI_Tactical": ("FBI", "Tactical agent", dict(outfit="fedtac", sign="FBI", ink=SIGN, hat="swat", glove=INK, gear="rifle"), "59604a", "454a38", "59604a", INK, "e7a777", "462e27", READY),
    "PF_FBI_Analyst": ("FBI", "Field analyst", dict(outfit="raid", hat="bun", prop="tablet", glasses="round", smile=True), "1d2a4d", INK, "3a3f4c", "d8d3c6", "ffc99c", "a34a28", HOLD),
    "PF_FBI_Director": ("FBI", "Agent in charge", dict(outfit="suit", hat="crop", prop="briefcase", stache=True, pocket=True, **JAC), "474c58", "2f5d46", "474c58", IVORY, "ad6849", "ded2c4", DOWN),
    "PF_K9_Handler": ("Specialists", "K9 handler", dict(outfit="duty", hat="cap", captext="K9", prop="leash", boots="tall", smile=True), NPDP, NPD, NPDP, IVORY, "e7a777", "5e3a2e", DOWN),
    "PF_BombTech": ("Specialists", "Bomb technician", dict(outfit="bomb", hat="bomb", glove=OLIVE), "66704a", "4d5538", "66704a", INK, "f2b98f", "8a4220", dict(right=(14, 22, 0), hand=(16, 0, 0), left=(14, -22, 0), lhand=(16, 0, 0))),
    "PF_Riot": ("Specialists", "Public order officer", dict(outfit="riot", sign="POLICE", hat="riot", glove=INK, gear="riotshield", prop="baton"), NPD, NPDP, NPDP, INK, "bf7651", "221d24", dict(SHIELD, right=(20, 14, 0), hand=(30, 0, 0))),
    "PF_CSI": ("Specialists", "Crime scene technician", dict(outfit="csi", hat="bun", prop="evidence", glasses="wire", glove="5fa8d8", hem="lab"), "eef0ee", BLUE, "eef0ee", IVORY, "935940", "221d24", dict(right=(44, 10, 0), hand=(20, 0, 0))),
    "PF_Dispatcher": ("Specialists", "Dispatcher", dict(outfit="duty", hat="headset", prop="coffee", smile=True), "6f86a6", NPDP, NPDP, IVORY, "ffc99c", "8a4220", HOLD),
}
ROWS = ["Detectives", "Command", "SWAT", "State police", "FBI", "Specialists"]
IRISES = ["5684b5", "5f805c", "ae8050", "75564b", "779997"]


def build(coll):
    out, pals = {}, {}
    for i, (tag, (_, _, cfg, coat, trim, pants, knit, skin, hair, stance)) in enumerate(CAST.items()):
        parts = person(coll, tag, cfg)
        hips = npcs.assemble_character(tag, parts, (0, 0), 0, coll)
        for k in ("Skirt", "Gear"):
            if k in parts:
                parts[k].parent = hips
        old.pose(parts, **stance)
        out[tag] = hips
        pals[tag] = {SKIN: skin, HAIR: hair, COAT: coat, PANTS: pants, TRIM: trim, IRIS: IRISES[i % 5], KNIT: knit, WHISKERS: hair, BLUSH: "d88269"}
    return out, pals


def main():
    coll = fresh("PoliceForce_Cast")
    cast, pals = build(coll)
    k9 = dog(coll)
    report(list(cast.values()) + [k9])
    names = ["", "skin", "hair", "coat", "pants", "trim", "iris", "knit", "whiskers", "blush"]
    (HERE / "PoliceForce_Cast.palettes.json").write_text(json.dumps(
        {t: dict({"group": CAST[t][0], "role": CAST[t][1]}, **{names[k]: v for k, v in p.items()}) for t, p in pals.items()}, indent=1))
    rows = [[cast[t] for t in cast if CAST[t][0] == r] for r in ROWS]
    rows[-1].insert(1, k9)
    for r, row in enumerate(rows):
        for k, o in enumerate(row):
            o.location.x, o.location.y = ((len(row) - 1) / 2 - k) * 1.5, -r * 2.2
    export("PoliceForce_Cast")
    for tag, hips in cast.items():
        paint(family(hips), pals[tag], tag)
    paint(family(k9), {}, "PF_K9_Dog")
    for mat in bpy.data.materials:
        if mat.node_tree and mat.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value > 1:
            mat.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = .45
    for row in rows:
        for o in row:
            o.location.x = o.location.y = 0
    stage(sun=(-48, 0, 25))
    floor()
    gallery("cast", rows, gap=.42, eye=(4, 46, 5), z=1.0, lens=70, spacing=20, size=(1800, 800))
    save("PoliceForce_Cast")


if __name__ == "__main__":
    main()
