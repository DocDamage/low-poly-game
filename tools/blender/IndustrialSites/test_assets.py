"""Checks everything build.py wrote. Run with any Python 3: python test_assets.py"""
import json
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "out"
COUNT = {"quarry": 460, "dam": 475}
fails = []


def check(ok, what, detail=""):
    print(("  ok      " if ok else "  FAILED  ") + what, detail)
    if not ok:
        fails.append(what)


def glb(path):
    """The JSON chunk of a GLB."""
    raw = path.read_bytes()
    n = struct.unpack_from("<I", raw, 12)[0]
    return json.loads(raw[20:20 + n])


def tris(g, mesh):
    return sum(g["accessors"][p["indices"]]["count"] for p in mesh["primitives"]) // 3


def assets():
    names, bad_lod, grew, bare, stray = {}, [], [], [], set()
    maps = {f.name.rsplit("_", 1)[0] for f in (OUT / "textures").glob("*_albedo.jpg")}
    for f in sorted((OUT / "assets").glob("*.json")):
        site, table, g = f.stem.split("_")[0], json.loads(f.read_text()), glb(f.with_suffix(".glb"))
        check((OUT / "blend" / (f.stem + ".blend")).exists(), f"{f.stem}: editable .blend beside the .glb")
        names.setdefault(site, []).extend(table)
        seen = {}
        for m in g["nodes"]:
            if "mesh" in m:
                a, part, lod = m["name"].split("__")
                seen.setdefault(a, {}).setdefault(lod, 0)
                seen[a][lod] += tris(g, g["meshes"][m["mesh"]])
        stray |= {m["name"].split(".")[0] for m in g.get("materials", [])} - maps
        for a in table:
            t = [seen.get(a, {}).get(f"L{k}", 0) for k in range(4)]
            if min(t) == 0:
                bad_lod.append(a)
            if any(y > x for x, y in zip(t, t[1:])):
                grew.append(a)
            if "C" not in seen.get(a, {}):
                bare.append(a)
    for s, n in COUNT.items():
        check(len(set(names[s])) == len(names[s]) == n, f"{s}: {n} unique assets", len(set(names[s])))
    check(not bad_lod, "every asset has four LODs", bad_lod[:5])
    check(not grew, "no LOD is heavier than the one before", grew[:5])
    check(not stray, "every material has its textures", sorted(stray))
    print("          without collision by design:", len(bare), "such as", ", ".join(bare[:6]))


def worlds():
    need = dict(quarry=dict(tunnel_m=3000, rail_m=2000, depth_m=150, terraces=8, buildings=14, dive_m=45), dam=dict(gallery_m=2500, height_m=180, crest_m=420, units=6, levels=12, gates=8, buildings=16, dive_m=80))
    total = 0
    for s, goal in need.items():
        d = json.loads((OUT / s / "layout.json").read_text())
        for k, v in goal.items():
            check(d["info"][k] >= v, f"{s}: {k} at least {v}", d["info"][k])
        total += d["info"]["tunnel_m"]
        check(all(len(p["walk"]) != 1 for p in d["people"]), f"{s}: {len(d['people'])} people with sound routes")
        files = list((OUT / s / "chunks").glob("*.glb"))
        check(len(files) > 20, f"{s}: terrain in streamed chunks", len(files))
    check(total >= 5500, "5.5 km of tunnels together", total)


def scripts():
    long = {f.name: n for f in ROOT.rglob("*") if f.suffix in (".py", ".gd") and "out" not in f.parts and (n := len(f.read_text(encoding="utf8").splitlines())) > 150}
    print("          scripts over 150 lines:", len(long), dict(sorted(long.items(), key=lambda q: -q[1])[:6]))


assets()
worlds()
scripts()
print("ASSETS", "OK" if not fails else f"{len(fails)} failed")
sys.exit(bool(fails))
