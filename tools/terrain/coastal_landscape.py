"""Original coastal landscape for New Avalon.

Raises the empty land of the shipped New Avalon world into a low, coastal
landscape: an inland sand ridge, rolling pine hills and dunes behind the
beaches. Everything that is already built (placed objects, street paths,
operation and expedition sites, district centres and every position written
into the game's scripts) and all water stay at their current height, and the
land blends back to 0 m around them. Heights are original procedural
generation (seeded noise), not traced from any map.

Usage:
    python tools/terrain/coastal_landscape.py --world build/Examples/NewAvalon.world.json [--write] [--preview out.png]

Without --write it only reports. TerrainMap stays the one height source; the
result is stored in the world's "terrain" dict exactly as TerrainMap.to_dict()
writes it (float32 N x N, ZSTD, base64).
"""
import argparse, base64, io, json, math, re, sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

try:
    import zstandard
except ImportError:  # pragma: no cover
    zstandard = None

N = 512
SEED = 1928
RIDGE_MAX = 46.0      # metres, highest point of the inland ridge
HILL_MAX = 30.0       # rolling pine hills
DUNE_MAX = 5.0        # dunes behind beaches
MAX_GRADE = 0.18      # steepest allowed slope (rise / run) after smoothing
KEEP = {"object": 45.0, "path": 40.0, "site": 90.0, "script": 90.0, "centre": 120.0}
BLEND = 170.0         # metres over which land rises from 0 to full height
SHORE_FLAT = 25.0     # metres of flat beach at the water line

ROOT = Path(__file__).resolve().parents[2]


def load_png(b64):
    return np.asarray(Image.open(io.BytesIO(base64.b64decode(b64))))


def cell_xy(span):
    c = (np.arange(N) + 0.5) / N - 0.5
    x, z = np.meshgrid(c * span, c * span)   # rows = z, columns = x
    return x, z


def script_points():
    pat = re.compile(r"Vector([23])\((-?\d+(?:\.\d*)?),\s*(-?\d+(?:\.\d*)?)(?:,\s*(-?\d+(?:\.\d*)?))?\)")
    pts = []
    for f in (ROOT / "scripts").rglob("*.gd"):
        if "expedition" in f.parts and f.name.startswith("cave"):
            continue  # cave space is its own environment far below the city
        for m in pat.finditer(f.read_text(encoding="utf-8", errors="ignore")):
            a, b, c = float(m.group(2)), float(m.group(3)), m.group(4)
            x, z = (a, float(c)) if m.group(1) == "3" and c is not None else (a, b)
            if max(abs(x), abs(z)) >= 150:
                pts.append((x, z))
    return pts


def protected_distance(world, span):
    """Distance (m) from every cell to the nearest thing that must stay put."""
    keep = np.zeros((N, N), bool)
    radius = np.full((N, N), 0.0)
    cs = span / N

    def stamp(x, z, r):
        i = int((z / span + 0.5) * N); j = int((x / span + 0.5) * N)
        if 0 <= i < N and 0 <= j < N:
            keep[i, j] = True
            radius[i, j] = max(radius[i, j], r)

    for o in world["objects"]:
        p = o["position"]; size = o.get("asset", {}).get("size", [0, 0, 0])
        stamp(p[0], p[2], KEEP["object"] + 0.5 * max(size[0], size[2]) * max(o.get("scale", [1, 1, 1])))
    city = world.get("city", {})
    for path in city.get("paths", []):
        pts = path["points"]
        for a, b in zip(pts, pts[1:]):
            steps = max(1, int(math.dist(a, b) / (cs * 0.5)))
            for t in range(steps + 1):
                stamp(a[0] + (b[0] - a[0]) * t / steps, a[1] + (b[1] - a[1]) * t / steps, KEEP["path"])
    for site in city.get("operations", {}).get("sites", []):
        at = site.get("at")
        if isinstance(at, list) and len(at) >= 2:
            stamp(at[0], at[-1], KEEP["site"])
    for at in city.get("expedition_sites", {}).values():
        stamp(at[0], at[-1], KEEP["site"])
    for at in city.get("district_centers", {}).values():
        stamp(at[0], at[-1], KEEP["centre"])
    for x, z in script_points():
        stamp(x, z, KEEP["script"])
    # distance to each protected cell minus that cell's own radius
    dist = np.full((N, N), 1e9)
    for r in sorted(set(radius[keep].round(0))):
        sel = keep & (radius.round(0) == r)
        d = ndimage.distance_transform_edt(~sel) * cs - r
        dist = np.minimum(dist, d)
    return np.maximum(dist, 0.0)


def water_distance(world, span):
    mask = load_png(world["water"]["mask"])
    if mask.ndim > 2:
        mask = mask[..., 0]
    wet = np.asarray(Image.fromarray(mask).resize((N, N), Image.BILINEAR)) > 40
    land_dist = ndimage.distance_transform_edt(~wet) * (span / N)
    return wet, land_dist


