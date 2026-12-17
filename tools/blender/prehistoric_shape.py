"""Overdue Island: shape, heights and layout, shared by prehistoric.py (Blender) and
tools/bathymetry/avalon_bathymetry.py. numpy only. Local metres: x east, z south (game axes),
origin at ORIGIN in New Avalon world coordinates. North (-z) faces the city."""
import numpy as np

ORIGIN = (400.0, 2180.0)
LEVEL = -0.35                      # New Avalon's water line
X0, Z0, STEP, NX, NZ = -640.0, -460.0, 5.0, 257, 185

# Lobes: centre x, z, radius x, z, angle. The bay is cut out of the north shore.
LOBES = [(0, 20, 470, 250, .12), (330, -60, 230, 190, -.3), (-420, -90, 170, 150, .5), (-120, 210, 230, 170, 0)]
BAY = (60, -250, 120)
VOLCANO = (-150, 200)

PLACES = {
    "gate": (60, -122), "dock": (60, -150), "lodge": (60, -82), "depot": (138, -96), "station": (-26, -96),
    "springs": VOLCANO,
}
TOWERS = {"Meadow Tower": (232, -118), "Hollow Tower": (100, 112), "Gully Tower": (-232, -84), "Arrears Tower": (-40, 118)}
# Ranges: centre, radii, fenced (predators) or open, residents.
RANGES = {
    "Long Meadow": ((300, -20), (125, 80), False, [("Brachiosaurus", 3), ("Triceratops", 5)]),
    "Plated Flats": ((340, 110), (70, 55), False, [("Stegosaurus", 3), ("Ankylosaurus", 3)]),
    "Fern Gully": ((-280, 10), (100, 70), False, [("Parasaurolophus", 5), ("Struthiomimus", 6)]),
    "Tyrant Hollow": ((60, 190), (80, 58), True, [("Tyrannosaurus", 2)]),
    "Raptor Ridge": ((-420, -100), (60, 50), True, [("Deinonychus", 5)]),
}
NESTS = [(-312, 42), (-232, 58), (-338, -18)]
TRACKS = [(26, 118), (110, 124), (156, 162), (158, 212), (130, 244)]
BLIND = (104, 256)
ROUTE_KEYS = [(138, -96), (240, -86), (360, -78), (440, 30), (300, 92), (150, 128), (40, 70),
              (-90, 30), (-200, -40), (-330, -60), (-330, -175), (-230, -160), (-120, -110), (20, -70)]
STOPS = {"Tar Pit Garage": 0, "Long Meadow": 2, "Plated Flats": 3, "Tyrant Hollow": 5, "Arrears Tower": 6,
         "Fern Gully": 9, "Raptor Ridge": 10}


def _ellipse(x, z, cx, cz, rx, rz, a):
    u = (x - cx) * np.cos(a) + (z - cz) * np.sin(a)
    w = -(x - cx) * np.sin(a) + (z - cz) * np.cos(a)
    k = np.sqrt((u / rx) ** 2 + (w / rz) ** 2)
    return (k - 1) * min(rx, rz)


def _smin(a, b, k=60.0):
    h = np.clip(.5 + .5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)


def sdf(x, z):
    """Signed distance to the coast in metres, negative on land."""
    x = np.asarray(x, float)
    z = np.asarray(z, float)
    d = _ellipse(x, z, *LOBES[0])
    for lobe in LOBES[1:]:
        d = _smin(d, _ellipse(x, z, *lobe))
    bay = BAY[2] - np.hypot(x - BAY[0], z - BAY[1])
    d = -_smin(-d, -bay, 40.0)            # cut the bay (smooth max)
    d += 14 * np.sin(x / 37 + 1.3) * np.cos(z / 29) + 8 * np.sin((x + z) / 17)
    return d


def _bump(x, z, c, r, h, p=2.0):
    return h * np.exp(-(np.hypot(x - c[0], z - c[1]) / r) ** p)


