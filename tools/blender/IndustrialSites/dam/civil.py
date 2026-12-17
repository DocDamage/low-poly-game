"""Concrete and steelwork outside the dam body: basin, tailrace, walls, bridges, jetties and paths."""
from math import cos, pi, sin, tau
from kit.assets import asset
from kit.house import hook
from kit.running import *  # noqa: F401,F403
from .blocks import DC, DD
from .civil_base import *  # noqa: F401,F403


def extra(b, k):
    if k == "helipad":
        b.cyl((0, 0, -.4), (0, 0, .1), 9, "concrete", DC, n=24)
        b.ring(0, 0, .1, 7.6, .12, "paint", YEL, n=32, k=4)
        for x, w, d in ((-1.6, .6, 5), (1.6, .6, 5), (0, 2.8, .6)):
            b.box(x, 0, .1, w, d, .02, "paint", WHT, bev=0)
        for i in range(8):
            b.cyl((8.5 * cos(tau * i / 8), 8.5 * sin(tau * i / 8), .1), (8.5 * cos(tau * i / 8), 8.5 * sin(tau * i / 8), .25), .12, "glow", GRN, n=8)
    elif k == "survey_pillar":
        b.lathe([(0, .35), (1.3, .25)], m="concrete", c=DC, n=12)
        b.cyl((0, 0, 1.3), (0, 0, 1.4), .12, "steel", BRS)
    elif k == "bollards":
        for i in range(5):
            b.lathe([(0, .12), (.75, .12), (.85, .04)], (-2 + i, 0, 0), (-2 + i, 0, 1), "paint", YEL, 10)
    elif k == "apron_10":
        b.box(0, 0, -1, 10.04, 10.04, 1, "concrete", DD, bev=0)
        for i in range(4):
            b.box(-3.75 + i * 2.5, 0, 0, .12, 10, .03, "concrete", DC, bev=0)
    elif k == "groyne":
        b.prism([(-2.5, 0), (2.5, 0), (1, 6), (-1, 6)], -8, 8, "concrete", DC, "y")
    elif k == "drain_grate":
        for i in range(8):
            b.box(-.7 + i * .2, 0, 0, .06, 1, .06, "steel", DGR, bev=0)
        b.box(0, 0, -.1, 1.7, 1.2, .08, "concrete", DD)
    elif k == "steps_spiral":
        b.cyl((0, 0, 0), (0, 0, 8), .16, "paint", TEA)
        for i in range(40):
            a = i * .3
            with b.at(0, 0, i * .2, a):
                b.prism([(.1, -.05), (1.3, -.22), (1.3, .22), (.1, .05)], .12, .18, "steel", GRY)
                b.box(1.25, 0, .18, .04, .04, 1, "paint", YEL, bev=0)
    elif k == "sluice_channel":
        for s in (-1, 1):
            b.box(s * 1.6, 0, 0, .3, 10, 1.6, "concrete", DC, bev=0)
        b.box(0, 0, -.2, 3.2, 10, .2, "concrete", DD, bev=0)
        b.box(0, 0, .8, 2.9, 10, .04, "water", "8fd0da", bev=0)


for k in ("helipad", "survey_pillar", "bollards", "apron_10", "groyne", "drain_grate", "steps_spiral", "sluice_channel"):
    asset(C, k, extra, k, col=k != "drain_grate")
for k in ("baffle_block", "end_sill", "training_wall", "retaining_wall", "quay_wall", "draft_outlet", "intake_tower", "fish_ladder", "fish_counter"):
    asset(C, k, works, k)
for k in ("river_bridge", "footbridge_rope", "catwalk_10", "jetty_10", "jetty_tee", "floating_dock", "boat_ramp", "steps_hill", "steps_steel", "guard_rail", "rock_net", "tunnel_mouth"):
    asset(C, k, way, k)
