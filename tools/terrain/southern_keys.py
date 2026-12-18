"""Islands and keys in New Avalon's southern sea.

Reads data/advanced/southern_keys.json and, in the shipped New Avalon world:
  * dries the water mask where each island stands (so the game's water, swimming,
    boats and shore shader all see land there),
  * raises the shared TerrainMap into palm beaches, low sand keys and pine hills,
  * shoals the charted seabed into a shelf around each island instead of a cliff,
  * plants palms (and pines on the bigger islands) from tree assets the world
    already uses.
Shapes are seeded noise around hand-placed ellipses: original, not traced from a map.
Nothing else in the world changes. Refuses to run twice.

Usage:
    python tools/terrain/southern_keys.py [--world W] [--write] [--preview out.png]
"""
import argparse, base64, copy, io, json, math, sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).resolve().parent))
import coastal_landscape as cl  # noqa: E402  (shared terrain encode/decode)

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / "data/advanced/southern_keys.json"
MASK_N = 1024
UID_PREFIX = "southern_keys_"


def grid(n, span):
    c = (np.arange(n) + 0.5) / n - 0.5
    x, z = np.meshgrid(c * span, c * span)   # rows = z (south +), columns = x
    return x, z


def png_b64(arr, mode):
    buf = io.BytesIO()
    Image.fromarray(arr, mode).save(buf, "PNG", optimize=True)
    return base64.b64encode(buf.getvalue()).decode()


def shape_field(isl, x, z, rng_seed):
    """< 1 inside the island: an ellipse with a seeded, wavy coastline."""
    cx, cz = isl["centre"]
    rx, rz = isl["radii"]
    a = math.radians(isl["angle"])
    dx, dz = x - cx, z - cz
    u = (dx * math.cos(a) + dz * math.sin(a)) / rx
    v = (-dx * math.sin(a) + dz * math.cos(a)) / rz
    r = np.sqrt(u * u + v * v)
    th = np.arctan2(v, u)
    rng = np.random.default_rng(rng_seed)
    wob = sum(rng.uniform(0.08, 0.16) / k ** 0.7 * np.sin(k * th + rng.uniform(0, math.tau)) for k in (2, 3, 4, 6, 9))
    return r * (1.0 - wob)


