"""Synthetic checks for optimize_static.inspect/compare (no gltfpack needed)."""
import json
import pathlib
import struct
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import optimize_static as opt  # noqa: E402


def glb(doc, binary=b"\0" * 36):
    js = json.dumps(doc).encode()
    js += b" " * (-len(js) % 4)
    binary += b"\0" * (-len(binary) % 4)
    body = struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(binary), b"BIN\0") + binary
    return struct.pack("<4sII", b"glTF", 2, 12 + len(body)) + body


def triangle(**extra):
    doc = {"asset": {"version": "2.0"}, "nodes": [{"name": "Prop", "mesh": 0}],
           "meshes": [{"primitives": [{"attributes": {"POSITION": 0}}]}],
           "accessors": [{"count": 3, "min": [0, 0, 0], "max": [1, 1, 0], "type": "VEC3", "componentType": 5126}],
           "buffers": [{"byteLength": 36}], "materials": [{"name": "steel"}]}
    doc.update(extra)
    return doc


def main():
    failures = 0
    with tempfile.TemporaryDirectory() as tmp:
        d = pathlib.Path(tmp)

        def check(label, doc, ok):
            nonlocal failures
            p = d / (label.replace(" ", "_") + ".glb")
            p.write_bytes(glb(doc))
            try:
                info = opt.inspect(p)
                result = ok and info["tris"] == 1
            except ValueError:
                result = not ok
            failures += not result
            print("PASS" if result else "FAIL", label)

        check("static triangle accepted", triangle(), True)
        check("animated rejected", triangle(animations=[{"channels": [1]}]), False)
        check("skinned rejected", triangle(skins=[{"joints": [0]}]), False)
        check("external buffer rejected", triangle(buffers=[{"uri": "x.bin", "byteLength": 36}]), False)
        multi = triangle()
        multi["nodes"].append({"name": "Second", "mesh": 0})
        check("hierarchy rejected", multi, False)
        tagged = triangle()
        tagged["nodes"][0]["extras"] = {"socket": True}
        check("custom metadata rejected", tagged, False)
        (d / "bad.glb").write_bytes(b"nope")
        try:
            opt.inspect(d / "bad.glb")
            failures += 1
            print("FAIL garbage rejected")
        except ValueError:
            print("PASS garbage rejected")

    base = dict(tris=10, bounds=[[0, 0, 0], [1, 1, 1]], name="a", transform={}, materials=["m"])
    cases = [("identical passes", dict(base), True),
             ("fewer tris passes", dict(base, tris=8), True),
             ("35% loss passes", dict(base, tris=7), True),
             ("over-simplified fails", dict(base, tris=6), False),
             ("more tris fails", dict(base, tris=11), False),
             ("bounds drift fails", dict(base, bounds=[[0, 0, 0], [1.5, 1, 1]]), False),
             ("material rename fails", dict(base, materials=["n"]), False)]
    for label, after, want in cases:
        ok = opt.compare(base, after) == want
        failures += not ok
        print("PASS" if ok else "FAIL", label)
    print("FAILURES", failures)
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
