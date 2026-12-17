"""Titan valley: the gorge at the dam, the reservoir upstream, the river downstream and the mountains."""
import numpy as np
from kit.ground import Ground, fbm, mix, smooth
from kit.layout import curve
from .shape import CREST, DECK, TAIL, WATER

BOX = (-1100, 1100, -600, 3200)
SHORE = ((-2600, 150), (-400, 150), (-79, 183), (60, 235), (300, 400), (800, 760), (1400, 900), (2100, 820), (2600, 520), (2880, 220), (3000, 8), (3400, 2), (6000, 2))
VILLAGE = (-480, 700, 127.0)
PADS = dict(west=(-292, -62, 150, 130, CREST), east=(292, -62, 150, 130, CREST), terrace=(-165, -215, 100, 110, DECK), switch=(165, -335, 130, 130, DECK), marina=(-425, 268, 90, 70, WATER + 2.5), camp=(640, 420, 90, 70, None), look=(-640, -330, 60, 50, None))
YARD = (-51, -100, 126, 104)                               # deck round the powerhouse


def shore(y):
    ys, ws = zip(*SHORE)
    return np.interp(y, ys, ws)


def bend(y):
    """The reservoir winds; the valley at the dam does not."""
    return smooth(250, 1300, y) * 90 * np.sin((np.asarray(y) - 250) / 520)


def base(x, y):
    d = np.abs(x - bend(y))
    w = shore(y) * (1 + .13 * fbm(x * .3, y, 240, 5, 3) * smooth(120, 500, y))
    bed = np.interp(y, (-100, 200, 2400, 3000, 3300), (0, 4, 96, 165, 190))
    t = d / np.maximum(w, 1)
    up = np.where(t < 1, bed + (WATER - bed) * np.clip(t, 0, 1) ** 1.9, WATER + (d - w) * .55)
    gorge = np.where(d < 190, np.maximum(0, d - 112) * 180 / 78, 180 + (d - 190) * .42)
    floor = np.interp(y, (-3000, -600), (2, 15))
    down = np.where(d < 150, floor, floor + (d - 150) * 1.02)
    down = np.where(down > 175, 175 + (down - 175) * .5, down)
    a, b = smooth(-330, -150, y), smooth(20, 240, y)
    h = (down * (1 - a) + gorge * a) * (1 - b) + up * b
    high = smooth(WATER + 4, WATER + 120, h)
    ridge = 1 - np.abs(fbm(x, y, 520, 12, 5))
    h = h + high * ((ridge - .6) * 170 + fbm(x, y, 110, 14, 4) * 30)
    h = h + fbm(x, y, 60, 15, 3) * 4 * smooth(30, 120, np.abs(y + 60)) * smooth(0, 30, np.abs(h - WATER)) * (d > 130)
    r = np.abs(x - 24 * np.sin((y + 250) / 260) * smooth(-300, -600, y))
    river = smooth(62, 44, r) * smooth(-230, -290, y)
    return h * (1 - river) + (floor - 18) * river


def build():
    g = Ground(*BOX, 5.0)
    X, Y = g.X, g.Y
    g.H = base(X, Y)
    for x, y, w, d, z in PADS.values():
        g.pad(x, y, w, d, z, margin=60 if z is None or z > 100 else 34, kind=3)
    vx, vy, vz = VILLAGE
    g.pad(vx, vy, 230, 180, vz, kind=0, margin=110)
    x, y, w, d = YARD
    g.H = np.where((np.abs(X - x) <= w / 2) & (Y < -48) & (Y >= -150), DECK - .06, g.H)
    g.paved[(np.abs(X - x) <= w / 2) & (Y < -48) & (Y >= -150)] = 3
    pool = ((X > 13) & (X < 112) & (Y < -55) & (Y > -155)) | ((np.abs(X) < 112) & (Y < -150) & (Y > -262))
    g.H = np.where(pool, -6, g.H)
    g.cut_hole(-112, 12, -115, -85)
    toe = (Y > -82) & (Y < 2) & (np.hypot(X, Y + 260) > 186) & (np.abs(X) < 108) & ~((np.abs(X - x) <= w / 2) & (Y < -48))
    g.H = np.where(toe, np.minimum(g.H, -2), g.H)
    R = routes(g)
    for k, pts in R.items():
        g.road(pts, 5 if k in ("pass", "east_gate", "west_gate") else 2, 1.8, 1.2, 2 if k in ("pass", "east_gate", "west_gate") else 1, 34)
    for n in ("west", "east"):
        x, y, w, d, z = PADS[n]
        g.pad(x, y, w, d, z, margin=8)
    return g, R


