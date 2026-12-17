"""Things to collect or read: village records, research files, relics and signs."""
from math import cos, pi, sin, tau
from kit.assets import asset
from kit.running import *  # noqa: F401,F403
from .gear import C


def relic(b, k):
    if k == "record_parish":
        b.box(0, 0, 0, .34, .45, .09, "fabric", "5b3a2e")
        b.box(0, .01, .015, .32, .43, .06, "paint", CRM, bev=0)
        b.beam((0, -.1, .095), (0, .1, .095), .02, .004, "steel", BRS)
        b.beam((-.06, .04, .095), (.06, .04, .095), .02, .004, "steel", BRS)
    elif k == "record_photo":
        b.box(0, 0, 0, .4, .04, .3, "wood", TIM)
        b.box(0, -.022, .03, .34, .005, .24, "paint", "c9b78f", bev=0)
        for j in range(5):
            b.box(-.12 + j * .06, -.026, .06, .035, .004, .1 + .02 * (j % 2), "paint", "5c4a3c", bev=0)
    elif k == "record_gramophone":
        b.cyl((0, 0, 0), (0, 0, .012), .15, "paint", BLK, n=22)
        b.cyl((0, 0, .012), (0, 0, .015), .05, "paint", RED, n=14)
    elif k == "record_map":
        b.cyl((-.3, 0, .05), (.3, 0, .05), .045, "paint", CRM, n=10)
        b.ring(0, 0, .05, .05, .01, "fabric", RED, "x", 10, 4)
    elif k == "record_diary":
        b.box(0, 0, 0, .2, .28, .05, "fabric", BLU)
        b.box(.06, -.02, .05, .03, .3, .003, "fabric", RED, bev=0)
    elif k == "record_teapot":
        b.ball(0, 0, .12, .13, "tile", "d8e6ee", 14)
        b.cyl((.1, 0, .12), (.24, 0, .2), .03, "tile", "d8e6ee", .02, 8)
        b.ring(-.16, 0, .13, .06, .015, "tile", BLU, "y", 12, 5)
        b.ball(0, 0, .26, .03, "tile", BLU, 8)
    elif k == "record_watch":
        b.cyl((0, 0, 0), (0, 0, .03), .07, "steel", BRS, n=18)
        b.cyl((0, 0, .03), (0, 0, .033), .06, "paint", WHT, n=18)
        b.ring(0, .09, .015, .025, .006, "steel", BRS, n=10, k=4)
    elif k == "record_medal":
        b.cyl((0, 0, 0), (0, 0, .015), .06, "steel", BRS, n=10)
        b.prism([(-.03, .05), (.03, .05), (.04, .2), (-.04, .2)], 0, .01, "fabric", RED)
    elif k.startswith("file"):
        c = {"file_red": RED, "file_blue": BLU, "file_black": BLK}[k]
        b.box(0, 0, 0, .32, .42, .04, "fabric", c)
        b.box(0, .02, .04, .24, .1, .003, "paint", CRM, bev=0)
        b.box(.08, -.1, .04, .14, .06, .003, "paint", WHT, .2, 0)
    elif k.startswith("keycard"):
        b.box(0, 0, 0, .09, .14, .008, "paint", {"keycard_yellow": YEL, "keycard_red": RED}[k], bev=0)
        b.box(0, .03, .008, .05, .04, .002, "steel", BRS, bev=0)
    elif k == "strange_core":
        b.ball(0, 0, .3, .22, "glow", CYA, 12)
        for j, ax in enumerate("xyz"):
            b.ring(0, 0, .3, .32 + j * .03, .015, "steel", BRS, ax, 22, 4)
    elif k == "rubber_duck":
        b.ball(0, 0, .09, .11, "paint", YEL, 12, .8)
        b.ball(0, .08, .21, .07, "paint", YEL, 10)
        b.box(0, .16, .19, .05, .05, .02, "paint", ORG)


def sign_post(b, words, c, ink=WHT):
    for s in (-1, 1):
        b.box(s * .8, .04, 0, .08, .08, 1.9, "steel", STL)
    b.box(0, 0, 1.1, 2, .05, .9, "paint", c)
    text(b, words, 0, -.035, 1.55, min(.32, 2.7 / len(words)), 0, ink)


for k in ("record_parish", "record_photo", "record_gramophone", "record_map", "record_diary", "record_teapot", "record_watch", "record_medal", "file_red", "file_blue", "file_black", "strange_core"):
    asset(C, k, relic, k, col=False)
asset(C, "keycard_yellow", relic, "keycard_yellow", col=False)
asset(C, "rubber_duck", relic, "rubber_duck", col=False)
for w, c in (("SPILLWAY AHEAD", RED), ("MARINA", BLU)):
    asset(C, "sign_" + w.lower().replace(" ", "_"), sign_post, w, c)
