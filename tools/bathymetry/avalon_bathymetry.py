"""New Avalon seabed: writes water.bathymetry into build/Examples/NewAvalon.world.json.

python tools/bathymetry/avalon_bathymetry.py [--preview]

Depth targets come from the repo's own plans:
  * docs/EXPEDITIONS.md: the four dive sites have about 26-38 m of water; offshore exceeds 50 m.
  * scripts/quad/sports/tackle.gd: perch, bluegill, koi, carp, bass and trout bite in 0.1-8 m;
    flounder 1-12 m; mackerel, snapper and cod 2-36 m; tuna 6 m+ and marlin 9 m+ (offshore line).
  * scripts/expedition/secrets.gd: depth markers at 7-9 m on three of the dive sites.
  * scripts/world/parkour_space.gd / swim.gd: wading starts in the shallows, snorkel then dive.

Zones (water depth over the bed):
  river / channel (narrow water)  wade 0-1 m at the bank, channel 4-5.5 m
  pond (small park water)         0-4.5 m
  lake                            snorkel shelf 1-3.5 m for the first 50 m, then 6-12 m
  sea                             beach shelf 1-5 m (snorkel), reefs rising to 2-3 m,
                                  continental shelf 14-45 m, drop-off to 80-320 m deep sea
  dive holes                      the four documented expedition sites, 26-38 m
  harbor                          Fort Heron naval port dredged to 9 m

Stored as bed depth below the ground (what WaterMap.bed_depth() returns), square-root
encoded in an LA8 PNG (L = sqrt(depth / bed_max), A = 1 where the map applies).
"""
import base64
import io
import os
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as nd

ROOT = Path(__file__).resolve().parents[2]
WORLD = ROOT / "build" / "Examples" / "NewAvalon.world.json"
BED_MAX = 330.0
REVISION = 2            # bump when the chart changes: older saves with the same water then take the new one
DIVES = {"Lake Sterling Deep": 30.0, "Lake Wintergreen Deep": 30.0, "East Shore Deep": 38.0, "West River Deep": 26.0}
PORTS = [(1400.0, 926.0, 9.0, 170.0)]          # Heron.PORT: x, z, depth, radius


def profile(d, xs, ys):
    return np.interp(d, xs, ys)


