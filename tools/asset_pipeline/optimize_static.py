"""Stage only explicitly approved, self-contained static GLBs; never overwrite (plan A4).

Runs gltfpack offline on ONE single-mesh static GLB, writes the result to a new
staging path outside catalog scan roots, and records an audit report beside it.
A staged file is never approved for import by this script; a Godot round-trip and
visual comparison are still required before anything is promoted.
"""
import argparse
import hashlib
import json
import pathlib
import struct
import subprocess


def inspect(path):
    raw = path.read_bytes()
    if len(raw) < 20:
        raise ValueError("not a valid GLB v2")
    magic, version, length = struct.unpack_from("<4sII", raw)
    if (magic, version, length) != (b"glTF", 2, len(raw)):
        raise ValueError("not a valid GLB v2")
    n, kind = struct.unpack_from("<I4s", raw, 12)
    if kind != b"JSON" or 20 + n > len(raw):
        raise ValueError("invalid JSON chunk")
    d = json.loads(raw[20:20 + n])
    if any(d.get(k) for k in ("animations", "skins", "cameras", "extensions", "extensionsRequired")):
        raise ValueError("not a plain static asset")
    if any("uri" in x for x in d.get("buffers", []) + d.get("images", [])):
        raise ValueError("external resources")
    nodes = d.get("nodes", [])
    if len(nodes) != 1 or nodes[0].get("mesh") != 0 or len(d.get("meshes", [])) != 1:
        raise ValueError("multi-part hierarchy requires manual review")
    if any(x.get("extras") or x.get("extensions") for x in nodes + d["meshes"] + d.get("materials", [])):
        raise ValueError("custom metadata")
    prims = d["meshes"][0]["primitives"]
    if any(p.get("targets") or p.get("mode", 4) != 4 or p.get("extensions") for p in prims):
        raise ValueError("non-triangle, morph or extended mesh")
    tris = 0
    bounds = []
    for p in prims:
        a = d["accessors"][p["attributes"]["POSITION"]]
        if "min" not in a or "max" not in a:
            raise ValueError("POSITION accessor lacks bounds")
        count = d["accessors"][p["indices"]]["count"] if "indices" in p else a["count"]
        if count % 3:
            raise ValueError("bad triangle count")
        tris += count // 3
        bounds.append((a["min"], a["max"]))
    lo = [min(b[0][i] for b in bounds) for i in range(3)]
    hi = [max(b[1][i] for b in bounds) for i in range(3)]
    return dict(tris=tris, bounds=[lo, hi], name=nodes[0].get("name", ""),
                transform={k: nodes[0].get(k) for k in ("matrix", "translation", "rotation", "scale")},
                materials=sorted(m.get("name", "") for m in d.get("materials", [])),
                sha256=hashlib.sha256(raw).hexdigest(), bytes=len(raw))


# LOD0 may lose at most 35% of its triangles (plan A4), whatever -si asked for.
MAX_LOD0_LOSS = 0.35


def compare(before, after, tolerance=0.02):
    identity = all(before[k] == after[k] for k in ("name", "transform", "materials"))
    bounds = all(abs(a - b) <= tolerance
                 for row_a, row_b in zip(before["bounds"], after["bounds"])
                 for a, b in zip(row_a, row_b))
    floor = before["tris"] * (1 - MAX_LOD0_LOSS)
    return identity and bounds and floor <= after["tris"] <= before["tris"]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("source", type=pathlib.Path)
    ap.add_argument("stage", type=pathlib.Path)
    ap.add_argument("--gltfpack", required=True, help="pinned local gltfpack executable")
    ap.add_argument("--ratio", type=float, default=1.0)
    args = ap.parse_args(argv)
    if not 0.65 <= args.ratio <= 1:
        ap.error("use conservative LOD0 ratio 0.65-1")
    if args.source.suffix.lower() != ".glb" or args.stage.suffix.lower() != ".glb":
        ap.error("GLB required")
    if args.stage.resolve() == args.source.resolve() or args.stage.exists():
        ap.error("stage must be new, separate path")
    report_path = args.stage.with_suffix(".audit.json")
    if report_path.exists():
        ap.error("audit report already exists")
    before = inspect(args.source)
    args.stage.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([args.gltfpack, "-i", str(args.source), "-o", str(args.stage),
                    "-noq", "-kn", "-km", "-si", str(args.ratio)], check=True)
    after = inspect(args.stage)
    passed = compare(before, after)
    report = dict(source=str(args.source), stage=str(args.stage), ratio=args.ratio,
                  before=before, after=after, static_checks_pass=passed,
                  approved_for_import=False)
    report_path.write_text(json.dumps(report, indent=2))
    if not passed:
        raise SystemExit("FAILED: keep staged candidate quarantined")
    print("Staged; manual Godot roundtrip still required")


if __name__ == "__main__":
    main()