def routes(g):
    R = {}
    R["pass"] = curve([(-300, -118, 180), (-308, -220, 170), (-292, -400, 152), (-280, -520, 138), (-262, -552, 133), (-240, -530, 128), (-232, -400, 110), (-226, -290, 95), (-212, -268, 90), (-196, -290, 85), (-190, -400, 66), (-186, -520, 46), (-170, -556, 40), (-152, -530, 34), (-142, -420, 20), (-140, -300, 15), (-150, -268, 15)], 8)
    R["west_gate"] = curve([(-212, -66, 180), (-250, -70, 180), (-300, -80, 180), (-360, -100, 182), (-440, -110, 188), (-560, -90, 200), (-700, -120, 215), (-900, -100, 235), (-1098, -130, 250)], 6)
    R["east_gate"] = curve([(212, -66, 180), (250, -70, 180), (300, -80, 180), (360, -100, 182), (460, -80, 190), (620, -60, 204), (800, -90, 220), (1098, -60, 240)], 6)
    R["marina"] = drape(g, [(-352, -20), (-400, 60), (-430, 160), (-425, 240)])
    R["summit"] = drape(g, [(-365, -110), (-430, -190), (-520, -230), (-560, -300), (-625, -322)], 10)
    R["shore"] = drape(g, [(365, -20), (430, 80), (520, 200), (590, 320), (630, 400)], 10)
    return R


def drape(g, pts, n=8):
    c = curve(pts, n)
    z = np.array([max(float(g.at(x, y)), WATER + 2) for x, y in c])
    for _ in range(24):
        z[1:-1] = (z[:-2] + 2 * z[1:-1] + z[2:]) / 4
    return [(x, y, float(h)) for (x, y), h in zip(c, z)]


def paint(x, y, z, nz, paved):
    n = fbm(x, y, 34, 31, 3)
    wet = (z < WATER - 1) & (y > -40)
    river = (z < TAIL) & (y < -40)
    rim = (np.abs(z - WATER) < 5) & (y > 20) & (nz > .5)
    steep = nz < .7
    mat = np.where(steep, 0, np.where(wet | river, 1, np.where(rim, 2, 3)))
    rgb = mix(["557f3f", "6b9648", "83a955", "9ab563"], 1.5 + n * 1.6)
    alp = smooth(250, 360, z + n * 30)[:, None]
    rgb = rgb * (1 - alp) + mix(["a9ac80", "b8b592"], .5 + n * .5) * alp
    band = (z / 9 + x / 60 + fbm(x, y, 90, 41, 2)) % 5
    stone = mix(["8d8f8c", "a3a29a", "b4b0a4", "979891", "a8a79e", "8d8f8c"], band)
    mud = mix(["6f7d63", "84896a", "97936f"], 1 + n)
    rgb = np.where((mat == 0)[:, None], stone, np.where((mat == 1)[:, None], mud, np.where((mat == 2)[:, None], mix(["c8b78f", "d6c8a2"], .5 + n * .5), rgb)))
    snow = (z + n * 26 > 385) & (nz > .62)
    rgb = np.where(snow[:, None], mix(["e4ecf2", "f7fafc"], .5 + n * .5), rgb)
    mat = np.where(snow, 1, mat)
    rgb = np.where((wet | river)[:, None], rgb * [.6, .95, .95], rgb)
    for k, (m, tab) in {1: (2, ["bda27e", "ccb08a"]), 2: (4, ["6f7478", "7c8184"]), 3: (2, ["aaa69a", "bab6a8"])}.items():
        w = (paved == k) & (nz > .6)
        mat = np.where(w, m, mat)
        rgb = np.where(w[:, None], mix(tab, .5 + n * .5), rgb)
    return mat, rgb * (1 + .05 * fbm(x, y, 7, 77, 1))[:, None]
