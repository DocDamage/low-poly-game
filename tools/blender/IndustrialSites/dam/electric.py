"""45 electrical and control assets."""
from math import cos, pi, sin, tau
from kit.assets import asset
from kit.house import hook
from kit.running import *  # noqa: F401,F403
from quarry.interiors import chair, monitor
from .electric_base import *  # noqa: F401,F403


def yard(b, k):
    if k in ("disconnector", "breaker_hv", "surge_arrester", "bus_support", "current_trafo"):
        for j in range(3 if k != "bus_support" else 1):
            x = (j - 1) * 2 if k != "bus_support" else 0
            b.box(x, 0, 0, .3, .3, 2.4, "steel", GRY)
            insul(b, x, 0, 2.4, {"surge_arrester": 1.8, "current_trafo": 1.2}.get(k, 1.4))
            if k == "disconnector":
                insul(b, x, 1.4, 2.4, 1.4)
                b.box(x, 1.4, 0, .3, .3, 2.4, "steel", GRY)
                b.part(f"rock_arm{j}", (x, 0, 3.85)).beam((x, 0, 3.85), (x, 1.4, 3.95), .08, .08, "steel", COP)
                b.part("base")
            elif k == "breaker_hv":
                b.cyl((x, -.6, 4), (x, .6, 4), .22, "paint", LGR)
            elif k == "current_trafo":
                b.cyl((x, 0, 3.6), (x, 0, 4.2), .4, "paint", LGR, .3)
            elif k == "surge_arrester":
                b.ring(x, 0, 4.1, .4, .04, "steel", STL)
    elif k == "busbar_10":
        for j in range(3):
            b.cyl((-5, (j - 1) * 1.6, 0), (5, (j - 1) * 1.6, 0), .07, "steel", STL, n=8)
    elif k == "yard_gantry":
        for s in (-1, 1):
            [b.beam((s * 6 + i * .5, j * .5, 0), (s * 6 + i * .3, j * .3, 11), .12, .12, "steel", LGR) for i in (-1, 1) for j in (-1, 1)]
            for z in range(1, 11, 2):
                b.beam((s * 6 - .45, -.45, z), (s * 6 + .45, -.45, z + 1.4), .07, .07, "steel", LGR)
                b.beam((s * 6 - .45, .45, z), (s * 6 + .45, .45, z + 1.4), .07, .07, "steel", LGR)
        truss(b, (-6.6, 0, 10), (6.6, 0, 10), .8, .9, LGR, .09, 1.2)
        for j in range(3):
            insul(b, (j - 1) * 3.4, 0, 8.8, 1.2)
    elif k.startswith("pylon"):
        h = {"pylon_tall": 42, "pylon_short": 28, "pylon_corner": 34}[k]
        c = RED if k == "pylon_corner" else LGR
        for i in (-1, 1):
            for j in (-1, 1):
                b.beam((i * 3.4, j * 3.4, 0), (i * .7, j * .7, h * .68), .3, .3, "steel", c)
                b.beam((i * .7, j * .7, h * .68), (i * .3, j * .3, h), .22, .22, "steel", c)
        for t in range(7):
            z0, z1 = h * .68 * t / 7, h * .68 * (t + 1) / 7
            e0, e1 = 3.4 - 2.7 * t / 7, 3.4 - 2.7 * (t + 1) / 7
            for s in (-1, 1):
                b.beam((-e0, s * e0, z0), (e1, s * e1, z1), .13, .13, "steel", c)
                b.beam((e0, s * e0, z0), (-e1, s * e1, z1), .13, .13, "steel", c)
                b.beam((s * e0, -e0, z0), (s * e1, e1, z1), .13, .13, "steel", c)
        for q, w in ((.7, 7), (.82, 8.5), (.94, 6)):
            b.beam((-w, 0, h * q), (w, 0, h * q), .3, .3, "steel", c)
            for s in (-1, 1):
                b.beam((s * w, 0, h * q), (s * .5, 0, h * q + 2), .14, .14, "steel", c)
                insul(b, s * w, 0, h * q - 1.8, 1.8, .16, "9fc8d4")
    elif k == "lightning_mast":
        b.cyl((0, 0, 0), (0, 0, 16), .2, "steel", LGR, .04, 8)
    elif k == "cable_trench":
        for j in range(8):
            b.box(0, -2.2 + j * .63, 0, 1.2, .6, .08, "concrete", CON)


def tray(b, k):
    L = 5
    if k == "straight":
        for s in (-1, 1):
            b.box(s * .25, 0, 0, .03, L, .1, "steel", STL, bev=0)
        for j in range(10):
            b.box(0, -L / 2 + .25 + j * .5, 0, .5, .05, .02, "steel", STL, bev=0)
        for j in range(5):
            b.cyl((-.16 + j * .08, -L / 2, .05), (-.16 + j * .08, L / 2, .05), .03, "rubber", (BLK, RED, BLU, GRN, YEL)[j], n=6)
    else:
        for j in range(5):
            r = .35 + j * .08
            b.ring(0, 0, 0, r, .03, "rubber", (BLK, RED, BLU, GRN, YEL)[j], "z" if k == "bend" else "x", 10, 5, 0, pi / 2)