def build(world, cfg):
    span = float(world["terrain"].get("span", world["world"]["size"][0]))
    water = world["water"]
    mask = np.array(Image.open(io.BytesIO(base64.b64decode(water["mask"]))).convert("L"))
    assert mask.shape == (MASK_N, MASK_N)
    heights = cl.decode(world["terrain"])
    heights = np.zeros((cl.N, cl.N), np.float32) if heights is None else heights.copy()
    wet0 = mask > 127
    mx, mz = grid(MASK_N, span)
    tx, tz = grid(cl.N, span)
    mcs, tcs = span / MASK_N, span / cl.N

    # keep-clear rules
    kc = cfg["keep_clear"]
    land0 = ~wet0
    mainland_d = ndimage.distance_transform_edt(~land0) * mcs
    problems = []
    isle_m = np.zeros_like(wet0)
    isle_t = np.zeros((cl.N, cl.N), bool)
    peak_t = np.zeros((cl.N, cl.N), np.float32)
    kind_big = np.zeros((cl.N, cl.N), bool)
    for i, isl in enumerate(cfg["islands"]):
        f_m = shape_field(isl, mx, mz, cfg["seed"] + i)
        cells = f_m < 1.0
        if not cells.any():
            problems.append(f"{isl['id']}: empty shape")
            continue
        if (~wet0 & cells).any():
            problems.append(f"{isl['id']}: overlaps existing land")
        if mainland_d[cells].min() < kc["mainland_channel_m"]:
            problems.append(f"{isl['id']}: closer than {kc['mainland_channel_m']} m to the mainland ({mainland_d[cells].min():.0f} m)")
        ov = kc["overdue_island"]
        if ((np.abs(mx - ov["centre"][0]) < ov["half"][0]) & (np.abs(mz - ov["centre"][1]) < ov["half"][1]) & cells).any():
            problems.append(f"{isl['id']}: inside Overdue Island's clearance")
        br = kc["billa_resort"]
        if (np.hypot(mx - br["centre"][0], mz - br["centre"][1])[cells] < br["radius"]).any():
            problems.append(f"{isl['id']}: inside the Billa Billa resort's clearance")
        edge = span / 2 - kc["world_edge_m"]
        if (np.maximum(np.abs(mx), np.abs(mz))[cells] > edge).any():
            problems.append(f"{isl['id']}: too near the world's edge")
        isle_m |= cells
        f_t = shape_field(isl, tx, tz, cfg["seed"] + i) < 1.0
        isle_t |= f_t
        peak_t[f_t] = np.maximum(peak_t[f_t], isl["peak"])
        if isl["kind"] == "island":
            kind_big |= f_t
    if problems:
        raise SystemExit("southern keys refused:\n  " + "\n  ".join(problems))

    # terrain: flat beach, then up to each island's peak, softened and grade-limited
    rng = np.random.default_rng(cfg["seed"])
    inside_d = ndimage.distance_transform_edt(isle_t) * tcs
    rise = cl.smoothstep((inside_d - cfg["flat_shore_m"] - cfg["beach_m"]) / 160.0)
    swell = np.clip(cl.noise((cl.N, cl.N), 4, rng) * 1.4 + 0.65, 0.2, 1.0)
    h = np.where(isle_t, 1.1 * cl.smoothstep((inside_d - cfg["flat_shore_m"]) / cfg["beach_m"]) + peak_t * rise * swell, 0.0)
    h = ndimage.gaussian_filter(h, 0.8) * (inside_d > cfg["flat_shore_m"])   # flat 0 m strip at the water, like the mainland beaches
    step = cfg["max_grade"] * tcs
    for _ in range(400):
        lo = ndimage.minimum_filter(h, size=3) + step
        if np.all(h <= lo + 1e-4):
            break
        h = np.where(isle_t, np.minimum(h, lo), h)
    h = np.where(isle_t, np.maximum(h, 0.0), 0.0)
    new_heights = np.where(isle_t, np.maximum(heights, h), heights).astype(np.float32)

    # water mask: dry the islands
    new_mask = mask.copy()
    new_mask[isle_m] = 0

    # seabed: a shelf round every island, never deeper than the chart already was
    bathy = np.array(Image.open(io.BytesIO(base64.b64decode(water["bathymetry"]))).convert("LA"))
    bed_max = float(water["bed_max"])
    d_isle = ndimage.distance_transform_edt(~isle_m) * mcs
    shelf = cfg["shore_depth_m"] + cfg["shelf_grade"] * d_isle   # 0 m distance on the island itself
    charted = bathy[..., 1] > 127
    old_depth = (bathy[..., 0] / 255.0) ** 2 * bed_max
    depth = np.where(charted, np.minimum(old_depth, shelf), shelf)
    near = d_isle < 2500   # island cells too: bilinear sampling at the shore reads them
    newb = bathy.copy()
    newb[..., 0] = np.where(near, np.clip(np.round(np.sqrt(depth / bed_max) * 255), 0, 255), bathy[..., 0]).astype(np.uint8)
    newb[..., 1] = np.where(near, 255, bathy[..., 1]).astype(np.uint8)

    return span, new_heights, new_mask, newb, isle_m, isle_t, kind_big