def build(data):
    w = data["water"]
    span = float(w["span"])
    n = 1024
    cell = span / n
    mask = np.array(Image.open(io.BytesIO(base64.b64decode(w["mask"]))).convert("L")) > 127
    level = float(w.get("level", -0.35))
    dist = nd.distance_transform_edt(mask) * cell                       # metres to the shore
    # How wide the water is around each cell: the deepest point within 250 m.
    reach = int(round(250 / cell))
    local = nd.maximum_filter(dist, size=2 * reach + 1)
    lab, count = nd.label(mask, structure=np.ones((3, 3)))
    sizes = nd.sum(mask, lab, range(count + 1)) * cell * cell
    small = np.isin(lab, [i for i in range(1, count + 1) if sizes[i] < 80000])
    zz, xx = (np.mgrid[0:n, 0:n] + .5) * cell - span / 2
    sea = (zz > 1000) & mask & ~small
    river = mask & ~sea & ~small & (local < 60)
    lake = mask & ~sea & ~small & ~river

    depth = np.zeros((n, n))
    depth[river] = profile(dist[river], [0, 6, 15, 30, 60], [0, .8, 2.0, 4.0, 5.5])
    depth[small] = profile(dist[small], [0, 8, 25, 60, 111], [0, .7, 1.8, 3.2, 4.5])
    depth[lake] = profile(dist[lake], [0, 8, 25, 50, 90, 150, 250], [0, .9, 2.2, 3.5, 6, 9, 12])
    depth[sea] = profile(dist[sea], [0, 10, 40, 90, 200, 400, 700, 1000, 1300, 1900], [0, 1.0, 2.5, 5, 14, 28, 45, 80, 180, 320])
    # Blend lake and river into the sea where they meet so there is no step.
    near_sea = nd.distance_transform_edt(~sea) * cell
    seam = mask & ~sea & (near_sea < 200)
    t = np.clip(near_sea[seam] / 200, 0, 1)
    sea_like = profile(dist[seam], [0, 10, 40, 90, 200, 400], [0, 1.0, 2.5, 5, 14, 28])
    depth[seam] = depth[seam] * t + np.minimum(sea_like, depth[seam] + 20) * (1 - t)

    def around(x, z):
        return np.hypot(xx - x, zz - z)

    # Snorkel reefs on the sea shelf: 200-300 m out, at least 700 m apart.
    reefs = []
    rr, cc = np.nonzero(sea & (dist > 200) & (dist < 300) & (zz < 1900))
    order = np.argsort(xx[rr, cc])
    for i in order[::37]:
        x, z = xx[rr[i], cc[i]], zz[rr[i], cc[i]]
        if all(np.hypot(x - a, z - b) > 700 for a, b, _ in reefs):
            reefs.append((x, z, 2.2 + .6 * (len(reefs) % 3)))
    for x, z, top in reefs:
        r = around(x, z)
        k = mask & (r < 90)
        shape = top + (np.clip(r[k] / 90, 0, 1) ** 2) * (depth[k] - top)
        shape += .5 * np.sin(xx[k] * .09) * np.cos(zz[k] * .07) * (r[k] < 60)   # bommies
        depth[k] = np.minimum(depth[k], np.maximum(shape, 1.2))
    # Documented dive holes keep their depth, with a wall dropping from the shelf.
    sites = data["city"]["expedition_sites"]
    for key, target in DIVES.items():
        x, z = sites[key]
        r = around(x, z)
        k = mask & (r < 95)
        bowl = target * (1 - np.clip((r[k] - 28) / (95 - 28), 0, 1) ** 1.6)
        depth[k] = np.maximum(depth[k], bowl)
    for x, z, target, radius in PORTS:
        r = around(x, z)
        k = mask & (r < radius)
        depth[k] = np.maximum(depth[k], target * (1 - np.clip((r[k] - radius * .55) / (radius * .45), 0, 1)))
    # Smooth inside the water only, so the bed has no kinks.
    weight = nd.gaussian_filter(mask.astype(float), 1.2)
    depth = np.where(mask, nd.gaussian_filter(depth * mask, 1.2) / np.maximum(weight, 1e-3), 0)
    # Overdue Island (tools/blender/prehistoric_shape.py): dry under the island, then the same
    # slope as the island's own skirt, a 25 m shelf for snorkelling and diving, then the deep sea.
    sys.path.insert(0, str(ROOT / "tools" / "blender"))
    import prehistoric_shape as isle
    off = -isle.sdf(xx - isle.ORIGIN[0], zz - isle.ORIGIN[1])          # metres inland (negative offshore)
    out = np.clip(-off, 0, None)
    shelf = np.where(out <= 75, .18 * out, np.where(out <= 250, 13.5 + (out - 75) * .07, 25.75 + (out - 250) * .25))
    near = mask & (out < 900)
    depth[near] = np.minimum(depth[near], shelf[near])
    for key, target in DIVES.items():                          # keep the documented sites exact
        x, z = sites[key]
        k = mask & (around(x, z) < 26)
        depth[k] = np.maximum(depth[k], target)

    bed = np.where(mask, depth - level, 0.0)                   # flat ground, base 0: bed below the ground
    cover = nd.binary_dilation(mask, iterations=4)
    lum = np.clip(np.sqrt(np.clip(bed, 0, None) / BED_MAX) * 255 + .5, 0, 255).astype(np.uint8)
    alpha = np.where(cover, 255, 0).astype(np.uint8)
    img = Image.fromarray(np.dstack([lum, alpha]), "LA")
    buf = io.BytesIO()
    img.save(buf, "PNG", optimize=True)
    w["bathymetry"] = base64.b64encode(buf.getvalue()).decode()
    w["bed_max"] = BED_MAX
    w["bathy_rev"] = REVISION
    return depth, mask, sea, river, lake, small, reefs, sites


def report(depth, mask, sea, river, lake, small, reefs, sites):
    def band(k):
        v = depth[k]
        return " ".join("%s:%d%%" % (name, round(100 * ((v >= a) & (v < b)).mean())) for name, a, b in
                        [("<1.5", 0, 1.5), ("1.5-5", 1.5, 5), ("5-12", 5, 12), ("12-40", 12, 40), ("40-100", 40, 100), ("100+", 100, 1e9)])
    for name, k in [("sea", sea), ("lake", lake), ("river", river), ("pond", small)]:
        if k.any():
            print("%-5s %5.2f km2  max %5.1f m  %s" % (name, k.sum() * (5680 / 1024) ** 2 / 1e6, depth[k].max(), band(k)))
    for x, z, top in reefs:
        print("reef at (%d, %d) top %.1f m" % (x, z, top))
    for key in DIVES:
        x, z = sites[key]
        c, r = int((x + 2840) / 5680 * 1024), int((z + 2840) / 5680 * 1024)
        print("%s %.1f m" % (key, depth[r, c]))


def preview(depth, mask, path):
    stops = [(0, (120, 225, 205)), (1.5, (70, 200, 200)), (5, (40, 150, 190)), (12, (25, 100, 165)),
             (40, (15, 60, 120)), (100, (10, 30, 80)), (320, (5, 10, 35))]
    xs = [s[0] for s in stops]
    rgb = np.stack([np.interp(depth, xs, [s[1][i] for s in stops]) for i in range(3)], -1)
    rgb[~mask] = (205, 200, 180)
    Image.fromarray(rgb.astype(np.uint8)).save(path)


if __name__ == "__main__":
    data = json.loads(WORLD.read_text(encoding="utf8"))
    result = build(data)
    report(*result)
    if "--preview" in sys.argv:
        preview(result[0], result[1], Path(__file__).with_name("new_avalon_depths.png"))
    if "--dry" not in sys.argv:
        WORLD.write_text(json.dumps(data, separators=(",", ":")), encoding="utf8")
        print("wrote", WORLD, "bathymetry", len(data["water"]["bathymetry"]) // 1024, "KB")
