"""Ironridge terrain: the terraced pit, its haul road, the flooded western quarry and the works strip."""
from math import cos, hypot, pi, radians, sin
import numpy as np
from kit.ground import Ground, fbm, mix, smooth
from kit.layout import curve

BOX = (-700, 700, -600, 600)
PIT, RX, RY, DEEP, BENCH = (120, 40), 400.0, 330.0, 150.0, 18.75
LAKE, LX, LY, RIM, WET, BED = (-500, 180), 125.0, 90.0, 15.0, -12.0, -57.0
STRIP = -455                                               # centre line of the works strip
SHAFT = (150, 525)
PADS = dict(admin=(-575, -400, 200, 200), garage=(-375, -235, 110, 90), visitor=(-322, 40, 44, 80), explosives=(570, 490, 150, 120), mine=(150, 540, 150, 80), race=(-480, 470, 120, 70), east=(610, -120, 110, 130))


def base(x, y):
    """Countryside before anything was dug."""
    h = 3 + fbm(x, y, 420, 3, 4) * 9 + fbm(x, y, 90, 5, 3) * 2
    d = np.maximum(np.abs(x) / 700, np.abs(y) / 600)
    h = h + smooth(.82, 1.5, d) * 22 + smooth(.95, 2.6, d) * (60 + 90 * np.abs(fbm(x, y, 600, 9, 5)))
    return h - smooth(-250, -330, y) * smooth(1.35, 1.0, d) * h


def profile(q):
    """Depth of the stepped pit at normalised radius q."""
    f = np.clip((1 - q) / .7, 0, 1) * 8
    k = np.floor(f)
    return np.minimum(k + smooth(0, .26, f - k), 8) * BENCH


def spiral():
    """Haul road from the south rim to the floor; the grade stays near one in eleven."""
    pts, a, s = [], radians(-112), 0.0
    ang = a
    while s <= 1:
        q = 1.0 - .7 * s
        x, y = PIT[0] + RX * q * cos(ang), PIT[1] + RY * q * sin(ang)
        pts.append((x, y, -DEEP * s))
        r = hypot(RX * q * sin(ang), RY * q * cos(ang))
        ang += 8 / r
        s += 8 / 1660
    return pts


HAUL = spiral()
_n = min((p for p in HAUL if p[1] > PIT[1]), key=lambda p: abs(p[0] - 120))
UPPER = round(_n[2], 1)                                    # the upper mine opens straight off the haul road
PORTALS = ((120, 10 * round(_n[1] / 10) + 30, UPPER), (120, 150, -150.0))


def build():
    g = Ground(*BOX, 2.5)
    X, Y = g.X, g.Y
    g.H = base(X, Y)
    for x, y, w, d in PADS.values():
        g.pad(x, y, w, d, margin=34)
    g.pad(*PADS["mine"], z=.3, margin=34)
    g.pad(0, STRIP, 960, 290, 0.0, margin=40)
    a = np.arctan2((Y - PIT[1]) / RY, (X - PIT[0]) / RX)
    q = np.hypot((X - PIT[0]) / RX, (Y - PIT[1]) / RY) * (1 + .022 * fbm(X, Y, 130, 11, 3) + .012 * np.sin(5 * a))
    depth = profile(q)
    g.H = np.where(q < 1, g.H * smooth(.9, 1, q) - depth, g.H) + np.where(q < 1, fbm(X, Y, 14, 21, 2) * .5, 0)
    haul = HAUL
    g.road(haul, 9, 1.5, .9, 1, 40)
    u = np.hypot((X - LAKE[0]) / LX, (Y - LAKE[1]) / LY) * (1 + .1 * fbm(X, Y, 70, 17, 3))
    ring = smooth(1.5, 1.04, u)
    top = g.H * (1 - ring) + RIM * ring
    bed = BED + 9 * smooth(.35, .8, u) + fbm(X, Y, 30, 8, 3) * 2
    bowl = bed + (WET + 3 - bed) * smooth(.80, .86, u)
    g.H = np.where(u < 1.04, bowl + (top - bowl) * smooth(.93, 1.02, u), top)
    for x, y, z in PORTALS:                                # working platform in front, sound rock behind
        w = np.abs(X - x)
        yard = (w < 24) & (Y < y + .1) & (Y > y - 26)
        g.H = np.where(yard, z, g.H)
        g.paved[yard] = 3
        back = (w < 22) & (Y > y) & (Y < y + 40)
        g.H = np.where(back, np.maximum(g.H, z + np.minimum((Y - y) * 4, 21)), g.H)
        g.cut_hole(x - 5, x + 5, y, y + 7.6)
    roads = routes(g)
    roads["ramp"] = ramp()
    for k, pts in roads.items():
        g.road(pts, 5 if k != "bike" else 2, 1.2, .8, 2 if k == "gate" else 1, 30)
    for k in ("admin", "garage", "visitor", "explosives"):  # building sites stay level where a road passes
        g.pad(*PADS[k][:4], margin=8)
    return g, haul, roads