def route(step=4.0):
    """The safari loop: closed Catmull-Rom through ROUTE_KEYS, sampled every `step` metres."""
    keys = np.array(ROUTE_KEYS, float)
    n = len(keys)
    pts = []
    for i in range(n):
        p0, p1, p2, p3 = keys[(i - 1) % n], keys[i], keys[(i + 1) % n], keys[(i + 2) % n]
        for t in np.linspace(0, 1, 40, endpoint=False):
            t2, t3 = t * t, t * t * t
            pts.append(.5 * (2 * p1 + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    pts = np.array(pts)
    seg = np.linalg.norm(np.roll(pts, -1, 0) - pts, axis=1)
    dist = np.concatenate([[0], np.cumsum(seg)])
    total = dist[-1]
    closed = np.vstack([pts, pts[:1]])
    s = np.arange(0, total, step)
    return np.stack([np.interp(s, dist, closed[:, 0]), np.interp(s, dist, closed[:, 1])], 1)


def _raw(x, z):
    s = -sdf(x, z)                                          # metres inland
    beach = LEVEL + np.clip(s, -80, 30) * np.where(s < 0, .18, .06)
    beach = np.maximum(beach, LEVEL - 14)
    inland = np.clip((s - 30) / 60, 0, 1)
    inland = inland * inland * (3 - 2 * inland)
    hills = 5 * (np.sin(x / 61) + np.cos(z / 47) + .7 * np.sin((x - z) / 83)) + 6
    hills += _bump(x, z, (-420, -100), 90, 16) + _bump(x, z, (340, 110), 70, -4) + _bump(x, z, (420, -120), 110, 12)
    r = np.hypot(x - VOLCANO[0], z - VOLCANO[1])
    cone = 96 * np.exp(-(r / 118) ** 1.5) - 30 * np.exp(-(r / 34) ** 2)
    h = beach + inland * (np.maximum(hills, 0) + .02 * np.clip(s - 30, 0, 400)) + np.clip(s / 60, 0, 1) * cone
    # Ranges flatten into grassland so the herds stay in view.
    for name, ((cx, cz), (rx, rz), _, _) in RANGES.items():
        k = np.clip(1.3 - np.sqrt(((x - cx) / rx) ** 2 + ((z - cz) / rz) ** 2), 0, 1)
        h = h * (1 - .7 * k) + .7 * k * np.minimum(h, 4 + .3 * hills)
    return h


def _flatten(x, z, h):
    road = route()
    best = np.full(x.shape, 1e9)
    road_h = np.zeros(x.shape)
    rh = _raw(road[:, 0], road[:, 1])
    rh = np.convolve(np.concatenate([rh[-6:], rh, rh[:6]]), np.ones(13) / 13, "valid")
    for (px, pz), y in zip(road, rh):
        d = np.hypot(x - px, z - pz)
        closer = d < best
        best = np.where(closer, d, best)
        road_h = np.where(closer, y, road_h)
    w = np.clip((14 - best) / 9, 0, 1)
    h = h * (1 - w) + road_h * w
    for c, r in [(PLACES["lodge"], 34), (PLACES["depot"], 26), (PLACES["station"], 20), (PLACES["gate"], 12)] + [(p, 9) for p in TOWERS.values()] + [(BLIND, 7)]:
        d = np.hypot(x - c[0], z - c[1])
        ring = np.linspace(0, 2 * np.pi, 16, endpoint=False)
        probe = [(c[0] + f * r * np.cos(t), c[1] + f * r * np.sin(t)) for f in (0, .5, 1) for t in ring]
        pad = float(np.mean(_raw(np.array([q[0] for q in probe]), np.array([q[1] for q in probe]))))
        pad = max(pad, 1.4)
        w = np.clip((r + 26 - d) / 26, 0, 1)
        w = w * w * (3 - 2 * w)
        h = h * (1 - w) + pad * w
    return h, road, rh


def grid():
    """Heights on the shared grid (NZ rows of NX), the route and its heights."""
    xs = X0 + STEP * np.arange(NX)
    zs = Z0 + STEP * np.arange(NZ)
    x, z = np.meshgrid(xs, zs)
    h = _raw(x, z)
    h, road, rh = _flatten(x, z, h)
    return xs, zs, h, road, rh


def height(h, x, z):
    """The game's lookup: the same two triangles per cell as the exported mesh."""
    u = (x - X0) / STEP
    w = (z - Z0) / STEP
    i = int(np.clip(np.floor(u), 0, NX - 2))
    j = int(np.clip(np.floor(w), 0, NZ - 2))
    fu, fw = np.clip(u - i, 0, 1), np.clip(w - j, 0, 1)
    a, b, c, d = h[j, i], h[j, i + 1], h[j + 1, i], h[j + 1, i + 1]
    if fu > fw:
        return a + (b - a) * fu + (d - b) * fw
    return a + (c - a) * fw + (d - c) * fu


if __name__ == "__main__":
    from PIL import Image
    xs, zs, h, road, rh = grid()
    print("height range %.1f .. %.1f" % (h.min(), h.max()))
    for name, p in list(PLACES.items()) + list(TOWERS.items()) + [(k, v[0]) for k, v in RANGES.items()] + [("nest", n) for n in NESTS] + [("track", t) for t in TRACKS]:
        print("%-16s inland %6.1f  h %5.1f" % (name, -float(sdf(p[0], p[1])), height(h, *p)))
    print("route %d points, inland min %.1f" % (len(road), float((-sdf(road[:, 0], road[:, 1])).min())))
    v = np.clip((h - LEVEL) / 100, 0, 1)
    img = np.stack([v * 200 + 40, v * 150 + 90, v * 80 + 40], -1)
    img[h < LEVEL] = (30, 90, 150)
    for px, pz in road:
        i, j = int((px - X0) / STEP), int((pz - Z0) / STEP)
        img[j, i] = (240, 200, 120)
    Image.fromarray(img.astype(np.uint8)).resize((NX * 3, NZ * 3), Image.NEAREST).save("build/overdue_island_heights.png")