def fitting(b, k):
    if k == "junction_box":
        b.box(0, -.08, 0, .5, .16, .6, "paint", LGR)
        for j in range(3):
            b.cyl((-.14 + j * .14, -.08, -.3), (-.14 + j * .14, -.08, 0), .03, "steel", STL, n=6)
    elif k == "emergency_light":
        b.box(0, -.06, 0, .5, .12, .16, "paint", WHT)
        for s in (-1, 1):
            b.cyl((s * .14, -.1, .2), (s * .14, -.2, .18), .08, "glow", "ff5a48", n=10)
    elif k == "bulkhead_light":
        b.ball(0, -.05, 0, .16, "glow", LIT, 12)
        b.ring(0, -.08, 0, .17, .02, "steel", DGR, "y", 14, 4)
    elif k == "cctv_camera":
        b.beam((0, 0, 0), (0, -.25, .05), .04, .04, "steel", WHT)
        b.box(0, -.35, 0, .12, .3, .12, "paint", WHT)
        b.cyl((0, -.5, .06), (0, -.54, .06), .04, "glass", BLK, n=8)
    elif k == "siren":
        b.cyl((0, -.1, 0), (0, -.1, .1), .1, "paint", DGR)
        b.lathe([(0, .05), (.25, .16)], (0, -.12, .2), (0, -9, .2), "paint", RED, 12)
        b.cyl((0, -.1, .3), (0, -.1, .42), .08, "glow", "ff5a48", n=10)
    elif k == "speaker":
        b.lathe([(0, .06), (.3, .24)], (0, -.05, 0), (0, -9, -1), "paint", LGR, 14)
    elif k == "estop_wall":
        b.box(0, -.05, 0, .22, .1, .3, "paint", YEL)
        b.cyl((0, -.1, .15), (0, -.16, .15), .07, "paint", RED, n=12)
        hook(b, "use", 0, -.9, -1.1, use="estop")
    elif k == "sensor_seismic":
        b.cyl((0, 0, 0), (0, 0, .35), .2, "paint", BLU, .16)
        leds(b, -.06, -.19, .2, 2, 1)
    elif k == "battery_rack":
        for z in (.15, .95):
            b.box(0, 0, z - .05, 3, .7, .05, "steel", GRY)
            for j in range(10):
                b.box(-1.32 + j * .29, 0, z, .25, .5, .5, "glass", "bcd9e6", bev=0)
                for s in (-1, 1):
                    b.cyl((-1.32 + j * .29, s * .12, z + .5), (-1.32 + j * .29, s * .12, z + .56), .03, "paint", RED if s > 0 else BLK, n=6)
        for s in (-1, 1):
            b.box(s * 1.5, 0, 0, .06, .7, 1.5, "steel", GRY)
    elif k == "rov_console":
        b.box(0, 0, 0, 1.2, .7, .9, "paint", ORG)
        with b.at(0, .25, .9, 0, -.25):
            b.box(0, 0, 0, 1.1, .08, .75, "paint", BLK)
            b.box(0, -.045, .05, 1, .01, .65, "screen", "ffffff", bev=0)
        for s in (-1, 1):
            b.cyl((s * .3, -.15, .9), (s * .3, -.15, 1.05), .03, "rubber", BLK, n=8)
        hook(b, "use", 0, -1.1, 0, use="rov")
    elif k == "radio_mast":
        truss(b, (0, 0, 0), (0, .01, 14), .5, .5, RED, .05, .9)
        for z in (9, 12):
            b.lathe([(0, .1), (.3, .7)], (0, -.3, z), (0, -9, z), "paint", WHT, 16)


for k in ("curved", "straight", "double", "mimic_wall", "lever_desk", "sync_panel"):
    asset(C, f"console_{k}", console, k)
for n, q, c, k in (("switchgear_4", 4, LGR, "breaker"), ("switchgear_7", 7, "a9c2b8", "breaker"), ("relay_panel", 3, CRM, "meter"), ("metering_panel", 5, WHT, "meter"), ("control_cabinet", 1, TEA, "vent"), ("drive_cabinet", 2, ORG, "vent"), ("server_row", 4, DGR, "vent"), ("exciter_cabinet", 3, BLU, "meter")):
    asset(C, n, cabinet, q, c, k)
for k in ("main", "aux", "spare"):
    asset(C, f"transformer_{k}", trafo, k)
for k in ("disconnector", "breaker_hv", "surge_arrester", "bus_support", "current_trafo", "busbar_10", "yard_gantry", "pylon_tall", "pylon_short", "pylon_corner", "lightning_mast", "cable_trench"):
    asset(C, k, yard, k)
for k in ("straight", "bend", "riser"):
    asset(C, f"cable_tray_{k}", tray, k, col=False)
for k in ("junction_box", "emergency_light", "bulkhead_light", "cctv_camera", "siren", "speaker", "estop_wall", "sensor_seismic", "battery_rack", "rov_console", "radio_mast"):
    asset(C, k, fitting, k, col=k in ("battery_rack", "rov_console", "radio_mast"))
asset(C, "power_line_60", lambda b: [sweep(b, [(x, -30 + j * 6, -3.2 * sin(pi * j / 10)) for j in range(11)], .035, "rubber", BLK, 4) for x in (-7, 0, 7)], col=False)
asset(C, "power_drop", lambda b: [sweep(b, [(x, -j * 2, -.22 * j * (10 - j) * .3 - j * 1.1) for j in range(9)], .03, "rubber", BLK, 4) for x in (-1.5, 0, 1.5)], col=False)