def plant(world, cfg, span, heights, isle_m, kind_big):
    """Palms on every island and key, pines on the hills of the bigger islands."""
    proto = {}
    for o in world["objects"]:
        a = o.get("asset")
        if isinstance(a, dict) and a.get("name") in ("Palm Tree", "Leaning Palm Tree", "Small Palm Tree", "Tall Palm Tree", "Pine Tree", "Dark Pine Tree") and o.get("layer") == "nature":
            proto.setdefault(a["name"], o)
    palms = [k for k in ("Palm Tree", "Leaning Palm Tree", "Small Palm Tree", "Tall Palm Tree") if k in proto]
    pines = [k for k in ("Pine Tree", "Dark Pine Tree") if k in proto]
    if not palms:
        raise SystemExit("no palm assets in the world to plant from")
    rng = np.random.default_rng(cfg["seed"] + 99)
    mcs = span / MASK_N
    inside = ndimage.distance_transform_edt(isle_m) * mcs
    out = []
    for i, isl in enumerate(cfg["islands"]):
        f = shape_field(isl, *grid(MASK_N, span), cfg["seed"] + i) < 1.0
        area_ha = f.sum() * mcs * mcs / 10000.0
        ys, xs = np.nonzero(f & (inside > 12))
        if len(xs) == 0:
            continue
        n_palm = max(3, int(area_ha * cfg["palms_per_ha"]))
        n_pine = int(area_ha * cfg["pines_per_ha"]) if isl["kind"] == "island" and pines else 0
        placed = []
        for want, names, band in ((n_palm, palms, (12, 90)), (n_pine, pines, (70, 1e9))):
            tries = 0
            got = 0
            while got < want and tries < want * 40:
                tries += 1
                k = rng.integers(len(xs))
                d = inside[ys[k], xs[k]]
                if not band[0] <= d <= band[1]:
                    continue
                x = (xs[k] + rng.random() - 0.5 + 0.5) * mcs - span / 2
                z = (ys[k] + rng.random() - 0.5 + 0.5) * mcs - span / 2
                if any((x - px) ** 2 + (z - pz) ** 2 < 14 ** 2 for px, pz in placed):
                    continue
                placed.append((x, z))
                name = names[rng.integers(len(names))]
                o = copy.deepcopy(proto[name])
                ti = min(cl.N - 1, max(0, int((z / span + 0.5) * cl.N)))
                tj = min(cl.N - 1, max(0, int((x / span + 0.5) * cl.N)))
                s = float(o["scale"][0]) * float(rng.uniform(0.85, 1.2))
                o.update({
                    "position": [round(x, 2), round(float(heights[ti, tj]), 2), round(z, 2)],
                    "rotation_deg": [0, int(rng.integers(360)), 0],
                    "scale": [round(s, 4)] * 3,
                    "uid": f"{UID_PREFIX}{isl['id']}_{len(placed):03d}",
                    "district": isl["name"],
                    "placement": {"mode": "ground"},
                })
                out.append(o)
                got += 1
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--world", default=str(ROOT / "build/Examples/NewAvalon.world.json"))
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--preview")
    a = ap.parse_args()
    path = Path(a.world)
    world = json.loads(path.read_text(encoding="utf-8"))
    if any(str(o.get("uid", "")).startswith(UID_PREFIX) for o in world["objects"]):
        sys.exit("southern keys are already in this world")
    cfg = json.loads(CONFIG.read_text(encoding="utf-8"))
    span, heights, mask, bathy, isle_m, isle_t, big = build(world, cfg)
    trees = plant(world, cfg, span, heights, isle_m, big)
    area = isle_m.sum() * (span / MASK_N) ** 2 / 1e6
    gy, gx = np.gradient(heights, span / cl.N)
    print(f"{len(cfg['islands'])} islands, {area:.2f} km2 of new land, peak {heights[isle_t].max():.1f} m, "
          f"max grade on islands {np.hypot(gx, gy)[isle_t].max():.3f}, {len(trees)} trees")
    if a.preview:
        rgb = np.zeros((MASK_N, MASK_N, 3), np.uint8)
        rgb[...] = (40, 90, 160)
        land = mask <= 127
        hh = np.asarray(Image.fromarray(heights).resize((MASK_N, MASK_N), Image.NEAREST))
        v = (hh / 50 * 200 + 50).clip(0, 255).astype(np.uint8)
        rgb[land] = np.stack([v, v, v], -1)[land]
        rgb[isle_m] = np.stack([v * 0 + 230, v // 2 + 120, v * 0 + 90], -1)[isle_m]
        for t in trees:
            j = int((t["position"][0] / span + 0.5) * MASK_N); i = int((t["position"][2] / span + 0.5) * MASK_N)
            rgb[max(0, i - 1):i + 2, max(0, j - 1):j + 2] = (20, 120, 40)
        Image.fromarray(rgb).save(a.preview)
    if a.write:
        world["terrain"] = cl.encode(heights, span)
        world["water"]["mask"] = png_b64(mask, "L")
        world["water"]["bathymetry"] = png_b64(bathy, "LA")
        world["water"]["bathy_rev"] = int(world["water"].get("bathy_rev", 1)) + 1
        world["objects"].extend(trees)
        path.write_text(json.dumps(world, separators=(",", ":"), ensure_ascii=False), encoding="utf-8")
        print("written", path)


if __name__ == "__main__":
    main()