def drape(g, pts, n=10, closed=False):
    """Smooth a hand-drawn line and give it a gentle profile over the land."""
    c = curve(pts, n, closed)
    z = np.array([float(g.at(x, y)) for x, y in c])
    for _ in range(30):
        z[1:-1] = (z[:-2] + 2 * z[1:-1] + z[2:]) / 4
        if closed:
            z[0] = z[-1] = (z[1] + z[-2]) / 2
    return [(x, y, float(h)) for (x, y), h in zip(c, z)]


def routes(g):
    R = {}
    R["gate"] = drape(g, [(-700, -315), (-660, -312), (-600, -318), (-540, -318), (-470, -318), (-455, -320)])
    R["works"] = drape(g, [(-455, -320), (-400, -322), (-300, -318), (-200, -312), (-60, -312), (40, -316), (200, -318), (400, -318), (480, -300)])
    R["east"] = drape(g, [(480, -300), (560, -230), (580, -120), (590, 40), (592, 200), (580, 340), (560, 430)])
    R["north"] = drape(g, [(560, 430), (505, 432), (425, 462), (300, 490), (180, 496), (40, 480), (-120, 430), (-230, 330), (-300, 220), (-318, 120)])
    R["west"] = drape(g, [(-318, 120), (-345, 40), (-350, -60), (-365, -150), (-375, -190), (-400, -290), (-400, -322)])
    R["lake"] = drape(g, [(-300, 220), (-345, 330), (-430, 400), (-480, 440)])
    R["bike"] = drape(g, [(-480, 440), (-590, 420), (-660, 330), (-672, 180), (-650, 30), (-560, -30), (-450, -20), (-350, 60), (-330, 190), (-345, 300), (-410, 390), (-480, 440)], 12)
    return R


def ramp():
    """Feeder road from the works strip to the top of the spiral."""
    x, y, z = spiral()[0]
    return [(x - 30, -318, 0), (x - 18, -300, 0), (x - 4, y - 4, 0), (x, y, 0)]


def paint(x, y, z, nz, paved):
    """Material and colour for every terrain triangle."""
    n = fbm(x, y, 26, 31, 3)
    q = np.hypot((x - PIT[0]) / RX, (y - PIT[1]) / RY)
    u = np.hypot((x - LAKE[0]) / LX, (y - LAKE[1]) / LY)
    dug = (q < 1.02) | (u < 1.06)
    steep = nz < .74
    mat = np.where(steep, 0, np.where(dug, 1, 3))
    rgb = mix(["6f9448", "86a552", "9cb35c", "b3b468"], 1.5 + n * 1.6)
    band = (z / 6.2 + fbm(x, y, 80, 41, 2) * .8) % 5
    rock = mix(["b98a68", "c99c74", "a9785a", "d3ae86", "b4876a", "b98a68"], band)
    grey = mix(["a39a8c", "b5ab9a", "c2b8a4", "a8a092", "b9ae9b", "a39a8c"], band)
    dirt = mix(["b08a62", "c19a70", "cca67c", "d4b48c"], 1.5 + n * 1.5)
    stone = np.where((q < 1.02)[:, None], rock, grey)
    rgb = np.where((mat == 0)[:, None], stone, np.where((mat == 1)[:, None], dirt, rgb))
    under = (u < 1) & (z < WET)
    rgb = np.where(under[:, None], rgb * [.62, .95, .92], rgb)
    bare = (mat == 3) & (nz < .9)
    rgb = np.where(bare[:, None], mix(["9a9a58", "b5a568"], .5 + n * .5), rgb)
    for k, (m, tab) in {1: (2, ["bda27e", "ccb08a"]), 2: (4, ["6f7478", "7c8184"]), 3: (2, ["b5a78e", "c4b69c"])}.items():
        w = (paved == k) & (nz > .6)
        mat = np.where(w, m, mat)
        rgb = np.where(w[:, None], mix(tab, .5 + n * .5), rgb)
    return mat, rgb * (1 + .05 * fbm(x, y, 5, 77, 1))[:, None]
