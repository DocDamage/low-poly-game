"""Validate GLB container, scene names, UVs, bounds, LOD triangle counts and source LOC."""
import struct,json, pathlib,sys,ast,math
root=pathlib.Path(__file__).resolve().parent
folder=root/"generated"/(sys.argv[1] if len(sys.argv)>1 else "all")
manifest=json.loads((folder/"manifest.json").read_text())
def glb(p):
    b=p.read_bytes()
    magic,ver,length=struct.unpack_from("<4sII",b)
    assert magic==b"glTF" and ver==2 and length==len(b),p
    size,tag=struct.unpack_from("<I4s",b,12)
    assert tag==b"JSON",p
    j=json.loads(b[20:20+size])
    assert j.get("scenes") and j.get("materials") and j.get("meshes"),p
    for mesh in j["meshes"]:
        for primitive in mesh["primitives"]:
            assert "POSITION" in primitive["attributes"] and "NORMAL" in primitive["attributes"],p
            assert "TEXCOORD_0" in primitive["attributes"],p
    for acc in j["accessors"]:
        for key in ("min","max"):
            assert all(math.isfinite(v) for v in acc.get(key,[])),p
    return j
for entry in manifest:
    records=entry["lods"]
    assert records[0]["triangles"]>=records[1]["triangles"]>=records[2]["triangles"],entry
    for i,r in enumerate(records):
        j=glb(folder/r["file"])
        nodes=[n.get("name","") for n in j["nodes"]]
        actual=sum(j["accessors"][p["indices"]]["count"]//3 for mesh in j["meshes"] for p in mesh["primitives"])
        assert actual>0,(r["file"],actual)
        if i==0:
            assert sum(n.endswith("-colonly") for n in nodes)==entry["colliders"],entry["chunk"]
            for name in entry["mechanisms"]: assert name in nodes,name
        else: assert not any(n.endswith("-colonly") for n in nodes)
    print(entry["chunk"],"LOD triangles",[r["triangles"] for r in records],"colliders",entry["colliders"])
for p in (root/"generators").glob("*.py"):
    source=p.read_text(); ast.parse(source); assert len(source.splitlines())<=150,p
print("PASSED",len(manifest),"chunks",len(manifest)*3,"GLBs")