def noise(shape, scale_cells, rng):
    g = rng.standard_normal(shape)
    n = ndimage.gaussian_filter(g, scale_cells, mode="wrap")
    return n / (np.abs(n).max() + 1e-9)


def landform(span):
    rng = np.random.default_rng(SEED)
    x, z = cell_xy(span)
    half = span / 2
    # inland ridge: a meandering spine along the north of the island, rising to
    # higher ground behind the lakes and tapering out toward both coasts
    spine = -0.86 * half + 0.05 * half * np.sin(x / half * 2.3 + 0.4) + 0.025 * half * np.sin(x / half * 6.1)
    across = np.exp(-((z - spine) / (0.075 * half)) ** 2)
    along = np.clip(1.0 - np.abs(x / half) ** 4, 0, 1)
    ridge = RIDGE_MAX * across * along * (0.7 + 0.3 * noise((N, N), 10, rng))
    # outer flanks west and east of the city rise into pine hills
    flank = np.clip((np.abs(x) / half - 0.80) / 0.12, 0, 1) * np.clip(1 + z / half * 0.2, 0, 1)
    # rolling hills: broad, gentle swells
    hills = HILL_MAX * (0.35 + 0.65 * flank) * np.clip(noise((N, N), 14, rng) * 1.6 + 0.3, 0, None) ** 1.2
    detail = 3.0 * noise((N, N), 5, rng)
    return np.maximum(ridge, hills) + detail


def dunes(land_dist, rng_seed=SEED + 7):
    rng = np.random.default_rng(rng_seed)
    band = np.clip((land_dist - SHORE_FLAT) / 30.0, 0, 1) * np.clip(1 - (land_dist - 60) / 120.0, 0, 1)
    ripples = np.clip(noise((N, N), 2.2, rng) * 1.8, 0, None)
    return DUNE_MAX * band * ripples


def limit_grade(h, cs, iterations=600):
    step = MAX_GRADE * cs
    for _ in range(iterations):
        lo = ndimage.minimum_filter(h, size=3) + step
        if np.all(h <= lo + 1e-4):
            break
        h = np.minimum(h, lo)
    return h


def smoothstep(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def build(world):
    span = float(world["terrain"].get("span", world["world"]["size"][0]))
    cs = span / N
    old = decode(world["terrain"])
    if old is not None and np.abs(old).max() > 1e-3:
        raise SystemExit("world terrain is not flat; refusing to overwrite authored heights")
    keep = protected_distance(world, span)
    wet, land_dist = water_distance(world, span)
    shore = smoothstep((land_dist - SHORE_FLAT) / 180.0)
    h = landform(span) * shore + dunes(land_dist)
    h *= smoothstep(keep / BLEND)
    h[wet] = 0.0
    h = np.clip(h, 0.0, None)
    h = ndimage.gaussian_filter(h, 1.2)
    h *= smoothstep(keep / BLEND) > 0  # exact zero where protected
    h[wet] = 0.0
    h = limit_grade(h, cs)
    h[keep <= 0] = 0.0
    return span, h.astype(np.float32), keep, wet


def decode(t):
    if not t.get("heights"):
        return None
    raw = zstandard.ZstdDecompressor().decompress(base64.b64decode(t["heights"]), max_output_size=N * N * 4)
    return np.frombuffer(raw, np.float32).reshape(N, N)


def encode(h, span):
    raw = h.astype("<f4").tobytes()
    comp = zstandard.ZstdCompressor(level=19).compress(raw)
    return {"n": N, "span": span, "heights": base64.b64encode(comp).decode(), "size": len(raw)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--world", default=str(ROOT / "build/Examples/NewAvalon.world.json"))
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--preview")
    a = ap.parse_args()
    if zstandard is None:
        sys.exit("pip install zstandard")
    path = Path(a.world)
    world = json.loads(path.read_text(encoding="utf-8"))
    span, h, keep, wet = build(world)
    cs = span / N
    gy, gx = np.gradient(h, cs)
    grade = np.hypot(gx, gy)
    raised = (h > 0.5).mean()
    print(f"span {span:.0f} m, cell {cs:.2f} m")
    print(f"raised land {raised*100:.1f}% of map, max {h.max():.1f} m, mean on raised {h[h>0.5].mean():.1f} m")
    print(f"protected cells with height>0: {int(((keep<=0)&(h>0)).sum())}, wet cells with height>0: {int((wet&(h>0)).sum())}")
    print(f"max grade {grade.max():.3f}, p99 {np.percentile(grade[h>0.5],99) if raised else 0:.3f}")
    if a.preview:
        v = (h / max(h.max(), 1) * 200 + 40).astype(np.uint8)
        rgb = np.stack([v, v, v], -1)
        rgb[wet] = (40, 90, 160)
        rgb[(keep <= 0) & ~wet] = (200, 80, 60)
        Image.fromarray(rgb).save(a.preview)
    if a.write:
        world["terrain"] = encode(h, span)
        path.write_text(json.dumps(world, separators=(",", ":"), ensure_ascii=False), encoding="utf-8")
        print("written", path)


if __name__ == "__main__":
    main()
